// 路由表 + 导航守卫（未登录跳转 /login；已登录访问 /login 跳回 /dashboard）
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', name: 'login', component: () => import('../views/LoginView.vue') },
    {
      path: '/',
      component: () => import('../components/layout/AppLayout.vue'),
      redirect: '/dashboard',
      children: [
        { path: 'dashboard', name: 'dashboard', component: () => import('../views/DashboardView.vue') },
        { path: 'graph', name: 'graph', component: () => import('../views/graph/TargetGraphWorkbench.vue') },
        { path: 'knowledge', name: 'knowledge', component: () => import('../views/knowledge/KnowledgeStructureView.vue') },
        { path: 'chat', name: 'chat', component: () => import('../views/chat/UnifiedChatView.vue') },
        { path: 'pipeline', name: 'pipeline', component: () => import('../views/pipeline/PipelineDebugView.vue') },
        { path: 'learning', name: 'learning', component: () => import('../views/learning/LearningSessionView.vue') },
      ],
    },
  ],
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (!auth.isLoggedIn && to.path !== '/login') {
    return { path: '/login', query: { redirect: to.fullPath } }
  }
  if (auth.isLoggedIn && to.path === '/login') {
    return { path: '/dashboard' }
  }
  return true
})

export default router
