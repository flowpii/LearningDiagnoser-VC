---
title: 第7章 模拟面试 Agent — 架构概览 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 07-00-模拟面试Agent概览.html
---

# 第7章 模拟面试 Agent — 架构概览[¶](#7-agent "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解模拟面试 Agent 能为学员提供什么价值
- 理解为什么面试需要状态机，而不是普通多轮对话
- 掌握五阶段推进流程和图结构
- 理解与简历 Agent 的数据接口（第8章 Pipeline 的关键衔接点）
- 了解 State 的字段分组，为自实战提供框架依据

> 📌 **本章定位**：以架构视角理解面试 Agent 的设计思路和运作机制。具体节点的实现细节作为课后自实战任务，章末有完整说明。

---

## 7.1 一场完整模拟面试能做什么[¶](#71 "Permanent link")

学员在 IT 求职前，往往缺少一个安全的"演练场"——能练习技术问答，又不怕说错。模拟面试 Agent 扮演的正是这个角色。

一场完整面试的用户体验如下：

```
学员：你好，我叫李明，有两年 Java 后端经验，熟悉 Spring Boot 和 Redis。

面试官：你好！请简单介绍一下你最近做过的项目，以及你在项目中扮演的角色。

... （热身阶段：破冰 + 自我介绍）...

面试官：我们来聊几道技术题。HashMap 的底层数据结构是什么？在 JDK8 之后有哪些变化？

... （技术基础阶段：题库问答，追问高质量回答）...

面试官：我注意到你简历里有一个「电商秒杀系统」项目，能具体说说你们是如何解决库存超卖问题的吗？

... （项目深挖阶段：针对简历项目，不是泛泛而问）...

面试官：我这边的问题差不多了，你有什么想问我的吗？

... （反问收尾）...

[报告生成]
综合得分：78 / 100
技术深度：82 | 表达逻辑：75 | 项目理解：80 | 学习能力：74 | 抗压表现：77
建议重点复习：Redis 分布式锁、JVM GC 调优、Spring 事务传播机制
```

这场面试背后，由五个阶段的状态机自动驱动，无需任何人工干预。

---

## 7.2 双轨考察：两类问题如何互补[¶](#72 "Permanent link")

面试 Agent 的出题逻辑分两轨，各有侧重：

| 考察轨道 | 问题来源 | 考察重点 | 对应阶段 |
| --- | --- | --- | --- |
| **技术基础轨** | LLM 动态出题 + DB 题库 | 知识点掌握深度、举一反三能力 | `TECH_BASE` |
| **简历项目轨** | 读取学员简历的项目数据 | 实际工程能力、项目细节理解 | `PROJECT` |

\*\*技术基础轨\*\*的题目有两个来源：
- 首选 LLM 动态生成（根据目标岗位实时出题，针对性强）
- 兜底用 `interview_questions` 表里的预置题库（DB 无题时保底）

\*\*简历项目轨\*\*的题目完全来自学员的简历审查结果——面试官能问出「你简历里的 RAG 知识库项目，向量检索部分用的是什么方案」，而不是泛泛问「你了解向量数据库吗」。这种针对性来自第4章简历 Agent 写入数据库的结构化数据，由 `resume_review_id` 建立关联（详见 7.5）。

两个阶段共同支撑最终的\*\*五维度评估报告\*\*：技术深度 / 表达逻辑 / 项目理解 / 学习能力 / 抗压表现。

---

## 7.3 五阶段状态机：面试推进的引擎[¶](#73 "Permanent link")

### 7.3.1 为什么不能用普通多轮对话[¶](#731 "Permanent link")

普通多轮对话（如 QA Agent）每一轮做的事情完全相同：学员提问 → 检索知识库 → 回答。对话只有一条路，没有阶段概念。

模拟面试却天然是「分阶段」的——热身阶段不能问技术题，技术阶段不能问反问，每个阶段内部还有追问逻辑和轮数控制。如果用普通多轮对话实现，就要把所有「现在该问什么」的判断都交给 LLM，每轮都传入全部历史消息，让模型自己猜——这既不可控，也不可维护。

**状态机的核心价值：把「现在到哪一步了」从对话内容里独立出来，由代码逻辑管理，而不是靠 LLM 推断。**

`current_stage` 字段记录当前阶段，`check_stage` 节点在每轮开始时判断是否推进——这两行代码替代了难以管控的「让 LLM 决定阶段」逻辑。

### 7.3.2 五个阶段及推进条件[¶](#732 "Permanent link")

```
┌─────────────────────────────────────────────────────────────┐
│  WARMUP（热身）                                              │
│  职责：破冰开场，邀请自我介绍                                  │
│  推进条件：学员完成自我介绍（最少 1 轮，最多 4 轮）             │
└───────────────────────┬─────────────────────────────────────┘
                        │ 切换时：评价自我介绍 + 给出第一道技术题
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  TECH_BASE（技术基础）                                        │
│  职责：考察技术知识，题库问答 + 追问                            │
│  推进条件：至少 6 轮 且 已问过 8 道题（或题库问完）             │
│  追问规则：EXCELLENT → 最多追问2次；WEAK/NO_ANSWER → 换题       │
└───────────────────────┬─────────────────────────────────────┘
                        │ 切换时：插入过渡语
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  PROJECT（项目深挖）                                          │
│  职责：针对简历项目逐一深挖（有简历联动）或引导学员描述项目       │
│  推进条件：所有简历项目均已深挖，或至少 2 轮达到上限             │
└───────────────────────┬─────────────────────────────────────┘
                        │ 切换时：插入过渡语
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  CLOSING（反问收尾）                                          │
│  职责：邀请学员提问，模拟真实面试结尾                            │
│  推进条件：至少 2 轮（学员提问 + 面试官作答）                   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│  FINISHED（终态）                                             │
│  触发：生成五维度评估报告 → 持久化 → 会话结束                   │
└─────────────────────────────────────────────────────────────┘
```

**强制终止路径**（任意阶段均可触发）：总轮数 ≥ 38（上限 40 - 2）或学员发送「结束面试」等关键词，直接跳转 FINISHED，跳过 CLOSING。

---

## 7.4 每轮发生什么：图结构与节点职责[¶](#74 "Permanent link")

### 7.4.1 图拓扑[¶](#741 "Permanent link")

面试 Agent 是 LangGraph 状态图。**每次学员发一条消息，触发一次从 `START` 到 `END` 的完整执行**，整张图走一遍。多轮对话靠 MemorySaver + `thread_id` 跨请求保持状态。

```
START
  │
  ▼
load_context ──── 每轮必走：加载历史摘要；首轮额外：初始化阶段/题库/简历联动
  │
  ▼
check_stage ────── 纯逻辑，判断阶段是否推进（不调 LLM）
  │
  ├── current_stage == FINISHED ──────────────────────────────┐
  │                                                            │
  │   （正常对话路径）                                          │   （报告路径）
  ▼                                                            ▼
evaluate_answer ── LLM 评估学员回答质量（EXCELLENT/ADEQUATE/   generate_report ── LLM 生成五维度报告
                   WEAK/NO_ANSWER），Think 工具前置推理         │
  │                                                            ▼
  ▼                                                          save_report ─── 报告写入 DB
generate_response ─ 按当前阶段生成面试官回应（出新题/追问/       │
                    阶段过渡语），更新 question_bank.asked       │
  │                                                            │
  └──────────────────────────┬─────────────────────────────────┘
                              │
                              ▼
                         save_memory ─── 触发摘要压缩（每 10 轮），写入 DB
                              │
                              ▼
                            END
```

### 7.4.2 七个节点的职责（一句话）[¶](#742 "Permanent link")

| 节点 | 是否调 LLM | 职责 |
| --- | --- | --- |
| `load_context` | 首轮调（出题） | 加载摘要/简历/题库，首轮初始化全部状态 |
| `check_stage` | 否 | 纯逻辑：判断当前阶段是否推进，更新 `current_stage` |
| `evaluate_answer` | 是 | Think 前置推理 → 评估学员回答质量，打 EXCELLENT/ADEQUATE/WEAK/NO\_ANSWER 标签 |
| `generate_response` | 是 | 按阶段分派：出题/追问/项目深挖/反问回应，生成面试官话术 |
| `generate_report` | 是 | 汇总全部对话，生成五维度评估报告（仅 FINISHED 阶段） |
| `save_report` | 否 | 报告写入 `interview_sessions` 表 |
| `save_memory` | 条件调 | 每 10 轮触发摘要压缩并写 DB，防止消息列表撑爆上下文 |

### 7.4.3 单轮 vs 报告生成：两条路径的触发条件[¶](#743-vs "Permanent link")

```
graph.ainvoke({"messages": [HumanMessage("...")]}, config)
    ↓
check_stage 读 current_stage：
    = "finished" → 走报告路径（generate_report → save_report → save_memory）
    其他值       → 走正常对话路径（evaluate_answer → generate_response → save_memory）
```

整个图只有 `check_stage` 这一个分支点，逻辑清晰。面试全程无 `interrupt`，不需要人工介入（不像第6章试卷批改需要教师确认）。

---

## 7.5 与简历 Agent 的数据接口（第8章 Pipeline 的关键衔接）[¶](#75-agent-8-pipeline "Permanent link")

这是面试 Agent 最重要的设计决策之一，也是第8章 Pipeline 能串联起来的关键。

### 数据从哪里来[¶](#_2 "Permanent link")

简历 Agent（第4章）的 `save_results_node` 把结构化简历写入 `resume_reviews` 表，包含：

```
structured_data = {
    "projects":    [...],   # 项目经历列表（名称/角色/技术栈/量化亮点）
    "skills_list": [...],   # 技能标签列表
    ...
}
```

面试 Agent 的 `load_context_node` 在首轮初始化时，用 `resume_review_id` 查这张表：

```
SELECT structured_data FROM resume_reviews WHERE id = :resume_review_id
```

取出 `projects` 和 `skills_list`，注入 `InterviewState`：

```
resume_projects: list[dict]   # 简历项目 → PROJECT 阶段逐一深挖
resume_skills:   list[str]    # 简历技能 → 技术题出题参考
```

### 在第8章 Pipeline 中如何传递[¶](#8-pipeline "Permanent link")

```
第1步：Resume Agent
  save_results_node 写库 → structured_output["review_id"] = "uuid-xxx"
            │
            │ Pipeline 上下文传递（orchestrator.py）
            ▼
  current_context["resume_review_id"] = "uuid-xxx"  ← 专门映射，供 Interview 使用
            │
            ▼
第2步：Interview Agent
  initial_state = {
      ...
      "resume_review_id": "uuid-xxx",   ← 通过 **request.context 平铺进来
  }
            │
            ▼
  load_context_node 首轮查 resume_reviews 表
  → resume_projects / resume_skills 注入 State
  → PROJECT 阶段能问出「你简历里的电商秒杀项目如何解决超卖」
```

**没有 `resume_review_id` 时的降级**：如果学员没有简历审查记录，`resume_projects` 和 `resume_skills` 为空列表，PROJECT 阶段改为引导学员自述项目经历。面试照样可以进行，只是失去了针对简历的个性化追问。

---

## 7.6 五维度评估报告[¶](#76 "Permanent link")

面试结束后，`generate_report_node` 汇总全程对话，生成结构化报告：

```
class InterviewReport(BaseModel):
    dimensions: list[DimensionEval]   # 五个维度的评分
    overall_score: int                # 综合得分 0-100
    strengths: list[str]              # 2-3 条核心优势
    improvements: list[str]           # 2-3 条重点提升方向
    overall_comment: str              # 2-3 句综合评语
    recommended_topics: list[str]     # 建议重点复习的 3-5 个知识点
    next_step_advice: str             # 下一步备考建议
```

五个评估维度：

| 维度 | 考察重点 |
| --- | --- |
| 技术深度 | 知识点理解到原理层还是停留在"会用"层 |
| 表达逻辑 | 回答是否有条理，STAR 法则 / 总分总结构 |
| 项目理解 | 对自己做过的项目理解深度，能否应对追问 |
| 学习能力 | 不会的问题如何应对，能否快速建立思路 |
| 抗压表现 | 追问时是否慌乱，面对陌生题的应对方式 |

报告以 `InterviewReport.model_dump()` 形式写入 `interview_sessions.report`（JSONB），前端可直接读取渲染雷达图。

---

## 7.7 State 字段速览（自实战参考）[¶](#77-state "Permanent link")

`InterviewState` 共 22 个字段，按功能分为五组。理解分组逻辑比背字段名更重要：

```
class InterviewState(TypedDict):
    # ── ① 请求上下文（每次 ainvoke 传入）────────────────────────
    messages:         Annotated[list[BaseMessage], add_messages]
    student_id:       str
    tenant_id:        str
    session_id:       str
    target_position:  str           # 目标岗位，决定出题方向

    # ── ② 简历联动数据（load_context 首轮从 DB 读取）───────────
    resume_review_id: Optional[str] # 关联简历 ID；非空才做项目深挖
    resume_projects:  list[dict]    # 简历项目列表
    resume_skills:    list[str]     # 简历技能列表

    # ── ③ 阶段控制（check_stage 读写）─────────────────────────
    current_stage:    str           # 当前阶段，InterviewStage 枚举值
    stage_turn_count: int           # 当前阶段已进行的轮数
    total_turn_count: int           # 跨阶段总轮数
    max_turns:        int           # 轮数上限，默认 40

    # ── ④ 题目与追问管理（generate_response 读写）────────────
    question_bank:    list[dict]    # 题库：{id, content, difficulty, asked}
    current_question: Optional[dict]# 当前正在问/追问的题
    projects_asked:   list[str]     # 已深挖项目名列表（防重复）
    last_answer_quality: str        # 上轮回答质量，AnswerQuality 枚举值
    followup_count:   int           # 当前题已追问次数（上限 2）

    # ── ⑤ 记忆与输出（save_memory / save_report 写）────────────
    existing_summary: Optional[str] # 历史摘要（DB 持久化）
    should_summarize: bool          # 是否触发摘要压缩
    report:           Optional[dict]# 五维度报告
    fallback_used:    bool
    structured_output: Optional[dict]
```

> 💡 **分组的意义**：①组是外部输入，②组来自数据库，③组是状态机的"仪表盘"，④组是出题逻辑的工作台，⑤组是持久化出口。每个节点只读写自己负责的那一组，互不干扰。

---

## 7.8 自实战说明[¶](#78 "Permanent link")

### 你需要实现什么[¶](#_3 "Permanent link")

本章提供以下文件，**无需修改**：

| 文件 | 说明 |
| --- | --- |
| `state.py` | InterviewState + 枚举 + InterviewReport，字段即接口规范 |
| `graph.py` | 图结构（节点注册 + 边 + 条件路由），图拓扑即契约 |
| `prompts.py` | 全部 Prompt 模板，按阶段分组，对应各节点使用 |

**你需要实现**：

```
backend/agents/interview/nodes.py
```

每个函数已给出签名和 docstring（说明读取哪些 state 字段、返回什么），**你负责实现函数体**。

### 实现顺序建议[¶](#_4 "Permanent link")

```
1. load_context_node   ← 先跑通首轮初始化（并行查询 + 题库加载）
2. check_stage_node    ← 纯逻辑，无 LLM，最容易上手
3. evaluate_answer_node← Think 前置 + 质量分类
4. generate_response_node ← 四个阶段分支（最复杂，最后做）
5. generate_report_node + save_report_node + save_memory_node ← 收尾
```

### 验证方法[¶](#_5 "Permanent link")

实现完成后运行端到端测试：

```
conda activate edu_agent
python backend/agents/interview/nodes.py   # 各节点单元测试
python scripts/manual_tests/orch_08_pipeline_job.py  # Pipeline 联调（第8章测试脚本）
```

Pipeline 测试通过，说明你的 Interview Agent 能正确接收简历数据、完成面试、返回报告——与整个系统完整对接。

---

## 章节总结[¶](#_6 "Permanent link")

| 设计决策 | 原因 |
| --- | --- |
| 状态机驱动 | 把「阶段判断」从 LLM 手里拿回来，交给代码逻辑，行为可控 |
| 双轨出题 | LLM 动态出题保证针对性，题库兜底保证稳定性，简历联动保证个性化 |
| `resume_review_id` 接口 | 与简历 Agent 解耦：只读数据库，不依赖简历 Agent 的运行时 |
| 无 HitL interrupt | 面试全程自动，学员体验流畅；与第6章试卷批改（需教师确认）形成对比 |
| MemorySaver 跨轮保持 | 22 个字段跨 20-40 轮持久化，代码只需 `ainvoke` + 同一 `thread_id` |

**下一章（第8章）** 进入多 Agent 系统集成：Orchestrator 如何把简历 Agent 和面试 Agent 串联成 `job_preparation` Pipeline，统一入口如何路由到各 Agent，以及完整的端到端联调验证。
