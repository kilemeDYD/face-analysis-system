<template>
  <div class="agegender-view" :style="bgStyle">
    <div class="header">
      <h1>年龄与性别识别系统</h1>
      <div class="status-indicator">
        <span :class="['status-dot', liveActive ? 'active' : 'inactive']"></span>
        <span>{{ liveActive ? '实时检测中' : '待机状态' }}</span>
      </div>
    </div>

    <div class="panel-wrapper">
      <!-- 图片识别面板 -->
      <el-card class="sub-panel image-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-picture-outline"></i>
          <span>图片识别</span>
        </div>
        <div class="panel-content">
          <div class="upload-container">
            <el-upload
              class="upload-box"
              action=""
              :auto-upload="false"
              :show-file-list="false"
              :on-change="handleFileChange"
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
              <div v-if="previewImage" class="preview-container">
                <div class="preview-header">
                  <span>图片预览</span>
                  <el-button size="mini" @click="clearImage">清除</el-button>
                </div>
                <img
                  :src="previewImage"
                  class="preview-img"
                  @dblclick="fullscreen('img')"
                />
              </div>
            </transition>
          </div>

          <el-button
            class="submit-btn"
            type="primary"
            :disabled="!selectedFile"
            :loading="imageProcessing"
            @click="submitImage"
          >
            <i class="el-icon-search"></i>
            <span>开始识别</span>
          </el-button>
        </div>
      </el-card>

      <!-- 视频识别面板 -->
      <el-card class="sub-panel video-panel">
        <div slot="header" class="panel-header">
          <i class="el-icon-video-camera"></i>
          <span>实时识别</span>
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

      <!-- 识别结果面板 -->
      <transition name="el-zoom-in-top">
        <el-card v-if="results.length" class="sub-panel result-panel">
          <div slot="header" class="panel-header">
            <i class="el-icon-finished"></i>
            <span>识别结果</span>
            <div class="summary-tag">
              共识别到 {{ results.length }} 人
            </div>
          </div>
          <div class="panel-content">
            <div class="result-container">
              <div class="result-grid">
                <div v-for="(person, index) in results" :key="index" class="result-item">

                  <div class="person-info">
                    <div class="info-row">
                      <span class="info-label">性别：</span>
                      <el-tag :type="person.gender === '男' ? 'primary' : 'danger'" size="small">
                        {{ person.gender }}
                      </el-tag>
                    </div>
                    <div class="info-row">
                      <span class="info-label">年龄：</span>
                      <el-tag type="info" size="small">
                        {{ person.age }} 岁
                      </el-tag>
                    </div>
                  </div>
                </div>
              </div>

              <div class="result-actions">
                <el-button
                  type="primary"
                  icon="el-icon-download"
                  @click="downloadResults"
                  :loading="downloading"
                >
                  下载全部结果
                </el-button>
                <el-button
                  icon="el-icon-delete"
                  @click="clearResults"
                >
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
import bgLogin from '@/assets/bg-login.png'

export default {
  name: 'AgeGenderView',
  data() {
    return {
      selectedFile: null,
      previewImage: '',
      results: [],
      message: '',
      bgLogin,
      videoStream: null,
      liveActive: false,
      fps: null,
      _fpsCount: 0,
      _fpsLast: 0,
      _raf: null,
      imageProcessing: false,
      downloading: false,
      messageType: 'info'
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
      if (file.size > 5 * 1024 * 1024) {
        this.showMessage('图片大小不能超过5MB', 'error')
        return false
      }
      this.selectedFile = file.raw
      this.previewImage = URL.createObjectURL(file.raw)
      this.results = []
      return false
    },
    clearImage() {
      URL.revokeObjectURL(this.previewImage)
      this.selectedFile = null
      this.previewImage = ''
    },
    clearResults() {
      this.results = []
    },
    async submitImage() {
      if (!this.selectedFile) {
        this.showMessage('请先选择图片', 'error')
        return
      }
      this.imageProcessing = true
      this.showMessage('正在分析图片...', 'info')
      const form = new FormData()
      form.append('file', this.selectedFile)
      try {
      const jwt = localStorage.getItem('jwtToken') || localStorage.getItem('token');
        const resp = await fetch('http://127.0.0.1:5000/api/age_gender/predict/image', {
          method: 'POST',
          headers: { Authorization: `Bearer ${jwt}` },
          body: form
        })
        if (!resp.ok) throw new Error(`请求失败: HTTP ${resp.status}`)
        const data = await resp.json()
        if (!data.data || !data.data.length) {
          throw new Error('未识别到人脸')
        }
        this.results = data.data.map(p => ({
          age: p.age,
          gender: p.gender,
          url: 'data:image/jpeg;base64,' + p.image
        }))
        this.showMessage(`成功识别到 ${this.results.length} 人`, 'success')
      } catch (e) {
        console.error('分析失败:', e)
        this.showMessage(`分析失败: ${e.message}`, 'error')
        this.results = []
      } finally {
        this.imageProcessing = false
      }
    },
    toggleCamera() {
      if (this.liveActive) {
        this.stopCamera()
      } else {
        this.startCamera()
      }
    },
    async startCamera() {
      try {
        this.videoStream = await navigator.mediaDevices.getUserMedia({
          video: { width: { ideal: 1280 }, height: { ideal: 720 } }
        })
        this.$refs.video.srcObject = this.videoStream
        this.liveActive = true
        this.showMessage('实时检测已开启', 'success')
        this.startFPS()
      } catch (e) {
        console.error('摄像头错误:', e)
        this.showMessage(`无法访问摄像头: ${e.message}`, 'error')
      }
    },
    stopCamera() {
      if (this.liveActive) {
        this.videoStream.getTracks().forEach(t => t.stop())
        this.videoStream = null
        this.liveActive = false
        this.showMessage('实时检测已停止', 'info')
        this.stopFPS()
      }
    },
    captureFrame() {
      if (!this.liveActive) {
        this.showMessage('请先开启摄像头', 'error')
        return
      }
      this.showMessage('正在分析当前画面...', 'info')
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
          const resp = await fetch('http://127.0.0.1:5000/api/age_gender/predict/image', {
            method: 'POST',
            headers: { Authorization: `Bearer ${jwt}` },
            body: form
          })
          if (!resp.ok) throw new Error(`HTTP ${resp.status}`)
          const data = await resp.json()
          this.results = data.data.map(p => ({
            age: p.age,
            gender: p.gender,
            url: 'data:image/jpeg;base64,' + p.image
          }))
          this.showMessage(`成功识别到 ${this.results.length} 人`, 'success')
        } catch (e) {
          console.error(e)
          this.showMessage('分析失败', 'error')
          this.results = []
        }
      }, 'image/jpeg')
    },
    async downloadResults() {
      if (!this.results.length) {
        this.showMessage('没有可下载的结果', 'error')
        return
      }
      this.downloading = true
      try {
        for (let i = 0; i < this.results.length; i++) {
          const person = this.results[i]
          const byteString = atob(person.url.split(',')[1])
          const ab = new ArrayBuffer(byteString.length)
          const ia = new Uint8Array(ab)
          for (let j = 0; j < byteString.length; j++) {
            ia[j] = byteString.charCodeAt(j)
          }
          const blob = new Blob([ab], { type: 'image/jpeg' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = `person_${i+1}_${person.gender}_${person.age}.jpg`
          document.body.appendChild(a)
          a.click()
          setTimeout(() => {
            document.body.removeChild(a)
            URL.revokeObjectURL(url)
          }, 100)
        }
        this.showMessage('下载完成', 'success')
      } catch (e) {
        console.error('下载失败:', e)
        this.showMessage('下载失败', 'error')
      } finally {
        this.downloading = false
      }
    },
    startFPS() {
      this._fpsCount = 0
      this._fpsLast = performance.now()
      const tick = now => {
        this._fpsCount++
        const delta = now - this._fpsLast
        if (delta >= 1000) {
          this.fps = Math.round(this._fpsCount * 1000 / delta)
          this._fpsCount = 0
          this._fpsLast = now
        }
        this._raf = requestAnimationFrame(tick)
      }
      this._raf = requestAnimationFrame(tick)
    },
    stopFPS() {
      cancelAnimationFrame(this._raf)
      this.fps = null
    },
    async fullscreen(type) {
      let el
      if (type === 'video') {
        el = this.$refs.video
      } else if (type === 'img') {
        el = this.$el.querySelector('.preview-img')
      }
      if (!el) return
      try {
        if (el.requestFullscreen) {
          await el.requestFullscreen()
        } else if (el.webkitRequestFullscreen) {
          await el.webkitRequestFullscreen()
        }
      } catch (e) {
        console.error('全屏失败:', e)
      }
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
    if (this.previewImage) {
      URL.revokeObjectURL(this.previewImage)
    }
  }
}
</script>


<style scoped lang="scss">
.agegender-view {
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
    background: linear-gradient(90deg, #5AB1EF, #A18CD1);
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

    .summary-tag {
      margin-left: auto;
      font-size: 0.9rem;
      color: #5AB1EF;
      font-weight: bold;
    }
  }

  .panel-content {
    padding: 1.5rem;
  }
}

.image-panel .panel-header {
  color: #5AB1EF;
}

.video-panel .panel-header {
  color: #A18CD1;
}

.result-panel {
  grid-column: 1 / -1;

  .panel-header {
    color: #FF85C0;
  }
}

.upload-container {
  margin-bottom: 1.5rem;
}

.upload-box {
  width: 100%;
  border: 2px dashed #DCDFE6;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s;

  &:hover {
    border-color: #5AB1EF;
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
    color: #5AB1EF;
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

.preview-img {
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
  background: linear-gradient(90deg, #5AB1EF, #A18CD1);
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

.video-preview {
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

.result-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 1.5rem;
}

.result-item {
  display: flex;
  flex-direction: column;
  gap: 0.8rem;
  padding: 1rem;
  background: #F5F7FA;
  border-radius: 8px;
}

.result-thumb {
  width: 100%;
  height: 150px;
  object-fit: cover;
  border-radius: 6px;
  cursor: pointer;
  transition: transform 0.3s;

  &:hover {
    transform: scale(1.03);
  }
}

.person-info {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.info-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.info-label {
  font-size: 0.9rem;
  color: #606266;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 1rem;
  margin-top: 1rem;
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

  .result-grid {
    grid-template-columns: 1fr 1fr;
  }
}

@media (max-width: 480px) {
  .result-grid {
    grid-template-columns: 1fr;
  }
}
</style>