<template>
  <div class="chat-page">
    <header class="chat-hero">
      <div class="hero-left">
        <div class="ld-eyebrow">AI LEARNING DIAGNOSIS ASSISTANT</div>
        <h2>AI 诊学助手</h2>
        <p class="chat-sub">判断你要学什么、带你该去的地方</p>
      </div>
      <div class="hero-actions">
        <el-button size="small" @click="onLoadHistory">加载历史</el-button>
        <el-button size="small" @click="onEvenSample">偶数示例（表 34-2）</el-button>
        <el-button size="small" @click="onNewSession">新会话</el-button>
      </div>
    </header>

    <div class="chat-body">
      <section class="chat-main">
        <div ref="msgBox" class="messages">
          <div v-if="!messages.length" class="empty">
            <div class="empty-mark">诊</div>
            <h3>从一份材料或一个知识点开始</h3>
            <p class="empty-lead">
              我是按《学习观》第 34 章「渐构靶图」工作的学习诊断助手：
              <strong>描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型</strong>，不达标就复诊回环。
            </p>
            <div class="empty-examples">
              <button type="button" class="example-chip" @click="useExample('我想学「求导法则」')">
                我想学「求导法则」
              </button>
              <button type="button" class="example-chip" @click="useExample('什么是向量召回')">
                什么是向量召回
              </button>
              <button type="button" class="example-chip" @click="mode = 'material'">
                导入 md / pdf / 教材片段定知识
              </button>
            </div>
            <div class="empty-hint">
              也可以直接把教材、讲义、书籍正文粘贴到下方输入框：超过 240 字会自动按「学习材料」分析其中的待学知识。
            </div>
          </div>

          <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
            <div v-if="m.role === 'assistant'" class="avatar">诊</div>
            <div class="bubble">
              <!-- 内容：聊天流统一走 JianggouParagraph 渲染管线 -->
              <template v-if="m.content">
                <JianggouList :items="parseJianggou(m.content)" empty-text="" />
              </template>

              <!-- 路由说明（info 走下方专用记忆流程引导卡片） -->
              <div v-if="m.routing && m.routing.label !== 'info'" class="routing-note">
                <span class="routing-chip">{{ m.routing.display || m.routing.label }}</span>
                <span v-if="m.routing.reason" class="routing-reason">{{ m.routing.reason }}</span>
              </div>

              <!-- H1 判别：路由 label=info → 「这是信息，走记忆流程」引导卡片 -->
              <div v-if="m.routing?.label === 'info'" class="info-guide-card block">
                <div class="info-guide-head">
                  <span class="info-badge">信息</span>
                  <b>这是信息，走记忆流程</b>
                </div>
                <p class="info-guide-lead">
                  《学习观》：<strong>记忆</strong>的对象是信息，<strong>学习</strong>的对象是知识。
                  这条内容属于信息（记住即可），不需要渐构靶图，也不适用「泛化到未见情况」的学习验证。
                </p>
                <p v-if="m.guidance?.message" class="info-guide-msg">{{ m.guidance.message }}</p>
                <p v-if="m.routing?.reason" class="info-guide-meta">路由依据：{{ m.routing.reason }}</p>
              </div>

              <!-- 全链路三步计划（旧链路保留） -->
              <el-card v-if="m.plan" class="block plan-card" shadow="never">
                <template #header>{{ m.plan.title }}：{{ m.plan.intro }}</template>
                <div v-for="s in m.plan.steps" :key="s.step" class="plan-step">
                  <el-tag size="small" type="warning">步骤 {{ s.step }}</el-tag>
                  <b>{{ s.label }}</b>
                  <span class="muted">{{ s.desc }}</span>
                </div>
              </el-card>

              <!-- 阶段进度 -->
              <div v-if="m.progress?.length" class="block progress-row">
                <span v-for="(p, pi) in m.progress" :key="pi" class="progress-pill">
                  <i class="pulse"></i>{{ p.label }}
                </span>
              </div>

              <!-- 对话式五步循环卡片 -->
              <template v-if="m.cards?.length">
                <template v-for="(c, ci) in m.cards" :key="ci">
                  <KnowledgeCandidatesCard
                    v-if="c.type === 'candidates'"
                    :candidates="c.data.candidates || []"
                    :material="c.data.material"
                    :warnings="c.data.warnings || []"
                    :default-selected="c.data.defaultSelected || []"
                    :disabled="sending || i !== messages.length - 1 || Boolean(c._used)"
                    @confirm="(ids) => onConfirmCandidates(ids, m, c)"
                  />
                  <GraphCard
                    v-else-if="c.type === 'graph'"
                    :knowledge="c.data.knowledge"
                    :graph="c.data.graph"
                    :status="c.data.status"
                    :issues="c.data.issues"
                  />
                  <DiagnosisCard
                    v-else-if="c.type === 'diagnosis'"
                    :knowledge="c.data.knowledge"
                    :diagnosis="c.data.diagnosis"
                    :recommended-direction="c.data.recommended_direction"
                    :summary="c.data.summary"
                    :profile="c.data.profile"
                  />
                  <MaterialsCard
                    v-else-if="c.type === 'materials'"
                    :knowledge="c.data.knowledge"
                    :materials="c.data.materials"
                    :critic="c.data.critic"
                    :graph="c.data.graph"
                    :degraded-count="c.data.degraded_count"
                    :hints="c.data.material_hints || []"
                  />
                  <CoachStageCard
                    v-else-if="c.type === 'coach'"
                    :knowledge="c.data.knowledge"
                    :stage="c.data.current_stage"
                    :direction="c.data.direction"
                    :cursor="c.data.cursor"
                    :total-steps="c.data.total_steps"
                    :submodel-id="c.data.submodel_id"
                  />
                  <VerifyCard
                    v-else-if="c.type === 'verify'"
                    :data="c.data"
                    :disabled="sending || i !== messages.length - 1 || Boolean(c._used)"
                    @submit="(ans) => onSubmitAnswers(ans, m, c)"
                  />
                  <VerifyResultCard
                    v-else-if="c.type === 'verify_result'"
                    :knowledge="c.data.knowledge"
                    :verification="c.data.verification"
                    :generalization-level="c.data.generalization_level"
                    :average-score="c.data.average_score"
                    :verified-cases-added="c.data.verified_cases_added || 0"
                  />
                  <ReplanCard
                    v-else-if="c.type === 'replan'"
                    :knowledge="c.data.knowledge"
                    :decision="c.data.decision"
                    :round="c.data.round"
                    :timeline="c.data.timeline"
                    :next-stage="c.data.next_stage"
                  />
                  <div v-else-if="c.type === 'knowledge_done'" class="done-card">
                    <span class="done-badge">✓ 达标</span>
                    <b>{{ c.data.knowledge }}</b>
                    <span class="ld-chip knowledge">
                      泛化程度 · {{ generalizationMeta(c.data.generalization_level).label }}
                    </span>
                    <span class="ld-muted">第 {{ c.data.round || 1 }} 轮 · 已记入知识档案</span>
                  </div>
                  <div v-else-if="c.type === 'flow_complete'" class="complete-card">
                    <div class="complete-title">本轮材料的待学知识已全部完成五步循环</div>
                    <div class="complete-list">
                      <span v-for="(d, di) in c.data.completed || []" :key="di" class="complete-item">
                        {{ d.knowledge }} · {{ generalizationMeta(d.generalization_level).label }}
                      </span>
                    </div>
                  </div>
                  <div v-else-if="c.type === 'flow_error'" class="flow-error-card">
                    {{ c.data.message || '推进失败' }}
                  </div>
                </template>
              </template>

              <!-- 旧全链路结果卡（保留「开始学习」两击通路） -->
              <el-card v-if="m.result" class="block result-card" shadow="never">
                <template #header>
                  <span>学诊结果：{{ m.result.knowledge }}</span>
                  <el-tag
                    size="small"
                    :type="m.result.fully_valid ? 'success' : 'warning'"
                    class="valid-tag"
                  >
                    fully_valid={{ !!m.result.fully_valid }}
                  </el-tag>
                </template>
                <pre class="json">{{ formatResult(m.result) }}</pre>
                <div class="result-actions">
                  <el-button
                    size="small"
                    :type="canStart(m.result) ? 'primary' : 'info'"
                    :disabled="!canStart(m.result) || creating"
                    :loading="startingIndex === i"
                    @click="onStartLearning(m, i)"
                  >
                    开始学习
                  </el-button>
                  <span class="start-hint muted">
                    {{ canStart(m.result) ? '携带 target_graph_id 新建知识渐构会话' : startHint(m.result) }}
                  </span>
                </div>
              </el-card>

              <!-- 引导消息（info 已由上方记忆流程引导卡片展示） -->
              <div v-if="m.guidance && m.routing?.label !== 'info'" class="guidance-card block">
                {{ m.guidance.message }}
                <span v-if="m.guidance.action_label" class="muted">
                  （建议动作：{{ m.guidance.action_label }}）
                </span>
              </div>

              <!-- 错误 -->
              <div v-if="m.error" class="error-card">错误：{{ m.error }}</div>

              <!-- 快捷动作（卡片自带 CTA 时不重复显示） -->
              <div v-if="showActions(m)" class="actions-row">
                <el-button
                  v-for="(a, ai) in m.actions"
                  :key="ai"
                  size="small"
                  :type="ai === 0 ? 'primary' : 'default'"
                  :disabled="sending || i !== messages.length - 1"
                  @click="onQuickAction(a, m)"
                >
                  {{ a.label || a.action }}
                </el-button>
              </div>

              <div
                v-if="m.role === 'assistant' && m.streaming && !m.content && !m.cards?.length && !m.routing"
                class="typing"
              >
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>
        </div>

        <!-- 输入区：对话 / 导入材料 -->
        <div class="composer-wrap">
          <div class="mode-bar">
            <div class="mode-tabs">
              <button
                type="button"
                class="mode-tab"
                :class="{ active: mode === 'chat' }"
                @click="mode = 'chat'"
              >
                对话
              </button>
              <button
                type="button"
                class="mode-tab"
                :class="{ active: mode === 'material' }"
                @click="mode = 'material'"
              >
                导入材料
              </button>
            </div>
            <span class="mode-hint">
              支持 md / pdf / txt / docx / epub 上传或粘贴教材、书籍片段；先区分知识/信息，再对话确认要构建哪些知识
            </span>
          </div>

          <template v-if="mode === 'chat'">
            <div class="composer">
              <el-input
                v-model="input"
                type="textarea"
                :rows="2"
                placeholder="例如：我想学「求导法则」（Ctrl+Enter 发送；直接粘贴教材正文 ≥240 字会自动分析材料）"
                @keydown.ctrl.enter.prevent="onSend"
              />
              <el-button type="primary" :loading="sending" class="send" @click="onSend">发送</el-button>
            </div>
          </template>

          <template v-else>
            <div class="material-composer">
              <div
                class="drop-zone"
                :class="{ dragover: dragOver }"
                @click="pickFile"
                @dragover.prevent="dragOver = true"
                @dragleave.prevent="dragOver = false"
                @drop.prevent="onDrop"
              >
                <input
                  ref="fileInput"
                  type="file"
                  accept=".md,.markdown,.txt,.pdf,.docx,.epub"
                  hidden
                  @change="onFileChange"
                />
                <template v-if="pickedFile">
                  <span class="file-badge">{{ fileExt(pickedFile.name) }}</span>
                  <b>{{ pickedFile.name }}</b>
                  <span class="ld-muted">{{ (pickedFile.size / 1024).toFixed(1) }} KB</span>
                  <span class="drop-link" @click.stop="clearFile">移除</span>
                </template>
                <template v-else>
                  <span class="drop-plus">＋</span>
                  <span>点击选择或拖拽文件到这里（.md / .pdf / .txt / .docx / .epub）</span>
                </template>
              </div>
              <div class="paste-row">
                <el-input
                  v-model="pasteTitle"
                  size="small"
                  placeholder="材料标题（可选，如：高等数学·导数章节）"
                />
              </div>
              <el-input
                v-model="pasteText"
                type="textarea"
                :rows="3"
                placeholder="或直接粘贴教材 / 讲义 / 书籍文本（Markdown、纯文本均可；超长会截取前 30000 字分析）"
              />
              <div class="material-actions">
                <span class="ld-muted">解析后我会按《学习观》区分知识与信息，并列出候选待学知识供你确认</span>
                <el-button
                  type="primary"
                  :loading="sending"
                  :disabled="!canAnalyze"
                  @click="onAnalyzeMaterial"
                >
                  分析材料中的待学知识
                </el-button>
              </div>
            </div>
          </template>
        </div>
      </section>

      <ChatSidePanel
        class="chat-side"
        :snapshot="snapshot"
        :material="activeMaterial"
        @open-learning="onOpenLearning"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, nextTick, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  getChatFlow,
  getChatHistory,
  streamChat,
  uploadMaterial,
  type StreamChatOptions,
} from '../../api/chat'
import { startSession } from '../../api/learning'
import type { SseEvent } from '../../api/sse'
import JianggouList from '../../components/JianggouList.vue'
import ChatSidePanel from '../../components/chat/ChatSidePanel.vue'
import KnowledgeCandidatesCard from '../../components/chat/KnowledgeCandidatesCard.vue'
import GraphCard from '../../components/chat/GraphCard.vue'
import DiagnosisCard from '../../components/chat/DiagnosisCard.vue'
import MaterialsCard from '../../components/chat/MaterialsCard.vue'
import CoachStageCard from '../../components/chat/CoachStageCard.vue'
import VerifyCard from '../../components/chat/VerifyCard.vue'
import VerifyResultCard from '../../components/chat/VerifyResultCard.vue'
import ReplanCard from '../../components/chat/ReplanCard.vue'
import { useLearningStore } from '../../stores/learning'
import { parseJianggou } from '../../utils/jianggou'
import { EVEN_SAMPLE_TEXT } from '../../utils/jianggouSamples'
import { generalizationMeta } from '../../utils/xuexi'

interface ChatCard {
  type: string
  data: any
  _used?: boolean
}

interface QuickAction {
  action: string
  label?: string
  payload?: Record<string, any>
}

interface ChatMsg {
  role: 'user' | 'assistant'
  content?: string
  routing?: any
  plan?: any
  progress?: any[]
  result?: any
  guidance?: any
  error?: string
  cards?: ChatCard[]
  actions?: QuickAction[]
  streaming?: boolean
}

const router = useRouter()
const sessionId = ref(`s-${Date.now()}`)
const input = ref('')
const sending = ref(false)
const messages = ref<ChatMsg[]>([])
const msgBox = ref<HTMLElement | null>(null)
const snapshot = ref<any>(null)
const activeMaterial = ref<any>(null)
const creating = ref(false)
const startingIndex = ref(-1)

// 材料导入
const mode = ref<'chat' | 'material'>('chat')
const fileInput = ref<HTMLInputElement | null>(null)
const pickedFile = ref<File | null>(null)
const pasteText = ref('')
const pasteTitle = ref('')
const dragOver = ref(false)

const canAnalyze = computed(
  () => Boolean(pickedFile.value) || pasteText.value.trim().length >= 10,
)

function useExample(text: string) {
  input.value = text
  mode.value = 'chat'
}

async function scrollBottom() {
  await nextTick()
  if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
}

// ── 旧全链路结果卡（保留既有通路）────────────────────────────
function formatResult(r: any): string {
  const { knowledge, target_graph_status, materials, slot_count, degraded_count, critic, fully_valid, run_id } = r
  const lines = [
    `knowledge: ${knowledge ?? ''}`,
    `target_graph_status: ${target_graph_status ?? r.status ?? ''}`,
    `materials: ${Array.isArray(materials) ? materials.length : 0} 条（slot=${slot_count ?? '-'}，degraded=${degraded_count ?? '-'}）`,
    `critic.passed: ${critic?.passed ?? '-'}`,
    `fully_valid: ${!!fully_valid}`,
    `target_graph_id: ${r.target_graph_id ?? '-'}`,
    `run_id: ${run_id ?? '-'}`,
  ]
  if (r.architect_issues?.length) {
    lines.push(`architect_issues: ${r.architect_issues.length} 条`)
  }
  return lines.join('\n')
}

function canStart(r: any): boolean {
  return Boolean(r?.fully_valid && r?.target_graph_id)
}

function startHint(r: any): string {
  if (!r?.target_graph_id) return '缺少全链路靶图产物（target_graph_id），暂不可开始学习。'
  if (!r?.fully_valid) return '材料尚未全部通过校验（fully_valid=false），仅 fully_valid=true 时可开始学习。'
  return ''
}

async function onStartLearning(msg: ChatMsg, idx: number) {
  const r = msg.result
  if (!canStart(r) || creating.value) return
  const knowledge = String(r?.knowledge || '').trim()
  if (!knowledge) {
    ElMessage.error('缺少知识点，无法开始学习')
    return
  }
  creating.value = true
  startingIndex.value = idx
  try {
    const res = await startSession({ knowledge, target_graph_id: String(r.target_graph_id) })
    const sid = String(res?.session?.session_id || '')
    if (!sid) throw new Error('未返回 session_id')
    const store = useLearningStore()
    store.setActiveSession(sid)
    store.mergeFailureHistory(sid, res.session?.failure_history || [])
    ElMessage.success(`已开始知识渐构：${res.session?.knowledge || knowledge}`)
    await router.push({ path: '/learning', query: { session: sid } })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || e?.message || '开始学习失败')
  } finally {
    creating.value = false
    startingIndex.value = -1
  }
}

function onOpenLearning(lid: string) {
  if (!lid) return
  const store = useLearningStore()
  store.setActiveSession(lid)
  const hist = snapshot.value?.failure_history || []
  store.mergeFailureHistory(lid, hist)
  router.push({ path: '/learning', query: { session: lid } })
}

// ── SSE 事件应用到一条 assistant 消息 ───────────────────────
function applyEvent(m: ChatMsg, ev: SseEvent) {
  switch (ev.type) {
    case 'routing_decision':
      m.routing = ev
      break
    case 'pipeline_plan':
      m.plan = ev
      break
    case 'progress':
      m.progress = [...(m.progress || []), ev]
      break
    case 'result':
      m.result = ev.result
      break
    case 'guidance':
      m.guidance = ev
      break
    case 'token':
      m.content = (m.content || '') + (ev.content || '')
      break
    case 'error':
      m.error = ev.message || '未知错误'
      break
    case 'history':
      m.content = `（已载入会话记忆：${ev.turn_count ?? 0} 轮）\n`
      break
    case 'material':
      activeMaterial.value = ev.material
      if (snapshot.value) snapshot.value = { ...snapshot.value, material: ev.material }
      break
    case 'knowledge_candidates': {
      // 分析完成：清掉「正在阅读材料…」瞬时进度胶囊
      m.progress = []
      const card: ChatCard = {
        type: 'candidates',
        data: {
          candidates: ev.candidates || [],
          material: ev.material,
          warnings: ev.warnings || [],
          defaultSelected: ev.selected || [],
        },
      }
      m.cards = [...(m.cards || []), card]
      if (ev.material) activeMaterial.value = ev.material
      break
    }
    case 'card':
      if (ev.card_type) {
        m.progress = []
        m.cards = [
          ...(m.cards || []),
          { type: String(ev.card_type), data: ev.data || {} },
        ]
      }
      break
    case 'actions':
      m.actions = Array.isArray(ev.actions) ? ev.actions : []
      break
    case 'flow_snapshot':
      if (ev.snapshot) {
        snapshot.value = ev.snapshot
        if (ev.snapshot.material) activeMaterial.value = ev.snapshot.material
      }
      break
    case 'done':
    default:
      break
  }
}

// ── 统一发送（普通消息 / 结构化动作）────────────────────────
async function runStream(
  message: string,
  opts: StreamChatOptions | undefined,
  pushUser = true,
) {
  if (sending.value) return
  if (pushUser) messages.value.push({ role: 'user', content: message })
  messages.value.push({ role: 'assistant', streaming: true })
  const current = messages.value[messages.value.length - 1]
  sending.value = true
  await scrollBottom()
  try {
    await streamChat(
      sessionId.value,
      message,
      (ev: SseEvent) => {
        applyEvent(current, ev)
        scrollBottom()
      },
      opts,
    )
  } catch (e: any) {
    current.error = e?.response?.data?.detail || e?.message || '请求失败'
  } finally {
    current.streaming = false
    sending.value = false
    await scrollBottom()
  }
}

async function onSend() {
  const text = input.value.trim()
  if (!text || sending.value) return
  input.value = ''
  mode.value = 'chat'
  await runStream(text, undefined, true)
}

function actionMessage(a: QuickAction, m?: ChatMsg): string {
  if (a.action === 'confirm_knowledge') {
    const card = (m?.cards || []).find((c) => c.type === 'candidates')
    if (card) {
      const picked = (card.data.candidates || []).filter(
        (c: any) => c.kind !== 'information' && (card.data.defaultSelected || []).includes(c.id),
      )
      if (picked.length) return `确认学习：${picked.map((c: any) => c.knowledge).join('、')}`
    }
    return '确认并生成学习材料'
  }
  if (a.action === 'advance_inherit') return '完成本段，推进下一段'
  if (a.action === 'submit_answers') return '提交验证答案'
  if (a.action === 'continue_learning') return '继续推进五步循环'
  if (a.action === 'extract_knowledge') return '分析材料中的待学知识'
  return a.label || a.action
}

async function onQuickAction(a: QuickAction, m: ChatMsg) {
  const msg = actionMessage(a, m)
  await runStream(msg, { action: a.action, payload: a.payload || {} }, true)
}

async function onConfirmCandidates(ids: string[], m: ChatMsg, card: ChatCard) {
  if (sending.value || !ids.length) return
  card._used = true
  const picked = (card.data.candidates || []).filter((c: any) => ids.includes(c.id))
  const names = picked.map((c: any) => c.knowledge).join('、')
  await runStream(`确认学习：${names}`, { action: 'confirm_knowledge', payload: { selected: ids } }, true)
}

async function onSubmitAnswers(answers: Record<string, string>, m: ChatMsg, card: ChatCard) {
  if (sending.value || !Object.keys(answers).length) return
  card._used = true
  await runStream('提交验证答案', { action: 'submit_answers', payload: { answers } }, true)
}

function showActions(m: ChatMsg): boolean {
  if (!m.actions?.length) return false
  const ownCta = (m.cards || []).some((c) => c.type === 'candidates' || c.type === 'verify')
  return !ownCta
}

// ── 材料导入 ────────────────────────────────────────────────
function fileExt(name: string): string {
  const ext = name.split('.').pop() || ''
  return ext.toUpperCase()
}

function pickFile() {
  fileInput.value?.click()
}

function clearFile() {
  pickedFile.value = null
  if (fileInput.value) fileInput.value.value = ''
}

function onFileChange(e: Event) {
  const target = e.target as HTMLInputElement
  const file = target.files?.[0] || null
  if (file) pickedFile.value = file
}

function onDrop(e: DragEvent) {
  dragOver.value = false
  const file = e.dataTransfer?.files?.[0] || null
  if (file) pickedFile.value = file
}

async function onAnalyzeMaterial() {
  if (sending.value || !canAnalyze.value) return
  const file = pickedFile.value
  const text = pasteText.value.trim()
  const title = pasteTitle.value.trim()
  try {
    if (file) {
      messages.value.push({
        role: 'user',
        content: `上传材料：《${file.name}》（${(file.size / 1024).toFixed(1)} KB）`,
      })
      await scrollBottom()
      sending.value = true
      let uploaded: any
      try {
        uploaded = await uploadMaterial(sessionId.value, file)
      } catch (e: any) {
        sending.value = false
        messages.value.push({
          role: 'assistant',
          error: e?.response?.data?.detail || e?.message || '材料上传失败',
        })
        return
      } finally {
        sending.value = false
      }
      if (uploaded?.material) activeMaterial.value = uploaded.material
      clearFile()
      await scrollBottom()
      await runStream('请分析这份材料中的待学知识', { action: 'extract_knowledge', payload: {} }, false)
    } else {
      messages.value.push({
        role: 'user',
        content: `粘贴材料：《${title || '未命名材料'}》（${text.length} 字）`,
      })
      await scrollBottom()
      await runStream(
        `请分析这份材料：《${title || '未命名材料'}》中的待学知识`,
        { action: 'ingest_material', payload: { text, title: title || '粘贴材料' } },
        false,
      )
    }
    pasteText.value = ''
    pasteTitle.value = ''
    mode.value = 'chat'
  } catch (e: any) {
    ElMessage.error(e?.message || '材料分析失败')
  }
}

// ── 历史 / 新会话 / 示例 ───────────────────────────────────
function onNewSession() {
  sessionId.value = `s-${Date.now()}`
  messages.value = []
  snapshot.value = null
  activeMaterial.value = null
  mode.value = 'chat'
  input.value = ''
  clearFile()
  pasteText.value = ''
  pasteTitle.value = ''
}

function onEvenSample() {
  messages.value.push({ role: 'user', content: '演示：书表 34-2 偶数示例材料（渐构段落）' })
  messages.value.push({
    role: 'assistant',
    content: `按渐构段落呈现 **偶数示例**（书表 34-2，长例默认折叠）：\n\n${EVEN_SAMPLE_TEXT}`,
  })
  scrollBottom()
}

async function onLoadHistory() {
  try {
    const data = await getChatHistory(sessionId.value)
    const list: ChatMsg[] = (data.messages || []).map((it: any) => ({
      role: it.role === 'user' ? 'user' : 'assistant',
      content: it.content,
    }))
    messages.value = list
    ElMessage.success(`已加载历史 ${list.length} 条（轮数 ${data.turn_count ?? 0}）`)
    // 尽量恢复服务端链路快照与待办卡片（后端不可用时静默降级）
    try {
      const flow = await getChatFlow(sessionId.value)
      if (flow?.snapshot) snapshot.value = flow.snapshot
      if (flow?.material) activeMaterial.value = flow.material
      const restore: ChatMsg = { role: 'assistant', content: '（已恢复对话状态）', cards: [] }
      if (flow?.candidates?.length && flow.snapshot?.phase === 'selecting') {
        restore.cards!.push({
          type: 'candidates',
          data: {
            candidates: flow.candidates,
            material: flow.material,
            defaultSelected: flow.selected || [],
          },
        })
      }
      if (flow?.pending?.card_type) {
        restore.cards!.push({ type: flow.pending.card_type, data: flow.pending.data || {} })
        restore.actions = flow.pending.actions || []
      }
      if (restore.cards!.length) messages.value.push(restore)
    } catch {
      // 静态/模拟环境没有 flow 接口：忽略恢复
    }
    await scrollBottom()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载历史失败')
  }
}
</script>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 104px);
  min-height: 560px;
}
.chat-hero {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.chat-hero h2 {
  margin: 2px 0 2px;
  font-size: 22px;
  color: var(--ld-ink);
}
.chat-sub {
  margin: 0;
  color: var(--ld-muted);
  font-size: 13px;
}
.hero-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.chat-body {
  flex: 1;
  min-height: 0;
  display: flex;
  gap: 14px;
  align-items: stretch;
}
.chat-main {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.chat-side {
  flex: 0 0 280px;
  width: 280px;
  max-height: 100%;
}
.messages {
  flex: 1;
  overflow-y: auto;
  border: 1px solid var(--ld-line-soft);
  border-radius: var(--ld-radius);
  padding: 16px;
  background:
    radial-gradient(600px 200px at 100% 0, rgba(47, 111, 235, 0.05), transparent 65%),
    #fbfcff;
}
.empty {
  max-width: 560px;
  margin: 34px auto 0;
  text-align: center;
}
.empty-mark {
  width: 46px;
  height: 46px;
  border-radius: 14px;
  margin: 0 auto 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 20px;
  color: #fff;
  background: var(--ld-grad);
  box-shadow: 0 6px 18px rgba(47, 111, 235, 0.3);
}
.empty h3 {
  margin: 0 0 8px;
  font-size: 17px;
  color: var(--ld-ink);
}
.empty-lead {
  margin: 0 0 14px;
  font-size: 13px;
  color: var(--ld-muted);
  line-height: 1.75;
}
.empty-lead strong {
  color: #374151;
}
.empty-examples {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  margin-bottom: 14px;
}
.example-chip {
  border: 1px solid #dbe5fb;
  background: #fff;
  color: var(--ld-primary);
  font-size: 12px;
  padding: 6px 12px;
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.15s;
}
.example-chip:hover {
  background: var(--ld-primary-soft);
  border-color: var(--ld-primary);
}
.empty-hint {
  font-size: 12px;
  color: var(--ld-faint);
  line-height: 1.7;
}
.msg {
  display: flex;
  gap: 8px;
  margin-bottom: 14px;
  align-items: flex-start;
}
.msg.user {
  justify-content: flex-end;
}
.avatar {
  flex: none;
  width: 30px;
  height: 30px;
  border-radius: 9px;
  background: var(--ld-grad);
  color: #fff;
  font-size: 13px;
  font-weight: 800;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-top: 2px;
  box-shadow: 0 3px 10px rgba(47, 111, 235, 0.28);
}
.bubble {
  max-width: min(820px, 88%);
  background: #fff;
  border-radius: 12px;
  padding: 10px 13px;
  box-shadow: 0 1px 4px rgba(17, 24, 39, 0.06);
  border: 1px solid var(--ld-line-soft);
  min-width: 0;
}
.msg.user .bubble {
  background: var(--ld-primary);
  border-color: var(--ld-primary);
  color: #fff;
  border-bottom-right-radius: 4px;
}
.msg.assistant .bubble {
  border-top-left-radius: 4px;
}
.bubble :deep(.jg-paragraph.plain) {
  color: inherit;
}
.msg.user .bubble :deep(.jg-content) {
  color: #fff;
  font-size: 14px;
}
.msg.user .bubble :deep(.jg-content code) {
  background: rgba(255, 255, 255, 0.22);
  color: #fff;
}
.msg.user .bubble :deep(pre) {
  background: rgba(0, 0, 0, 0.22);
}
.msg.user .bubble :deep(pre code),
.msg.user .bubble :deep(pre code span) {
  color: #fff;
}
.block {
  margin-top: 8px;
}
.routing-note {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 6px;
  font-size: 11px;
  color: var(--ld-faint);
}
.routing-chip {
  padding: 0 7px;
  border-radius: 999px;
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
  font-weight: 600;
  line-height: 18px;
}
.routing-reason {
  line-height: 1.5;
}
.plan-card :deep(.el-card__header) {
  padding: 8px 12px;
  font-size: 12px;
  color: #92400e;
  background: #fffbeb;
}
.plan-card :deep(.el-card__body) {
  padding: 10px 12px;
}
.plan-step {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 6px;
  font-size: 13px;
}
.plan-step:last-child {
  margin-bottom: 0;
}
.progress-row {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.progress-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11px;
  padding: 2px 9px;
  border-radius: 999px;
  background: #f3f6fc;
  color: #4b5563;
  line-height: 18px;
}
.pulse {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--ld-primary);
  animation: pulse 1.1s infinite ease-in-out;
}
@keyframes pulse {
  0%,
  100% {
    opacity: 0.35;
    transform: scale(0.85);
  }
  50% {
    opacity: 1;
    transform: scale(1.1);
  }
}
.info-guide-card {
  border: 1px solid #f3d19e;
  border-left: 4px solid #e6a23c;
  border-radius: 6px;
  padding: 10px 12px;
  background: #fdf6ec;
  line-height: 1.65;
}
.info-guide-head {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
  color: #b88230;
}
.info-badge {
  font-size: 11px;
  font-weight: 700;
  color: #fff;
  background: #e6a23c;
  border-radius: 3px;
  padding: 1px 6px;
}
.info-guide-lead {
  margin: 0 0 6px;
  font-size: 13px;
  color: #303133;
}
.info-guide-msg {
  margin: 0 0 4px;
  font-size: 13px;
  color: #606266;
}
.info-guide-meta {
  margin: 0;
  font-size: 12px;
  color: #909399;
}
.done-card {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-top: 8px;
  padding: 9px 11px;
  border-radius: 10px;
  background: #f0fdf4;
  border: 1px solid #c9ebd4;
  font-size: 13px;
}
.done-badge {
  font-size: 11px;
  font-weight: 700;
  color: #fff;
  background: #16a34a;
  padding: 1px 7px;
  border-radius: 5px;
}
.complete-card {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  background: linear-gradient(120deg, #eef4ff, #f5f0ff);
  border: 1px solid #dbe5fb;
}
.complete-title {
  font-size: 13px;
  font-weight: 700;
  color: var(--ld-primary-dark);
  margin-bottom: 6px;
}
.complete-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.complete-item {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 6px;
  background: #fff;
  color: #374151;
  border: 1px solid var(--ld-line-soft);
}
.flow-error-card {
  margin-top: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--ld-lower-bg);
  color: #9b3b3b;
  font-size: 12px;
  line-height: 1.6;
}
.result-card :deep(.el-card__header) {
  padding: 8px 12px;
  font-size: 13px;
}
.result-card :deep(.el-card__body) {
  padding: 10px 12px;
}
.guidance-card {
  padding: 8px 10px;
  border-radius: 8px;
  background: #fdf6ec;
  border: 1px solid #f3d19e;
  font-size: 12px;
  color: #8a6d3b;
  line-height: 1.65;
}
.error-card {
  margin-top: 8px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--ld-lower-bg);
  color: #b91c1c;
  font-size: 12px;
}
.actions-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
  padding-top: 9px;
  border-top: 1px dashed var(--ld-line);
}
.typing {
  display: flex;
  gap: 4px;
  padding: 4px 2px;
}
.typing span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #c7d2fe;
  animation: blink 1.2s infinite ease-in-out;
}
.typing span:nth-child(2) {
  animation-delay: 0.18s;
}
.typing span:nth-child(3) {
  animation-delay: 0.36s;
}
@keyframes blink {
  0%,
  80%,
  100% {
    opacity: 0.25;
    transform: translateY(0);
  }
  40% {
    opacity: 1;
    transform: translateY(-2px);
  }
}
.muted {
  color: #909399;
  font-size: 12px;
}
.valid-tag {
  margin-left: 10px;
}
.json {
  margin: 0;
  white-space: pre-wrap;
  font-size: 12px;
  color: #303133;
  font-family: 'Consolas', 'Menlo', monospace;
  line-height: 1.65;
}
.result-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
  flex-wrap: wrap;
}
.start-hint {
  font-size: 12px;
}
.composer-wrap {
  border: 1px solid var(--ld-line-soft);
  border-radius: var(--ld-radius);
  background: #fff;
  padding: 10px 12px 12px;
  box-shadow: var(--ld-shadow);
}
.mode-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.mode-tabs {
  display: inline-flex;
  padding: 2px;
  border-radius: 9px;
  background: #f1f4f9;
}
.mode-tab {
  border: none;
  background: transparent;
  padding: 4px 14px;
  border-radius: 7px;
  font-size: 12px;
  color: #6b7280;
  cursor: pointer;
  font-family: inherit;
}
.mode-tab.active {
  background: #fff;
  color: var(--ld-primary);
  font-weight: 700;
  box-shadow: 0 1px 4px rgba(17, 24, 39, 0.08);
}
.mode-hint {
  font-size: 11px;
  color: var(--ld-faint);
}
.composer {
  display: flex;
  gap: 10px;
  align-items: flex-end;
}
.send {
  height: 54px;
  min-width: 84px;
}
.material-composer {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.drop-zone {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  padding: 10px 12px;
  border: 1.5px dashed #cbd5e1;
  border-radius: 9px;
  background: #fafcff;
  cursor: pointer;
  font-size: 13px;
  color: #4b5563;
  transition: all 0.15s;
}
.drop-zone:hover,
.drop-zone.dragover {
  border-color: var(--ld-primary);
  background: var(--ld-primary-soft);
}
.drop-plus {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
}
.file-badge {
  font-size: 10px;
  font-weight: 700;
  color: #fff;
  background: var(--ld-upper);
  padding: 1px 6px;
  border-radius: 4px;
}
.drop-link {
  margin-left: auto;
  color: var(--ld-lower);
  font-size: 12px;
  cursor: pointer;
}
.material-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
@media (max-width: 1240px) {
  .chat-side {
    flex: 0 0 232px;
    width: 232px;
  }
}
@media (max-width: 920px) {
  .chat-side {
    display: none;
  }
}
@media (max-width: 760px) {
  .chat-page {
    height: auto;
  }
  .messages {
    min-height: 420px;
  }
  .composer {
    flex-direction: column;
    align-items: stretch;
  }
  .send {
    height: 36px;
  }
}
</style>
