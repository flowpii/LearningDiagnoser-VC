import { actionText, failureTypeLabel, transitionLabel } from './terms'

export const STAGE_LABELS: Record<string, string> = {
  describe: '描述知识',
  evaluate: '评估学况',
  materials: '制定材料',
  inherit: '继承模型',
  verify: '验证模型',
  replan: '复诊',
  done: '已完成',
}

export const LOOP_STEPS = [
  { key: 'describe', label: '描述知识' },
  { key: 'evaluate', label: '评估学况' },
  { key: 'materials', label: '制定材料' },
  { key: 'inherit', label: '继承模型' },
  { key: 'verify', label: '验证模型' },
  { key: 'replan', label: '复诊' },
]

export interface StreamFailure {
  submodel_id: string
  label: string
  reason?: string
}

export interface StreamItem {
  kind: string
  title: string
  tagType: 'info' | 'success' | 'warning' | 'danger' | ''
  at: string
  lines: string[]
  failures?: StreamFailure[]
  transition?: string
  transitionDetail?: string
}

export function stageLabelOf(s?: string) {
  return STAGE_LABELS[s || ''] || s || '-'
}

export function formatTime(t?: string) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 19)
}

export function nowTime() {
  return new Date().toLocaleTimeString('zh-CN', { hour12: false })
}

export function verificationLevelLabel(level?: string) {
  const map: Record<string, string> = {
    pending: '待验证（pending）',
    none: '无（none）',
    low: '低（low）',
    medium: '中（medium）',
    high: '高（high）',
  }
  return map[level || ''] || level || '未验证'
}

export function actionLabel(action?: string) {
  return actionText(action)
}

export function failureLabelOf(key?: string, fallback?: string) {
  if (!key) return '—'
  return failureTypeLabel(key, fallback)
}

export function transitionOf(action?: string, nextStep?: string) {
  return transitionLabel(action, nextStep)
}

export function decisionTitle(d: any) {
  const failure = d?.dominant_failure ? `（失败类型：${failureLabelOf(d.dominant_failure)}）` : ''
  return `${actionLabel(d?.action)} → ${transitionOf(d?.action, d?.next_step)}${failure}`
}

export function failureItemsOf(decision: any): StreamFailure[] {
  const raw = decision?.failure_items
  if (Array.isArray(raw) && raw.length) {
    return raw.map((it: any) => ({
      submodel_id: String(it.submodel_id || '-'),
      label: failureTypeLabel(it.failure_type, it.failure_label),
      reason: it.reason || '',
    }))
  }
  if (decision?.dominant_failure) {
    return [{ submodel_id: '主导', label: failureLabelOf(decision.dominant_failure) }]
  }
  return []
}

export function eventToStream(ev: any, totalSteps = 0): Omit<StreamItem, 'at'> {
  const type = String(ev?.type || '')
  if (type === 'describe') {
    const lines = [`初稿靶图：子模型 ${ev.submodel_count ?? '-'} 个；状态 ${ev.status || '-'}`]
    if (ev.error) lines.push(`错误：${ev.error}`)
    if ((ev.issues || []).length) lines.push(`规则问题：${ev.issues.length} 条`)
    return { kind: type, title: '描述知识', tagType: ev.status === 'failed' ? 'danger' : 'info', lines }
  }
  if (type === 'evaluate') {
    const lines = [`建议方向：${ev.recommended_direction || '-'}`]
    if (ev.summary) lines.push(`诊断摘要：${ev.summary}`)
    if (ev.error) lines.push(`错误：${ev.error}`)
    return { kind: type, title: '评估学况', tagType: 'warning', lines }
  }
  if (type === 'materials') {
    return {
      kind: type,
      title: '制定材料',
      tagType: ev.critic_passed ? 'success' : 'warning',
      lines: [
        `材料 ${ev.materials_count ?? '-'} 条；降级 ${ev.degraded_count ?? 0} 条`,
        `Critic 六维评审：${ev.critic_passed ? '通过' : '未通过'}`,
      ],
    }
  }
  if (type === 'inherit_start' || type === 'inherit_current' || type === 'inherit_advance') {
    const st = ev.current_stage || {}
    return {
      kind: type,
      title: type === 'inherit_advance' ? '继承模型 · 下一段' : '继承模型',
      tagType: '',
      lines: [
        `阶段：${st.phase_label || st.phase || '-'}（${st.phase || '-'}）；子模型 ${st.submodel_id || '-'}`,
        `进度：${Number(ev.cursor ?? 0) + 1} / ${ev.total_steps ?? totalSteps}`,
      ],
    }
  }
  if (type === 'inherit_done') {
    return { kind: type, title: '继承模型完成', tagType: 'success', lines: ['进入验证模型'] }
  }
  if (type === 'verify_questions') {
    return {
      kind: type,
      title: '验证模型 · 出题',
      tagType: 'warning',
      lines: [`生成 ${(ev.items || []).length} 道未见情境题（pending，不把未验证当作学会）`],
    }
  }
  if (type === 'verify_graded') {
    return {
      kind: type,
      title: '验证模型 · 判分',
      tagType: (ev.failed_submodels || []).length ? 'warning' : 'success',
      lines: [
        `泛化度：${verificationLevelLabel(ev.generalization_level)}；均分 ${ev.average_score ?? '-'}`,
        `通过：${(ev.passed_submodels || []).join('、') || '—'}`,
        `失败：${(ev.failed_submodels || []).join('、') || '—'}`,
      ],
    }
  }
  if (type === 'replan') {
    const d = ev.decision || {}
    const failures = failureItemsOf(d)
    const lines = [
      `失败类型（原词）：${failures.map((f) => f.label).join('、') || '—'}`,
      `改方：${actionLabel(d.action)}（${d.strategy || '-'}）${d.material_hints?.length ? '；提示：' + d.material_hints.join('；') : ''}`,
    ]
    if (d.reason) lines.push(`理由：${d.reason}`)
    return {
      kind: type,
      title: '复诊 · 失败归类与改方',
      tagType: d.action === 'rebuild_graph' ? 'danger' : d.action === 'rematerialize' ? 'warning' : 'success',
      lines,
      failures,
      transition: transitionLabel(d.action, d.next_step || ev.stage),
      transitionDetail: `${d.action || '-'} → ${ev.stage || d.next_step || '-'}`,
    }
  }
  if (type === 'done') {
    return { kind: type, title: '完成', tagType: 'success', lines: ['本轮学习循环完成'] }
  }
  return {
    kind: type || 'event',
    title: type || '事件',
    tagType: 'info',
    lines: [ev?.error ? `错误：${ev.error}` : JSON.stringify(ev)],
  }
}

export function timelineEntryToStream(t: any): Omit<StreamItem, 'at'> {
  const failures: StreamFailure[] = (t.failed_submodels || []).length || t.dominant_failure
    ? [
        {
          submodel_id: (t.failed_submodels || []).join('、') || '复诊',
          label: failureLabelOf(t.dominant_failure),
        },
      ]
    : []
  return {
    kind: 'replan',
    title: `第 ${t.round} 轮 · 复诊回环`,
    tagType: t.action === 'rebuild_graph' ? 'danger' : t.action === 'rematerialize' ? 'warning' : 'success',
    lines: [
      `验证报告：泛化度 ${verificationLevelLabel(t.generalization_level)}；失败子模型 ${(t.failed_submodels || []).join('、') || '—'}`,
      `改方：${actionLabel(t.action)}（${t.strategy || '-'}）`,
      t.reason ? `理由：${t.reason}` : '',
    ].filter(Boolean),
    failures,
    transition: transitionLabel(t.action, t.next_step),
    transitionDetail: `${t.action || '-'} → ${t.next_step || '-'}`,
  }
}
