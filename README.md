# Face Analysis System

基于 OpenCV 与深度学习的人脸分析系统，支持 **人脸检测、表情识别、年龄与性别预测、人脸关键点提取** 以及 **实时视频人脸追踪**。  
系统采用 **前后端分离架构**，兼顾准确率与实时性，适用于教学演示、毕业设计与工程实践。

---

## 功能特性

-  **人脸检测**
  - 基于 OpenCV DNN 模块
  - 支持单张图片与视频流多人检测
-  **表情识别**
  - 支持 7 类表情（愤怒 / 厌恶 / 恐惧 / 高兴 / 平静 / 悲伤 / 惊讶）
-  **年龄与性别预测**
  - 年龄预测误差控制在 ±5 岁以内
-  **人脸关键点提取**
  - 支持 68 点关键点可视化
-  **实时视频人脸追踪**
  - 摄像头 / 视频流实时分析
-  **用户与历史记录管理**
  - 登录 / 注册
  - 识别结果存储与查询

---

## 技术栈

### 后端
- Python 3.9
- Flask（RESTful API）
- OpenCV（DNN）
- TensorFlow / Keras
- MySQL

### 前端
- Vue 3
- Element Plus
- Vite
- Axios

---

## 系统架构

```text
Frontend (Vue 3)
        │
        └─ HTTP / JSON
Backend (Flask API)
        │
        ├─ Face Detection
        ├─ Emotion Recognition
        ├─ Age & Gender Estimation
        ├─ Keypoint Detection
        └─ Video Tracking