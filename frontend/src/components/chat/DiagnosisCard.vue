<template>
  <div class="diag-card">
    <div class="diag-head">
      <div class="diag-title">
        <span class="step-badge">评估学况</span>
        <b>七项诊断 · {{ knowledge }}</b>
      </div>
      <div class="diag-direction">
        <span class="dir-label">推荐方向</span>
        <span class="ld-chip knowledge">{{ directionLabel(direction) }}</span>
      </div>
    </div>
    <p class="diag-direction-desc">{{ directionDesc(direction) }}</p>
    <div v-if="summary" class="diag-summary">{{ summary }}</div>

    <div v-if="profile" class="diag-profile">
      <span class="ld-chip custom">{{ profileSource }}</span>
      <span v-if="profile.goal" class="pf-item">目标：{{ profile.goal }}</span>
      <span v-if="profileKnown.length" class="pf-item">已学：{{ profileKnown.join('、') }}</span>
      <span v-if="profilePos.length" class="pf-item">正迁移：{{ profilePos.join('、') }}</span>
      <span v-if="profileNeg.length" class="pf-item">负迁移：{{ profileNeg.join('、') }}</span>
      <span class="pf-item">偏好：{{ directionLabel(profile.preferred_direction) }}</span>
    </div>

    <div class="diag-grid">
      <div v-for="(d, i) in items" :key="d.dimension || i" class="diag-item">
        <div class="diag-item-head">
          <span class="diag-dim">{{ d.name || d.label || dimensionLabel(d.dimension) }}</span>
          <span v-if="d.missing" class="ld-chip custom">先验补齐</span>
          <span v-else class="sev-tag" :class="d.severity || 'low'">
            严重度 {{ severityLabel(d.severity) }}
          </span>
        </div>
        <div class="diag-verdict">{{ d.verdict || '—' }}</div>
        <div v-if="d.suggestion" class="diag-suggestion">建议：{{ d.suggestion }}</div>
        <div v-if="d.evidence" class="diag-evidence">依据：{{ d.evidence }}</div>
      </div>
    </div>

    <div v-if="hints.length" class="diag-hints">
      <span class="hints-label">对治提示（制定材料）：</span>
      <span v-for="(h, i) in hints" :key="i" class="hint-item">{{ h }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import {
  DIAGNOSIS_DIMENSIONS,
  SEVERITY_LABELS,
  directionDesc,
  directionLabel,
} from '../../utils/xuexi'

const props = withDefaults(
  defineProps<{
    knowledge?: string
    diagnosis?: any
    recommendedDirection?: string
    summary?: string
    profile?: any
  }>(),
  { knowledge: '', diagnosis: null, recommendedDirection: '', summary: '', profile: null },
)

const profileKnown = computed<string[]>(() => {
  const raw = props.profile?.known
  return Array.isArray(raw) ? raw.filter((x: any) => typeof x === 'string' && x.trim()) : []
})
const profilePos = computed<string[]>(() => {
  const raw = props.profile?.transfer?.positive
  return Array.isArray(raw) ? raw.filter((x: any) => typeof x === 'string' && x.trim()) : []
})
const profileNeg = computed<string[]>(() => {
  const raw = props.profile?.transfer?.negative
  return Array.isArray(raw) ? raw.filter((x: any) => typeof x === 'string' && x.trim()) : []
})
const profileSource = computed(() =>
  props.profile?.source === 'learner_knowledge'
    ? '学习历史画像'
    : props.profile?.source === 'conversation'
      ? '对话画像'
      : '一般新手先验',
)

const items = computed<any[]>(() => {
  const raw: any[] = Array.isArray(props.diagnosis?.items) ? props.diagnosis.items : []
  const byKey = new Map(raw.map((it) => [String(it?.dimension || ''), it]))
  const ordered = DIAGNOSIS_DIMENSIONS.map((d) => {
    const hit = byKey.get(d.key)
    return hit
      ? { ...hit, name: hit.name || d.label }
      : { dimension: d.key, name: d.label, verdict: '—', severity: 'low', missing: true }
  })
  for (const it of raw) {
    if (it && !DIAGNOSIS_DIMENSIONS.some((d) => d.key === it.dimension)) ordered.push(it)
  }
  return ordered
})

const direction = computed(
  () => props.recommendedDirection || props.diagnosis?.recommended_direction || 'bottom_up',
)
const hints = computed<string[]>(() => {
  const raw = props.diagnosis?.material_hints
  return Array.isArray(raw) ? raw.filter((h: any) => typeof h === 'string' && h.trim()) : []
})

function dimensionLabel(key?: string): string {
  return DIAGNOSIS_DIMENSIONS.find((d) => d.key === key)?.label || key || '诊断项'
}
function severityLabel(sev?: string): string {
  return SEVERITY_LABELS[String(sev || 'low')] || '低'
}
</script>

<style scoped>
.diag-card {
  border: 1px solid #e6e0f8;
  border-radius: 12px;
  background: #fff;
  padding: 12px 14px;
  margin-top: 8px;
}
.diag-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.diag-title {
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
.diag-direction {
  display: flex;
  align-items: center;
  gap: 6px;
}
.dir-label {
  font-size: 11px;
  color: var(--ld-faint);
}
.diag-direction-desc {
  margin: 6px 0 0;
  font-size: 12px;
  color: var(--ld-muted);
}
.diag-summary {
  margin-top: 8px;
  padding: 7px 10px;
  border-radius: 8px;
  background: #f8f6fe;
  font-size: 12px;
  color: #4b3d73;
  line-height: 1.6;
}
.diag-profile {
  margin-top: 8px;
  padding: 6px 9px;
  border: 1px dashed var(--ld-line);
  border-radius: 8px;
  background: #fcfcfd;
  display: flex;
  flex-wrap: wrap;
  gap: 6px 12px;
  align-items: center;
  font-size: 11px;
  color: #4b5563;
  line-height: 1.5;
}
.pf-item {
  white-space: normal;
  word-break: break-word;
}
.diag-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(210px, 1fr));
  gap: 7px;
  margin-top: 9px;
}
.diag-item {
  border: 1px solid var(--ld-line-soft);
  border-radius: 9px;
  padding: 7px 9px;
  background: #fcfcfd;
}
.diag-item-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 6px;
}
.diag-dim {
  font-size: 12px;
  font-weight: 700;
  color: #374151;
}
.sev-tag {
  font-size: 10px;
  padding: 0 6px;
  border-radius: 999px;
  line-height: 18px;
  background: #f3f4f6;
  color: #6b7280;
}
.sev-tag.medium {
  background: var(--ld-transfer-bg);
  color: var(--ld-transfer);
}
.sev-tag.high {
  background: var(--ld-lower-bg);
  color: var(--ld-lower);
}
.diag-verdict {
  margin-top: 4px;
  font-size: 12px;
  color: #303133;
  line-height: 1.55;
}
.diag-suggestion,
.diag-evidence {
  margin-top: 3px;
  font-size: 11px;
  color: var(--ld-muted);
  line-height: 1.5;
}
.diag-hints {
  margin-top: 9px;
  padding-top: 8px;
  border-top: 1px dashed var(--ld-line);
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  align-items: center;
}
.hints-label {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-muted);
}
.hint-item {
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 5px;
  background: var(--ld-transfer-bg);
  color: var(--ld-transfer);
}
</style>
