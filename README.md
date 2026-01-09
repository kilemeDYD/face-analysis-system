# Face Analysis System

基于 **OpenCV + 深度学习** 的人脸分析系统，支持 **人脸检测、表情识别、年龄与性别预测、人脸关键点提取** 以及 **实时视频人脸追踪**。  
项目采用 **前后端分离架构（Flask + Vue 3）**，在保证准确率的同时兼顾实时性，适合作为**毕业设计 / 计算机视觉工程实践项目**。

---

## 功能概览

-  **人脸检测**
  - 基于 OpenCV DNN（SSD / 轻量级模型）
  - 支持图片与视频流多人检测
-  **表情识别**
  - 7 类表情分类（愤怒 / 厌恶 / 恐惧 / 高兴 / 平静 / 悲伤 / 惊讶）
-  **年龄与性别预测**
  - 年龄预测误差控制在 ±5 岁以内
-  **人脸关键点提取**
  - 支持 68 点关键点可视化
-  **实时视频人脸追踪**
  - 支持摄像头 / 本地视频流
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

## 项目结构

```text
face-analysis-system
│
├─ backend/                 # Flask 后端
│   ├─ app/
│   │   ├─ models/          # 数据模型
│   │   ├─ routes/          # API 路由
│   │   └─ utils/           # 工具函数
│   └─ database/            # 数据库相关
│
├─ frontend/                # Vue 前端
│   └─ src/
│       ├─ assets/
│       ├─ components/
│       ├─ router/
│       ├─ stores/
│       └─ views/
│
├─ requirements.txt         # Python 依赖
├─ README.md
└─ .gitignore
```

## 环境要求

- Windows 10 / 11
- Python ≥ 3.9
- Node.js ≥ 16
- MySQL ≥ 8.0
- （可选）NVIDIA GPU + CUDA（用于加速推理）

## 快速启动

### 1. 后端启动

```
cd backend

# 创建并激活虚拟环境
python -m venv .venv
.\.venv\Scripts\activate      # Windows

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python app/app.py
```

默认后端地址：

```
http://localhost:5000
```

### 2. 前端启动

```
cd frontend
npm install
npm run dev
```

浏览器访问：

```
http://localhost:5173
```

## 系统架构说明

```
Browser (Vue 3)
        │
        │ HTTP / JSON
        ▼
Flask Backend API
        │
        ├─ Face Detection
        ├─ Emotion Recognition
        ├─ Age & Gender Estimation
        ├─ Keypoint Detection
        └─ Video Tracking
```

前后端完全解耦，支持静态图像与实时视频流分析，可根据运行环境选择 **CPU / GPU 推理**。

## 性能表现（实验环境）

- 人脸检测：CPU 环境可稳定运行 ≥ 25 FPS
- 表情识别准确率：80%+
- 年龄预测误差：±5 岁以内
- 视频分析：GPU 环境可达更高帧率

## 应用场景

-  本科毕业设计 / 教学演示
-  计算机视觉工程实践
-  智能安防与视频分析原型
-  用户画像与行为分析

## 注意事项

- `.venv/`、`.idea/` 等本地环境文件 **不纳入版本控制**
- 模型权重与数据集请自行下载或训练（未随仓库提供）

## 声明

本项目为作者本科毕业设计与学习实践项目，仅用于 **学习、研究与技术交流**，请勿用于侵犯隐私或违法用途。

## 作者

**杜彦达**

新疆大学

软件工程（本科）