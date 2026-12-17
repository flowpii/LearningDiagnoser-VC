<template>
  <div class="graph-card">
    <div class="gc-head">
      <div class="gc-title">
        <span class="step-badge">描述知识</span>
        <b>渐构靶图 · {{ knowledge }}</b>
      </div>
      <div class="gc-chips">
        <span class="ld-chip upper">{{ classLabel }}</span>
        <span v-if="issues?.length" class="ld-chip lower">{{ issues.length }} 条规则问题</span>
        <span v-else class="ld-chip knowledge">R0–R7 通过</span>
      </div>
    </div>

    <div v-if="graph && submodels.length" class="target-graph">
      <!-- 上层：概念与概念间关系 -->
      <div class="layer upper-layer">
        <div class="layer-tag upper">上层 · 概念与概念间关系</div>
        <div class="submodel-grid">
          <div v-for="s in submodels" :key="s.id" class="submodel-card" :class="roleTone(s)">
            <div class="sm-head">
              <span class="sm-role">{{ roleLabel(s.role) }}</span>
              <span class="sm-id">{{ s.id }}</span>
            </div>
            <div class="sm-name">{{ s.name || s.output_space?.concept || s.id }}</div>
            <div class="sm-tags">
              <span class="ld-chip" :class="s.model_type === 'associative' ? 'transfer' : 'upper'">
                {{ s.model_type === 'associative' ? '联结模型' : '判别模型' }}
              </span>
              <template v-if="s.model_type === 'associative'">
                <span class="ld-chip custom">{{ relationLabel(s.relation_type) }}</span>
              </template>
            </div>
            <div v-if="s.output_space?.concept" class="sm-line">
              <span class="k">输出概念</span>
              <span class="v">{{ s.output_space.concept }}</span>
            </div>
            <div v-if="s.output_space?.negative?.length" class="sm-line">
              <span class="k">负概念</span>
              <span class="v">非 {{ s.output_space.negative.join('、') }}</span>
            </div>
            <div v-if="s.mediators?.length" class="sm-line">
              <span class="k">中介变量</span>
              <span class="v">{{ s.mediators.join('、') }}</span>
            </div>
            <div v-if="s.input_space?.signal?.length" class="sm-line">
              <span class="k">输入信号</span>
              <span class="v">{{ s.input_space.signal.slice(0, 3).join('；') }}</span>
            </div>
            <div class="sm-forms">
              <div class="sm-form">
                <span class="k">输入内涵</span>
                <span class="v">{{ draftOf(s).input_intro || '—' }}</span>
              </div>
              <div class="sm-form">
                <span class="k">输出内涵</span>
                <span class="v">{{ draftOf(s).output_intro || '—' }}</span>
              </div>
              <div class="sm-form">
                <span class="k">映射规律</span>
                <span class="v">{{ draftOf(s).mapping_rule || '—' }}</span>
              </div>
            </div>
          </div>
        </div>
        <div v-if="deps.length" class="deps-row">
          <span class="deps-label">依赖：</span>
          <span v-for="(d, i) in deps" :key="i" class="dep-chip">
            {{ d.from }} → {{ d.to }}<template v-if="d.kind === 'soft'">（soft）</template>
          </span>
        </div>
      </div>

      <!-- 下层：常量与具体推测（等材料阶段配齐） -->
      <div class="layer lower-layer">
        <div class="layer-tag lower">下层 · 对象与具体推测</div>
        <p class="lower-hint">
          每个子模型将配齐从<strong>输入常量</strong>到<strong>输出常量</strong>的具体推测（正例 / 负例 / 对比例组 / 下料），
          并用例子归纳上层判据或映射规律；下一步「制定材料」完成配齐。验证模型时通过的<strong>未见情况案例</strong>也会累加到下层。
        </p>
        <div v-if="verifiedCases.length" class="verified-box">
          <div class="verified-title">已验证未见情况（{{ verifiedCases.length }} 条，已累加到下层）</div>
          <div v-for="(vc, i) in verifiedCases" :key="i" class="vc-item">
            <span class="vc-sub">{{ vc.submodel_id || '模型' }} · 第 {{ vc.round || 1 }} 轮 · 得分 {{ scorePct(vc.score) }}</span>
            <span class="vc-q">{{ vc.question }}</span>
            <span v-if="vc.answer" class="vc-a">你的作答：{{ vc.answer }}</span>
          </div>
        </div>
      </div>
    </div>
    <div v-else class="gc-empty">靶图拆解未返回可用结构。</div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { systemDraftFromSubmodel, type SystemDraft } from '../../utils/jianggou'

const props = withDefaults(
  defineProps<{
    knowledge?: string
    graph?: any
    status?: string
    issues?: any[]
  }>(),
  { knowledge: '', graph: null, status: 'ok', issues: () => [] },
)

const submodels = computed<any[]>(() =>
  Array.isArray(props.graph?.submodels) ? props.graph.submodels : [],
)
const deps = computed<any[]>(() => (Array.isArray(props.graph?.deps) ? props.graph.deps : []))
const verifiedCases = computed<any[]>(() =>
  Array.isArray(props.graph?.verified_cases) ? props.graph.verified_cases : [],
)

function draftOf(sub: any): SystemDraft {
  return systemDraftFromSubmodel(sub)
}

function scorePct(score: any): string {
  if (typeof score !== 'number' || Number.isNaN(score)) return '—'
  return `${Math.round(score * 100)}%`
}
const classLabel = computed(() =>
  props.graph?.knowledge_class === 'concept_only'
    ? '概念判别模型'
    : '判别模型 + 联结模型',
)

function roleLabel(role?: string): string {
  return (
    { input_concept: '输入概念', output_concept: '输出概念', relation: '联结模型位置' }[
      String(role || '')
    ] || role || '模型'
  )
}

function relationLabel(type?: string): string {
  const map: Record<string, string> = {
    constant: '常量映射',
    positive: '正相关',
    negative: '负相关',
    linear: '线性',
    nonlinear: '非线性',
    proportional: '正比',
    inverse: '反比',
  }
  return map[String(type || '')] || type || '关系'
}

function roleTone(sub: any): string {
  if (sub.model_type === 'associative') return 'assoc'
  if (sub.role === 'input_concept') return 'in'
  return 'out'
}
</script>

<style scoped>
.graph-card {
  border: 1px solid #dbe5fb;
  border-radius: 12px;
  background: #fff;
  padding: 12px 14px;
  margin-top: 8px;
}
.gc-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.gc-title {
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
  background: var(--ld-upper);
  border-radius: 5px;
  padding: 1px 7px;
}
.gc-chips {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.target-graph {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.layer {
  border-radius: 10px;
  padding: 9px 10px;
}
.upper-layer {
  background: var(--ld-upper-bg);
  border: 1px solid #d5e6fa;
}
.lower-layer {
  background: var(--ld-lower-bg);
  border: 1px dashed #f3c9c9;
}
.layer-tag {
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.04em;
  margin-bottom: 6px;
}
.layer-tag.upper {
  color: var(--ld-upper);
}
.layer-tag.lower {
  color: var(--ld-lower);
}
.submodel-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
  gap: 8px;
}
.submodel-card {
  background: #fff;
  border-radius: 9px;
  border: 1px solid var(--ld-line-soft);
  padding: 8px 9px;
  border-top: 3px solid var(--ld-upper);
}
.submodel-card.assoc {
  border-top-color: var(--ld-transfer);
}
.submodel-card.out {
  border-top-color: var(--ld-verify);
}
.sm-head {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--ld-muted);
}
.sm-role {
  font-weight: 700;
}
.sm-id {
  font-family: 'Consolas', monospace;
  color: var(--ld-faint);
}
.sm-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--ld-ink);
  margin: 3px 0 5px;
  line-height: 1.4;
}
.sm-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-bottom: 5px;
}
.sm-line {
  display: flex;
  gap: 5px;
  font-size: 11px;
  line-height: 1.55;
  color: #4b5563;
}
.sm-line .k {
  color: var(--ld-faint);
  flex: none;
}
.sm-line .v {
  word-break: break-word;
}
.deps-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
  margin-top: 8px;
  font-size: 11px;
}
.deps-label {
  color: var(--ld-upper);
  font-weight: 700;
}
.dep-chip {
  background: #fff;
  border: 1px solid #d5e6fa;
  border-radius: 5px;
  padding: 1px 6px;
  color: #4b5563;
  font-family: 'Consolas', monospace;
}
.lower-hint {
  margin: 0;
  font-size: 12px;
  color: #7a4b4b;
  line-height: 1.65;
}
.sm-forms {
  margin-top: 6px;
  padding-top: 5px;
  border-top: 1px dashed var(--ld-line-soft);
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.sm-form {
  display: flex;
  gap: 5px;
  font-size: 11px;
  line-height: 1.5;
  color: #4b5563;
}
.sm-form .k {
  flex: none;
  color: var(--ld-faint);
}
.sm-form .v {
  word-break: break-word;
}
.verified-box {
  margin-top: 8px;
  padding: 7px 9px;
  border: 1px dashed #c9d8f5;
  border-radius: 8px;
  background: #f7faff;
}
.verified-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-verify);
  margin-bottom: 4px;
}
.vc-item {
  display: flex;
  flex-direction: column;
  gap: 1px;
  padding: 4px 0;
  border-top: 1px dotted var(--ld-line-soft);
  font-size: 11px;
  line-height: 1.5;
}
.vc-item:first-of-type {
  border-top: none;
}
.vc-sub {
  color: var(--ld-faint);
}
.vc-q {
  color: #303133;
}
.vc-a {
  color: var(--ld-muted);
}
.gc-empty {
  font-size: 12px;
  color: var(--ld-muted);
  padding: 8px 0;
}
</style>
