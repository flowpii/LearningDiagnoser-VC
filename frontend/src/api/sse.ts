// SSE 直连工具：fetch + ReadableStream 逐行解析 `data: {...}`（绕过 vite 代理缓冲）
// 事件 JSON 的 type 字段由调用方自行分发；流结束（done 或连接关闭）时 resolve。

const API_BASE: string = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

export interface SseEvent {
  type: string
  [key: string]: any
}

export async function postSse(
  path: string,
  body: unknown,
  onEvent: (event: SseEvent) => void,
  signal?: AbortSignal,
): Promise<void> {
  const token = localStorage.getItem('ld_token')
  const resp = await fetch(`${API_BASE}${path}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(body),
    signal,
  })
  if (!resp.ok) {
    let detail = `HTTP ${resp.status}`
    try {
      const data = await resp.json()
      detail = data?.detail || detail
    } catch {
      // 非 JSON 响应，保留状态码
    }
    throw new Error(detail)
  }
  if (!resp.body) {
    throw new Error('浏览器不支持流式响应')
  }
  const reader = resp.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''
  for (;;) {
    const { value, done } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    let idx = buffer.indexOf('\n')
    while (idx >= 0) {
      const line = buffer.slice(0, idx).trim()
      buffer = buffer.slice(idx + 1)
      if (line.startsWith('data:')) {
        const raw = line.slice(5).trim()
        if (raw) {
          try {
            onEvent(JSON.parse(raw) as SseEvent)
          } catch {
            // 忽略无法解析的心跳/注释行
          }
        }
      }
      idx = buffer.indexOf('\n')
    }
  }
  // 收尾：可能还有一行没有换行
  const tail = buffer.trim()
  if (tail.startsWith('data:')) {
    const raw = tail.slice(5).trim()
    if (raw) {
      try {
        onEvent(JSON.parse(raw) as SseEvent)
      } catch {
        // 忽略
      }
    }
  }
}
