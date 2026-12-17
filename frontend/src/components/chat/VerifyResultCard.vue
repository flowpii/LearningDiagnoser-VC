<template>
  <div class="vr-card">
    <div class="vr-head">
      <div class="vr-title">
        <span class="step-badge">验证判分</span>
        <b>{{ knowledge }} · 泛化程度</b>
      </div>
      <div class="vr-chips">
        <span class="ld-chip" :class="levelTone">{{ levelMeta.label }}</span>
        <span class="ld-chip custom">均分 {{ scorePercent(averageScore) }}</span>
        <span v-if="verifiedCasesAdded" class="ld-chip knowledge">
          已累加 {{ verifiedCasesAdded }} 条未见案例到下层
        </span>
      </div>
    </div>

    <div v-if="verification?.failure_tags?.length" class="vr-tags">
      <span v-for="(t, i) in verification.failure_tags" :key="i" class="ld-chip lower">{{ t }}</span>
    </div>

    <div class="vr-items">
      <div v-for="it in items" :key="it.submodel_id" class="vr-item">
        <div class="vr-item-head">
          <span class="vr-submodel">{{ it.submodel_name || it.submodel_id }}</span>
          <span class="ld-chip" :class="it.passed ? 'knowledge' : 'lower'">
            {{ it.passed ? '通过' : '未通过' }} · {{ scorePercent(it.score) }}
          </span>
        </div>
        <div class="vr-question">{{ it.question }}</div>
        <div v-if="it.answer" class="vr-line"><span class="k">你的作答</span>{{ it.answer }}</div>
        <div v-if="it.feedback" class="vr-line feedback"><span class="k">评语</span>{{ it.feedback }}</div>
        <details v-if="it.expected_answer || it.reasoning" class="vr-detail">
          <summary>参考要点与推测过程</summary>
          <div v-if="it.expected_answer" class="vr-line"><span class="k">参考要点</span>{{ it.expected_answer }}</div>
          <div v-if="it.reasoning" class="vr-line"><span class="k">推测过程</span>{{ it.reasoning }}</div>
        </details>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { generalizationMeta, scorePercent } from '../../utils/xuexi'

const props = withDefaults(
  defineProps<{
    knowledge?: string
    verification?: any
    generalizationLevel?: string
    averageScore?: number | null
    verifiedCasesAdded?: number
  }>(),
  {
    knowledge: '',
    verification: null,
    generalizationLevel: '',
    averageScore: null,
    verifiedCasesAdded: 0,
  },
)

const items = computed<any[]>(() =>
  Array.isArray(props.verification?.items) ? props.verification.items : [],
)
const level = computed(
  () => props.generalizationLevel || props.verification?.generalization_level || 'pending',
)
const levelMeta = computed(() => generalizationMeta(level.value))
const averageScore = computed(
  () => props.averageScore ?? props.verification?.average_score ?? null,
)
const levelTone = computed(() => {
  const tone = levelMeta.value.tone
  if (tone === 'success') return 'knowledge'
  if (tone === 'danger') return 'lower'
  if (tone === 'warning') return 'transfer'
  return 'custom'
})
</script>

<style scoped>
.vr-card {
  border: 1px solid #e4d8f5;
  border-radius: 12px;
  background: #fff;
  padding: 12px 14px;
  margin-top: 8px;
}
.vr-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.vr-title {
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
  background: var(--ld-verify);
  border-radius: 5px;
  padding: 1px 7px;
}
.vr-chips {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.vr-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 8px;
}
.vr-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 10px;
}
.vr-item {
  border: 1px solid var(--ld-line-soft);
  border-radius: 10px;
  padding: 9px 10px;
  background: #fcfbfe;
}
.vr-item-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
  margin-bottom: 4px;
}
.vr-submodel {
  font-size: 12px;
  font-weight: 700;
  color: #4b3d73;
}
.vr-question {
  font-size: 13px;
  color: #303133;
  line-height: 1.6;
  margin-bottom: 5px;
}
.vr-line {
  font-size: 12px;
  color: #4b5563;
  line-height: 1.6;
  margin-top: 3px;
  display: flex;
  gap: 6px;
}
.vr-line .k {
  flex: none;
  color: var(--ld-faint);
  font-weight: 600;
}
.vr-line.feedback {
  color: #4b3d73;
}
.vr-detail {
  margin-top: 6px;
  font-size: 12px;
}
.vr-detail summary {
  cursor: pointer;
  color: var(--ld-verify);
  font-weight: 600;
  outline: none;
}
</style>
