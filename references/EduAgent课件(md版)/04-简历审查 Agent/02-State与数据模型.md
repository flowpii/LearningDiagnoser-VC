---
title: 4.2 State 与数据模型（state.py） - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 02-State与数据模型.html
---

# 4.2 State 与数据模型（state.py）[¶](#42-state-statepy "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解为什么 Agent 开发要"先定义数据长什么样"
- 掌握用 Pydantic 定义 LLM 结构化输出的目标 Schema（含嵌套模型）
- 理解 `Field(description=...)` 如何"指挥"大模型提取
- 写出贯穿全程的 `ResumeState`
- 写完即测：构建模型、`model_dump`、校验

> 📁 **本节要创建的文件**：
>
> | 文件路径 | 作用 | 进度 |
> | --- | --- | --- |
> | `backend/agents/resume/state.py` | State 与所有 Pydantic 数据模型 | 🔨 本节创建 |

---

## 4.2.1 为什么先定义数据模型[¶](#421 "Permanent link")

构建一个 Agent，最好的起点是\*\*先把"数据长什么样"定下来\*\*。原因有二：

1. **每一步 LLM 的产出都是结构化数据**。回顾 4.1 的流水线——提取结构化简历、六维度评分、问题清单、整体评价，每一步 LLM 都不是吐自由文本，而是吐一个\*\*严格的对象\*\*。这些对象的"模板"就是 Pydantic 模型（回顾 2.3 的 `with_structured_output`：你给它一个 Pydantic 类，它就保证按这个结构返回）。
2. **State 是贯穿全程的"工单"**。8 个节点共享一份 `ResumeState`，前面的节点把结果填进去、后面的节点读出来用。先把这张工单的字段定清楚，后面写节点就有据可依。

所以本节就是定义两类东西：**① 各步 LLM 输出的 Schema**（提取/评分/诊断/评价），**② 主 State**（`ResumeState`）。

---

## 4.2.2 结构化提取模型[¶](#422 "Permanent link")

简历提取的目标是把一段纯文本，变成一个层次清晰的对象。先定义几个"零件"模型——教育、项目、工作经历，再组装成完整的 `ResumeStructured`。

```
class EducationItem(BaseModel):       # 单条教育经历
    school:   str = Field(description="学校名称")
    major:    str = Field(description="专业名称")
    degree:   str = Field(description="学历：本科/专科/硕士等")
    duration: str = Field(description="在校时间，如 2020.09 - 2024.06")
    gpa:      str = Field(default="", description="GPA 或成绩（可选）")
```

两个关键点：

- **`Field(description=...)` 不只是注释，它会被发给大模型**。`with_structured_output` 在底层把这些描述变成 Function Calling 的参数说明，**等于在告诉 LLM"这个字段该填什么"**。所以描述写得越清楚，提取越准。
- **`default=""` / `default_factory=list`** 表示可选字段：LLM 提取不到时用默认值（空串/空列表），不会报错。`default_factory=list` 用于列表类型（不能直接写 `default=[]`，那会让所有实例共享同一个列表，是 Python 的经典坑）。

`ProjectItem`、`WorkItem` 同理。最后 `ResumeStructured` 把它们组装起来——它就是 `extract_structured` 节点的输出目标。

---

## 4.2.3 评审、诊断、评价模型[¶](#423 "Permanent link")

后面三步的输出也各有一个 Schema：

- **`DimensionScore`（单维度评分）**：注意 `dimension`/`weight` 给了默认值且注释写着"代码层覆盖"——意思是\*\*维度名和权重由我们的代码填\*\*（来自 4.5 的 `SIX_DIMENSIONS` 表），不需要 LLM 操心，LLM 只管打 `score`、列 `issues`、给 `suggestions`。
- **`IssueItem`（单条问题）+ `IssueList`（列表包装）**：这里有个\*\*重要技巧\*\*——`with_structured_output` 要求顶层是一个\*\*对象\*\*，不能直接是一个"裸列表"。所以我们不能让 LLM 直接返回 `list[IssueItem]`，而要包一层 `IssueList { items: list[IssueItem] }`。这是用结构化输出生成"列表"时的常见做法。
- **`ResumeSummary`（整体评价）**：亮点、核心改进、综合评语、匹配度。

---

## 4.2.4 主 State：ResumeState[¶](#424-stateresumestate "Permanent link")

最后是贯穿全程的 `ResumeState`（一个 `TypedDict`）。它的字段按"数据流阶段"分组，正好对应 4.1 那张表里各节点的产出：

- **请求上下文**：`messages`（用 `add_messages`，回顾 2.4）、`student_id`、`review_id`、`pdf_local_path` 等；
- **解析中间结果**：`raw_text`、`page_count`；
- **结构化结果**：`structured`；
- **评审结果**：`dimension_scores`、`weighted_score`；
- **问题/评价**：`issues`、`summary`；
- **降级标记**：`fallback_used`、`structured_output`。

注意这里有个对照关系：**State 里存的是 `dict`（如 `structured: Optional[dict]`），而不是 Pydantic 对象**。因为节点里 LLM 返回 Pydantic 对象后，会调 `.model_dump()` 转成普通字典再存进 State——这样整个 State 都是可 JSON 序列化的普通数据，方便存库和传输。

---

## 4.2.5 完整代码：`backend/agents/resume/state.py`[¶](#425-backendagentsresumestatepy "Permanent link")

```
# backend/agents/resume/state.py

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages      # 消息列表的「追加」合并器（回顾 2.4 拓展）
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field


# ──────────────────────────────────────────────────────────────
# 一、结构化提取结果（LLM Function Calling 的输出目标）
# ──────────────────────────────────────────────────────────────

class EducationItem(BaseModel):
    """单条教育经历。"""
    school:   str = Field(description="学校名称")          # description 会发给 LLM，指导它提取
    major:    str = Field(description="专业名称")
    degree:   str = Field(description="学历：本科/专科/硕士等")
    duration: str = Field(description="在校时间，如 2020.09 - 2024.06")
    gpa:      str = Field(default="", description="GPA 或成绩（可选）")  # 可选字段，提取不到给空串


class ProjectItem(BaseModel):
    """单条项目经历。"""
    name:        str       = Field(description="项目名称")
    role:        str       = Field(description="担任角色，如：后端开发/全栈/负责人")
    duration:    str       = Field(description="项目时间，如 2023.06 - 2023.12")
    tech_stack:  list[str] = Field(description="使用的技术栈列表，如 [Spring Boot, MySQL, Redis]")
    description: str       = Field(description="项目描述原文（保留原始表述）")
    # default_factory=list：列表默认值必须用工厂函数，不能写 default=[]（会被所有实例共享，经典坑）
    highlights:  list[str] = Field(default_factory=list, description="量化亮点句子列表（含数字的句子）")


class WorkItem(BaseModel):
    """单条工作/实习经历。"""
    company:     str       = Field(description="公司名称")
    position:    str       = Field(description="职位名称")
    duration:    str       = Field(description="工作时间")
    tech_stack:  list[str] = Field(default_factory=list, description="涉及技术栈")
    description: str       = Field(description="工作内容原文")


class ResumeStructured(BaseModel):
    """简历结构化提取结果（完整 Schema）——extract_structured 节点的输出目标。"""
    # 基本信息
    name:            str  = Field(description="姓名")
    phone:           str  = Field(default="", description="手机号")
    email:           str  = Field(default="", description="邮箱")
    target_position: str  = Field(default="", description="求职意向岗位")
    # 教育经历（按时间倒序）
    education:       list[EducationItem] = Field(default_factory=list)
    # 技能
    skills_raw:      str       = Field(default="", description="技能栏原始文本")
    skills_list:     list[str] = Field(default_factory=list, description="解析后的技术标签列表")
    # 项目经历
    projects:        list[ProjectItem] = Field(default_factory=list)
    # 工作/实习经历
    work_experience: list[WorkItem] = Field(default_factory=list)
    # 其他
    certificates:    list[str] = Field(default_factory=list, description="证书列表")
    self_intro:      str       = Field(default="", description="个人简介/自我评价原文")


# ──────────────────────────────────────────────────────────────
# 二、六维度评审结果
# ──────────────────────────────────────────────────────────────

class DimensionScore(BaseModel):
    """单个评审维度结果。"""
    # dimension/weight 由代码层填（来自 4.5 的 SIX_DIMENSIONS），LLM 不用管，给默认值即可
    dimension:   str       = Field(default="", description="维度名称（代码层覆盖，LLM 可留空）")
    score:       int       = Field(description="得分 0-100")               # LLM 真正要给的
    weight:      float     = Field(default=0.0, description="权重（代码层覆盖，LLM 可填 0）")
    issues:      list[str] = Field(default_factory=list, description="该维度问题列表")
    suggestions: list[str] = Field(default_factory=list, description="改进建议列表")


class IssueItem(BaseModel):
    """单条诊断问题。"""
    priority:    str = Field(description="优先级：high / medium / low")
    dimension:   str = Field(description="所属维度")
    description: str = Field(description="问题描述（1句话）")
    location:    str = Field(description="问题在简历中的定位，如：项目经历-电商系统-第2句")
    suggestion:  str = Field(description="具体修改建议（可操作）")


class IssueList(BaseModel):
    """IssueItem 列表的包装类。
    为什么要包一层：with_structured_output 要求顶层是「对象」而非「裸列表」，
    所以不能直接让 LLM 返回 list[IssueItem]，要包成 {items: [...]}。"""
    items: list[IssueItem]


class ResumeSummary(BaseModel):
    """简历整体评价——generate_summary 节点的输出目标。"""
    highlights:        list[str] = Field(description="2-3 条核心亮点")
    core_improvements: list[str] = Field(description="2-3 条最重要的改进方向")
    overall_comment:   str       = Field(description="1-2 句综合评语")
    fit_assessment:    str       = Field(description="对目标岗位的匹配度评估（1句话）")


# ──────────────────────────────────────────────────────────────
# 三、主 State（贯穿 8 个节点的「工单」）
# ──────────────────────────────────────────────────────────────

class ResumeState(TypedDict):
    """简历审查 Agent 完整 State。字段按数据流阶段分组，对应各节点的产出。"""

    # ── 请求上下文 ──
    messages:       Annotated[list[BaseMessage], add_messages]  # 对话消息（追加合并）
    student_id:     str
    tenant_id:      str
    review_id:      str        # resume_reviews 表的 UUID
    pdf_minio_path: str        # 对象存储路径（本地模式留空，遗留字段）
    pdf_local_path: str        # 本地临时文件路径（真正用的）

    # ── 解析中间结果 ──
    raw_text:       str        # extract_text 产出：PDF 全文
    page_count:     int        # PDF 页数

    # ── 结构化提取结果 ──
    structured:     Optional[dict]   # extract_structured 产出：ResumeStructured.model_dump()

    # ── 六维度评审结果 ──
    dimension_scores: list[dict]     # run_six_dimensions 产出：六维度各一条
    weighted_score:   float          # 加权综合得分 0-100

    # ── 逐条问题诊断 ──
    issues:          list[dict]      # diagnose_issues 产出：IssueItem 列表，按优先级排序

    # ── 整体评价 ──
    summary:         Optional[dict]  # generate_summary 产出：ResumeSummary.model_dump()

    # ── 降级标记 ──
    fallback_used:    bool
    structured_output: Optional[dict]


# ──────────────────────────────────────────────────────────────
# 模块自测：构建模型、model_dump、校验（不依赖大模型/数据库）
# ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from pydantic import ValidationError

    # ① 嵌套构建一份结构化简历，并 dump 成字典
    r = ResumeStructured(
        name="张三", target_position="后端开发",
        education=[EducationItem(school="某大学", major="计算机", degree="本科", duration="2020.09-2024.06")],
        skills_list=["Java", "Spring Boot", "MySQL"],
        projects=[ProjectItem(name="电商系统", role="后端", duration="2023.06-2023.12",
                              tech_stack=["Spring Boot", "Redis"], description="做了下单与库存")],
    )
    d = r.model_dump()
    print("① 结构化简历 name:", d["name"], "| 项目数:", len(d["projects"]),
          "| 第一个项目技术栈:", d["projects"][0]["tech_stack"])

    # ② 维度评分：dimension/weight 留默认，LLM 只给 score
    ds = DimensionScore(score=85, issues=["缺少量化数据"], suggestions=["补充QPS/DAU"])
    print("② 维度评分 score:", ds.score, "| dimension(默认空):", repr(ds.dimension), "| weight(默认):", ds.weight)

    # ③ IssueList 包装
    il = IssueList(items=[IssueItem(priority="high", dimension="项目深度",
                                    description="项目描述空洞", location="项目-电商-第2句", suggestion="补充技术难点")])
    print("③ IssueList 条数:", len(il.items), "| 第一条优先级:", il.items[0].priority)

    # ④ 校验：缺必填字段会报错
    try:
        EducationItem(school="只有学校")   # 缺 major/degree/duration
    except ValidationError as e:
        print("④ 缺必填字段校验:", e.error_count(), "个错误（major/degree/duration 必填）")
```

---

## 4.2.6 ✅ 测试 state.py[¶](#426-statepy "Permanent link")

直接运行模块自测（在项目根目录，确保能 import 到 `backend`）：

```
python -m backend.agents.resume.state
```

实际输出：

```
① 结构化简历 name: 张三 | 项目数: 1 | 第一个项目技术栈: ['Spring Boot', 'Redis']
② 维度评分 score: 85 | dimension(默认空): '' | weight(默认): 0.0
③ IssueList 条数: 1 | 第一条优先级: high
④ 缺必填字段校验: 3 个错误（major/degree/duration 必填）
```

四点都验证了模型设计的关键：

- **①** 嵌套模型能正常构建、`model_dump()` 转成纯字典（这正是节点里存进 State 的形式）；
- **②** `dimension`/`weight` 默认留空，等代码层填（呼应"LLM 只管打分"的设计）；
- **③** `IssueList` 包装正常（顶层对象 + items 列表）；
- **④** 必填字段缺失会被 Pydantic 拦下——这正是结构化输出"格式有保证"的底气。

---

## 章节总结[¶](#_2 "Permanent link")

本节我们定义了简历 Agent 的全部数据模型：

- **先定义数据**：每步 LLM 输出都有一个 Pydantic Schema 作为目标，State 是贯穿全程的工单。
- **结构化提取模型**：`ResumeStructured` + 教育/项目/工作子项；`Field(description=...)` 直接指导 LLM 提取；`default_factory=list` 处理可选列表。
- **评审/诊断/评价模型**：`DimensionScore`（维度名/权重由代码填）、`IssueList`（包装裸列表的技巧）、`ResumeSummary`。
- **主 State**：`ResumeState`，字段按数据流分组、存 `dict` 而非对象（便于序列化）。
- **测试**：模块自测验证了构建、`model_dump`、校验。

下一节 `4.3 提示词`，我们写 `prompts.py`——指挥大模型完成提取、六维度评分、诊断、评价的"剧本"，并理解评分标准是怎么设计的。
