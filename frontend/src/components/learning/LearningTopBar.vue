<template>
  <div class="learning-top-bar">
    <div class="top-head">
      <div class="title-row">
        <h2>知识渐构</h2>
        <template v-if="session">
          <b class="knowledge">{{ session.knowledge }}</b>
          <el-tag size="small" type="warning">第 {{ round }} 轮</el-tag>
          <el-tag size="small" type="info">session {{ session.session_id }}</el-tag>
          <span class="muted">断点续学：{{ stageLabel }}</span>
        </template>
      </div>
      <el-button size="small" @click="$emit('demo')">材料页示例：书表 34-2 偶数</el-button>
    </div>

    <div v-if="session" class="top-grid">
      <!-- 靶图三问 1/2：学什么（子模型进度）+ 当前所处子模型 -->
      <div class="ask-block">
        <div class="ask-label">学什么 · 子模型进度（sm1 → sm2 → …）</div>
        <div class="sub-progress">
          <template v-for="(sub, i) in submodels" :key="sub.id">
            <span class="sub-pill" :class="subClass(sub, i)" :title="sub.name || ''">
              <b>{{ sub.id }}</b>
              <span v-if="sub.name" class="sub-name">{{ sub.name }}</span>
            </span>
            <span v-if="i < submodels.length - 1" class="arrow">→</span>
          </template>
          <span v-if="!submodels.length" class="muted">完成「描述知识」后显示子模型进度</span>
        </div>
        <div class="ask-line">
          <span class="ask-tag">当前子模型</span>
          <b>{{ currentSubLabel }}</b>
          <span v-if="phaseLabel" class="muted">· Coach 阶段：{{ phaseLabel }}</span>
        </div>
      </div>

      <!-- 靶图三问 3：现在在哪一步（五步循环 → 复诊） -->
      <div class="ask-block">
        <div class="ask-label">现在在哪一步 · 五步循环 → 复诊</div>
        <div class="loop-steps">
          <template v-for="(s, i) in LOOP_STEPS" :key="s.key">
            <span class="loop-step" :class="stepClass(s.key, i)">
              <code>{{ s.key }}</code>
              <span>{{ s.label }}</span>
            </span>
            <span v-if="i < LOOP_STEPS.length - 1" class="arrow">→</span>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { LOOP_STEPS } from '../../utils/learningEvents'

const props = defineProps<{
  session: any
  stage: string
  stageLabel: string
  currentSubmodelId: string
  currentStageCard: any
  round: number
}>()

defineEmits<{ demo: [] }>()

const submodels = computed<any[]>(() => props.session?.graph?.submodels || [])
const activeSubId = computed(() =>
  String(
    props.currentStageCard?.submodel_id ||
      props.currentSubmodelId ||
      props.session?.current_submodel_id ||
      '',
  ),
)
const currentSub = computed(() => submodels.value.find((s) => s.id === activeSubId.value) || null)
const currentIndex = computed(() => submodels.value.findIndex((s) => s.id === activeSubId.value))
const currentSubLabel = computed(() =>
  activeSubId.value
    ? `${activeSubId.value}${currentSub.value?.name ? ' ' + currentSub.value.name : ''}`
    : '尚未进入子模型',
)
const phaseLabel = computed(() => props.currentStageCard?.phase_label || props.currentStageCard?.phase || '')

function subClass(sub: any, idx: number) {
  if (props.stage === 'done') return 'done'
  if (sub.id === activeSubId.value) return 'current'
  if (currentIndex.value >= 0 && idx < currentIndex.value) return 'done'
  return ''
}

function stepClass(key: string, idx: number) {
  if (props.stage === 'done') return 'done'
  if (key === props.stage) return 'current'
  const cur = LOOP_STEPS.findIndex((s) => s.key === props.stage)
  return cur >= 0 && idx < cur ? 'done' : ''
}
</script>

<style scoped>
.learning-top-bar {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  background: #fafcff;
  padding: 12px 14px;
  margin-bottom: 14px;
}
.top-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.title-row h2 {
  margin: 0;
  font-size: 20px;
}
.knowledge {
  font-size: 16px;
}
.top-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 10px;
  margin-top: 10px;
}
.ask-block {
  border-top: 1px dashed #e4e7ed;
  padding-top: 8px;
}
.ask-label {
  color: #909399;
  font-size: 12px;
  margin-bottom: 6px;
}
.sub-progress,
.loop-steps {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.sub-pill,
.loop-step {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  border: 1px solid #dcdfe6;
  border-radius: 14px;
  background: #fff;
  color: #606266;
  padding: 2px 9px;
  font-size: 12px;
}
.sub-pill.current,
.loop-step.current {
  border-color: #409eff;
  color: #409eff;
  background: #ecf5ff;
  font-weight: 700;
}
.sub-pill.done,
.loop-step.done {
  border-color: #b3e19d;
  color: #67c23a;
  background: #f0f9eb;
}
.loop-step code {
  font-size: 11px;
}
.arrow {
  color: #c0c4cc;
  font-size: 12px;
}
.ask-line {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 6px;
  font-size: 13px;
}
.ask-tag {
  font-size: 12px;
  color: #909399;
}
.muted {
  color: #909399;
  font-size: 12px;
}
</style>
