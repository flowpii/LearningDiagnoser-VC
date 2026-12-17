// Playwright E2E：AI 诊学助手对话式学习链路（材料 → 待学知识确认 → 五步循环卡片 → 验证 → 复诊）
// 后端 SSE / 上传接口由 page.route 返回确定性响应；登录与前端交互真实走 UI。
import { expect, test, type Page, type Route } from '@playwright/test'

const CORS = {
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'GET,POST,PUT,DELETE,OPTIONS',
  'access-control-allow-headers': 'Authorization, Content-Type, Accept',
}

const MOCK_GRAPH = {
  knowledge: '求导法则',
  knowledge_class: 'relation_with_context',
  submodels: [
    {
      id: 'sm1',
      role: 'input_concept',
      name: '导数定义',
      model_type: 'discriminative',
      input_space: { signal: ['瞬时变化率'], notes: '函数在某点的变化快慢' },
      output_space: { concept: '导数', negative: ['平均变化率'] },
      contrast_set: ['平均变化率'],
    },
    {
      id: 'sm2',
      role: 'relation',
      name: '求导法则',
      model_type: 'associative',
      input_space: { signal: ['函数表达式'] },
      output_space: { concept: '导函数', negative: [] },
      mediators: ['和差积商'],
      relation_type: 'linear',
    },
  ],
  deps: [{ from: 'sm1', to: 'sm2', kind: 'required' }],
  entry: ['sm1'],
  exit: ['sm2'],
}

const MATERIAL = {
  title: '导数讲义.md',
  filename: '导数讲义.md',
  kind: 'markdown',
  chars: 120,
  truncated: false,
  sections: [{ title: '导数', chars: 60 }, { title: '求导法则', chars: 60 }],
  preview: '# 导数 导数描述瞬时变化率。',
  warnings: [],
}

const CANDIDATES = [
  {
    id: 'c1',
    knowledge: '导数',
    kind: 'knowledge',
    model_hint: 'concept_only',
    reason: '可按判别模型表达的概念',
    evidence: '导数描述瞬时变化率',
    selected: true,
    source: 'llm',
  },
  {
    id: 'c2',
    knowledge: '求导法则',
    kind: 'knowledge',
    model_hint: 'relation_with_context',
    reason: '输入到输出的映射规律',
    evidence: '和差积商运算法则',
    selected: true,
    source: 'llm',
  },
  {
    id: 'c3',
    knowledge: '第 3 页数据',
    kind: 'information',
    model_hint: 'concept_only',
    reason: '需要原样记住的数据',
    evidence: '第 3 页数据',
    selected: false,
    source: 'llm',
  },
]

function sseBody(events: any[]) {
  return events.map((e) => `data: ${JSON.stringify(e)}\n\n`).join('')
}

async function fulfillJson(route: Route, body: any, status = 200) {
  await route.fulfill({
    status,
    headers: { ...CORS, 'content-type': 'application/json' },
    body: JSON.stringify(body),
  })
}

async function handlePreflight(route: Route): Promise<boolean> {
  if (route.request().method() === 'OPTIONS') {
    await route.fulfill({ status: 204, headers: CORS, body: '' })
    return true
  }
  return false
}

async function login(page: Page) {
  await page.route('**/api/v1/auth/login', async (route) => {
    if (await handlePreflight(route)) return
    await fulfillJson(route, {
      access_token: 'e2e-token',
      token_type: 'bearer',
      expires_in: 3600,
      role: 'learner',
      user_id: 'e2e-user',
    })
  })
  await page.goto('/login')
  await page.getByPlaceholder('用户名 / 邮箱（如 learner）').fill('learner')
  await page.getByPlaceholder('密码（如 Learner@123456）').fill('Learner@123456')
  await page.getByRole('button', { name: '登录' }).click()
  await page.waitForURL('**/dashboard')
}

const CANDIDATES_EVENTS = [
  {
    type: 'routing_decision',
    label: 'extract_knowledge',
    display: '材料分析 · 确定待学知识',
    confidence: 1.0,
    reason: '读到学习材料，按「描述知识」先分析其中的待学知识',
    execution_mode: 'flow',
  },
  { type: 'material', material: MATERIAL },
  { type: 'progress', stage: 'scout', label: '正在阅读材料并分析待学知识（知识 / 信息判别）...' },
  {
    type: 'token',
    content:
      '我已读完《导数讲义.md》（120 字），按《学习观》第 34 章「描述知识」先做了**知识 / 信息**判别，共找到 **2 条可渐构的待学知识**。\n\n请在下方卡片勾选你要构建的知识。',
  },
  {
    type: 'knowledge_candidates',
    candidates: CANDIDATES,
    material: MATERIAL,
    status: 'ok',
    warnings: [],
    selected: ['c1', 'c2'],
  },
  { type: 'actions', actions: [{ action: 'confirm_knowledge', label: '确认并生成学习材料' }] },
  {
    type: 'flow_snapshot',
    snapshot: {
      phase: 'selecting',
      material: MATERIAL,
      candidates_count: 3,
      selected: ['c1', 'c2'],
      current: null,
      queue: [],
      completed: [],
      learning_session_id: null,
      stage: null,
      round: 1,
    },
  },
  { type: 'done' },
]

const CONFIRM_EVENTS = [
  {
    type: 'routing_decision',
    label: 'learning_flow',
    display: '对话式五步循环',
    confidence: 1.0,
    reason: '已通过对话确认待学知识：求导法则',
    execution_mode: 'flow',
  },
  { type: 'progress', stage: 'describe', label: '描述知识：拆解渐构靶图（输入判别 / 输出判别 / 联结）' },
  {
    type: 'card',
    card_type: 'graph',
    data: { knowledge: '求导法则', graph: MOCK_GRAPH, status: 'ok', issues: [], submodel_count: 2 },
  },
  { type: 'progress', stage: 'evaluate', label: '评估学况：七项诊断' },
  {
    type: 'card',
    card_type: 'diagnosis',
    data: {
      knowledge: '求导法则',
      diagnosis: {
        items: [
          {
            dimension: 'learning_misconception',
            name: '学习误区',
            verdict: '未出现记言待学',
            severity: 'low',
            suggestion: '保持面向模型建构',
            evidence: '一般新手先验',
            missing: true,
          },
          {
            dimension: 'collapse',
            name: '坍缩误区',
            verdict: '可能上层丢失',
            severity: 'medium',
            suggestion: '引导接触上层材料',
            missing: false,
          },
        ],
        material_hints: ['补充下层例述', '增加对比例组'],
      },
      recommended_direction: 'bottom_up',
      summary: '首次接触，按一般新手先验推测',
    },
  },
  { type: 'progress', stage: 'materials', label: '制定材料' },
  {
    type: 'card',
    card_type: 'materials',
    data: {
      knowledge: '求导法则',
      materials: [
        { material_id: 'm1', submodel_id: 'sm1', type: 'upper', title: '导数定义', content: '导数是瞬时变化率' },
        { material_id: 'm2', submodel_id: 'sm1', type: 'positive', title: '正例', content: '小球位移函数在某点满足导数定义' },
      ],
      critic: { passed: true, scores: { alignment: 4 }, issues: [] },
      graph: MOCK_GRAPH,
      degraded_count: 0,
      critic_passed: true,
    },
  },
  {
    type: 'card',
    card_type: 'coach',
    data: {
      knowledge: '求导法则',
      current_stage: {
        phase: 'orient',
        phase_label: '定向',
        submodel_id: 'sm1',
        submodel_name: '导数定义',
        title: '定向：导数定义',
        instruction: '先明确要学什么：导数描述瞬时变化率。',
        materials: [],
      },
      direction: 'bottom_up',
      cursor: 0,
      total_steps: 5,
      submodel_id: 'sm1',
      round: 1,
    },
  },
  {
    type: 'token',
    content: '「求导法则」已进入**继承模型**（自下学习 · 例规编排），请完成本段后推进下一段。',
  },
  { type: 'actions', actions: [{ action: 'advance_inherit', label: '完成本段，推进下一段' }] },
  {
    type: 'flow_snapshot',
    snapshot: {
      phase: 'learning',
      material: MATERIAL,
      candidates_count: 3,
      selected: ['c2'],
      current: '求导法则',
      queue: [{ knowledge: '求导法则', model_hint: 'relation_with_context' }],
      completed: [],
      learning_session_id: 's-flow-1-k1',
      stage: 'inherit',
      round: 1,
      failure_history: [],
      timeline: [],
    },
  },
  { type: 'done' },
]

const ADVANCE_EVENTS = [
  { type: 'progress', stage: 'inherit', label: '继承模型' },
  {
    type: 'card',
    card_type: 'verify',
    data: {
      knowledge: '求导法则',
      items: [
        {
          submodel_id: 'sm1',
          submodel_name: '导数定义',
          kind: 'learn',
          question: '未见情境：x^3 在 x=2 处的瞬时变化率是多少？请写出推测过程。',
          score: null,
        },
      ],
      round: 1,
      generalization_level: 'pending',
    },
  },
  {
    type: 'token',
    content: '「求导法则」进入**验证模型**：下面是用**未见情况**出的验证题，请写下推测过程。',
  },
  { type: 'actions', actions: [{ action: 'submit_answers', label: '提交答案并判分' }] },
  {
    type: 'flow_snapshot',
    snapshot: {
      phase: 'learning',
      material: MATERIAL,
      current: '求导法则',
      queue: [{ knowledge: '求导法则', model_hint: 'relation_with_context' }],
      completed: [],
      learning_session_id: 's-flow-1-k1',
      stage: 'verify',
      round: 1,
      failure_history: [],
    },
  },
  { type: 'done' },
]

const SUBMIT_EVENTS = [
  {
    type: 'card',
    card_type: 'verify_result',
    data: {
      knowledge: '求导法则',
      verification: {
        items: [
          {
            submodel_id: 'sm1',
            submodel_name: '导数定义',
            question: '未见情境：x^3 在 x=2 处的瞬时变化率是多少？',
            answer: '只会复述定义',
            score: 0.2,
            passed: false,
            feedback: '只会复述定义，未能泛化到未见情境',
          },
        ],
        generalization_level: 'low',
        average_score: 0.2,
        failure_tags: ['sm1:failed'],
      },
      generalization_level: 'low',
      average_score: 0.2,
    },
  },
  {
    type: 'card',
    card_type: 'replan',
    data: {
      knowledge: '求导法则',
      decision: {
        action: 'rematerialize',
        next_step: 'evaluate',
        dominant_failure: 'lower_lost',
        strategy: 'strengthen_lower',
        reason: '下层材料不足，回到评估学况重新配材料',
        material_hints: ['补充下层例述'],
        failure_items: [
          { submodel_id: 'sm1', failure_type: 'lower_lost', failure_label: '下层丢失', reason: '缺少具体例述' },
        ],
      },
      round: 1,
      timeline: [
        {
          round: 1,
          dominant_failure: 'lower_lost',
          action: 'rematerialize',
          next_step: 'evaluate',
        },
      ],
      next_stage: 'evaluate',
    },
  },
  {
    type: 'token',
    content: '复诊结果：主导失败类型为**下层丢失**，将回到评估学况重新制定材料。',
  },
  {
    type: 'flow_snapshot',
    snapshot: {
      phase: 'learning',
      material: MATERIAL,
      current: '求导法则',
      queue: [{ knowledge: '求导法则', model_hint: 'relation_with_context' }],
      completed: [],
      learning_session_id: 's-flow-1-k1',
      stage: 'evaluate',
      round: 2,
      failure_history: ['lower_lost'],
    },
  },
  { type: 'done' },
]

test('对话式链路：粘贴材料→确认待学知识→五步循环卡片→验证→复诊', async ({ page }) => {
  const actions: string[] = []
  await page.route('**/api/v1/**', async (route) => {
    if (await handlePreflight(route)) return
    const req = route.request()
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') {
      return fulfillJson(route, {
        access_token: 'e2e-token',
        token_type: 'bearer',
        expires_in: 3600,
        role: 'learner',
        user_id: 'e2e-user',
      })
    }
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, { items: [], count: 0 })
    }
    if (path === '/api/v1/chat/stream' && method === 'POST') {
      const body = req.postDataJSON() || {}
      const act = String(body.action || '')
      actions.push(act || 'plain')
      let events: any[] = CANDIDATES_EVENTS
      if (act === 'confirm_knowledge') events = CONFIRM_EVENTS
      else if (act === 'advance_inherit') events = ADVANCE_EVENTS
      else if (act === 'submit_answers') events = SUBMIT_EVENTS
      return route.fulfill({
        status: 200,
        headers: { ...CORS, 'content-type': 'text/event-stream; charset=utf-8' },
        body: sseBody(events),
      })
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })

  await login(page)
  await page.getByRole('button', { name: '开新对话' }).click()
  await page.waitForURL('**/chat')
  await expect(page.getByRole('heading', { name: 'AI 诊学助手' })).toBeVisible()
  await expect(page.locator('.side-panel')).toBeVisible()
  await expect(page.locator('.side-panel')).toContainText('学习链路')

  // 1) 导入材料：粘贴教材文本 → 分析待学知识
  await page.getByRole('button', { name: '导入材料' }).click()
  await page.getByPlaceholder(/材料标题/).fill('导数讲义')
  await page.getByPlaceholder(/直接粘贴教材/).fill(
    '# 导数\n导数描述瞬时变化率。\n# 求导法则\n和差积商运算法则。第 3 页数据。',
  )
  await page.getByRole('button', { name: '分析材料中的待学知识' }).click()

  // 2) 候选待学知识卡：知识/信息分区 + 勾选
  const candCard = page.locator('.cand-card')
  await expect(candCard).toBeVisible()
  await expect(candCard).toContainText('确认你要构建的待学知识')
  await expect(candCard.locator('.cand-item')).toHaveCount(2)
  await expect(candCard).toContainText('求导法则')
  await expect(candCard).toContainText('联结模型')
  await expect(candCard.locator('.info-zone')).toContainText('第 3 页数据')
  await expect(candCard.locator('.info-zone')).toContainText('走记忆流程')
  await expect(page.locator('.side-panel .loop-row.active')).toHaveCount(0)

  // 取消勾选「导数」，只保留「求导法则」
  await candCard.locator('.cand-item').first().locator('input[type="checkbox"]').uncheck()
  await expect(page.getByRole('button', { name: /确认并生成学习材料（1）/ })).toBeVisible()

  // 3) 确认 → 靶图 / 七项诊断 / 材料包 / 继承模型 卡片
  await page.getByRole('button', { name: /确认并生成学习材料/ }).click()
  await expect(page.locator('.graph-card')).toContainText('渐构靶图 · 求导法则')
  await expect(page.locator('.graph-card')).toContainText('上层 · 概念与概念间关系')
  await expect(page.locator('.graph-card')).toContainText('联结模型')
  await expect(page.locator('.diag-card')).toContainText('七项诊断')
  await expect(page.locator('.diag-card')).toContainText('自下学习 · 例规编排')
  await expect(page.locator('.mat-card')).toContainText('学习材料包 · 求导法则')
  await expect(page.locator('.mat-card')).toContainText('导数定义')
  await expect(page.locator('.coach-card')).toContainText('定向')
  await expect(page.locator('.coach-card')).toContainText('自下学习 · 例规编排')
  await expect(page.locator('.side-panel .loop-row.active')).toContainText('继承模型')
  await expect(page.locator('.side-panel')).toContainText('求导法则')
  await expect(page.locator('.side-panel')).toContainText('导数讲义.md')

  // 4) 推进继承模型 → 验证题卡片 → 提交答案
  await page.getByRole('button', { name: '完成本段，推进下一段' }).click()
  const verifyCard = page.locator('.verify-card')
  await expect(verifyCard).toContainText('未见情况验证题 · 求导法则')
  await expect(verifyCard).toContainText('学习题 · 泛化未见')
  await expect(verifyCard).toContainText('x^3 在 x=2 处')
  await verifyCard.getByPlaceholder(/写下你的推测过程/).fill('先归为导数定义，再用求导法则求 3*2^2=12')
  await verifyCard.getByRole('button', { name: /提交答案并判分/ }).click()

  // 5) 验证判分 + 复诊卡片（《学习观》原词 + 可见转场）
  await expect(page.locator('.vr-card')).toContainText('泛化程度')
  await expect(page.locator('.vr-card')).toContainText('低 · 仅限已见')
  await expect(page.locator('.vr-card')).toContainText('只会复述定义')
  const replan = page.locator('.replan-card')
  await expect(replan).toBeVisible()
  await expect(replan).toContainText('下层丢失')
  await expect(replan).toContainText('回到评估学况')
  await expect(replan).toContainText('补充下层例述')
  await expect(page.locator('.side-panel .loop-row.active')).toContainText('评估学况')

  // 请求序列：粘贴材料（ingest_material）→ 确认 → 推进 → 提交答案
  expect(actions).toEqual(['ingest_material', 'confirm_knowledge', 'advance_inherit', 'submit_answers'])
})

test('材料文件上传：md 文件走 /chat/materials/upload 后分析候选知识', async ({ page }) => {
  const uploads: any[] = []
  await page.route('**/api/v1/**', async (route) => {
    if (await handlePreflight(route)) return
    const req = route.request()
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') {
      return fulfillJson(route, {
        access_token: 'e2e-token',
        token_type: 'bearer',
        expires_in: 3600,
        role: 'learner',
        user_id: 'e2e-user',
      })
    }
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, { items: [], count: 0 })
    }
    if (path === '/api/v1/chat/materials/upload' && method === 'POST') {
      uploads.push(req.postData() || '')
      return fulfillJson(route, {
        session_id: 's-upload-e2e',
        material: MATERIAL,
        learner_id: 'e2e-user',
      })
    }
    if (path === '/api/v1/chat/stream' && method === 'POST') {
      return route.fulfill({
        status: 200,
        headers: { ...CORS, 'content-type': 'text/event-stream; charset=utf-8' },
        body: sseBody(CANDIDATES_EVENTS),
      })
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })

  await login(page)
  await page.getByRole('button', { name: '开新对话' }).click()
  await page.waitForURL('**/chat')
  await page.getByRole('button', { name: '导入材料' }).click()
  await page.locator('input[type="file"]').setInputFiles({
    name: '导数讲义.md',
    mimeType: 'text/markdown',
    buffer: Buffer.from('# 导数\n导数描述瞬时变化率。', 'utf-8'),
  })
  await expect(page.locator('.drop-zone')).toContainText('导数讲义.md')
  await page.getByRole('button', { name: '分析材料中的待学知识' }).click()

  await expect(page.locator('.cand-card')).toBeVisible()
  await expect(page.locator('.messages')).toContainText('上传材料：《导数讲义.md》')
  await expect(page.locator('.side-panel')).toContainText('导数讲义.md')
  expect(uploads.length).toBe(1)
  expect(uploads[0]).toContain('导数讲义.md')
})
