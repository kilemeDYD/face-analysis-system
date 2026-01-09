<!-- src/components/Sidebar.vue -->
<template>
  <aside class="sidebar">
    <div class="logo">人脸分析</div>
    <el-menu :default-active="active" class="menu" router>
      <el-menu-item index="/face-detect">人脸检测</el-menu-item>
      <el-menu-item index="/emotion">表情识别</el-menu-item>
      <el-menu-item index="/age-gender">年龄性别</el-menu-item>
      <el-menu-item index="/face-keypoints">关键点提取</el-menu-item>
      <el-menu-item index="/video-analysis">视频追踪</el-menu-item>
      <el-menu-item index="/history">历史记录</el-menu-item>
      <el-menu-item index="/settings">系统设置</el-menu-item>
    </el-menu>
  </aside>
</template>

<script setup>
import { useRoute } from 'vue-router'
import {computed} from "vue";
const route = useRoute()
const active = computed(() => route.path)
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  background: var(--color-bg);
  height: calc(100vh - var(--header-height));
  position: fixed;
  top: var(--header-height);
  left: 0;
  overflow-y: auto;
  padding-top: 1rem;
}
.logo {
  text-align: center;
  font-size: 1.2rem;
  margin-bottom: 1rem;
  color: #409eff;
}
.menu {
  border-right: none;
}
</style>
