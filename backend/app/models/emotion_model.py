import os
import numpy as np
from tensorflow.keras.models import load_model
import cv2

# 表情标签
emotion_labels = ['愤怒', '厌恶', '恐惧', '高兴', '平静', '悲伤', '惊讶']

# 加载模型
model = None
def load_emotion_model():
    global model
    if model is None:
        model_path = os.path.join(os.path.dirname(__file__), 'emotion_model.h5')
        model = load_model(model_path)
    return model

# 预测函数（单张图 + 人脸框列表）
def predict_emotions(image, face_boxes):
    emotion_model = load_emotion_model()
    results = []

    for (x, y, w, h) in face_boxes:
        face_img = image[y:y+h, x:x+w]

        # 预处理：灰度化、缩放、归一化、扩展维度
        gray_face = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        resized_face = cv2.resize(gray_face, (48, 48))
        input_data = resized_face.astype("float32") / 255.0
        input_data = np.expand_dims(input_data, axis=-1)  # (48, 48, 1)
        input_data = np.expand_dims(input_data, axis=0)   # (1, 48, 48, 1)

        # 预测
        predictions = emotion_model.predict(input_data, verbose=0)[0]
        label_index = int(np.argmax(predictions))
        label = emotion_labels[label_index]
        results.append(label)

    return results
