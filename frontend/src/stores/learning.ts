// 知识渐构本地 store（断点续学闭环）：
//   - activeSessionId：当前进行中的会话（与 localStorage ld_active_session 同步）；
//   - sessions：最近一次 GET /sessions 的列表缓存；
//   - failureHistory：按 session 增量累积的 failure_history，随 step 请求携带并落 localStorage。
import { defineStore } from 'pinia'

const ACTIVE_KEY = 'ld_active_session'
const HISTORY_KEY = 'ld_failure_history'

function loadHistory(): Record<string, string[]> {
  try {
    const raw = localStorage.getItem(HISTORY_KEY)
    const parsed = raw ? JSON.parse(raw) : {}
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return {}
    const out: Record<string, string[]> = {}
    for (const key of Object.keys(parsed)) {
      const arr = (parsed as any)[key]
      if (Array.isArray(arr)) out[key] = arr.map((x) => String(x)).filter(Boolean)
    }
    return out
  } catch {
    return {}
  }
}

function persistHistory(map: Record<string, string[]>) {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(map))
  } catch {
    // 本地存储不可用时仅保留内存态
  }
}

// 增量合并：优先采用服务端累积序列；若两端出现分叉则保留公共前缀后追加新条目
function mergeSequence(current: string[], incoming: string[]): string[] {
  if (!incoming.length) return current
  const samePrefix = (a: string[], b: string[]) => a.every((v, i) => b[i] === v)
  if (incoming.length >= current.length && samePrefix(current, incoming)) return incoming
  if (current.length >= incoming.length && samePrefix(incoming, current)) return current
  let p = 0
  while (p < current.length && p < incoming.length && current[p] === incoming[p]) p += 1
  const merged = [...current]
  for (const item of incoming.slice(p)) {
    if (item && !merged.includes(item)) merged.push(item)
  }
  return merged
}

interface LearningState {
  activeSessionId: string
  sessions: any[]
  failureHistory: Record<string, string[]>
}

export const useLearningStore = defineStore('learning', {
  state: (): LearningState => ({
    activeSessionId: localStorage.getItem(ACTIVE_KEY) || '',
    sessions: [],
    failureHistory: loadHistory(),
  }),
  getters: {
    failureHistoryOf:
      (state) =>
      (sessionId: string): string[] =>
        state.failureHistory[sessionId] || [],
    ongoingSessions: (state) => state.sessions.filter((s: any) => s && s.stage !== 'done'),
    findUnfinishedFor:
      (state) =>
      (knowledge: string): any | null => {
        const k = String(knowledge || '').trim()
        const list = state.sessions
          .filter((s: any) => s && s.knowledge === k && s.stage !== 'done')
          .sort((a: any, b: any) => String(b.updated_at || '').localeCompare(String(a.updated_at || '')))
        return list[0] || null
      },
  },
  actions: {
    setSessions(items: any[]) {
      this.sessions = Array.isArray(items) ? items : []
    },
    setActiveSession(sessionId: string) {
      this.activeSessionId = sessionId || ''
      try {
        if (sessionId) localStorage.setItem(ACTIVE_KEY, sessionId)
        else localStorage.removeItem(ACTIVE_KEY)
      } catch {
        // 忽略存储异常
      }
    },
    mergeFailureHistory(sessionId: string, entries?: string[] | null) {
      if (!sessionId || !Array.isArray(entries)) return
      const incoming = entries.map((x) => String(x ?? '').trim()).filter(Boolean)
      if (!incoming.length) return
      const current = this.failureHistory[sessionId] || []
      const merged = mergeSequence(current, incoming)
      if (merged.length === current.length && merged.every((v, i) => v === current[i])) return
      this.failureHistory = { ...this.failureHistory, [sessionId]: merged }
      persistHistory(this.failureHistory)
    },
    clearFailureHistory(sessionId: string) {
      if (!sessionId || !this.failureHistory[sessionId]) return
      const next = { ...this.failureHistory }
      delete next[sessionId]
      this.failureHistory = next
      persistHistory(next)
    },
  },
})
