import os
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ReduceLROnPlateau, EarlyStopping, ModelCheckpoint
import matplotlib.pyplot as plt

# —— GPU 内存自增长 ——
gpus = tf.config.experimental.list_physical_devices('GPU')
if gpus:
    for gpu in gpus:
        tf.config.experimental.set_memory_growth(gpu, True)

# —— 路径和超参数 ——
DATA_DIR    = r'E:\python lib\face-analysis-system\backend\dataset\FER2013\train'
IMG_SIZE    = (96, 96)       # 提高到 96×96
BATCH       = 64
EPOCH_HEAD  = 10
EPOCH_FINE  = 20
LR_HEAD     = 1e-4
LR_FINE     = 1e-5
NUM_CLASSES = 7

# —— Focal Loss 修正版 ——
def focal_loss(gamma=2.0, alpha=0.25):
    def fl(y_true, y_pred):
        ce = keras.losses.categorical_crossentropy(y_true, y_pred)
        ce = tf.expand_dims(ce, -1)  # [B,1]
        p_t = tf.exp(-ce)
        alpha_factor = y_true * alpha + (1 - y_true) * (1 - alpha)
        modulating = (1 - p_t) ** gamma
        loss = alpha_factor * modulating * ce
        return tf.reduce_mean(loss)
    return fl

# —— MixUp 生成器 ——
def mixup_generator(gen, alpha=0.2):
    while True:
        x, y = next(gen)
        lam = tf.maximum(tf.random.uniform([],0,1), 1 - tf.random.uniform([],0,1))
        idx = tf.random.shuffle(tf.range(tf.shape(y)[0]))
        x2, y2 = tf.gather(x, idx), tf.gather(y, idx)
        yield lam * x + (1 - lam) * x2, lam * y + (1 - lam) * y2

# —— 数据增强 & 预处理 ——
def preprocess(x):
    x = tf.cast(x, tf.float32)
    return (x - 127.5) / 127.5

datagen = ImageDataGenerator(
    preprocessing_function=preprocess,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.8,1.2],
    validation_split=0.2
)

# —— RGB 加载 ——
train_base = datagen.flow_from_directory(
    DATA_DIR,
    target_size=IMG_SIZE,
    color_mode='rgb',
    batch_size=BATCH,
    class_mode='categorical',
    subset='training',
    shuffle=True
)
val_gen = datagen.flow_from_directory(
    DATA_DIR,
    target_size=IMG_SIZE,
    color_mode='rgb',
    batch_size=BATCH,
    class_mode='categorical',
    subset='validation',
    shuffle=False
)
train_gen = mixup_generator(train_base, alpha=0.2)

# —— 构建迁移学习模型 ——
base = keras.applications.EfficientNetB0(
    input_shape=(*IMG_SIZE,3),
    include_top=False,
    weights='imagenet'
)
base.trainable = False

model = models.Sequential([
    base,
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.5),
    layers.Dense(128, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(NUM_CLASSES, activation='softmax')
])

# —— 阶段一编译 ——
model.compile(
    optimizer=keras.optimizers.Adam(LR_HEAD),
    loss=keras.losses.CategoricalCrossentropy(label_smoothing=0.1),
    metrics=['accuracy']
)
model.summary()

# —— 回调 ——
ckpt = ModelCheckpoint('best_emotion_96.h5', monitor='val_accuracy',
                       save_best_only=True, verbose=1)
rlrop = ReduceLROnPlateau(monitor='val_loss', factor=0.5,
                          patience=2, min_lr=1e-7, verbose=1)
es = EarlyStopping(monitor='val_loss', patience=5,
                   restore_best_weights=True, verbose=1)

# —— 阶段一训练头部 ——
h1 = model.fit(
    train_gen,
    steps_per_epoch=train_base.samples // BATCH,
    validation_data=val_gen,
    epochs=EPOCH_HEAD,
    callbacks=[ckpt, rlrop, es]
)

# —— 阶段二解冻微调 ——
base.trainable = True
for layer in base.layers[:-50]:
    layer.trainable = False

model.compile(
    optimizer=keras.optimizers.Adam(LR_FINE),
    loss=focal_loss(gamma=2.0, alpha=0.25),
    metrics=['accuracy']
)

h2 = model.fit(
    train_gen,
    steps_per_epoch=train_base.samples // BATCH,
    validation_data=val_gen,
    epochs=EPOCH_FINE,
    callbacks=[ckpt, rlrop, es]
)

# —— 绘图 & 保存曲线 ——
plt.figure(figsize=(12,5))
plt.subplot(1,2,1)
plt.plot(h1.history['accuracy']+h2.history['accuracy'], label='Train')
plt.plot(h1.history['val_accuracy']+h2.history['val_accuracy'], label='Val')
plt.title('Accuracy per Epoch'); plt.xlabel('Epoch'); plt.ylabel('Acc'); plt.legend()

plt.subplot(1,2,2)
plt.plot(h1.history['loss']+h2.history['loss'], label='Train')
plt.plot(h1.history['val_loss']+h2.history['val_loss'], label='Val')
plt.title('Loss per Epoch'); plt.xlabel('Epoch'); plt.ylabel('Loss'); plt.legend()

plt.tight_layout()
plt.savefig('train_emotion_curves.png')
plt.show()

print("Done. Best model: best_emotion_96.h5, curves: training_96.png")
