// AI 诊学助手接口：SSE 流式对话（支持结构化动作）+ 材料上传 + 历史查询 + 链路状态
import client from './client'
import { postSse, type SseEvent } from './sse'

export interface StreamChatOptions {
  action?: string
  payload?: Record<string, any>
  signal?: AbortSignal
}

export function streamChat(
  sessionId: string,
  message: string,
  onEvent: (event: SseEvent) => void,
  optsOrSignal?: StreamChatOptions | AbortSignal,
) {
  let opts: StreamChatOptions = {}
  if (optsOrSignal && 'aborted' in optsOrSignal) {
    opts = { signal: optsOrSignal as AbortSignal }
  } else if (optsOrSignal) {
    opts = optsOrSignal as StreamChatOptions
  }
  const body: Record<string, any> = { session_id: sessionId, message }
  if (opts.action) body.action = opts.action
  if (opts.payload) body.payload = opts.payload
  return postSse('/api/v1/chat/stream', body, onEvent, opts.signal)
}

export async function uploadMaterial(sessionId: string, file: File) {
  const form = new FormData()
  form.append('session_id', sessionId)
  form.append('file', file)
  const resp = await client.post('/chat/materials/upload', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return resp.data
}

export async function getChatFlow(sessionId: string) {
  const resp = await client.get(`/chat/flow/${encodeURIComponent(sessionId)}`)
  return resp.data
}

export async function getChatHistory(sessionId: string, limit = 50) {
  const resp = await client.get(`/chat/history/${encodeURIComponent(sessionId)}`, {
    params: { limit },
  })
  return resp.data
}
