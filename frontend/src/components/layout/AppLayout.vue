<template>
  <el-container class="layout">
    <el-aside width="224px" class="aside">
      <div class="brand">
        <div class="brand-mark">诊</div>
        <div class="brand-text">
          <div class="brand-name">学诊</div>
          <div class="brand-sub">LearningDiagnoser</div>
        </div>
      </div>
      <div class="nav-section-label">学习主线</div>
      <el-menu :default-active="$route.path" router class="nav-menu">
        <el-menu-item index="/dashboard">学诊工作台</el-menu-item>
        <el-menu-item index="/learning">知识渐构</el-menu-item>
        <el-menu-item index="/knowledge">知识档案</el-menu-item>
        <el-menu-item index="/chat">AI 诊学助手</el-menu-item>
        <el-menu-item-group v-if="canDebug" title="教师 / 调试" class="debug-group">
          <el-menu-item index="/pipeline">调试视图</el-menu-item>
        </el-menu-item-group>
      </el-menu>
      <div class="aside-foot">
        <div class="foot-title">五步循环</div>
        <div class="foot-steps">
          <span>描述知识</span><i>→</i><span>评估学况</span><i>→</i><span>制定材料</span><i>→</i
          ><span>继承模型</span><i>→</i><span>验证模型</span>
        </div>
        <div class="foot-note">依据《学习观》第 34 章「渐构靶图」</div>
      </div>
    </el-aside>
    <el-container class="layout-body">
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/" class="crumb">
            <el-breadcrumb-item>学诊 LearningDiagnoser</el-breadcrumb-item>
            <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
          <span class="tagline">基于《学习观》第 34 章的多智能体学习诊断系统</span>
        </div>
        <span class="user">
          <span class="user-badge">{{ auth.role || '-' }}</span>
          <span class="user-id">{{ auth.userId || '未登录' }}</span>
          <el-button size="small" text class="logout-btn" @click="onLogout">退出</el-button>
        </span>
      </el-header>
      <el-main class="main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const canDebug = computed(() => ['teacher', 'admin'].includes(auth.role))
const currentTitle = computed(() =>
  typeof route.meta?.title === 'string' ? route.meta.title : '',
)

function onLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout {
  min-height: 100vh;
  background: var(--ld-bg);
}
.aside {
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--ld-line-soft);
  background: #fff;
  padding: 14px 12px;
  box-sizing: border-box;
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 6px 8px 18px;
}
.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 17px;
  color: #fff;
  background: var(--ld-grad);
  box-shadow: 0 4px 12px rgba(47, 111, 235, 0.35);
}
.brand-name {
  font-weight: 800;
  font-size: 17px;
  color: var(--ld-ink);
  line-height: 1.2;
}
.brand-sub {
  font-size: 11px;
  color: var(--ld-faint);
  letter-spacing: 0.03em;
}
.nav-section-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--ld-faint);
  letter-spacing: 0.08em;
  padding: 4px 12px 6px;
}
.nav-menu {
  border-right: none;
  background: transparent;
  --el-menu-item-height: 42px;
  --el-menu-hover-bg-color: var(--ld-primary-soft);
  --el-menu-active-color: var(--ld-primary);
}
.nav-menu .el-menu-item {
  border-radius: 9px;
  margin-bottom: 4px;
  font-size: 14px;
  color: #4b5563;
}
.nav-menu .el-menu-item:hover {
  color: var(--ld-primary);
}
.nav-menu .el-menu-item.is-active {
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
  font-weight: 700;
  box-shadow: inset 3px 0 0 var(--ld-primary);
}
.nav-menu :deep(.el-menu-item-group__title) {
  font-size: 11px;
  color: var(--ld-faint);
  padding-left: 12px;
}
.aside-foot {
  margin-top: auto;
  padding: 12px;
  border-radius: 10px;
  background: linear-gradient(160deg, #f5f8ff, #f8f5ff);
  border: 1px solid #e8edfa;
}
.foot-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-primary);
  margin-bottom: 6px;
}
.foot-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 3px 4px;
  align-items: center;
  font-size: 11px;
  color: #4b5563;
  line-height: 1.6;
}
.foot-steps i {
  font-style: normal;
  color: var(--ld-faint);
}
.foot-note {
  margin-top: 8px;
  font-size: 10px;
  color: var(--ld-faint);
}
.layout-body {
  min-width: 0;
}
.header {
  height: 56px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid var(--ld-line-soft);
  background: rgba(255, 255, 255, 0.92);
  backdrop-filter: blur(6px);
  padding: 0 22px;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}
.crumb {
  font-size: 13px;
}
.tagline {
  color: var(--ld-faint);
  font-size: 12px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.user {
  display: flex;
  gap: 8px;
  align-items: center;
  font-size: 13px;
}
.user-badge {
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
  font-weight: 600;
}
.user-id {
  color: var(--ld-muted);
  max-width: 160px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.logout-btn {
  color: var(--ld-muted);
}
.main {
  padding: 18px 22px 28px;
  background: var(--ld-bg);
}
@media (max-width: 900px) {
  .tagline {
    display: none;
  }
}
</style>
