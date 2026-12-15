<template>
  <div>
    <h2>我的诊断</h2>
    <p class="desc">
      医生看诊式主线：先看当前学习会话（断点续学），下一步动作从靶图与循环阶段发起；
      调试入口收进侧栏「教师 / 调试」。
    </p>

    <el-card class="primary" shadow="hover">
      <template #header>
        <div class="card-head">
          <span>当前诊断</span>
          <el-tag v-if="activeSession" size="small" type="warning">
            第 {{ activeSession.round || 1 }} 轮 · {{ stageLabel(activeSession.stage) }}
          </el-tag>
        </div>
      </template>
      <template v-if="activeSession">
        <div class="current">
          <div>
            <div class="knowledge">{{ activeSession.knowledge }}</div>
            <div class="muted">
              断点：{{ stageLabel(activeSession.stage) }}
              <template v-if="activeSession.current_submodel_id"> · 子模型 {{ activeSession.current_submodel_id }}</template>
              <template v-if="activeSession.phase"> · 阶段 {{ activeSession.phase }}</template>
            </div>
          </div>
          <el-button type="primary" @click="$router.push(`/learning?session=${activeSession.session_id}`)">继续学习</el-button>
        </div>
        <div class="row">
          <el-button @click="$router.push(`/graph?knowledge=${encodeURIComponent(activeSession.knowledge)}`)">
            打开靶图工作台
          </el-button>
          <el-button @click="$router.push('/knowledge')">知识结构档案</el-button>
        </div>
      </template>
      <template v-else>
        <p class="muted">
          还没有进行中的学习会话。输入一个待学知识点，开始第一次诊断
          （拆初稿靶图 → 评估学况 → 制定材料 → 继承模型 → 验证模型）。
        </p>
        <div class="start-row">
          <el-input
            v-model="knowledge"
            placeholder="如：求导法则"
            style="width: 280px"
            @keydown.enter="onStart"
          />
          <el-button type="primary" :loading="starting" :disabled="!knowledge.trim()" @click="onStart">
            开始诊断
          </el-button>
        </div>
        <p class="muted small">「我想学…」这类口语也可以，系统会自动清洗知识点本体（如「求导法则」）。</p>
      </template>
    </el-card>

    <el-row :gutter="16" class="blocks">
      <el-col :span="12">
        <el-card shadow="never" class="entry" @click="$router.push('/knowledge')">
          <h3>知识结构档案</h3>
          <p v-if="structureCount">
            已记录 {{ structureCount }} 个知识点 · {{ submodelCount }} 个子模型；mastery 由验证结果写回。
          </p>
          <p v-else>尚未记录知识结构。完成全链路或学习会话后会自动写入。</p>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="never" class="entry" @click="$router.push('/graph')">
          <h3>靶图工作台</h3>
          <p>图形 / 渐构段落双视图；系统初稿与学习者表述分层；mastery 标记与当前循环状态。</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getKnowledgeStructure, getSession, listSessions, startSession } from '../api/learning'

const router = useRouter()
const knowledge = ref('')
const starting = ref(false)
const sessions = ref<any[]>([])
const activeSession = ref<any>(null)
const groups = ref<any[]>([])

const structureCount = computed(() => groups.value.length)
const submodelCount = computed(() =>
  groups.value.reduce((acc, g) => acc + ((g.submodels || []).length || 0), 0),
)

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

async function loadData() {
  try {
    const [sessionData, structureData] = await Promise.all([listSessions(20), getKnowledgeStructure()])
    sessions.value = sessionData.items || []
    groups.value = structureData.items || []
  } catch {
    // 首页数据加载失败不阻断开始诊断
  }
  const stored = localStorage.getItem('ld_active_session')
  const target = sessions.value.find((s) => s.session_id === stored) || sessions.value[0] || null
  if (!target) {
    activeSession.value = null
    return
  }
  try {
    const res = await getSession(target.session_id)
    activeSession.value = res.session || target
  } catch {
    activeSession.value = target
  }
}

async function onStart() {
  const k = knowledge.value.trim()
  if (!k || starting.value) return
  starting.value = true
  try {
    const res = await startSession({ knowledge: k })
    const sid = res.session.session_id
    localStorage.setItem('ld_active_session', sid)
    ElMessage.success(`已开始诊断：${res.session.knowledge}`)
    await router.push(`/learning?session=${sid}`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '开始诊断失败')
  } finally {
    starting.value = false
  }
}

onMounted(loadData)
</script>

<style scoped>
.desc {
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.6;
}
.primary {
  margin-bottom: 16px;
}
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.current {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.knowledge {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 4px;
}
.muted {
  color: #909399;
  font-size: 13px;
}
.small {
  margin-top: 8px;
}
.row,
.start-row {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-top: 12px;
  flex-wrap: wrap;
}
.blocks {
  margin-top: 4px;
}
.entry {
  cursor: pointer;
  min-height: 112px;
}
.entry h3 {
  margin: 0 0 8px;
}
.entry p {
  color: #909399;
  font-size: 13px;
  line-height: 1.6;
}
</style>
