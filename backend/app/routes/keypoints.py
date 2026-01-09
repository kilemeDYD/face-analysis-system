import base64
import cv2
import dlib
import numpy as np
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.utils.history import log_history
from app.utils.image_utils import read_image_from_file_storage

keypoints_bp = Blueprint('keypoints', __name__)

# Dlib 人脸检测和 68 点预测模型加载
DETECTOR = dlib.get_frontal_face_detector()
PREDICTOR = dlib.shape_predictor(
    "backend/app/models/shape_predictor_68_face_landmarks.dat"
)

def encode_image_to_base64(image: np.ndarray) -> str:
    success, buffer = cv2.imencode('.jpg', image)
    if not success:
        raise RuntimeError("JPEG 编码失败")
    return base64.b64encode(buffer).decode('utf-8')

def process_keypoints(image: np.ndarray):
    """
    对传入的 BGR 图像做人脸检测和关键点绘制，
    返回 (faces_out 列表, 绘制了关键点的原图)
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    dets = DETECTOR(gray, 1)
    faces_out = []

    # 根据图像宽度动态计算圆点半径
    radius = max(2, image.shape[1] // 500)

    for det in dets:
        shape = PREDICTOR(gray, det)
        keypoints = []
        # 简易置信度估计
        conf = (det.width() * det.height()) / (image.shape[0] * image.shape[1])

        for i in range(68):
            x, y = shape.part(i).x, shape.part(i).y
            keypoints.append([x, y])
            cv2.circle(image, (x, y), radius, (0, 255, 0), -1, lineType=cv2.LINE_AA)
            cv2.putText(
                image,
                str(i),
                (x + radius, y - radius),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                (0, 255, 255),
                1,
                lineType=cv2.LINE_AA
            )

        faces_out.append({
            "box":        [det.left(), det.top(), det.right(), det.bottom()],
            "keypoints":  keypoints,
            "confidence": float(conf)
        })

    return faces_out, image

def handle_upload_and_respond():
    """
    公共上传处理：读取文件 → 调用 process_keypoints → 编码 → 返回 JSON
    """
    file = request.files.get('file')
    if file is None:
        return jsonify(status='error', message='未上传图片文件'), 400

    # 从 Flask FileStorage 中读取为 OpenCV 图像
    image = read_image_from_file_storage(file)

    # 检测关键点
    faces_out, out_image = process_keypoints(image)

    if len(faces_out) == 0:
        return jsonify(status='error', message='未检测到人脸'), 200

    try:
        img_b64 = encode_image_to_base64(out_image)
    except Exception as e:
        return jsonify(status='error', message=f'图像编码失败：{e}'), 500

    return jsonify(
        status='success',
        data={
            "image": img_b64,
            "faces": faces_out
        }
    ), 200

@keypoints_bp.route('/api/face-keypoints/image', methods=['POST'])
@jwt_required()
@log_history('关键点提取-图片')
def extract_keypoints_image():
    return handle_upload_and_respond()

@keypoints_bp.route('/api/face-keypoints/video', methods=['POST'])
@jwt_required()
@log_history('关键点提取-视频')
def extract_keypoints_video():
    # 完全复用同样的处理逻辑
    return handle_upload_and_respond()
