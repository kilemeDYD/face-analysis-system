import cv2
import numpy as np
import os
import time
import subprocess
from io import BytesIO
from flask import Blueprint, request, Response, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.utils.history import log_history
from app.utils.image_utils import encode_frame_to_jpeg

video_tracking_bp = Blueprint('video_tracking', __name__, url_prefix='/api/face/track')

# 全局配置
MODEL_CONFIG = {
    "prototxt": os.path.abspath("E:/python lib/face-analysis-system/backend/app\models/deploy.prototxt"),
    "model": os.path.abspath("E:/python lib/face-analysis-system/backend/app\models/res10_300x300_ssd_iter_140000.caffemodel"),
    "confidence_threshold": 0.7
}
ALLOWED_EXTENSIONS = {'mp4', 'wmv'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500MB

# 延迟加载模型
face_net = None

def init_face_net():
    global face_net
    if face_net is None:
        face_net = cv2.dnn.readNetFromCaffe(
            MODEL_CONFIG['prototxt'],
            MODEL_CONFIG['model']
        )


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def convert_video_format(src_path, dst_path):
    # 使用 ffmpeg 将 WMV 转为 MP4
    cmd = [
        'ffmpeg', '-i', src_path,
        '-c:v', 'libx264', '-preset', 'fast',
        '-c:a', 'aac', dst_path
    ]
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return result.returncode == 0


@video_tracking_bp.route('/live', methods=['GET'])
@log_history('实时追踪')
def live_track():
    init_face_net()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return jsonify(error='无法打开摄像头'), 500

    def generate():
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            (h, w) = frame.shape[:2]
            blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                         1.0, (300, 300), (104.0, 177.0, 123.0))
            face_net.setInput(blob)
            detections = face_net.forward()

            for i in range(detections.shape[2]):
                confidence = detections[0, 0, i, 2]
                if confidence < MODEL_CONFIG['confidence_threshold']:
                    continue
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (startX, startY, endX, endY) = box.astype('int')
                cv2.rectangle(frame, (startX, startY), (endX, endY),
                              (0, 255, 0), 2)

            ret2, jpeg = cv2.imencode('.jpg', frame)
            if not ret2:
                continue
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + jpeg.tobytes() + b'\r\n')
        cap.release()

    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


@video_tracking_bp.route('/frame', methods=['POST'])
@jwt_required()
@log_history('单帧追踪')
def process_single_frame():
    init_face_net()
    if 'file' not in request.files:
        return jsonify(error='未找到文件'), 422

    file = request.files['file']
    filename = file.filename
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext not in {'jpg', 'jpeg', 'png'}:
        return jsonify(error='无效的图片格式'), 422

    in_memory = BytesIO()
    file.save(in_memory)
    data = np.frombuffer(in_memory.getvalue(), dtype=np.uint8)
    frame = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify(error='无法解码图片'), 422

    try:
        (h, w) = frame.shape[:2]
        blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                     1.0, (300, 300), (104.0, 177.0, 123.0))
        face_net.setInput(blob)
        detections = face_net.forward()

        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            if confidence < MODEL_CONFIG['confidence_threshold']:
                continue
            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            (startX, startY, endX, endY) = box.astype('int')
            cv2.rectangle(frame, (startX, startY), (endX, endY), (0, 255, 0), 2)

        return Response(encode_frame_to_jpeg(frame),
                        mimetype='image/jpeg')
    except Exception as e:
        current_app.logger.error(f"单帧处理失败: {str(e)}")
        return jsonify(error=f"处理失败: {str(e)}"), 500


@video_tracking_bp.route('/upload', methods=['POST'])
@jwt_required()
@log_history('视频上传追踪')
def process_video_upload():
    init_face_net()
    if 'file' not in request.files:
        return jsonify(error='未找到文件'), 422

    file = request.files['file']
    filename = file.filename
    ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify(error='不支持格式'), 422

    # 保存到临时文件
    timestamp = int(time.time())
    in_path = f"temp_in_{timestamp}.{ext}"
    file.save(in_path)
    if os.path.getsize(in_path) > MAX_FILE_SIZE:
        os.remove(in_path)
        return jsonify(error='文件过大'), 422

    try:
        # WMV 转 MP4
        if ext == 'wmv':
            conv_path = f"temp_conv_{timestamp}.mp4"
            if not convert_video_format(in_path, conv_path):
                raise RuntimeError("WMV转换失败")
            in_path = conv_path

        cap = cv2.VideoCapture(in_path)
        if not cap.isOpened():
            raise RuntimeError("无法打开视频文件")

        fps = cap.get(cv2.CAP_PROP_FPS)
        w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out_path = f"temp_out_{timestamp}.mp4"
        out = cv2.VideoWriter(out_path, fourcc, fps, (w, h))

        if not out.isOpened():
            current_app.logger.error("VideoWriter 打开失败！")
            raise RuntimeError("VideoWriter 初始化失败")

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            blob = cv2.dnn.blobFromImage(cv2.resize(frame, (300, 300)),
                                         1.0, (300, 300), (104.0, 177.0, 123.0))
            face_net.setInput(blob)
            detections = face_net.forward()
            for i in range(detections.shape[2]):
                confidence = detections[0, 0, i, 2]
                if confidence < MODEL_CONFIG['confidence_threshold']:
                    continue
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (startX, startY, endX, endY) = box.astype('int')
                cv2.rectangle(frame, (startX, startY), (endX, endY), (0, 255, 0), 2)
            out.write(frame)

        cap.release()
        out.release()

        def generate():
            with open(out_path, 'rb') as f:
                data = f.read(8192)
                while data:
                    yield data
                    data = f.read(8192)
            os.remove(out_path)
            os.remove(in_path)
            if ext == 'wmv' and os.path.exists(conv_path):
                os.remove(conv_path)

        headers = {
            'Content-Type': 'video/mp4',
            'Content-Disposition': f'attachment; filename=processed_{filename}'
        }
        return Response(generate(), headers=headers)
    except Exception as e:
        current_app.logger.error(f"视频处理失败: {str(e)}")
        os.remove(in_path)
        return jsonify(error=f"处理失败: {str(e)}"), 500


@video_tracking_bp.route('/status', methods=['GET'])
def system_status():
    init_face_net()
    return jsonify({
        "status": "running",
        "model_loaded": face_net is not None,
        "formats": list(ALLOWED_EXTENSIONS),
        "max_size": f"{MAX_FILE_SIZE // (1024 * 1024)}MB"
    })