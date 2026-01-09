<template>
  <div class="emotion-view" :style="bgStyle">
    <div class="header">
      <h1>面部表情识别系统</h1>
      <div class="status-indicator">
        <span :class="['status-dot', videoStream ? 'active' : 'inactive']"></span>
        <span>{{ videoStream ? '实时检测中' : '待机状态' }}</span>
      </div>
    </div>

    <div class="panel-wrapper">
      <!-- 图片识别面板 -->
      <el-card class="sub-panel image-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-picture-outline"></i>
          <span>图片表情识别</span>
        </div>
        <div class="panel-content">
          <el-upload
            class="upload-box"
            action=""
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleImageUpload"
            :accept="'image/*'"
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
                <span>图片预览</span>
                <el-button size="mini" @click="clearImage">清除</el-button>
              </div>
              <el-image
                :src="imagePreview"
                class="preview-media"
                fit="contain"
                :preview-src-list="[imagePreview]"
              />
            </div>
          </transition>

          <el-button
            class="submit-btn"
            type="primary"
            :disabled="!selectedImage"
            :loading="imageProcessing"
            @click="submitImage"
          >
            <i class="el-icon-search"></i>
            <span>分析表情</span>
          </el-button>
        </div>
      </el-card>

      <!-- 视频识别面板 -->
      <el-card class="sub-panel video-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-video-camera"></i>
          <span>实时表情识别</span>
        </div>
        <div class="panel-content">
          <div class="video-container">
            <div class="video-wrapper" :class="{ 'has-stream': videoStream }">
              <video
                ref="video"
                autoplay
                muted
                playsinline
                class="preview-media"
              ></video>
              <div v-if="!videoStream" class="video-placeholder">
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
                  :icon="videoStream ? 'el-icon-video-pause' : 'el-icon-video-play'"
                  @click="toggleCamera"
                >
                  {{ videoStream ? '停止检测' : '开始检测' }}
                </el-button>
                <el-button
                  type="success"
                  icon="el-icon-camera-solid"
                  :disabled="!videoStream"
                  @click="captureFrame"
                >
                  捕获当前帧
                </el-button>
              </el-button-group>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 识别结果面板 -->
      <transition name="el-zoom-in-top">
        <el-card v-if="resultData" class="sub-panel result-panel">
          <div slot="header" class="panel-header">
            <i class="el-icon-finished"></i>
            <span>表情分析结果</span>
            <el-tag
              :type="getEmotionTagType(resultData.dominant_emotion)"
              class="emotion-tag"
            >
              {{ resultData.dominant_emotion || '未识别' }}
            </el-tag>
          </div>
          <div class="panel-content">
            <div class="result-container">
              <img
                :src="'data:image/jpeg;base64,' + resultData.image"
                class="result-media"
                v-if="resultData.image"
                @load="handleImageLoad"
              />

              <div v-if="resultData.emotions" class="emotion-chart">
                <div
                  class="emotion-bar"
                  v-for="(value, emotion) in resultData.emotions"
                  :key="emotion"
                >
                  <div class="emotion-label">{{ emotion }}</div>
                  <el-progress
                    :percentage="Math.round(value * 100)"
                    :color="getEmotionColor(emotion)"
                    :show-text="false"
                  />
                  <div class="emotion-value">{{ (value * 100).toFixed(1) }}%</div>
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
                <el-button
                  icon="el-icon-refresh-left"
                  @click="resetDetection"
                >
                  重新检测
                </el-button>
              </div>
            </div>
          </div>
        </el-card>
      </transition>
    </div>

    <!-- 消息提示 -->
    <transition name="el-message-fade">
      <div
        v-if="message"
        class="message-box"
        :class="messageType"
      >
        <i :class="messageIcon"></i>
        <span>{{ message }}</span>
      </div>
    </transition>
  </div>
</template>

<script>
import bgLogin from '@/assets/bg-login.png';

export default {
  name: 'EmotionRecognitionView',
  data() {
    return {
      selectedImage: null,
      imagePreview: '',
      resultData: null,
      videoStream: null,
      fps: null,
      _fpsCount: 0,
      _fpsLastTime: 0,
      _fpsRafId: null,
      bgLogin,
      message: '',
      messageType: 'info',
      imageProcessing: false,
      downloading: false,
    };
  },
  computed: {
    bgStyle() {
      return {
        background: `linear-gradient(rgba(0, 0, 0, 0.7), url(${this.bgLogin}) center/cover no-repeat fixed)`,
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
    handleImageUpload(file) {
      if (file.size > 5 * 1024 * 1024) {
        this.showMessage('图片大小不能超过5MB', 'error');
        return false;
      }
      this.selectedImage = file.raw;
      this.imagePreview = URL.createObjectURL(file.raw);
      this.resultData = null;
      return false;
    },
    clearImage() {
      URL.revokeObjectURL(this.imagePreview);
      this.selectedImage = null;
      this.imagePreview = '';
    },
    async submitImage() {
      if (!this.selectedImage) {
        this.showMessage('请先选择图片', 'error');
        return;
      }

      this.imageProcessing = true;
      this.showMessage('正在分析表情...', 'info');

      const form = new FormData();
      form.append('image', this.selectedImage);

      try {
        const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
        const resp = await fetch('http://127.0.0.1:5000/api/emotion/recognize/image', {
          method: 'POST',
          headers: { Authorization: `Bearer ${jwt}` },
          body: form,
        });

        if (!resp.ok) {
          throw new Error(`请求失败: HTTP ${resp.status}`);
        }

        const data = await resp.json();
        if (!data.image) {
          throw new Error('未收到有效图片数据');
        }

        this.resultData = data;
        this.showMessage('表情分析完成', 'success');
      } catch (e) {
        console.error('分析失败:', e);
        this.showMessage(`分析失败: ${e.message}`, 'error');
        this.resultData = null;
      } finally {
        this.imageProcessing = false;
      }
    },
    async captureFrame() {
      if (!this.videoStream) {
        this.showMessage('请先开启摄像头', 'error');
        return;
      }

      this.showMessage('正在分析当前画面...', 'info');
      const video = this.$refs.video;
      const canvas = document.createElement('canvas');
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      canvas.getContext('2d').drawImage(video, 0, 0);

      canvas.toBlob(async blob => {
        const form = new FormData();
        form.append('frame', blob, 'frame.jpg');

        try {
          const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
          const resp = await fetch('http://127.0.0.1:5000/api/emotion/recognize/video', {
            method: 'POST',
            headers: { Authorization: `Bearer ${jwt}` },
            body: form,
          });

          if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
          const data = await resp.json();
          this.resultData = data;
          this.showMessage('表情分析完成', 'success');
        } catch (e) {
          console.error('分析失败:', e);
          this.showMessage('分析失败', 'error');
          this.resultData = null;
        }
      }, 'image/jpeg');
    },
    async downloadResult() {
      if (!this.resultData?.image) {
        this.showMessage('没有可下载的结果', 'error');
        return;
      }

      this.downloading = true;
      try {
        const byteString = atob(this.resultData.image);
        const ab = new ArrayBuffer(byteString.length);
        const ia = new Uint8Array(ab);

        for (let i = 0; i < byteString.length; i++) {
          ia[i] = byteString.charCodeAt(i);
        }

        const blob = new Blob([ab], { type: 'image/jpeg' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `emotion_result_${new Date().toISOString().slice(0,10)}.jpg`;
        document.body.appendChild(a);
        a.click();

        setTimeout(() => {
          document.body.removeChild(a);
          URL.revokeObjectURL(url);
          this.showMessage('下载完成', 'success');
        }, 100);
      } catch (e) {
        console.error('下载失败:', e);
        this.showMessage('下载失败', 'error');
      } finally {
        this.downloading = false;
      }
    },
    resetDetection() {
      this.resultData = null;
    },
    toggleCamera() {
      this.videoStream ? this.stopCamera() : this.startCamera();
    },
    async startCamera() {
      try {
        this.videoStream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 1280 }, height: { ideal: 720 } },
        });
        this.$refs.video.srcObject = this.videoStream;
        this.showMessage('实时检测已开启', 'success');
        this.startFPS();
      } catch (e) {
        console.error('摄像头错误:', e);
        this.showMessage(`无法访问摄像头: ${e.message}`, 'error');
      }
    },
    stopCamera() {
      if (this.videoStream) {
        this.videoStream.getTracks().forEach(t => t.stop());
        this.videoStream = null;
        this.$refs.video.srcObject = null;
        this.showMessage('实时检测已停止', 'info');
        this.stopFPS();
      }
    },
    startFPS() {
      this._fpsCount = 0;
      this._fpsLastTime = performance.now();

      const loop = now => {
        this._fpsCount++;
        const delta = now - this._fpsLastTime;

        if (delta >= 1000) {
          this.fps = Math.round((this._fpsCount * 1000) / delta);
          this._fpsCount = 0;
          this._fpsLastTime = now;
        }

        this._fpsRafId = requestAnimationFrame(loop);
      };

      this._fpsRafId = requestAnimationFrame(loop);
    },
    stopFPS() {
      cancelAnimationFrame(this._fpsRafId);
      this.fps = null;
    },
    showMessage(msg, type = 'info') {
      this.message = msg;
      this.messageType = type;
      setTimeout(() => {
        this.message = '';
      }, 3000);
    },
    getEmotionColor(emotion) {
      const colors = {
        happy: '#67C23A',
        sad: '#409EFF',
        angry: '#F56C6C',
        surprise: '#E6A23C',
        fear: '#909399',
        disgust: '#B37FEB',
        neutral: '#9E9E9E',
      };
      return colors[emotion.toLowerCase()] || '#409EFF';
    },
    getEmotionTagType(emotion) {
      const types = {
        happy: 'success',
        sad: 'info',
        angry: 'danger',
        surprise: 'warning',
        fear: '',
        disgust: 'warning',
        neutral: 'info',
      };
      return types[emotion.toLowerCase()] || 'info';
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
.emotion-view {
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
    background: linear-gradient(90deg, #FF85C0, #A18CD1);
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

    .emotion-tag {
      margin-left: auto;
      font-weight: bold;
    }
  }

  .panel-content {
    padding: 1.5rem;
  }
}

.image-panel .panel-header {
  color: #FF85C0;
}

.video-panel .panel-header {
  color: #A18CD1;
}

.result-panel {
  grid-column: 1 / -1;

  .panel-header {
    color: #5AB1EF;
  }
}

.upload-box {
  width: 100%;
  border: 2px dashed #DCDFE6;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s;

  &:hover {
    border-color: #FF85C0;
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
    color: #FF85C0;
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
  height: 250px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #F5F7FA;
}

.submit-btn {
  width: 100%;
  margin-top: 1.5rem;
  padding: 12px;
  font-size: 1rem;
  letter-spacing: 1px;
  background: linear-gradient(90deg, #FF85C0, #A18CD1);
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
    border: 2px solid #A18CD1;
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
  max-height: 400px;
  object-fit: contain;
  border-radius: 8px;
  margin-bottom: 20px;
  background: #f5f5f5;
  border: 1px solid #ebeef5;
  align-self: center;
}

.emotion-chart {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
  padding: 0 1rem;

  .emotion-bar {
    display: grid;
    grid-template-columns: 80px 1fr 60px;
    align-items: center;
    gap: 1rem;

    .emotion-label {
      font-weight: 500;
      color: #606266;
    }

    .el-progress {
      flex: 1;
    }

    .emotion-value {
      text-align: right;
      font-family: monospace;
      color: #909399;
    }
  }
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

@keyframes pulse {
  0% { opacity: 1; }
  50% { opacity: 0.5; }
  100% { opacity: 1; }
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

  .emotion-chart {
    padding: 0;
  }
}
</style>