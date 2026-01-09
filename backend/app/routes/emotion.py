import cv2
import numpy as np
import base64
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.utils.image_utils import load_image_from_request
from app.models.emotion_model import load_emotion_model
from app.utils.history import log_history

emotion_bp = Blueprint('emotion', __name__, url_prefix='/api/emotion')

# 加载表情识别模型
emotion_model = load_emotion_model()
emotion_labels = ['愤怒', '厌恶', '恐惧', '高兴', '平静', '悲伤', '惊讶']

def encode_image_to_base64(image):
    """将 BGR 图像编码为 base64 字符串"""
    _, buffer = cv2.imencode('.jpg', image)
    return base64.b64encode(buffer).decode('utf-8')

def preprocess_face(image):
    """灰度+resize+归一化处理"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    face = cv2.resize(gray, (48, 48))
    face = face.astype("float32") / 255.0
    face = np.expand_dims(face, axis=-1)
    face = np.expand_dims(face, axis=0)
    return face

@emotion_bp.route('/recognize/image', methods=['POST'])
@jwt_required()
@log_history('表情识别')
def recognize_emotion_from_image():
    image = load_image_from_request(request)
    if image is None:
        return jsonify({'error': '无法读取图像'}), 400

    # 预测
    face_input = preprocess_face(image)
    preds = emotion_model.predict(face_input)[0]
    dominant = emotion_labels[np.argmax(preds)]
    scores   = {lbl: float(score) for lbl, score in zip(emotion_labels, preds)}

    # 编码原图
    image_b64 = encode_image_to_base64(image)

    return jsonify({
        'dominant_emotion': dominant,
        'emotions': scores,
        'image': image_b64
    }), 200

@emotion_bp.route('/recognize/video', methods=['POST'])
@jwt_required()
@log_history('表情识别（视频）')
def recognize_emotion_from_video():
    if 'frame' not in request.files:
        return jsonify({'error': '未提供视频帧'}), 400

    file_bytes = np.frombuffer(request.files['frame'].read(), np.uint8)
    frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify({'error': '视频帧解码失败'}), 400

    # 预测
    face_input = preprocess_face(frame)
    preds = emotion_model.predict(face_input)[0]
    dominant = emotion_labels[np.argmax(preds)]
    scores   = {lbl: float(score) for lbl, score in zip(emotion_labels, preds)}

    # 编码帧
    image_b64 = encode_image_to_base64(frame)

    return jsonify({
        'dominant_emotion': dominant,
        'emotions': scores,
        'image': image_b64
    }), 200
