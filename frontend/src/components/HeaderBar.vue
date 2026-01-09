<template>
  <header class="header-bar">
    <div class="header-left">
      <img src="@/assets/logo.png" class="logo" alt="logo" />
      <span class="title">人脸识别系统</span>
    </div>
    <div class="header-right">
      <span>{{ username }}</span>
      <el-button type="text" size="small" @click="logout">退出</el-button>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const username = ref('')

onMounted(() => {
  username.value = localStorage.getItem('username')
  window.addEventListener('storage', syncUsername) // 跨页面同步
})

function syncUsername() {
  username.value = localStorage.getItem('username')
}

function logout() {
  localStorage.removeItem('token')
  localStorage.removeItem('jwtToken')
  localStorage.removeItem('username')
  router.push('/login')
}
</script>

<style scoped>
.header-bar {
  position: fixed;
  top: 0; left: 0; right: 0;
  height: var(--header-height);
  background: var(--color-bg);
  backdrop-filter: blur(6px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 1rem;
  box-shadow: 0 1px 4px rgba(0,0,0,0.1);
  z-index: 10;
}
.header-left {
  display: flex;
  align-items: center;
}
.logo {
  width: 32px;
  margin-right: 0.5rem;
}
.title {
  font-size: 1.2rem;
  color: #409eff;
}
.header-right {
  display: flex;
  align-items: center;
}
.header-right span {
  margin-right: 1rem;
}
</style>
