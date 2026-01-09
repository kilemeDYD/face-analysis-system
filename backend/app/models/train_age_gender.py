import os
import numpy as np
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Conv2D, MaxPooling2D, Flatten, Dense
from tensorflow.keras.preprocessing.image import load_img, img_to_array
import matplotlib.pyplot as plt
import tensorflow as tf

# 数据集路径
data_dir = 'E:\\python lib\\face-analysis-system\\backend\\dataset\\utkface'

# 图像尺寸
img_width, img_height = 150, 150
# 批量大小
batch_size = 32
# 训练轮数
epochs = 10


# 从文件名解析年龄和性别信息
def parse_filename(filename):
    # 假设文件名格式为 age_gender_race_date.jpg
    parts = filename.split('_')
    try:
        age = int(parts[0])
        gender = int(parts[1])
        return age, gender
    except:
        # 处理解析错误的情况
        return None, None


# 自定义数据生成器
def data_generator(data_dir, batch_size):
    filenames = os.listdir(data_dir)
    num_samples = len(filenames)

    while True:
        # 打乱数据
        np.random.shuffle(filenames)

        for offset in range(0, num_samples, batch_size):
            batch_filenames = filenames[offset:offset + batch_size]

            batch_images = []
            batch_ages = []
            batch_genders = []

            for filename in batch_filenames:
                img_path = os.path.join(data_dir, filename)
                age, gender = parse_filename(filename)

                if age is not None and gender is not None:
                    # 加载并预处理图像
                    img = load_img(img_path, target_size=(img_width, img_height))
                    img = img_to_array(img) / 255.0

                    batch_images.append(img)
                    batch_ages.append(age)
                    batch_genders.append(gender)

            if batch_images:
                yield (np.array(batch_images),
                       {'age_output': np.array(batch_ages),
                        'gender_output': np.array(batch_genders)})


# 计算数据集大小
def get_dataset_size(data_dir):
    return len([name for name in os.listdir(data_dir) if os.path.isfile(os.path.join(data_dir, name))])


# 创建模型（使用函数式API以支持多输出）
inputs = Input(shape=(img_width, img_height, 3))
x = Conv2D(32, (3, 3), activation='relu')(inputs)
x = MaxPooling2D((2, 2))(x)
x = Conv2D(64, (3, 3), activation='relu')(x)
x = MaxPooling2D((2, 2))(x)
x = Conv2D(128, (3, 3), activation='relu')(x)
x = MaxPooling2D((2, 2))(x)
x = Flatten()(x)
x = Dense(128, activation='relu')(x)

# 年龄预测输出
age_output = Dense(1, name='age_output')(x)
# 性别预测输出
gender_output = Dense(1, activation='sigmoid', name='gender_output')(x)

# 创建模型
model = Model(inputs=inputs, outputs=[age_output, gender_output])

# 编译模型
model.compile(optimizer='adam',
              loss={'age_output': 'mse', 'gender_output': 'binary_crossentropy'},
              metrics={'age_output': 'mae', 'gender_output': 'accuracy'})

# 创建数据生成器
train_generator = data_generator(data_dir, batch_size)

# 计算数据集大小
dataset_size = get_dataset_size(data_dir)

# 训练模型
history = model.fit(
    train_generator,
    steps_per_epoch=dataset_size // batch_size,
    epochs=epochs
)



# 绘制训练曲线
plt.figure(figsize=(12, 10))

# 年龄损失曲线
plt.subplot(2, 2, 1)
plt.plot(history.history['age_output_loss'], label='Training Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.title('Age Loss During Training')
plt.legend()

# 年龄MAE曲线
plt.subplot(2, 2, 2)
plt.plot(history.history['age_output_mae'], label='Training MAE')
plt.xlabel('Epoch')
plt.ylabel('MAE')
plt.title('Age MAE During Training')
plt.legend()

# 性别损失曲线
plt.subplot(2, 2, 3)
plt.plot(history.history['gender_output_loss'], label='Training Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.title('Gender Loss During Training')
plt.legend()

# 性别准确率曲线
plt.subplot(2, 2, 4)
plt.plot(history.history['gender_output_accuracy'], label='Training Accuracy')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.title('Gender Accuracy During Training')
plt.legend()

plt.tight_layout()
plt.savefig('train_agegender_curves.png')
plt.show()



