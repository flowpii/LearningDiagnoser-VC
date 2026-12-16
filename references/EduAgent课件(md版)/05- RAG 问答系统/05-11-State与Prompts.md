---
title: 5.11 State 与 Prompts - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-11-State与Prompts.html
---

# 5.11 State 与 Prompts[¶](#511-state-prompts "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解 LangGraph 为什么用 TypedDict 定义 State，以及 `add_messages` reducer 的追加语义
- 掌握 QAState 五组字段的职责划分，理解每个字段由哪个节点读写
- 实现七个 Prompt 模板，理解各自对应的触发场景和占位变量

> 💡 **本节写两个文件：** `agents/qa/state.py` 和 `agents/qa/prompts.py`。这两个文件是 QA Agent 所有节点共享的"契约"——节点之间通过 State 传递数据，通过 Prompts 生成文本。

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/qa/state.py` | 🆕 新建 | QAState TypedDict，LangGraph 图的完整状态定义 |
| `backend/agents/qa/prompts.py` | 🆕 新建 | 七个 Prompt 模板字符串 |

---

## 5.11.1 为什么 State 用 TypedDict[¶](#5111-state-typeddict "Permanent link")

LangGraph 的 `StateGraph` 要求 State 必须是 `TypedDict`，不能用 `dataclass` 或 Pydantic `BaseModel`。原因有三：

**① LangGraph 需要在运行时做 schema 检查和 reducer 合并**

LangGraph 读取 TypedDict 的字段注解（`__annotations__`）来决定哪些字段有 reducer、哪些字段直接覆盖。Pydantic/dataclass 的元数据结构不同，LangGraph 无法直接解析。

**② `add_messages` reducer 语义：追加而非覆盖**

```
from typing import Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

messages: Annotated[list[BaseMessage], add_messages]
```

`Annotated[list[BaseMessage], add_messages]` 告诉 LangGraph：当某个节点返回 `{"messages": [new_msg]}` 时，**把 `new_msg` 追加到已有列表**，而不是替换整个列表。没有 `Annotated` 的字段默认覆盖（最新值覆盖旧值）。

**③ 所有节点共享同一个 State 实例**

LangGraph 图执行时，State 在节点之间流动。节点只需返回自己修改的字段，其他字段保持不变。TypedDict 的轻量特性使这个合并过程高效且可预期。

---

## 5.11.2 QAState 五组字段[¶](#5112-qastate "Permanent link")

```
# backend/agents/qa/state.py

from typing import Annotated, Optional
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class QAState(TypedDict):
    """
    智能问答 Agent 的完整状态定义。
    所有节点通过读写此 State 进行数据传递。
    """

    # ── ① 消息历史（LangGraph 核心，add_messages reducer）────────
    # 节点每次返回 messages 时自动追加，不覆盖历史
    messages: Annotated[list[BaseMessage], add_messages]

    # ── ② 请求上下文（Orchestrator 注入，节点只读）───────────────
    student_id:  str            # 学员 ID
    tenant_id:   str            # 租户 ID（Milvus / DB 多租户隔离）
    session_id:  str            # 会话 ID（用于构造 thread_id）
    course_id:   Optional[str]  # 课程 ID，限制检索范围；None = 全库检索

    # ── ③ Query 处理中间结果──────────────────────────────────────
    original_query:    str         # 用户原始输入，全程不变
    query_type:        str         # GENERAL / PRECISE / VAGUE / BROAD
    rewritten_queries: list[str]   # BROAD 分支：Multi-Query 改写后的子 Query 列表
    hyde_document:     Optional[str]  # VAGUE 分支：HyDE 生成的假设文档文本

    # ── ④ 检索与精排结果─────────────────────────────────────────
    # retrieve() 内部已处理 BGE-M3 编码，State 无需存储中间向量
    ranked_chunks:      list[dict]   # BGEReranker 精排后的 Top-K chunk
    confidence:         float        # 精排置信度 [0, 1]
    is_high_confidence: bool         # confidence >= 0.75
    web_search_results: list[dict]   # Web Search MCP 返回结果（低置信度时填充）

    # ── ⑤ 生成结果 & 控制标记──────────────────────────────────────
    answer:            str           # 最终回答文本
    sources:           list[str]     # 来源标注列表（高置信度 RAG 时填充）
    answer_mode:       str           # "rag" / "llm_direct"
    existing_summary:  Optional[str] # 当前会话的历史摘要（从 DB 读取）
    should_summarize:  bool          # 是否触发摘要压缩
    enable_web_search: bool          # True = 低置信度时先走 Web Search 再兜底
    fallback_used:     bool          # 是否触发了降级处理
    structured_output: Optional[dict]  # 传给 Orchestrator 的结构化数据
```

---

## 5.11.3 字段与节点的对应关系（预览）[¶](#5113 "Permanent link")

| 字段 | 写入节点 | 读取节点 |
| --- | --- | --- |
| `messages` | 所有节点（追加） | 所有节点 |
| `original_query` | 入口节点（classify） | 所有节点 |
| `query_type` | classify 节点 | retrieve 节点、generate 节点 |
| `rewritten_queries` | `multi_query_rewrite` 节点 | retrieve 节点 |
| `hyde_document` | `hyde_generate` 节点 | retrieve 节点 |
| `ranked_chunks` / `confidence` | rerank 节点 | generate 节点 |
| `web_search_results` | `web_search` 节点 | generate 节点 |
| `answer` / `sources` | generate 节点 | API 层返回给前端 |
| `existing_summary` | `classify_query` 节点（读 DB） | generate 节点 |
| `should_summarize` | generate 节点 | generate 节点（触发压缩） |

---

## 5.11.4 七个 Prompt 模板[¶](#5114-prompt "Permanent link")

```
# backend/agents/qa/prompts.py

# ──────────────────────────────────────────────────────────────
# ① 系统提示（所有生成节点共用，注入为 SystemMessage）
# ──────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """你是 EduAgent 智能助教，专门辅助 IT 培训课程的学员学习。

【你的角色】
- 解答学员关于课程内容的技术问题
- 语言风格：友善、专业、简洁；适合有一定基础的成年学习者
- 回答长度：视问题复杂度适当调整，不过度展开，不简单敷衍

【回答规范】
- 代码示例使用 Markdown 代码块（```语言名 ... ```）
- 涉及原理时先给结论，再给解释
- 如果问题包含明显错误理解，先纠正再解答
- 不编造不确定的信息，不确定时明确说明"""


# ──────────────────────────────────────────────────────────────
# ② RAG 策略判断（分类节点：LLM 二次确认后选择检索策略）
# ──────────────────────────────────────────────────────────────

RAG_STRATEGY_PROMPT = """判断以下学员问题应采用哪种检索策略。

【策略定义】
PRECISE：问题表达明确，含具体技术点，可直接向量检索。
         例："Redis ZSet 的底层数据结构是什么" / "项目里 LSTM 那层怎么定义的"

VAGUE  ：问题模糊，只给出宽泛意图，直接检索效果差，需先生成假设文档扩充语义再检索（HyDE）。
         例："解释一下" / "我没太懂这块" / "能说说吗"

BROAD  ：问题范围过宽或极度简短（≤5字），需拆成多个子问题并行检索扩大召回（Multi-Query）。
         例："没懂" / "讲讲微服务" / "项目怎么做"

【学员问题】
{query}

只输出一个词：PRECISE 或 VAGUE 或 BROAD"""


# ──────────────────────────────────────────────────────────────
# ③ HyDE：假设文档生成（VAGUE 分支）
# ──────────────────────────────────────────────────────────────

HYDE_PROMPT = """你是一位 IT 培训助教。请根据以下对话上下文，推断学员想问的具体技术问题，
并生成一段高质量的技术文档片段作为假设性回答。

【对话上下文（最近几轮）】
{history}

【学员当前输入】
{query}

请直接输出一段专业的技术文档内容（150-300字），不要包含"假设"或"可能"等不确定语气。
输出格式：纯文本，可包含代码块。"""


# ──────────────────────────────────────────────────────────────
# ④ Multi-Query 改写（BROAD 分支）
# ──────────────────────────────────────────────────────────────

MULTI_QUERY_REWRITE_PROMPT = """你是一位教学助手，负责将学员模糊的问题改写为多个具体的技术问题。

【上一轮 AI 回答内容（供参考，推断"没懂"指的是什么）】
{last_answer}

【学员当前输入】
{query}

请将学员的问题改写为 3-5 个具体、独立的技术问题，每行一个。
要求：
- 每个问题独立完整，可以单独搜索
- 覆盖不同角度（是什么 / 为什么 / 怎么用 / 和什么区别）
- 不要编号，直接输出问题文本

输出示例：
Spring IOC 容器的核心作用是什么？
IOC 和 DI 的区别是什么？
Spring 如何通过注解实现依赖注入？"""


# ──────────────────────────────────────────────────────────────
# ⑤ RAG 回答生成（高置信度，严格基于知识库内容）
# ──────────────────────────────────────────────────────────────

RAG_ANSWER_PROMPT = """请基于以下课程知识库内容，回答学员的问题。

【知识库参考内容】
{context}

【学员问题】
{query}

【回答要求】
1. 严格基于参考内容回答，不要引入参考内容之外的信息
2. 如果参考内容不足以完整回答问题，明确说明哪些部分来自参考内容，哪些是补充说明
3. 代码示例保持原样，不要修改
4. 回答简洁清晰，直接切入要点"""


# ──────────────────────────────────────────────────────────────
# ⑥ LLM 直答生成（低置信度兜底，知识库命中率不足时使用）
# ──────────────────────────────────────────────────────────────

DIRECT_ANSWER_PROMPT = """请根据你的知识回答以下技术问题。

【学员问题】
{query}

【回答要求】
1. 基于通用技术知识回答，不要声称来自课程资料
2. 如果不确定，明确说明不确定的部分
3. 回答简洁准确，代码示例使用代码块格式"""


# ──────────────────────────────────────────────────────────────
# ⑦ 通用问题直答（query_type=GENERAL，跳过 RAG，无需检索）
# ──────────────────────────────────────────────────────────────

GENERAL_ANSWER_PROMPT = """你是 EduAgent 智能助教，专门辅助 IT 培训课程的学员学习。

【当前时间】{current_time}

【学员问题】
{query}

{web_context}【历史对话（最近几轮）】
{history}

请直接回答学员的问题。
- 语言友善、简洁
- 如果问题涉及时间/日期，直接根据【当前时间】作答
- 如果提供了【Web 搜索结果】，优先基于搜索结果回答，并在回答末尾注明信息来源"""
```

---

## 5.11.5 七个 Prompt 的触发场景与占位变量[¶](#5115-prompt "Permanent link")

| Prompt | 触发条件 | 占位变量 | 注入方式 |
| --- | --- | --- | --- |
| `SYSTEM_PROMPT` | 所有生成节点 | 无 | `SystemMessage(SYSTEM_PROMPT)` |
| `RAG_STRATEGY_PROMPT` | query\_type 初步确认为 RAG 后 | `{query}` | LLM 调用，只输出一个词 |
| `HYDE_PROMPT` | query\_type = VAGUE | `{history}` `{query}` | LLM 调用，生成假设文档 |
| `MULTI_QUERY_REWRITE_PROMPT` | query\_type = BROAD | `{last_answer}` `{query}` | LLM 调用，输出多行问题 |
| `RAG_ANSWER_PROMPT` | is\_high\_confidence = True | `{context}` `{query}` | LLM 调用，生成最终答案 |
| `DIRECT_ANSWER_PROMPT` | is\_high\_confidence = False | `{query}` | LLM 调用，通用知识兜底 |
| `GENERAL_ANSWER_PROMPT` | query\_type = GENERAL | `{current_time}` `{query}` `{web_context}` `{history}` | LLM 调用，跳过 RAG |

**`{web_context}` 的空值处理：**

```
# generate 节点里的填充逻辑（预览，下一节实现）
if state["web_search_results"]:
    snippets = "\n".join(
        f"- {r['title']}：{r['snippet']}" for r in state["web_search_results"]
    )
    web_context = f"【Web 搜索结果】\n{snippets}\n\n"
else:
    web_context = ""   # 空字符串，模板里 {web_context} 自然消失，不留多余空行
```

**`SYSTEM_PROMPT` 为什么单独提取：**

生成节点构造消息时，把 `SYSTEM_PROMPT` 作为 `SystemMessage` 放在消息列表最前面，而不是嵌入每个 Prompt 模板里。这样：
- 修改角色人格只改一处
- 各 Prompt 模板专注于具体任务指令，不重复系统角色描述

```
# 节点里的典型用法（预览）
from langchain_core.messages import SystemMessage, HumanMessage
from backend.agents.qa.prompts import SYSTEM_PROMPT, RAG_ANSWER_PROMPT

messages = [
    SystemMessage(content=SYSTEM_PROMPT),
    HumanMessage(content=RAG_ANSWER_PROMPT.format(
        context=context_text,
        query=state["original_query"],
    )),
]
response = await llm.ainvoke(messages)
```

---

## ✅ 验证[¶](#_3 "Permanent link")

`state.py` 和 `prompts.py` 都是纯 Python 定义，不依赖任何运行时服务，直接 import 验证：

```
conda activate edu_agent
cd /path/to/EduAgent
python -c "
from backend.agents.qa.state import QAState
from backend.agents.qa.prompts import (
    SYSTEM_PROMPT, RAG_STRATEGY_PROMPT, HYDE_PROMPT,
    MULTI_QUERY_REWRITE_PROMPT, RAG_ANSWER_PROMPT,
    DIRECT_ANSWER_PROMPT, GENERAL_ANSWER_PROMPT,
)
print('QAState 字段数：', len(QAState.__annotations__))
print('RAG_STRATEGY_PROMPT 占位符：', [s for s in ['query'] if '{'+s+'}' in RAG_STRATEGY_PROMPT])
print('GENERAL_ANSWER_PROMPT 占位符：', [s for s in ['current_time','query','web_context','history'] if '{'+s+'}' in GENERAL_ANSWER_PROMPT])
print('全部 import 成功')
"
```

预期输出：

```
QAState 字段数：21
RAG_STRATEGY_PROMPT 占位符：['query']
GENERAL_ANSWER_PROMPT 占位符：['current_time', 'query', 'web_context', 'history']
全部 import 成功
```

---

## 章节总结[¶](#_4 "Permanent link")

- **TypedDict + add\_messages**：LangGraph State 的固定写法；`add_messages` reducer 保证消息追加而非覆盖；其他字段默认最新值覆盖
- **五组字段职责清晰**：上下文（只读）→ Query 处理 → 检索精排 → 生成控制；无需存储中间向量（`retrieve()` 已封装）
- **七个 Prompt 各司其职**：`SYSTEM_PROMPT` 全局注入；策略判断、HyDE、Multi-Query 各对应一种 Query 分支；RAG / Direct / General 对应三种生成路径
- **`{web_context}` 空字符串技巧**：无 Web 结果时传空串，模板自然折叠，不需要 if/else 分支 Prompt

**下一节 `5.12 节点①：分类、HyDE、Multi-Query`** 实现 `nodes.py` 的前三个节点：`classify_node`（三层分类）、`hyde_node`（假设文档生成）、`multi_query_node`（子 Query 改写）。
