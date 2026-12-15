<template>
  <el-card class="step-card" shadow="never">
    <template #header>
      <div class="card-head">
        <span>当前步骤：{{ stageLabel }}</span>
        <span v-if="session" class="muted">{{ session.knowledge }} · 第 {{ session.round || 1 }} 轮</span>
      </div>
    </template>

    <div v-if="stage === 'describe'">
      <p class="muted">
        描述知识：Architect 把知识点拆成三件套渐构靶图。产物只是<strong>初稿脚手架</strong>，
        三个表述之后由你在右侧靶图画布自己总结。
      </p>
      <el-button type="primary" :loading="stepping" @click="emit('run')">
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

    <div v-else-if="stage === 'evaluate'">
      <p class="muted">
        评估学况：七项诊断（适配解释、适配拆分、既有正负迁移等）；有上一轮验证反馈时会结合反馈再推测。
      </p>
      <el-button type="primary" :loading="stepping" @click="emit('run')">
        {{ session.verification ? '重新评估学况（结合验证反馈）' : '执行「评估学况」（七项诊断）' }}
      </el-button>
      <template v-if="session.diagnosis">
        <p class="muted result-line">
          建议方向：<el-tag size="small">{{ session.diagnosis.recommended_direction }}</el-tag>
          ｜摘要：{{ session.diagnosis.summary }}
        </p>
        <el-table :data="session.diagnosis.items || []" size="small" border>
          <el-table-column prop="key" label="维度" width="110" />
          <el-table-column prop="name" label="名称" width="100" />
          <el-table-column prop="verdict" label="判断" min-width="200" show-overflow-tooltip />
          <el-table-column prop="severity" label="严重度" width="80" />
        </el-table>
        <div v-if="session.diagnosis.material_hints?.length" class="hints">
          <el-tag v-for="(h, hi) in session.diagnosis.material_hints" :key="hi" type="warning" class="hint-tag">
            {{ h }}
          </el-tag>
        </div>
      </template>
    </div>

    <div v-else-if="stage === 'materials'">
      <p class="muted">
        制定材料：MaterialSmith 按九类材料枚举配齐槽位，并在制定材料阶段就设计好 verify 验证材料；
        Critic 做六维语义评审。
      </p>
      <el-button type="primary" :loading="stepping" @click="emit('run')">
        执行「制定材料」（MaterialSmith + Critic）
      </el-button>
      <p v-if="session.critic && Object.keys(session.critic).length" class="muted result-line">
        材料 {{ (session.materials || []).length }} 条；Critic 评审：{{ session.critic.passed ? '通过' : '未通过' }}
      </p>
    </div>

    <div v-else-if="stage === 'inherit'">
      <template v-if="!currentStageCard">
        <p class="muted">
          继承模型（Coach 五阶段：定向 → 示范 → 练习 → 变式 → 反馈）。按子模型逐段推进，
          逐段到达即可操作，不把全部阶段收齐后一次性浏览。
        </p>
        <el-button type="primary" :loading="stepping" @click="emit('run')">
          开始「继承模型」（生成阶段化会话）
        </el-button>
      </template>
      <template v-else>
        <div class="stage-panel">
          <div class="stage-head">
            <el-tag>{{ currentStageCard.phase_label }}（{{ currentStageCard.phase }}）</el-tag>
            <b>{{ currentStageCard.title }}</b>
            <span class="muted">子模型：{{ currentStageCard.submodel_name || currentStageCard.submodel_id }}</span>
            <span class="muted progress-hint">第 {{ (session.cursor || 0) + 1 }} / {{ coachStages.length }} 段</span>
          </div>
          <p class="instruction">{{ currentStageCard.instruction }}</p>
          <JianggouList v-if="currentStageParas.length" :items="currentStageParas" empty-text="" />
          <p v-else class="muted">该阶段为引导提示（无材料），请按 instruction 执行。</p>
        </div>
        <div class="row">
          <el-button type="primary" :loading="stepping" @click="emit('run', { advance: true })">
            {{ (session.cursor || 0) + 1 >= coachStages.length ? '完成本阶段，进入验证模型' : '完成本阶段，进入下一阶段' }}
          </el-button>
        </div>
        <el-collapse v-if="completedStages.length" class="completed-fold">
          <el-collapse-item :title="`已完成阶段（${completedStages.length}）：${completedLabels}`" name="done-phases">
            <el-timeline>
              <el-timeline-item v-for="(p, pi) in completedStages" :key="pi" :timestamp="`第 ${pi + 1} 段`" type="success">
                {{ p.phase_label || p.phase }}（{{ p.phase }}）· {{ p.submodel_name || p.submodel_id }}
              </el-timeline-item>
            </el-timeline>
          </el-collapse-item>
        </el-collapse>
      </template>
    </div>

    <div v-else-if="stage === 'verify'">
      <p class="muted">
        验证模型：用制定材料阶段设计好的验证材料（未见情境）检验泛化；
        出题失败保持待验证（pending），不把未验证当作学会。
      </p>
      <div v-if="!pendingItems.length">
        <el-button type="primary" :loading="stepping" @click="emit('run')">生成验证题（未见情况）</el-button>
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
            :model-value="answers[item.submodel_id] || ''"
            type="textarea"
            :rows="2"
            placeholder="写下你的推测过程（学习验证看泛化未见，不要复述定义）"
            @update:model-value="emit('update:answer', item.submodel_id, $event)"
          />
        </div>
        <div class="row">
          <el-button type="primary" :loading="stepping" :disabled="!hasAnswers" @click="emit('submit-answers')">
            提交答案并判分
          </el-button>
        </div>
      </template>
    </div>

    <div v-else-if="stage === 'replan'">
      <p class="muted">
        复诊：Replanner 定位失败类型（记言待学 / 下层丢失 / 上层丢失 / 下上错配 / 判联错配 / 编码繁重），
        决定改材料（回评估学况）还是重拆靶图（回描述知识）。
      </p>
      <el-button type="primary" :loading="stepping" @click="emit('run')">
        执行「复诊」（失败归类 + 分类改方）
      </el-button>
      <div v-if="decision" class="replan-result">
        <div class="row">
          <span class="muted">失败类型（原书词）：</span>
          <el-tag v-for="(f, fi) in failureItems" :key="fi" size="small" type="danger">
            {{ f.submodel_id }} · {{ f.label }}<template v-if="f.reason">：{{ f.reason }}</template>
          </el-tag>
          <span v-if="!failureItems.length" class="muted">—</span>
        </div>
        <div class="row">
          <span class="muted">改方动作：</span>
          <el-tag size="small" type="warning">{{ actionSummary }}</el-tag>
          <span v-if="decision.strategy" class="muted">策略：{{ decision.strategy }}</span>
        </div>
        <el-alert
          :title="`复诊结论：${decisionTitleText}`"
          :description="decision.reason || ''"
          type="warning"
          :closable="false"
          show-icon
          class="replan-alert"
        />
      </div>
    </div>

    <div v-else-if="stage === 'done'">
      <el-alert
        title="泛化能力达标：本轮学习循环完成"
        description="记忆所验证的是重现已见情况的能力，学习所验证的是泛化未见情况的能力。可前往知识档案查看 mastery 与历史。"
        type="success"
        :closable="false"
        show-icon
      />
      <div class="row">
        <el-button type="primary" @click="router.push('/knowledge')">查看知识档案</el-button>
        <el-button @click="router.push('/dashboard')">回到学诊工作台</el-button>
      </div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import JianggouList from '../JianggouList.vue'
import { materialToJianggou } from '../../utils/jianggou'
import { actionText, transitionLabel } from '../../utils/terms'
import { decisionTitle, failureItemsOf } from '../../utils/learningEvents'

const props = defineProps<{
  session: any
  stage: string
  stageLabel: string
  currentStageCard: any
  lastDecision: any
  event: any
  stepping: boolean
  answers: Record<string, string>
}>()

const emit = defineEmits<{
  run: [payload?: { advance?: boolean }]
  'submit-answers': []
  'update:answer': [submodelId: string, value: string]
}>()

const router = useRouter()
const coachStages = computed<any[]>(() => props.session?.coach_plan?.stages || [])
const completedStages = computed<any[]>(() => {
  const cursor = Number(props.session?.cursor || 0)
  return coachStages.value.slice(0, cursor)
})
const completedLabels = computed(() =>
  completedStages.value.map((x: any) => x.phase_label || x.phase).join(' → '),
)
const currentStageParas = computed(() => {
  const mats = props.currentStageCard?.materials || []
  return mats.map((m: any, i: number) => materialToJianggou(m, i))
})
const verification = computed<any>(() => props.session?.verification || null)
const pendingItems = computed<any[]>(() => {
  const items = verification.value?.items || []
  if (!items.length) return []
  const allPending = items.every((i: any) => i?.score === null || i?.score === undefined)
  return allPending ? items : []
})
const hasAnswers = computed(() =>
  pendingItems.value.some((i: any) => String(props.answers[i.submodel_id] || '').trim()),
)
const decision = computed<any>(() => props.lastDecision || props.session?.replan || null)
const failureItems = computed(() => failureItemsOf(decision.value))
const decisionTitleText = computed(() => (decision.value ? decisionTitle(decision.value) : ''))
const actionSummary = computed(() => {
  const d = decision.value || {}
  return `${actionText(d.action)} → ${transitionLabel(d.action, d.next_step)}`
})
</script>

<style scoped>
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
}
.muted {
  color: #909399;
  font-size: 13px;
}
.row {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
  margin-top: 10px;
}
.result-line {
  margin-top: 10px;
}
.graph-summary {
  margin-top: 8px;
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
  margin-top: 10px;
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
.completed-fold {
  margin-top: 10px;
}
.verify-item {
  margin-top: 12px;
}
.replan-result {
  margin-top: 4px;
}
.replan-alert {
  margin-top: 10px;
}
</style>
