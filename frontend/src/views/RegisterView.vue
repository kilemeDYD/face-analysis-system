<template>
  <div class="auth-container">
    <div class="auth-wrapper">
      <!-- 左侧品牌展示区 -->
      <div class="brand-section">
        <div class="brand-content">
          <img :src="cover" alt="系统封面" class="brand-cover" />
          <div class="brand-overlay">
            <h1 class="system-name">人脸识别系统</h1>
            <p class="system-description">安全可靠的智能认证平台</p>
          </div>
        </div>
      </div>

      <!-- 右侧注册表单区 -->
      <div class="form-section">
        <el-card class="register-card" shadow="hover">
          <div class="card-header">
            <img :src="logo" class="logo-img" alt="系统Logo" />
            <h2>创建新账户</h2>
            <p>加入我们的人脸识别系统</p>
          </div>

          <el-form
            ref="registerFormRef"
            :model="registerFormModel"
            :rules="rules"
            label-position="top"
          >
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="registerFormModel.username"
                placeholder="请输入3-20位用户名"
                prefix-icon="el-icon-user"
                clearable
              />
            </el-form-item>

            <el-form-item label="密码" prop="password">
              <el-input
                v-model="registerFormModel.password"
                type="password"
                placeholder="请输入6-20位密码"
                prefix-icon="el-icon-lock"
                show-password
              />
            </el-form-item>



            <el-form-item>
              <el-button
                type="primary"
                class="register-btn"
                :loading="loading"
                @click="handleRegister"
              >
                {{ loading ? '注册中...' : '立即注册' }}
              </el-button>
            </el-form-item>
          </el-form>

          <div class="error-message" v-if="errorMessage">
            <i class="el-icon-warning"></i> {{ errorMessage }}
          </div>

          <div class="login-tip">
            已有账号?
            <router-link to="/login">直接登录</router-link>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
// import axios from 'axios'    // 如果要调用真实 API

import cover from '@/assets/fengmian.png'
import logo from '@/assets/logo.png'

// —— 数据和引用分离 ——
const registerFormModel = ref({
  username: '',
  password: '',
  email: ''
})
const registerFormRef = ref(null)

const loading = ref(false)
const errorMessage = ref('')
const router = useRouter()

// 校验函数
const validateUsername = (rule, value, callback) => {
  if (!value) return callback(new Error('用户名不能为空'))
  if (value.length < 3 || value.length > 20)
    return callback(new Error('长度在3到20个字符'))
  callback()
}

const validatePassword = (rule, value, callback) => {
  if (!value) return callback(new Error('密码不能为空'))
  if (value.length < 6 || value.length > 20)
    return callback(new Error('长度在6到20个字符'))
  callback()
}

const rules = {
  username: [{ validator: validateUsername, trigger: 'blur' }],
  password: [{ validator: validatePassword, trigger: 'blur' }],
  email: [
    // 可选字段，仅做格式校验；如需必填再加 required: true
    { type: 'email', message: '请输入正确的邮箱格式', trigger: ['blur', 'change'] }
  ]
}

// —— 提交前先校验 ——
const handleRegister = () => {
  registerFormRef.value.validate(async valid => {
    if (!valid) return  // 校验未通过直接返回

    loading.value = true
    errorMessage.value = ''

    try {
      // 如果是调用真正后端：
      // const res = await axios.post('/api/auth/register', registerFormModel.value)
      // if (!res.data.success) throw new Error(res.data.message)

      // 模拟异步请求
      await new Promise(r => setTimeout(r, 1500))

      // 注册成功，跳转登录
      router.push('/login')
    } catch (err) {
      // 捕获后端返回或网络错误
      errorMessage.value = err.message || '注册失败，请稍后重试'
      console.error('注册错误', err)
    } finally {
      loading.value = false
    }
  })
}
</script>

<style lang="scss" scoped>
.auth-container {
  height: 100vh;
  display: flex;
  background-color: #f0f2f5;
  overflow: hidden;
}

.auth-wrapper {
  display: flex;
  width: 100%;
  height: 100%;
}

/* 左侧品牌区域 */
.brand-section {
  flex: 1;
  position: relative;
  overflow: hidden;

  .brand-cover {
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
    background: rgba(0, 0, 0, 0.4);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    color: white;
    padding: 2rem;
    text-align: center;

    .system-name {
      font-size: 2rem;
      font-weight: 600;
      margin-bottom: 1rem;
      text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }

    .system-description {
      font-size: 1.1rem;
      opacity: 0.9;
    }
  }

  &:hover .brand-cover {
    transform: scale(1.03);
  }
}

/* 右侧注册表单 */
.form-section {
  width: 480px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;

  .register-card {
    width: 100%;
    border: none;
    background: transparent;

    .card-header {
      text-align: center;
      margin-bottom: 2rem;

      .logo-img {
        width: 80px;
        height: 80px;
        margin-bottom: 1rem;
        transition: transform 0.3s ease;

        &:hover {
          transform: scale(1.05);
        }
      }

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

    :deep(.el-form-item__label) {
      padding-bottom: 4px;
      font-weight: 500;
    }

    .register-btn {
      width: 100%;
      height: 48px;
      font-size: 1rem;
      margin-top: 10px;
      transition: all 0.3s;

      &:hover {
        opacity: 0.9;
      }
    }

    .error-message {
      color: #f56c6c;
      font-size: 0.9rem;
      text-align: center;
      margin-top: 1rem;
      display: flex;
      align-items: center;
      justify-content: center;

      i {
        margin-right: 6px;
        font-size: 1.1rem;
      }
    }

    .login-tip {
      text-align: center;
      margin-top: 1.5rem;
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

      .system-name {
        font-size: 1.5rem;
      }

      .system-description {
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

    .register-card {
      box-shadow: none;
    }
  }
}
</style>