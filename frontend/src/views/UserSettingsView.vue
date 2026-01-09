<template>
  <div class="settings-page">
    <h2 class="page-title">系统设置</h2>

    <!-- 修改昵称 -->
    <el-card class="setting-card">
      <template #header>
        <i class="el-icon-user"></i><span>修改昵称</span>
      </template>
      <el-form>
        <el-form-item>
          <el-input v-model="nickname" placeholder="请输入新昵称" clearable />
        </el-form-item>
        <el-button type="primary" @click="updateNickname" :loading="nicknameLoading">
          保存昵称
        </el-button>
      </el-form>
    </el-card>

    <!-- 修改密码 -->
    <el-card class="setting-card">
      <template #header>
        <i class="el-icon-lock"></i><span>修改密码</span>
      </template>
      <el-form>
        <el-form-item>
          <el-input v-model="oldPassword" type="password" placeholder="当前密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-input v-model="newPassword" type="password" placeholder="新密码" show-password />
        </el-form-item>
        <el-form-item>
          <el-input v-model="confirmPassword" type="password" placeholder="确认新密码" show-password />
        </el-form-item>
        <el-button type="warning" @click="changePassword" :loading="passwordLoading">
          修改密码
        </el-button>
      </el-form>
    </el-card>

    <!-- 退出登录 -->
    <el-card class="setting-card danger-card">
      <template #header>
        <i class="el-icon-switch-button"></i><span>账户操作</span>
      </template>
      <el-button type="danger" @click="logout" icon="el-icon-switch-button">退出登录</el-button>
    </el-card>
  </div>
</template>

<script>
import axios from 'axios'
export default {
  name: 'SettingsPage',
  data() {
    return {
      nickname: '',
      oldPassword: '',
      newPassword: '',
      confirmPassword: '',
      nicknameLoading: false,
      passwordLoading: false
    }
  },
  methods: {
    async loadSettings() {
      const token = localStorage.getItem('jwtToken') || localStorage.getItem('token')
      try {
        const res = await axios.get('/api/settings/get', {
          headers: { Authorization: `Bearer ${token}` }
        })
        if (res.data.success) {
          this.nickname = res.data.settings.nickname || ''
        }
      } catch (err) {
        this.$message.error('用户信息加载失败')
      }
    },
    async updateNickname() {
      if (!this.nickname) return this.$message.warning('请输入昵称')
      this.nicknameLoading = true
      const token = localStorage.getItem('jwtToken') || localStorage.getItem('token')
      try {
        const res = await axios.post('/api/settings/update', {
          nickname: this.nickname
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        if (res.data.success) this.$message.success('昵称已更新')
        else this.$message.error(res.data.message || '更新失败')
      } catch (e) {
        this.$message.error('请求失败')
      } finally {
        this.nicknameLoading = false
      }
    },
    async changePassword() {
      if (!this.oldPassword || !this.newPassword) return this.$message.warning('请填写密码信息')
      if (this.newPassword !== this.confirmPassword) return this.$message.error('两次新密码不一致')
      this.passwordLoading = true
      const token = localStorage.getItem('jwtToken') || localStorage.getItem('token')
      try {
        const res = await axios.post('/api/settings/change_password', {
          old_password: this.oldPassword,
          new_password: this.newPassword
        }, {
          headers: { Authorization: `Bearer ${token}` }
        })
        if (res.data.success) {
          this.$message.success('密码修改成功，请重新登录')
          this.logout()
        } else {
          this.$message.error(res.data.message || '修改失败')
        }
      } catch (e) {
        this.$message.error('请求失败')
      } finally {
        this.passwordLoading = false
      }
    },
    logout() {
      this.$confirm('确定退出登录？', '提示', {
        type: 'warning'
      }).then(() => {
        localStorage.removeItem('jwtToken')
        localStorage.removeItem('token')
        this.$router.push('/login')
        this.$message.success('已退出登录')
      })
    }
  },
  mounted() {
    this.loadSettings()
  }
}
</script>

<style scoped>
.settings-page {
  padding: 20px;
  max-width: 800px;
  margin: 0 auto;
   padding-top: var(--header-height);
}
.page-title {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}
.setting-card {
  margin-bottom: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}
.danger-card {
  border-left: 4px solid #f56c6c;
}
.el-form-item {
  margin-bottom: 18px;
}
.el-button {
  width: 100%;
}
</style>
