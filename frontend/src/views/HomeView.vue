<template>
  <div class="home-container" :style="bgStyle">
    <!-- 顶栏导航 -->
    <nav class="app-navbar">
      <div class="navbar-brand">
        <img :src="logo" alt="系统Logo" class="navbar-logo" />
        <span class="navbar-title">人脸识别系统</span>
      </div>

      <div class="navbar-user">
        <el-dropdown>
          <div class="user-profile">
            <el-avatar :size="36" :src="userAvatar" class="user-avatar">
              <i class="el-icon-user-solid"></i>
            </el-avatar>
            <span class="username">{{ username }}</span>
            <i class="el-icon-arrow-down"></i>
          </div>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="goTo('/profile')">
                <i class="el-icon-user"></i>个人中心
              </el-dropdown-item>
              <el-dropdown-item @click="goTo('/settings')">
                <i class="el-icon-setting"></i>系统设置
              </el-dropdown-item>
              <el-dropdown-item divided @click="logout">
                <i class="el-icon-switch-button"></i>退出登录
              </el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </nav>

    <!-- 主内容区 -->
    <main class="main-content">
      <div class="hero-section">
        <h1 class="hero-title">智能人脸分析平台</h1>
        <p class="hero-subtitle">基于深度学习的人脸识别与分析系统</p>
      </div>

      <div class="feature-grid">
        <el-card
          v-for="(feature, index) in features"
          :key="index"
          class="feature-card"
          shadow="hover"
          :body-style="{ padding: '0px' }"
          @click="goTo(feature.path)"
        >
          <div class="card-icon" :style="{ backgroundColor: feature.color }">
            <i :class="feature.icon"></i>
          </div>
          <div class="card-content">
            <h3>{{ feature.title }}</h3>
            <p>{{ feature.description }}</p>
          </div>
        </el-card>
      </div>
    </main>
  </div>
</template>

<script>
import logo from 'E:/python lib/face-analysis-system/frontend/src/assets/logo.png'
import defaultAvatar from 'E:/python lib/face-analysis-system/frontend/src/assets/default-avatar.png'
import bgImage from 'E:/python lib/face-analysis-system/frontend/src/assets/home-bg.png'

export default {
  name: 'HomeView',
  data() {
    return {
      logo,
      bgImage,
      defaultAvatar,
      username: localStorage.getItem('username') || 'DYD',
      features: [
        {
          title: '人脸检测',
          description: '实时检测图像中的人脸',
          icon: 'el-icon-camera',
          path: '/face-detect',
          color: '#FF9A9E'
        },
        {
          title: '表情识别',
          description: '分析人脸表情情绪',
          icon: 'el-icon-data-line',
          path: '/emotion',
          color: '#FAD0C4'
        },
        {
          title: '年龄性别',
          description: '预测年龄和性别',
          icon: 'el-icon-user',
          path: '/age-gender',
          color: '#A18CD1'
        },
        {
          title: '关键点提取',
          description: '提取面部特征点',
          icon: 'el-icon-map-location',
          path: '/face-keypoints',
          color: '#FBC2EB'
        },
        {
          title: '视频追踪',
          description: '实时视频人脸追踪',
          icon: 'el-icon-video-camera',
          path: '/video-analysis',
          color: '#FFC3A0'
        },
        {
          title: '历史记录',
          description: '查看分析记录',
          icon: 'el-icon-notebook-2',
          path: '/history',
          color: '#96E6A1'
        }
      ]
    }
  },
  computed: {
    bgStyle() {
      return {
        background: `linear-gradient(rgba(0, 0, 0, 0.5), rgba(0, 0, 0, 0.5)), url(${this.bgImage})`,
        backgroundSize: 'cover',
        backgroundPosition: 'center',
        backgroundAttachment: 'fixed'
      }
    },
    userAvatar() {
      return localStorage.getItem('avatar') || this.defaultAvatar
    }
  },
  methods: {
    goTo(path) {
      this.$router.push(path)
    },
    logout() {
      localStorage.removeItem('username')
      localStorage.removeItem('avatar')
      this.$router.replace('/login')
    }
  }
}
</script>

<style lang="scss" scoped>
.home-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  color: #fff;
}

.app-navbar {
  height: 60px;
  padding: 0 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);

  .navbar-brand {
    display: flex;
    align-items: center;

    .navbar-logo {
      height: 36px;
      margin-right: 12px;
    }

    .navbar-title {
      font-size: 1.2rem;
      font-weight: 600;
    }
  }

  .navbar-user {
    .user-profile {
      display: flex;
      align-items: center;
      cursor: pointer;
      transition: all 0.3s;
      padding: 6px 12px;
      border-radius: 20px;

      &:hover {
        background: rgba(255, 255, 255, 0.1);
      }

      .user-avatar {
        margin-right: 8px;
        background: linear-gradient(45deg, #409EFF, #79c8f0);
      }

      .username {
        margin-right: 6px;
        font-size: 0.9rem;
      }
    }
  }
}

.main-content {
  flex: 1;
  padding: 2rem;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.hero-section {
  text-align: center;
  margin: 2rem 0 3rem;

  .hero-title {
    font-size: 2.5rem;
    font-weight: 600;
    margin-bottom: 1rem;
    background: linear-gradient(90deg, #FF9A9E, #FAD0C4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }

  .hero-subtitle {
    font-size: 1.1rem;
    color: rgba(255, 255, 255, 0.8);
    max-width: 600px;
    margin: 0 auto;
  }
}

.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 24px;
  width: 100%;
  max-width: 1200px;

  .feature-card {
    background: rgba(255, 255, 255, 0.1);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    border-radius: 12px;
    overflow: hidden;
    transition: all 0.3s ease;
    cursor: pointer;

    &:hover {
      transform: translateY(-8px);
      box-shadow: 0 12px 24px rgba(0, 0, 0, 0.3);
      border-color: rgba(255, 255, 255, 0.4);
    }

    .card-icon {
      height: 120px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: white;

      i {
        font-size: 3rem;
      }
    }

    .card-content {
      padding: 1.5rem;

      h3 {
        font-size: 1.2rem;
        margin-bottom: 0.5rem;
        color: white;
      }

      p {
        color: rgba(255, 255, 255, 0.7);
        font-size: 0.9rem;
        line-height: 1.5;
      }
    }
  }
}

/* 响应式设计 */
@media (max-width: 768px) {
  .app-navbar {
    padding: 0 1rem;

    .navbar-title {
      display: none;
    }
  }

  .hero-section {
    margin: 1rem 0 2rem;

    .hero-title {
      font-size: 2rem;
    }
  }

  .feature-grid {
    grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
    gap: 16px;
  }
}

@media (max-width: 480px) {
  .feature-grid {
    grid-template-columns: 1fr;
  }
}
</style>