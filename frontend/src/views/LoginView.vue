<template>
  <div class="login-wrap">
    <el-card class="login-card">
      <h2 class="title">学诊 LearningDiagnoser</h2>
      <p class="sub">基于《学习观》第 34 章的多智能体学习诊断系统</p>
      <el-form @submit.prevent>
        <el-form-item>
          <el-input
            v-model="form.username"
            placeholder="用户名 / 邮箱（如 learner）"
            autocomplete="username"
          />
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="form.password"
            type="password"
            placeholder="密码（如 Learner@123456）"
            show-password
            @keyup.enter="onLogin"
          />
        </el-form-item>
        <el-button type="primary" :loading="loading" class="btn" @click="onLogin">登录</el-button>
      </el-form>
      <p v-if="error" class="err">{{ error }}</p>
      <p class="hint">测试账号：learner / Learner@123456</p>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()
const form = reactive({ username: '', password: '' })
const loading = ref(false)
const error = ref('')

async function onLogin() {
  if (!form.username || !form.password) {
    error.value = '请输入用户名和密码'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await auth.login(form.username, form.password)
    const target = typeof route.query.redirect === 'string' ? route.query.redirect : '/dashboard'
    router.push(target)
  } catch (e: any) {
    error.value = e?.response?.data?.detail || '登录失败，请检查后端是否启动'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrap {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #eef2ff, #f8fafc);
}
.login-card {
  width: 380px;
}
.title {
  margin: 0 0 6px;
  font-size: 20px;
}
.sub {
  color: #909399;
  font-size: 13px;
  margin: 0 0 18px;
}
.btn {
  width: 100%;
}
.err {
  color: #f56c6c;
  font-size: 13px;
  margin: 10px 0 0;
}
.hint {
  color: #c0c4cc;
  font-size: 12px;
  margin: 12px 0 0;
}
</style>
