// 《学习观》第 34 章术语与展示辅助（五步循环、七项诊断、失败类型、泛化程度）
export const LOOP_STAGES: { key: string; label: string; desc: string }[] = [
  { key: 'describe', label: '描述知识', desc: '拆成判别模型与联结模型' },
  { key: 'evaluate', label: '评估学况', desc: '七项诊断推测学习状态' },
  { key: 'materials', label: '制定材料', desc: '按模型槽位配齐材料' },
  { key: 'inherit', label: '继承模型', desc: '按 Coach 五阶段重建模型' },
  { key: 'verify', label: '验证模型', desc: '未见情况测泛化能力' },
]

export const STAGE_LABELS: Record<string, string> = {
  describe: '描述知识',
  evaluate: '评估学况',
  materials: '制定材料',
  inherit: '继承模型',
  verify: '验证模型',
  replan: '复诊',
  done: '已完成',
}

export function stageIndex(stage?: string | null): number {
  const idx = LOOP_STAGES.findIndex((s) => s.key === stage)
  return idx
}

export function directionLabel(direction?: string | null): string {
  if (direction === 'top_down') return '自上学习 · 规例编排'
  if (direction === 'mixed') return '混合编排'
  return '自下学习 · 例规编排'
}

export function directionDesc(direction?: string | null): string {
  if (direction === 'top_down') return '先看上层规则，再用下层例子核对（规例编排）'
  if (direction === 'mixed') return '按子模型特点混合编排'
  return '先看下层例子，从例子归纳上层规律（例规编排）'
}

export const DIAGNOSIS_DIMENSIONS: { key: string; label: string; short: string }[] = [
  { key: 'learning_misconception', label: '学习误区', short: '是否记言待学（混淆记忆目标与学习目标）' },
  { key: 'learning_preference', label: '学习偏好', short: '偏好自下学习还是自上学习' },
  { key: 'collapse', label: '坍缩误区', short: '下层丢失 / 上层丢失 / 下上错配' },
  { key: 'apt_explanation', label: '适配解释', short: '用什么概念解释最适合' },
  { key: 'prior_knowledge', label: '既有知识', short: '正迁移与负迁移' },
  { key: 'apt_split', label: '适配拆分', short: '如何拆成更友好的子知识' },
  { key: 'mastery', label: '掌握情况', short: '所建模型的泛化程度' },
]

export const SEVERITY_LABELS: Record<string, string> = {
  low: '低',
  medium: '中',
  high: '高',
}

export const FAILURE_TYPE_LABELS: Record<string, string> = {
  rote_memory: '记言待学',
  lower_lost: '下层丢失',
  upper_lost: '上层丢失',
  mismatch_lower_upper: '下上错配',
  mismatch_judge_relation: '判联错配',
  encoding_burden: '编码繁重',
}

/** 后端可能返回英文枚举键，也可能返回中文原词；统一展示为《学习观》原词 */
export function failureLabel(value?: string | null): string {
  const v = String(value || '').trim()
  if (!v) return '—'
  return FAILURE_TYPE_LABELS[v] || v
}

export const GENERALIZATION_LABELS: Record<string, { label: string; tone: string }> = {
  pending: { label: '待验证', tone: 'info' },
  none: { label: '无 · 只是重现', tone: 'danger' },
  low: { label: '低 · 仅限已见', tone: 'warning' },
  medium: { label: '中 · 部分泛化', tone: 'warning' },
  high: { label: '高 · 泛化达标', tone: 'success' },
}

export function generalizationMeta(level?: string | null) {
  return GENERALIZATION_LABELS[String(level || 'pending')] || GENERALIZATION_LABELS.pending
}

export const ACTION_LABELS: Record<string, string> = {
  rematerialize: '回到评估学况 · 改材料',
  rebuild_graph: '回到描述知识 · 重拆靶图',
  continue: '保持当前进度',
  done: '泛化能力达标 · 完成',
}

export const COACH_PHASE_LABELS: Record<string, string> = {
  orient: '定向',
  demonstrate: '示范',
  practice: '练习',
  variant: '变式',
  feedback: '反馈',
  demo: '示范',
}

export function coachPhaseLabel(card: any): string {
  if (!card) return ''
  return card.phase_label || COACH_PHASE_LABELS[card.phase] || card.phase || ''
}

export function materialKindLabel(kind?: string): string {
  return (
    {
      markdown: 'Markdown',
      pdf: 'PDF',
      text: '纯文本',
      paste: '粘贴文本',
      docx: 'Word 文档',
      epub: 'EPUB 电子书',
    }[String(kind || '')] || '文本'
  )
}

export function scorePercent(score: any): string {
  if (typeof score !== 'number' || Number.isNaN(score)) return '—'
  return `${Math.round(score * 100)}%`
}
