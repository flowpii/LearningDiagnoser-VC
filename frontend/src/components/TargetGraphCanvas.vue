<template>
  <div class="graph-canvas">
    <!-- 画布头部：当前循环阶段（来自 session state） -->
    <div v-if="graph" class="canvas-head">
      <div class="canvas-title">
        <b>{{ knowledgeName || graph.knowledge || '渐构靶图' }}</b>
        <el-tag size="small" type="info" class="tag-sm">{{ graph.knowledge_class || '-' }}</el-tag>
        <el-tag size="small" class="tag-sm">子模型 {{ submodels.length }}</el-tag>
      </div>
      <div v-if="stage" class="stage-banner" :style="{ borderColor: stageMeta.color, color: stageMeta.color }">
        <span class="dot" :style="{ background: stageMeta.color }"></span>
        <span>当前循环阶段：{{ stageMeta.label }}</span>
        <code class="stage-key">{{ stage }}</code>
        <template v-if="stage === 'inherit' && (props.session?.phase || props.session?.current_submodel_id)">
          · {{ props.session?.phase_label || props.session?.phase }} · {{ props.session?.current_submodel_id }}
        </template>
        <template v-if="stage === 'replan' && lastFailure"> · 失败类型：{{ lastFailure }}</template>
      </div>
    </div>

    <el-empty v-if="!graph" description="完成「描述知识」后，这里显示渐构靶图画布" :image-size="70" />

    <template v-else>
      <p class="layer-hint">
        上层＝概念＋映射规律（输入内涵 / 输出内涵 / 映射规律）｜下层＝常量＋具体推测｜横向扩展走 mediators 链
      </p>

      <div
        v-for="sub in submodels"
        :key="sub.id"
        class="sub-card"
        :class="{ current: isCurrentSub(sub.id) }"
        :style="isCurrentSub(sub.id) ? { borderColor: stageMeta.color } : undefined"
        @click="emit('select', sub.id)"
      >
        <!-- 头部：角色 / 名称 / mastery 角标 / 阶段角标 -->
        <div class="sub-head">
          <div class="sub-id">
            <el-tag size="small">{{ roleLabel(sub.role) }}</el-tag>
            <b class="sub-name">{{ sub.id }} · {{ sub.name || '未命名' }}</b>
            <el-tag size="small" type="info" class="tag-sm">{{ sub.model_type }}</el-tag>
          </div>
          <div class="badges">
            <el-tag size="small" :type="subStageTag(sub).type" effect="plain" class="badge">
              {{ subStageTag(sub).label }}
            </el-tag>
            <span
              class="mastery-badge"
              :style="{ background: masteryStyle(masteryOf(sub.id)).bg, color: masteryStyle(masteryOf(sub.id)).fg }"
              :title="`mastery ${(masteryOf(sub.id) * 100).toFixed(0)}%`"
            >
              mastery {{ (masteryOf(sub.id) * 100).toFixed(0) }}%
            </span>
          </div>
        </div>

        <!-- 上层：概念 + 映射规律（含横向 mediators 链） -->
        <div class="layer upper-layer">
          <div class="layer-label">上层 · 概念 + 映射规律</div>

          <!-- 判别模型：输入概念 → 输出概念 -->
          <div v-if="sub.model_type !== 'associative'" class="concept-row">
            <div class="node input-node">
              <div class="node-title">输入概念</div>
              <div class="node-body">{{ inputConceptLabel(sub) }}</div>
              <div v-if="signalsOf(sub).length" class="node-sub">判别信号：{{ signalsOf(sub).join('；') }}</div>
              <div class="dashed-box">
                <span class="dashed-tag">虚线 · 输入外延</span>
                <span>{{ inputExtensionOf(sub) }}</span>
              </div>
            </div>
            <span class="arrow">→</span>
            <div class="node output-node">
              <div class="node-title">输出概念</div>
              <div class="node-body">{{ outputConceptLabel(sub) }}</div>
              <div v-if="negativesOf(sub).length" class="node-sub">
                负概念（非 A）：{{ negativesOf(sub).join('、') }}
              </div>
              <div v-if="sub.contrast_set?.length" class="node-sub">
                对比例组：{{ sub.contrast_set.join('、') }}
              </div>
              <div class="dashed-box">
                <span class="dashed-tag">虚线 · 输出陪域</span>
                <span>{{ outputCodomainOf(sub) }}</span>
              </div>
            </div>
            <span class="arrow">⇒</span>
            <div class="node rule-node">
              <div class="node-title">映射规律（判别固定格式）</div>
              <div class="node-body">满足输入内涵共有属性 ⇒ 归为「{{ outputConceptLabel(sub) }}」，否则归为非 A</div>
            </div>
          </div>

          <!-- 联结模型：输入概念 → mediators 链 → 输出概念 -->
          <div v-else class="mediator-chain">
            <div class="node input-node">
              <div class="node-title">输入概念</div>
              <div class="node-body">{{ inputConceptLabel(sub) }}</div>
            </div>
            <span class="arrow">→</span>
            <template v-if="mediatorsOf(sub).length">
              <template v-for="(m, mi) in mediatorsOf(sub)" :key="`${sub.id}-m-${mi}`">
                <div class="node mediator-node">
                  <div class="node-title">中介变量</div>
                  <div class="node-body">{{ m }}</div>
                </div>
                <span class="arrow">→</span>
              </template>
            </template>
            <div v-else class="node mediator-node empty">
              <div class="node-title">中介变量</div>
              <div class="node-body">无（直接映射）</div>
            </div>
            <div class="node output-node">
              <div class="node-title">输出概念</div>
              <div class="node-body">{{ outputConceptLabel(sub) }}</div>
              <div class="dashed-box">
                <span class="dashed-tag">虚线 · 输出陪域</span>
                <span>{{ outputCodomainOf(sub) }}</span>
              </div>
            </div>
            <span class="arrow">⇒</span>
            <div class="node rule-node">
              <div class="node-title">映射规律</div>
              <div class="node-body">关系类型：{{ sub.relation_type || '未指定' }}</div>
            </div>
          </div>

          <!-- 三表述：系统初稿（灰底只读） vs 学习者表述（可编辑） -->
          <div class="formulations">
            <div v-for="f in FORM_FIELDS" :key="f.key" class="form-row">
              <div class="form-label">{{ f.label }}</div>
              <div class="draft-box" :title="'系统初稿（只读）'">
                <span class="box-tag">系统初稿</span>
                <span class="draft-text">{{ draftOf(sub)[f.key] || '（初稿未给出）' }}</span>
              </div>
              <div class="learner-box">
                <span class="box-tag learner-tag">学习者表述</span>
                <el-input
                  v-model="ensureForm(sub.id)[f.key]"
                  type="textarea"
                  :autosize="{ minRows: 1, maxRows: 3 }"
                  size="small"
                  :placeholder="f.placeholder"
                  @click.stop
                />
              </div>
            </div>
            <div class="save-row">
              <el-button
                size="small"
                type="primary"
                :loading="savingId === sub.id"
                :disabled="!knowledgeName"
                @click.stop="onSave(sub)"
              >
                保存学习者表述
              </el-button>
              <span v-if="learnerUpdatedAt(sub.id)" class="updated-at">
                已保存：{{ learnerUpdatedAt(sub.id) }}
              </span>
              <span v-else class="updated-at">尚未保存</span>
            </div>
          </div>
        </div>

        <!-- 下层：常量 + 具体推测 -->
        <div class="layer lower-layer">
          <div class="layer-label">下层 · 常量 + 具体推测（输入常量 → 输出常量）</div>
          <div v-if="lowerMaterials(sub.id).length" class="lower-list">
            <div v-for="(m, mi) in lowerMaterials(sub.id)" :key="`${sub.id}-low-${mi}`" class="lower-item">
              <el-tag size="small" :type="m.type === 'negative' ? 'danger' : m.type === 'contrast' ? 'warning' : 'success'">
                {{ materialTypeLabel(m.type) }}
              </el-tag>
              <span class="lower-text">{{ m.content || m.title || '' }}</span>
              <span v-if="m.causal?.cause || m.causal?.effect" class="causal">
                具体推测：{{ m.causal?.cause || '' }} ⇒ {{ m.causal?.effect || '' }}
              </span>
            </div>
          </div>
          <div v-else class="lower-empty">
            尚未生成下层材料（进入「制定材料」后展示该子模型的输入常量 → 输出常量具体推测）
          </div>
          <div v-if="verifiedCasesOf(sub.id).length" class="verified-cases">
            <div class="verified-title">
              已验证未见情况（{{ verifiedCasesOf(sub.id).length }} 条，已累加到下层）
            </div>
            <div v-for="(vc, vi) in verifiedCasesOf(sub.id)" :key="`${sub.id}-vc-${vi}`" class="vc-row">
              <el-tag size="small" :type="vc.passed ? 'success' : 'danger'">
                第 {{ vc.round || 1 }} 轮 · {{ scorePercent(vc.score) }}
              </el-tag>
              <span class="vc-question">{{ vc.question }}</span>
              <span v-if="vc.answer" class="vc-answer">作答：{{ vc.answer }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 依赖边（子模型顺序） -->
      <div v-if="deps.length" class="deps-row">
        <span class="deps-label">依赖：</span>
        <el-tag v-for="(d, di) in deps" :key="di" size="small" type="info" class="dep-tag">
          {{ d.from }} → {{ d.to }}（{{ d.kind || 'required' }}）
        </el-tag>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { getKnowledgeStructure, saveFormulation } from '../api/learning'
import { MATERIAL_TYPE_LABELS, systemDraftFromSubmodel, type SystemDraft } from '../utils/jianggou'
import { failureTypeLabel } from '../utils/terms'
import { scorePercent } from '../utils/xuexi'

const props = defineProps<{
  graph: any | null
  knowledge?: string
  session?: any | null
  materials?: any[]
}>()

const emit = defineEmits<{
  (e: 'saved', payload: { submodelId: string; item: any }): void
  (e: 'select', submodelId: string): void
}>()

const FORM_FIELDS: { key: keyof SystemDraft; label: string; placeholder: string }[] = [
  {
    key: 'input_intro',
    label: '输入内涵',
    placeholder: '用自己的话总结：满足什么条件才属于该输入概念？',
  },
  {
    key: 'output_intro',
    label: '输出内涵',
    placeholder: '用自己的话总结：输出概念是什么？与哪些负概念区分？',
  },
  {
    key: 'mapping_rule',
    label: '映射规律',
    placeholder: '用自己的话总结：输入如何推断输出？',
  },
]

interface FormState {
  input_intro: string
  output_intro: string
  mapping_rule: string
}

const structures = ref<Record<string, any>>({})
const forms = reactive<Record<string, FormState>>({})
const savingId = ref('')

const STAGE_META: Record<string, { label: string; color: string }> = {
  describe: { label: '描述知识', color: '#909399' },
  evaluate: { label: '评估学况中', color: '#e6a23c' },
  materials: { label: '制定材料中', color: '#e6a23c' },
  inherit: { label: '继承模型中', color: '#409eff' },
  verify: { label: '待验证', color: '#9b59b6' },
  replan: { label: '复诊建议', color: '#f56c6c' },
  done: { label: '已完成', color: '#67c23a' },
}

const knowledgeName = computed(
  () => props.knowledge || props.graph?.knowledge || props.session?.knowledge || '',
)
const graph = computed(() => props.graph || null)
const submodels = computed<any[]>(() => {
  const g = graph.value
  return g && Array.isArray(g.submodels) ? g.submodels : []
})
const deps = computed<any[]>(() => {
  const g = graph.value
  return g && Array.isArray(g.deps) ? g.deps : []
})
const stage = computed(() => String(props.session?.stage || ''))
const stageMeta = computed(
  () => STAGE_META[stage.value] || { label: stage.value || '未开始', color: '#909399' },
)
const lastFailure = computed(() => {
  const tl = props.session?.timeline || []
  if (!tl.length) return ''
  const key = tl[tl.length - 1]?.dominant_failure || ''
  return key ? failureTypeLabel(key) : ''
})

function roleLabel(role?: string) {
  if (role === 'input_concept') return '输入概念'
  if (role === 'output_concept') return '输出概念'
  if (role === 'relation') return '联结模型'
  return role || '子模型'
}

function materialTypeLabel(t?: string) {
  return MATERIAL_TYPE_LABELS[String(t || '')] || t || '材料'
}

function isCurrentSub(sid: string) {
  return (
    Boolean(props.session?.current_submodel_id) &&
    props.session.current_submodel_id === sid &&
    ['inherit', 'materials', 'verify'].includes(stage.value)
  )
}

function masteryOf(sid: string) {
  const row = structures.value[sid]
  if (row) return Number(row.mastery_level || 0)
  return Number(submodels.value.find((s) => s.id === sid)?.mastery?.level || 0)
}

function masteryStyle(level: number) {
  if (level >= 0.6) return { bg: '#f0f9eb', fg: '#529b2e' }
  if (level > 0) return { bg: '#fdf6ec', fg: '#b88230' }
  return { bg: '#f4f4f5', fg: '#909399' }
}

function draftOf(sub: any): SystemDraft {
  const row = structures.value[sub.id]
  const sys = row?.formulations?.system_draft
  if (sys && (sys.input_intro || sys.output_intro || sys.mapping_rule)) return sys
  return systemDraftFromSubmodel(sub)
}

function learnerUpdatedAt(sid: string) {
  return structures.value[sid]?.formulations?.learner?.updated_at || ''
}

function signalsOf(sub: any): string[] {
  return (sub.input_space?.signal || []).filter((s: any) => typeof s === 'string' && s.trim())
}

function negativesOf(sub: any): string[] {
  return (sub.output_space?.negative || []).filter((s: any) => typeof s === 'string' && s.trim())
}

function inputConceptLabel(sub: any) {
  if (sub.role === 'relation') {
    const srcIds = deps.value.filter((d) => d.to === sub.id).map((d) => d.from)
    const src = submodels.value.filter((s) => srcIds.includes(s.id) && s.role === 'input_concept')
    if (src.length) return src.map((s) => s.name || s.id).join(' / ')
  }
  const notes = String(sub.input_space?.notes || '').trim()
  if (notes && sub.role !== 'input_concept') return `${sub.name || sub.id}（输入）`
  return sub.name || sub.input_space?.concept || sub.id
}

function outputConceptLabel(sub: any) {
  if (sub.role === 'relation') {
    const dstIds = deps.value.filter((d) => d.from === sub.id).map((d) => d.to)
    const dst = submodels.value.filter((s) => dstIds.includes(s.id) && s.role === 'output_concept')
    if (dst.length) return dst.map((s) => s.name || s.id).join(' / ')
  }
  return sub.output_space?.concept || sub.name || sub.id
}

function mediatorsOf(sub: any): string[] {
  return (sub.mediators || []).filter((m: any) => typeof m === 'string' && m.trim())
}

function inputExtensionOf(sub: any): string {
  const space = sub?.input_space || {}
  const ext = space.extension || space.extensions || space.notes
  if (typeof ext === 'string' && ext.trim()) return ext
  if (Array.isArray(ext) && ext.length) return ext.join('、')
  const signals = signalsOf(sub)
  return signals.length ? `由下层例子覆盖：${signals.join('；')}` : '由下层正例/负例的具体例子确定外延'
}

function outputCodomainOf(sub: any): string {
  const space = sub?.output_space || {}
  const codomain = space.codomain || space.range || space.extension
  if (typeof codomain === 'string' && codomain.trim()) return codomain
  if (Array.isArray(codomain) && codomain.length) return codomain.join('、')
  const neg = negativesOf(sub)
  const concept = outputConceptLabel(sub)
  return neg.length ? `${concept} / 非 ${neg.join('、')}` : concept
}

function verifiedCasesOf(sid: string): any[] {
  const raw = graph.value?.verified_cases
  if (!Array.isArray(raw)) return []
  return raw.filter((v: any) => String(v?.submodel_id || '') === sid)
}

function lowerMaterials(sid: string): any[] {
  const LOWER_TYPES = new Set(['lower', 'positive', 'negative', 'contrast'])
  return (props.materials || []).filter(
    (m: any) => String(m?.submodel_id || '') === sid && LOWER_TYPES.has(String(m?.type || '')),
  )
}

function subStageTag(sub: any): { label: string; type: 'info' | 'success' | 'warning' | 'danger' | '' } {
  const s = stage.value
  if (s === 'evaluate') return { label: '评估学况中', type: 'warning' }
  if (s === 'materials') return { label: '制定材料中', type: 'warning' }
  if (s === 'inherit') {
    if (props.session?.current_submodel_id === sub.id) {
      return { label: `继承中 · ${props.session?.phase_label || props.session?.phase || ''}`, type: '' }
    }
    return { label: '继承模型中', type: 'info' }
  }
  if (s === 'verify') {
    const v = props.session?.verification || {}
    const passed = v.passed_submodels || []
    const failed = v.failed_submodels || []
    if (passed.includes(sub.id)) return { label: '验证通过', type: 'success' }
    if (failed.includes(sub.id)) return { label: '待复诊', type: 'danger' }
    return { label: '待验证', type: 'warning' }
  }
  if (s === 'replan') return { label: '复诊建议', type: 'danger' }
  if (s === 'done') return { label: '已达标', type: 'success' }
  if (s === 'describe') return { label: '初稿脚手架', type: 'info' }
  return { label: '待开始', type: 'info' }
}

function ensureForm(sid: string): FormState {
  if (!forms[sid]) {
    forms[sid] = { input_intro: '', output_intro: '', mapping_rule: '' }
  }
  return forms[sid]
}

function initForms() {
  for (const sub of submodels.value) {
    const learner = structures.value[sub.id]?.formulations?.learner || {}
    const f = ensureForm(sub.id)
    f.input_intro = learner.input_intro || ''
    f.output_intro = learner.output_intro || ''
    f.mapping_rule = learner.mapping_rule || ''
  }
  // 清理已不存在的子模型
  for (const key of Object.keys(forms)) {
    if (!submodels.value.some((s) => s.id === key)) delete forms[key]
  }
}

async function loadStructure() {
  const k = knowledgeName.value
  if (!k) {
    structures.value = {}
    initForms()
    return
  }
  try {
    const data = await getKnowledgeStructure(k)
    const group = (data.items || [])[0]
    const map: Record<string, any> = {}
    for (const row of group?.submodels || []) {
      if (row?.submodel_id) map[row.submodel_id] = row
    }
    structures.value = map
  } catch {
    structures.value = {}
  }
  initForms()
}

async function onSave(sub: any) {
  const k = knowledgeName.value
  const f = ensureForm(sub.id)
  if (!k || !f) return
  savingId.value = sub.id
  try {
    const res = await saveFormulation({
      knowledge: k,
      submodel_id: sub.id,
      input_intro: f.input_intro,
      output_intro: f.output_intro,
      mapping_rule: f.mapping_rule,
      submodel_name: sub.name,
      model_type: sub.model_type,
    })
    const item = res.item || {}
    // 保存成功：就地更新（不整页刷新、不丢失当前会话状态）
    const prev = structures.value[sub.id] || {}
    structures.value = {
      ...structures.value,
      [sub.id]: {
        ...prev,
        ...item,
        submodel_id: sub.id,
        mastery_level: item.mastery_level ?? prev.mastery_level ?? 0,
        formulations: {
          ...(prev.formulations || {}),
          ...(item.formulations || {}),
          system_draft: item.formulations?.system_draft || prev.formulations?.system_draft || draftOf(sub),
          learner: item.formulations?.learner || { ...f, updated_at: new Date().toISOString() },
        },
      },
    }
    emit('saved', { submodelId: sub.id, item: structures.value[sub.id] })
    ElMessage.success(`已保存「${sub.name || sub.id}」的学习者表述`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '保存学习者表述失败')
  } finally {
    savingId.value = ''
  }
}

const submodelKey = computed(() => submodels.value.map((s) => s.id).join(','))

// 仅在知识点或子模型集合变化时重载知识结构（会话 step 推进不会覆盖未保存输入）
watch(
  () => [knowledgeName.value, submodelKey.value] as const,
  () => {
    // 异步加载前先同步建好表单对象，避免首帧渲染读取 undefined
    for (const sub of submodels.value) ensureForm(sub.id)
    loadStructure()
  },
  { immediate: true, flush: 'sync' },
)
</script>

<style scoped>
.graph-canvas {
  font-size: 13px;
}
.canvas-head {
  margin-bottom: 8px;
}
.canvas-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
}
.tag-sm {
  margin-left: 6px;
}
.stage-banner {
  margin-top: 8px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;
  border: 1px solid;
  border-radius: 6px;
  padding: 5px 10px;
  background: #fff;
  font-size: 12px;
  font-weight: 600;
}
.stage-banner .dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.stage-key {
  font-size: 11px;
  opacity: 0.75;
  font-family: 'Consolas', 'Menlo', monospace;
}
.layer-hint {
  color: #909399;
  font-size: 12px;
  line-height: 1.5;
  margin: 0 0 10px;
}
.sub-card {
  border: 1px solid #e4e7ed;
  border-radius: 8px;
  padding: 10px;
  margin-bottom: 12px;
  background: #fff;
  cursor: pointer;
  transition: border-color 0.2s;
}
.sub-card:hover {
  border-color: #c6e2ff;
}
.sub-card.current {
  border-width: 2px;
  box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.12);
}
.sub-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.sub-id {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
}
.sub-name {
  margin-left: 4px;
}
.badges {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.mastery-badge {
  font-size: 11px;
  border-radius: 10px;
  padding: 2px 8px;
  font-weight: 600;
}
.layer {
  border-radius: 6px;
  padding: 8px;
  margin-top: 8px;
}
.upper-layer {
  background: #f4f9ff;
  border: 1px dashed #b8d9ff;
}
.lower-layer {
  background: #f5fbf5;
  border: 1px dashed #b9e2b9;
}
.layer-label {
  font-size: 11px;
  font-weight: 700;
  color: #606266;
  margin-bottom: 6px;
  letter-spacing: 0.3px;
}
.concept-row,
.mediator-chain {
  display: flex;
  align-items: stretch;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}
.node {
  border-radius: 6px;
  padding: 6px 8px;
  border: 1px solid #dcdfe6;
  background: #fff;
  flex: 1 1 110px;
  min-width: 105px;
}
.input-node {
  border-color: #a0cfff;
}
.output-node {
  border-color: #b3e19d;
}
.mediator-node {
  border-color: #f3d19e;
  background: #fffaf0;
}
.mediator-node.empty {
  opacity: 0.65;
}
.rule-node {
  border-color: #d3adf7;
  background: #faf5ff;
  flex: 1.2 1 140px;
}
.node-title {
  font-size: 11px;
  color: #909399;
  margin-bottom: 2px;
}
.node-body {
  font-size: 12px;
  color: #303133;
  line-height: 1.4;
  word-break: break-word;
}
.node-sub {
  font-size: 11px;
  color: #606266;
  margin-top: 3px;
  line-height: 1.35;
}
.dashed-box {
  margin-top: 4px;
  padding: 3px 5px;
  border: 1px dashed #c0c4cc;
  border-radius: 4px;
  background: #fafafa;
  font-size: 11px;
  color: #606266;
  line-height: 1.4;
  display: flex;
  flex-direction: column;
  gap: 1px;
}
.dashed-tag {
  font-size: 10px;
  color: #909399;
  font-weight: 700;
}
.arrow {
  align-self: center;
  color: #909399;
  font-weight: 700;
}
.formulations {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.form-row {
  border-top: 1px dashed #dcdfe6;
  padding-top: 6px;
}
.form-label {
  font-size: 11px;
  font-weight: 700;
  color: #303133;
  margin-bottom: 3px;
}
.draft-box {
  background: #f0f2f5;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
  padding: 4px 6px;
  margin-bottom: 4px;
  line-height: 1.5;
  color: #606266;
  display: flex;
  gap: 6px;
  align-items: flex-start;
}
.box-tag {
  font-size: 10px;
  background: #e4e7ed;
  color: #909399;
  border-radius: 3px;
  padding: 0 4px;
  flex-shrink: 0;
  margin-top: 1px;
}
.draft-text {
  font-size: 12px;
  white-space: pre-wrap;
}
.learner-box {
  background: #fff;
  border: 1px solid #c6e2ff;
  border-radius: 4px;
  padding: 4px 6px;
}
.learner-tag {
  background: #ecf5ff;
  color: #409eff;
  display: inline-block;
  margin-bottom: 2px;
}
.save-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}
.updated-at {
  font-size: 11px;
  color: #909399;
}
.lower-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.lower-item {
  background: #fff;
  border: 1px solid #eef2ee;
  border-radius: 4px;
  padding: 5px 7px;
  line-height: 1.5;
}
.lower-text {
  font-size: 12px;
  color: #303133;
}
.causal {
  display: block;
  font-size: 11px;
  color: #529b2e;
  margin-top: 2px;
}
.lower-empty {
  font-size: 12px;
  color: #909399;
}
.verified-cases {
  margin-top: 7px;
  padding: 6px 7px;
  border: 1px dashed #c9d8f5;
  border-radius: 5px;
  background: #f7faff;
}
.verified-title {
  font-size: 11px;
  font-weight: 700;
  color: #7e3fb5;
  margin-bottom: 4px;
}
.vc-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
  padding: 3px 0;
  border-top: 1px dotted #e4e7ed;
  font-size: 11px;
  line-height: 1.45;
}
.vc-row:first-of-type {
  border-top: none;
}
.vc-question {
  color: #303133;
}
.vc-answer {
  color: #909399;
}
.deps-row {
  margin-top: 4px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
}
.deps-label {
  font-size: 12px;
  color: #909399;
}
.dep-tag {
  margin-right: 2px;
}
</style>
