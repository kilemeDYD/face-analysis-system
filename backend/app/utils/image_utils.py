import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

# SSD 人脸检测模型路径（使用绝对路径）
MODEL_PROTO = "E:/python lib/face-analysis-system/backend/app/models/deploy.prototxt"
MODEL_WEIGHTS = "E:/python lib/face-analysis-system/backend/app/models/res10_300x300_ssd_iter_140000.caffemodel"
face_net = cv2.dnn.readNetFromCaffe(MODEL_PROTO, MODEL_WEIGHTS)

def load_image_from_request(req):
    file = req.files['image']
    in_memory_file = BytesIO()
    file.save(in_memory_file)
    data = np.frombuffer(in_memory_file.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    return image

# 兼容 keypoints.py 的文件读取函数
def read_image_from_file_storage(file_storage):
    in_memory_file = BytesIO()
    file_storage.save(in_memory_file)
    data = np.frombuffer(in_memory_file.getvalue(), dtype=np.uint8)
    image = cv2.imdecode(data, cv2.IMREAD_COLOR)
    return image

# 兼容 video_tracking.py 的帧编码函数
def encode_frame_to_jpeg(frame):
    success, buffer = cv2.imencode('.jpg', frame)
    if success:
        return buffer.tobytes()
    else:
        return None

def detect_faces(image, confidence_threshold=0.5):
    h, w = image.shape[:2]
    blob = cv2.dnn.blobFromImage(image, 1.0, (300, 300),
                                 (104.0, 177.0, 123.0), swapRB=False, crop=False)
    face_net.setInput(blob)
    detections = face_net.forward()
    boxes = []

    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2]
        if confidence > confidence_threshold:
            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            (x1, y1, x2, y2) = box.astype("int")
            boxes.append((x1, y1, x2, y2))
    return boxes

def draw_faces_with_labels(image, boxes, labels):
    for (box, label) in zip(boxes, labels):
        x1, y1, x2, y2 = box
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(image, label, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
    return image

def encode_image_to_base64(image):
    image = cv2.resize(image, (512, 512))  # 防止超大图像导致编码失败
    success, buffer = cv2.imencode('.jpg', image)
    return base64.b64encode(buffer).decode('utf-8')
