<template>
  <div class="coach-card">
    <div class="coach-head">
      <div class="coach-title">
        <span class="step-badge">继承模型</span>
        <b v-if="stage">{{ stage.title || `${phaseLabel(stage)}：${stage.submodel_name || stage.submodel_id}` }}</b>
        <b v-else>继承模型 · {{ knowledge }}</b>
      </div>
      <div class="coach-chips">
        <span class="ld-chip knowledge">{{ phaseLabel(stage) }}</span>
        <span v-if="totalSteps" class="ld-chip custom">
          第 {{ Math.min(cursor + 1, totalSteps) }} / {{ totalSteps }} 段
        </span>
      </div>
    </div>

    <div class="coach-meta">
      <span class="coach-direction">{{ directionLabel(itemDirection) }}</span>
      <span class="coach-direction-desc">{{ directionDesc(itemDirection) }}</span>
      <span v-if="submodelId" class="coach-submodel">当前子模型：{{ submodelId }}</span>
    </div>

    <!-- Coach 五阶段进度 -->
    <div class="phase-track">
      <div
        v-for="p in phases"
        :key="p.key"
        class="phase-pill"
        :class="{ current: stage?.phase === p.key, passed: isPassed(p.index) }"
      >
        {{ p.label }}
      </div>
    </div>

    <div v-if="stage?.instruction" class="coach-instruction">{{ stage.instruction }}</div>

    <div v-if="stageMaterials.length" class="coach-materials">
      <div class="cm-label">本阶段材料（按渐构段落色标）</div>
      <JianggouList :items="stageMaterials" />
    </div>
    <div v-else-if="!stage" class="coach-empty">等待进入 Coach 阶段。</div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import JianggouList from '../JianggouList.vue'
import { materialsToJianggou } from '../../utils/jianggou'
import {
  coachPhaseLabel,
  directionDesc as fmtDirectionDesc,
  directionLabel as fmtDirectionLabel,
} from '../../utils/xuexi'

const props = withDefaults(
  defineProps<{
    knowledge?: string
    stage?: any
    direction?: string
    cursor?: number
    totalSteps?: number
    submodelId?: string
  }>(),
  { knowledge: '', stage: null, direction: 'bottom_up', cursor: 0, totalSteps: 0, submodelId: '' },
)

const phases = [
  { key: 'orient', label: '定向', index: 0 },
  { key: 'demonstrate', label: '示范', index: 1 },
  { key: 'practice', label: '练习', index: 2 },
  { key: 'variant', label: '变式', index: 3 },
  { key: 'feedback', label: '反馈', index: 4 },
]

const itemDirection = computed(() => props.direction || 'bottom_up')
const phaseLabel = (card: any) => coachPhaseLabel(card)
const directionLabel = (v: string) => fmtDirectionLabel(v)
const directionDesc = (v: string) => fmtDirectionDesc(v)
const currentPhaseIndex = computed(() => {
  const key = String(props.stage?.phase || '')
  if (key === 'demo') return 1
  return phases.findIndex((p) => p.key === key)
})
const isPassed = (idx: number) => currentPhaseIndex.value >= 0 && idx < currentPhaseIndex.value

const stageMaterials = computed(() => {
  const mats = props.stage?.materials
  return Array.isArray(mats) ? materialsToJianggou(mats) : []
})
</script>

<style scoped>
.coach-card {
  border: 1px solid #d6e9dd;
  border-radius: 12px;
  background: linear-gradient(180deg, #f7fcf9, #fff 50%);
  padding: 12px 14px;
  margin-top: 8px;
}
.coach-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.coach-title {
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
  background: #16a34a;
  border-radius: 5px;
  padding: 1px 7px;
}
.coach-chips {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.coach-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 10px;
  align-items: baseline;
  margin-top: 8px;
  font-size: 12px;
}
.coach-direction {
  font-weight: 700;
  color: #15803d;
}
.coach-direction-desc {
  color: var(--ld-muted);
}
.coach-submodel {
  color: var(--ld-faint);
  font-size: 11px;
}
.phase-track {
  display: flex;
  gap: 5px;
  margin: 9px 0;
  flex-wrap: wrap;
}
.phase-pill {
  font-size: 11px;
  padding: 2px 9px;
  border-radius: 999px;
  background: #f1f5f2;
  color: #6b7280;
  border: 1px solid transparent;
}
.phase-pill.passed {
  background: #dcfce7;
  color: #15803d;
}
.phase-pill.current {
  background: #16a34a;
  color: #fff;
  font-weight: 700;
  box-shadow: 0 2px 8px rgba(22, 163, 74, 0.25);
}
.coach-instruction {
  font-size: 13px;
  color: #303133;
  line-height: 1.7;
  background: #fff;
  border: 1px solid #e3efe7;
  border-radius: 9px;
  padding: 9px 11px;
}
.coach-materials {
  margin-top: 10px;
}
.cm-label {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-muted);
  margin-bottom: 6px;
}
.coach-empty {
  font-size: 12px;
  color: var(--ld-muted);
}
</style>
