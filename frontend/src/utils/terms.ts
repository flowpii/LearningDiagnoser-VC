// 术语展示表（严格采用《学习观》第 34 章原词，与 AI学诊助手设计方案附录 A 对齐）
// - 失败类型：rote_memory=记言待学、lower_lost=下层丢失、upper_lost=上层丢失、
//   mismatch_lower_upper=下上错配、mismatch_judge_relation=判联错配、encoding_burden=编码繁重
// - 材料类型展示见 utils/jianggou.ts 的 MATERIAL_TYPE_LABELS

export const FAILURE_TYPE_LABELS: Record<string, string> = {
  rote_memory: '记言待学',
  lower_lost: '下层丢失',
  upper_lost: '上层丢失',
  mismatch_lower_upper: '下上错配',
  mismatch_judge_relation: '判联错配',
  encoding_burden: '编码繁重',
}

export const FAILURE_TYPE_LIST: string[] = [
  '记言待学',
  '下层丢失',
  '上层丢失',
  '下上错配',
  '判联错配',
  '编码繁重',
]

export function failureTypeLabel(key?: string | null, fallbackLabel?: string | null): string {
  const k = String(key || '').trim()
  if (k && FAILURE_TYPE_LABELS[k]) return FAILURE_TYPE_LABELS[k]
  if (fallbackLabel) return String(fallbackLabel)
  return k || '未知'
}

// 复诊改方 → 可见转场文案（action=rematerialize/rebuild_graph 的转场标注）
export function transitionLabel(action?: string | null, nextStep?: string | null): string {
  const a = String(action || '')
  const n = String(nextStep || '')
  if (a === 'rematerialize' || n === 'evaluate') return '回到评估学况'
  if (a === 'rebuild_graph' || n === 'describe') return '回到描述知识'
  if (n === 'verify' || n === 'examiner') return '继续验证模型'
  if (n === 'done') return '完成本轮循环'
  return n || a || '—'
}

export function actionText(action?: string | null): string {
  const map: Record<string, string> = {
    rematerialize: '改材料',
    rebuild_graph: '重拆靶图',
    continue: '继续（不改材料）',
  }
  return map[String(action || '')] || String(action || '—')
}
