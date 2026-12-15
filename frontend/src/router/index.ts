// 路由表 + 导航守卫：
//   未登录跳转 /login；已登录访问 /login 跳回 /dashboard；
//   收敛后只保留：登录 / 学诊工作台 / AI 诊学助手 / 知识渐构 / 知识档案（+ 调试视图受 role 控制）
import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const APP_TITLE = '学诊 LearningDiagnoser'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/LoginView.vue'),
      meta: { title: '登录' },
    },
    {
      path: '/',
      component: () => import('../components/layout/AppLayout.vue'),
      redirect: '/dashboard',
      children: [
        {
          path: 'dashboard',
          name: 'dashboard',
          component: () => import('../views/DashboardView.vue'),
          meta: { title: '学诊工作台' },
        },
        {
          path: 'chat',
          name: 'chat',
          component: () => import('../views/chat/UnifiedChatView.vue'),
          meta: { title: 'AI 诊学助手' },
        },
        {
          path: 'learning',
          name: 'learning',
          component: () => import('../views/learning/LearningSessionView.vue'),
          meta: { title: '知识渐构' },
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

// document.title 与路由页名同步：{页名} · 学诊 LearningDiagnoser
router.afterEach((to) => {
  const page = typeof to.meta?.title === 'string' ? to.meta.title : ''
  document.title = page ? `${page} · ${APP_TITLE}` : APP_TITLE
})

export default router
