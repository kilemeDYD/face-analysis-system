import os
import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras import layers, Model
from tensorflow.keras.losses import BinaryCrossentropy, MeanSquaredError
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
import time

# 设置中文字体支持
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False  # 确保负号正确显示

# 强制使用CPU
os.environ["CUDA_VISIBLE_DEVICES"] = "-1"


class DataProcessor:
    def __init__(self, data_dir='E:\\python lib\\face-analysis-system\\backend\\dataset\\WIDER_train'):
        self.data_dir = data_dir
        self.images_dir = os.path.join(data_dir, 'images')
        self.annotation_file = os.path.join(data_dir, '..', 'wider_face_split', 'wider_face_train_bbx_gt.txt')

    def parse_wider_annotation(self):
        """解析WIDER FACE标注文件"""
        annotations = {}
        with open(self.annotation_file, 'r') as f:
            lines = f.readlines()

        i = 0
        while i < len(lines):
            img_path = lines[i].strip()
            i += 1
            num_faces = int(lines[i].strip())
            i += 1

            bboxes = []
            for _ in range(num_faces):
                parts = lines[i].strip().split()
                if len(parts) >= 4:  # 确保有足够的坐标点
                    x1 = int(parts[0])
                    y1 = int(parts[1])
                    w = int(parts[2])
                    h = int(parts[3])
                    x2 = x1 + w
                    y2 = y1 + h
                    bboxes.append([x1, y1, x2, y2])
                i += 1

            annotations[img_path] = bboxes

        return annotations

    def load_data(self, validation_split=0.2, max_samples=None):
        """加载训练和验证数据，支持限制样本数量以减少内存使用"""
        # 解析标注
        annotations = self.parse_wider_annotation()

        # 准备数据
        images = []
        bboxes = []
        loaded_samples = 0

        for img_path, boxes in annotations.items():
            if max_samples and loaded_samples >= max_samples:
                break

            full_path = os.path.join(self.images_dir, img_path)
            if os.path.exists(full_path):
                img = cv2.imread(full_path)
                if img is not None:
                    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                    img = cv2.resize(img, (128, 128))  # 减小图像尺寸以降低内存需求
                    images.append(img)

                    # 归一化边界框坐标
                    normalized_bboxes = []
                    for box in boxes:
                        x1, y1, x2, y2 = box
                        h, w = img.shape[:2]
                        x1 = x1 / w
                        y1 = y1 / h
                        x2 = x2 / w
                        y2 = y2 / h
                        normalized_bboxes.append([x1, y1, x2, y2])

                    bboxes.append(normalized_bboxes)
                    loaded_samples += 1

        # 划分训练集和验证集
        X_train, X_val, y_train, y_val = train_test_split(
            np.array(images), np.array(bboxes),
            test_size=validation_split, random_state=42
        )

        print(f"已加载样本: {len(images)}")
        return X_train, y_train, X_val, y_val

    def create_data_generator(self, images, bboxes, batch_size=8):  # 减小批量大小
        """创建数据生成器，包含数据增强"""
        # 定义数据增强配置
        datagen = tf.keras.preprocessing.image.ImageDataGenerator(
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest'
        )

        # 生成器函数
        def data_generator():
            while True:
                # 随机打乱数据
                indices = np.random.permutation(len(images))
                for i in range(0, len(images), batch_size):
                    batch_indices = indices[i:i + batch_size]
                    batch_images = images[batch_indices]
                    batch_bboxes = bboxes[batch_indices]

                    # 应用数据增强
                    for j in range(len(batch_images)):
                        img = batch_images[j]
                        img = datagen.random_transform(img)
                        batch_images[j] = img

                    # 调整边界框格式，适应模型输入
                    batch_targets = []
                    for boxes in batch_bboxes:
                        if len(boxes) > 0:
                            # 取第一个人脸框（简化处理）
                            batch_targets.append(boxes[0])
                        else:
                            # 如果没有人脸，使用全零框
                            batch_targets.append([0, 0, 0, 0])

                    yield np.array(batch_images), np.array(batch_targets)

        return data_generator()


def create_pnet(input_shape=(None, None, 3)):
    """创建P-Net（Proposal Network）"""
    inputs = layers.Input(shape=input_shape)

    x = layers.Conv2D(10, kernel_size=3, strides=1, padding='valid', name='conv1')(inputs)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu1')(x)
    x = layers.MaxPool2D(pool_size=2, strides=2, padding='same')(x)

    x = layers.Conv2D(16, kernel_size=3, strides=1, padding='valid', name='conv2')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu2')(x)

    x = layers.Conv2D(32, kernel_size=3, strides=1, padding='valid', name='conv3')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu3')(x)

    # 人脸分类输出
    face_class = layers.Conv2D(2, kernel_size=1, activation='softmax', name='face_class')(x)

    # 边界框回归输出
    bbox_reg = layers.Conv2D(4, kernel_size=1, name='bbox_reg')(x)

    model = Model(inputs=inputs, outputs=[face_class, bbox_reg])
    return model


def create_rnet(input_shape=(24, 24, 3)):
    """创建R-Net（Refine Network）"""
    inputs = layers.Input(shape=input_shape)

    x = layers.Conv2D(28, kernel_size=3, strides=1, padding='valid', name='conv1')(inputs)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu1')(x)
    x = layers.MaxPool2D(pool_size=3, strides=2, padding='same')(x)

    x = layers.Conv2D(48, kernel_size=3, strides=1, padding='valid', name='conv2')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu2')(x)
    x = layers.MaxPool2D(pool_size=3, strides=2, padding='valid')(x)

    x = layers.Conv2D(64, kernel_size=2, strides=1, padding='valid', name='conv3')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu3')(x)

    x = layers.Flatten()(x)
    x = layers.Dense(128, name='fc1')(x)
    x = layers.PReLU(name='prelu4')(x)

    # 人脸分类输出
    face_class = layers.Dense(2, activation='softmax', name='face_class')(x)

    # 边界框回归输出
    bbox_reg = layers.Dense(4, name='bbox_reg')(x)

    model = Model(inputs=inputs, outputs=[face_class, bbox_reg])
    return model


def create_onet(input_shape=(48, 48, 3)):
    """创建O-Net（Output Network）"""
    inputs = layers.Input(shape=input_shape)

    x = layers.Conv2D(32, kernel_size=3, strides=1, padding='valid', name='conv1')(inputs)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu1')(x)
    x = layers.MaxPool2D(pool_size=3, strides=2, padding='same')(x)

    x = layers.Conv2D(64, kernel_size=3, strides=1, padding='valid', name='conv2')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu2')(x)
    x = layers.MaxPool2D(pool_size=3, strides=2, padding='valid')(x)

    x = layers.Conv2D(64, kernel_size=3, strides=1, padding='valid', name='conv3')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu3')(x)
    x = layers.MaxPool2D(pool_size=2, strides=2, padding='same')(x)

    x = layers.Conv2D(128, kernel_size=2, strides=1, padding='valid', name='conv4')(x)
    x = layers.PReLU(shared_axes=[1, 2], name='prelu4')(x)

    x = layers.Flatten()(x)
    x = layers.Dense(256, name='fc1')(x)
    x = layers.PReLU(name='prelu5')(x)

    # 人脸分类输出
    face_class = layers.Dense(2, activation='softmax', name='face_class')(x)

    # 边界框回归输出
    bbox_reg = layers.Dense(4, name='bbox_reg')(x)

    model = Model(inputs=inputs, outputs=[face_class, bbox_reg])
    return model


class FaceDetectionTrainer:
    def __init__(self, pnet, rnet, onet):
        self.pnet = pnet
        self.rnet = rnet
        self.onet = onet

        # 定义损失函数
        self.class_loss = BinaryCrossentropy()
        self.bbox_loss = MeanSquaredError()

    def face_class_loss(self, y_true, y_pred):
        """人脸分类损失"""
        return self.class_loss(y_true, y_pred)

    def bbox_reg_loss(self, y_true, y_pred):
        """边界框回归损失"""
        return self.bbox_loss(y_true, y_pred)

    def combined_loss(self, y_true, y_pred):
        """组合损失函数"""
        # 假设 y_true 和 y_pred 是 [分类标签, 边界框] 的列表
        class_true, bbox_true = y_true
        class_pred, bbox_pred = y_pred

        # 计算分类损失
        class_loss = self.face_class_loss(class_true, class_pred)

        # 计算边界框回归损失
        bbox_loss = self.bbox_reg_loss(bbox_true, bbox_pred)

        # 组合损失（可调整权重）
        total_loss = class_loss + 10 * bbox_loss

        return total_loss

    def train_pnet(self, train_generator, val_generator, epochs=5, steps_per_epoch=500):  # 减少训练步骤
        """训练P-Net"""
        # 编译模型
        self.pnet.compile(
            optimizer=Adam(learning_rate=0.001),
            loss=[self.face_class_loss, self.bbox_reg_loss],
            metrics=['accuracy']
        )

        # 定义回调函数
        callbacks = [
            ModelCheckpoint('pnet_weights.h5', save_best_only=True, save_weights_only=True),
            EarlyStopping(patience=5, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=3)
        ]

        # 训练模型并记录历史
        history = self.pnet.fit(
            train_generator,
            steps_per_epoch=steps_per_epoch,
            validation_data=val_generator,
            validation_steps=100,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )

        return history

    def train_rnet(self, train_generator, val_generator, epochs=5, steps_per_epoch=500):  # 减少训练步骤
        """训练R-Net"""
        # 编译模型
        self.rnet.compile(
            optimizer=Adam(learning_rate=0.001),
            loss=[self.face_class_loss, self.bbox_reg_loss],
            metrics=['accuracy']
        )

        # 定义回调函数
        callbacks = [
            ModelCheckpoint('rnet_weights.h5', save_best_only=True, save_weights_only=True),
            EarlyStopping(patience=5, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=3)
        ]

        # 训练模型并记录历史
        history = self.rnet.fit(
            train_generator,
            steps_per_epoch=steps_per_epoch,
            validation_data=val_generator,
            validation_steps=100,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )

        return history

    def train_onet(self, train_generator, val_generator, epochs=5, steps_per_epoch=500):  # 减少训练步骤
        """训练O-Net"""
        # 编译模型
        self.onet.compile(
            optimizer=Adam(learning_rate=0.001),
            loss=[self.face_class_loss, self.bbox_reg_loss],
            metrics=['accuracy']
        )

        # 定义回调函数
        callbacks = [
            ModelCheckpoint('onet_weights.h5', save_best_only=True, save_weights_only=True),
            EarlyStopping(patience=5, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=3)
        ]

        # 训练模型并记录历史
        history = self.onet.fit(
            train_generator,
            steps_per_epoch=steps_per_epoch,
            validation_data=val_generator,
            validation_steps=100,
            epochs=epochs,
            callbacks=callbacks,
            verbose=1
        )

        return history


def plot_training_history(history, model_name):
    """绘制训练历史曲线"""
    if not history or not hasattr(history, 'history'):
        print(f"{model_name} 训练历史为空，无法绘制曲线")
        return

    plt.figure(figsize=(14, 5))

    # 确保有足够的指标可绘制
    metrics = list(history.history.keys())
    if len(metrics) == 0:
        print(f"{model_name} 没有可用的训练指标")
        return

    # 绘制损失曲线
    plt.subplot(1, 2, 1)
    if 'loss' in metrics:
        plt.plot(history.history['loss'], label='训练损失')
    if 'val_loss' in metrics:
        plt.plot(history.history['val_loss'], label='验证损失')
    plt.title(f'{model_name} 损失曲线')
    plt.xlabel('Epoch')
    plt.ylabel('损失值')
    plt.legend()
    plt.grid(True)

    # 绘制准确率曲线（如果有）
    plt.subplot(1, 2, 2)
    accuracy_metrics = [m for m in metrics if 'accuracy' in m]
    if accuracy_metrics:
        for metric in accuracy_metrics:
            plt.plot(history.history[metric], label=f'训练{metric}')
            val_metric = f'val_{metric}'
            if val_metric in metrics:
                plt.plot(history.history[val_metric], label=f'验证{val_metric}')
        plt.title(f'{model_name} 准确率曲线')
        plt.xlabel('Epoch')
        plt.ylabel('准确率')
        plt.legend()
        plt.grid(True)
    else:
        plt.text(0.5, 0.5, '无准确率指标可绘制', ha='center', va='center', transform=plt.gca().transAxes)

    # 保存图片
    plt.tight_layout()
    plt.savefig(f'{model_name}_training_curves.png')
    print(f"{model_name} 训练曲线已保存为: {model_name}_training_curves.png")
    plt.close()


def main():
    print("开始人脸检测模型训练（纯CPU版本）")
    print("注意：CPU训练速度较慢，建议仅用于测试")

    # 数据处理（限制样本数量以减少内存使用）
    print("加载数据中...")
    processor = DataProcessor()
    train_images, train_bboxes, val_images, val_bboxes = processor.load_data(max_samples=5000)

    print(f"训练样本数: {len(train_images)}")
    print(f"验证样本数: {len(val_images)}")

    # 创建数据生成器
    train_generator = processor.create_data_generator(train_images, train_bboxes)
    val_generator = processor.create_data_generator(val_images, val_bboxes)

    # 创建模型
    print("构建模型中...")
    pnet = create_pnet()
    rnet = create_rnet()
    onet = create_onet()

    # 创建训练器
    trainer = FaceDetectionTrainer(pnet, rnet, onet)

    # 训练P-Net
    print("\n开始训练P-Net...")
    start_time = time.time()
    pnet_history = trainer.train_pnet(train_generator, val_generator)
    end_time = time.time()
    print(f"P-Net训练完成，耗时: {end_time - start_time:.2f}秒")
    plot_training_history(pnet_history, "P-Net")

    # 训练R-Net
    print("\n开始训练R-Net...")
    start_time = time.time()
    rnet_history = trainer.train_rnet(train_generator, val_generator)
    end_time = time.time()
    print(f"R-Net训练完成，耗时: {end_time - start_time:.2f}秒")
    plot_training_history(rnet_history, "R-Net")

    # 训练O-Net
    print("\n开始训练O-Net...")
    start_time = time.time()
    onet_history = trainer.train_onet(train_generator, val_generator)
    end_time = time.time()
    print(f"O-Net训练完成，耗时: {end_time - start_time:.2f}秒")
    plot_training_history(onet_history, "O-Net")

    # 保存最终模型


if __name__ == "__main__":
    main()