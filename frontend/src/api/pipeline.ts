// 学诊全链路接口：跑 Architect→MaterialSmith→Critic 并落库 + 历史运行查询
import client from './client'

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
