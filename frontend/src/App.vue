<template>
  <div id="app" class="layout">
    <!-- 侧边栏，只有当路由 meta.hideSidebar !== true 时才渲染 -->
    <Sidebar v-if="!route.meta.hideSidebar" class="sidebar" />

    <div class="main-content">
      <!-- 顶栏，只有当路由 meta.hideHeader !== true 时才渲染 -->
      <HeaderBar v-if="!route.meta.hideHeader" class="header" />

      <!-- 主要内容区 -->
      <div class="content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script>
import { useRoute } from 'vue-router'
import Sidebar from '@/components/Sidebar.vue'
import HeaderBar from '@/components/HeaderBar.vue'

export default {
  name: 'App',
  components: {
    Sidebar,
    HeaderBar
  },
  setup() {
    const route = useRoute()
    return { route }
  }
}
</script>

<style scoped>
.layout {
  display: flex;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
}
/* main-content 包含 header 和 content */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  /* 当侧边栏存在时，margin 已由全局 global.css 处理 */
}
/* 顶栏高度由变量控制 */
.header {
  flex: 0 0 var(--header-height);
}
/* 内容区撑满剩余，高度溢出时可滚动 */
.content {
  flex: 1;
  overflow: auto;
  background-attachment: fixed;
  /* 背景图在各页面自行设置，global.css 中已设置 body 背景平铺 */
}
</style>
