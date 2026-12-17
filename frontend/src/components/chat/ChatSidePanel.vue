<template>
  <aside class="side-panel">
    <div class="side-head">
      <div>
        <div class="ld-eyebrow">学习链路</div>
        <div class="side-title">{{ phaseTitle }}</div>
      </div>
      <span v-if="snapshot?.round" class="round-chip">第 {{ snapshot.round }} 轮</span>
    </div>

    <!-- 五步循环 stepper -->
    <div class="loop-steps">
      <div
        v-for="(s, i) in LOOP_STAGES"
        :key="s.key"
        class="loop-row"
        :class="stepClass(s.key, i)"
      >
        <div class="loop-dot">
          <span v-if="stepClass(s.key, i).includes('done')">✓</span>
          <span v-else>{{ i + 1 }}</span>
        </div>
        <div class="loop-main">
          <div class="loop-label">{{ s.label }}</div>
          <div class="loop-desc">{{ s.desc }}</div>
        </div>
      </div>
      <div v-if="snapshot?.stage === 'replan'" class="replan-note">复诊中：归类失败类型并决定改材料或重拆靶图</div>
      <div v-else-if="snapshot?.stage === 'done'" class="replan-note done">五步循环完成：泛化能力达标</div>
    </div>

    <!-- 输入材料 -->
    <div v-if="materialInfo" class="side-block material-block">
      <div class="block-label">
        <span>输入材料</span>
        <span class="ld-chip custom">{{ materialKindLabel(materialInfo.kind) }}</span>
      </div>
      <div class="material-title" :title="materialInfo.title">{{ materialInfo.title }}</div>
      <div class="material-meta">
        {{ materialInfo.chars }} 字
        <template v-if="materialInfo.truncated"> · 已截取前段分析</template>
      </div>
      <div v-if="materialInfo.sections?.length" class="section-chips">
        <span v-for="sec in materialInfo.sections.slice(0, 6)" :key="sec.title" class="section-chip">
          {{ sec.title }}
        </span>
        <span v-if="materialInfo.sections.length > 6" class="ld-muted">
          +{{ materialInfo.sections.length - 6 }}
        </span>
      </div>
    </div>

    <!-- 待学知识队列 -->
    <div v-if="hasQueue" class="side-block">
      <div class="block-label"><span>待学知识队列</span></div>
      <div v-if="snapshot.current" class="current-knowledge">
        <span class="dot"></span>
        <span class="current-name">{{ snapshot.current }}</span>
        <span class="ld-chip knowledge">进行中</span>
      </div>
      <div v-for="q in restQueue" :key="q.knowledge" class="queue-row">
        <span class="queue-name">{{ q.knowledge }}</span>
        <span class="queue-hint">{{ q.model_hint === 'concept_only' ? '判别模型' : '联结模型' }}</span>
      </div>
      <template v-if="snapshot.completed?.length">
        <div class="block-label sub"><span>已完成</span></div>
        <div v-for="(c, i) in snapshot.completed" :key="i" class="done-row">
          <span class="queue-name">{{ c.knowledge }}</span>
          <span class="ld-chip" :class="levelTone(c.generalization_level)">
            {{ generalizationMeta(c.generalization_level).label }}
          </span>
        </div>
      </template>
    </div>

    <!-- 学观色标图例 -->
    <div class="side-block legend-block">
      <div class="block-label"><span>渐构段落色标</span></div>
      <div class="legend-grid">
        <div class="legend-item"><span class="jg-swatch d">#d</span>上料 · 规述</div>
        <div class="legend-item"><span class="jg-swatch e">#e</span>下料 · 例述</div>
        <div class="legend-item"><span class="jg-swatch t">#t</span>迁移 · 对比</div>
        <div class="legend-item"><span class="jg-swatch v">#v</span>验证 · 习题</div>
      </div>
    </div>

    <el-button
      v-if="snapshot?.learning_session_id"
      class="open-learning-btn"
      size="small"
      plain
      type="primary"
      @click="$emit('open-learning', snapshot.learning_session_id)"
    >
      在「知识渐构」中打开完整画布 →
    </el-button>
  </aside>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import {
  LOOP_STAGES,
  generalizationMeta,
  materialKindLabel,
  stageIndex,
} from '../../utils/xuexi'

const props = defineProps<{
  snapshot: any | null
  material?: any | null
}>()

defineEmits<{ 'open-learning': [sessionId: string] }>()

const materialInfo = computed(() => props.material || props.snapshot?.material || null)

const hasQueue = computed(
  () => Boolean(props.snapshot?.current || props.snapshot?.queue?.length || props.snapshot?.completed?.length),
)
const restQueue = computed(() => (props.snapshot?.queue || []).slice(1))

const phaseTitle = computed(() => {
  const phase = props.snapshot?.phase
  if (phase === 'selecting') return '待确认 · 需要构建哪些知识'
  if (phase === 'learning') {
    const stage = props.snapshot?.stage
    return stage && stage !== 'done' ? `进行中 · ${stageLabelOf(stage)}` : '五步循环进行中'
  }
  if (phase === 'done') return '本轮材料学习完成'
  if (phase === 'material_ready') return '材料已就绪 · 等待分析'
  return '等待输入'
})

function stageLabelOf(stage: string): string {
  const hit = LOOP_STAGES.find((s) => s.key === stage)
  if (hit) return hit.label
  if (stage === 'replan') return '复诊'
  if (stage === 'done') return '已完成'
  return stage
}

function stepClass(key: string, idx: number): string {
  const snap = props.snapshot
  if (!snap) return ''
  const stage = snap.stage
  if (stage === 'done') return 'done'
  if (stage === 'replan') return idx <= 4 ? (idx <= 1 ? 'done' : 'pending') : 'pending'
  const cur = stageIndex(stage)
  if (cur < 0) return snap.phase === 'learning' ? 'pending' : ''
  if (idx < cur) return 'done'
  if (idx === cur) return 'active'
  return 'pending'
}

function levelTone(level?: string): string {
  const name = generalizationMeta(level).tone
  if (name === 'success') return 'knowledge'
  if (name === 'danger') return 'lower'
  if (name === 'warning') return 'transfer'
  return 'custom'
}
</script>

<style scoped>
.side-panel {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 14px;
  border: 1px solid var(--ld-line-soft);
  border-radius: var(--ld-radius);
  background: #fff;
  box-shadow: var(--ld-shadow);
  overflow-y: auto;
  max-height: 100%;
}
.side-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
}
.side-title {
  font-size: 14px;
  font-weight: 700;
  color: var(--ld-ink);
  margin-top: 2px;
}
.round-chip {
  font-size: 11px;
  padding: 1px 8px;
  border-radius: 999px;
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
  font-weight: 600;
  white-space: nowrap;
}
.loop-steps {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 8px;
  border-radius: 10px;
  background: #f8fafc;
  border: 1px solid var(--ld-line-soft);
}
.loop-row {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 5px 4px;
  border-radius: 8px;
}
.loop-dot {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  background: #e5e7eb;
  color: #6b7280;
  flex: none;
}
.loop-label {
  font-size: 13px;
  color: #4b5563;
  font-weight: 500;
  line-height: 1.3;
}
.loop-desc {
  font-size: 11px;
  color: var(--ld-faint);
  line-height: 1.4;
}
.loop-row.active {
  background: var(--ld-primary-soft);
}
.loop-row.active .loop-dot {
  background: var(--ld-primary);
  color: #fff;
  box-shadow: 0 0 0 3px rgba(47, 111, 235, 0.16);
}
.loop-row.active .loop-label {
  color: var(--ld-primary);
  font-weight: 700;
}
.loop-row.done .loop-dot {
  background: #dcfce7;
  color: #16a34a;
}
.loop-row.done .loop-label {
  color: #16a34a;
}
.loop-row.pending {
  opacity: 0.62;
}
.replan-note {
  margin-top: 4px;
  font-size: 11px;
  color: var(--ld-transfer);
  background: var(--ld-transfer-bg);
  border-radius: 6px;
  padding: 5px 8px;
  line-height: 1.5;
}
.replan-note.done {
  color: #15803d;
  background: #f0fdf4;
}
.side-block {
  border-top: 1px dashed var(--ld-line);
  padding-top: 10px;
}
.block-label {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-muted);
  letter-spacing: 0.04em;
  margin-bottom: 6px;
}
.block-label.sub {
  margin-top: 10px;
}
.material-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--ld-ink);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.material-meta {
  font-size: 11px;
  color: var(--ld-faint);
  margin-top: 2px;
}
.section-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 6px;
}
.section-chip {
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 5px;
  background: #f3f4f6;
  color: #4b5563;
  max-width: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.current-knowledge {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 600;
  color: var(--ld-ink);
  padding: 4px 0;
}
.current-knowledge .dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--ld-primary);
  box-shadow: 0 0 0 3px rgba(47, 111, 235, 0.15);
}
.current-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.queue-row,
.done-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  padding: 3px 0;
  font-size: 12px;
  color: #4b5563;
}
.queue-name {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.queue-hint {
  font-size: 11px;
  color: var(--ld-faint);
  flex: none;
}
.legend-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 4px 6px;
  font-size: 11px;
  color: #4b5563;
}
.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}
.jg-swatch {
  font-family: 'Consolas', monospace;
  font-weight: 700;
  font-size: 11px;
  padding: 0 4px;
  border-radius: 3px;
}
.jg-swatch.d {
  color: var(--ld-upper);
  background: var(--ld-upper-bg);
}
.jg-swatch.e {
  color: var(--ld-lower);
  background: var(--ld-lower-bg);
}
.jg-swatch.t {
  color: var(--ld-transfer);
  background: var(--ld-transfer-bg);
}
.jg-swatch.v {
  color: var(--ld-verify);
  background: var(--ld-verify-bg);
}
.open-learning-btn {
  width: 100%;
  margin-top: auto;
}
</style>
