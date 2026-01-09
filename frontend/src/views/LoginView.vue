<template>
  <div class="auth-container">
    <div class="auth-wrapper">
      <!-- 左侧封面插画 -->
      <div class="brand-section">
        <img :src="cover" alt="系统封面" class="cover-img" />
        <div class="brand-overlay">
          <h1 class="system-title">人脸识别系统</h1>

        </div>
      </div>

      <!-- 右侧登录区 -->
      <div class="form-section">
        <!-- 顶部logo -->
        <div class="logo-container">
          <img :src="logo" alt="系统Logo" class="logo-img" />
        </div>

        <el-card class="login-card" shadow="hover">
          <div class="card-header">
            <h2>欢迎登录</h2>
            <p>请输入您的账号密码</p>
          </div>

          <el-form :model="loginForm" :rules="rules" ref="loginForm">
            <el-form-item prop="username">
              <el-input
                v-model="loginForm.username"
                placeholder="请输入用户名"
                prefix-icon="el-icon-user"
                clearable
              />
            </el-form-item>

            <el-form-item prop="password">
              <el-input
                v-model="loginForm.password"
                type="password"
                placeholder="请输入密码"
                prefix-icon="el-icon-lock"
                show-password
                @keyup.enter.native="handleLogin"
              />
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                class="login-btn"
                :loading="loading"
                @click="handleLogin"
              >
                {{ loading ? '登录中...' : '登 录' }}
              </el-button>
            </el-form-item>
          </el-form>





          <div class="register-tip">
            还没有账号? <router-link to="/register">立即注册</router-link>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script>
import cover from '@/assets/fengmian.png'
import logo from '@/assets/logo.png'

export default {
  name: 'LoginPage',
  data() {
    return {
      cover,
      logo,
      loginForm: { username: '', password: '' },
      rememberMe: false,
      loading: false,
      rules: {
        username: [
          { required: true, message: '请输入用户名', trigger: 'blur' },
          { min: 3, max: 20, message: '长度在 3 到 20 个字符', trigger: 'blur' }
        ],
        password: [
          { required: true, message: '请输入密码', trigger: 'blur' },
          { min: 6, max: 20, message: '长度在 6 到 20 个字符', trigger: 'blur' }
        ]
      }
    }
  },
  methods: {
  handleLogin() {
    this.$refs.loginForm.validate(async valid => {
      if (!valid) return;
      this.loading = true;
      try {
        //发起登录请求
        const resp = await fetch('http://127.0.0.1:5000/api/auth/login', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            username: this.loginForm.username,
            password: this.loginForm.password,
            rememberMe: this.rememberMe
          })
        });
        if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
        const data = await resp.json();
        // 后端返回 token
        if (data.access_token) {
          localStorage.setItem('jwtToken', data.access_token);
          // 跳转首页
          this.$router.push({ path: '/home' });
        } else {
          throw new Error(data.message || '登录失败');
        }
      } catch (err) {
        this.$message.error(err.message);
      } finally {
        this.loading = false;
      }
    });
  }
}
}
</script>

<style lang="scss" scoped>
.auth-container {
  height: 100vh;
  display: flex;
  background: #f0f2f5;
  overflow: hidden;
}

.auth-wrapper {
  display: flex;
  width: 100%;
  height: 100%;
}

/* 左侧封面区域 */
.brand-section {
  flex: 1;
  position: relative;
  overflow: hidden;

  .cover-img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.5s ease;
  }

  .brand-overlay {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0, 0, 0, 0.3);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    color: white;
    padding: 2rem;

    .system-title {
      font-size: 2rem;
      font-weight: 600;
      margin-bottom: 1rem;
      text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }

    .system-desc {
      font-size: 1.2rem;
      opacity: 0.9;
    }
  }

  &:hover .cover-img {
    transform: scale(1.03);
  }
}

/* 右侧登录区域 */
.form-section {
  width: 480px;
  background: #fff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  box-shadow: -2px 0 10px rgba(0, 0, 0, 0.05);

  .logo-container {
    margin-bottom: 2rem;

    .logo-img {
      width: 100px;
      height: auto;
      transition: transform 0.3s ease;

      &:hover {
        transform: scale(1.05);
      }
    }
  }

  .login-card {
    width: 100%;
    max-width: 400px;
    border: none;
    background: transparent;

    .card-header {
      text-align: center;
      margin-bottom: 2rem;

      h2 {
        font-size: 1.5rem;
        color: #333;
        margin-bottom: 0.5rem;
      }

      p {
        color: #999;
        font-size: 0.9rem;
      }
    }

    .login-btn {
      width: 100%;
      height: 48px;
      font-size: 1rem;
      margin-top: 10px;
      transition: all 0.3s;

      &:hover {
        opacity: 0.9;
      }
    }

    .form-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin: 1rem 0;

      .forgot-link {
        color: #666;
        font-size: 0.9rem;
        text-decoration: none;
        transition: color 0.3s;

        &:hover {
          color: #409EFF;
        }
      }
    }

    .social-login {
      margin: 1.5rem 0;

      .divider {
        position: relative;
        text-align: center;
        color: #999;
        margin: 1.5rem 0;

        &::before,
        &::after {
          content: '';
          position: absolute;
          top: 50%;
          width: 30%;
          height: 1px;
          background: #eee;
        }

        &::before {
          left: 0;
        }

        &::after {
          right: 0;
        }
      }

      .social-icons {
        display: flex;
        justify-content: center;
        gap: 1.5rem;

        .social-icon {
          font-size: 1.5rem;
          color: #666;
          cursor: pointer;
          transition: all 0.3s;

          &:hover {
            color: #409EFF;
            transform: scale(1.2);
          }
        }
      }
    }

    .register-tip {
      text-align: center;
      color: #666;
      font-size: 0.9rem;

      a {
        color: #409EFF;
        text-decoration: none;
        transition: text-decoration 0.3s;

        &:hover {
          text-decoration: underline;
        }
      }
    }
  }
}

/* 响应式设计 */
@media (max-width: 992px) {
  .auth-wrapper {
    flex-direction: column;
  }

  .brand-section {
    height: 200px;
    flex: none;

    .brand-overlay {
      padding: 1rem;

      .system-title {
        font-size: 1.5rem;
      }

      .system-desc {
        font-size: 1rem;
      }
    }
  }

  .form-section {
    width: 100%;
    padding: 1.5rem;
    flex: 1;
    overflow-y: auto;
  }
}

@media (max-width: 576px) {
  .form-section {
    padding: 1rem;

    .login-card {
      box-shadow: none;
    }
  }
}
</style>