<template>
  <div class="modal-overlay">
    <div class="modal-card">
      <h2>欢迎回来，{{ username }}</h2>
      <p class="tips">很高兴再次见到你！</p>
      <p class="tips">你可以通过左侧菜单栏访问各类人脸分析功能。</p>
      <button class="start-btn" @click="$emit('close')">开始使用</button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'WelcomeModal',
  computed: {
    username() {
      return localStorage.getItem('username') || '用户';
    }
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.3);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.modal-card {
  background: white;
  padding: 40px;
  width: 400px;
  max-width: 90%;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 12px 30px rgba(0, 0, 0, 0.2);
}

.modal-card h2 {
  font-size: 24px;
  margin-bottom: 10px;
  color: #2c3e50;
}

.tips {
  font-size: 15px;
  color: #666;
  margin-bottom: 10px;
}

.start-btn {
  margin-top: 20px;
  padding: 10px 24px;
  font-size: 15px;
  font-weight: bold;
  color: white;
  background-color: #4fc08d;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.3s;
}

.start-btn:hover {
  background-color: #3da978;
}
</style>
