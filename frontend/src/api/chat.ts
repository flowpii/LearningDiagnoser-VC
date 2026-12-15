// 统一 AI 学诊助手接口：SSE 流式对话 + 历史查询
import client from './client'
import { postSse, type SseEvent } from './sse'

export function streamChat(
  sessionId: string,
  message: string,
  onEvent: (event: SseEvent) => void,
  signal?: AbortSignal,
) {
  return postSse('/api/v1/chat/stream', { session_id: sessionId, message }, onEvent, signal)
}

export async function getChatHistory(sessionId: string, limit = 50) {
  const resp = await client.get(`/chat/history/${encodeURIComponent(sessionId)}`, {
    params: { limit },
  })
  return resp.data
}
