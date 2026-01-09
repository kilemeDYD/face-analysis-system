// src/router/index.js
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/login',
    meta: { hideSidebar: true, hideHeader: true }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { hideSidebar: true, hideHeader: true }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/RegisterView.vue'),
    meta: { hideSidebar: true, hideHeader: true }
  },
  {
    path: '/home',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
    meta: { hideSidebar: true, hideHeader: true }
  },
  {
    path: '/face-detect',
    name: 'FaceDetect',
    component: () => import('@/views/FaceDetectionView.vue')
    // 默认：显示侧边栏 & 顶栏
  },
  {
    path: '/emotion',
    name: 'EmotionRecognition',
    component: () => import('@/views/EmotionRecognitionView.vue')
  },
  {
    path: '/age-gender',
    name: 'AgeGender',
    component: () => import('@/views/AgeGenderView.vue')
  },
  {
    path: '/face-keypoints',
    name: 'KeypointTracking',
    component: () => import('@/views/FaceKeypointTrackingView.vue')
  },
  {
    path: '/video-analysis',
    name: 'VideoAnalysis',
    component: () => import('@/views/VideoAnalysisView.vue')
  },
  {
    path: '/history',
    name: 'HistoryRecords',
    component: () => import('@/views/HistoryRecordsView.vue')
  },
  {
    path: '/settings',
    name: 'UserSettings',
    component: () => import('@/views/UserSettingsView.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
