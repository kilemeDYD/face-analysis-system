<template>
  <div class="facekeypoints-view" :style="bgStyle">
    <div class="header">
      <h1>面部关键点检测系统</h1>
      <div class="status-indicator">
        <span :class="['status-dot', liveActive ? 'active' : 'inactive']"></span>
        <span>{{ liveActive ? '实时检测中' : '待机状态' }}</span>
      </div>
    </div>

    <div class="panel-wrapper">
      <!-- 图片检测面板 -->
      <el-card class="sub-panel image-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-picture-outline"></i>
          <span>图片关键点检测</span>
        </div>
        <div class="panel-content">
          <el-upload
            class="upload-box"
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleImageUpload"
            accept="image/*"
            drag
          >
            <div class="upload-area">
              <i class="el-icon-upload cloud-icon"></i>
              <div class="upload-text">拖拽图片到此处或<br>点击选择文件</div>
              <div class="upload-hint">支持 JPG/PNG 格式 (最大5MB)</div>
            </div>
          </el-upload>

          <transition name="el-fade-in">
            <div v-if="imagePreview" class="preview-container">
              <div class="preview-header">
                <span>原始图片</span>
                <el-button size="mini" @click="clearImage">清除</el-button>
              </div>
              <img
                :src="imagePreview"
                class="preview-media"
                @dblclick="fullscreen('img')"
              />
            </div>
          </transition>

          <el-button
            class="submit-btn"
            type="primary"
            :disabled="!selectedFile"
            :loading="processing"
            @click="submitImage"
          >
            <i class="el-icon-search"></i>
            <span>开始检测</span>
          </el-button>
        </div>
      </el-card>

      <!-- 视频检测面板（保持原样） -->
      <el-card class="sub-panel video-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-video-camera"></i>
          <span>实时关键点检测</span>
        </div>
        <div class="panel-content">
          <div class="video-container">
            <div class="video-wrapper" :class="{ 'has-stream': liveActive }">
              <video
                ref="video"
                autoplay
                muted
                playsinline
                class="video-preview"
                @dblclick="fullscreen('video')"
              ></video>
              <div v-if="!liveActive" class="video-placeholder">
                <i class="el-icon-camera"></i>
                <p>摄像头未开启</p>
              </div>
              <div v-if="fps !== null" class="fps-indicator">
                <span class="fps-value">{{ fps }}</span>
                <span class="fps-label">FPS</span>
              </div>
            </div>
            <div class="video-controls">
              <el-button-group>
                <el-button
                  type="primary"
                  :icon="liveActive ? 'el-icon-video-pause' : 'el-icon-video-play'"
                  @click="toggleCamera"
                >
                  {{ liveActive ? '停止检测' : '开始检测' }}
                </el-button>
                <el-button
                  type="success"
                  icon="el-icon-camera-solid"
                  :disabled="!liveActive"
                  @click="captureFrame"
                >
                  捕获当前帧
                </el-button>
              </el-button-group>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 检测结果面板 -->
      <transition name="el-zoom-in-top">
        <el-card v-if="resultData" class="sub-panel result-panel">
          <div slot="header" class="panel-header">
            <i class="el-icon-finished"></i>
            <span>检测结果</span>
            <el-tag type="success" class="result-tag">
              {{ resultData.faces.length }} 张人脸
            </el-tag>
          </div>
          <div class="panel-content">
            <div class="result-container">
              <img
                :src="'data:image/jpeg;base64,' + resultData.image"
                class="result-media"
                @dblclick="fullscreen('result')"
              />
              <div class="keypoints-info">
                <div
                  v-for="(face, idx) in resultData.faces"
                  :key="idx"
                  class="face-info"
                >
                  <div class="info-row">
                    <span class="info-label">人脸 {{ idx + 1 }}:</span>
                    <span class="info-value">
                      {{ face.keypoints.length }} 个关键点
                    </span>
                  </div>
                  <div class="info-row">
                    <span class="info-label">置信度:</span>
                    <el-progress
                      :percentage="Math.round(face.confidence * 100)"
                      :show-text="false"
                      class="confidence-bar"
                    />
                    <span class="info-value">
                      {{ (face.confidence * 100).toFixed(1) }}%
                    </span>
                  </div>
                </div>
              </div>
              <div class="result-actions">
                <el-button
                  type="primary"
                  icon="el-icon-download"
                  @click="downloadResult"
                  :loading="downloading"
                >
                  下载结果
                </el-button>
                <el-button icon="el-icon-delete" @click="clearResult">
                  清除结果
                </el-button>
              </div>
            </div>
          </div>
        </el-card>
      </transition>
    </div>

    <!-- 消息提示 -->
    <transition name="el-message-fade">
      <div v-if="message" class="message-box" :class="messageType">
        <i :class="messageIcon"></i>
        <span>{{ message }}</span>
      </div>
    </transition>
  </div>
</template>

<script>
import bgLogin from '@/assets/bg-login.png';

export default {
  name: 'FaceKeypointsView',
  data() {
    return {
      // 上传相关
      selectedFile: null,
      imagePreview: '',
      // 检测结果
      resultData: null,
      // 全局消息
      message: '',
      messageType: 'info',
      // 背景图
      bgLogin,
      // 视频流及状态
      videoStream: null,
      liveActive: false,
      // FPS 统计
      fps: null,
      _fpsCount: 0,
      _fpsLast: 0,
      _raf: null,
      // 按钮 loading
      processing: false,
      downloading: false,
    };
  },
  computed: {
    bgStyle() {
      return {
        background: `linear-gradient(rgba(0,0,0,0.7), url(${this.bgLogin}) center/cover no-repeat fixed)`,
      };
    },
    messageIcon() {
      return {
        info: 'el-icon-info',
        success: 'el-icon-success',
        error: 'el-icon-error',
      }[this.messageType];
    },
  },
  methods: {
    // 图片上传处理
    handleImageUpload(file) {
      if (file.size > 5 * 1024 * 1024) {
        this.showMessage('图片大小不能超过5MB', 'error');
        return false;
      }
      this.selectedFile = file.raw;
      this.imagePreview = URL.createObjectURL(file.raw);
      this.resultData = null;
      return false;
    },
    clearImage() {
      if (this.imagePreview) URL.revokeObjectURL(this.imagePreview);
      this.selectedFile = null;
      this.imagePreview = '';
    },
    clearResult() {
      this.resultData = null;
    },
    // 置信度条颜色
    getConfidenceColor(conf) {
      if (conf > 0.8) return '#67C23A';
      if (conf > 0.5) return '#E6A23C';
      return '#F56C6C';
    },
    // 静态图片关键点检测
    async submitImage() {
      if (!this.selectedFile) {
        this.showMessage('请先选择图片', 'error');
        return;
      }
      this.processing = true;
      this.showMessage('正在检测关键点...', 'info');
      const form = new FormData();
      form.append('file', this.selectedFile);
      try {
        const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
        const resp = await fetch('http://127.0.0.1:5000/api/face-keypoints/image', {
          method: 'POST',
          headers: { Authorization: `Bearer ${jwt}` },
          body: form,
        });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const payload = await resp.json();
        if (payload.status !== 'success') throw new Error(payload.message);
        this.resultData = payload.data;
        this.showMessage(`检测到 ${this.resultData.faces.length} 张人脸`, 'success');
      } catch (e) {
        console.error(e);
        this.showMessage(`检测失败: ${e.message}`, 'error');
      } finally {
        this.processing = false;
      }
    },
    // 下载结果图片
    downloadResult() {
      if (!this.resultData) return;
      this.downloading = true;
      const url = 'data:image/jpeg;base64,' + this.resultData.image;
      const a = document.createElement('a');
      a.href = url;
      a.download = `face_keypoints_${new Date().toISOString().slice(0, 10)}.jpg`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      this.showMessage('下载完成', 'success');
      this.downloading = false;
    },
    // 摄像头开关
    toggleCamera() {
      if (this.liveActive) {
        this.stopCamera();
      } else {
        this.startCamera();
      }
    },
    // 打开摄像头并启动 FPS
    async startCamera() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 640 }, height: { ideal: 480 } },
        });
        this.videoStream = stream;
        this.$refs.video.srcObject = stream;
        this.liveActive = true;
        this.showMessage('实时检测已开启', 'success');
        this.startFPS();
      } catch (err) {
        console.error('无法访问摄像头', err);
        this.showMessage(`无法访问摄像头：${err.message}`, 'error');
      }
    },
    // 关闭摄像头并停止 FPS
    stopCamera() {
      if (this.videoStream) {
        this.videoStream.getTracks().forEach((t) => t.stop());
        this.videoStream = null;
      }
      this.liveActive = false;
      this.showMessage('实时检测已停止', 'info');
      this.stopFPS();
    },
    // 捕获当前帧并发送给后端
    captureFrame() {
      if (!this.liveActive) {
        this.showMessage('请先开启摄像头', 'error');
        return;
      }
      const video = this.$refs.video;
      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(video, 0, 0);
      canvas.toBlob(
        async (blob) => {
          this.showMessage('正在检测关键点...', 'info');
          const form = new FormData();
          form.append('file', blob, 'frame.jpg');
          try {
            const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
            const resp = await fetch('http://127.0.0.1:5000/api/face-keypoints/video', {
              method: 'POST',
              headers: { Authorization: `Bearer ${jwt}` },
              body: form,
            });
            if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
            const payload = await resp.json();
            if (payload.status !== 'success') throw new Error(payload.message);
            this.resultData = payload.data;
            this.showMessage(`检测到 ${this.resultData.faces.length} 张人脸`, 'success');
          } catch (e) {
            console.error(e);
            this.showMessage(`检测失败: ${e.message}`, 'error');
          }
        },
        'image/jpeg'
      );
    },
    // 启动 FPS 计算
    startFPS() {
      this._fpsCount = 0;
      this._fpsLast = performance.now();
      const loop = (now) => {
        this._fpsCount++;
        const delta = now - this._fpsLast;
        if (delta >= 1000) {
          this.fps = Math.round((this._fpsCount * 1000) / delta);
          this._fpsCount = 0;
          this._fpsLast = now;
        }
        this._raf = requestAnimationFrame(loop);
      };
      this._raf = requestAnimationFrame(loop);
    },
    // 停止 FPS 计算
    stopFPS() {
      cancelAnimationFrame(this._raf);
      this.fps = null;
    },
    // 全屏显示：'img' | 'video' | 'result'
    async fullscreen(type) {
      let el;
      if (type === 'img') el = this.$el.querySelector('.preview-media');
      else if (type === 'video') el = this.$refs.video;
      else if (type === 'result') el = this.$el.querySelector('.result-media');
      if (!el) return;
      try {
        if (el.requestFullscreen) await el.requestFullscreen();
        else if (el.webkitRequestFullscreen) await el.webkitRequestFullscreen();
        else if (el.msRequestFullscreen) await el.msRequestFullscreen();
      } catch (err) {
        console.warn('全屏失败', err);
      }
    },
    // 消息提示
    showMessage(msg, type = 'info') {
      this.message = msg;
      this.messageType = type;
      setTimeout(() => {
        this.message = '';
      }, 3000);
    },
  },
  beforeUnmount() {
    this.stopCamera();
    this.stopFPS();
    if (this.imagePreview) URL.revokeObjectURL(this.imagePreview);
  },
};
</script>



<style scoped lang="scss">
.facekeypoints-view {
  width: 100%;
  min-height: 100vh;
  padding: 2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #fff;
  font-family: 'Helvetica Neue', Helvetica, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Arial, sans-serif;
}

.header {
  width: 100%;
  max-width: 1200px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;

  h1 {
    font-size: 1.8rem;
    font-weight: 500;
    margin: 0;
    background: linear-gradient(90deg, #FF9A9E, #FAD0C4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
}

.status-indicator {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.9rem;

  .status-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;

    &.active {
      background: #67C23A;
      box-shadow: 0 0 8px #67C23A;
      animation: pulse 1.5s infinite;
    }

    &.inactive {
      background: #F56C6C;
    }
  }
}

.panel-wrapper {
  width: 100%;
  max-width: 1200px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 1.5rem;
}

.sub-panel {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.2);
  transition: all 0.3s ease;
  border: none;
  background: rgba(255, 255, 255, 0.9);

  &:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.25);
  }

  .panel-header {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    font-size: 1.1rem;
    font-weight: 500;
    padding: 1rem 1.5rem;
    color: #303133;
    border-bottom: 1px solid #EBEEF5;

    i {
      font-size: 1.2rem;
    }

    .result-tag {
      margin-left: auto;
      font-weight: bold;
    }
  }

  .panel-content {
    padding: 1.5rem;
  }
}

.image-panel .panel-header {
  color: #FF9A9E;
}

.video-panel .panel-header {
  color: #FAD0C4;
}

.result-panel {
  grid-column: 1 / -1;

  .panel-header {
    color: #A18CD1;
  }
}

.upload-box {
  width: 100%;
  border: 2px dashed #DCDFE6;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s;

  &:hover {
    border-color: #FF9A9E;
  }
}

.upload-area {
  padding: 2rem 1rem;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #606266;

  .cloud-icon {
    font-size: 3rem;
    color: #FF9A9E;
    margin-bottom: 1rem;
  }

  .upload-text {
    font-size: 1rem;
    text-align: center;
    margin-bottom: 0.5rem;
  }

  .upload-hint {
    font-size: 0.8rem;
    color: #909399;
  }
}

.preview-container {
  margin-top: 1.5rem;
  border-radius: 8px;
  overflow: hidden;
  border: 1px solid #EBEEF5;
}

.preview-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 1rem;
  background: #F5F7FA;
  color: #606266;
  font-size: 0.9rem;
}

.preview-media {
  width: 100%;
  max-height: 250px;
  object-fit: contain;
  display: block;
  background: #F5F7FA;
}

.submit-btn {
  width: 100%;
  padding: 12px;
  font-size: 1rem;
  letter-spacing: 1px;
  background: linear-gradient(90deg, #FF9A9E, #FAD0C4);
  border: none;

  &:hover {
    opacity: 0.9;
  }

  &:disabled {
    background: #DCDFE6;
  }
}

.video-container {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.video-wrapper {
  position: relative;
  width: 100%;
  height: 250px;
  background: #000;
  border-radius: 8px;
  overflow: hidden;

  &.has-stream {
    border: 2px solid #E6A23C;
  }
}

.video-placeholder {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;

  i {
    font-size: 3rem;
    margin-bottom: 1rem;
  }

  p {
    margin: 0;
    font-size: 0.9rem;
  }
}

.fps-indicator {
  position: absolute;
  top: 10px;
  right: 10px;
  background: rgba(0, 0, 0, 0.7);
  color: #fff;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 0.8rem;
  display: flex;
  align-items: baseline;

  .fps-value {
    font-size: 1.1rem;
    font-weight: bold;
    color: #67C23A;
    margin-right: 2px;
  }

  .fps-label {
    opacity: 0.8;
  }
}

.video-controls {
  display: flex;
  justify-content: center;

  .el-button-group {
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  }
}

.result-container {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.result-media {
  width: 100%;
  height: auto;      /* 改成 auto，让浏览器保持原始纵横比 */
  max-height: 600px; /* 如果你希望对高度也做个上限，可以加这一行 */
  object-fit: contain;/* 保证整张图都能看到 */
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 1rem;
}

.message-box {
  position: fixed;
  bottom: 30px;
  left: 50%;
  transform: translateX(-50%);
  padding: 12px 20px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.95rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  z-index: 2000;

  &.info {
    background: #f4f4f5;
    color: #909399;
    border: 1px solid #e9e9eb;
  }

  &.success {
    background: #f0f9eb;
    color: #67C23A;
    border: 1px solid #e1f3d8;
  }

  &.error {
    background: #fef0f0;
    color: #F56C6C;
    border: 1px solid #fde2e2;
  }

  i {
    font-size: 1.1rem;
  }
}

@media (max-width: 768px) {
  .panel-wrapper {
    grid-template-columns: 1fr;
  }

  .header {
    flex-direction: column;
    align-items: flex-start;
    gap: 0.5rem;
  }
}
</style>