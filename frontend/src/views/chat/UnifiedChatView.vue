<template>
  <div class="chat-page">
    <div class="chat-head">
      <h2>AI 诊学助手</h2>
      <p class="chat-sub">判断你要学什么、带你该去的地方</p>
    </div>
    <div class="toolbar">
      <el-input v-model="sessionId" placeholder="会话 ID" style="width: 260px" />
      <el-button @click="onLoadHistory">加载历史</el-button>
      <el-button @click="onNewSession">新会话</el-button>
      <el-button @click="onEvenSample">偶数示例（表 34-2）</el-button>
      <span class="tip">
        SSE 事件：routing_decision → pipeline_plan → progress → result / guidance → done
      </span>
    </div>

    <div ref="msgBox" class="messages">
      <div v-if="!messages.length" class="empty">
        说出你想学的知识点（如「求导法则」），我会判断你要学什么、带你到该去的地方：
        拆靶图 → 配材料 → 语义评审；如果是信息，则引导你走记忆流程。
      </div>
      <div v-for="(m, i) in messages" :key="i" class="msg" :class="m.role">
        <div class="bubble">
          <!-- 内容：含渐构段落（#d/#e/#t/#v/#c）时按渐构段落组件渲染，否则走轻量 Markdown -->
          <template v-if="m.content">
            <JianggouList v-if="hasJianggou(m.content)" :items="parseJianggou(m.content)" empty-text="" />
            <div v-else class="text md" v-html="renderMarkdown(m.content)"></div>
          </template>

          <!-- 路由决策卡片（info 走下方专用记忆流程引导卡片） -->
          <el-alert
            v-if="m.routing && m.routing.label !== 'info'"
            :title="`路由：${m.routing.display || m.routing.label}（${m.routing.label}）`"
            :description="`置信度 ${m.routing.confidence}，执行模式 ${m.routing.execution_mode}｜${m.routing.reason}`"
            type="info"
            :closable="false"
            show-icon
            class="block"
          />

          <!-- H1 判别：路由 label=info → 「这是信息，走记忆流程」引导卡片（不渲染靶图） -->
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

          <!-- 全链路三步计划 -->
          <el-card v-if="m.plan" class="block" shadow="never">
            <template #header>{{ m.plan.title }}：{{ m.plan.intro }}</template>
            <div v-for="s in m.plan.steps" :key="s.step" class="plan-step">
              <el-tag size="small" type="warning">步骤 {{ s.step }}</el-tag>
              <b>{{ s.label }}</b>
              <span class="muted">{{ s.desc }}</span>
            </div>
          </el-card>

          <!-- 阶段进度 -->
          <div v-if="m.progress?.length" class="block">
            <el-tag v-for="(p, pi) in m.progress" :key="pi" size="small" class="prog">
              {{ p.label }}
            </el-tag>
          </div>

          <!-- 最终结果 -->
          <el-card v-if="m.result" class="block" shadow="never">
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
            <!-- 全链路产物 → 知识渐构：仅 fully_valid=true 高亮可点；info 引导卡片不走这里 -->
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
          <el-alert
            v-if="m.guidance && m.routing?.label !== 'info'"
            :title="m.guidance.message"
            :description="m.guidance.action_label ? `建议动作：${m.guidance.action_label}（${m.guidance.action_url || '本页' }）` : ''"
            type="warning"
            :closable="false"
            show-icon
            class="block"
          />

          <!-- 错误 -->
          <el-alert
            v-if="m.error"
            :title="`错误：${m.error}`"
            type="error"
            :closable="false"
            show-icon
            class="block"
          />
        </div>
      </div>
    </div>

    <div class="composer">
      <el-input
        v-model="input"
        type="textarea"
        :rows="2"
        placeholder="例如：我想学「求导法则」，请帮我拆靶图并配材料（Ctrl+Enter 发送）"
        @keydown.ctrl.enter.prevent="onSend"
      />
      <el-button type="primary" :loading="sending" class="send" @click="onSend">发送</el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { nextTick, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getChatHistory, streamChat } from '../../api/chat'
import { startSession } from '../../api/learning'
import type { SseEvent } from '../../api/sse'
import JianggouList from '../../components/JianggouList.vue'
import { useLearningStore } from '../../stores/learning'
import { parseJianggou } from '../../utils/jianggou'
import { EVEN_SAMPLE_TEXT } from '../../utils/jianggouSamples'
import { renderMarkdown } from '../../utils/markdown'

interface ChatMsg {
  role: 'user' | 'assistant'
  content?: string
  routing?: any
  plan?: any
  progress?: any[]
  result?: any
  guidance?: any
  error?: string
}

const sessionId = ref(`s-${Date.now()}`)
const input = ref('')
const sending = ref(false)
const messages = ref<ChatMsg[]>([])
const msgBox = ref<HTMLElement | null>(null)
const router = useRouter()
const creating = ref(false)
const startingIndex = ref(-1)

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

// 仅 fully_valid=true 且带 target_graph_id 的全链路结果才高亮可点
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

async function scrollBottom() {
  await nextTick()
  if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
}

function onNewSession() {
  sessionId.value = `s-${Date.now()}`
  messages.value = []
}

function hasJianggou(text?: string): boolean {
  return parseJianggou(text || '').some((p) => Boolean(p.marker))
}

// 书表 34-2 偶数示例：同一份示例与材料页（EVEN_SAMPLE_MATERIALS）渲染一致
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
    await scrollBottom()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载历史失败')
  }
}

async function onSend() {
  const text = input.value.trim()
  if (!text || sending.value) return
  input.value = ''
  messages.value.push({ role: 'user', content: text })
  const assistant: ChatMsg = { role: 'assistant', progress: [] }
  messages.value.push(assistant)
  const current = messages.value[messages.value.length - 1]
  sending.value = true
  await scrollBottom()
  try {
    await streamChat(sessionId.value, text, (ev: SseEvent) => {
      switch (ev.type) {
        case 'routing_decision':
          current.routing = ev
          break
        case 'pipeline_plan':
          current.plan = ev
          break
        case 'progress':
          current.progress!.push(ev)
          break
        case 'result':
          current.result = ev.result
          break
        case 'guidance':
          current.guidance = ev
          break
        case 'token':
          current.content = (current.content || '') + (ev.content || '')
          break
        case 'error':
          current.error = ev.message || '未知错误'
          break
        case 'history':
          current.content = `（已载入会话记忆：${ev.turn_count ?? 0} 轮）\n`
          break
        case 'done':
        default:
          break
      }
      scrollBottom()
    })
  } catch (e: any) {
    current.error = e?.message || '请求失败'
  } finally {
    sending.value = false
    await scrollBottom()
  }
}
</script>

<style scoped>
.chat-page {
  display: flex;
  flex-direction: column;
  height: calc(100vh - 140px);
}
.chat-head {
  margin-bottom: 8px;
}
.chat-head h2 {
  margin: 0 0 2px;
  font-size: 20px;
}
.chat-sub {
  margin: 0;
  color: #606266;
  font-size: 13px;
}
.toolbar {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 10px;
}
.tip {
  color: #909399;
  font-size: 12px;
}
.messages {
  flex: 1;
  overflow-y: auto;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 12px;
  background: #fafafa;
}
.empty {
  color: #909399;
  text-align: center;
  margin-top: 48px;
  font-size: 13px;
}
.msg {
  display: flex;
  margin-bottom: 12px;
}
.msg.user {
  justify-content: flex-end;
}
.bubble {
  max-width: 82%;
  background: #fff;
  border-radius: 8px;
  padding: 8px 12px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.08);
}
.msg.user .bubble {
  background: #409eff;
  color: #fff;
}
.text {
  white-space: pre-wrap;
  line-height: 1.6;
}
.text :deep(strong) {
  font-weight: 700;
}
.text :deep(code) {
  background: rgba(0, 0, 0, 0.06);
  padding: 1px 4px;
  border-radius: 3px;
  font-family: 'Consolas', 'Menlo', monospace;
}
.block {
  margin-top: 8px;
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
.plan-step {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 6px;
  font-size: 13px;
}
.muted {
  color: #909399;
}
.prog {
  margin: 4px 6px 0 0;
}
.valid-tag {
  margin-left: 10px;
}
.json {
  margin: 0;
  white-space: pre-wrap;
  font-size: 12px;
  color: #303133;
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
.composer {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}
.send {
  align-self: flex-end;
  height: 54px;
}
</style>
