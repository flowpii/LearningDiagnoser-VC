// 学习闭环接口（F1–F5）：Intake / Diagnostician / Coach / Examiner / Replanner
import client from './client'
import { postSse, type SseEvent } from './sse'

export async function intake(conversation: string, goalHint = '', existingProfile?: any) {
  const resp = await client.post('/learning/intake', {
    conversation,
    goal_hint: goalHint,
    existing_profile: existingProfile ?? null,
  })
  return resp.data
}

export async function diagnose(graph: any, profile?: any, verification?: any) {
  const resp = await client.post('/learning/diagnose', {
    graph,
    profile: profile ?? null,
    verification: verification ?? null,
  })
  return resp.data
}

export async function coachSession(
  graph: any,
  materials: any[] = [],
  direction?: string | null,
  diagnosis?: any,
) {
  const resp = await client.post('/learning/coach/session', {
    graph,
    materials,
    direction: direction ?? null,
    diagnosis: diagnosis ?? null,
  })
  return resp.data
}

export function streamCoachSession(
  graph: any,
  materials: any[],
  direction: string | null,
  diagnosis: any,
  onEvent: (event: SseEvent) => void,
  signal?: AbortSignal,
) {
  return postSse(
    '/api/v1/learning/coach/session/stream',
    { graph, materials, direction, diagnosis: diagnosis ?? null },
    onEvent,
    signal,
  )
}

export async function verify(graph: any, materials?: any[], answers?: Record<string, string>) {
  const resp = await client.post('/learning/verify', {
    graph,
    materials: materials ?? null,
    answers: answers ?? null,
  })
  return resp.data
}

export async function replan(verification: any, diagnosis?: any, failureHistory?: string[]) {
  const resp = await client.post('/learning/replan', {
    verification,
    diagnosis: diagnosis ?? null,
    failure_history: failureHistory ?? null,
  })
  return resp.data
}

// ── H3 知识结构库（跨会话持久层）────────────────────────────
export async function getKnowledgeStructure(knowledge?: string) {
  const resp = await client.get('/learning/knowledge-structure', {
    params: knowledge ? { knowledge } : {},
  })
  return resp.data
}

export async function syncKnowledgeStructure(payload: {
  graph: any
  knowledge?: string
  knowledge_kind?: string
  verification?: any
}) {
  const resp = await client.post('/learning/knowledge-structure/sync', payload)
  return resp.data
}

export async function saveFormulation(payload: {
  knowledge: string
  submodel_id: string
  input_intro?: string
  output_intro?: string
  mapping_rule?: string
  submodel_name?: string
  model_type?: string
}) {
  const resp = await client.put('/learning/knowledge-structure/formulation', payload)
  return resp.data
}

// ── H4 知识渐构与五步循环编排（断点续学）────────────────────
export interface SessionStartPayload {
  session_id?: string | null
  knowledge: string
  graph?: any
  materials?: any[]
  target_graph_id?: string | null
  profile?: any
  knowledge_kind?: string
  stage?: string | null
}

export async function startSession(payload: SessionStartPayload) {
  const resp = await client.post('/learning/sessions/start', payload)
  return resp.data
}

export async function listSessions(limit = 20) {
  const resp = await client.get('/learning/sessions', { params: { limit } })
  return resp.data
}

export async function getSession(sessionId: string) {
  const resp = await client.get(`/learning/sessions/${encodeURIComponent(sessionId)}`)
  return resp.data
}

export async function stepSession(
  sessionId: string,
  payload: {
    answers?: Record<string, string> | null
    advance?: boolean
    failure_history?: string[] | null
  } = {},
) {
  const resp = await client.post(
    `/learning/sessions/${encodeURIComponent(sessionId)}/step`,
    {
      answers: payload.answers ?? null,
      advance: payload.advance ?? false,
      failure_history: payload.failure_history ?? null,
    },
  )
  return resp.data
}
