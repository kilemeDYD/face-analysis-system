<template>
  <div class="face-detection-view" :style="bgStyle" tabindex="0">
    <div class="header">
      <h1>人脸识别分析系统</h1>
      <div class="status-indicator">
        <span :class="['status-dot', videoStream ? 'active' : 'inactive']"></span>
        <span>{{ videoStream ? '摄像头已连接' : '摄像头未连接' }}</span>
      </div>
    </div>

    <div class="panel-wrapper">
      <!-- 图片检测 -->
      <el-card class="sub-panel upload-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-picture"></i>
          <span>图片检测</span>
        </div>
        <div class="panel-content">
          <el-upload
            class="upload-box"
            action=""
            :auto-upload="false"
            :show-file-list="false"
            :on-change="handleFileChange"
            drag
          >
            <div class="upload-area">
              <i class="el-icon-upload cloud-icon"></i>
              <div class="upload-text">拖拽图片到此处或<br>点击选择文件</div>
              <div class="upload-hint">支持 JPG/PNG 格式</div>
            </div>
          </el-upload>

          <transition name="el-fade-in">
            <div v-if="selectedPreview" class="preview-container">
              <div class="preview-header">
                <span>图片预览</span>
                <el-button size="mini" @click="clearImage">清除</el-button>
              </div>
              <el-image
                :src="selectedPreview"
                class="preview-media"
                fit="contain"
                :preview-src-list="[selectedPreview]"
              />
            </div>
          </transition>

          <el-button
            class="submit-btn"
            type="primary"
            :disabled="!selectedImage"
            :loading="imageLoading"
            @click="submitImage"
          >
            <i class="el-icon-search"></i>
            <span>开始检测</span>
          </el-button>
        </div>
      </el-card>

      <!-- 视频检测 -->
      <el-card class="sub-panel video-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-video-camera"></i>
          <span>实时检测</span>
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
                  {{ videoStream ? '停止' : '开启' }}
                </el-button>
                <el-button
                  type="success"
                  icon="el-icon-camera-solid"
                  :disabled="!videoStream"
                  @click="captureVideoFrame"
                >
                  捕获
                </el-button>
                <el-button
                  type="info"
                  icon="el-icon-download"
                  :disabled="!videoStream"
                  @click="downloadSnapshot"
                >
                  快照
                </el-button>
              </el-button-group>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 检测结果 -->
      <transition name="el-zoom-in-top">
        <el-card v-if="resultImage" class="sub-panel result-panel">
          <div slot="header" class="panel-header">
            <i class="el-icon-finished"></i>
            <span>检测结果</span>
          </div>
          <div class="panel-content">
            <div class="result-container">
              <el-image
                :src="resultImage"
                class="result-media"
                fit="contain"
                :preview-src-list="[resultImage]"
              />
              <div class="result-actions">
                <el-button
                  type="primary"
                  icon="el-icon-download"
                  @click="downloadResult"
                >
                  下载结果
                </el-button>
                <el-button
                  icon="el-icon-delete"
                  @click="resultImage = ''"
                >
                  清除结果
                </el-button>
              </div>
            </div>
          </div>
        </el-card>
      </transition>
    </div>

    <transition name="el-message-fade">
      <div v-if="message" class="message-box" :class="messageType">
        <i :class="messageIcon"></i>
        <span>{{ message }}</span>
      </div>
    </transition>
  </div>
</template>

<script>
import bgLogin from '@/assets/bg-login.png'

export default {
  name: 'FaceDetectionView',
  data() {
    return {
      selectedImage: null,
      selectedPreview: '',
      resultImage: '',
      videoStream: null,
      bgLogin,
      message: '',
      messageType: 'info',
      fps: null,
      _fpsCount: 0,
      _fpsLastTime: 0,
      _fpsRafId: null,
      imageLoading: false
    }
  },
  computed: {
    bgStyle() {
      return {
        background: `linear-gradient(rgba(0, 0, 0, 0.7), url(${this.bgLogin}) center/cover no-repeat fixed)`
      }
    },
    messageIcon() {
      return {
        'info': 'el-icon-info',
        'success': 'el-icon-success',
        'error': 'el-icon-error'
      }[this.messageType]
    }
  },
  methods: {
    handleFileChange(file) {
      if (!file.raw.type.match('image.*')) {
        this.showMessage('请选择有效的图片文件', 'error')
        return false
      }
      this.selectedImage = file.raw
      this.selectedPreview = URL.createObjectURL(file.raw)
      this.resultImage = ''
    },
    clearImage() {
      URL.revokeObjectURL(this.selectedPreview)
      this.selectedImage = null
      this.selectedPreview = ''
    },
    async submitImage() {
      if (!this.selectedImage) {
        this.showMessage('请先选择图片', 'error')
        return
      }
      this.imageLoading = true
      this.showMessage('正在分析图片...', 'info')
      const form = new FormData()
      form.append('file', this.selectedImage)
      try {
      const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
        const resp = await fetch('http://127.0.0.1:5000/api/face/detect/image', {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${jwt
            }`
          },
          body: form
        })
        if (!resp.ok) {
          throw new Error(`请求失败: HTTP ${resp.status}`)
        }
        const blob = await resp.blob()
        this.resultImage = URL.createObjectURL(blob)
        this.showMessage('分析完成', 'success')
      } catch (e) {
        console.error('检测失败:', e)
        this.showMessage(`分析失败: ${e.message}`, 'error')
      } finally {
        this.imageLoading = false
      }
    },
    toggleCamera() {
      if (this.videoStream) {
        this.stopCamera()
      } else {
        this.startCamera()
      }
    },
    async startCamera() {
      try {
        this.videoStream = await navigator.mediaDevices.getUserMedia({
          video: {
            width: { ideal: 1280 },
            height: { ideal: 720 }
          }
        })
        this.$refs.video.srcObject = this.videoStream
        this.showMessage('摄像头已开启', 'success')
        this.startFPS()
      } catch (e) {
        console.error('摄像头错误:', e)
        this.showMessage(`无法访问摄像头: ${e.message}`, 'error')
      }
    },
    stopCamera() {
      if (this.videoStream) {
        this.videoStream.getTracks().forEach(t => t.stop())
        this.videoStream = null
        this.$refs.video.srcObject = null
        this.showMessage('摄像头已关闭', 'info')
        this.stopFPS()
      }
    },
    captureVideoFrame() {
      if (!this.videoStream) {
        this.showMessage('请先开启摄像头', 'error')
        return
      }
      this.showMessage('正在捕获并分析画面...', 'info')
      const video = this.$refs.video
      const canvas = document.createElement('canvas')
      canvas.width = video.videoWidth
      canvas.height = video.videoHeight
      canvas.getContext('2d').drawImage(video, 0, 0)
      canvas.toBlob(async blob => {
        const form = new FormData()
        form.append('file', blob, 'frame.jpg')
        try {
          const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
          const resp = await fetch('http://127.0.0.1:5000/api/face/detect/video', {
            method: 'POST',
            headers: {
              Authorization: `Bearer ${jwt}`
            },
            body: form
          })
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
          const blob2 = await resp.blob()
          this.resultImage = URL.createObjectURL(blob2)
          this.showMessage('分析完成', 'success')
        } catch (e) {
          console.error('检测失败:', e)
          this.showMessage('分析失败', 'error')
        }
      }, 'image/jpeg')
    },
    downloadResult() {
      if (!this.resultImage) return
      const a = document.createElement('a')
      a.href = this.resultImage
      a.download = `face_detection_${new Date().toISOString().slice(0,10)}.png`
      a.click()
      this.showMessage('结果已下载', 'success')
    },
    startFPS() {
      this._fpsCount = 0
      this._fpsLastTime = performance.now()
      const loop = now => {
        this._fpsCount++
        const delta = now - this._fpsLastTime
        if (delta >= 1000) {
          this.fps = Math.round((this._fpsCount * 1000) / delta)
          this._fpsCount = 0
          this._fpsLastTime = now
        }
        this._fpsRafId = requestAnimationFrame(loop)
      }
      this._fpsRafId = requestAnimationFrame(loop)
    },
    stopFPS() {
      cancelAnimationFrame(this._fpsRafId)
      this.fps = null
    },
    showMessage(msg, type = 'info') {
      this.message = msg
      this.messageType = type
      setTimeout(() => {
        this.message = ''
      }, 3000)
    }
  },
  beforeUnmount() {
    this.stopCamera()
    this.stopFPS()
    if (this.selectedPreview) {
      URL.revokeObjectURL(this.selectedPreview)
    }
    if (this.resultImage) {
      URL.revokeObjectURL(this.resultImage)
    }
  }
}
</script>


<style scoped lang="scss">
.face-detection-view {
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

  &:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 24px rgba(0, 0, 0, 0.25);
  }

  .panel-header {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    font-size: 1.1rem;
    font-weight: 500;
    padding: 1rem 1.5rem;
    color: #303133;
    border-bottom: 1px solid #EBEEF5;

    i {
      font-size: 1.2rem;
    }
  }

  .panel-content {
    padding: 1.5rem;
  }
}

.upload-panel {
  background: rgba(255, 255, 255, 0.9);

  .panel-header {
    color: #409EFF;
  }
}

.video-panel {
  background: rgba(255, 255, 255, 0.9);

  .panel-header {
    color: #E6A23C;
  }
}

.result-panel {
  background: rgba(255, 255, 255, 0.9);
  grid-column: 1 / -1;

  .panel-header {
    color: #67C23A;
  }
}

.upload-box {
  width: 100%;
  border: 2px dashed #DCDFE6;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s;

  &:hover {
    border-color: #409EFF;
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
    color: #409EFF;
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
  height: 350px;
  background: #F5F7FA;
  border-radius: 8px;
  overflow: hidden;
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