// 渐构段落解析器（《学习观》第 34 章）：
//   一个段落是一个学习材料；段落首行为「# + 字母 + 空格 + 段落名」，并配颜色：
//   #d 蓝色 上层材料（规述）  #e 红色 下层材料（例述）
//   #t 黄色 迁移材料（类比或对比）  #v 紫色 验证材料（习题）
//   #c 灰色 自定义（后接两个汉字交代类型，如「#c 过渡 段落名」）

export type JgMarker = 'd' | 'e' | 't' | 'v' | 'c' | null

export interface JgStyle {
  letter: 'd' | 'e' | 't' | 'v' | 'c'
  code: string
  color: string
  bg: string
  border: string
  label: string
  meaning: string
}

export const JG_STYLES: Record<'d' | 'e' | 't' | 'v' | 'c', JgStyle> = {
  d: {
    letter: 'd',
    code: '#d',
    color: '#2f7fd8',
    bg: '#eef6ff',
    border: '#409eff',
    label: '上层材料（规述）',
    meaning: 'Description',
  },
  e: {
    letter: 'e',
    code: '#e',
    color: '#d64545',
    bg: '#fff3f3',
    border: '#f56c6c',
    label: '下层材料（例述）',
    meaning: 'Experience / Example',
  },
  t: {
    letter: 't',
    code: '#t',
    color: '#b37b1e',
    bg: '#fff9ec',
    border: '#e6a23c',
    label: '迁移材料（类比或对比）',
    meaning: 'Transfer',
  },
  v: {
    letter: 'v',
    code: '#v',
    color: '#7e3fb5',
    bg: '#f7f0fc',
    border: '#9b59b6',
    label: '验证材料（习题）',
    meaning: 'Verification',
  },
  c: {
    letter: 'c',
    code: '#c',
    color: '#6f7680',
    bg: '#f5f6f7',
    border: '#909399',
    label: '自定义（汉字交代类型）',
    meaning: 'Custom',
  },
}

export interface JgParagraph {
  marker: JgMarker
  code: string
  style: JgStyle | null
  title: string
  customType: string
  content: string
  index: number
}

// 段落首行：# + 单个字母 + 空白 + 段落名（# 与字母之间按书不空格，兼容 "#d 标题"）
const MARKER_RE = /^#([detvc])(?:\s+(.*))?$/

function _newParagraph(marker: JgMarker, title = '', customType = ''): JgParagraph {
  const style = marker ? JG_STYLES[marker] : null
  return {
    marker,
    code: style ? style.code : '',
    style,
    title,
    customType,
    content: '',
    index: 0,
  }
}

export function parseJianggou(text: string | null | undefined): JgParagraph[] {
  const src = String(text ?? '').replace(/\r\n/g, '\n')
  if (!src.trim()) return []
  const out: JgParagraph[] = []
  let cur: JgParagraph | null = null

  const flush = () => {
    if (!cur) return
    cur.content = cur.content.replace(/\n+$/g, '').replace(/^\n+/g, '').trimEnd()
    if (cur.marker || cur.content.trim() || cur.title) {
      cur.index = out.length
      out.push(cur)
    }
    cur = null
  }

  for (const raw of src.split('\n')) {
    const line = raw.replace(/\s+$/g, '')
    const m = line.trim().match(MARKER_RE)
    if (m) {
      flush()
      const marker = m[1] as 'd' | 'e' | 't' | 'v' | 'c'
      let title = (m[2] || '').trim()
      let customType = ''
      if (marker === 'c' && title) {
        const parts = title.split(/\s+/)
        if (parts.length >= 2) {
          customType = parts[0]
          title = parts.slice(1).join(' ')
        }
      }
      cur = _newParagraph(marker, title, customType)
      continue
    }
    if (!cur) {
      if (!line.trim()) {
        flush()
        continue
      }
      cur = _newParagraph(null)
      cur.content = line
      continue
    }
    cur.content += (cur.content ? '\n' : '') + line
  }
  flush()
  return out
}

// 无渐构标记的普通段落（聊天流 / 事件流统一走 JianggouParagraph 渲染管线时使用）
export function plainParagraph(content: string, index = 0): JgParagraph {
  return { marker: null, code: '', style: null, title: '', customType: '', content: String(content ?? ''), index }
}

export function plainParagraphs(lines: string[] | null | undefined): JgParagraph[] {
  return (lines || []).map((line, i) => plainParagraph(String(line ?? ''), i))
}

export const MATERIAL_TYPE_LABELS: Record<string, string> = {
  upper: '上层材料',
  lower: '下层材料',
  positive: '正例',
  negative: '负例',
  contrast: '对比例组',
  factor: '因素材料',
  relation: '关系材料',
  property: '性质材料',
  verify: '验证材料',
}

const TYPE_TO_MARKER: Record<string, 'd' | 'e' | 't' | 'v' | 'c'> = {
  upper: 'd',
  factor: 'd',
  relation: 'd',
  property: 'd',
  lower: 'e',
  positive: 'e',
  negative: 'e',
  contrast: 't',
  verify: 'v',
}

export function markerForMaterialType(type?: string | null): 'd' | 'e' | 't' | 'v' | 'c' {
  return TYPE_TO_MARKER[String(type || '').toLowerCase()] ?? 'c'
}

export function markerStyle(marker: 'd' | 'e' | 't' | 'v' | 'c' | null): JgStyle | null {
  return marker ? JG_STYLES[marker] : null
}

export function materialToJianggou(material: any, index = 0): JgParagraph {
  const mtype = String(material?.type || material?.material_type || '')
  const marker = markerForMaterialType(mtype)
  const style = JG_STYLES[marker]
  const typeLabel = MATERIAL_TYPE_LABELS[mtype] || mtype || '材料'
  const title = String(material?.title || typeLabel)
  const content = String(material?.content || material?.body || '')
  const p: JgParagraph = {
    marker,
    code: style.code,
    style,
    title,
    customType: marker === 'c' ? String(material?.custom_type || typeLabel) : '',
    content,
    index,
  }
  return p
}

export function materialsToJianggou(materials: any[] | null | undefined): JgParagraph[] {
  return (materials || []).map((m, i) => materialToJianggou(m, i))
}

// 与后端 learning_store._system_draft 同口径的「系统初稿」（仅脚手架）
export interface SystemDraft {
  input_intro: string
  output_intro: string
  mapping_rule: string
}

export function systemDraftFromSubmodel(sub: any): SystemDraft {
  const inSpace = sub?.input_space || {}
  const outSpace = sub?.output_space || {}
  const concept = String(outSpace.concept || sub?.name || sub?.id || '').trim()
  const signals: string[] = (inSpace.signal || []).filter((s: any) => typeof s === 'string' && s.trim())
  const negatives: string[] = (outSpace.negative || []).filter((n: any) => typeof n === 'string' && n.trim())
  const inputIntro = String(inSpace.notes || '').trim() || signals.join('；')
  let outputIntro = concept
  if (negatives.length) outputIntro = `${concept}（区别于：${negatives.join('、')}）`
  let mappingRule = ''
  if (sub?.model_type === 'associative') {
    mappingRule = `关系类型：${sub?.relation_type || '未指定'}`
    const mediators: string[] = (sub?.mediators || []).filter((m: any) => typeof m === 'string' && m.trim())
    if (mediators.length) mappingRule += `；中介变量：${mediators.join('、')}`
  } else {
    mappingRule = `判别固定格式：满足共有属性则归为 ${concept}，否则归为非 ${concept}`
    const contrast: string[] = (sub?.contrast_set || []).filter((c: any) => typeof c === 'string' && c.trim())
    if (contrast.length) mappingRule += `；对比例：${contrast.join('、')}`
  }
  return { input_intro: inputIntro, output_intro: outputIntro, mapping_rule: mappingRule }
}

export function submodelToJianggou(sub: any, startIndex = 0, learner?: Partial<SystemDraft>): JgParagraph[] {
  const draft = systemDraftFromSubmodel(sub)
  const pick = (key: keyof SystemDraft) => {
    const v = learner?.[key]
    return v && String(v).trim() ? String(v) : draft[key]
  }
  const base = `子模型 ${sub?.id || '?'} · ${sub?.name || ''}（${sub?.role || ''} / ${sub?.model_type || ''}）\n`
  const mk = (title: string, content: string, i: number): JgParagraph => ({
    marker: 'd',
    code: '#d',
    style: JG_STYLES.d,
    title,
    customType: '',
    content,
    index: startIndex + i,
  })
  return [
    mk('输入内涵', base + pick('input_intro'), 0),
    mk('输出内涵', pick('output_intro'), 1),
    mk('映射规律', pick('mapping_rule'), 2),
  ]
}

export function graphToJianggou(
  graph: any,
  materials: any[] | null | undefined = [],
  learnerFormulations: Record<string, Partial<SystemDraft>> = {},
): JgParagraph[] {
  if (!graph || !Array.isArray(graph.submodels)) return []
  const out: JgParagraph[] = []
  const mats = Array.isArray(materials) ? materials : []
  for (const sub of graph.submodels) {
    if (!sub) continue
    const sid = String(sub.id || '')
    const blocks = submodelToJianggou(sub, out.length, learnerFormulations[sid])
    out.push(...blocks)
    const own = mats.filter((m: any) => String(m?.submodel_id || '') === sid)
    for (const m of own) {
      out.push({ ...materialToJianggou(m, out.length), index: out.length })
    }
  }
  const deps = Array.isArray(graph.deps) ? graph.deps : []
  if (deps.length) {
    out.push({
      marker: 'c',
      code: '#c',
      style: JG_STYLES.c,
      title: '依赖关系',
      customType: '作用',
      content: deps
        .map((d: any) => `- ${d.from} → ${d.to}（${d.kind || 'required'}）：前者是后者的前置判别依据`)
        .join('\n'),
      index: out.length,
    })
  }
  return out
}

export function materialsBySubmodel(materials: any[] | null | undefined): Record<string, any[]> {
  const grouped: Record<string, any[]> = {}
  for (const m of materials || []) {
    const sid = String(m?.submodel_id || '未分组')
    if (!grouped[sid]) grouped[sid] = []
    grouped[sid].push(m)
  }
  return grouped
}
