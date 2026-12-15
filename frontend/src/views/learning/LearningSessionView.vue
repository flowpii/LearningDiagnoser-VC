<template>
  <div class="learning-page">
    <!-- 顶栏：回答靶图三问（子模型进度 / 五步循环阶段 / 当前所处子模型） -->
    <LearningTopBar
      :session="session"
      :stage="stage"
      :stage-label="stageLabelOf(stage)"
      :current-submodel-id="currentSubmodelId"
      :current-stage-card="currentStageCard"
      :round="round"
      @demo="demoVisible = true"
    />

    <!-- 无 session：只显示一个引导主卡（入口归学诊工作台 / AI 诊学助手） -->
    <div v-if="!session" class="empty-guide">
      <el-empty description="还没有进行中的知识渐构">
        <p class="muted empty-tip">
          请到「学诊工作台」继续/恢复学习，或去「AI 诊学助手」开新对话，拿到合法材料后开始学习。
        </p>
        <div class="row center">
          <el-button type="primary" @click="$router.push('/dashboard')">去学诊工作台</el-button>
          <el-button @click="$router.push('/chat')">去 AI 诊学助手</el-button>
        </div>
      </el-empty>
    </div>

    <!-- 三区之二/三：左主区 60% 只渲染当前步骤操作卡；右栏 40% 三 Tab -->
    <div v-else class="zones">
      <div class="main-col">
        <StepActionCard
          :session="session"
          :stage="stage"
          :stage-label="stageLabelOf(stage)"
          :current-stage-card="currentStageCard"
          :last-decision="lastDecision"
          :event="event"
          :stepping="stepping"
          :answers="answers"
          @run="runStep"
          @submit-answers="submitAnswers"
          @update:answer="(sid, val) => (answers[sid] = val)"
        />
      </div>
      <div class="right-col">
        <RightTabsPanel
          :session="session"
          :events="streamEvents"
          @canvas-saved="onCanvasSaved"
          @canvas-select="onCanvasSelect"
        />
      </div>
    </div>

    <!-- 书表 34-2 偶数示例（与聊天流同一份材料，验证渲染一致） -->
    <el-dialog v-model="demoVisible" title="书表 34-2 偶数示例（材料页视角）" width="640px">
      <p class="muted">
        与「AI 诊学助手 → 偶数示例（表 34-2）」同一份材料：统一经 jianggou.ts 解析后由 JianggouParagraph 渲染。
      </p>
      <JianggouList :items="materialsToJianggou(EVEN_SAMPLE_MATERIALS)" />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import JianggouList from '../../components/JianggouList.vue'
import LearningTopBar from '../../components/learning/LearningTopBar.vue'
import StepActionCard from '../../components/learning/StepActionCard.vue'
import RightTabsPanel from '../../components/learning/RightTabsPanel.vue'
import { getSession, stepSession } from '../../api/learning'
import { useLearningStore } from '../../stores/learning'
import { materialsToJianggou } from '../../utils/jianggou'
import { EVEN_SAMPLE_MATERIALS } from '../../utils/jianggouSamples'
import {
  eventToStream,
  nowTime,
  stageLabelOf,
  timelineEntryToStream,
  type StreamItem,
} from '../../utils/learningEvents'

const route = useRoute()
const learningStore = useLearningStore()
const session = ref<any>(null)
const currentStageCard = ref<any>(null)
const stage = ref('')
const currentSubmodelId = ref('')
const round = ref(1)
const event = ref<any>(null)
const lastDecision = ref<any>(null)
const stepping = ref(false)
const answers = reactive<Record<string, string>>({})
const demoVisible = ref(false)
const streamEvents = ref<StreamItem[]>([])

function pushStream(item: Omit<StreamItem, 'at'> & { at?: string }) {
  streamEvents.value.push({ at: nowTime(), ...item })
}

function applyResponse(res: any) {
  session.value = res.session || null
  currentStageCard.value = res.current_stage || null
  stage.value = res.stage || res.session?.stage || ''
  currentSubmodelId.value = res.current_submodel_id || res.session?.current_submodel_id || ''
  round.value = res.round || res.session?.round || 1
}

function clearAnswers() {
  for (const k of Object.keys(answers)) delete answers[k]
}

function onCanvasSaved(_payload: { submodelId: string; item: any }) {
  // 画布内已就地更新学习者表述；这里保留事件入口不影响当前会话状态
}

function onCanvasSelect(_sid: string) {
  // 由画布内部高亮当前子模型；父层保留事件入口
}

async function loadSession(sid: string) {
  try {
    const res = await getSession(sid)
    applyResponse(res)
    event.value = null
    lastDecision.value = res.session?.replan || null
    clearAnswers()
    streamEvents.value = []
    // 断点续学：激活会话并把服务端 failure_history 增量并入本地 store
    const serverHistory = res.session?.failure_history || []
    learningStore.setActiveSession(sid)
    learningStore.mergeFailureHistory(sid, serverHistory)
    const localHistory = learningStore.failureHistoryOf(sid)
    const lines = [
      `${res.session?.knowledge || ''} · 当前阶段 ${stageLabelOf(res.stage)} · 第 ${res.round || 1} 轮 · session ${sid}`,
    ]
    const card = res.current_stage || null
    if (card?.phase_label || card?.phase || res.current_submodel_id) {
      lines.push(
        `游标位置：子模型 ${card?.submodel_id || res.current_submodel_id || '—'} · Coach 阶段 ${card?.phase_label || card?.phase || '—'}`,
      )
    }
    lines.push(`本地 failure_history：${localHistory.length} 条（随 step 请求携带）`)
    pushStream({ kind: 'restore', title: '已恢复会话（断点续学）', tagType: 'info', lines })
    for (const t of res.session?.timeline || []) {
      pushStream(timelineEntryToStream(t))
    }
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载会话失败')
  }
}

async function runStep(payload: { answers?: Record<string, string>; advance?: boolean } = {}) {
  const sid = session.value?.session_id
  if (!sid || stepping.value) return
  stepping.value = true
  try {
    const res = await stepSession(sid, {
      ...payload,
      failure_history: learningStore.failureHistoryOf(sid),
    })
    applyResponse(res)
    event.value = res.event || null
    // step 成功后把 failure_history 增量写回本地 store（随下一次请求继续携带）
    const mergedEntries = [
      ...(res.session?.failure_history || []),
      ...(res.event?.type === 'replan' && res.event?.decision?.dominant_failure
        ? [res.event.decision.dominant_failure]
        : []),
    ]
    learningStore.mergeFailureHistory(sid, mergedEntries)
    learningStore.setActiveSession(sid)
    // 事件到达即插入事件流（不做批量缓冲，立即渲染）
    if (res.event) {
      const totalSteps = (res.session?.coach_plan?.stages || []).length
      pushStream(eventToStream(res.event, totalSteps))
    }
    if (res.event?.type === 'replan') lastDecision.value = res.event.decision || null
    if (res.event?.type === 'verify_questions') clearAnswers()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '执行当前步骤失败')
  } finally {
    stepping.value = false
  }
}

function submitAnswers() {
  const items = session.value?.verification?.items || []
  const pending = items.filter((i: any) => i?.score === null || i?.score === undefined)
  const payload: Record<string, string> = {}
  for (const it of pending) {
    const v = String(answers[it.submodel_id] || '').trim()
    if (v) payload[it.submodel_id] = v
  }
  if (!Object.keys(payload).length) {
    ElMessage.warning('请先填写至少一道题的答案')
    return
  }
  runStep({ answers: payload })
}

onMounted(async () => {
  const sid = String(route.query.session || '') || localStorage.getItem('ld_active_session') || ''
  if (sid) await loadSession(sid)
})
</script>

<style scoped>
.zones {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}
.main-col {
  flex: 0 0 60%;
  max-width: 60%;
  min-width: 0;
}
.right-col {
  flex: 0 0 40%;
  max-width: 40%;
  min-width: 0;
}
@media (max-width: 1000px) {
  .zones {
    flex-direction: column;
  }
  .main-col,
  .right-col {
    flex: 1 1 auto;
    max-width: 100%;
    width: 100%;
  }
}
.empty-guide {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background: #fff;
  padding: 12px;
}
.empty-tip {
  margin: 0 0 10px;
  line-height: 1.6;
}
.row {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  margin-top: 10px;
}
.center {
  justify-content: center;
}
.muted {
  color: #909399;
  font-size: 13px;
}
</style>
