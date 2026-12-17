import { test, type Route } from '@playwright/test'

const CORS = {
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'GET,POST,PUT,DELETE,OPTIONS',
  'access-control-allow-headers': 'Authorization, Content-Type, Accept',
}
async function fulfillJson(route: Route, body: any, status = 200) {
  await route.fulfill({ status, headers: { ...CORS, 'content-type': 'application/json' }, body: JSON.stringify(body) })
}
const sse = (events: any[]) => events.map((e) => `data: ${JSON.stringify(e)}\n\n`).join('')

test('截图检查', async ({ page }) => {
  page.on('dialog', (d) => d.dismiss())
  await page.route('**/api/v1/**', async (route) => {
    const req = route.request()
    if (req.method() === 'OPTIONS') return route.fulfill({ status: 204, headers: CORS, body: '' })
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') {
      return fulfillJson(route, { access_token: 't', token_type: 'bearer', expires_in: 3600, role: 'learner', user_id: 'learner' })
    }
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, { items: [], count: 0 })
    }
    if (path === '/api/v1/chat/stream' && method === 'POST') {
      const body = req.postDataJSON() || {}
      const act = String(body.action || '')
      let events: any[] = [
        { type: 'routing_decision', label: 'extract_knowledge', display: '材料分析 · 确定待学知识', reason: '读到学习材料《导数讲义.md》', execution_mode: 'flow' },
        { type: 'material', material: { title: '导数讲义.md', kind: 'markdown', chars: 120, truncated: false, sections: [{ title: '导数', chars: 60 }, { title: '求导法则', chars: 60 }] } },
        { type: 'token', content: '我已读完《导数讲义.md》（120 字），按《学习观》第 34 章「描述知识」先做了**知识 / 信息**判别，共找到 **2 条可渐构的待学知识**。\n\n请在下方卡片里勾选你**需要构建的知识**。' },
        { type: 'knowledge_candidates', material: { title: '导数讲义.md', kind: 'markdown', chars: 120 }, selected: ['c1', 'c2'], candidates: [
          { id: 'c1', knowledge: '导数', kind: 'knowledge', model_hint: 'concept_only', reason: '可按判别模型表达的概念', evidence: '导数描述瞬时变化率', selected: true },
          { id: 'c2', knowledge: '求导法则', kind: 'knowledge', model_hint: 'relation_with_context', reason: '输入到输出的映射规律', evidence: '和差积商运算法则', selected: true },
          { id: 'c3', knowledge: '第 3 页数据', kind: 'information', model_hint: 'concept_only', reason: '需要原样记住的数据', evidence: '第 3 页数据', selected: false },
        ] },
        { type: 'actions', actions: [{ action: 'confirm_knowledge', label: '确认并生成学习材料' }] },
        { type: 'flow_snapshot', snapshot: { phase: 'selecting', material: { title: '导数讲义.md', kind: 'markdown', chars: 120, sections: [{ title: '导数', chars: 60 }, { title: '求导法则', chars: 60 }] }, candidates_count: 3, selected: ['c1', 'c2'] } },
        { type: 'done' },
      ]
      if (act === 'confirm_knowledge') {
        events = [
          { type: 'routing_decision', label: 'learning_flow', display: '对话式五步循环', reason: '已确认待学知识：求导法则', execution_mode: 'flow' },
          { type: 'progress', stage: 'describe', label: '描述知识：拆解渐构靶图（输入判别 / 输出判别 / 联结）' },
          { type: 'card', card_type: 'graph', data: { knowledge: '求导法则', graph: { knowledge_class: 'relation_with_context', submodels: [
            { id: 'sm1', role: 'input_concept', name: '导数定义', model_type: 'discriminative', input_space: { signal: ['瞬时变化率'] }, output_space: { concept: '导数', negative: ['平均变化率'] } },
            { id: 'sm2', role: 'relation', name: '求导法则', model_type: 'associative', relation_type: 'linear', mediators: ['和差积商'], output_space: { concept: '导函数' }, input_space: { signal: ['函数表达式'] } },
          ], deps: [{ from: 'sm1', to: 'sm2', kind: 'required' }] }, status: 'ok', issues: [] } },
          { type: 'card', card_type: 'diagnosis', data: { knowledge: '求导法则', recommended_direction: 'bottom_up', summary: '首次接触，按一般新手先验推测', diagnosis: { items: [
            { dimension: 'learning_misconception', name: '学习误区', verdict: '未出现记言待学', severity: 'low', suggestion: '保持面向模型建构', missing: true },
            { dimension: 'learning_preference', name: '学习偏好', verdict: '偏好自下学习', severity: 'low', suggestion: '例规编排', missing: true },
            { dimension: 'collapse', name: '坍缩误区', verdict: '可能上层丢失', severity: 'medium', suggestion: '引导接触上层材料' },
            { dimension: 'apt_explanation', name: '适配解释', verdict: '用变化率解释', severity: 'low' },
            { dimension: 'prior_knowledge', name: '既有知识', verdict: '平均变化率可正迁移', severity: 'low' },
            { dimension: 'apt_split', name: '适配拆分', verdict: '拆为 2 个子模型', severity: 'low' },
            { dimension: 'mastery', name: '掌握情况', verdict: '待验证', severity: 'low' },
          ], material_hints: ['补充下层例述', '增加对比例组'] } } },
          { type: 'card', card_type: 'materials', data: { knowledge: '求导法则', graph: { submodels: [{ id: 'sm1', name: '导数定义', model_type: 'discriminative' }] }, critic: { passed: true, issues: [] }, degraded_count: 0, materials: [
            { material_id: 'm1', submodel_id: 'sm1', type: 'upper', title: '导数定义', content: '导数是瞬时变化率' },
            { material_id: 'm2', submodel_id: 'sm1', type: 'positive', title: '正例', content: '小球位移函数在某点满足导数定义' },
          ] } },
          { type: 'card', card_type: 'coach', data: { knowledge: '求导法则', direction: 'bottom_up', cursor: 0, total_steps: 5, submodel_id: 'sm1', current_stage: { phase: 'orient', phase_label: '定向', submodel_id: 'sm1', submodel_name: '导数定义', title: '定向：导数定义', instruction: '先明确要学什么：导数描述瞬时变化率。', materials: [] } } },
          { type: 'token', content: '「求导法则」已进入**继承模型**（自下学习 · 例规编排），请完成本段后推进下一段。' },
          { type: 'actions', actions: [{ action: 'advance_inherit', label: '完成本段，推进下一段' }] },
          { type: 'flow_snapshot', snapshot: { phase: 'learning', material: { title: '导数讲义.md', kind: 'markdown', chars: 120, sections: [{ title: '导数', chars: 60 }] }, current: '求导法则', queue: [{ knowledge: '求导法则', model_hint: 'relation_with_context' }], completed: [], learning_session_id: 's-1-k1', stage: 'inherit', round: 1 } },
          { type: 'done' },
        ]
      }
      return route.fulfill({ status: 200, headers: { ...CORS, 'content-type': 'text/event-stream; charset=utf-8' }, body: sse(events) })
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })

  await page.setViewportSize({ width: 1440, height: 900 })
  await page.goto('/login')
  await page.screenshot({ path: 'shots/01-login.png' })
  await page.getByPlaceholder('用户名 / 邮箱（如 learner）').fill('learner')
  await page.getByPlaceholder('密码（如 Learner@123456）').fill('Learner@123456')
  await page.getByRole('button', { name: '登录' }).click()
  await page.waitForURL('**/dashboard')
  await page.waitForTimeout(300)
  await page.screenshot({ path: 'shots/02-dashboard.png' })
  await page.goto('/chat')
  await page.waitForTimeout(300)
  await page.screenshot({ path: 'shots/03-chat-empty.png' })
  await page.getByRole('button', { name: '导入材料' }).click()
  await page.getByPlaceholder(/直接粘贴教材/).fill('# 导数\n导数描述瞬时变化率。\n# 求导法则\n和差积商运算法则。')
  await page.getByRole('button', { name: '分析材料中的待学知识' }).click()
  await page.waitForTimeout(500)
  await page.screenshot({ path: 'shots/04-chat-candidates.png' })
  await page.getByRole('button', { name: /确认并生成学习材料/ }).click()
  await page.waitForTimeout(600)
  await page.screenshot({ path: 'shots/05-chat-flow.png', fullPage: true })
})
