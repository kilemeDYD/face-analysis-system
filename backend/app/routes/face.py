import cv2
import numpy as np
import os
import base64
from io import BytesIO
from flask import Blueprint, request, send_file, jsonify, current_app
from flask_jwt_extended import jwt_required
from app.utils.image_utils import encode_image_to_base64
from app.utils.history import log_history

face_bp = Blueprint('face', __name__)

# 模型配置（建议使用绝对路径）
model_dir    = os.path.join(os.path.dirname(__file__), '..', 'models')
prototxt     = os.path.join(model_dir, 'deploy.prototxt')
weights      = os.path.join(model_dir, 'res10_300x300_ssd_iter_140000.caffemodel')
face_net     = cv2.dnn.readNetFromCaffe(prototxt, weights)

def detect_faces(frame, threshold=0.5):
    h, w = frame.shape[:2]
    blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)), 1.0,
                                 (300, 300), (104.0, 177.0, 123.0))
    face_net.setInput(blob)
    detections = face_net.forward()

    count = 0
    for i in range(detections.shape[2]):
        conf = detections[0, 0, i, 2]
        if conf > threshold:
            count += 1
            box = (detections[0, 0, i, 3:7] * np.array([w, h, w, h])).astype(int)
            x1, y1, x2, y2 = box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2, lineType=cv2.LINE_AA)
            text_y = y1 - 10 if y1 - 10 > 10 else y1 + 20
            cv2.putText(frame, f"{conf*100:.1f}%", (x1, text_y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0,255,0), 1, lineType=cv2.LINE_AA)
    return frame, count

@face_bp.route('/api/face/detect/image', methods=['POST'])
@jwt_required()
@log_history('人脸检测')
def detect_face_image():
    file = request.files.get('file')
    if not file:
        return jsonify({'success': False, 'message': '未提供图像文件'}), 400

    data = file.read()
    img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        return jsonify({'success': False, 'message': '图像解码失败'}), 400

    processed, count = detect_faces(img)
    success, buf = cv2.imencode('.jpg', processed)
    if not success:
        return jsonify({'success': False, 'message': '编码失败'}), 500

    return send_file(BytesIO(buf.tobytes()), mimetype='image/jpeg')

@face_bp.route('/api/face/detect/video', methods=['POST'])
@jwt_required()
@log_history('人脸检测（视频）')
def detect_face_video():
    file = request.files.get('file')
    if not file:
        return jsonify({'success': False, 'message': '未提供视频帧'}), 400

    data = file.read()
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify({'success': False, 'message': '视频帧解码失败'}), 400

    processed, count = detect_faces(frame)
    success, buf = cv2.imencode('.jpg', processed)
    if not success:
        return jsonify({'success': False, 'message': '编码失败'}), 500

    return send_file(BytesIO(buf.tobytes()), mimetype='image/jpeg')
