<template>
  <button class="back-btn" @click="goHome">返回首页</button>
</template>

<script>
import { useRouter } from 'vue-router'

export default {
  name: 'BackHomeButton',
  setup() {
    const router = useRouter()
    const goHome = () => {
      router.push('/home')
    }
    return { goHome }
  }
}
</script>

<style scoped>
.back-btn {
  position: absolute;
  top: 20px;
  left: 20px;
  background-color: #1890ff;
  color: white;
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}
.back-btn:hover {
  background-color: #1677cc;
}
</style>
