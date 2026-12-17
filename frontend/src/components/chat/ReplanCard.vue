<template>
  <div class="replan-card" :class="{ passed: isDone }">
    <div class="rp-head">
      <div class="rp-title">
        <span class="step-badge">复诊</span>
        <b>{{ isDone ? '泛化能力达标 · 完成' : '失败归类与改方' }} · {{ knowledge }}</b>
      </div>
      <span class="ld-chip custom">第 {{ round || 1 }} 轮</span>
    </div>

    <div class="rp-route">
      <span class="rp-action">{{ actionLabel }}</span>
      <span v-if="nextStageLabel" class="rp-next">→ {{ nextStageLabel }}</span>
    </div>

    <div v-if="dominant || failureItems.length" class="rp-failures">
      <div v-if="dominant" class="rp-dominant">
        <span class="rp-label">主导失败类型</span>
        <span class="ld-chip lower">{{ failureLabel(dominant) }}</span>
      </div>
      <div v-for="(f, i) in failureItems" :key="i" class="rp-failure-row">
        <span class="sub">{{ f.submodel_id }}</span>
        <span class="ld-chip lower">{{ failureLabel(f.failure_type || f.failure_label) }}</span>
        <span class="reason">{{ f.reason || f.failure_label || '' }}</span>
      </div>
    </div>

    <div v-if="decision.reason" class="rp-reason">{{ decision.reason }}</div>

    <div v-if="hints.length" class="rp-hints">
      <span class="rp-label">材料对治</span>
      <span v-for="(h, i) in hints" :key="i" class="hint-item">{{ h }}</span>
    </div>

    <div v-if="history.length" class="rp-history">
      <span class="rp-label">复诊时间线</span>
      <div v-for="(t, i) in history" :key="i" class="history-row">
        第 {{ t.round || i + 1 }} 轮 · {{ failureLabel(t.dominant_failure) }} ·
        {{ ACTION_LABELS[t.action] || t.action }}（{{ t.next_step }}）
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { ACTION_LABELS, STAGE_LABELS, failureLabel } from '../../utils/xuexi'

const props = withDefaults(
  defineProps<{
    knowledge?: string
    decision?: any
    round?: number
    timeline?: any[]
    nextStage?: string
  }>(),
  { knowledge: '', decision: {}, round: 1, timeline: () => [], nextStage: '' },
)

const decision = computed<any>(() => props.decision || {})
const dominant = computed(() =>
  props.decision?.dominant_failure ? failureLabel(props.decision.dominant_failure) : '',
)
const failureItems = computed<any[]>(() =>
  Array.isArray(props.decision?.failure_items) ? props.decision.failure_items : [],
)
const hints = computed<string[]>(() =>
  Array.isArray(props.decision?.material_hints)
    ? props.decision.material_hints.filter((h: any) => typeof h === 'string' && h.trim())
    : [],
)
const history = computed<any[]>(() =>
  Array.isArray(props.timeline) ? props.timeline.slice(-3) : [],
)
const action = computed(() => String(props.decision?.action || 'continue'))
const isDone = computed(() => {
  const next = props.nextStage || props.decision?.next_step
  return action.value === 'continue' && next === 'done'
})
const actionLabel = computed(() => {
  if (isDone.value) return '泛化能力达标 · 完成'
  return ACTION_LABELS[action.value] || action.value
})
const nextStageLabel = computed(() => {
  const next = props.nextStage || props.decision?.next_step
  if (!next || next === 'done') return ''
  return next === 'evaluate'
    ? '回到评估学况（按验证反馈重新诊断）'
    : next === 'describe'
      ? '回到描述知识（涉及知识拆分，重拆靶图）'
      : `进入${STAGE_LABELS[next] || next}`
})
</script>

<style scoped>
.replan-card {
  border: 1px solid #f0d9c8;
  border-radius: 12px;
  background: #fff;
  padding: 12px 14px;
  margin-top: 8px;
}
.replan-card.passed {
  border-color: #c9ebd4;
  background: linear-gradient(180deg, #f6fdf8, #fff 55%);
}
.rp-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.rp-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--ld-ink);
}
.step-badge {
  font-size: 11px;
  font-weight: 700;
  color: #fff;
  background: #d97706;
  border-radius: 5px;
  padding: 1px 7px;
}
.replan-card.passed .step-badge {
  background: #16a34a;
}
.rp-route {
  margin-top: 8px;
  font-size: 13px;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}
.rp-action {
  font-weight: 700;
  color: #b45309;
}
.replan-card.passed .rp-action {
  color: #15803d;
}
.rp-next {
  color: var(--ld-muted);
  font-size: 12px;
}
.rp-failures {
  margin-top: 8px;
  padding: 8px 10px;
  border-radius: 9px;
  background: var(--ld-lower-bg);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.rp-dominant {
  display: flex;
  align-items: center;
  gap: 6px;
}
.rp-label {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-muted);
}
.rp-failure-row {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
  font-size: 12px;
  color: #6b4b4b;
}
.rp-failure-row .sub {
  font-family: 'Consolas', monospace;
  color: var(--ld-faint);
}
.rp-failure-row .reason {
  color: #7a4b4b;
}
.rp-reason {
  margin-top: 8px;
  font-size: 12px;
  color: #4b5563;
  line-height: 1.65;
}
.rp-hints {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  align-items: center;
}
.hint-item {
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 5px;
  background: var(--ld-transfer-bg);
  color: var(--ld-transfer);
}
.rp-history {
  margin-top: 8px;
  padding-top: 7px;
  border-top: 1px dashed var(--ld-line);
}
.history-row {
  font-size: 11px;
  color: var(--ld-muted);
  line-height: 1.6;
  margin-top: 2px;
}
</style>
