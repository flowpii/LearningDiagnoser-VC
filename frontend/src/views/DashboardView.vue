<template>
  <div class="dashboard">
    <h2>学诊工作台</h2>
    <p class="desc">
      登录落地页：顶部恢复当前进行中的知识渐构，三张功能卡分别进入 AI 诊学助手、继续学习与知识档案。
    </p>

    <!-- 顶部：当前进行中会话恢复横幅 -->
    <div class="resume-banner" :class="{ active: Boolean(currentSession) }">
      <template v-if="currentSession">
        <div class="banner-main">
          <el-tag size="small" type="warning">进行中</el-tag>
          <b>{{ currentSession.knowledge }}</b>
          <span class="muted">
            断点：{{ stageLabel(currentSession.stage) }} · 第 {{ currentSession.round || 1 }} 轮
          </span>
          <span v-if="currentSession.updated_at" class="muted">
            · {{ formatTime(currentSession.updated_at) }}
          </span>
        </div>
        <el-button
          type="primary"
          size="small"
          :loading="resuming === currentSession.session_id"
          @click="resume(currentSession.session_id)"
        >
          继续当前学习
        </el-button>
      </template>
      <template v-else>
        <div class="banner-main">
          <span class="muted">当前暂无进行中的知识渐构。</span>
        </div>
      </template>
    </div>

    <!-- 三张功能卡：登录落地页只有这三张卡 + 横幅，无其他入口 -->
    <el-row :gutter="16" class="cards">
      <el-col :xs="24" :md="8">
        <el-card class="dash-card" shadow="hover">
          <template #header>
            <div class="card-head">
              <span class="card-title">AI 诊学助手</span>
            </div>
          </template>
          <p class="card-desc">判断你要学什么、带你该去的地方。</p>
          <p class="card-note muted">知识/信息判别 → 拆靶图 → 配材料 → 语义评审。</p>
          <el-button type="primary" class="card-btn" @click="openAssistant">开新对话</el-button>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="8">
        <el-card class="dash-card continue-card" shadow="hover">
          <template #header>
            <div class="card-head">
              <span class="card-title">继续学习</span>
              <el-tag v-if="ongoingSessions.length" size="small" type="warning">
                {{ ongoingSessions.length }} 个进行中
              </el-tag>
            </div>
          </template>
          <template v-if="ongoingSessions.length">
            <div v-for="s in ongoingSessions" :key="s.session_id" class="session-row">
              <div class="session-main">
                <b>{{ s.knowledge }}</b>
                <span class="muted">{{ stageLabel(s.stage) }} · 第 {{ s.round || 1 }} 轮</span>
              </div>
              <el-button
                size="small"
                :loading="resuming === s.session_id"
                @click="resume(s.session_id)"
              >
                继续学习
              </el-button>
            </div>
          </template>
          <p v-else class="muted card-desc">
            暂无未完成的学习。去「AI 诊学助手」开新对话，拿到合法材料后开始学习。
          </p>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="8">
        <el-card class="dash-card" shadow="hover">
          <template #header>
            <div class="card-head">
              <span class="card-title">知识档案</span>
            </div>
          </template>
          <p class="card-desc">
            查看跨会话的知识档案：子模型 mastery、系统初稿与学习者表述、验证历史。
          </p>
          <el-button class="card-btn" @click="$router.push('/knowledge')">查看知识档案</el-button>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getSession, listSessions } from '../api/learning'
import { useLearningStore } from '../stores/learning'

const router = useRouter()
const learningStore = useLearningStore()
const sessions = ref<any[]>([])
const resuming = ref('')

const ongoingSessions = computed(() => sessions.value.filter((s) => s && s.stage !== 'done'))

// 当前进行中会话：优先 localStorage 激活的会话，其次最近更新的未完成会话
const currentSession = computed(() => {
  const active = learningStore.activeSessionId
  if (active) {
    const hit = ongoingSessions.value.find((s) => s.session_id === active)
    if (hit) return hit
  }
  return (
    [...ongoingSessions.value].sort((a, b) =>
      String(b.updated_at || '').localeCompare(String(a.updated_at || '')),
    )[0] || null
  )
})

const STAGE_LABELS: Record<string, string> = {
  describe: '描述知识',
  evaluate: '评估学况',
  materials: '制定材料',
  inherit: '继承模型',
  verify: '待验证',
  replan: '复诊',
  done: '已完成',
}

function stageLabel(stage?: string) {
  return STAGE_LABELS[stage || ''] || stage || '-'
}

function formatTime(t?: string) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 16)
}

async function loadSessions() {
  try {
    const data = await listSessions(50)
    sessions.value = data.items || []
    learningStore.setSessions(sessions.value)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载知识渐构失败')
  }
}

// 一键恢复：GET /sessions/{id} 恢复游标后进入知识渐构
async function resume(sessionId: string) {
  if (!sessionId || resuming.value) return
  resuming.value = sessionId
  try {
    const res = await getSession(sessionId)
    learningStore.setActiveSession(sessionId)
    learningStore.mergeFailureHistory(sessionId, res.session?.failure_history || [])
    await router.push({ path: '/learning', query: { session: sessionId } })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '恢复学习失败')
  } finally {
    resuming.value = ''
  }
}

// AI 诊学助手：开新对话（组件重新挂载 = 新会话）
function openAssistant() {
  router.push('/chat')
}

onMounted(loadSessions)
</script>

<style scoped>
.desc {
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.6;
}
.resume-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  border: 1px dashed #dcdfe6;
  border-radius: 8px;
  padding: 12px 16px;
  margin-bottom: 16px;
  background: #fafafa;
}
.resume-banner.active {
  border: 1px solid #f3d19e;
  background: #fdf6ec;
}
.banner-main {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.cards {
  align-items: stretch;
}
.dash-card {
  height: 100%;
  display: flex;
  flex-direction: column;
}
.dash-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 150px;
}
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.card-title {
  font-weight: 700;
  font-size: 15px;
}
.card-desc {
  color: #303133;
  font-size: 13px;
  line-height: 1.65;
  margin: 0 0 8px;
}
.card-note {
  margin: 0 0 10px;
}
.card-btn {
  margin-top: auto;
  align-self: flex-start;
}
.session-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  padding: 6px 0;
  border-bottom: 1px dashed #ebeef5;
}
.session-row:last-child {
  border-bottom: none;
}
.session-main {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.muted {
  color: #909399;
  font-size: 13px;
}
</style>
