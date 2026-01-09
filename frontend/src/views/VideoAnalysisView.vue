<template>
  <div class="videoanalysis-view" :style="bgStyle">
    <!-- 头部区域（保持不变） -->
    <div class="header">
      <h1>视频追踪分析系统</h1>
      <div class="status-indicator">
        <span :class="['status-dot', liveActive ? 'active' : 'inactive']"></span>
        <span>{{ liveActive ? '实时追踪中' : '待机状态' }}</span>
      </div>
    </div>

    <!-- 主面板区域 -->
    <div class="panel-wrapper">
      <!-- 实时视频追踪面板 -->
      <el-card class="sub-panel live-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-video-camera-solid"></i>
          <span>实时视频追踪</span>
        </div>
        <div class="panel-content">
          <div class="video-container">
            <div class="video-wrapper" :class="{ processing: processingFrame }">
              <!-- 原始视频流 -->
              <video
                ref="video"
                autoplay
                muted
                playsinline
                class="video-element"
                v-show="!processingFrame"
              />
              <!-- 叠加检测框的 Canvas -->
              <canvas
                ref="overlay"
                class="video-element overlay-canvas"
                v-show="liveActive && !processingFrame"
                style="position:absolute; top:0; left:0; pointer-events:none;"
              />
              <!-- 原有用于单帧处理展示的 Canvas -->
              <canvas
                ref="canvas"
                class="video-element"
                v-show="processingFrame"
              />
              <!-- 摄像头未开启时的占位 -->
              <div v-if="!liveActive" class="video-placeholder">
                <i class="el-icon-camera" />
                <p>摄像头未开启</p>
              </div>
              <!-- FPS 指示 -->
              <div class="fps-indicator" v-if="fps">
                {{ fps }} FPS
              </div>
              <!-- 单帧处理中遮罩 -->
              <div class="processing-overlay" v-if="processingFrame">
                <i class="el-icon-loading" />
                <span>正在分析帧...</span>
              </div>
            </div>

            <!-- 操作按钮组 -->
            <el-button-group class="control-buttons">
              <el-button
                type="primary"
                :icon="liveActive ? 'el-icon-video-pause' : 'el-icon-video-play'"
                @click="toggleCamera"
              >
                {{ liveActive ? '停止追踪' : '开始追踪' }}
              </el-button>
              <el-button
                type="success"
                icon="el-icon-camera"
                :disabled="!liveActive"
                @click="captureKeyFrame"
              >
                捕获帧
              </el-button>
              <el-button
                type="info"
                icon="el-icon-download"
                :disabled="!latestResult"
                @click="downloadFrame"
              >
                下载结果
              </el-button>
            </el-button-group>

 <div class="frame-preview" style="margin-top:1rem;">
   <h4>捕获帧预览：</h4>
   <img
     v-show="latestResult"
     :src="latestResult"
     alt="关键帧预览"
     style="max-width:100%;border:1px solid #ddd;padding:4px;"
   />
   <p v-show="!latestResult" style="color:#999;">尚未捕获任何帧</p>
 </div>

          </div>
        </div>
      </el-card>

      <!-- 本地视频上传分析面板（保持不变） -->
      <!-- 本地视频分析面板 -->
      <el-card class="sub-panel upload-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-upload" />
          <span>视频文件分析</span>
        </div>
        <div class="panel-content">
          <el-upload
            class="upload-box"
            action=""
            :auto-upload="false"
            :show-file-list="false"
            @change="handleVideoUpload"
            :accept="'video/mp4,video/x-ms-wmv'"
            drag
          >
            <div class="upload-area">
              <i class="el-icon-video-camera cloud-icon" />
              <div class="upload-text">拖拽视频文件到此处或<br>点击选择文件</div>
              <div class="upload-hint">支持 MP4/WMV 格式 (最大500MB)</div>
            </div>
          </el-upload>

          <div class="video-preview" v-if="videoResultUrl">
            <div class="preview-header">
              <span>分析结果预览</span>
              <el-button
                size="mini"
                type="info"
                @click="downloadVideo"
              >
                下载结果
              </el-button>
            </div>
            <video
              :src="videoResultUrl"
              controls
              class="video-element"
            />
          </div>

          <el-progress
            v-if="uploadProgress > 0"
            :percentage="uploadProgress"
            :status="uploadStatus"
            class="upload-progress"
          />

          <el-button
            class="submit-btn"
            type="primary"
            :disabled="!selectedFile || uploading"
            :loading="uploading"
            @click="uploadVideo"
          >
            <i class="el-icon-upload" />
            <span>{{ uploading ? '分析中...' : '开始分析' }}</span>
          </el-button>
        </div>
      </el-card>
    </div>




    <!-- 消息提示 -->
    <transition name="el-message-fade">
      <div v-if="message" class="message-box" :class="messageType">
        <i :class="messageIcon" />
        <span>{{ message }}</span>
      </div>
    </transition>
  <canvas ref="tempCanvas" style="display: none;"></canvas>
</div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'VideoAnalysisView',
  data() {
    return {
      // 实时追踪相关
      videoStream: null,
      liveActive: false,
      processingFrame: false,
      liveTimer: null,
      fps: null,
      frameCounter: 0,
      startTime: null,
      latestResult: null,
      detectTimer: null,
      detectInterval: 100,

      // 本地视频上传分析相关
      selectedFile: null,
      videoResultUrl: '',
      uploading: false,
      uploadProgress: 0,
      uploadStatus: 'success',

      // 消息提示
      currentMessage: '',
      messageType: 'info',
      messageTimeout: null,
    };
  },
  computed: {
    messageIcon() {
      switch (this.messageType) {
        case 'success': return 'el-icon-success';
        case 'error':   return 'el-icon-error';
        case 'warning': return 'el-icon-warning';
        default:        return 'el-icon-info';
      }
    }
  },
  methods: {
    // ===== 实时追踪 =====
    toggleCamera() {
      this.liveActive ? this.stopLive() : this.startLive();
    },
    async startLive() {
      try {
        this.videoStream = await navigator.mediaDevices.getUserMedia({ video: true });
        this.$refs.video.srcObject = this.videoStream;
        this.liveActive = true;

        this.detectTimer = setInterval(() => {
          if (!this.processingFrame) {
            this._fetchAndDrawOverlay();
          }
        }, this.detectInterval);
      } catch (e) {
        console.error(e);
        this.showMessage('无法打开摄像头', 'error');
      }
    },
    stopLive() {
      clearInterval(this.detectTimer);
      this.detectTimer = null;
      if (this.videoStream) {
        this.videoStream.getTracks().forEach(track => track.stop());
        this.$refs.video.srcObject = null;
        this.videoStream = null;
      }
      this.liveActive = false;
      const overlay = this.$refs.overlay;
      overlay.getContext('2d').clearRect(0, 0, overlay.width, overlay.height);
    },
    async _fetchAndDrawOverlay() {
      const video = this.$refs.video;
      if (!video || video.readyState < 2) return;
      const temp = this.$refs.tempCanvas;
      temp.width = video.videoWidth;
      temp.height = video.videoHeight;
      const tctx = temp.getContext('2d');
      tctx.drawImage(video, 0, 0);
      const blob = await new Promise(r => temp.toBlob(r, 'image/jpeg', 0.9));
      const form = new FormData();
      form.append('file', blob, 'frame.jpg');
      const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
      const res = await fetch('/api/face/track/frame', {
        method: 'POST',
        headers: jwt ? { Authorization: `Bearer ${jwt}` } : {},
        body: form
      });
      if (!res.ok) return;
      const procBlob = await res.blob();
      const img = await this.createImage(procBlob);
      const overlay = this.$refs.overlay;
      overlay.width = video.videoWidth;
      overlay.height = video.videoHeight;
      const octx = overlay.getContext('2d');
      octx.clearRect(0, 0, overlay.width, overlay.height);
      octx.drawImage(img, 0, 0);
    },
    createImage(blob) {
      return new Promise(resolve => {
        const img = new Image();
        img.onload = () => resolve(img);
        img.src = URL.createObjectURL(blob);
      });
    },
    captureKeyFrame() {
      if (!this.liveActive) return;
      const video = this.$refs.video;
      const overlay = this.$refs.overlay;
      const temp = this.$refs.tempCanvas;
      temp.width  = video.videoWidth;
      temp.height = video.videoHeight;
      const ctx = temp.getContext('2d');
      ctx.drawImage(video, 0, 0);
      ctx.drawImage(overlay, 0, 0);
      temp.toBlob(blob => {
        if (this.latestResult) URL.revokeObjectURL(this.latestResult);
        this.latestResult = URL.createObjectURL(blob);
      }, 'image/jpeg', 0.9);
    },
    downloadFrame() {
      if (!this.latestResult) return;
      const a = document.createElement('a');
      a.href = this.latestResult;
      a.download = `frame_${Date.now()}.jpg`;
      a.click();
    },

    // ===== 本地视频上传分析 =====
    handleVideoUpload(file) {
      console.log('handleVideoUpload:', file)
      this.selectedFile = file.raw;
      this.uploadProgress = 0;
      this.videoResultUrl = '';
    },
    async uploadVideo() {
      console.log('uploadVideo start');
      console.log('uploadVideo, file=', this.selectedFile)
      if (!this.selectedFile) return;
      this.uploading = true;
      this.uploadProgress = 0;
      this.uploadStatus = 'success';

      const form = new FormData();
      form.append('file', this.selectedFile);

      try {
        const token = localStorage.getItem('jwtToken') || localStorage.getItem('token');
        const response = await axios.post(
          '/api/face/track/upload',
          form,
          {
            headers: {
              'Content-Type': 'multipart/form-data',
              ...(token && { Authorization: `Bearer ${token}` })
            },
            responseType: 'blob',
            onUploadProgress: e => {
              this.uploadProgress = Math.round((e.loaded / e.total) * 100);
            }
          }
        );
        console.log('🎬 back returned blob:', response.data, ' size=', response.data.size);

        const blob = new Blob([response.data], { type: 'video/mp4' })
if (blob.size === 0) {
    this.showMessage('服务器返回空文件', 'error')
    return
}
this.videoResultUrl = URL.createObjectURL(blob)
      } catch (err) {
        console.error(err);
        this.uploadStatus = 'exception';
        this.showMessage('视频分析失败', 'error');
      } finally {
        this.uploading = false;
      }
    },
    downloadVideo() {
      if (!this.videoResultUrl) return;
      const a = document.createElement('a');
      a.href = this.videoResultUrl;
      a.download = `processed_${this.selectedFile.name}`;
      a.click();
    },

    // ===== 通用消息提示 =====
    showMessage(msg, type = 'info', duration = 3000) {
      this.currentMessage = msg;
      this.messageType = type;
      clearTimeout(this.messageTimeout);
      this.messageTimeout = setTimeout(() => {
        this.currentMessage = '';
      }, duration);
    }
  },
  beforeDestroy() {
    if (this.detectTimer) clearInterval(this.detectTimer);
    if (this.videoStream) this.videoStream.getTracks().forEach(t => t.stop());
  }
};
</script>


<style scoped lang="scss">
.videoanalysis-view {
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
    background: linear-gradient(90deg, #409EFF, #67C23A);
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
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 1.5rem;
}

.sub-panel {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.2);
  transition: all 0.3s ease;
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
  }
}

.live-panel .panel-header {
  color: #409EFF;
}

.upload-panel .panel-header {
  color: #67C23A;
}

.panel-content {
  padding: 1.5rem;
}

.video-container {
  position: relative;
  margin-bottom: 1.5rem;
}

.video-wrapper {
  position: relative;
  width: 100%;
  height: 300px;
  background: #000;
  border-radius: 8px;
  overflow: hidden;

  &.processing {
    border: 2px solid #E6A23C;
  }
}

.video-element {
  width: 100%;
  height: 100%;
  object-fit: cover;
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
}

.processing-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #fff;

  i {
    font-size: 2rem;
    margin-bottom: 0.5rem;
    animation: rotating 2s linear infinite;
  }
}

.control-bar {
  margin-top: 1rem;
  display: flex;
  justify-content: center;
}

.upload-box {
  border: 2px dashed #DCDFE6;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  margin-bottom: 1.5rem;
  transition: all 0.3s;

  &:hover {
    border-color: #409EFF;
  }
}

.upload-area {
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #606266;

  .cloud-icon {
    font-size: 3rem;
    color: #67C23A;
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

.video-preview {
  margin-top: 1.5rem;

  .preview-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
    color: #606266;
  }
}

.upload-progress {
  margin: 1rem 0;
}

.submit-btn {
  width: 100%;
  padding: 12px;
  font-size: 1rem;
  background: linear-gradient(90deg, #409EFF, #67C23A);
  border: none;
  color: #fff;

  &:hover {
    opacity: 0.9;
  }

  &:disabled {
    background: #DCDFE6;
  }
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

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.5; }
  100% { opacity: 1; }
}

@keyframes rotating {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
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