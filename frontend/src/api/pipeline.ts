// 学诊全链路接口：跑 Architect→MaterialSmith→Critic 并落库 + 历史运行查询 + SSE 进度流
import client from './client'
import { postSse, type SseEvent } from './sse'

export async function runPipeline(knowledge: string, knowledgeClass = 'auto', maxRepair = 2) {
  const resp = await client.post('/pipeline/run', {
    knowledge,
    knowledge_class: knowledgeClass,
    max_repair: maxRepair,
  })
  return resp.data
}

export async function listRuns(limit = 20) {
  const resp = await client.get('/pipeline/runs', { params: { limit } })
  return resp.data
}

export function streamPipeline(
  knowledge: string,
  knowledgeClass: string,
  maxRepair: number,
  onEvent: (event: SseEvent) => void,
  signal?: AbortSignal,
) {
  return postSse(
    '/api/v1/pipeline/stream',
    { knowledge, knowledge_class: knowledgeClass, max_repair: maxRepair },
    onEvent,
    signal,
  )
}
