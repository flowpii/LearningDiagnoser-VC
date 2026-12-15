<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="brand">学诊 LearningDiagnoser</div>
      <el-menu :default-active="$route.path" router>
        <el-menu-item index="/dashboard">学诊工作台</el-menu-item>
        <el-menu-item index="/learning">知识渐构</el-menu-item>
        <el-menu-item index="/knowledge">知识档案</el-menu-item>
        <el-menu-item index="/chat">AI 诊学助手</el-menu-item>
        <el-menu-item-group v-if="canDebug" title="教师 / 调试">
          <el-menu-item index="/pipeline">调试视图</el-menu-item>
        </el-menu-item-group>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <el-breadcrumb separator="/" class="crumb">
            <el-breadcrumb-item>学诊 LearningDiagnoser</el-breadcrumb-item>
            <el-breadcrumb-item>{{ currentTitle }}</el-breadcrumb-item>
          </el-breadcrumb>
          <span class="tagline">基于《学习观》第 34 章的多智能体学习诊断系统</span>
        </div>
        <span class="user">
          <span>{{ auth.userId || '未登录' }}（{{ auth.role || '-' }}）</span>
          <el-button size="small" @click="onLogout">退出</el-button>
        </span>
      </el-header>
      <el-main>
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
}
.aside {
  border-right: 1px solid #e4e7ed;
  background: #fafafa;
}
.brand {
  padding: 18px 16px;
  font-weight: 700;
  font-size: 16px;
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1px solid #e4e7ed;
  background: #fff;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}
.crumb {
  font-size: 13px;
}
.tagline {
  color: #909399;
  font-size: 13px;
}
.user {
  display: flex;
  gap: 12px;
  align-items: center;
  font-size: 13px;
}
</style>
