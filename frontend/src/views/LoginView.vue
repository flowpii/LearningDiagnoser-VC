<template>
  <div class="login-wrap">
    <div class="login-shell">
      <aside class="login-intro">
        <div class="intro-brand">
          <div class="intro-mark">诊</div>
          <div>
            <div class="intro-name">学诊 LearningDiagnoser</div>
            <div class="intro-sub">基于《学习观》第 34 章的多智能体学习诊断系统</div>
          </div>
        </div>
        <h1 class="intro-headline">学习不是仪式，<br />是分析诊断。</h1>
        <p class="intro-lead">
          上传或粘贴一份学习材料，和 AI 诊学助手一起区分知识 / 信息、确定要构建的待学知识，
          再按五步循环走完整个学习链路。
        </p>
        <div class="intro-steps">
          <div v-for="(s, i) in steps" :key="s" class="intro-step">
            <span class="step-no">{{ i + 1 }}</span>
            <span>{{ s }}</span>
          </div>
        </div>
        <div class="intro-legend">
          <span class="lg d">#d 上料</span>
          <span class="lg e">#e 下料</span>
          <span class="lg t">#t 迁移</span>
          <span class="lg v">#v 验证</span>
        </div>
      </aside>

      <el-card class="login-card">
        <h2 class="title">学诊 LearningDiagnoser</h2>
        <p class="sub">基于《学习观》第 34 章的多智能体学习诊断系统</p>
        <el-form @submit.prevent>
          <el-form-item>
            <el-input
              v-model="form.username"
              placeholder="用户名 / 邮箱（如 learner）"
              autocomplete="username"
              size="large"
            />
          </el-form-item>
          <el-form-item>
            <el-input
              v-model="form.password"
              type="password"
              placeholder="密码（如 Learner@123456）"
              show-password
              size="large"
              @keyup.enter="onLogin"
            />
          </el-form-item>
          <el-button type="primary" :loading="loading" class="btn" size="large" @click="onLogin">
            登录
          </el-button>
        </el-form>
        <p v-if="error" class="err">{{ error }}</p>
        <p class="hint">测试账号：learner / Learner@123456</p>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const steps = ['描述知识', '评估学况', '制定材料', '继承模型', '验证模型']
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
  padding: 24px;
  box-sizing: border-box;
  background:
    radial-gradient(700px 380px at 12% 10%, rgba(47, 111, 235, 0.14), transparent 60%),
    radial-gradient(600px 340px at 88% 88%, rgba(124, 92, 255, 0.12), transparent 60%),
    #f4f6fb;
}
.login-shell {
  width: min(920px, 100%);
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 24px;
  align-items: center;
}
.login-intro {
  padding: 8px 6px;
}
.intro-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 22px;
}
.intro-mark {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  background: var(--ld-grad);
  color: #fff;
  font-weight: 800;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6px 16px rgba(47, 111, 235, 0.32);
}
.intro-name {
  font-weight: 800;
  font-size: 16px;
  color: var(--ld-ink);
}
.intro-sub {
  font-size: 11px;
  color: var(--ld-faint);
  margin-top: 2px;
}
.intro-headline {
  margin: 0 0 12px;
  font-size: 30px;
  line-height: 1.35;
  color: var(--ld-ink);
  letter-spacing: 0.01em;
}
.intro-lead {
  margin: 0 0 18px;
  font-size: 13px;
  color: var(--ld-muted);
  line-height: 1.8;
  max-width: 420px;
}
.intro-steps {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-bottom: 16px;
}
.intro-step {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #fff;
  border: 1px solid var(--ld-line-soft);
  border-radius: 999px;
  padding: 4px 11px 4px 5px;
  font-size: 12px;
  color: #4b5563;
  box-shadow: var(--ld-shadow);
}
.step-no {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
  font-size: 11px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.intro-legend {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  font-size: 11px;
}
.lg {
  padding: 1px 7px;
  border-radius: 5px;
  font-family: 'Consolas', monospace;
  font-weight: 600;
}
.lg.d {
  color: var(--ld-upper);
  background: var(--ld-upper-bg);
}
.lg.e {
  color: var(--ld-lower);
  background: var(--ld-lower-bg);
}
.lg.t {
  color: var(--ld-transfer);
  background: var(--ld-transfer-bg);
}
.lg.v {
  color: var(--ld-verify);
  background: var(--ld-verify-bg);
}
.login-card {
  width: 100%;
  box-shadow: 0 12px 36px rgba(17, 24, 39, 0.08);
  border-radius: 16px;
  padding: 8px;
}
.title {
  margin: 0 0 6px;
  font-size: 19px;
  color: var(--ld-ink);
}
.sub {
  color: var(--ld-muted);
  font-size: 12px;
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
  color: var(--ld-faint);
  font-size: 12px;
  margin: 12px 0 0;
}
@media (max-width: 820px) {
  .login-shell {
    grid-template-columns: 1fr;
  }
  .login-intro {
    display: none;
  }
}
</style>
