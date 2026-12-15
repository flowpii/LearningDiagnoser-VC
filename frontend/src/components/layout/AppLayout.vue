<template>
  <el-container class="layout">
    <el-aside width="220px" class="aside">
      <div class="brand">学诊 LearningDiagnoser</div>
      <el-menu :default-active="$route.path" router>
        <el-menu-item index="/dashboard">我的诊断</el-menu-item>
        <el-menu-item index="/learning">学习会话</el-menu-item>
        <el-menu-item index="/knowledge">知识结构档案</el-menu-item>
        <el-menu-item index="/chat">统一对话</el-menu-item>
        <el-menu-item-group v-if="canDebug" title="教师 / 调试">
          <el-menu-item index="/pipeline">调试视图</el-menu-item>
        </el-menu-item-group>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header">
        <span class="tagline">基于《学习观》第 34 章的多智能体学习诊断系统</span>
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
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const canDebug = computed(() => ['teacher', 'admin'].includes(auth.role))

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
