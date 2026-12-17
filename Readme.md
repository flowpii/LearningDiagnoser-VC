基于Vibe-Coding的多智能体学习项目：学诊 LearningDiagnoser
# 学诊 LearningDiagnoser —— AI 学诊助手设计方案（v2.0）

> **设计依据**：《学习观：从感觉懂了到真正学会》第 34 章「渐构靶图」。
> **定位**：《学习观》把「学习方法」界定为一种分析诊断法——「渐构理论」不是一套固定仪式，而是一种「学习诊断学」；本文按这一学习诊断观，把第 34 章的五步循环、渐构靶图与专业概念，落成一套可运行、可验证、可迭代的 AI 学诊助手系统。
> **基线**：重建后的工程（`backend/` + `frontend/`），`pytest` 共 306 条（离线用例全部通过，含本地确定性引擎 / 对话入口 / docx·epub 解析新增用例；DB 相关用例在 `APP_ENV=test` 下使用 NullPool 消除跨事件循环复用），`npm run build`（含 `vue-tsc --noEmit`）通过，Playwright E2E 6 条全绿（原 4 条 + 新增对话式链路 2 条）；阶段 I 的命名收敛、学诊工作台三卡、知识渐构三区布局与「AI 诊学助手 → 知识渐构」通路已同步；功能 1「材料接入 → 对话确定待学知识 → 生成学习材料 → 对话式五步循环」已落成（Scout + chat_flow + 对话工作台重做 + 学观主题）。
> **术语约定**：正文概念定义严格采用《学习观》原词；系统里不可省略的英文枚举、字段名与接口名单独以行内代码标出，不替代原书术语。
> **与旧稿关系**：`docs/AI学诊助手设计方案.md` 为 M0 阶段的契约稿（历史归档）；本文按重建后的系统重写，架构与现状以本文与根 `Readme` 为准。

---

## 1. 设计依据：学习诊断观与五步循环

### 1.1 学习是诊断，不是仪式

《学习观》第 34 章开宗明义：分析诊断法是「分析学习者当前最需要的学习材料，让其以正确的方式使用这些材料，然后根据验证反馈，重新分析学习者当前最需要的学习材料，如此循环」。AI 学诊助手因此不做「统一话术的讲解员」，而做三件事：

1. 用**渐构靶图**把待学知识表达为可操作的模型结构；
2. 依据学习者状态选择**当时最需要的材料**（而不是把所有材料一股脑推给学习者）；
3. 用**验证反馈**驱动复诊，回到「评估学况」重新进入循环，直至泛化能力达标。

### 1.2 第 34 章五步循环

《学习观》第 34 章给出的继承学习基本流程是一个五步循环：

```
描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型
                ↑                              │
                └──────── 验证反馈 ────────────┘
```

- **第一次**从「描述知识」开始；**第二次及更多次**通常从「评估学况」开始；但若涉及知识的拆分，仍从「描述知识」开始。
- 该循环流程以**模型**为单位进行（不是以「章节」或「一篇文章」为单位）。
- 拿到任务先区分**知识**与**信息**：信息走记忆流程；只有继承既有知识才适用本流程。
- **记忆**与**学习**相对：记忆的对象是信息，学习是指建构具有泛化能力的模型的行为；记忆所验证的是重现已见情况的能力，学习所验证的是泛化未见情况的能力。

### 1.3 核心概念（严格按《学习观》定义）

| 概念 | 《学习观》定义要点 | 系统承载 |
| :-- | :-- | :-- |
| 知识 / 信息 | 学习针对知识（可建构可泛化模型）；信息只需记忆 | 统一入口意图路由 + 靶图拆解边界 |
| 记忆 / 学习 | 记忆是保存信息；学习是建构具有泛化能力的模型（塑造预测未见情况的能力） | 验证环节区分 `memory` / `learn` 题 |
| 判别模型 | 将现象归入某概念（正概念/负概念）的模型；有固定格式 | 子模型 `model_type=discriminative` |
| 联结模型 | 描述输入概念到输出概念映射规律的模型 | 子模型 `model_type=associative` |
| 输入概念 / 输出概念 | 联结模型两端的两个概念（变量维度） | 子模型 `role=input_concept / output_concept` |
| 输入内涵 / 输出内涵 | 反映概念共有属性的表述；学习真实成果是脑中的模型，表述只是提示 | `input_space` / `output_space` 及判别信号 |
| 映射规律 | 输入空间到输出空间的关系（从输入常量到输出常量的共有关系） | `relation_type`、`properties`、`upper` 材料 |
| 具体推测 | 从输入常量到输出常量的推测过程，例子/现象即输入常量 | `lower`/`positive`/`negative`/`contrast` 等下层材料与 `causal` |
| 上层 / 下层 | 知识是下上双层结构：上层为抽象规律与概念关系，下层为具体现象与对象关系 | `upper`（上层材料/上料）vs `lower`（下层材料/下料） |
| 上层材料（上料）/ 下层材料（下料） | 上层材料展现输入空间到输出空间的映射规律；下层材料展现输入常量到输出常量的对应关系 | 材料类型 `upper` / `lower` |
| 正例 / 负例 | 判别例述按输出是正概念 A 还是负概念非 A 分为正例/负例；正负例最好结合使用 | 材料类型 `positive` / `negative` |
| 对比例组 | 同时给出两个特定例子 P 和 N：P 是 A 的正例且是 B 的负例，N 是 B 的正例且是 A 的负例 | 材料类型 `contrast`（`align.lower_refs` 必须恰含两个例子） |
| 因素材料 | 交代输入变量、输出变量和中介变量是什么的联结材料 | 材料类型 `factor`（变量须落在 `mediators` 内） |
| 关系材料 | 交代输出变量如何随输入变量改变而改变的联结材料 | 材料类型 `relation`（关系类型与方向须与靶图一致） |
| 性质材料 | 交代特定类别具有什么性质的材料（本质上是联结材料） | 材料类型 `property` |
| 验证材料 | 用于检验泛化到未见情况能力的材料，必须是学习材料之外的未见情况 | 材料类型 `verify` |
| 知识坍缩 | 下上双层结构坍缩成一层；分为下层丢失、上层丢失、下上错配 | 诊断 `collapse` 维度 + 复诊失败类型 |
| 记言待学 | 混淆记忆目标与学习目标，把语言材料当作记忆材料 | 诊断 `learning_misconception` + 复诊 `rote_memory` |
| 自下学习 / 自上学习 | 先下层后上层 vs 先上层后下层；对应例规编排 / 规例编排两种下上结合顺序 | Coach 的 `bottom_up` / `top_down` |
| 下上对齐 | 上层材料中每个概念（变量）在下层材料中都有对应现象（常量） | Critic 的 `alignment` 维度、MaterialSmith 校验 |
| 旧义重组、词络约束、表述转换、抽编寻归、下上对齐 | 教材列举的一般性学习材料使用方式 | Coach 阶段引导语与评审维度 |
| 泛化程度 / 泛化能力 | 学习者对待学知识所建模型的泛化程度；验证目标是泛化能力达标 | Examiner 的 `generalization_level` |
| 未见情况 | 学习材料之外的新情况；靶图下层里只有被遗忘的情况才可再作验证材料 | Examiner 出题约束 + M8 去重校验 |

### 1.4 第 34 章 → 系统组件落点

| 第 34 章环节 | 第 34 章要求 | 系统落点 |
| :-- | :-- | :-- |
| 描述知识 | 把待学知识用判别模型和联结模型表示；实用知识可拆为输入概念判别模型、输出概念判别模型、输入→输出联结模型 | Architect Agent → 渐构靶图 `TargetGraph` |
| 评估学况 | 根据知识结构与验证反馈评估状态；首次接触按历史信息推测；无历史信息用一般新手普遍状态作先验；七项诊断；有验证反馈后结合反馈再推测 | Intake（学情采集）+ Diagnostician（七项诊断） |
| 制定材料 | 按状态分析当前最适合的材料；材料对治；按模型分门别类组织材料；可用 AI 生成 | MaterialSmith（槽位生成）+ Critic（六维评审） |
| 继承模型 | 正确使用材料在脑中重建知识；围绕可泛化模型；按模型组织；自下/自上编排 | Coach（五阶段状态机会话） |
| 验证模型 | 记忆所验证的是重现已见情况的能力，学习所验证的是泛化未见情况的能力；学习的验证材料必须是学习材料之外的未见情况；验证是否知识坍缩；掌握情况靠验证材料评估 | Examiner（出题 + 判分 + 泛化度分级） |
| 复诊回环 | 获得验证反馈后回到「评估学况」重新循环直至泛化能力达标 | Replanner（失败类型归类 + 条件回环决策） |
| 渐构靶图工具 | 记录学习状态、提示下一步；要素/结构/横纵扩展/使用方式 | 靶图 JSON 契约、前端靶图/结果展示、Coach 阶段卡片 |

### 1.5 功能 1：从输入材料到待学知识，再到学习材料（对话式）

《学习观》第 34 章「描述知识」：如果学习者不清楚要学习哪些知识，只是拿到一份学习材料，就要先阅读材料，分析其中所包含的所有待学知识。系统把这一步落成 AI 诊学助手的对话式入口：

```
上传 md/pdf/txt 或粘贴教材/书籍文本
        ↓ Scout：知识 / 信息判别 + 判别模型 / 联结模型预判
候选待学知识卡片（勾选 / 对话微调：只学第 1、3 个、再加上 xxx、取消）
        ↓ 确认：进入五步循环（以模型为单位）
描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型 → 复诊回环
        ↓ 仍留在同一对话里，以卡片推进；也可一键在「知识渐构」打开完整画布
```

- **材料接入**：`md / pdf / txt / docx / epub` 上传与粘贴文本统一解析为 `{title, kind, chars, sections, text, preview, warnings}`（超长材料截取前 30000 字并提示）；PDF 用 PyMuPDF 提取文本（扫描件给出提示）；Word 读取 `word/document.xml` 段落；EPUB 按 `container.xml → OPF spine` 还原章节顺序。
- **知识 / 信息判别**：Scout 按《学习观》区分「知识」（可建构可泛化模型）与「信息」（走记忆流程），对知识预判 `concept_only`（判别模型）/ `relation_with_context`（判别 + 联结），并附原文摘句与理由；提示词硬约束候选必须贴合材料原文术语（保留原文限定语，禁止截断/改名/泛化/外推），规范化层再做零 Token 的原文术语锚定校验（如把「一元一次方程」截成「次方程」会被剔除并提示）；模型不可用或为空时用启发式规则兜底，不阻断对话。
- **对话确认**：候选卡片默认只勾选「知识」项；用户可勾选后点「确认并生成学习材料」，也可直接回复「只学第 1、3 个」「学求导法则并开始」「不要历史背景」「再加上 xxx」「取消」，规则优先（零 Token）再交结构化 LLM 理解；也可在对话中直接说「我想学 X」从统一入口启动完整链路。
- **逐个模型推进**：确认后按队列逐个待学知识调用同一套 `learning_loop` 状态机与既有 Agent（Architect / MaterialSmith / Critic / Diagnostician / Intake / Coach / Examiner / Replanner），对话内按边界停住等用户参与（继承模型每段推进、验证题作答），复诊失败自动回到评估学况 / 描述知识重新循环；学习会话同时写入 `learning_sessions`，可在「知识渐构 / 工作台 / 知识档案」断点续学。验证通过/判分的未见情境案例会累加到靶图下层与子模型掌握度，复诊时学况提示（对治规则）贯通诊断 → 复诊 → MaterialSmith 追加对治槽位并标注「复诊重制」。
- **本地确定性模式（`LLM_MODE=auto/local` 或占位 Key）**：不访问任何外部大模型，Scout / Architect / MaterialSmith / Critic / Diagnostician / Examiner / Replanner / 意图路由 / Intake / 记忆摘要 / 对话选择均有本地规则实现；显式注入 llm 时仍优先走大模型，离线演示与自动化测试可完整走通五步循环。
- **前端呈现**：AI 诊学助手重做为双栏对话工作台——左栏消息流按阶段弹出卡片（待学知识确认、渐构靶图上下层与「输入内涵/输出内涵/映射规律」三表述初稿、七项诊断与学习画像来源、渐构段落色标材料包与学况提示、Coach 五阶段、未见验证题 / 判分与「已累加未见案例」、复诊失败归类），右栏常驻「学习链路」侧栏（五步 stepper、材料摘要与章节、待学知识队列与已完成泛化程度、渐构段落色标图例）；靶图画布以虚线框区分「输入外延 / 输出陪域」，并展示已累加的未见案例；回复框分「对话 / 导入材料」双模式（拖拽上传、粘贴文本）。

---

## 2. 系统总览

### 2.1 分层架构

```
┌──────────────────────────────────────────────────────────────┐
│ 前端（Vue 3 + Vite 5 + Element Plus + Pinia + Router + Axios）│
│ /login /dashboard /chat /learning /knowledge /pipeline(调试) │
└───────────────┬──────────────────────────┬───────────────────┘
                │ /api 代理（vite :3000）   │ SSE 直连（:8000）
┌───────────────▼──────────────────────────▼───────────────────┐
│ FastAPI（backend/main.py，/api/v1 + /mcp/* + /health）        │
│  auth  │  unified_chat（统一入口 SSE） │ pipeline │ learning  │
└───────────────┬──────────────────────────────────────────────┘
                │ 编排 / 依赖注入 / JWT / 限流外的重试兜底
┌───────────────▼──────────────────────────────────────────────┐
│ 核心层 backend/core                                          │
│  knowledge（知识点清洗）· llm_factory（模型路由）             │
│  retry（三层兜底）· orchestrator（全链路编排）· memory（多轮） │
│  observability（Langfuse，默认 Noop）· security · logger     │
└───────────────┬──────────────────────────────────────────────┘
                │ LangGraph StateGraph（一 Agent 一图）
┌───────────────▼──────────────────────────────────────────────┐
│ Agent 层 backend/agents                                      │
│ 描述知识：architect                                           │
│ 评估学况：intake → diagnostician                              │
│ 制定材料：material_smith（fan-out）→ critic（六维评审）      │
│ 继承模型：coach（纯状态机 + SSE）                             │
│ 验证/复诊：examiner → replanner                               │
│ 对话记忆：chat_memory（Checkpointer 摘要）                    │
└───────────────┬──────────────────────────────────────────────┘
                │ 纯函数契约（零 Token、无 IO）
┌───────────────▼──────────────────────────────────────────────┐
│ 规则层 backend/rules                                         │
│ 靶图校验 R0–R7 · 材料校验 M1–M8 · Problem Issue 统一结构      │
└───────────────┬──────────────────────────────────────────────┘
                │
┌───────────────▼──────────────────────────────────────────────┐
│ 数据与基础设施                                                │
│ PostgreSQL（users/target_graphs/material_sets/pipeline_runs/ │
│ chat_sessions/chat_messages/learner_knowledge/                │
│ learning_sessions）· MCP（graph_search / rule_check）          │
│ Milvus（compose 预置，向量召回尚未接入）· Langfuse（可选）     │
└──────────────────────────────────────────────────────────────┘
```

### 2.2 技术栈

| 层 | 选型 | 说明 |
| :-- | :-- | :-- |
| 语言/运行时 | Python 3.11 | 后端异步实现 |
| Web 框架 | FastAPI 0.117 + uvicorn + sse-starlette | REST + SSE |
| Agent 编排 | LangGraph 1.0.9 + LangChain 1.2.10 | 一 Agent 一 StateGraph，模块级编译复用 |
| 大模型 | DeepSeek（OpenAI 兼容 `deepseek-chat`） | 统一由 `llm_factory` 按 Agent 路由；`trust_env=False` |
| 结构化输出 | Pydantic v2 + `with_structured_output(method="function_calling")` | 全部 Agent 输出可校验、可注入 Fake LLM |
| 数据库 | PostgreSQL（asyncpg + SQLAlchemy 2 异步）+ Docker | 宿主端口 5433，幂等自动迁移 12 条 |
| 工具协议 | MCP 1.26（FastMCP） | 两个 Server 挂到主进程 `/mcp/graphs/mcp`、`/mcp/rules/mcp` |
| 可观测性 | Langfuse 5.3（OTEL 风格） | 配置开关驱动；未启用全部 Noop |
| 前端 | Vue 3.5 + Vite 5 + Element Plus 2.8 + Pinia 2.2 + Router 4.4 + Axios 1.7 | 复用课件 09 章架构并学诊化 |
| 测试 | pytest 8 + pytest-asyncio + Playwright（`vue-tsc` 类型门禁） | pytest 292 条（Fake LLM 离线）；Playwright E2E 6 passed（LLM 重接口 route 拦截） |

### 2.3 目录地图（重建后）

```
backend/
  main.py  config.py  dependencies.py
  api/router.py  api/v1/{auth,unified_chat,chat_flow_api,pipeline,learning}.py
  core/{knowledge,llm_factory,retry,orchestrator,memory,observability,learning_loop,chat_flow,material_parser,security,logger,exceptions}.py
  agents/{architect,material_smith,critic,intake,diagnostician,coach,examiner,replanner,scout,chat_memory}/
  rules/{issue,material,target_graph_rules,material_rules}.py
  db/{migrations,pipeline_store,chat_store,learning_store,seed}.py
  mcp/{graph_search_server,rule_check_server,client}.py
frontend/  # 见第 6.2 节
scripts/{init_db.sql,seed_data.py,verify_frontend.py}
tests/    # 37 个测试文件，覆盖规则/Agent/编排/SSE/MCP/可观测/阶段 H 整改/前端联调/材料解析与对话式链路
```

---

## 3. Agent 名册

系统共 8 个业务 Agent（与设计名册一一对应），另有统一入口意图路由与对话记忆两个支撑组件：

| Agent | 第 34 章环节 | 职责 | 输入 → 输出 | 图/机制 | 兜底 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| **Intake 学情采集** | 评估学况（历史信息） | 从对话采集已学知识、自下/自上偏好、既有正负迁移、学习目标 | 对话 + 既有画像 → `LearnerProfile` | 两节点图 extract → merge（结构化输出） | LLM 失败回落一般新手先验画像 |
| **Architect 靶图拆解** | 描述知识 | 把待学知识拆成输入概念判别模型、输出概念判别模型、联结模型，并标注依赖顺序（预留 `four_dim` 字段） | 待学知识 → `TargetGraph` | generate → validate → repair / degrade | 修复 ≤2 轮 → 降级 → 失败标记 |
| **Diagnostician 学况诊断** | 评估学况（七项诊断） | 按第 34 章七项诊断给出状态判断、适配方向与材料提示 | 靶图 + 画像 +（可选）验证反馈 → `Diagnosis` | diagnose → advise | 七项全部回落先验并走同一 advise |
| **MaterialSmith 材料制定** | 制定材料 | 九类材料槽位、下上对齐、按模型分开组织 | 靶图 → `MaterialSet[]` | plan → 并行 generate_explain → generate_verify → validate | 单槽位重写 ≤2 次仍不合法 → 模板兜底（`degraded_count`） |
| **Critic 材料质检** | 制定材料（自检） | 六维评审（下上对齐/因果/对比例组/抽象层级/反记言/测未见） | 靶图 + 材料集 → 六维评分 + 打回意见 | score → judge | 评审不可用一律不通过（宁可不交付，不可误放行） |
| **Coach 学习执行** | 继承模型 | 按模型编排五阶段会话：定向 → 示范 → 练习 → 变式 → 反馈 | 材料集（+方向/诊断）→ 阶段化会话 | 纯状态机 organize → schedule → step/advance + `CoachSession` | 不调用 LLM；方向缺省取诊断建议或 `bottom_up` |
| **Examiner 验证** | 验证模型 | 未见情境题、区分记忆与学习（重现已见 vs 泛化未见）、规则判分 + LLM 评分、泛化度分级 | 靶图 +（材料/答案）→ `VerificationReport` | generate → grade → summarize | 出题失败返回未验证 `pending` 报告（不把未验证当学会） |
| **Replanner 复诊** | 验证后回到评估学况 | 失败类型归类（记言待学/下层丢失/上层丢失/下上错配/判联错配/编码繁重）→ 改材料或重拆靶图 | 验证报告 +（诊断/失败历史）→ `ReplanAction` | classify → decide | LLM 失败按规则归类（默认记言待学）后走同一 decide |
| 意图路由（支撑） | 统一入口 | 先判断知识/信息，再判断用户需求走 full_pipeline / build_graph / extract_knowledge / materials / review / info / clarify；社交/元场景前置拦截零 Token | 用户消息 + 会话历史 → 路由决策 | 规则前置拦截 + 结构化 LLM | 异常一律降级 `full_pipeline` |
| 对话记忆（支撑） | 多轮上下文 | 会话摘要、轮次、最近意图；Checkpointer + 数据库消息 | 每轮对话 → 摘要/历史 | `chat_memory` 图 + `chat_store` | 记忆失败不阻断 SSE 流 |
| **Scout 材料分析**（支撑） | 描述知识（前置） | 阅读输入材料（md/pdf/txt/粘贴），区分知识/信息并预判判别模型/联结模型，候选须贴合原文术语，给出原文摘句 | 学习材料 → 待学知识候选（`kind ∈ {knowledge, information}`、`model_hint`、`reason`、`evidence`） | 结构化 LLM + 原文术语锚定校验（零 Token）+ 启发式兜底 | LLM 失败/为空回落标题定义句启发式；剔除非独立术语片段（如「次方程」）并写入 warnings |
| **对话式学习链路**（支撑） | 五步循环对话编排 | 维护会话 `flow_state`（材料 / 候选 / 勾选 / 知识队列），解析自然语言选择（确认/只学第 N 个/再加上/取消），按边界推进 `learning_loop` 并落库 | 材料/动作 → SSE 事件流（节点卡片 + 会话快照） | `chat_flow` 纯逻辑 + `chat_flow_api` 编排 + `chat_sessions.flow_state` | 持久化失败不阻断流；边界模型未就绪时提示重试 |

> 注：Agent 名册中的失败类型「记言待学」在代码枚举键为 `rote_memory`，展示文案统一采用《学习观》原词「记言待学」。

---

## 4. 契约与规则

### 4.1 渐构靶图 `TargetGraph`

对应《学习观》第 34 章「靶图要素 / 靶图结构」：上层是概念与概念间关系（输入概念、输出概念、输入内涵表述、输出内涵表述、映射规律表述），下层是对象与对象间关系（输入常量、输出常量、具体推测）。系统以 JSON 契约承载，逻辑结构对应关系如下：

| 靶图要素（《学习观》） | 系统字段/结构 |
| :-- | :-- |
| 待学知识 | 根字段 `knowledge`（入口清洗后写入） |
| 待学知识的模型类型 | `knowledge_class`：`concept_only`（仅有判别模型）/ `relation_with_context`（判别 + 联结及两端语境） |
| 输入概念名 / 输出概念名 | 子模型 `output_space.concept`、`name`、`role`（`input_concept` / `output_concept` / `relation`） |
| 输入内涵的表述 / 输出内涵的表述 | `input_space.signal`（判别信号）、`input_space.notes`、`output_space.concept` / `negative` |
| 映射规律的表述 | 联结子模型的 `relation_type`、`properties`、`upper` 材料；`relation_type` 枚举取自《学习观》关系类型：`constant`（常量映射）、`positive`（正相关）、`negative`（负相关）、`linear`（线性）、`nonlinear`（非线性）、`proportional`（正比）、`inverse`（反比） |
| 具体推测（输入常量 → 输出常量） | 下层材料（`lower` / `positive` / `negative` / `contrast`）及 `causal.cause/effect`、`align` |
| 横向扩展（输入 → 中介变量 → 输出） | 子模型 `mediators` 与 `factor` 因素材料 `variables`（须落在 `mediators` 内） |
| 纵向扩展（下层/中层/上层） | 通过拆分为多个子模型 + `deps` 依赖边表达；`deps.kind ∈ {required, soft}` |
| 概念对比（对比例组） | 判别子模型 `contrast_set` 与 `contrast` 材料 `align.lower_refs`（恰含两个例子） |
| 掌握状态记录 | 子模型 `mastery`（可选，学习状态记录） |
| 靶图版本/状态 | `status ∈ {draft, confirmed, retired}`；每次落库 version |

`TargetGraph` 顶层结构示例：

```json
{
  "knowledge_class": "relation_with_context",
  "submodels": [
    {
      "id": "sm1", "role": "input_concept", "name": "输入条件",
      "model_type": "discriminative",
      "input_space": {"signal": ["判别信号"], "notes": "输入内涵简述"},
      "output_space": {"concept": "正概念", "negative": ["负概念"]},
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["负概念"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": {"level": 0, "evidence": []}
    }
  ],
  "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
  "entry": ["sm1"], "exit": ["sm3"],
  "four_dim": null,
  "status": "draft"
}
```

> `knowledge_class`、`role`、`model_type` 等为工程契约枚举名；其在学习观中的实质分别是：概念判别模型 / 联结模型、输入概念 / 输出概念 / 联结模型位置等。`four_dim` 为四维框架预留字段，不参与 R0–R7 校验。

### 4.2 材料契约 `Material`（九类材料枚举）

| `type` | 《学习观》术语 | 定义要点 | 生成/校验约束 |
| :-- | :-- | :-- | :-- |
| `upper` | 上层材料（上料） | 展现输入空间到输出空间的映射规律 | 必须交待 `causal`（原因/结果） |
| `lower` | 下层材料（下料） | 展现从输入常量到输出常量的对应关系；例子失效时可降低抽象层级 | 必须交待 `causal` |
| `positive` | 正例 | 输出为正概念 A 的判别例述 | 内容须原词点出 `output_space.concept`；须 `causal`；每个判别子模型 ≥3 条 |
| `negative` | 负例 | 输出为负概念非 A 的判别例述；写成「现象 b 不是概念 A」 | 须含「不是/不属于」并引用靶图负概念；须 `causal`；每个判别子模型 ≥2 条 |
| `contrast` | 对比例组 | 两个特定例子 P 与 N 同时形成概念 A/B 边界对照 | `align.lower_refs` 必须恰含两个例子；须 `causal` |
| `factor` | 因素材料 | 交代输入变量、输出变量、中介变量 | `variables` 必须落在子模型 `mediators` 内 |
| `relation` | 关系材料 | 交代输出如何随输入改变 | `relation_type` 与靶图子模型一致；内容须写方向/类型关键词 |
| `property` | 性质材料 | 交代特定类别具有的性质（本质为联结材料） | 随联结子模型槽位生成 |
| `verify` | 验证材料 | 检验泛化未见情况能力的题；必须是学习材料之外的未见情况 | 不得与已有解释类材料高度重复（M8）；在制定材料阶段就设计好（带 `expected_answer / reasoning / kind`），Examiner 优先承接 |

`Material` 字段：`material_id / submodel_id / type / title / content / align / causal / variables / relation_type / expected_answer / reasoning / kind / source(generated|template) / warnings`；元数据（id、所属子模型、类型）由代码强制写入，模型只负责内容。

### 4.3 规则闸（零 Token 纯函数）

#### 靶图校验 R0–R7

| 规则 | 校验内容 |
| :-- | :-- |
| R0 | `knowledge_class` 必须为 `concept_only` 或 `relation_with_context` |
| R1 | 拓扑：id 唯一、`role`/`model_type` 合法（`relation` 必须为联结模型、概念必须为判别模型）；依赖端点存在、`kind ∈ {required, soft}`；`concept_only` 不得含联结模型、`deps` 必须为空、`entry/exit` 等于全部判别模型 id；`relation_with_context` 的联结模型必须同时被输入概念与输出概念指向，`entry/exit` 入度/出度为 0 |
| R2 | 判别模型必须给 `output_space.negative`，且负概念不得与正概念同名 |
| R3 | 联结模型必须给合法 `relation_type`（七种关系类型之一） |
| R4 | 联结模型必须显式给出 `mediators`（可为空数组）；因素材料变量须落在 `mediators` 内（跨材料检查） |
| R5 | 判别模型 `contrast_set`：`concept_only` 必须给出；否则为空时须在 notes/input_space.notes 写明理由 |
| R6 | 子模型数量 1–7、`deps` 无环 |
| R7 | `materials_required` 数组合法、必须含 `verify`；判别模型须含 `upper/positive/negative/verify`，联结模型须含 `upper/factor/relation/verify` |

#### 材料校验 M1–M8

| 规则 | 校验内容 |
| :-- | :-- |
| M1 | 每个子模型必备材料类型不得缺失（按 `materials_required` 展开） |
| M2 | 判别子模型数量下限：`positive ≥ 3`、`negative ≥ 2` |
| M2b / M3 | 正例须点明所属概念；负例须写成否定句式且引用靶图负概念 |
| M4 | 对比例组恰含两个特定例子（`align.lower_refs`） |
| M5 | `positive/negative/contrast/lower/relation` 必须交代 `causal.cause` 与 `causal.effect`（"例子应交代因果"） |
| M6 | 因素材料变量须属于子模型 `mediators`（代码经 `check_factor_binding` 实现，Issue 规则号记作 R4） |
| M7 | 关系材料的关系类型与方向须与靶图一致 |
| M8 | 验证材料不得与正例/负例/对比例组/上下料/关系材料高度相似（bigram Jaccard ≥ 0.8 判重） |

#### 语义评审六维 C1–C6（Critic）

| 维度键 | 规则号 | 评审要点 |
| :-- | :-- | :-- |
| `alignment` | C1 | 下上对齐：材料与靶图的学习路径方向一致，上料概念在下层有对应现象 |
| `causal` | C2 | 因果交代：材料是否交代 cause 与 effect |
| `contrast` | C3 | 对比例组是否两个特定例子 |
| `abstraction` | C4 | 抽象层级匹配：不过度抽象也不过度贴地 |
| `anti_rote` | C5 | 是否诱导记言待学（死记硬背而非判别） |
| `verify_unseen` | C6 | 验证是否测未见情况 |

六维各打 1–5 分，阈值 3.0：任一维度低分或缺失即产生 C1–C6 Issue，`passed` 为全部达标。

#### `fully_valid` 四条件（orchestrator）

```
fully_valid = 靶图 status == "ok"
             且 无 material_issues
             且 degraded_count == 0
             且 critic.passed
```

不满足时链路状态为 `degraded`（不粉饰、不误判为可交付）。

---

## 5. 五步循环的工程实现

### 5.1 描述知识：Architect

- **LangGraph 图**：`generate → validate →` 条件路由：`ok → END`、`repair → validate`、`degrade → END`。`attempt` 计数，修复额度 `max_repair` 默认 2（1 次生成 + 2 次带 Issue 重写），耗尽进入降级。
- **知识点清洗**（`backend/core/knowledge.py::extract_knowledge`）：进入 pipeline / Architect 前去掉口语请求前缀（「我想学/帮我学/怎么学/请问」等）、首尾标点与引号，抽取待学知识本体；清洗为空回退原句。修复「knowledge=我想学求导法则」污染靶图与落库的问题。
- **concept_only 一致性确定性纠偏**（`normalize_concept_only_graph`）：LLM 判为 `concept_only` 却带 `deps`/联结模型或错误 `entry/exit` 时，在校验前过滤非判别模型子模型、清空 `deps`、把 `entry/exit` 置为全部判别模型 id；无判别模型时原样交规则闸报错。prompt 第 4 条硬约束同步强调「多规则带依赖应判 `relation_with_context`」。
- **降级**：`concept_only` 降为单判别模型最小靶图；`relation_with_context` 降为「输入判别 + 输出判别 + 联结模型」三件套。降级后重跑 R0–R7 并**覆盖 issues**（`rule_issues` 反映降级后的真实问题，降级前摘要保留在 `warnings`），避免过期 Issue 落库误导。
- **三层兜底**：`@with_retry(agent_type="architect")` → 自动重试（最多 2 次，间隔 1s/3s，单次 30s 超时）→ `AgentFallbackHandler._architect_fallback`（返回 `graph=None,status=failed`）。
- **输出**：`{graph, status(ok|degraded|failed), issues, warnings, attempt}`；`/chat/stream` 与 `/pipeline/run` 共享 `iter_pipeline` 的 `progress/result` 事件。

### 5.2 评估学况：Intake + Diagnostician

#### Intake 学情采集

- 输入：对话（字符串或消息列表）+ 可选既有 `LearnerProfile` + `goal_hint`。
- 图：`extract`（结构化 LLM 抽 `goal / known / preferred_direction / positive_transfer / negative_transfer / notes`）→ `merge`（纯函数合并：goal 抽取 > 既有 > goal_hint；known/transfer 既并与抽取保序去重；`preferred_direction ∈ {bottom_up,top_down,mixed}`，非法回退 `bottom_up`）。
- 兜底：LLM 失败回落 `default_profile`（`source=default_prior`），对应第 34 章「连学习者的知识结构（历史信息）也没有，只能将一般人在学习该知识时的普遍状态作为先验信息来实施推测」。
- 接口：`POST /api/v1/learning/intake`。

#### Diagnostician 学况诊断（七项固定顺序）

| # | 维度键 | 《学习观》七项诊断 | 诊断要点 |
| :-- | :-- | :-- | :-- |
| 1 | `learning_misconception` | 学习误区 | 是否出现记言待学：混淆记忆目标与学习目标 |
| 2 | `learning_preference` | 学习偏好 | 偏好自下学习还是自上学习；偏好哪种下上结合编排顺序 |
| 3 | `collapse` | 坍缩误区 | 是否出现下层丢失、上层丢失、下上错配 |
| 4 | `apt_explanation` | 适配解释 | 用什么概念向学习者解释待学知识最适合 |
| 5 | `prior_knowledge` | 既有知识 | 学习者认知结构对待学知识产生的正迁移/负迁移 |
| 6 | `apt_split` | 适配拆分 | 如何把待学知识拆成对学习者更友好的子知识 |
| 7 | `mastery` | 掌握情况 | 学习者对待学知识所建模型的泛化程度 |

- 图：`diagnose`（LLM 结构化输出七项，规范化：乱序重排、未知维度丢弃、重复取首、`severity ∈ {low,medium,high}` 非法归 low、缺项用 `prior_item` 先验补齐标 `missing=True`）→ `advise`（纯函数）。
- **有验证反馈时**：prompt 拼入 `verification`，要求结合反馈重新推测掌握情况与坍缩维度（第 34 章「有了验证反馈后，要结合验证反馈再次推测」）。
- **无历史画像时**：全部按一般新手先验补齐，`evidence` 写明「先验」。
- **advise 输出**：`recommended_direction = LLM 建议 > 画像偏好 > bottom_up`；`material_hints` 依第 34 章「制定材料」的对治规则从非先验条目提炼：
  - 下层丢失 → 补下层例子与对比例组、降低例子抽象层级；
  - 上层丢失 → 供验证材料并引导接触上层/上层判据；
  - 下上错配 → 核对上料判据与下层例子的对应关系；
  - 概念混淆 / 负迁移 → 增加对比例组、外延对比、特征对比；
  - 记言待学 → 用验证材料测未见情况，明确目标不是记住讲解；
  - 掌握情况中高 → 优先补充验证材料。
- **接口**：`POST /api/v1/learning/diagnose`。

### 5.3 制定材料：MaterialSmith + Critic

**MaterialSmith（槽位并行 fan-out）**

- 图：`plan → generate_explain → generate_verify → validate`。
- `plan_slots`：按「子模型 × `materials_required` × 数量下限」展开槽位（正例 3、负例 2、其余 1），`material_id = mat_{submodel}_{type}_{index}`；学习材料按模型（子模型）分开组织，避免 A 的例子和 B 的例子混在一起。
- 两阶段：先并行生成非 `verify` 的 explain 材料（`asyncio.Semaphore(6)`），再把已有材料摘要交给 `verify` 槽位生成，防止验证题照抄学习材料（学习的验证材料必须是学习材料之外的未见情况）。
- 单槽位：LLM 输出 → 规整元数据 → `validate_material` 单条校验；不合法带 Issue 重写 ≤2 次；仍不合法落 `template_fallback`（`source=template`，计入 `degraded_count`）。
- 整组校验：`validate_materials` 跑 M1–M8；`slot_count` 为槽位总数。

**Critic（六维语义评审）**

- 图：`score`（结构化 LLM，只认固定六键；缺失/bool 按 0 分计并记 `missing`）→ `judge`（逐维比较阈值 3.0，低分/缺失产出 C1–C6 Issue，`passed = not issues`）。
- 评审不可用时一律 `passed=False`（宁可不交付，不可误放行）。

**材料对治（第 34 章「制定材料」）**

| 学习者状态 | 对治方向 | 系统承接 |
| :-- | :-- | :-- |
| 概念混淆 | 增加对比例组、外延对比、特征对比 | `contrast` 槽位 + Critic C3 |
| 上层丢失 | 提供验证材料让其意识目标不是记住例子，同时引导接触上层材料 | `verify` + `upper` + Coach 反馈 |
| 下层缺失 / 例子失效 | 补下层例子、降低例子抽象层级 | `lower`/`positive`/`negative` + 提示词 |
| 已掌握某子知识 | 拆成该子知识加其他子知识，形成正迁移 | 靶图子模型拆分 + Intake 正迁移记录 |

### 5.4 继承模型：Coach（五阶段状态机会话）

《学习观》第 34 章：「继承模型」指正确使用学习材料在脑中重建待学知识；围绕可泛化模型；按模型组织材料；下上维度决定编排顺序（**例规编排** = 先下层后上层，对应 `bottom_up`；**规例编排** = 先上层后下层，对应 `top_down`）。

- **纯状态机（不耗 LLM）**：LangGraph `organize → schedule → step → (advance → step | END)`。
  - `organize`：按 `deps` 做 Kahn 拓扑排序（同层保声明顺序，有环兜底补尾）；材料按 `submodel_id` 分组，孤儿材料丢弃。
  - `schedule`：每个子模型按固定五阶段展开：

| 阶段 | 标签 | 材料/指令要点 |
| :-- | :-- | :-- |
| `orient` | 定向 | 无材料，给方向引导：`bottom_up` 先看例子从例子归纳；`top_down` 先看上层规则再用例子核对 |
| `demonstrate` | 示范 | `bottom_up` 先下料后上料；`top_down` 先上料后下料 |
| `practice` | 练习 | 引用 `verify` 验证材料，先写推测过程再对照 |
| `variant` | 变式 | 优先 `contrast`，否则 `lower`；换情境判断是否误用或只记住原例 |
| `feedback` | 反馈 | 回看 `upper`；合上材料口述输入内涵/输出内涵/映射规律三个表述（判别模型用固定格式） |

- `CoachSession`：基于 plan 的游标分步器（`current/advance/finished/progress/to_dict/from_dict`）。
- 材料分层常量：`UPPER_TYPES={upper,factor,relation,property}`（规则/规类）、`LOWER_TYPES={lower,positive,negative,contrast}`（例子/例类）、`VERIFY_TYPES={verify}`。
- 方向优先级：显式 `direction` > `diagnosis.recommended_direction` > `bottom_up`。
- **接口**：`POST /api/v1/learning/coach/session`（返回 plan + session + current_stage）；`POST /api/v1/learning/coach/session/stream`（SSE：`session → stage×N → done`）。

### 5.5 验证模型：Examiner

《学习观》第 34 章「验证模型」硬性要求：记忆所验证的是重现已见情况的能力，学习所验证的是泛化未见情况的能力；学习的验证材料必须是学习材料之外的未见情况；任何知识都是下上双层结构，要验证是否出现知识坍缩；掌握情况要靠验证材料评估，而非复述三个表述。

- 图：`generate → grade → summarize`。
  - `generate`：结构化 LLM 为每个子模型出一题 `{submodel_id, question, expected_answer, reasoning, kind}`；按靶图子模型顺序整理，每个子模型取第一题，漏项用模板未见情境题补齐；`kind ∈ {learn, memory}`，禁止「复述定义」类记忆题。
  - `grade`：仅在提供答案时判分。先 `rule_grade`（规范化后相同/互相包含 → 1.0，否则按期望答案 bigram 召回率）；`learn` 题若注入 `judge_llm`，用 LLM 评分并限幅 0~1（排除 bool），judge 异常退回规则分并追加提示。
  - `summarize`：通过阈值 0.6 → `passed_submodels / failed_submodels`；均分与 `generalization_level`：
    - 未作答 → `pending`；
    - 只有记忆题（`learn_items == 0`）→ `none`（重现 ≠ 学会，附 `no_learn_item` 标签）；
    - 否则均分 ≥0.85 `high` / ≥0.6 `medium` / ≥0.3 `low` / 否则 `none`；
    - `failure_tags = <sid>:failed`。
- 兜底：LLM 失败返回空 `pending` 报告（不能把未验证当学会）。
- **接口**：`POST /api/v1/learning/verify`。

### 5.6 复诊与回环：Replanner

《学习观》第 34 章：获得验证反馈后，流程回到「评估学况」，重新进入「评估学况 → 制定材料 → 继承模型 → 验证模型」循环，直至所建知识的泛化能力达标。

- 图：`classify`（无失败子模型直接返回，不耗 Token；否则 LLM 为每个失败子模型归类失败类型，未知类型/漏项按规则兜底记言待学）→ `decide`（纯函数）。
- 失败类型（六种）：

| 键 | 术语 | 含义 | 决策倾向 |
| :-- | :-- | :-- | :-- |
| `rote_memory` | 记言待学 | 混淆记忆目标与学习目标，只会复述讲解/背例子 | 改材料 |
| `lower_lost` | 下层丢失 | 缺具体例子/下层材料，遇到具体现象辨认不出 | 改材料 |
| `upper_lost` | 上层丢失 | 只记住例子，不知道例子要说明的上层判据/映射规律 | 改材料 |
| `mismatch_lower_upper` | 下上错配 | 上料判据与其下层例子不对应 | 重拆靶图 |
| `mismatch_judge_relation` | 判联错配 | 联结模型关系类型/方向与两端判别模型或材料对不上 | 重拆靶图 |
| `encoding_burden` | 编码繁重 | 符号/术语/步骤负担压过理解（拆分过细或表述难记） | 重拆靶图 |

- `decide` 条件回环规则：
  1. 无失败：`pending → continue / next_step=examiner`（先完成验证）；否则 `continue / done`（达标保持）。
  2. 失败类型含 `{下上错配, 判联错配, 编码繁重}` 任一 → `rebuild_graph`（`next_step=architect`），即使并列也按错配类重拆。
  3. 主导失败类型在 `failure_history` 末尾连续出现（本次 + 历史 ≥2 次）→ `rebuild_graph`（材料反复不过说明拆错）。
  4. 其余 → `rematerialize`（`next_step=material_smith`），附 `material_hints`。
- 兜底：LLM 失败走 `rule_classify`（默认记言待学）后走同一 `decide`。
- **接口**：`POST /api/v1/learning/replan`。
- **回环编排（阶段 H4）**：服务端新增五步循环状态机 `backend/core/learning_loop.py` 与学习会话接口 `POST /api/v1/learning/sessions/start`、`GET /sessions`、`GET /sessions/{id}`、`POST /sessions/{id}/step`：五步循环以模型（子模型）为单位、第二次起从「评估学况」开始；`replan` 后 `rematerialize` 回到 `evaluate`（诊断步，不回第一屏），`rebuild_graph` 才回到 `describe`；每轮 `验证报告 → 失败类型（原词） → 改方` 追加进 `timeline`，`dominant_failure` 追加进 `failure_history`（不再依赖调用方累积）；会话落库支持断点续学（子模型 + Coach 阶段游标 + 轮次）。

---

## 6. 统一入口、接口与前端

### 6.1 统一入口（`/api/v1/chat/stream`，SSE）

#### 6.1.1 对话式学习链路（功能 1，优先于 LLM 路由）

请求体 `{session_id, message, action?, payload?}`：`action` 为前端卡片的结构化动作（`ingest_material` / `extract_knowledge` / `confirm_knowledge` / `advance_inherit` / `submit_answers` / `continue_learning` / `reset_flow`）；无 `action` 时按以下规则进入对话链路，否则回落原 LLM 意图路由：

| 分支 | 触发 | 产出事件 |
| :-- | :-- | :-- |
| 材料分析 | `action=ingest_material/extract_knowledge`；或普通消息长度 ≥240 字（直接粘贴教材正文） | `routing_decision(extract_knowledge)` → `material` → `progress` → `token`（候选叙事）→ `knowledge_candidates` → `actions` → `flow_snapshot` |
| 确认开始 | `action=confirm_knowledge`（可带 `selected` / `custom`）；或候选阶段自然语言「确认 / 开始 / 全部」 | `routing_decision(learning_flow)` → `queue` → `progress` × N → `flow_event` × N → `card`（graph / diagnosis / materials / coach…）→ `flow_snapshot` |
| 对话微调选择 | 候选阶段自然语言「只学第 N 个」「再加上 xxx」「取消」 | `token` + `knowledge_candidates(status=update)` + `actions` |
| 学习推进 | `action=advance_inherit` / `submit_answers` / `continue_learning`；或学习阶段自然语言「下一步 / 继续」 | `flow_event` + 对应卡片（coach / verify / verify_result / replan / knowledge_done / flow_complete / flow_error）+ `flow_snapshot` |

- **边界停顿**：`iter_flow` 自动连续推进刻画到边界：`inherit`（展示当前 Coach 阶段卡，等用户点「完成本段，推进下一段」）、`verify`（出新情境题，等用户作答）、`done`（泛化达标，接下一个待学知识或结束）、`error`（拆图失败，提示重试）。验证失败后自动 `verify_graded → replan → evaluate → materials → inherit` 进入下一轮（必要时 `rebuild_target_graph → describe`）。
- **会话状态**：材料、候选、勾选、知识队列与已完成记录存入 `chat_sessions.flow_state`（JSONB，迁移幂等新增）；每个待学知识的五步循环状态存入 `learning_sessions`（`SESSION_ID = 前缀-k序号-随机`），可随时在 `/learning?session=...` 继续。
- **新 SSE 事件**：`material`、`knowledge_candidates`、`flow_event`、`flow_boundary`、`flow_active`、`queue`、`card`（`card_type ∈ {graph, diagnosis, materials, coach, verify, verify_result, replan, knowledge_done, flow_complete, flow_error}`）、`actions`、`flow_snapshot`；原有 `routing_decision / pipeline_plan / progress / result / guidance / token / history / error / done` 不变。

#### 6.1.2 通用路径（保留）

1. **前置拦截（零 Token）**：五类社交/元场景整句精确匹配返回模板——问候、感谢、道别、身份询问、功能询问；命中直接推 `token` + `done`（并记录对话历史）。
2. **多轮记忆**：同 session 有历史时先推 `history` 事件（`turn_count/summary/recent`）；数据库 `chat_sessions/chat_messages` 落库 + Checkpointer 会话记忆图双写；`_record_turn` 失败不阻断 SSE 流。
3. **LLM 意图路由**：带历史摘要与最近 4 条对话，先判断内容属于「知识」还是「信息」（《学习观》：学习针对知识、记忆针对信息），再输出 `full_pipeline / build_graph / extract_knowledge / materials / review / info / clarify`；异常或非法 label 降级 `full_pipeline`。
4. **分发**：
   - `full_pipeline`：`pipeline_plan`（三步计划）→ `progress`（architect/material_smith/critic）→ `result`（含 `fully_valid/run_id` 等，落库并顺手同步进知识结构库）→ `done`；知识点先经 `extract_knowledge` 清洗。
   - `build_graph`：`progress(architect)` → `result`（只跑 Architect，同样清洗知识点）。
   - `extract_knowledge`：进入「材料分析」分支（分析后停在待确认候选，不自动开始）。
   - `materials / review`：`guidance`（引导到 `/api/v1/pipeline/run`）。
   - `info`：`guidance`——该内容是「信息」而非「知识」，信息适合走记忆流程（记住即可），不适用渐构靶图与泛化验证。
   - `clarify`：`guidance` 追问。

SSE 事件清单：`routing_decision`、`pipeline_plan`、`progress`、`result`、`guidance`、`token`、`history`、`error`、`done`（以上通用）+ 对话链路事件（见 6.1.1）；Coach 流为 `session`、`stage`、`done`。

### 6.2 REST 接口总表

| 分组 | 方法与路径 | 鉴权 | 说明 |
| :-- | :-- | :-- | :-- |
| 认证 | `POST /api/v1/auth/register` | 否 | 注册 learner（用户名/邮箱唯一校验） |
| 认证 | `POST /api/v1/auth/login` | 否 | 签发 JWT（access_token/role/user_id） |
| 认证 | `GET /api/v1/auth/me` | 是 | 当前用户与租户信息 |
| 统一入口 | `POST /api/v1/chat/stream` | 是 | 统一 AI 助手 SSE 流式对话（含结构化 `action/payload` 对话式学习链路） |
| 统一入口 | `POST /api/v1/chat/materials/upload` | 是 | 上传学习材料（.md/.pdf/.txt，multipart）→ 解析并写入会话 `flow_state`，返回材料摘要 |
| 统一入口 | `GET /api/v1/chat/flow/{session_id}` | 是 | 恢复对话式学习链路状态（快照 / 材料 / 候选 / 待推进边界卡片） |
| 统一入口 | `GET /api/v1/chat/history/{session_id}` | 是 | 会话摘要/轮数/消息列表 |
| 全链路 | `POST /api/v1/pipeline/run` | 是 | 一次跑 Architect→MaterialSmith→Critic 并落库（同步知识结构） |
| 全链路 | `POST /api/v1/pipeline/stream` | 是 | 同链路 SSE（progress → result → done，可取消；教师/调试视图） |
| 全链路 | `GET /api/v1/pipeline/runs?limit=20` | 是 | 当前租户运行历史（最新在前） |
| 学情采集 | `POST /api/v1/learning/intake` | 是 | 对话 → LearnerProfile |
| 学况诊断 | `POST /api/v1/learning/diagnose` | 是 | 靶图(+画像/验证) → 七项 Diagnosis |
| 学习执行 | `POST /api/v1/learning/coach/session` | 是 | 材料集 → 五阶段会话计划（JSON） |
| 学习执行 | `POST /api/v1/learning/coach/session/stream` | 是 | 五阶段会话 SSE |
| 验证模型 | `POST /api/v1/learning/verify` | 是 | 出题（优先承接制定材料阶段的 verify 材料）+ 判分 + 泛化度分级 + 写回 mastery |
| 复诊 | `POST /api/v1/learning/replan` | 是 | 失败归类 + 条件回环决策 |
| 知识结构库 | `GET /api/v1/learning/knowledge-structure` | 是 | 跨会话知识结构档案（知识 → 子模型 mastery/两层表述/历史） |
| 知识结构库 | `POST /api/v1/learning/knowledge-structure/sync` | 是 | 靶图子模型写入知识结构库；带 verification 时写回 mastery |
| 知识结构库 | `PUT /api/v1/learning/knowledge-structure/formulation` | 是 | 保存学习者自己总结的三表述（与系统初稿分层） |
| 学习会话 | `POST /api/v1/learning/sessions/start` | 是 | 开始或恢复学习会话（有靶图或 `target_graph_id` 复用全链路产物则从评估学况开始；无靶图从描述知识开始） |
| 学习会话 | `GET /api/v1/learning/sessions?limit=20` | 是 | 我的学习会话列表（断点续学） |
| 学习会话 | `GET /api/v1/learning/sessions/{session_id}` | 是 | 恢复会话（子模型 + Coach 阶段游标 + 轮次） |
| 学习会话 | `POST /api/v1/learning/sessions/{session_id}/step` | 是 | 服务端编排五步循环：执行当前阶段一步并落库 |
| 健康检查 | `GET /health` | 否 | 服务状态 |
| MCP | `/mcp/graphs/mcp`、`/mcp/rules/mcp` | — | Streamable HTTP MCP Server |

统一响应中 `learning/*` 均带回 `learner_id=current_user.user_id`。

### 6.3 前端（Vue3 + Element Plus + Pinia + Vue Router 4 + Vite 5）

路由已收敛为「登录 + 学习主线 4 页 + 教师调试视图」，旧 `LearningView.vue` / `PipelineView.vue` 已删除，原独立靶图页 `TargetGraphWorkbench.vue` 重构为可嵌入组件 `TargetGraphCanvas.vue`；全站页面名以 `router.meta.title` 为唯一来源，侧栏、面包屑、页头与 `document.title` 同步。

#### 6.3.1 最终路由表

| 路径 | 页名 | 视图 | 守卫 | 职责一句话 | 布局分区 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `/login` | 登录 | `LoginView.vue` | 否 | 登录认证并按角色落地 | 居中登录卡（表单 + 回车提交，错误展示 `detail`） |
| `/dashboard` | 学诊工作台 | `DashboardView.vue` | 仅登录 | 登录落地调度台：恢复当前进行中学习 + 三选一 | 顶部恢复横幅（当前会话 + 继续当前学习）+ 三张功能卡：AI 诊学助手（开新对话）/ 继续学习（`GET /sessions` 未完成列表，一键 `GET /sessions/{id}` 恢复）/ 知识档案；无其他入口/表单 |
| `/chat` | AI 诊学助手 | `views/chat/UnifiedChatView.vue` | 仅登录 | 「判断你要学什么、带你该去的地方」：材料导入→待学知识确认→对话式五步循环，兼容知识/信息判别与旧全链路 | 双栏工作台：左栏页头 + 消息流（渐构段落 + 卡片：候选知识/靶图/七项诊断/材料包/Coach/验证题/判分/复诊/达标）+ 底部「对话 / 导入材料」双模式输入区；右栏 `ChatSidePanel` 常驻（五步 stepper、材料摘要/章节、待学知识队列、渐构段落色标图例、在知识渐构打开）；`label=info` 仍走「这是信息，走记忆流程」引导卡片；旧全链路结果卡保留 `.result-actions`「开始学习」通路 |
| `/learning` | 知识渐构 | `views/learning/LearningSessionView.vue` | 仅登录 | 唯一学习执行场：按子模型推进五步循环 | 三区：顶栏 `LearningTopBar`（子模型进度 `sm1→sm2…` + 五循环 `describe→evaluate→materials→inherit→verify→replan` + 当前子模型/Coach 阶段）；左主区 60% `StepActionCard` 只渲染当前步骤唯一操作卡（已完成 Coach 阶段折叠为卡内时间线）；右栏 40% `RightTabsPanel` 三 Tab（默认靶图画布 / 材料包按子模型分组 + 渐构段落色标 / 循环时间线 + 逐事件流，后二者 lazy）；无会话列表与新建表单，无 session 仅显示引导主卡 |
| `/knowledge` | 知识档案 | `views/knowledge/KnowledgeStructureView.vue` | 仅登录 | 跨会话档案 + 断点续学入口 | 工具条 + 知识卡（子模型 mastery、系统初稿/学习者表述、验证历史）；「继续学习」有未完成 session → `GET /sessions/{id}` 恢复游标跳转，否则 `POST /sessions/start` |
| `/pipeline` | 调试视图 | `views/pipeline/PipelineDebugView.vue` | `teacher/admin` | 教师/调试：全链路 SSE 进度、取消、结果详情与历史 | 表单/进度 + 结果详情 + 历史运行表（侧栏归入「教师 / 调试」分组） |
| `/` | — | — | — | 重定向 `/dashboard` | — |

#### 6.3.2 命名与布局决策

- **命名收敛**：侧栏/页头/面包屑/`document.title` 统一为 `学诊工作台`、`AI 诊学助手`、`知识渐构`、`知识档案`、`调试视图`；全站不再把「学习会话」作为页面名（后端表 `learning_sessions` 与接口路径保留）；`document.title = {页名} · 学诊 LearningDiagnoser`（`router.afterEach`）；面包屑 `学诊 LearningDiagnoser / {当前页名}`。
- **学诊工作台三卡**：`/dashboard` 仅「恢复横幅 + AI 诊学助手 / 继续学习 / 知识档案」三卡，无新建表单等其它入口；「继续学习」一键恢复调用 `GET /sessions/{id}` 写回 `stores/learning`（activeSession + failureHistory）后跳 `/learning`。
- **知识渐构三区（60/40）**：任一时刻左主区只有 1 张操作卡；右栏三 Tab 同一时刻仅 1 个可见，靶图/材料/时间线不全部展开；`LearningSessionView.vue` 与 `components/learning/*` 单文件均 ≤300 行（`LearningTopBar` 200 / `StepActionCard` 295 / `RightTabsPanel` 69 / `MaterialsPanel` 55 / `LoopTimeline` 53 / `SessionEventStream` 133 / `LearningSessionView` 255；事件映射与标签抽离到 `utils/learningEvents.ts` 207）。
- **AI 诊学助手 → 知识渐构**：全链路结果卡「开始学习」仅 `fully_valid=true && target_graph_id` 高亮可点；携带 `target_graph_id` 调 `POST /api/v1/learning/sessions/start`，后端从 `target_graphs` + 最新 `material_sets` 复用产物建会话（起始 `evaluate`）并同步知识档案；前端写回本地 store 后跳 `/learning?session=...`；`label=info` 引导卡保持现状。

#### 6.3.3 前端工程要点

- **收敛与角色守卫**：Sidebar 只保留 `学诊工作台 / 知识渐构 / 知识档案 / AI 诊学助手`，调试视图归入「教师 / 调试」分组；`/pipeline` 在 `router/index.ts` 校验 `meta.roles`；`meta.title` 驱动面包屑与 `document.title`。
- **靶图可嵌入画布 `TargetGraphCanvas.vue`**：props 传 `graph/knowledge/session/materials`（emit `saved/select`）；上层=概念+映射规律、下层=常量+具体推测、横向扩展走 `mediators` 链；系统初稿（灰底只读）与学习者表述（可编辑）分层，编辑后 `PUT /api/v1/learning/knowledge-structure/formulation` 保存成功就地更新；子模型 mastery 角标；阶段横幅直接读 session state（`evaluate/materials/inherit/verify/replan`）。
- **会话逐事件增量**：`POST /sessions/{id}/step` 每步事件到达即插入事件流（位于右栏「循环时间线」Tab，懒加载不占主区）；事件 `lines` 经 `plainParagraphs` 逐行交由 `JianggouParagraph`（markdown-it）渲染；verify 答题判分后 `replan` 的失败类型用《学习观》原词（记言待学/下层丢失/上层丢失/下上错配/判联错配/编码繁重）；`rematerialize/rebuild_graph` 转场在事件流与循环时间线可见标注「回到评估学况/回到描述知识」；继承阶段按 Coach 当前阶段（定向/示范/练习/变式/反馈之一）只渲染一张操作卡，已完成阶段折叠为卡内时间线。
- **渐构段落一等公民与统一渲染管线**：`utils/jianggou.ts` 解析 `#d` 蓝上层规述 / `#e` 红下层例述 / `#t` 黄迁移 / `#v` 紫验证 / `#c` 灰自定义，并提供普通段落 `plainParagraph/plainParagraphs`；`JianggouParagraph.vue` 按色上色、段落名作折叠标题、长例默认折叠，作为唯一 Markdown 出口（聊天流、材料浏览、事件流均经它渲染）；`utils/markdown.ts` 采用 EduAgent 09-01 同款 **markdown-it + highlight.js**（`html:false`、`linkify:true`、`breaks:true`，注册 bash/css/javascript/json/python/sql/typescript/xml 常用语言高亮），支持段落/列表/引用/行内代码/代码块。
- **AI 诊学助手对话工作台（功能 1）**：`views/chat/UnifiedChatView.vue` 与 `components/chat/*`（`ChatSidePanel`、`KnowledgeCandidatesCard`、`GraphCard`（靶图上下层：上层概念+映射规律/依赖，下层常量+具体推测）、`DiagnosisCard`（七项诊断）、`MaterialsCard`（按子模型分组的渐构段落色标材料包）、`CoachStageCard`（定向/示范/练习/变式/反馈五阶段与方向编排）、`VerifyCard`/`VerifyResultCard`（未见情况题与泛化程度）、`ReplanCard`（《学习观》原词失败归类与回环转场））；`utils/xuexi.ts` 集中维护五步循环/七项诊断/失败类型/泛化程度文案；`api/chat.ts` 支持 `action/payload` 与 `uploadMaterial/getChatFlow`；`styles/theme.css` 定义全站设计令牌与学习观材料色标，AppLayout / 登录 / 学诊工作台 / 知识档案同步换肤（保留既有侧栏命名与工作台三卡等 E2E 不变量）。
- **断点续学 store**：Pinia `useAuthStore` 管理 token/userId/role；`stores/learning.ts` 管理 `activeSessionId` 缓存与 `failureHistory`（localStorage 持久化；step 成功后增量回写，并随下一次 step 请求发送；后端 `SessionStepRequest.failure_history` 增量并入会话状态）；工作台与知识档案的恢复入口均写回该 store。
- **代理与 SSE**：`vite.config.ts` dev 端口 3000，`/api` 代理到 `http://localhost:8000`；Axios `baseURL=/api/v1`，请求拦截器注入 Bearer，401 清 token 跳 `/login`；路由守卫未登录跳 `/login?redirect=...`；`api/sse.ts` 用 `fetch + ReadableStream` 逐行解析 `data:{...}`，直连 `VITE_API_BASE_URL`（默认 `http://localhost:8000`），支持 `AbortController` 取消。
- **构建与工程门槛**：`vite.config.ts` 用 `manualChunks` 拆分 `vendor-element-plus` / `vendor-vue` / `vendor`（主入口 `index` 约 5.96 kB / gzip 2.55 kB，`vendor` gzip 135.06 kB，`vendor-element-plus` gzip 256.46 kB，主包低于 700 KB gzip 目标）；`npm run build` 接入 `vue-tsc --noEmit`；Playwright 4 条 E2E（`frontend/e2e/flows.spec.ts`）覆盖 ① 登录→工作台恢复→五步循环→复诊回环 ② AI 诊学助手 SSE→info 引导卡片（含 markdown-it 加粗/行内代码/代码块高亮断言） ③ 知识档案→断点续学 ④ AI 诊学助手全链路→开始学习→知识渐构；断言侧栏命名集合精确为四页名且无「学习会话」、工作台仅恢复横幅+三卡、知识渐构三区结构（顶栏六阶段/当前子模型、左主区单卡、右栏三 Tab 默认靶图且可见 pane 仅 1 个）、事件流经 `JianggouParagraph` 渲染；LLM 重接口由 `page.route` 返回确定性响应，登录与页面交互真实走前端。
- **联调与 CI**：`scripts/verify_frontend.py` 7 项检查全部 PASS（真实后端）；浏览器实测登录、学诊工作台、知识渐构（三区+靶图画布）、知识档案、AI 诊学助手 info 引导与断点续学正常。CI 命令见 Readme「阶段 I 总览 / 节点 I5」与「步骤 1–7 整改台账 / CI 命令」：`pytest -q` → `npm ci` → `npm run build` → `npx playwright test`（本机使用系统 Chrome，`channel=chrome`）。

---

## 7. 数据、配置与基础设施

### 7.1 PostgreSQL 表

| 表 | 用途 | 关键字段 |
| :-- | :-- | :-- |
| `users` | 用户与权限 | `tenant_id/username/email/password_hash(bcrypt)/role(learner|teacher|admin)/is_active` |
| `target_graphs` | 渐构靶图（Architect 产物） | `knowledge/knowledge_class/status(draft|confirmed|retired)/version/graph(JSONB)/rule_issues(JSONB)` |
| `material_sets` | 材料集（MaterialSmith + Critic 产物） | `target_graph_id/materials(JSONB)/critic_report(JSONB)/slot_count/degraded_count/fully_valid` |
| `pipeline_runs` | 全链路运行记录 | `knowledge/target_graph_id/material_set_id/status(running|succeeded|failed|degraded)/fully_valid/duration_ms/error` |
| `chat_sessions` | 对话会话摘要 + 对话式学习链路状态 | `thread_id(user_{uid}_session_{sid}) 唯一/summary/turn_count/last_label/flow_state(JSONB：材料/候选待学知识/勾选/知识队列/已完成)` |
| `chat_messages` | 对话消息 | `thread_id/role(user|assistant)/content/label/metadata` |
| `learner_knowledge` | 知识结构库（跨会话） | `tenant_id/user_id/knowledge/submodel_id 唯一/knowledge_kind/mastery_level/mastery_evidence/formulations{system_draft,learner}/source_graph/history` |
| `learning_sessions` | 学习会话（断点续学） | `tenant_id/user_id/session_id 唯一/knowledge/knowledge_kind/stage/phase/current_submodel_id/cursor/round_no/state(JSONB)` |

- 三大约定：UUID 主键、`tenant_id` 多租户隔离、`created_at/updated_at` 时间戳（触发器自动刷新）。
- `run_migrations()` 启动时幂等补丁 13 条（只增不删，含 H3 两张新表与 `chat_sessions.flow_state`）；全新建库由 `scripts/init_db.sql` 在 docker 首次启动执行；`seed_data.py` 幂等灌入测试账号 learner/teacher/admin。

### 7.2 docker-compose 与端口

| 服务 | 容器 | 宿主端口 | 说明 |
| :-- | :-- | :-- | :-- |
| PostgreSQL 15 | `ld_postgres` | 5433→5432 | 主数据库（5432 已占用故隔离） |
| Milvus 2.4 + etcd + MinIO | `ld_milvus/ld_etcd/ld_minio` | 19531→19530 | 向量库预置；当前靶图检索用 PG ILIKE，尚未接入向量召回 |
| Attu | `ld_attu` | 30000→3000 | Milvus 可视化管理 |

### 7.3 配置与模型调用

- 配置中心 `backend/config.py :: Settings`：读取 `.env.local`（`db_* / milvus_* / deepseek_* / jwt_* / langfuse_* / app_* / log_level / default_tenant_id`）；必填项 DB 用户/密码、DeepSeek Key、JWT Secret。
- `llm_factory`：按 Agent 路由到 `deepseek-chat`（`architect/material_smith/critic/intent/summarize/intake/diagnostician/examiner/replanner`），温度 0，`max_retries=0`（重试统一由 `retry.py` 管），`trust_env=False` 绕过系统代理，结构化输出走 `function_calling`。
- `retry.py` 三层兜底：自动重试（`LLMAPIError/DatabaseError/TimeoutError/ConnectionError` 可重试，`InvalidInputError/AuthenticationError` 立即抛出；最多 2 次重试，1s/3s）→ Agent 级专项降级 → 系统级兜底结构。
- 安全：JWT Bearer 认证、bcrypt 密码哈希、接口级 `get_current_user` 依赖注入。

### 7.4 MCP 工具层

- 两个 FastMCP Server：
  - `LearningDiagnoser-GraphSearch`（`backend/mcp/graph_search_server.py`）：`search_target_graphs` —— PostgreSQL `target_graphs` ILIKE 检索 + 租户隔离 + top_k≤20。
  - `LearningDiagnoser-RuleCheck`（`backend/mcp/rule_check_server.py`）：`validate_target_graph`（R0–R7）、`validate_materials`（M1–M8）→ `{valid, issue_count, issues}`。
- 主进程挂载：模块级 `streamable_http_app()` + lifespan 嵌套 `session_manager.run()`，挂载 `/mcp/graphs` 与 `/mcp/rules`（端点 `/mcp/graphs/mcp`、`/mcp/rules/mcp`）。
- 通用 Client（`backend/mcp/client.py`）：JSON-RPC 2.0 `call_mcp_tool / list_mcp_tools`，单 TextContent 自动解包为 dict。

### 7.5 可观测性（Langfuse）

- 配置驱动：`LANGFUSE_ENABLED=true` 且 public/secret key 非空才启用；未启用/SDK 不可用全部退化为 Noop（不 import、不触网、零开销）。
- 统一入口每轮一条 trace：`turn_trace`（`propagate_attributes(user_id, session_id, tags, trace_name)` + 根 chain observation）包住整轮；子 span 记 `routing / pipeline / build_graph`；收尾 `update(output/metadata)`，全链路 `fully_valid` 回写 score（1.0/0.0）。

---

## 8. 质量保障与验证

- **自动化测试**：`pytest --collect-only` → **292 条**（阶段 F 基线 180 + 阶段 G 22 + 阶段 H 54 + 阶段 I 2 + 功能 1 对话式链路 34：`test_material_parser.py` 8 + `test_scout.py` 11 + `test_chat_flow.py` 15）。
  - 规则层：`test_rules.py`（R0–R7 与材料规则样例，含 M2b/数量下限）。
  - Agent 层：`test_architect.py`（14）、`test_material_smith.py`、`test_critic.py`、`test_intake.py`（8）、`test_diagnostician.py`（8）、`test_coach.py`（9）、`test_examiner.py`（9）、`test_replanner.py`（10），全部以注入 Fake LLM 离线运行。
  - 功能 1 对话式链路：`test_material_parser.py`（md/txt/pdf 解析、标题切分、截断与超限异常）、`test_scout.py`（候选抽取/知识信息区分/模型类型兜底/去重限量，原文锚定提示词约束、截断片段候选剔除与 warning、独立术语/概括名不误杀、中文数字术语名不被清洗剥除、全部片段时回落启发式）、`test_chat_flow.py`（flow_state 归一、材料接入、候选选择、自然语言选择规则、队列推进、`iter_flow` 边界与复诊回环、上传与 SSE 接口）。
  - 核心与基础：`test_knowledge.py`（15）、`test_orchestrator.py`、`test_retry.py`、`test_llm_factory.py`、`test_memory.py`、`test_observability.py`、`test_config.py`、`test_logger.py`、`test_exceptions.py`、`test_db.py`、`test_chat_memory.py`、`test_chat_store.py`。
  - 接口与集成：`test_api.py`、`test_auth.py`、`test_integration_chat.py`、`test_unified_chat_history.py`、`test_unified_chat_route.py`、`test_unified_chat_stream.py`、`test_mcp_tools.py`、`test_mcp_integration.py`。
  - 阶段 H 审核整改：`test_h1_knowledge_info.py`（4）、`test_h2_verify_materials.py`（4）、`test_h3_knowledge_structure.py`（16）、`test_h4_learning_loop.py`（29）、`test_h5_pipeline_stream.py`（3）。
- **阶段 G 缺陷修复验证**：
  1. 知识点清洗：`extract_knowledge` 去请求前缀/标点，统一入口与编排双入口生效；
  2. Architect concept_only 一致性：校验前规范化 + prompt 硬约束，带 deps/错误 entry-exit 首次即通过；
  3. 降级后重检：降级图合法时 `issues=[]`，仍非法时只保留降级后的真实 Issue。
- **阶段 H 审核整改验证**：知识/信息前置判别（info → 记忆流程引导）；验证材料在制定材料阶段前置设计并与 Examiner 打通；知识结构库跨会话持久化与 mastery 仅按已判分写回；五步循环服务端编排（子模型为单位、复诊回评估学况、断点续学）；全链路 SSE 进度流与取消；前端渐构段落解析器、可嵌入靶图画布、知识渐构、知识档案、教师调试视图与单一主线。
- **前端构建与联调**：`npm run build` 成功（含 `vue-tsc --noEmit` 与 `manualChunks`）：主入口 `index` 约 5.96 kB（gzip 2.55 kB），`vendor-element-plus` gzip 256.46 kB，`vendor` gzip 135.06 kB（主 chunk 远低于 700 KB gzip 目标）；`scripts/verify_frontend.py` 7 项全 PASS；真实浏览器验证登录、学诊工作台、知识渐构（三区+靶图画布）、知识档案、AI 诊学助手 info 引导与断点续学正常。
- **第 1–7 步收敛与工程收尾验证**：
  - 第 0 步自查基线：`docs/页面接口对照表.md` 列出全部路由、按钮/数据源清单，并标出 `LearningView` 与 `LearningSessionView` 消费 API 与旧接口；
  - 第 1 步收敛入口：删除旧 `LearningView.vue`/`PipelineView.vue`，路由剩余 登录/我的诊断/统一对话/学习会话/知识档案（+ 调试视图 `teacher|admin` 守卫），`/dashboard` 单一入口；
  - 第 2–3 步靶图画布与会话增量：`TargetGraphCanvas.vue` 常驻 `/learning` 右侧（上下层 + mediators 链、三表述分层可编辑、mastery 角标、阶段横幅来自 session state）；step 事件逐条插入事件流，复诊后回到 `evaluate` 而非第一屏；
  - 第 4 步渐构段落：`JianggouParagraph` 按 #d蓝/#e红/#t黄/#v紫/#c灰上色、段落名折叠标题、长例默认折叠；表 34-2 偶数示例在聊天流与材料弹窗渲染一致；
  - 第 5–6 步闭环与判别：`stores/learning.ts` 增量写回 `failure_history` 并随 step 携带，知识档案「继续学习」恢复同一子模型 + 同一 Coach 阶段；`UnifiedChatView` 对 `label=info` 渲染「这是信息，走记忆流程」引导卡片（输入「背单词列表」验证通过）；
  - 第 7 步工程收尾：`vue-tsc --noEmit` 接入 `build`；`npx playwright test` → **3 passed**（链路 1 登录→新建会话→五步循环→复诊回环；链路 2 登录→统一对话 SSE→info 引导；链路 3 知识档案→断点续学）。
- **阶段 I 验证（新 IA 第 1–5 步）**：
  - 步 1 命名收敛：侧栏/页头/面包屑/`document.title`/E2E 统一为 学诊工作台 / AI 诊学助手 / 知识渐构 / 知识档案 / 调试视图，全站无「学习会话」页面名；
  - 步 2 学诊工作台：登录落地仅恢复横幅 + 三张卡（AI 诊学助手 / 继续学习 / 知识档案），无其他入口或输入框；
  - 步 3 知识渐构三区：顶栏靶图三问 + 左主区 60% 唯一操作卡 + 右栏 40% 三 Tab（默认靶图画布；材料包/循环时间线 lazy）；移除会话列表与新建表单；组件均 ≤300 行；
  - 步 4 通路：`/chat` 全链路结果卡「开始学习」仅 `fully_valid=true && target_graph_id` 可点，`POST /sessions/start` 复用产物建会话并进入 `/learning`；`label=info` 引导卡保持；
  - 步 5 文档同步与 E2E 断言：Readme 阶段 I 总览 + 本表同步，E2E 补全侧栏命名集合、工作台三卡、三区结构与无旧页面名断言；
  - 验收基线：`pytest -q` → **258 passed**；`npm run build` 通过；`npx playwright test` → **4 passed**。
- **功能 1 验证（材料导入 → 对话确定待学知识 → 学习材料 → 对话式五步循环）**：
  - 后端离线用例子集全过：`test_material_parser.py`（8）、`test_scout.py`（11）、`test_chat_flow.py`（15）、`test_h4_learning_loop.py`（29）、`test_unified_chat_route.py`；`pytest --collect-only` 共 292 条；
  - `npm run build`（`vue-tsc --noEmit && vite build`）通过；`npx playwright test` → **6 passed**（原 4 条 `flows.spec.ts` 全绿 + 新增 2 条 `chat_flow.spec.ts`：粘贴材料 → 候选卡勾选确认 → 知识渐构/诊断/材料/教练卡 → 提交验证 → 复诊；md 文件上传 → 候选确认 → 对话式循环）；
  - 前端重做：学观主题变量（`styles/theme.css`）、AI 诊学助手双栏工作台（左对话流 + 右五步 stepper/材料/待学队列/色标图例）、对话/导入材料双模式、九类卡片组件、快捷动作与断点恢复。
- **CI 命令（本地 / CI）**：

```powershell
& "C:\ProgramData\Anaconda3\envs\edu_agent\python.exe" -m pytest -q
cd frontend
npm ci
npm run build        # vue-tsc --noEmit && vite build
npx playwright install chrome   # 无系统 Chrome 时执行
npm run test:e2e     # playwright test，六条链路（flows.spec.ts 4 + chat_flow.spec.ts 2）
```

---

## 9. 与 M0 旧稿（`docs/AI学诊助手设计方案.md`）的差异

| 维度 | M0 旧稿（docs/） | 重建后的 v2.0（本文） |
| :-- | :-- | :-- |
| 代码形态 | `src/learningdiagnoser` 单包 + legacy/ 归档 | `backend/`（分层包）+ `frontend/`（学诊前端） |
| Agent 范围 | 聚焦 Architect / MaterialSmith / Critic 三专家 + 评测闭环 | 补齐第 34 章八角色（+Intake/Diagnostician/Coach/Examiner/Replanner）+ 意图路由 + 对话记忆 |
| 产品入口 | CLI/脚本为主 | FastAPI + 统一入口 SSE + Vue3 前端（学诊工作台/AI 诊学助手/知识渐构/知识档案 + 教师调试） |
| 记忆与上下文 | 无多轮会话 | `chat_sessions/chat_messages` + Checkpointer + `history` 事件 |
| 工具与观测 | 无 | MCP 工具层双 Server + Langfuse 可观测（Noop 兜底） |
| 学习闭环 | 只覆盖「描述知识/制定材料」 | 五步循环全部落成 Agent 与 `/api/v1/learning/*` 接口 |
| 规则与纠偏 | R0–R7 / M1–M8 / C1–C6 基础契约 | 增加 concept_only 规范化、降级后重检、知识点清洗、三层重试兜底 |

---

## 10. 已知边界与后续演进（不粉饰）

1. **回环编排已服务端化但有边界**：H4 已把五步循环落到 `learning_loop.py` + `/learning/sessions/{id}/step`；前端按步触发单阶段 Agent（含实时 LLM 耗时），未做后台任务队列与断点重试；`inherit` 阶段逐段推进依赖 `advance` 调用，非推送式流。
2. **知识结构库已建但仍有限**：`learner_knowledge` 已持久化 mastery/两层表述/历史并由全链路与验证写回；但 `source_graph` 只保留最近一次靶图，未做版本历史；表述更新不会自动让旧靶图失效。
3. **真实 LLM 端到端未全自动回归**：292 条单测用 Fake LLM 覆盖；真实 DeepSeek 全链路（含「求导法则」`fully_valid=true` 复核）需消耗额度人工验证；真实模型可能仍出现 knowledge_class 误判，规范化只能纠偏不能保证语义最优。
4. **知识点清洗为前缀规则表**：覆盖常见口语，非常规表达可能不彻底；知识/信息判别依赖 LLM 路由 label（`info`），规则层未做硬判。
5. **工程枚举与《学习观》术语并存**：`knowledge_class`、`concept_only` 等为工程契约枚举；失败类型展示文案已统一采用《学习观》原词「记言待学」（枚举键 `rote_memory`）。
6. **检索与向量能力未接入**：MCP `search_target_graphs` 为 PG ILIKE；Milvus 已随 compose 预置但未用于靶图/材料召回。
7. **前端健壮性（阶段 I 已部分闭环）**：已删除旧 `LearningView.vue`/`PipelineView.vue` 并收敛路由；命名统一为 学诊工作台/AI 诊学助手/知识渐构/知识档案/调试视图；学诊工作台仅恢复横幅+三卡；知识渐构三区（60/40）且页面组件均 ≤300 行；AI 诊学助手全链路结果卡可凭 `target_graph_id` 两击进入知识渐构（仅 `fully_valid=true` 可点）；`vite.config.ts` 用 `manualChunks` 拆分 vendor（主入口 `index` gzip 2.55 kB，`vendor-element-plus` gzip 256.46 kB，`vendor` gzip 135.06 kB，低于 700 KB 目标）；`build` 已接入 `vue-tsc --noEmit`，Playwright 4 条 E2E 全绿；聊天流与事件流统一经 `JianggouParagraph`，Markdown 已接入 markdown-it + highlight.js（支持标题/列表/引用/行内代码/代码块高亮）。仍有限：E2E 的 LLM 重接口由 `page.route` 返回确定性响应（不消耗模型额度，真实 DeepSeek 端到端仍靠 `scripts/verify_frontend.py` 与人工复核）；Element Plus 仍为全量引入（仅拆分 chunk，未按需引入）。
8. **生成与评审同源**：MaterialSmith 与 Critic 同用 DeepSeek，通过低温度 + 独立 prompt + 规则闸缓解同源偏见；429 固定退避未读取 `Retry-After`。
9. **对话式链路的边界（功能 1）**：
   - PDF 仅解析文字版（PyMuPDF 抽文本），扫描件/图片无 OCR，需用户转文字或直接粘贴文本；材料超 30000 字截断并给出提示，上传限制 15MB；
   - 对话式循环在一次 SSE 请求内顺序推进到下一个边界（inherit / verify / done / error），`inherit` 仍按段落 `advance` 推进而非后台推送；
   - Scout 与「自然语言选知识」依赖 LLM，异常或返回为空时回落启发式/规则解析（只保证不中断，不保证语义最优）；
   - 会话状态存 `chat_sessions.flow_state`（DB 不可用时降级为仅内存流式返回，刷新后需重新导入）；每个待学知识会生成独立 `learning_sessions` 行，与 `/learning` 断点续学互通。
10. **前端样式与兼容**：新主题通过 CSS 变量覆盖 Element Plus 主色，未做暗色模式；Agent 对话工作台卡片较多，长对话下依赖浏览器渲染性能，暂未做虚拟滚动。

---

## 附录 A 术语对照表（《学习观》 ↔ 代码标识）

| 《学习观》术语 | 代码字段 / 枚举 |
| :-- | :-- |
| 待学知识 | `knowledge`（经 `extract_knowledge` 清洗） |
| 判别模型 | `model_type="discriminative"` |
| 联结模型 | `model_type="associative"` |
| 输入概念 / 输出概念 | `role="input_concept" / "output_concept"` |
| 联结模型位置 | `role="relation"` |
| 输入/输出空间 | `input_space` / `output_space`（正概念 `concept`、负概念 `negative`） |
| 关系类型（七种） | `relation_type ∈ {constant, positive, negative, linear, nonlinear, proportional, inverse}` |
| 中介变量 | `mediators` / 因素材料 `variables` |
| 对比概念集 | `contrast_set`（对比例组 `align.lower_refs`） |
| 上层材料（上料）/ 下层材料（下料） | `upper` / `lower` |
| 正例 / 负例 | `positive` / `negative` |
| 对比例组 | `contrast` |
| 因素材料 / 关系材料 / 性质材料 | `factor` / `relation` / `property` |
| 验证材料（未见情况） | `verify` |
| 自下学习 / 自上学习 | `direction="bottom_up"` / `"top_down"` |
| 例规编排 / 规例编排 | `bottom_up`（先例后规）/ `top_down`（先规后例） |
| 知识坍缩（下层丢失/上层丢失/下上错配） | `collapse` 诊断条目；失败类型 `lower_lost/upper_lost/mismatch_lower_upper` |
| 记言待学 | 诊断 `learning_misconception`；失败类型 `rote_memory` |
| 判联错配 / 编码繁重 | `mismatch_judge_relation` / `encoding_burden` |
| 正迁移 / 负迁移 | `positive_transfer` / `negative_transfer` |
| 泛化程度 | `generalization_level ∈ {pending, none, low, medium, high}` |
| 记忆所验证的能力 / 学习所验证的能力 | `kind="memory"` / `kind="learn"` |
| 下上对齐 | Critic `alignment`（C1） |

## 附录 B 关键文件地图

| 能力 | 文件 |
| :-- | :-- |
| 靶图规则 R0–R7 | `backend/rules/target_graph_rules.py` |
| 材料规则 M1–M8 | `backend/rules/material_rules.py`、`backend/rules/material.py`、`backend/rules/issue.py` |
| 描述知识 | `backend/agents/architect/{graph,nodes,prompts,state}.py` |
| 评估学况 | `backend/agents/intake/*`、`backend/agents/diagnostician/*` |
| 制定材料 | `backend/agents/material_smith/*`、`backend/agents/critic/*` |
| 继承模型 | `backend/agents/coach/{graph,nodes,prompts,session,state}.py` |
| 验证模型 | `backend/agents/examiner/*` |
| 复诊回环 | `backend/agents/replanner/*` |
| 编排 / 兜底 / 模型 | `backend/core/{orchestrator,retry,llm_factory,knowledge,memory,observability,learning_loop}.py` |
| 统一入口 / 接口 | `backend/api/v1/{unified_chat,pipeline,learning,auth}.py`、`backend/api/v1/chat_flow_api.py`（对话式学习链路）、`backend/api/router.py` |
| 材料解析 / 候选抽取 / 对话流程 | `backend/core/material_parser.py`（md/txt/pdf + 粘贴文本）、`backend/agents/scout/*`（知识/信息与模型类型候选）、`backend/core/chat_flow.py`（flow_state 与 `iter_flow` 五步循环） |
| 数据与迁移 | `backend/db/{migrations,pipeline_store,chat_store,learning_store,seed}.py`、`scripts/init_db.sql` |
| MCP | `backend/mcp/{graph_search_server,rule_check_server,client}.py` |
| 前端 | `frontend/src/{api,stores,router,utils,views,components}/`（渐构段落 `utils/jianggou.ts`、Markdown 渲染 `utils/markdown.ts`（markdown-it + highlight.js）、可嵌入靶图画布 `components/TargetGraphCanvas.vue`、三区子组件 `components/learning/{LearningTopBar,StepActionCard,RightTabsPanel,MaterialsPanel,LoopTimeline,SessionEventStream}.vue`、事件流纯函数 `utils/learningEvents.ts`、会话 store `stores/learning.ts`、学诊工作台/AI 诊学助手/知识渐构/知识档案/教师调试视图） |
| 前端对话工作台与学观主题 | `frontend/src/views/chat/UnifiedChatView.vue`、`components/chat/{ChatSidePanel,KnowledgeCandidatesCard,GraphCard,DiagnosisCard,MaterialsCard,CoachStageCard,VerifyCard,VerifyResultCard,ReplanCard}.vue`、`utils/xuexi.ts`（五步/七项诊断/失败类型/泛化度文案）、`styles/theme.css`（学观色标与主色变量） |
| 测试与联调 | `tests/`（38 个文件，含 conftest 与 37 个测试文件）、`scripts/verify_frontend.py`、`frontend/e2e/flows.spec.ts`（Playwright 四条主链路）、`frontend/e2e/chat_flow.spec.ts`（对话式学习链路两条）、`frontend/playwright.config.ts`、`docs/页面接口对照表.md` |
