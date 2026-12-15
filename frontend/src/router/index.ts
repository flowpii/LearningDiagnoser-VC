// 路由表 + 导航守卫：
//   未登录跳转 /login；已登录访问 /login 跳回 /dashboard；
//   收敛后只保留：登录 / 我的诊断 / 统一对话 / 学习会话 / 知识档案（+ 调试视图受 role 控制）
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
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../views/DashboardView.vue'),
          meta: { title: '我的诊断' },
        },
        {
          path: 'chat',
          name: 'chat',
          component: () => import('../views/chat/UnifiedChatView.vue'),
          meta: { title: '统一对话' },
        },
        {
          path: 'learning',
          name: 'learning',
          component: () => import('../views/learning/LearningSessionView.vue'),
          meta: { title: '学习会话' },
        },
        {
          path: 'knowledge',
          name: 'knowledge',
          component: () => import('../views/knowledge/KnowledgeStructureView.vue'),
          meta: { title: '知识档案' },
        },
        {
          path: 'pipeline',
          name: 'pipeline',
          component: () => import('../views/pipeline/PipelineDebugView.vue'),
          meta: { title: '调试视图', roles: ['teacher', 'admin'] },
        },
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
  const roles = to.meta?.roles as string[] | undefined
  if (roles && roles.length && !roles.includes(auth.role)) {
    return { path: '/dashboard' }
  }
  return true
})

export default router
