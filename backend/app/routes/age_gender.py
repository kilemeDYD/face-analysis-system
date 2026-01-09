import cv2
import numpy as np
import json
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required
from app.utils.image_utils import (
    read_image_from_file_storage,
    detect_faces,
    draw_faces_with_labels,
    encode_image_to_base64
)
from keras.models import load_model
from tensorflow.keras.losses import MeanSquaredError
from app.utils.history import log_history
from app.extensions import db

age_gender_bp = Blueprint('age_gender', __name__)

# 加载模型
model = load_model(
    'backend/app/models/age_gender_model.h5',
    custom_objects={'mse': MeanSquaredError()}
)

@age_gender_bp.route('/api/age_gender/predict/image', methods=['POST'])
@jwt_required()
@log_history('年龄性别')
def predict_age_gender_image():
    file = request.files.get('file')
    if not file:
        return jsonify({'success': False, 'message': '未提供文件'}), 400

    # 1. 读取、检测人脸
    image = read_image_from_file_storage(file)
    faces = detect_faces(image)
    if not faces:
        return jsonify({'success': False, 'message': '未检测到人脸'}), 200

    # 2. 对每个框进行预测
    results = []
    for (x, y, w, h) in faces:
        face_img = image[y:y+h, x:x+w]
        try:
            face_resized = cv2.resize(face_img, (64, 64))
        except Exception as e:
            current_app.logger.error(f"裁剪/缩放失败: {e}")
            continue
        face_norm     = face_resized.astype("float32") / 255.0
        face_expanded = np.expand_dims(face_norm, axis=0)

        age_pred, gender_pred = model.predict(face_expanded, verbose=0)
        age    = int(age_pred[0][0])
        gender = '男' if gender_pred[0][0] < 0.5 else '女'
        results.append({
            'age': age,
            'gender': gender,
            'box': [int(x), int(y), int(w), int(h)]
        })

    # 3. 在原图上画框并编码为 base64
    labels     = [f"{r['gender']}, {r['age']}岁" for r in results]
    result_img = draw_faces_with_labels(image, faces, labels)
    encoded_img = encode_image_to_base64(result_img)

    # 4. 返回给前端
    return jsonify({
        'success': True,
        'message': '预测成功',
        'data':    results,
        'image':   encoded_img
    }), 200
