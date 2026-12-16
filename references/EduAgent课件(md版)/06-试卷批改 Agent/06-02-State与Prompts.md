---
title: 6.2 State 与 Prompts - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 06-02-State与Prompts.html
---

# 6.2 State 与 Prompts[¶](#62-state-prompts "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 掌握 `ExamState` 的字段设计，理解三轨结果字段和 HitL 字段的作用
- 理解5个 Pydantic 子模型在结构化输出中的用途
- 掌握4个 Prompt 模板的设计要点，理解 Think Tool Prompt 的作用

> 💡 **本节新建两个文件**：`state.py` 和 `prompts.py`。

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/exam/state.py` | 🆕 新建 | ExamState + 5 个 Pydantic 子模型 |
| `backend/agents/exam/prompts.py` | 🆕 新建 | 4 个 Prompt 模板 |

---

## 6.2.1 五个 Pydantic 子模型[¶](#621-pydantic "Permanent link")

在讲 State 之前，先看它依赖的子模型——这些模型直接用于 LLM 结构化输出（`with_structured_output`）。

```
# backend/agents/exam/state.py

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from pydantic import BaseModel


class ScoringPointResult(BaseModel):
    """单个得分点的评分结果"""
    point_id:    str
    point_desc:  str
    point_score: int
    earned:      bool
    evidence:    str   # earned=True 时填学员答案中对应原文
    missing:     str   # earned=False 时填未得分原因


class SubjectiveReviewResult(BaseModel):
    """简答题批改结果（LLM 结构化输出）"""
    question_id:     str
    student_answer:  str
    total_score:     int
    full_score:      int
    confidence:      float       # [0, 1]，低于 0.7 时标记需复核
    point_results:   list[ScoringPointResult]
    overall_comment: str


class WeakPoint(BaseModel):
    """单个知识薄弱点"""
    tag:          str            # 知识点标签，如 "Spring IOC"、"Redis缓存穿透"
    wrong_count:  int
    total_count:  int
    question_nos: list[int]      # 涉及的题目序号列表
    suggestion:   str            # 针对该知识点的复习建议


class WeakPointsReport(BaseModel):
    """知识薄弱点分析报告（LLM 结构化输出）"""
    weak_points:     list[WeakPoint]
    overall_summary: str         # 整体评价，不超过50字


class TeacherDecision(BaseModel):
    """教师确认决策（interrupt 恢复时传入）"""
    action:        str           # "approve" / "modify"
    modifications: list[dict]    # [{question_id, new_score, comment}, ...]
    teacher_id:    str
```

**设计要点：**

`SubjectiveReviewResult` 有一个 `confidence` 字段，LLM 对自己的评分把握度打分（0到1）。当 `confidence < 0.7` 时，该题自动标记 `needs_review=True`，进入教师必须人工确认的列表。

`WeakPoint.question_nos` 记录该知识点下的出错题号，教师看报告时可以直接跳到对应题目核查。

---

## 6.2.2 ExamState[¶](#622-examstate "Permanent link")

```
class ExamState(TypedDict):
    """试卷批改 Agent 完整 State"""

    # ── 请求上下文 ──────────────────────────────────────────────
    messages:        Annotated[list[BaseMessage], add_messages]
    student_id:      str
    tenant_id:       str
    session_id:      str
    exam_id:         str         # 试卷 ID（exams 表）
    submission_id:   str         # 提交记录 ID（exam_submissions 表）
    word_file_path:  str         # 学员作答 Word 文件本地临时路径

    # ── 解析结果 ───────────────────────────────────────────────
    parsed_questions: list[dict] # 解析+DB合并后的完整题目列表

    # ── 三轨批改结果 ────────────────────────────────────────────
    objective_results:  list[dict]
    subjective_results: list[dict]
    code_results:       list[dict]

    # ── 汇总预批改结果 ─────────────────────────────────────────
    pre_review_summary: dict

    # ── 知识薄弱点分析 ─────────────────────────────────────────
    weak_points:         list[dict]
    weak_points_summary: str

    # ── Human-in-the-Loop ──────────────────────────────────────
    teacher_notified:  bool
    teacher_decision:  Optional[dict]

    # ── 最终结果 ───────────────────────────────────────────────
    final_results:     list[dict]
    published:         bool

    # ── 降级标记 ───────────────────────────────────────────────
    fallback_used:     bool
    structured_output: Optional[dict]
```

**字段分组说明：**

| 分组 | 字段 | 写入节点 |
| --- | --- | --- |
| 请求上下文 | `exam_id` `submission_id` `word_file_path` | API 层初始化 |
| 解析结果 | `parsed_questions` | `parse_word_node` → `load_questions_meta_node` 覆盖 |
| 三轨结果 | `objective_results` `subjective_results` `code_results` | `run_three_tracks_node` |
| 汇总 | `pre_review_summary` | `aggregate_results_node` |
| 薄弱点 | `weak_points` `weak_points_summary` | `analyze_weak_points_node` |
| HitL | `teacher_notified` `teacher_decision` | `notify_teacher_node` / `teacher_review_node` |
| 发布 | `final_results` `published` `structured_output` | `apply_teacher_decision_node` / `publish_results_node` |

`parsed_questions` 被两个节点使用：`parse_word_node` 写入初步解析结果（只有学员答案），`load_questions_meta_node` 用 DB 数据覆盖它（补充题型/得分点/正确答案），图里 `parse_word` → `load_questions_meta` 是固定顺序边，不会并发冲突。

---

## 6.2.3 四个 Prompt 模板[¶](#623-prompt "Permanent link")

```
# backend/agents/exam/prompts.py

SYSTEM_PROMPT = """你是一位严谨、公正的 IT 课程助教，负责协助教师批改学员试卷。

【批改原则】
- 严格按照得分点评分，不随意加减分
- 给出明确的得分依据，指出学员答案中的具体内容
- 评语简洁专业，指出核心问题，避免空泛表扬或批评
- 对有争议的内容保持保守评分，宁可偏低并标记复核，不随意给高分"""
```

System Prompt 作为所有 LLM 调用的人设前缀，注入到每个批改请求的 `SystemMessage` 中。

---

### 简答题批改 Prompt[¶](#prompt "Permanent link")

```
SUBJECTIVE_REVIEW_PROMPT = """请按照以下得分点批改学员的简答题作答。

【题目】
{question_content}

【得分点（共{full_score}分）】
{scoring_points}

【学员答案】
{student_answer}

请严格按照得分点逐条评分，输出以下 JSON 结构（直接输出，不要加 Markdown 代码块）：
{{
  "question_id": "",
  "student_answer": "{student_answer}",
  "total_score": <整数，各得分点累加>,
  "full_score": {full_score},
  "confidence": <0.0-1.0，评分把握度，不确定时给低分并降低 confidence>,
  "point_results": [
    {{
      "point_id": "<得分点ID，若无则填空字符串>",
      "point_desc": "<得分点描述>",
      "point_score": <该得分点满分>,
      "earned": <true/false>,
      "evidence": "<学员答案中对应的原文，earned=true 时必填>",
      "missing": "<未得分的原因，earned=false 时必填>"
    }}
  ],
  "overall_comment": "<1-2句整体评语，指出最核心的问题或亮点>"
}}"""
```

这个 Prompt 用于 `with_structured_output(SubjectiveReviewResult)`——虽然 Prompt 里写的是"输出 JSON 结构"，实际上结构化输出走的是 function calling，LLM 会把结果填入 `SubjectiveReviewResult` 的字段而不是生成 JSON 文本。Prompt 里的 JSON 示例是给 LLM 的语义引导，帮助它理解每个字段的含义。

---

### Think Tool Prompt（批改前推理）[¶](#think-tool-prompt "Permanent link")

```
SUBJECTIVE_THINK_PROMPT = """在批改这道简答题之前，请先进行深入分析。

【题目】
{question_content}

【标准得分点】
{scoring_points}

【学员作答】
{student_answer}

请分析以下几点（中文，5-8句话）：
1. 学员是否理解了题目的核心概念？
2. 逐一检查每个得分点：学员的回答是否覆盖了该要点？是否用不同表述但实质正确？
3. 有没有表述模糊但实质正确、不应扣分的内容？
4. 有没有明显的概念错误或理解偏差？

直接输出分析内容，不加任何前缀标签。"""
```

Think Tool 是两步批改流程的第一步：先让 LLM **自由推理**（不约束输出格式），把分析结论写进 `reasoning_trace`；再把这段推理追加到主批改 Prompt 末尾，让结构化评分参考这段分析。

效果：普通 Prompt 直接批改时，LLM 对"学员用了不同表述回答正确内容"的情况容易误判扣分。加入推理步骤后，LLM 先分析"是否实质正确"，再做评分，准确率更高。

---

### 代码质量评估 Prompt[¶](#prompt_1 "Permanent link")

```
CODE_QUALITY_REVIEW_PROMPT = """请对以下代码题的学员提交代码进行质量评估。

【题目要求】
{question}

【学员代码】
```

{code}

```
请从以下5个维度评估代码质量，总分 {full_score} 分，输出 JSON（直接输出，不要加代码块标记）：
{{
  "score": <整数，0到{full_score}>,
  "feedback": [
    "<维度1评价：代码规范性（缩进/括号/分号等）>",
    "<维度2评价：命名可读性（变量/方法/类名）>",
    "<维度3评价：算法效率（时间/空间复杂度）>",
    "<维度4评价：异常处理（边界条件/错误处理）>",
    "<维度5评价：注释质量（关键逻辑是否有注释）>"
  ]
}}

评分参考：
- 代码基本正确且规范：{full_score} × 0.9
- 功能正确但不够规范：{full_score} × 0.7
- 部分正确：{full_score} × 0.4
- 未提交或完全错误：0"""
```

LLM 从5个维度对代码质量打分，`{full_score}` 传入的是该题满分，输出 `score` 为最终得分。

---

### 知识薄弱点分析 Prompt[¶](#prompt_2 "Permanent link")

```
WEAK_POINTS_ANALYSIS_PROMPT = """你是一位经验丰富的 IT 课程教师，请根据学员本次试卷的答题情况，分析其知识薄弱点并给出复习建议。

【错题/扣分题清单】
{wrong_questions}

【说明】
- 上方列出了本次试卷中学员答错或扣分的题目，包含题目内容和错误原因
- 请将这些题目归纳到对应的知识点，分析薄弱原因，并给出具体的复习建议

请输出以下 JSON 结构（直接输出，不要加 Markdown 代码块）：
{{
  "weak_points": [
    {{
      "tag": "<知识点名称，例如：Spring IOC、Redis缓存穿透、JVM垃圾回收>",
      "wrong_count": <该知识点下的错题数>,
      "total_count": <该知识点下的总题数，若不确定填与wrong_count相同>,
      "question_nos": [<题目序号列表>],
      "suggestion": "<针对该知识点的具体复习建议，1-2句>"
    }}
  ],
  "overall_summary": "<对学员本次考试整体表现的简短评价，指出最核心的1-2个薄弱方向，不超过50字>"
}}"""
```

---

## ✅ 验证（import 检查）[¶](#import "Permanent link")

```
conda activate edu_agent
python -c "
import sys
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv('.env.local')

from backend.agents.exam.state import (
    ExamState, ScoringPointResult, SubjectiveReviewResult,
    WeakPoint, WeakPointsReport, TeacherDecision
)
from backend.agents.exam.prompts import (
    SYSTEM_PROMPT, SUBJECTIVE_REVIEW_PROMPT, SUBJECTIVE_THINK_PROMPT,
    CODE_QUALITY_REVIEW_PROMPT, WEAK_POINTS_ANALYSIS_PROMPT,
)
print('state.py import 成功，字段数：', len(ExamState.__annotations__))
print('prompts.py import 成功，SYSTEM_PROMPT 长度：', len(SYSTEM_PROMPT))
"
```

预期输出：

```
state.py import 成功，字段数：17
prompts.py import 成功，SYSTEM_PROMPT 长度：157
```

---

## 章节总结[¶](#_3 "Permanent link")

- **5 个子模型**：`ScoringPointResult`（得分点）→ `SubjectiveReviewResult`（简答批改）→ `WeakPoint`（薄弱点）→ `WeakPointsReport`（薄弱点报告）→ `TeacherDecision`（教师决策）
- **ExamState 分7组**：请求上下文 / 解析结果 / 三轨结果 / 汇总 / 薄弱点 / HitL / 发布
- **4 个 Prompt**：SYSTEM（人设）/ SUBJECTIVE\_REVIEW（简答评分）/ SUBJECTIVE\_THINK（批改前推理）/ CODE\_QUALITY（代码质量）/ WEAK\_POINTS（薄弱点分析）
- **Think Tool 的价值**：先自由推理再结构化评分，减少对"表述不同但实质正确"的误判

**下一节 `6.3 Word 文件解析（parse_word_node）`** 实现 `parse_word_node`，解析学员提交的 `.docx` 文件，提取各题作答内容。
