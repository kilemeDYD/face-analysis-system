import cv2
import dlib
import numpy as np

# 加载人脸检测器与关键点预测器
face_detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("backend/app/models/shape_predictor_68_face_landmarks.dat")


def get_facial_keypoints(image: np.ndarray):

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = face_detector(gray)

    if len(faces) == 0:
        return None

    landmarks = predictor(gray, faces[0])
    keypoints = [(p.x, p.y) for p in landmarks.parts()]

    return keypoints
