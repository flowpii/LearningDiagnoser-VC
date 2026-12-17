---
title: 5.15 图装配（graph.py） - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-15-图装配graph.html
---

# 5.15 图装配（graph.py）[¶](#515-graphpy "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解 LangGraph `StateGraph` 的三种边（固定边 / 条件边 / 条件边+映射表）的使用时机
- 掌握三个路由函数的设计逻辑，理解 `web_search` 节点被两条路径共用的处理方式
- 实现 `build_qa_graph()`，将 10 个节点连接成完整的可运行图

> 💡 **本节新建 `graph.py`**，是 QA Agent 的最后一个文件，完成后整个 Agent 可以端到端运行。

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/qa/graph.py` | 🆕 新建 | 图装配与编译 |

---

## 5.15.1 完整图结构[¶](#5151 "Permanent link")

```
START
  │
  ▼
classify_query ──────────────────────────────────────────────────────────┐
  │ GENERAL                                                               │
  ├──────────────────────► generate_general ──► save_memory ──► END      │
  │ GENERAL_WEB                                                           │
  ├──────────────────────► web_search ─────────────────────────────────┐ │
  │ PRECISE                                                             │ │
  ├──────────────────────► retrieve ◄──────────────────────────────┐   │ │
  │ VAGUE                                 ▲                         │   │ │
  ├──────────────────────► hyde_generate ─┘                         │   │ │
  │ BROAD                                                            │   │ │
  └──────────────────────► multi_query_rewrite ─────────────────────┘   │ │
                                                                         │ │
                           retrieve                                       │ │
                             │ high                                       │ │
                             ├──────────────► generate_rag ──► save_memory ──► END
                             │ low_web                                    │
                             ├──────────────► web_search ────────────────┘
                             │ low_direct          │ query_type=GENERAL
                             │                     ├──────────────► generate_general ──► save_memory ──► END
                             │                     │ 其余
                             │                     └──────────────► generate_direct
                             │                                           │
                             └──────────────► generate_direct ◄──────────┘
                                                   │
                                             enqueue_pending
                                                   │
                                             save_memory ──► END
```

整张图的两个路由决策点：

| 决策点 | 路由函数 | 分支数 |
| --- | --- | --- |
| `classify_query` 之后 | `_route_by_query_type` | 5 |
| `retrieve` 之后 | `_route_by_confidence` | 3 |
| `web_search` 之后 | `_route_after_web_search` | 2 |

---

## 5.15.2 三个路由函数[¶](#5152 "Permanent link")

```
# backend/agents/qa/graph.py

from langgraph.graph import StateGraph, START, END

from backend.agents.qa.state import QAState
from backend.agents.qa.nodes import (
    classify_query_node,
    hyde_generate_node,
    multi_query_rewrite_node,
    retrieve_node,
    generate_rag_node,
    web_search_node,
    generate_direct_node,
    generate_general_node,
    enqueue_pending_node,
    save_memory_node,
)
from backend.core.memory import get_memory_saver


def _route_by_query_type(state: QAState) -> str:
    """
    classify_query 之后的路由：根据 query_type 和 enable_web_search 分流。

    GENERAL + enable_web_search=True  → "GENERAL_WEB"：先联网再回答
    GENERAL + enable_web_search=False → "GENERAL"：直接 LLM
    PRECISE / VAGUE / BROAD           → 直接进对应检索分支
    """
    qt = state.get("query_type", "PRECISE").upper()
    if qt == "GENERAL" and state.get("enable_web_search", False):
        return "GENERAL_WEB"
    return qt


def _route_by_confidence(state: QAState) -> str:
    """
    retrieve 之后的路由：根据置信度和联网开关分流。

    is_high_confidence=True              → "high"：RAG 高质量回答
    is_high_confidence=False
      + enable_web_search=True           → "low_web"：先联网补充再直答
      + enable_web_search=False          → "low_direct"：直接 LLM 兜底
    """
    if state.get("is_high_confidence", False):
        return "high"
    if state.get("enable_web_search", False):
        return "low_web"
    return "low_direct"


def _route_after_web_search(state: QAState) -> str:
    """
    web_search 节点被两条路径共用，走完搜索后需要区分去向：
      - 来自 GENERAL_WEB 路径（query_type=GENERAL）→ generate_general
      - 来自低置信度路径                            → generate_direct
    """
    if state.get("query_type", "").upper() == "GENERAL":
        return "generate_general"
    return "generate_direct"
```

**为什么 `web_search` 要被两条路径共用？**

联网搜索的实现完全相同——都是调用 Web Search MCP，参数一致。如果为 GENERAL 和低置信度各写一个节点，代码完全重复。共用一个节点，用 `_route_after_web_search` 在出口区分去向，更简洁。

---

## 5.15.3 `build_qa_graph()` 完整实现[¶](#5153-build_qa_graph "Permanent link")

```
def build_qa_graph():
    """
    构建并编译 QA Agent 的 LangGraph 状态图。

    Returns:
        编译后的 CompiledGraph，供 API 层和 Orchestrator 调用。
    """
    builder = StateGraph(QAState)

    # ── 注册节点 ──────────────────────────────────────────────
    builder.add_node("classify_query",       classify_query_node)
    builder.add_node("hyde_generate",        hyde_generate_node)
    builder.add_node("multi_query_rewrite",  multi_query_rewrite_node)
    builder.add_node("retrieve",             retrieve_node)
    builder.add_node("generate_rag",         generate_rag_node)
    builder.add_node("web_search",           web_search_node)
    builder.add_node("generate_direct",      generate_direct_node)
    builder.add_node("generate_general",     generate_general_node)
    builder.add_node("enqueue_pending",      enqueue_pending_node)
    builder.add_node("save_memory",          save_memory_node)

    # ── 入口固定边 ────────────────────────────────────────────
    builder.add_edge(START, "classify_query")

    # ── 条件边①：Query 类型路由 ──────────────────────────────
    builder.add_conditional_edges(
        "classify_query",
        _route_by_query_type,
        {
            "GENERAL":     "generate_general",
            "GENERAL_WEB": "web_search",
            "PRECISE":     "retrieve",
            "VAGUE":       "hyde_generate",
            "BROAD":       "multi_query_rewrite",
        },
    )

    # VAGUE / BROAD 预处理完成后汇入 retrieve
    builder.add_edge("hyde_generate",       "retrieve")
    builder.add_edge("multi_query_rewrite", "retrieve")

    # ── 条件边②：置信度路由 ──────────────────────────────────
    builder.add_conditional_edges(
        "retrieve",
        _route_by_confidence,
        {
            "high":       "generate_rag",
            "low_web":    "web_search",
            "low_direct": "generate_direct",
        },
    )

    # ── 条件边③：web_search 出口路由 ─────────────────────────
    builder.add_conditional_edges(
        "web_search",
        _route_after_web_search,
        {
            "generate_general": "generate_general",
            "generate_direct":  "generate_direct",
        },
    )

    # ── 固定边：各生成节点 → 收尾节点 ────────────────────────
    builder.add_edge("generate_rag",     "save_memory")
    builder.add_edge("generate_general", "save_memory")
    builder.add_edge("generate_direct",  "enqueue_pending")
    builder.add_edge("enqueue_pending",  "save_memory")
    builder.add_edge("save_memory",      END)

    # ── 编译（绑定 MemorySaver 实现多轮记忆）────────────────
    checkpointer = get_memory_saver("qa")
    return builder.compile(checkpointer=checkpointer)
```

---

## 5.15.4 图结构要点说明[¶](#5154 "Permanent link")

### `generate_direct` 后面为什么要经过 `enqueue_pending`[¶](#generate_direct-enqueue_pending "Permanent link")

`generate_direct` 意味着知识库置信度不足，说明知识库里缺少这方面内容。把这个问题记录到 `knowledge_pending_queue`，教师后台可以看到"学员反复问但知识库没有的问题"，有针对性地补充资料。

`generate_rag` 和 `generate_general` 高置信度直接进 `save_memory`，不经过 `enqueue_pending`——知识库已经能回答，不需要记录。

### `hyde_generate` 和 `multi_query_rewrite` 汇入同一个 `retrieve`[¶](#hyde_generate-multi_query_rewrite-retrieve "Permanent link")

两者都是检索前的预处理，处理完写入 State（`hyde_document` / `rewritten_queries`），再走同一个 `retrieve_node`。`retrieve_node` 读 `query_type` 判断用哪个字段检索，不需要为 VAGUE 和 BROAD 各建一个 retrieve 节点。

### `compile(checkpointer=...)` 的作用[¶](#compilecheckpointer "Permanent link")

不传 `checkpointer` 的图是无状态的——每次 `graph.ainvoke()` 都是全新的，没有历史记忆。传入 `MemorySaver` 后，LangGraph 在每次运行结束时自动把完整 State 存到 `thread_id` 对应的槽位，下次同一 `thread_id` 调用时自动续接历史消息。

---

## ✅ 验证[¶](#_3 "Permanent link")

```
conda activate edu_agent
python -c "
import sys
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv('.env.local')

from backend.agents.qa.graph import build_qa_graph
graph = build_qa_graph()
print('图编译成功')
print('节点列表：', list(graph.nodes.keys()))
"
```

预期输出：

```
图编译成功
节点列表：['__start__', 'classify_query', 'hyde_generate', 'multi_query_rewrite',
           'retrieve', 'generate_rag', 'web_search', 'generate_direct',
           'generate_general', 'enqueue_pending', 'save_memory']
```

---

## 章节总结[¶](#_4 "Permanent link")

- **三类边**：固定边（`add_edge`）用于确定性流转；条件边（`add_conditional_edges`）用于运行时分支；两者组合覆盖所有路径
- **两个决策点**：`classify_query`（5 路由）决定走 RAG 还是直答；`retrieve`（3 路由）决定高置信度还是兜底
- **`web_search` 共用**：GENERAL 联网和低置信度联网共用同一节点，出口靠 `_route_after_web_search` 区分
- **`enqueue_pending` 只在低置信度路径**：知识库答不上来才需要记录待补充问题
- **`compile(checkpointer=...)`**：绑定 `MemorySaver` 后图自动具备多轮记忆能力

**下一节 `5.16 HTTP 接口（qa.py）`** 实现 FastAPI 路由：接收学员请求 → 初始化 State → 调用图 → SSE 流式返回回答。
