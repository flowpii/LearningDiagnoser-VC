// Playwright E2E：三条核心链路（LLM 重接口用 route 拦截返回确定性响应，登录与前端链路真实走 UI）
//   1. 登录 → 新建学习 → 走完一个子模型五步循环 → 复诊回环
//   2. 登录 → AI 诊学助手 SSE → info 记忆流程引导卡片
//   3. 知识档案 → 断点续学（恢复同一子模型 + 同一 Coach 阶段 + failure_history 本地 store）
import { expect, test, type Page, type Route } from '@playwright/test'

const CORS = {
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'GET,POST,PUT,DELETE,OPTIONS',
  'access-control-allow-headers': 'Authorization, Content-Type, Accept',
}

const STAGE_LABELS: Record<string, string> = {
  describe: '描述知识',
  evaluate: '评估学况',
  materials: '制定材料',
  inherit: '继承模型',
  verify: '验证模型',
  replan: '复诊',
  done: '已完成',
}

const MOCK_GRAPH = {
  knowledge: '求导法则',
  knowledge_class: 'concept_only',
  submodels: [
    {
      id: 'sm1',
      role: 'input_concept',
      name: '导数定义',
      model_type: 'discriminative',
      input_space: { signal: ['瞬时变化率'], notes: '函数在某点的变化快慢' },
      output_space: { concept: '导数', negative: ['平均变化率'] },
      contrast_set: ['平均变化率'],
      mastery: { level: 0, evidence: [] },
    },
  ],
  deps: [],
  entry: ['sm1'],
  exit: ['sm1'],
}

const STAGE_CARD_1 = {
  phase: 'orient',
  phase_label: '定向',
  submodel_id: 'sm1',
  submodel_name: '导数定义',
  title: '定向：导数定义',
  instruction: '先明确要学什么：导数描述瞬时变化率。',
  materials: [],
}

const STAGE_CARD_2 = {
  phase: 'demo',
  phase_label: '示范',
  submodel_id: 'sm1',
  submodel_name: '导数定义',
  title: '示范：导数定义',
  instruction: '看示范如何从瞬时变化率得到导数。',
  materials: [],
}

function baseSession(overrides: Record<string, any> = {}) {
  return {
    session_id: 's-e2e-1',
    knowledge: '求导法则',
    stage: 'describe',
    round: 1,
    graph: null,
    materials: [],
    diagnosis: null,
    critic: {},
    coach_plan: null,
    verification: null,
    replan: null,
    cursor: 0,
    phase: null,
    phase_label: null,
    current_submodel_id: null,
    failure_history: [],
    timeline: [],
    ...overrides,
  }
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

async function mockLogin(route: Route) {
  await fulfillJson(route, {
    access_token: 'e2e-token',
    token_type: 'bearer',
    expires_in: 3600,
    role: 'learner',
    user_id: 'e2e-user',
  })
}

async function login(page: Page) {
  await page.route('**/api/v1/auth/login', async (route) => {
    if (await handlePreflight(route)) return
    await mockLogin(route)
  })
  await page.goto('/login')
  await page.getByPlaceholder('用户名 / 邮箱（如 learner）').fill('learner')
  await page.getByPlaceholder('密码（如 Learner@123456）').fill('Learner@123456')
  await page.getByRole('button', { name: '登录' }).click()
  await page.waitForURL('**/dashboard')
  await expect(page.getByRole('heading', { name: '学诊工作台' })).toBeVisible()
  await expect(page).toHaveTitle('学诊工作台 · 学诊 LearningDiagnoser')
  await expect(page.locator('.el-breadcrumb')).toContainText('学诊工作台')
  // 侧栏命名集合（禁止把「学习会话」当页面名）
  const menu = page.locator('.el-menu')
  for (const name of ['学诊工作台', '知识渐构', '知识档案', 'AI 诊学助手']) {
    await expect(menu.getByText(name, { exact: true })).toBeVisible()
  }
  await expect(page.locator('.el-menu .el-menu-item')).toHaveText([
    '学诊工作台',
    '知识渐构',
    '知识档案',
    'AI 诊学助手',
  ])
  await expect(menu).not.toContainText('学习会话')
  await expect(page.locator('.dashboard')).not.toContainText('学习会话')
  await expect(page.locator('.dashboard')).not.toContainText('我的诊断')
  // 学诊工作台：仅恢复横幅 + 三张卡（无其他入口）
  await expect(page.locator('.resume-banner')).toHaveCount(1)
  await expect(page.locator('.dash-card')).toHaveCount(3)
  await expect(page.locator('.dashboard input')).toHaveCount(0)
  await expect(page.getByRole('button', { name: '开新对话' })).toBeVisible()
  await expect(page.getByRole('button', { name: '查看知识档案' })).toBeVisible()
}

// 与后端 _session_payload 同形的响应包
function payloadOf(s: any) {
  const stages = s.coach_plan?.stages || []
  const current = stages[s.cursor] || null
  return {
    session: s,
    current_stage: s.stage === 'inherit' ? current : null,
    stage: s.stage,
    stage_label: STAGE_LABELS[s.stage] || '',
    current_submodel_id: s.current_submodel_id || current?.submodel_id || null,
    round: s.round || 1,
  }
}

// 五步循环 + 复诊回环的确定性状态机（服务端 step 语义）
function applyLoopStep(prev: any, body: any): { state: any; event: any } {
  const next = JSON.parse(JSON.stringify(prev))
  if (body.answers) {
    const graded = {
      generalization_level: 'low',
      average_score: 0.2,
      passed_submodels: [],
      failed_submodels: ['sm1'],
      items: [
        {
          submodel_id: 'sm1',
          submodel_name: '导数定义',
          kind: 'learn',
          question: '给出 x^2 的瞬时变化率？',
          score: 0.2,
          passed: false,
          feedback: '只会复述定义',
        },
      ],
    }
    next.stage = 'replan'
    next.verification = graded
    return {
      state: next,
      event: {
        type: 'verify_graded',
        stage: 'replan',
        generalization_level: 'low',
        passed_submodels: [],
        failed_submodels: ['sm1'],
        average_score: 0.2,
      },
    }
  }
  if (body.advance) {
    next.stage = 'verify'
    next.cursor = 0
    next.phase = null
    next.current_submodel_id = null
    return { state: next, event: { type: 'inherit_done', stage: 'verify' } }
  }
  if (prev.stage === 'describe') {
    next.stage = 'evaluate'
    next.graph = MOCK_GRAPH
    return { state: next, event: { type: 'describe', status: 'ok', submodel_count: 1, issues: [] } }
  }
  if (prev.stage === 'evaluate') {
    next.stage = 'materials'
    next.diagnosis = {
      recommended_direction: 'bottom_up',
      summary: '先补下层材料',
      items: [],
      material_hints: ['补充下层例述'],
    }
    return {
      state: next,
      event: { type: 'evaluate', status: 'ok', recommended_direction: 'bottom_up', summary: '先补下层材料' },
    }
  }
  if (prev.stage === 'materials') {
    next.stage = 'inherit'
    next.materials = [
      {
        material_id: 'm1',
        submodel_id: 'sm1',
        type: 'upper',
        title: '导数定义',
        content: '导数是瞬时变化率',
      },
    ]
    next.critic = { passed: true, scores: {}, issues: [] }
    return {
      state: next,
      event: { type: 'materials', materials_count: 1, degraded_count: 0, critic_passed: true },
    }
  }
  if (prev.stage === 'inherit') {
    next.coach_plan = { direction: 'bottom_up', stages: [STAGE_CARD_1], total_steps: 1 }
    next.cursor = 0
    next.phase = 'orient'
    next.current_submodel_id = 'sm1'
    return {
      state: next,
      event: {
        type: 'inherit_start',
        stage: 'inherit',
        current_stage: STAGE_CARD_1,
        cursor: 0,
        total_steps: 1,
      },
    }
  }
  if (prev.stage === 'verify') {
    const pending = {
      generalization_level: 'pending',
      average_score: null,
      passed_submodels: [],
      failed_submodels: [],
      items: [
        {
          submodel_id: 'sm1',
          submodel_name: '导数定义',
          kind: 'learn',
          question: '给出 x^2 的瞬时变化率？',
          score: null,
        },
      ],
    }
    next.stage = 'verify'
    next.verification = pending
    return {
      state: next,
      event: { type: 'verify_questions', stage: 'verify', items: pending.items },
    }
  }
  if (prev.stage === 'replan') {
    const decision = {
      action: 'rematerialize',
      next_step: 'evaluate',
      dominant_failure: 'lower_lost',
      strategy: 'strengthen_lower',
      reason: '下层材料不足，回到评估学况重新配材料',
      material_hints: ['补充下层例述'],
      failure_items: [
        { submodel_id: 'sm1', failure_type: 'lower_lost', failure_label: '下层丢失', reason: '缺少具体例述' },
      ],
    }
    next.stage = 'evaluate'
    next.round = 2
    next.replan = decision
    next.coach_plan = null
    next.cursor = 0
    next.phase = null
    next.phase_label = null
    next.current_submodel_id = null
    next.failure_history = ['lower_lost']
    next.timeline = [
      {
        round: 1,
        generalization_level: 'low',
        failed_submodels: ['sm1'],
        passed_submodels: [],
        dominant_failure: 'lower_lost',
        action: 'rematerialize',
        strategy: 'strengthen_lower',
        next_step: 'evaluate',
        reason: '下层材料不足，回到评估学况重新配材料',
      },
    ]
    return { state: next, event: { type: 'replan', stage: 'evaluate', decision } }
  }
  return { state: next, event: { type: 'done', stage: 'done' } }
}

test('链路1：登录→工作台恢复→五步循环→复诊回环回到评估学况', async ({ page }) => {
  let state = baseSession()
  await page.route('**/api/v1/**', async (route) => {
    if (await handlePreflight(route)) return
    const req = route.request()
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') return mockLogin(route)
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, {
        items: [
          {
            session_id: state.session_id,
            knowledge: state.knowledge,
            stage: state.stage,
            round: state.round,
            updated_at: '2026-12-15T10:00:00',
          },
        ],
        count: 1,
      })
    }
    if (path === `/api/v1/learning/sessions/${state.session_id}` && method === 'GET') {
      return fulfillJson(route, payloadOf(state))
    }
    if (path === '/api/v1/learning/knowledge-structure' && method === 'GET') {
      return fulfillJson(route, { items: [] })
    }
    if (path === `/api/v1/learning/sessions/${state.session_id}/step` && method === 'POST') {
      const out = applyLoopStep(state, req.postDataJSON() || {})
      state = out.state
      return fulfillJson(route, {
        ...payloadOf(state),
        event: out.event,
        next_stage: state.stage,
      })
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })

  await login(page)

  // 学诊工作台：顶部恢复横幅 + 三卡；从「继续学习」卡一键恢复
  await expect(page.locator('.resume-banner')).toContainText('求导法则')
  await expect(page.locator('.resume-banner')).toContainText('描述知识')
  await expect(page.locator('.continue-card')).toContainText('求导法则')
  await page.locator('.continue-card').getByRole('button', { name: '继续学习' }).click()
  await page.waitForURL('**/learning?session=s-e2e-1')
  await expect(page.getByRole('heading', { name: '知识渐构' })).toBeVisible()
  await expect(page).toHaveTitle('知识渐构 · 学诊 LearningDiagnoser')
  // 三区结构：顶栏 + 左主区单操作卡（60%）+ 右栏 Tab（40%，默认靶图画布）
  await expect(page.locator('.learning-top-bar')).toBeVisible()
  await expect(page.locator('.learning-top-bar .loop-step')).toHaveCount(6)
  await expect(page.locator('.main-col')).toBeVisible()
  await expect(page.locator('.right-col')).toBeVisible()
  await expect(page.locator('.main-col .el-card')).toHaveCount(1)
  await expect(page.locator('.main-col .step-card')).toHaveCount(1)
  await expect(page.locator('.right-panel')).toBeVisible()
  await expect(page.locator('.right-tabs .el-tabs__item')).toHaveText(['靶图画布', '材料包', '循环时间线'])
  await expect(page.locator('.learning-page')).not.toContainText('学习会话')
  await expect(page.locator('.learning-page')).not.toContainText('我的诊断')
  await expect(page.locator('.graph-canvas')).toBeVisible()
  await expect(page.locator('.el-tab-pane:visible')).toHaveCount(1)
  await expect(page.getByText('当前材料（按子模型分组 · 渐构段落色标）')).toHaveCount(0)
  await expect(page.getByText('循环时间线（再诊断看得见）')).toHaveCount(0)
  // 切到「循环时间线」Tab 查看逐事件事件流
  await page.getByRole('tab', { name: '循环时间线' }).click()
  await expect(page.getByText('循环时间线（再诊断看得见）')).toBeVisible()
  // 事件流统一经 JianggouParagraph 渲染管线（plain 段落 + markdown-it）
  await expect(page.locator('.stream-box .jg-paragraph.plain').first()).toBeVisible()
  await expect(page.getByText('当前步骤：描述知识')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(1)

  // 1) 描述知识 → 评估学况（事件立即增量插入事件流）
  await page.getByRole('button', { name: /执行「描述知识」/ }).click()
  await expect(page.getByText('当前步骤：评估学况')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(2)

  // 2) 评估学况 → 制定材料
  await page.getByRole('button', { name: /执行「评估学况」/ }).click()
  await expect(page.getByText('当前步骤：制定材料')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(3)

  // 3) 制定材料 → 继承模型
  await page.getByRole('button', { name: /执行「制定材料」/ }).click()
  await expect(page.getByText('当前步骤：继承模型')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(4)

  // 4) 继承模型（子模型 sm1 · 定向）→ 推进 → 验证模型
  await page.getByRole('button', { name: /开始「继承模型」/ }).click()
  await expect(page.locator('.stage-head').getByText('定向（orient）')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(5)
  await page.getByRole('button', { name: /完成本阶段，进入验证模型/ }).click()
  await expect(page.getByText('当前步骤：验证模型')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(6)

  // 5) 验证模型：出题 → 答题判分 → 复诊
  await page.getByRole('button', { name: /生成验证题/ }).click()
  await expect(page.getByPlaceholder(/写下你的推测过程/)).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(7)

  await page.getByPlaceholder(/写下你的推测过程/).fill('它是瞬时变化率，不是平均变化率')
  await page.getByRole('button', { name: /提交答案并判分/ }).click()
  await expect(page.getByText('当前步骤：复诊')).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(8)

  await page.getByRole('button', { name: /执行「复诊」/ }).click()
  // 复诊回环：回到 evaluate 而非第一屏 describe
  await expect(page.getByText('当前步骤：评估学况')).toBeVisible()
  await expect(page.getByRole('button', { name: /重新评估学况（结合验证反馈）/ })).toBeVisible()
  await expect(page.locator('.stream-item')).toHaveCount(9)
  // 复诊事件：原词失败类型 + 可见转场
  const streamText = await page.locator('.stream-box').innerText()
  expect(streamText).toContain('复诊 · 失败归类与改方')
  expect(streamText).toContain('下层丢失')
  expect(streamText).toContain('回到评估学况')
  // 切回默认「靶图画布」Tab：状态来自 session state（evaluate）
  await page.getByRole('tab', { name: '靶图画布' }).click()
  await expect(page.getByText('当前循环阶段：评估学况中')).toBeVisible()
  await expect(page.locator('.stage-key', { hasText: 'evaluate' })).toBeVisible()
})

test('链路2：登录→AI 诊学助手 SSE→info 走记忆流程引导卡片', async ({ page }) => {
  const sseEvents = [
    {
      type: 'routing_decision',
      label: 'info',
      display: '信息（记忆流程）',
      confidence: 0.85,
      reason: '背单词列表属于需要原样记住的事实性信息，不要求举一反三建构模型',
      execution_mode: 'guidance',
    },
    {
      type: 'guidance',
      message:
        '该内容是「信息」而非「知识」。《学习观》：记忆的对象是信息，学习的对象是知识；信息适合走记忆流程（记住即可），不需要渐构靶图。',
      action_label: '',
      action_url: '',
    },
    {
      type: 'token',
      content: '请记住：**这是信息**，走 `记忆流程` 即可。\n\n```js\nconst x = 1\n```',
    },
    { type: 'done' },
  ]
  const sseBody = sseEvents.map((e) => `data: ${JSON.stringify(e)}\n\n`).join('')
  await page.route('**/api/v1/**', async (route) => {
    if (await handlePreflight(route)) return
    const req = route.request()
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') return mockLogin(route)
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, { items: [], count: 0 })
    }
    if (path === '/api/v1/chat/stream' && method === 'POST') {
      return route.fulfill({
        status: 200,
        headers: { ...CORS, 'content-type': 'text/event-stream; charset=utf-8' },
        body: sseBody,
      })
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })
  await login(page)

  await page.getByRole('button', { name: '开新对话' }).click()
  await page.waitForURL('**/chat')
  await expect(page.getByRole('heading', { name: 'AI 诊学助手' })).toBeVisible()
  await expect(page.getByText('判断你要学什么、带你该去的地方', { exact: true })).toBeVisible()
  await expect(page).toHaveTitle('AI 诊学助手 · 学诊 LearningDiagnoser')
  await page.getByPlaceholder(/例如：我想学/).fill('背单词列表')
  await page.getByRole('button', { name: '发送' }).click()

  const card = page.locator('.info-guide-card')
  await expect(card).toHaveCount(1)
  await expect(card).toBeVisible()
  await expect(card).toContainText('这是信息，走记忆流程')
  await expect(card).toContainText('记忆的对象是信息，学习的对象是知识')
  await expect(card).toContainText('该内容是「信息」而非「知识」')
  await expect(card).toContainText('路由依据：背单词列表属于需要原样记住的事实性信息')
  // markdown-it + highlight.js：聊天流经 JianggouParagraph 渲染行内 Markdown / 代码块
  const bubbleContent = page.locator('.bubble .jg-content')
  await expect(bubbleContent.locator('strong')).toHaveText('这是信息')
  await expect(bubbleContent.locator('code').first()).toHaveText('记忆流程')
  await expect(bubbleContent.locator('pre.hljs')).toBeVisible()
  await expect(bubbleContent.locator('pre.hljs')).toContainText('const x = 1')
  await expect(bubbleContent.locator('pre.hljs .hljs-keyword')).toBeVisible()
  // 不渲染靶图 / 全链路计划 / 结果卡片，也不出现普通路由 alert 或重复 guidance alert
  await expect(page.locator('.plan-step')).toHaveCount(0)
  await expect(page.getByText(/^学诊结果：/)).toHaveCount(0)
  await expect(page.getByText('路由：信息（记忆流程）')).toHaveCount(0)
  await expect(page.locator('.el-alert')).toHaveCount(0)
})

test('链路3：知识档案→断点续学恢复同一子模型与 Coach 阶段', async ({ page }) => {
  const resumePayload = {
    session: baseSession({
      session_id: 's-resume-1',
      stage: 'inherit',
      graph: MOCK_GRAPH,
      coach_plan: { direction: 'bottom_up', stages: [STAGE_CARD_2, STAGE_CARD_1], total_steps: 2 },
      cursor: 0,
      phase: 'demo',
      phase_label: '示范',
      current_submodel_id: 'sm1',
      failure_history: ['lower_lost'],
    }),
    current_stage: STAGE_CARD_2,
    stage: 'inherit',
    stage_label: '继承模型',
    current_submodel_id: 'sm1',
    round: 1,
  }
  const ksItems = [
    {
      knowledge: '求导法则',
      knowledge_kind: 'knowledge',
      updated_at: '2026-12-15T10:30:00',
      source_graph: MOCK_GRAPH,
      submodels: [
        {
          submodel_id: 'sm1',
          submodel_name: '导数定义',
          model_type: 'discriminative',
          mastery_level: 0.2,
          mastery_evidence: [{ type: 'verification', round: 1, score: 0.2, passed: false }],
          formulations: {
            system_draft: { input_intro: '瞬时变化率', output_intro: '导数', mapping_rule: '判别固定格式' },
            learner: { input_intro: '我的总结' },
          },
          history: [
            {
              round: 1,
              score: 0.2,
              passed: false,
              generalization_level: 'low',
              failure_tags: ['下层丢失'],
              at: '2026-12-15T09:00:00',
            },
          ],
        },
      ],
    },
  ]
  await page.route('**/api/v1/**', async (route) => {
    if (await handlePreflight(route)) return
    const req = route.request()
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') return mockLogin(route)
    if (path === '/api/v1/learning/knowledge-structure' && method === 'GET') {
      return fulfillJson(route, { items: ksItems, count: 1 })
    }
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, {
        items: [
          {
            session_id: 's-resume-1',
            knowledge: '求导法则',
            stage: 'inherit',
            round: 1,
            updated_at: '2026-12-15T10:30:00',
          },
        ],
        count: 1,
      })
    }
    if (path === '/api/v1/learning/sessions/s-resume-1' && method === 'GET') {
      return fulfillJson(route, resumePayload)
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })

  await login(page)
  await page.getByRole('button', { name: '查看知识档案' }).click()
  await page.waitForURL('**/knowledge')
  await expect(page.getByRole('heading', { name: '知识档案' })).toBeVisible()
  await expect(page).toHaveTitle('知识档案 · 学诊 LearningDiagnoser')
  await expect(page.getByText('未完成会话 · 断点续学')).toBeVisible()
  // 知识档案页 mastery 与最近验证结果一致（0.2 → 部分掌握 20%，历史得分 0.2）
  await expect(page.getByText('部分掌握 20%')).toBeVisible()
  await expect(page.getByText(/得分 0\.2/)).toBeVisible()

  await page.getByRole('button', { name: '继续学习' }).click()
  await page.waitForURL('**/learning?session=s-resume-1')

  await expect(page.getByRole('heading', { name: '知识渐构' })).toBeVisible()
  await expect(page).toHaveTitle('知识渐构 · 学诊 LearningDiagnoser')
  await expect(page.getByText(/断点续学：继承模型/)).toBeVisible()
  await expect(page.getByText('当前步骤：继承模型')).toBeVisible()
  await expect(page.getByText('示范（demo）')).toBeVisible()
  await expect(page.getByText('第 1 / 2 段')).toBeVisible()
  await expect(page.getByText('当前循环阶段：继承模型中')).toBeVisible()
  // 三区结构：顶栏 + 左主区单操作卡 + 右栏默认靶图画布 Tab
  await expect(page.locator('.learning-top-bar')).toBeVisible()
  await expect(page.locator('.learning-top-bar .loop-step')).toHaveCount(6)
  await expect(page.locator('.learning-top-bar')).toContainText('当前子模型')
  await expect(page.locator('.main-col .step-card')).toHaveCount(1)
  await expect(page.locator('.main-col .el-card')).toHaveCount(1)
  await expect(page.locator('.right-panel')).toBeVisible()
  await expect(page.locator('.right-tabs .el-tabs__item')).toHaveText(['靶图画布', '材料包', '循环时间线'])
  await expect(page.locator('.learning-page')).not.toContainText('学习会话')
  await expect(page.locator('.learning-page')).not.toContainText('我的诊断')
  await expect(page.locator('.el-tab-pane:visible')).toHaveCount(1)
  await expect(page.getByPlaceholder('如：求导法则')).toHaveCount(0)
  await expect(page.getByText('开始新的知识渐构')).toHaveCount(0)
  await expect(page.getByText('当前材料（按子模型分组 · 渐构段落色标）')).toHaveCount(0)
  await expect(page.getByText('循环时间线（再诊断看得见）')).toHaveCount(0)
  // 切到「循环时间线」Tab 查看恢复事件流（游标位置 + 本地 failure_history）
  await page.getByRole('tab', { name: '循环时间线' }).click()
  await expect(page.getByText('游标位置：子模型 sm1 · Coach 阶段 示范')).toBeVisible()
  await expect(page.getByText('本地 failure_history：1 条（随 step 请求携带）')).toBeVisible()

  // 本地 store 持久化：active session 与 failure_history 增量写回
  const store = await page.evaluate(() => ({
    active: localStorage.getItem('ld_active_session'),
    failure: JSON.parse(localStorage.getItem('ld_failure_history') || '{}'),
  }))
  expect(store.active).toBe('s-resume-1')
  expect(store.failure['s-resume-1']).toEqual(['lower_lost'])
})

test('链路4：AI 诊学助手全链路结果→开始学习→知识渐构（仅 fully_valid 可点）', async ({ page }) => {
  const startBodies: any[] = []
  const sseBodyOf = (result: any) =>
    [
      {
        type: 'routing_decision',
        label: 'full_pipeline',
        display: '学诊全链路',
        confidence: 0.92,
        reason: '想学求导法则，走拆靶图→配材料→语义评审全链路',
        execution_mode: 'pipeline',
      },
      {
        type: 'pipeline_plan',
        title: '学诊全链路',
        intro: '已为您规划「拆靶图 → 配材料 → 语义评审」全链路，正在执行。',
        steps: [
          { step: 1, label: '拆靶图', desc: 'Architect' },
          { step: 2, label: '配材料', desc: 'MaterialSmith' },
          { step: 3, label: '语义评审', desc: 'Critic' },
        ],
      },
      { type: 'progress', stage: 'architect', label: '拆解靶图' },
      { type: 'result', result },
      { type: 'done' },
    ]
      .map((e) => `data: ${JSON.stringify(e)}\n\n`)
      .join('')
  const startedSession = baseSession({
    session_id: 's-from-chat',
    knowledge: '求导法则',
    stage: 'evaluate',
    graph: MOCK_GRAPH,
    materials: [],
  })
  const startedPayload = {
    session: startedSession,
    current_stage: null,
    stage: 'evaluate',
    stage_label: '评估学况',
    current_submodel_id: 'sm1',
    round: 1,
  }
  await page.route('**/api/v1/**', async (route) => {
    if (await handlePreflight(route)) return
    const req = route.request()
    const path = new URL(req.url()).pathname
    const method = req.method()
    if (path === '/api/v1/auth/login' && method === 'POST') return mockLogin(route)
    if (path === '/api/v1/learning/sessions' && method === 'GET') {
      return fulfillJson(route, { items: [], count: 0 })
    }
    if (path === '/api/v1/chat/stream' && method === 'POST') {
      const body = req.postDataJSON() || {}
      const invalid = String(body.message || '').includes('半成品')
      const result = invalid
        ? {
            knowledge: '半成品',
            fully_valid: false,
            target_graph_id: 'g-invalid-1',
            target_graph_status: 'degraded',
            materials: [{ material_id: 'm0', submodel_id: 'sm1', type: 'upper' }],
            slot_count: 1,
            degraded_count: 1,
            critic: { passed: false },
            run_id: 'run-0',
          }
        : {
            knowledge: '求导法则',
            fully_valid: true,
            target_graph_id: 'g-valid-1',
            target_graph_status: 'ok',
            materials: [
              { material_id: 'm1', submodel_id: 'sm1', type: 'upper', title: '导数定义', content: '导数是瞬时变化率' },
            ],
            slot_count: 1,
            degraded_count: 0,
            critic: { passed: true },
            run_id: 'run-1',
          }
      return route.fulfill({
        status: 200,
        headers: { ...CORS, 'content-type': 'text/event-stream; charset=utf-8' },
        body: sseBodyOf(result),
      })
    }
    if (path === '/api/v1/learning/sessions/start' && method === 'POST') {
      startBodies.push(req.postDataJSON() || {})
      return fulfillJson(route, { ...startedPayload, resumed: false, learner_id: 'e2e-user' })
    }
    if (path === '/api/v1/learning/sessions/s-from-chat' && method === 'GET') {
      return fulfillJson(route, startedPayload)
    }
    return fulfillJson(route, { detail: `unmocked ${method} ${path}` }, 404)
  })

  await login(page)
  await page.getByRole('button', { name: '开新对话' }).click()
  await page.waitForURL('**/chat')
  const input = page.getByPlaceholder(/例如：我想学/)
  const send = page.getByRole('button', { name: '发送' })

  // 1) fully_valid=false：按钮可见但禁用（不高亮可点）
  await input.fill('来一份半成品')
  await send.click()
  await expect(page.locator('.result-actions')).toHaveCount(1)
  const invalidBtn = page.getByRole('button', { name: '开始学习' })
  await expect(invalidBtn).toBeVisible()
  await expect(invalidBtn).toBeDisabled()
  await expect(page.getByText(/仅 fully_valid=true 时可开始学习/)).toBeVisible()
  await expect(page.getByText('target_graph_id: g-invalid-1')).toBeVisible()

  // 2) 新会话拿到 fully_valid=true：发送 + 点击「开始学习」两击内进入知识渐构
  await page.getByRole('button', { name: '新会话' }).click()
  await input.fill('我想学求导法则')
  await send.click()
  await expect(page.locator('.result-actions')).toHaveCount(1)
  await expect(page.getByText('fully_valid=true', { exact: true })).toBeVisible()
  const validBtn = page.getByRole('button', { name: '开始学习' })
  await expect(validBtn).toBeEnabled()
  await validBtn.click()
  await page.waitForURL('**/learning?session=s-from-chat')
  await expect(page.getByRole('heading', { name: '知识渐构' })).toBeVisible()
  await expect(page).toHaveTitle('知识渐构 · 学诊 LearningDiagnoser')
  await expect(page.getByText('当前步骤：评估学况')).toBeVisible()
  await expect(page.locator('.learning-top-bar')).toContainText('求导法则')

  expect(startBodies).toHaveLength(1)
  expect(startBodies[0].target_graph_id).toBe('g-valid-1')
  expect(startBodies[0].knowledge).toBe('求导法则')
  const active = await page.evaluate(() => localStorage.getItem('ld_active_session'))
  expect(active).toBe('s-from-chat')
})
