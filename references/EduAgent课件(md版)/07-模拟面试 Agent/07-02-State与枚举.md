---
title: 7.2 State 与枚举 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 07-02-State与枚举.html
---

# 7.2 State 与枚举[¶](#72-state "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 掌握 `InterviewStage` 和 `AnswerQuality` 两个枚举的含义和使用场景
- 理解五维度报告的三层 Pydantic 结构：`DimensionEval → InterviewReport → ReportWrapper`
- 掌握 `InterviewState` 的字段分组和 `add_messages` reducer 的作用

> 💡 **本节新建文件**：`backend/agents/interview/state.py`

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/interview/state.py` | 🆕 新建 | State + 枚举 + 报告 Pydantic 模型 |

---

## 7.2.1 两个枚举[¶](#721 "Permanent link")

```
# backend/agents/interview/state.py

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field
from enum import Enum


class InterviewStage(str, Enum):
    """面试的五个阶段（状态机的状态取值）。"""
    WARMUP    = "warmup"      # 热身：邀请自我介绍
    TECH_BASE = "tech_base"   # 技术基础：题库问答
    PROJECT   = "project"     # 项目深挖：针对简历项目追问
    CLOSING   = "closing"     # 反问收尾：让学员提问
    FINISHED  = "finished"    # 终态：触发报告生成


class AnswerQuality(str, Enum):
    """学员单次回答的质量标签（驱动追问/换题决策）。"""
    EXCELLENT = "excellent"   # 优秀：有技术细节/量化/原理
    ADEQUATE  = "adequate"    # 基本及格：方向对但缺深度
    WEAK      = "weak"        # 较弱：方向偏或太表面
    NO_ANSWER = "no_answer"   # 未作答：明说不知道或为空
```

**`InterviewStage`**：面试的五个状态，`check_stage_node` 每轮读取并决定是否推进。`FINISHED` 是终态，进入后触发报告生成路径。继承 `str` 使得枚举值可以直接存入 TypedDict 的 `str` 字段，不需要手动调用 `.value`（但代码里为明确起见仍然用 `.value`）。

**`AnswerQuality`**：`evaluate_answer_node` 每轮给学员回答打标签，`generate_response_node` 读取这个标签决定是追问还是换题。

| 标签 | 含义 | generate\_response 的行为 |
| --- | --- | --- |
| `EXCELLENT` | 有技术细节/量化数据/原理解释，深度足够 | 技术环节：追问（最多2次）；项目环节：追问 |
| `ADEQUATE` | 方向正确，缺乏深度 | 技术环节：换题；项目环节：追问 |
| `WEAK` | 方向偏差或过于表面 | 两个环节都直接换题，给一句"好的，我们换个话题" |
| `NO_ANSWER` | 明确表示不知道或回答为空 | 给一句提示思路，然后换题 |

项目环节追问门槛（EXCELLENT 或 ADEQUATE 均可）低于技术环节（仅 EXCELLENT），因为项目是学员自己做的，即使描述不够精准也值得继续深挖。

---

## 7.2.2 报告 Pydantic 模型（三层结构）[¶](#722-pydantic "Permanent link")

```
class DimensionEval(BaseModel):
    """单个维度的评估结果"""
    dimension:  str       = Field(description="评估维度名称")
    score:      int       = Field(description="得分 0-100")
    comment:    str       = Field(description="1-2句评语")
    highlights: list[str] = Field(default_factory=list, description="亮点列举")
    weaknesses: list[str] = Field(default_factory=list, description="薄弱点列举")


class InterviewReport(BaseModel):
    """面试五维度评估报告"""
    dimensions:         list[DimensionEval]
    overall_score:      int       = Field(description="综合得分 0-100（五维度加权平均）")
    strengths:          list[str] = Field(description="2-3条核心优势（真实面试表现）")
    improvements:       list[str] = Field(description="2-3条重点提升方向")
    overall_comment:    str       = Field(description="2-3句综合评语")
    recommended_topics: list[str] = Field(description="建议重点复习的3-5个知识点")
    next_step_advice:   str       = Field(description="下一步备考建议（1-2句）")


class ReportWrapper(BaseModel):
    """InterviewReport 顶层包装（with_structured_output 需要顶层对象）"""
    report: InterviewReport
```

**为什么需要 `ReportWrapper`**：DeepSeek 的 `with_structured_output(method="function_calling")` 要求传入的是一个 Pydantic 模型，且该模型就是 function calling 的参数结构。如果直接传 `InterviewReport`，LLM 生成的 JSON 里没有"包装层"，与 Pydantic 验证期望不一致时会出错。加一层 `ReportWrapper` 作为稳定的顶层结构，`report` 字段里才是实际内容。

调用方式：

```
structured_llm = get_structured_llm("interview", ReportWrapper)
result: ReportWrapper = await structured_llm.ainvoke([...])
report_dict = result.report.model_dump()
```

**五个维度及权重**（在 GENERATE\_REPORT\_PROMPT 中定义）：

| 维度 | 权重 | 考察点 |
| --- | --- | --- |
| 技术深度 | 35% | 知识掌握、概念理解、原理解释 |
| 项目经验 | 25% | 贡献清晰度、技术选型、难点解决 |
| 表达逻辑 | 20% | 条理性、STAR 结构、语言清晰度 |
| 抗压反应 | 10% | 遇到不会的题如何应对 |
| 整体印象 | 10% | 积极性、学习态度、备考程度 |

---

## 7.2.3 InterviewState[¶](#723-interviewstate "Permanent link")

```
class InterviewState(TypedDict):
    """模拟面试 Agent 完整 State（22 个字段，跨轮由 MemorySaver 持久化）"""

    # ── 请求上下文 ─────────────────────────────────────────────
    messages:         Annotated[list[BaseMessage], add_messages]  # 对话消息；add_messages 让新消息自动追加而非覆盖
    student_id:       str           # 学员 ID
    tenant_id:        str           # 租户 ID（多租户隔离）
    session_id:       str           # 会话 ID（API 层生成）
    target_position:  str           # 目标岗位，决定出题方向

    # ── 简历联动数据（从简历审查结果读取，可为空）──────────────
    resume_review_id: Optional[str]  # 关联的简历审查记录 ID；非空才做项目深挖
    resume_projects:  list[dict]    # 简历项目列表（每项 = 名称/角色/技术栈/亮点）
    resume_skills:    list[str]     # 简历技能列表

    # ── 面试阶段控制 ───────────────────────────────────────────
    current_stage:    str           # 当前阶段，InterviewStage 枚举值
    stage_turn_count: int           # 当前阶段已进行的轮数
    total_turn_count: int           # 总轮数（跨阶段累计）
    max_turns:        int           # 轮数上限，默认 40

    # ── 题目管理 ───────────────────────────────────────────────
    question_bank:    list[dict]    # 题库；每项 {id, content, difficulty, tags, asked}
    current_question: Optional[dict] # 当前正在问/追问的题
    projects_asked:   list[str]     # 已深挖过的项目名称列表（防重复深挖）

    # ── 回答质量追踪 ───────────────────────────────────────────
    last_answer_quality: str        # 上一条回答的质量标签，AnswerQuality 枚举值
    followup_count:      int        # 当前问题已追问次数（上限 2）

    # ── 记忆管理 ───────────────────────────────────────────────
    existing_summary:    Optional[str]   # 历史对话摘要（DB 持久化，长对话压缩用）
    should_summarize:    bool            # 本轮是否需要触发摘要压缩

    # ── 评估结果（面试结束后填充）────────────────────────────
    report:              Optional[dict]  # 五维度报告，InterviewReport.model_dump() 的结果

    # ── 降级标记 ────────────────────────────────────────────────
    fallback_used:       bool            # 是否用过兜底逻辑（如报告生成失败走兜底）
    structured_output:   Optional[dict]  # 供 API 层直接读取的结构化结果（如报告摘要）
```

**字段分组说明：**

| 分组 | 字段 | 写入节点 |
| --- | --- | --- |
| 请求上下文 | `student_id` `tenant_id` `session_id` `target_position` | API 层 / MemorySaver 恢复 |
| 简历联动 | `resume_review_id` `resume_projects` `resume_skills` | `load_context_node`（首轮） |
| 阶段控制 | `current_stage` `stage_turn_count` `total_turn_count` `max_turns` | `check_stage_node` / `evaluate_answer_node` |
| 题目管理 | `question_bank` `current_question` `projects_asked` | `load_context_node`（首轮）/ `generate_response_node` |
| 质量追踪 | `last_answer_quality` `followup_count` | `evaluate_answer_node` / `generate_response_node` |
| 记忆管理 | `existing_summary` `should_summarize` | `load_context_node` / `save_memory_node` |
| 评估结果 | `report` | `generate_report_node` |

**`question_bank` 的 `asked` 标记**：题库是一个 `list[dict]`，每道题有 `"asked": bool` 字段。已问过的题标为 `True`，`generate_response_node` 每次选下一道时过滤 `asked=False` 的题，避免重复出题。更新方式是生成新的 list（不直接修改原 list），符合 LangGraph 不可变 State 的约定。

---

## 🧪 本节实测[¶](#_3 "Permanent link")

> 本节是纯数据结构，**不依赖任何服务，可直接离线运行**。测试做三件事：打印两个枚举的取值、用统一简历 fixture 构造一个完整的 `InterviewState`、用李明的真实评估数据组装三层报告模型并校验。
>
> 测试依赖共享 fixture `scripts/manual_tests/itv_fixtures.py`（贯穿全章 07-02~07-13 的同一份简历与答题脚本，首次出现于此）。

```
# scripts/manual_tests/itv_07_02_state.py
# 纯离线，无需启动任何服务。运行：python scripts/manual_tests/itv_07_02_state.py

from itv_fixtures import load_env, section, base_state, RESUME_PROJECTS

load_env()

from backend.agents.interview.state import (
    InterviewState, InterviewStage, AnswerQuality,
    DimensionEval, InterviewReport, ReportWrapper,
)


def dtest_enums():
    section("① 两个枚举：状态机的取值空间")
    print("InterviewStage（面试阶段）:", [s.value for s in InterviewStage])
    print("AnswerQuality（回答质量）:", [q.value for q in AnswerQuality])
    # 继承 str，可直接当字符串比较
    print("\nInterviewStage.WARMUP == 'warmup' ?", InterviewStage.WARMUP == "warmup")
    print("终态判断：FINISHED.value =", InterviewStage.FINISHED.value)


def dtest_state():
    section("② InterviewState：构造一个完整的面试状态快照")
    state = base_state(
        current_stage=InterviewStage.TECH_BASE.value,
        stage_turn_count=3,
        total_turn_count=3,
        resume_projects=RESUME_PROJECTS,
        last_answer_quality=AnswerQuality.EXCELLENT.value,
    )
    print("State 字段总数（TypedDict 注解数）:", len(InterviewState.__annotations__))
    print("实际构造的字段数:", len(state))
    print("\n关键字段当前值：")
    for k in ("current_stage", "stage_turn_count", "total_turn_count",
              "last_answer_quality", "max_turns"):
        print(f"  {k:20s} = {state[k]}")
    print(f"  resume_projects      = {len(state['resume_projects'])} 个项目"
          f"（{state['resume_projects'][0]['name']} ...）")


def dtest_report_models():
    section("③ 三层报告模型：DimensionEval → InterviewReport → ReportWrapper")

    # 第一层：单维度
    dim = DimensionEval(
        dimension="技术深度",
        score=82,
        comment="Transformer 与 RAG 原理掌握扎实，能讲清注意力计算与混合检索。",
        highlights=["自注意力公式准确", "RAG 流程完整"],
        weaknesses=["自回归生成原理未答出"],
    )
    print("DimensionEval 实例：")
    print(" ", dim.model_dump())

    # 第二层：五维度汇总
    report = InterviewReport(
        dimensions=[dim],
        overall_score=78,
        strengths=["RAG 流程理解清晰", "项目有量化数据支撑"],
        improvements=["补强自回归语言模型原理", "加强抗压临场应变"],
        overall_comment="整体达到初级 AI 开发岗要求，项目经验是亮点。",
        recommended_topics=["自回归生成", "LoRA 原理", "向量检索"],
        next_step_advice="针对薄弱知识点系统复习后，1-2 周内再次模拟面试。",
    )

    # 第三层：顶层包装（structured_output 需要顶层对象）
    wrapper = ReportWrapper(report=report)
    print("\nReportWrapper 校验通过，report.overall_score =", wrapper.report.overall_score)

    # 模拟 generate_report_node 的取值方式
    report_dict = wrapper.report.model_dump()
    print("\nwrapper.report.model_dump() 的顶层键：")
    print(" ", list(report_dict.keys()))


if __name__ == "__main__":
    dtest_enums()
    dtest_state()
    dtest_report_models()
    section("✅ 07-02 全部对象构造与校验通过")
```

运行：

```
conda activate edu_agent
python scripts/manual_tests/itv_07_02_state.py
```

实际输出：

```
==================================================================
  ① 两个枚举：状态机的取值空间
==================================================================
InterviewStage（面试阶段）: ['warmup', 'tech_base', 'project', 'closing', 'finished']
AnswerQuality（回答质量）: ['excellent', 'adequate', 'weak', 'no_answer']

InterviewStage.WARMUP == 'warmup' ? True
终态判断：FINISHED.value = finished

==================================================================
  ② InterviewState：构造一个完整的面试状态快照
==================================================================
State 字段总数（TypedDict 注解数）: 22
实际构造的字段数: 22

关键字段当前值：
  current_stage        = tech_base
  stage_turn_count     = 3
  total_turn_count     = 3
  last_answer_quality  = excellent
  max_turns            = 40
  resume_projects      = 2 个项目（企业知识库 RAG 问答系统 ...）

==================================================================
  ③ 三层报告模型：DimensionEval → InterviewReport → ReportWrapper
==================================================================
DimensionEval 实例：
  {'dimension': '技术深度', 'score': 82, ...}

ReportWrapper 校验通过，report.overall_score = 78

wrapper.report.model_dump() 的顶层键：
  ['dimensions', 'overall_score', 'strengths', 'improvements', 'overall_comment', 'recommended_topics', 'next_step_advice']
```

> 💡 **读懂这个测试**：`InterviewState` 有 **22 个字段**（不是 21）；`ReportWrapper` 校验通过说明李明的报告数据完全符合 schema，`generate_report_node`（7.9 节）正是用 `wrapper.report.model_dump()` 拿到这个 dict 写入数据库的。

---

## 章节总结[¶](#_4 "Permanent link")

- **两个枚举**：`InterviewStage`（5阶段）驱动状态机推进，`AnswerQuality`（4级）驱动追问/换题决策
- **三层报告结构**：`DimensionEval`（单维度）→ `InterviewReport`（五维度汇总）→ `ReportWrapper`（顶层包装，满足 structured output 要求）
- **InterviewState 7组字段**：阶段控制、题目管理、质量追踪三组是状态机的核心；记忆管理组解决长对话压缩问题

**下一节 `7.3 Prompts 全解析`** 按阶段拆解所有 Prompt 模板的设计要点。
