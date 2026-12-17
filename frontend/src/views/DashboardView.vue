<template>
  <div class="dashboard">
    <div class="dash-head">
      <div>
        <div class="ld-eyebrow">LEARNING DIAGNOSIS WORKBENCH</div>
        <h2>学诊工作台</h2>
        <p class="desc">
          《学习观》把学习方法界定为一种分析诊断法：分析当前最需要的学习材料，以正确的方式使用，再依据验证反馈复诊。
        </p>
      </div>
      <div class="loop-pills" aria-label="五步循环">
        <span v-for="(s, i) in loopSteps" :key="s" class="loop-pill">
          <em>{{ i + 1 }}</em>{{ s }}
        </span>
      </div>
    </div>

    <!-- 顶部：当前进行中会话恢复横幅 -->
    <div class="resume-banner" :class="{ active: Boolean(currentSession) }">
      <template v-if="currentSession">
        <div class="banner-main">
          <span class="banner-dot"></span>
          <el-tag size="small" type="warning" effect="light">进行中</el-tag>
          <b class="banner-knowledge">{{ currentSession.knowledge }}</b>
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
          <span class="banner-dot idle"></span>
          <span class="muted">当前暂无进行中的知识渐构。</span>
        </div>
      </template>
    </div>

    <!-- 三张功能卡：登录落地页只有这三张卡 + 横幅，无其他入口 -->
    <el-row :gutter="16" class="cards">
      <el-col :xs="24" :md="8">
        <el-card class="dash-card card-assistant" shadow="hover">
          <template #header>
            <div class="card-head">
              <div class="card-icon">诊</div>
              <div>
                <div class="card-title">AI 诊学助手</div>
                <div class="card-kicker">统一入口 · 对话式五步循环</div>
              </div>
            </div>
          </template>
          <p class="card-desc">
            判断你要学什么、带你该去的地方。上传 md / pdf / txt 或粘贴教材文本，通过对话确认要构建的知识，再逐步完成整个学习链路。
          </p>
          <div class="card-tags">
            <span class="ld-chip lower">材料定知识</span>
            <span class="ld-chip upper">拆靶图</span>
            <span class="ld-chip transfer">配材料</span>
            <span class="ld-chip verify">测未见</span>
          </div>
          <el-button type="primary" class="card-btn" @click="openAssistant">开新对话</el-button>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="8">
        <el-card class="dash-card continue-card" shadow="hover">
          <template #header>
            <div class="card-head">
              <div class="card-icon icon-continue">构</div>
              <div>
                <div class="card-title">继续学习</div>
                <div class="card-kicker">渐构靶图 · 断点续学</div>
              </div>
              <el-tag v-if="ongoingSessions.length" size="small" type="warning" class="count-tag">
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
          <p v-else class="muted card-desc empty-note">
            暂无未完成的学习。去「AI 诊学助手」导入材料或说出想学的知识点，拿到合法材料后开始学习。
          </p>
        </el-card>
      </el-col>

      <el-col :xs="24" :md="8">
        <el-card class="dash-card card-archive" shadow="hover">
          <template #header>
            <div class="card-head">
              <div class="card-icon icon-archive">档</div>
              <div>
                <div class="card-title">知识档案</div>
                <div class="card-kicker">跨会话知识结构库</div>
              </div>
            </div>
          </template>
          <p class="card-desc">
            查看跨会话的知识档案：子模型 mastery、系统初稿与学习者表述、验证历史。
          </p>
          <div class="card-tags">
            <span class="ld-chip knowledge">判别模型</span>
            <span class="ld-chip knowledge">联结模型</span>
            <span class="ld-chip custom">泛化程度</span>
          </div>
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
const loopSteps = ['描述知识', '评估学况', '制定材料', '继承模型', '验证模型']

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
.dash-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 14px;
}
.dash-head h2 {
  margin: 4px 0 4px;
  font-size: 24px;
  color: var(--ld-ink);
  letter-spacing: 0.01em;
}
.desc {
  color: var(--ld-muted);
  margin: 0;
  line-height: 1.65;
  font-size: 13px;
  max-width: 720px;
}
.loop-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.loop-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 4px 10px 4px 6px;
  border-radius: 999px;
  background: #fff;
  border: 1px solid var(--ld-line-soft);
  font-size: 12px;
  color: #4b5563;
  box-shadow: var(--ld-shadow);
}
.loop-pill em {
  font-style: normal;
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
.resume-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  border: 1px dashed #d7dce6;
  border-radius: var(--ld-radius);
  padding: 12px 16px;
  margin-bottom: 16px;
  background: #fff;
}
.resume-banner.active {
  border: 1px solid #f3d19e;
  background: linear-gradient(90deg, #fffaf1, #fff);
}
.banner-main {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.banner-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #e6a23c;
  box-shadow: 0 0 0 3px rgba(230, 162, 60, 0.18);
}
.banner-dot.idle {
  background: #c0c4cc;
  box-shadow: none;
}
.banner-knowledge {
  font-size: 15px;
  color: var(--ld-ink);
}
.cards {
  align-items: stretch;
}
.dash-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
  transition:
    transform 0.18s ease,
    box-shadow 0.18s ease;
}
.dash-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--ld-shadow-hover);
}
.dash-card::before {
  content: '';
  position: absolute;
  inset: 0 0 auto 0;
  height: 3px;
  background: var(--ld-grad);
}
.card-archive::before {
  background: linear-gradient(90deg, #10b981, #2f6feb);
}
.continue-card::before {
  background: linear-gradient(90deg, #e6a23c, #f59e0b);
}
.dash-card :deep(.el-card__header) {
  border-bottom-color: var(--ld-line-soft);
  padding: 14px 16px;
}
.dash-card :deep(.el-card__body) {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 150px;
  padding: 14px 16px 16px;
}
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
}
.card-icon {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 15px;
  color: #fff;
  background: var(--ld-grad);
  flex: none;
  margin-right: 8px;
}
.card-head > div:nth-child(2) {
  flex: 1;
  min-width: 0;
}
.icon-continue {
  background: linear-gradient(135deg, #f59e0b, #f97316);
}
.icon-archive {
  background: linear-gradient(135deg, #10b981, #0ea5e9);
}
.card-title {
  font-weight: 700;
  font-size: 15px;
  color: var(--ld-ink);
}
.card-kicker {
  font-size: 11px;
  color: var(--ld-faint);
  margin-top: 2px;
}
.count-tag {
  flex: none;
}
.card-desc {
  color: var(--ld-text);
  font-size: 13px;
  line-height: 1.7;
  margin: 0 0 10px;
}
.empty-note {
  color: var(--ld-muted);
}
.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 12px;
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
  padding: 7px 0;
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
  color: var(--ld-muted);
  font-size: 13px;
}
</style>
