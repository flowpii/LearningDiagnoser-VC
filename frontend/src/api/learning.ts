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
