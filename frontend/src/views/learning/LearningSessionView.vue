<template>
  <div class="learning-page">
    <div class="page-head">
      <h2>知识渐构</h2>
      <el-button size="small" @click="demoVisible = true">材料页示例：书表 34-2 偶数</el-button>
    </div>
    <p class="desc">
      按《学习观》第 34 章五步循环，以<strong>模型（子模型）</strong>为单位推进：
      描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型 → 复诊。
      第二次起从「评估学况」开始；复诊后回到评估学况而非第一屏；进度落库支持断点续学。
    </p>

    <el-row :gutter="16">
      <!-- 左：会话列表 + 新建 -->
      <el-col :span="5">
        <el-card class="block" shadow="never">
          <template #header>
            <div class="card-head">
              <span>进行中的知识渐构（断点续学）</span>
              <el-button size="small" link @click="loadSessions">刷新</el-button>
            </div>
          </template>
          <div v-if="!sessions.length" class="muted">暂无会话，先在下方开始一次学习。</div>
          <div
            v-for="s in sessions"
            :key="s.session_id"
            class="session-item"
            :class="{ active: session?.session_id === s.session_id }"
            @click="loadSession(s.session_id)"
          >
            <div class="session-title">
              <b>{{ s.knowledge }}</b>
              <el-tag size="small" type="info">第 {{ s.round || 1 }} 轮</el-tag>
            </div>
            <div class="muted">
              {{ stageLabelOf(s.stage) }} · {{ formatTime(s.updated_at) }}
            </div>
          </div>
        </el-card>

        <el-card class="block" shadow="never">
          <template #header>开始新的知识渐构</template>
          <el-form label-position="top" size="small">
            <el-form-item label="待学知识点">
              <el-input v-model="newKnowledge" placeholder="如：求导法则" />
            </el-form-item>
            <el-collapse>
              <el-collapse-item title="学情画像（可选，Intake 采集）" name="profile">
                <el-input
                  v-model="intakeText"
                  type="textarea"
                  :rows="2"
                  placeholder="描述你的学习情况，如：零基础，以前背过公式但不会用"
                />
                <div class="row">
                  <el-input v-model="goalHint" placeholder="学习目标（可选）" />
                  <el-button size="small" :loading="intakeLoading" @click="onIntake">采集画像</el-button>
                </div>
                <p v-if="profile" class="muted profile-line">
                  已采集：目标 {{ profile.goal || '—' }}；方向 {{ profile.preferred_direction || '—' }}
                </p>
              </el-collapse-item>
            </el-collapse>
            <el-button
              type="primary"
              class="start-btn"
              :loading="starting"
              :disabled="!newKnowledge.trim()"
              @click="onStartSession"
            >
              开始知识渐构
            </el-button>
          </el-form>
          <p class="muted tip">继续已有学习请点左侧列表（自动恢复到子模型 + 阶段游标）。</p>
        </el-card>
      </el-col>

      <!-- 中：循环主体 -->
      <el-col :span="10">
        <el-empty v-if="!session" description="选择左侧条目，或开始一次新的知识渐构" />

        <template v-else>
          <!-- 循环阶段条 -->
          <el-card class="block" shadow="never">
            <div class="loop-head">
              <div>
                <b class="loop-title">{{ session.knowledge }}</b>
                <el-tag size="small" class="tag-sm" type="warning">第 {{ round }} 轮</el-tag>
                <el-tag size="small" class="tag-sm" type="info">session {{ session.session_id }}</el-tag>
              </div>
              <div class="muted">
                断点续学：{{ stageLabelOf(stage) }}
                <template v-if="currentStageCard">
                  · {{ currentStageCard.submodel_name || currentSubmodelId }} ·
                  {{ currentStageCard.phase_label || currentStageCard.phase }}
                </template>
              </div>
            </div>
            <el-steps :active="stepIndex" finish-status="success" align-center class="steps">
              <el-step v-for="s in STAGES" :key="s.key" :title="s.label" />
            </el-steps>
          </el-card>

          <!-- 当前步骤操作 -->
          <el-card class="block" shadow="never">
            <template #header>
              <span>当前步骤：{{ stageLabelOf(stage) }}</span>
            </template>

            <!-- describe -->
            <div v-if="stage === 'describe'">
              <p class="muted">
                描述知识：Architect 把知识点拆成三件套渐构靶图。产物只是<strong>初稿脚手架</strong>，
                三个表述之后由你在右侧靶图画布自己总结。
              </p>
              <el-button type="primary" :loading="stepping" @click="runStep()">
                执行「描述知识」（拆解初稿靶图）
              </el-button>
              <p v-if="event?.type === 'describe'" class="muted result-line">
                拆解结果：{{ event.status }}；子模型 {{ event.submodel_count ?? '-' }} 个；
                问题 {{ (event.issues || []).length }} 条
              </p>
              <div v-if="session.graph" class="graph-summary">
                <span class="muted">
                  子模型：{{ (session.graph.submodels || []).map((x: any) => `${x.id} ${x.name || ''}`).join('；') }}
                </span>
              </div>
            </div>

            <!-- evaluate -->
            <div v-else-if="stage === 'evaluate'">
              <p class="muted">
                评估学况：七项诊断（适配解释、适配拆分、既有正负迁移等）；有上一轮验证反馈时会结合反馈再推测。
              </p>
              <el-button type="primary" :loading="stepping" @click="runStep()">
                {{ session.verification ? '重新评估学况（结合验证反馈）' : '执行「评估学况」（七项诊断）' }}
              </el-button>
              <template v-if="session.diagnosis">
                <p class="muted result-line">
                  建议方向：<el-tag size="small">{{ session.diagnosis.recommended_direction }}</el-tag>
                  ｜摘要：{{ session.diagnosis.summary }}
                </p>
                <el-table :data="session.diagnosis.items || []" size="small" border>
                  <el-table-column prop="key" label="维度" width="120" />
                  <el-table-column prop="name" label="名称" width="100" />
                  <el-table-column prop="verdict" label="判断" min-width="220" show-overflow-tooltip />
                  <el-table-column prop="severity" label="严重度" width="90" />
                </el-table>
                <div v-if="session.diagnosis.material_hints?.length" class="hints">
                  <el-tag
                    v-for="(h, hi) in session.diagnosis.material_hints"
                    :key="hi"
                    type="warning"
                    class="hint-tag"
                  >
                    {{ h }}
                  </el-tag>
                </div>
              </template>
            </div>

            <!-- materials -->
            <div v-else-if="stage === 'materials'">
              <p class="muted">
                制定材料：MaterialSmith 按九类材料枚举配齐槽位，并在制定材料阶段就设计好 verify 验证材料；
                Critic 做六维语义评审。
              </p>
              <el-button type="primary" :loading="stepping" @click="runStep()">
                执行「制定材料」（MaterialSmith + Critic）
              </el-button>
              <p v-if="session.critic && Object.keys(session.critic).length" class="muted result-line">
                材料 {{ (session.materials || []).length }} 条；Critic 评审：
                {{ session.critic.passed ? '通过' : '未通过' }}
              </p>
            </div>

            <!-- inherit -->
            <div v-else-if="stage === 'inherit'">
              <p class="muted">
                继承模型（Coach 五阶段：定向 → 示范 → 练习 → 变式 → 反馈）。按子模型逐段推进，
                逐段到达即可操作，不把全部阶段收齐后一次性浏览。
              </p>
              <div v-if="!currentStageCard">
                <el-button type="primary" :loading="stepping" @click="runStep()">
                  开始「继承模型」（生成阶段化会话）
                </el-button>
              </div>
              <template v-else>
                <div class="stage-panel">
                  <div class="stage-head">
                    <el-tag>{{ currentStageCard.phase_label }}（{{ currentStageCard.phase }}）</el-tag>
                    <b>{{ currentStageCard.title }}</b>
                    <span class="muted">
                      子模型：{{ currentStageCard.submodel_name || currentStageCard.submodel_id }}
                    </span>
                    <span class="muted progress-hint">
                      第 {{ (session.cursor || 0) + 1 }} / {{ coachStages.length }} 段
                    </span>
                  </div>
                  <p class="instruction">{{ currentStageCard.instruction }}</p>
                  <JianggouList v-if="currentStageParas.length" :items="currentStageParas" empty-text="" />
                  <p v-else class="muted">该阶段为引导提示（无材料），请按 instruction 执行。</p>
                </div>
                <div class="row">
                  <el-button type="primary" :loading="stepping" @click="runStep({ advance: true })">
                    {{
                      (session.cursor || 0) + 1 >= coachStages.length
                        ? '完成本阶段，进入验证模型'
                        : '完成本阶段，进入下一阶段'
                    }}
                  </el-button>
                  <span v-if="completedStages.length" class="muted">
                    已完成阶段：{{ completedStages.map((x: any) => x.phase_label || x.phase).join(' → ') }}
                  </span>
                </div>
              </template>
            </div>

            <!-- verify -->
            <div v-else-if="stage === 'verify'">
              <p class="muted">
                验证模型：用制定材料阶段设计好的验证材料（未见情境）检验泛化；
                出题失败保持待验证（pending），不把未验证当作学会。
              </p>
              <div v-if="!pendingItems.length">
                <el-button type="primary" :loading="stepping" @click="runStep()">
                  生成验证题（未见情况）
                </el-button>
              </div>
              <template v-else>
                <div v-for="item in pendingItems" :key="item.submodel_id" class="verify-item">
                  <p>
                    <el-tag size="small" :type="item.kind === 'learn' ? 'success' : 'warning'">
                      {{ item.kind === 'learn' ? '学习所验证的能力（泛化未见）' : '记忆所验证的能力（重现已见）' }}
                    </el-tag>
                    <b>{{ item.submodel_name || item.submodel_id }}</b>：{{ item.question }}
                  </p>
                  <el-input
                    v-model="answers[item.submodel_id]"
                    type="textarea"
                    :rows="2"
                    placeholder="写下你的推测过程（学习验证看泛化未见，不要复述定义）"
                  />
                </div>
                <el-button type="primary" :loading="stepping" :disabled="!hasAnswers" @click="submitAnswers">
                  提交答案并判分
                </el-button>
              </template>
            </div>

            <!-- replan -->
            <div v-else-if="stage === 'replan'">
              <p class="muted">
                复诊：Replanner 定位失败类型（记言待学 / 下层丢失 / 上层丢失 / 下上错配 / 判联错配 / 编码繁重），
                决定改材料（回评估学况）还是重拆靶图（回描述知识）。
              </p>
              <el-button type="primary" :loading="stepping" @click="runStep()">
                执行「复诊」（失败归类 + 分类改方）
              </el-button>
              <el-alert
                v-if="lastDecision"
                :title="`复诊结论：${decisionTitle(lastDecision)}`"
                :description="lastDecision.reason || ''"
                type="warning"
                :closable="false"
                show-icon
                class="replan-alert"
              />
            </div>

            <!-- done -->
            <div v-else-if="stage === 'done'">
              <el-alert
                title="泛化能力达标：本轮学习循环完成"
                description="记忆所验证的是重现已见情况的能力，学习所验证的是泛化未见情况的能力。可前往知识档案查看 mastery 与历史。"
                type="success"
                :closable="false"
                show-icon
              />
              <div class="row">
                <el-button type="primary" @click="$router.push('/knowledge')">查看知识档案</el-button>
                <el-button @click="$router.push('/dashboard')">回到学诊工作台</el-button>
              </div>
            </div>
          </el-card>

          <!-- 逐事件消息流：step 事件到达即插入，不做批量缓冲 -->
          <el-card class="block event-stream-card" shadow="never">
            <template #header>
              <div class="card-head">
                <span>会话事件流（逐事件增量渲染）</span>
                <span class="muted">step 事件到达即插入 · 共 {{ streamEvents.length }} 条</span>
              </div>
            </template>
            <div ref="streamBox" class="stream-box">
              <div v-if="!streamEvents.length" class="muted">
                执行当前步骤后，step 事件会立即追加到这里，不做批量缓冲。
              </div>
              <div v-for="(ev, idx) in streamEvents" :key="idx" class="stream-item" :class="ev.kind">
                <div class="stream-meta">
                  <el-tag size="small" :type="ev.tagType">{{ ev.title }}</el-tag>
                  <span class="muted">{{ ev.at }}</span>
                </div>
                <div class="stream-body">
                  <div v-for="(line, li) in ev.lines" :key="li" class="stream-line">{{ line }}</div>
                  <div v-if="ev.failures?.length" class="failure-list">
                    <el-tag
                      v-for="(f, fi) in ev.failures"
                      :key="fi"
                      size="small"
                      type="danger"
                      class="failure-tag"
                    >
                      {{ f.submodel_id }} · {{ f.label }}<template v-if="f.reason">：{{ f.reason }}</template>
                    </el-tag>
                  </div>
                  <div v-if="ev.transition" class="transition-line">
                    <span class="transition-mark">转场</span>
                    <b>{{ ev.transition }}</b>
                    <span v-if="ev.transitionDetail" class="muted">（{{ ev.transitionDetail }}）</span>
                  </div>
                </div>
              </div>
            </div>
          </el-card>

          <!-- 验证报告（判分后） -->
          <el-card v-if="gradedItems.length" class="block" shadow="never">
            <template #header>
              验证报告（泛化度：{{ verificationLevelLabel(session.verification?.generalization_level) }}）
            </template>
            <el-descriptions :column="3" border size="small">
              <el-descriptions-item label="泛化度">
                {{ verificationLevelLabel(session.verification?.generalization_level) }}
              </el-descriptions-item>
              <el-descriptions-item label="均分">{{ session.verification?.average_score ?? '-' }}</el-descriptions-item>
              <el-descriptions-item label="通过 / 失败子模型">
                {{ (session.verification?.passed_submodels || []).join('、') || '—' }}
                /
                {{ (session.verification?.failed_submodels || []).join('、') || '—' }}
              </el-descriptions-item>
            </el-descriptions>
            <div v-for="item in gradedItems" :key="item.submodel_id" class="graded-item">
              <b>{{ item.submodel_name || item.submodel_id }}</b>：
              得分 {{ item.score }}；
              <span :class="item.passed ? 'ok-text' : 'fail-text'">{{ item.passed ? '通过' : '未通过' }}</span>
              <span v-if="item.feedback" class="muted">｜{{ item.feedback }}</span>
            </div>
          </el-card>

          <!-- 当前材料（按子模型分组，渐构段落色标） -->
          <el-card v-if="session.materials?.length" class="block" shadow="never">
            <template #header>
              <span>当前材料（按子模型分组 · 渐构段落色标）</span>
              <span class="muted tag-sm">共 {{ session.materials.length }} 条</span>
            </template>
            <el-collapse>
              <el-collapse-item
                v-for="(list, sid) in groupedMaterials"
                :key="sid"
                :title="`子模型 ${sid}（${list.length} 条）`"
                :name="String(sid)"
              >
                <JianggouList :items="materialsToJianggou(list)" />
              </el-collapse-item>
            </el-collapse>
          </el-card>

          <!-- 循环时间线：每轮 验证报告 → 失败类型 → 改方 -->
          <el-card v-if="session.timeline?.length" class="block" shadow="never">
            <template #header>循环时间线（再诊断看得见）</template>
            <el-timeline>
              <el-timeline-item
                v-for="(t, ti) in session.timeline"
                :key="ti"
                :timestamp="`第 ${t.round} 轮`"
                :type="t.action === 'continue' && t.next_step === 'done' ? 'success' : 'warning'"
              >
                <div>
                  <b>验证报告</b>：泛化度 {{ verificationLevelLabel(t.generalization_level) }}；
                  失败子模型 {{ (t.failed_submodels || []).join('、') || '—' }}
                </div>
                <div><b>失败类型（原词）</b>：{{ failureLabelOf(t.dominant_failure) }}</div>
                <div>
                  <b>改方</b>：{{ actionLabel(t.action) }}（{{ t.strategy || '-' }}）→
                  <b class="transition-inline">转场：{{ transitionOf(t.action, t.next_step) }}</b>
                  <span v-if="t.reason" class="muted">｜{{ t.reason }}</span>
                </div>
              </el-timeline-item>
            </el-timeline>
          </el-card>
        </template>
      </el-col>

      <!-- 右：渐构靶图画布（常驻嵌入，状态驱动） -->
      <el-col :span="9">
        <el-card class="block canvas-card" shadow="never">
          <template #header>
            <div class="card-head">
              <span>渐构靶图画布</span>
              <span class="muted">上层概念+规律 · 下层常量+推测</span>
            </div>
          </template>
          <TargetGraphCanvas
            :graph="session?.graph || null"
            :knowledge="session?.knowledge || ''"
            :session="session"
            :materials="session?.materials || []"
            @saved="onCanvasSaved"
            @select="onCanvasSelect"
          />
        </el-card>
      </el-col>
    </el-row>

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
import { computed, nextTick, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import JianggouList from '../../components/JianggouList.vue'
import TargetGraphCanvas from '../../components/TargetGraphCanvas.vue'
import { getSession, intake, listSessions, startSession, stepSession } from '../../api/learning'
import { useLearningStore } from '../../stores/learning'
import { materialToJianggou, materialsBySubmodel, materialsToJianggou } from '../../utils/jianggou'
import { EVEN_SAMPLE_MATERIALS } from '../../utils/jianggouSamples'
import { actionText, failureTypeLabel, transitionLabel } from '../../utils/terms'

const STAGES = [
  { key: 'describe', label: '描述知识' },
  { key: 'evaluate', label: '评估学况' },
  { key: 'materials', label: '制定材料' },
  { key: 'inherit', label: '继承模型' },
  { key: 'verify', label: '验证模型' },
  { key: 'replan', label: '复诊' },
  { key: 'done', label: '完成' },
]
const STAGE_LABELS: Record<string, string> = {
  describe: '描述知识',
  evaluate: '评估学况',
  materials: '制定材料',
  inherit: '继承模型',
  verify: '验证模型',
  replan: '复诊',
  done: '已完成',
}

const route = useRoute()
const learningStore = useLearningStore()
const sessions = ref<any[]>([])
const session = ref<any>(null)
const currentStageCard = ref<any>(null)
const stage = ref('')
const currentSubmodelId = ref('')
const round = ref(1)
const event = ref<any>(null)
const lastDecision = ref<any>(null)
const stepping = ref(false)

const newKnowledge = ref(String(route.query.knowledge || ''))
const starting = ref(false)
const intakeText = ref('')
const goalHint = ref('')
const intakeLoading = ref(false)
const profile = ref<any>(null)
const answers = reactive<Record<string, string>>({})
const demoVisible = ref(false)

interface StreamFailure {
  submodel_id: string
  label: string
  reason?: string
}
interface StreamItem {
  kind: string
  title: string
  tagType: 'info' | 'success' | 'warning' | 'danger' | ''
  at: string
  lines: string[]
  failures?: StreamFailure[]
  transition?: string
  transitionDetail?: string
}
const streamEvents = ref<StreamItem[]>([])
const streamBox = ref<HTMLElement | null>(null)

const stepIndex = computed(() => {
  const idx = STAGES.findIndex((s) => s.key === stage.value)
  return idx < 0 ? 0 : idx
})

const coachStages = computed<any[]>(() => session.value?.coach_plan?.stages || [])
const completedStages = computed<any[]>(() => {
  const cursor = Number(session.value?.cursor || 0)
  return coachStages.value.slice(0, cursor)
})
const currentStageParas = computed(() => {
  const mats = currentStageCard.value?.materials || []
  return mats.map((m: any, i: number) => materialToJianggou(m, i))
})
const groupedMaterials = computed(() => materialsBySubmodel(session.value?.materials || []))
const verification = computed<any>(() => session.value?.verification || null)
const pendingItems = computed<any[]>(() => {
  const items = verification.value?.items || []
  if (!items.length) return []
  const allPending = items.every((i: any) => i?.score === null || i?.score === undefined)
  return allPending ? items : []
})
const gradedItems = computed<any[]>(() => {
  const items = verification.value?.items || []
  return items.filter((i: any) => i?.score !== null && i?.score !== undefined)
})
const hasAnswers = computed(() =>
  pendingItems.value.some((i: any) => String(answers[i.submodel_id] || '').trim()),
)

function stageLabelOf(s?: string) {
  return STAGE_LABELS[s || ''] || s || '-'
}

function formatTime(t?: string) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 19)
}

function verificationLevelLabel(level?: string) {
  const map: Record<string, string> = {
    pending: '待验证（pending）',
    none: '无（none）',
    low: '低（low）',
    medium: '中（medium）',
    high: '高（high）',
  }
  return map[level || ''] || level || '未验证'
}

function actionLabel(action?: string) {
  return actionText(action)
}

function failureLabelOf(key?: string, fallback?: string) {
  if (!key) return '—'
  return failureTypeLabel(key, fallback)
}

function transitionOf(action?: string, nextStep?: string) {
  return transitionLabel(action, nextStep)
}

function nowTime() {
  return new Date().toLocaleTimeString('zh-CN', { hour12: false })
}

function pushStream(item: Omit<StreamItem, 'at'> & { at?: string }) {
  streamEvents.value.push({ at: nowTime(), ...item })
  nextTick(() => {
    if (streamBox.value) streamBox.value.scrollTop = streamBox.value.scrollHeight
  })
}

function failureItemsOf(decision: any): StreamFailure[] {
  const raw = decision?.failure_items
  if (Array.isArray(raw) && raw.length) {
    return raw.map((it: any) => ({
      submodel_id: String(it.submodel_id || '-'),
      label: failureTypeLabel(it.failure_type, it.failure_label),
      reason: it.reason || '',
    }))
  }
  if (decision?.dominant_failure) {
    return [{ submodel_id: '主导', label: failureLabelOf(decision.dominant_failure) }]
  }
  return []
}

function eventToStream(ev: any): Omit<StreamItem, 'at'> {
  const type = String(ev?.type || '')
  if (type === 'describe') {
    const lines = [
      `初稿靶图：子模型 ${ev.submodel_count ?? '-'} 个；状态 ${ev.status || '-'}`,
    ]
    if (ev.error) lines.push(`错误：${ev.error}`)
    if ((ev.issues || []).length) lines.push(`规则问题：${ev.issues.length} 条`)
    return { kind: type, title: '描述知识', tagType: ev.status === 'failed' ? 'danger' : 'info', lines }
  }
  if (type === 'evaluate') {
    const lines = [`建议方向：${ev.recommended_direction || '-'}`]
    if (ev.summary) lines.push(`诊断摘要：${ev.summary}`)
    if (ev.error) lines.push(`错误：${ev.error}`)
    return { kind: type, title: '评估学况', tagType: 'warning', lines }
  }
  if (type === 'materials') {
    return {
      kind: type,
      title: '制定材料',
      tagType: ev.critic_passed ? 'success' : 'warning',
      lines: [
        `材料 ${ev.materials_count ?? '-'} 条；降级 ${ev.degraded_count ?? 0} 条`,
        `Critic 六维评审：${ev.critic_passed ? '通过' : '未通过'}`,
      ],
    }
  }
  if (type === 'inherit_start' || type === 'inherit_current' || type === 'inherit_advance') {
    const st = ev.current_stage || {}
    return {
      kind: type,
      title: type === 'inherit_advance' ? '继承模型 · 下一段' : '继承模型',
      tagType: '',
      lines: [
        `阶段：${st.phase_label || st.phase || '-'}（${st.phase || '-'}）；子模型 ${st.submodel_id || '-'}`,
        `进度：${Number(ev.cursor ?? 0) + 1} / ${ev.total_steps ?? coachStages.value.length}`,
      ],
    }
  }
  if (type === 'inherit_done') {
    return { kind: type, title: '继承模型完成', tagType: 'success', lines: ['进入验证模型'] }
  }
  if (type === 'verify_questions') {
    return {
      kind: type,
      title: '验证模型 · 出题',
      tagType: 'warning',
      lines: [`生成 ${(ev.items || []).length} 道未见情境题（pending，不把未验证当作学会）`],
    }
  }
  if (type === 'verify_graded') {
    return {
      kind: type,
      title: '验证模型 · 判分',
      tagType: (ev.failed_submodels || []).length ? 'warning' : 'success',
      lines: [
        `泛化度：${verificationLevelLabel(ev.generalization_level)}；均分 ${ev.average_score ?? '-'}`,
        `通过：${(ev.passed_submodels || []).join('、') || '—'}`,
        `失败：${(ev.failed_submodels || []).join('、') || '—'}`,
      ],
    }
  }
  if (type === 'replan') {
    const d = ev.decision || {}
    const failures = failureItemsOf(d)
    const lines = [
      `失败类型（原词）：${failures.map((f) => f.label).join('、') || '—'}`,
      `改方：${actionLabel(d.action)}（${d.strategy || '-'}）${d.material_hints?.length ? '；提示：' + d.material_hints.join('；') : ''}`,
    ]
    if (d.reason) lines.push(`理由：${d.reason}`)
    return {
      kind: type,
      title: '复诊 · 失败归类与改方',
      tagType: d.action === 'rebuild_graph' ? 'danger' : d.action === 'rematerialize' ? 'warning' : 'success',
      lines,
      failures,
      transition: transitionLabel(d.action, d.next_step || ev.stage),
      transitionDetail: `${d.action || '-'} → ${ev.stage || d.next_step || '-'}`,
    }
  }
  if (type === 'done') {
    return { kind: type, title: '完成', tagType: 'success', lines: ['本轮学习循环完成'] }
  }
  return {
    kind: type || 'event',
    title: type || '事件',
    tagType: 'info',
    lines: [ev?.error ? `错误：${ev.error}` : JSON.stringify(ev)],
  }
}

function timelineEntryToStream(t: any): Omit<StreamItem, 'at'> {
  const failures: StreamFailure[] = (t.failed_submodels || []).length || t.dominant_failure
    ? [
        {
          submodel_id: (t.failed_submodels || []).join('、') || '复诊',
          label: failureLabelOf(t.dominant_failure),
        },
      ]
    : []
  return {
    kind: 'replan',
    title: `第 ${t.round} 轮 · 复诊回环`,
    tagType: t.action === 'rebuild_graph' ? 'danger' : t.action === 'rematerialize' ? 'warning' : 'success',
    lines: [
      `验证报告：泛化度 ${verificationLevelLabel(t.generalization_level)}；失败子模型 ${(t.failed_submodels || []).join('、') || '—'}`,
      `改方：${actionLabel(t.action)}（${t.strategy || '-'}）`,
      t.reason ? `理由：${t.reason}` : '',
    ].filter(Boolean),
    failures,
    transition: transitionLabel(t.action, t.next_step),
    transitionDetail: `${t.action || '-'} → ${t.next_step || '-'}`,
  }
}

function decisionTitle(d: any) {
  const failure = d?.dominant_failure ? `（失败类型：${failureLabelOf(d.dominant_failure)}）` : ''
  return `${actionLabel(d?.action)} → ${transitionLabel(d?.action, d?.next_step)}${failure}`
}

function applyResponse(res: any) {
  session.value = res.session || null
  currentStageCard.value = res.current_stage || null
  stage.value = res.stage || res.session?.stage || ''
  currentSubmodelId.value = res.current_submodel_id || res.session?.current_submodel_id || ''
  round.value = res.round || res.session?.round || 1
}

function onCanvasSaved(_payload: { submodelId: string; item: any }) {
  // 画布内已就地更新学习者表述；这里保留事件入口不影响当前会话状态
}

function onCanvasSelect(_sid: string) {
  // 由画布内部高亮当前子模型；父层保留事件入口
}

function clearAnswers() {
  for (const k of Object.keys(answers)) delete answers[k]
}

async function loadSessions() {
  try {
    const data = await listSessions()
    sessions.value = data.items || []
    learningStore.setSessions(sessions.value)
  } catch {
    // 会话列表失败不阻断主区
  }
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
    pushStream({
      kind: 'restore',
      title: '已恢复会话（断点续学）',
      tagType: 'info',
      lines,
    })
    for (const t of res.session?.timeline || []) {
      pushStream(timelineEntryToStream(t))
    }
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载会话失败')
  }
}

async function onStartSession() {
  const k = newKnowledge.value.trim()
  if (!k) return
  starting.value = true
  try {
    const res = await startSession({ knowledge: k, profile: profile.value })
    applyResponse(res)
    event.value = null
    lastDecision.value = null
    clearAnswers()
    streamEvents.value = []
    pushStream({
      kind: 'restore',
      title: '会话已创建',
      tagType: 'info',
      lines: [`${res.session.knowledge} · 从「${stageLabelOf(res.stage)}」开始 · session ${res.session.session_id}`],
    })
    const sid = res.session.session_id
    learningStore.setActiveSession(sid)
    learningStore.mergeFailureHistory(sid, res.session?.failure_history || [])
    await loadSessions()
    ElMessage.success(`会话已创建：${res.session.knowledge}（从「${stageLabelOf(res.stage)}」开始）`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '创建会话失败')
  } finally {
    starting.value = false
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
    // 事件到达即插入消息流（不做批量缓冲，立即渲染）
    if (res.event) pushStream(eventToStream(res.event))
    if (res.event?.type === 'replan') lastDecision.value = res.event.decision || null
    if (res.event?.type === 'verify_questions') clearAnswers()
    await loadSessions()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '执行当前步骤失败')
  } finally {
    stepping.value = false
  }
}

function submitAnswers() {
  const payload: Record<string, string> = {}
  for (const it of pendingItems.value) {
    const v = String(answers[it.submodel_id] || '').trim()
    if (v) payload[it.submodel_id] = v
  }
  if (!Object.keys(payload).length) {
    ElMessage.warning('请先填写至少一道题的答案')
    return
  }
  runStep({ answers: payload })
}

async function onIntake() {
  const text = intakeText.value.trim()
  if (!text) {
    ElMessage.warning('请输入学习情况描述')
    return
  }
  intakeLoading.value = true
  try {
    const res = await intake(text, goalHint.value, profile.value)
    profile.value = res.profile
    if (!newKnowledge.value.trim() && res.profile?.goal) newKnowledge.value = String(res.profile.goal).trim()
    ElMessage.success(`画像采集完成（${res.status}）`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '采集失败')
  } finally {
    intakeLoading.value = false
  }
}

onMounted(async () => {
  await loadSessions()
  const sid = String(route.query.session || '') || localStorage.getItem('ld_active_session') || ''
  if (sid) await loadSession(sid)
})
</script>

<style scoped>
.page-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.page-head h2 {
  margin: 0;
}
.desc {
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.7;
}
.block {
  margin-bottom: 14px;
}
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.session-item {
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 8px 10px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: border-color 0.2s;
}
.session-item:hover {
  border-color: #409eff;
}
.session-item.active {
  border-color: #409eff;
  background: #f0f7ff;
}
.session-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}
.row {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  margin-top: 10px;
}
.start-btn {
  width: 100%;
  margin-top: 8px;
}
.tip {
  margin-top: 8px;
}
.profile-line {
  margin: 6px 0 0;
}
.loop-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.loop-title {
  font-size: 16px;
}
.steps {
  margin-top: 14px;
}
.tag-sm {
  margin-left: 8px;
}
.muted {
  color: #909399;
  font-size: 13px;
}
.result-line {
  margin-top: 10px;
}
.graph-summary {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.hints {
  margin-top: 10px;
}
.hint-tag {
  margin: 4px 6px 0 0;
  white-space: normal;
  height: auto;
}
.stage-panel {
  margin-top: 12px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 12px;
  background: #fafcff;
}
.stage-head {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.progress-hint {
  margin-left: auto;
}
.instruction {
  color: #606266;
  font-size: 13px;
  line-height: 1.6;
}
.verify-item {
  margin-top: 12px;
}
.graded-item {
  margin-top: 8px;
  font-size: 13px;
}
.ok-text {
  color: #67c23a;
}
.fail-text {
  color: #f56c6c;
}
.replan-alert {
  margin-top: 10px;
}
.event-stream-card :deep(.el-card__body) {
  padding-top: 8px;
}
.stream-box {
  max-height: 320px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.stream-item {
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 7px 9px;
  background: #fafafa;
}
.stream-item.replan {
  border-color: #f3d19e;
  background: #fffaf0;
}
.stream-item.restore {
  background: #f4f9ff;
  border-color: #d9ecff;
}
.stream-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}
.stream-line {
  font-size: 12px;
  line-height: 1.6;
  color: #303133;
  white-space: pre-wrap;
}
.failure-list {
  margin-top: 4px;
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.failure-tag {
  height: auto;
  white-space: normal;
}
.transition-line {
  margin-top: 5px;
  padding-top: 4px;
  border-top: 1px dashed #e4e7ed;
  font-size: 12px;
}
.transition-mark {
  display: inline-block;
  background: #409eff;
  color: #fff;
  border-radius: 3px;
  padding: 0 4px;
  margin-right: 4px;
  font-size: 11px;
}
.transition-inline {
  color: #409eff;
}
</style>
