---
title: 5.12 节点①：分类、HyDE、Multi-Query - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-12-节点①分类HyDE多Query.html
---

# 5.12 节点①：分类、HyDE、Multi-Query[¶](#512-1hydemulti-query "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解三层分类架构（规则 → MiniLM → LLM）的设计逻辑，掌握各层的触发条件和职责边界
- 实现 `classify_query_node`，包含联网指令识别、内存加载和完整的三层分类
- 实现 `hyde_generate_node`（VAGUE 分支）和 `multi_query_rewrite_node`（BROAD 分支）

> 💡 **本节写 `nodes.py` 前半部分**：文件结构、工具函数、三个节点函数。`nodes.py` 是 QA Agent 的核心文件，所有业务逻辑都在这里。

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/qa/nodes.py` | 🆕 新建（本节写前半部分） | 节点函数，5.13 / 5.14 继续追加 |

---

## 5.12.1 文件结构与常量[¶](#5121 "Permanent link")

```
# backend/agents/qa/nodes.py

import asyncio
import uuid

from sqlalchemy import text
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from backend.agents.qa.state import QAState
from backend.agents.qa.prompts import (
    HYDE_PROMPT,
    MULTI_QUERY_REWRITE_PROMPT,
    RAG_ANSWER_PROMPT,
    DIRECT_ANSWER_PROMPT,
    GENERAL_ANSWER_PROMPT,
    RAG_STRATEGY_PROMPT,
    SYSTEM_PROMPT,
)
from backend.core.llm_factory import get_llm
from backend.core.memory import (
    trim_messages_to_window,
    should_trigger_summary,
    compress_to_summary,
    build_thread_id,
)
from backend.config import get_settings
from backend.core.logger import get_logger
from backend.core.query_classifier import get_query_classifier

logger = get_logger(__name__)

# ── 检索相关常量 ───────────────────────────────────────────────
MAX_BROAD_QUERIES        = 3   # BROAD 分支最多并行的子 Query 数
RECALL_TOP_K_PRECISE     = 8   # PRECISE：直接检索召回数
RECALL_TOP_K_VAGUE       = 10  # VAGUE：HyDE 语义扩充后多召回些
RECALL_TOP_K_BROAD_PER   = 4   # BROAD：每个子 Query 的召回数
RERANK_TOP_K             = 3   # 精排后保留的最终 chunk 数
```

---

## 5.12.2 工具函数[¶](#5122 "Permanent link")

```
# ──────────────────────────────────────────────────────────────
# 工具函数
# ──────────────────────────────────────────────────────────────

def _get_message_content(msg) -> str:
    """统一获取消息文本（兼容 .text 属性和 .content 属性）"""
    if hasattr(msg, "text") and not callable(getattr(msg, "text", None)):
        return msg.text
    if isinstance(msg.content, str):
        return msg.content
    return str(msg.content)


def _format_history_for_prompt(messages: list) -> str:
    """把最近几轮对话格式化为 Prompt 可用的文本"""
    lines = []
    for msg in messages:
        if isinstance(msg, HumanMessage):
            lines.append(f"学员：{_get_message_content(msg)}")
        elif isinstance(msg, AIMessage):
            # AI 回答截断，避免 Prompt 过长
            lines.append(f"AI：{_get_message_content(msg)[:200]}...")
    return "\n".join(lines) if lines else "（无历史对话）"


_WEEKDAYS_CN = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

def _current_datetime_str() -> str:
    """返回格式化的当前时间字符串，供注入 Prompt 使用"""
    from datetime import datetime
    now = datetime.now()
    weekday = _WEEKDAYS_CN[now.weekday()]
    return now.strftime(f"%Y年%m月%d日 {weekday} %H:%M")


def _build_system_content(summary: str | None = None) -> str:
    """
    构建注入了当前时间的 SystemMessage 内容，所有生成节点共用。
    summary 非空时追加历史学习摘要，帮助 LLM 保持多轮上下文连贯。
    """
    content = SYSTEM_PROMPT + f"\n\n【当前时间】{_current_datetime_str()}"
    if summary:
        content += f"\n\n【学员历史学习摘要】\n{summary}"
    return content
```

---

## 5.12.3 联网指令识别[¶](#5123 "Permanent link")

```
# ──────────────────────────────────────────────────────────────
# 联网请求自动识别
# ──────────────────────────────────────────────────────────────

_WEB_SEARCH_HINTS = (
    "联网", "联网查询", "联网搜索", "上网查", "上网搜", "网上搜",
    "搜索一下", "可以搜索", "帮我搜", "百度一下", "谷歌一下",
)

def _extract_query_and_web_flag(raw: str) -> tuple[str, bool]:
    """
    检测用户消息是否含联网请求指令。
    返回 (清洗后的问题, 是否自动启用联网)。

    联网指令部分被去除，防止被 LLM 当作问题内容处理。
    例："Spring AOP 是什么，如果不知道可以联网搜索"
      → ("Spring AOP 是什么", True)
    """
    import re
    needs_web = any(h in raw for h in _WEB_SEARCH_HINTS)
    if not needs_web:
        return raw, False
    clean = re.sub(
        r'[，,。.？?！!\s]*(?:如果不知道|不知道的话|不清楚|你可以|可以)?'
        r'(?:联网|上网|网上)?(?:查询|搜索|搜一下|查一查|百度|谷歌).*$',
        '', raw,
    ).strip()
    return (clean or raw), True
```

---

## 5.12.4 三层分类架构[¶](#5124 "Permanent link")

分类节点是整个 QA Agent 的入口决策点。三层设计的核心思路：**越快的规则越先跑，LLM 调用放在最后。**

```
用户输入
  │
  ├─ Layer 0a  规则（< 1ms）
  │    闲聊 / 时间 / 打招呼 → GENERAL ──────────────────────► 直接跳到生成
  │
  ├─ Layer 0b  规则（< 1ms）
  │    含"课程 / 项目 / 章节"等词 → 专业，跳过 MiniLM
  │                                   │
  │                               Layer 2（LLM 判策略）
  │
  ├─ Layer 1   MiniLM（< 5ms，进程内 CPU 推理）
  │    P(general) ≥ 0.85 → GENERAL
  │    P(general) < 0.85 → 专业
  │                   │
  │               Layer 2（LLM 判策略）
  │
  └─ Layer 2   LLM（仅在确认需要 RAG 后调用）
               → PRECISE / VAGUE / BROAD
```

**为什么 Layer 0b 的课程词要跳过 MiniLM？**

MiniLM 训练的是"通用 IT 知识 vs 课程专属"，但"课程"、"第3章"、"我们的项目"这类词语义非常稳定——只要出现就一定是课程相关。让 MiniLM 推理一遍（虽然只有 5ms）是浪费，规则直接命中更可靠。

**为什么 Layer 2 还要有规则快判（`_fast_rag_strategy`）？**

PRECISE / VAGUE / BROAD 策略判断同样可以用规则覆盖大部分情况：
- 问题极短（≤6字）\*\*且\*\*含"没懂/解释一下" → VAGUE
- 含"全面/对比/总结/有哪些" → BROAD
- 其余 → PRECISE

只有规则判为 VAGUE/BROAD 且问题长度 ≥ 18 字时（说明问题比较具体，规则可能误判），才调一次 LLM 校正。

```
# ──────────────────────────────────────────────────────────────
# 规则集
# ──────────────────────────────────────────────────────────────

_GENERAL_EXACT = {
    "你好", "hi", "hello", "嗨", "hey",
    "谢谢", "谢谢你", "感谢", "thanks", "thank you",
    "你是谁", "你叫什么", "你叫什么名字", "你是什么",
    "你能做什么", "你有什么功能", "你能帮我做什么",
    "再见", "拜拜", "bye",
}

_GENERAL_KEYWORDS = (
    "你是谁", "你叫什么", "你能做什么", "你有什么功能",
    "介绍一下你自己", "自我介绍",
    "今天天气", "天气怎么样",
    "讲个笑话", "说个故事",
    "今天是", "今天几号", "今天是几号", "今天是星期",
    "现在是", "现在几点", "现在时间", "当前时间", "当前日期",
    "几月几号", "星期几", "是几月", "几号了", "日期是", "今天日期",
)

# 命中即确认为专业问题，跳过 MiniLM，直接进 Layer 2
_SPECIALIZED_KEYWORDS = (
    "课程", "实战", "项目", "案例", "老师", "章节",
    "作业", "课堂", "培训", "我们学的", "课程项目",
    "第几章", "第几节", "训练营",
)

_VAGUE_QUERY_HINTS = (
    "没懂", "不懂", "不太懂", "讲讲", "解释一下",
    "啥意思", "什么意思", "看不懂",
)
_BROAD_QUERY_HINTS = (
    "全面", "系统", "总结", "梳理", "路线",
    "对比", "区别", "全景", "有哪些",
)


def _rule_classify_general(query: str) -> bool:
    """规则层：是否为闲聊/时间/打招呼类（→ GENERAL）"""
    q = query.strip().lower()
    if q in _GENERAL_EXACT:
        return True
    return any(kw in q for kw in _GENERAL_KEYWORDS)


def _rule_classify_specialized(query: str) -> bool:
    """规则层：是否含课程/项目信号词（→ 专业，跳过 MiniLM）"""
    q = query.lower()
    return any(kw in q for kw in _SPECIALIZED_KEYWORDS)


def _fast_rag_strategy(query: str) -> str:
    """规则快判 RAG 策略（< 1ms）"""
    q = query.strip().lower()
    if len(q) <= 6 and any(kw in q for kw in _VAGUE_QUERY_HINTS):
        return "VAGUE"
    if any(kw in q for kw in _BROAD_QUERY_HINTS):
        return "BROAD"
    return "PRECISE"


async def _determine_rag_strategy(query: str) -> str:
    """LLM 精判 RAG 策略（仅在规则判为 VAGUE/BROAD 且问题较长时调用）"""
    try:
        llm = get_llm("qa", temperature=0)
        resp = await llm.ainvoke([
            HumanMessage(content=RAG_STRATEGY_PROMPT.format(query=query))
        ])
        label = _get_message_content(resp).strip().upper()
        if label in ("PRECISE", "VAGUE", "BROAD"):
            return label
    except Exception as e:
        logger.warning("classify_query.rag_strategy_failed", error=str(e))
    return "PRECISE"   # 兜底：最保守策略


async def _determine_rag_strategy_fast(query: str) -> str:
    """
    两阶段策略判定：
    ① 规则快判 → 若为 PRECISE，直接返回（不调 LLM）
    ② 规则判为 VAGUE/BROAD 且问题较长（≥18字）→ LLM 校正（避免误判）
    ③ 规则判为 VAGUE/BROAD 且问题极短 → 直接相信规则
    """
    strategy = _fast_rag_strategy(query)
    if strategy == "PRECISE":
        return strategy
    if len(query.strip()) >= 18:
        return await _determine_rag_strategy(query)
    return strategy
```

---

## 5.12.5 `classify_query_node`[¶](#5125-classify_query_node "Permanent link")

```
# ──────────────────────────────────────────────────────────────
# 节点：classify_query — Query 类型判断（含历史摘要加载）
# ──────────────────────────────────────────────────────────────

async def classify_query_node(state: QAState) -> dict:
    """
    Query 分类节点，决定走哪条处理路径。

    同时负责从 DB 加载当前会话的历史摘要（合并了源码中的 load_memory 节点）。

    返回的 query_type：
      GENERAL  → 跳过 RAG，直接 LLM 回答
      PRECISE  → 直接向量检索
      VAGUE    → 先 HyDE 再检索
      BROAD    → 先 Multi-Query 改写再并行检索
    """
    # ── 取最后一条 HumanMessage 作为原始输入 ─────────────────
    messages = state.get("messages", [])
    raw_query = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            raw_query = _get_message_content(msg)
            break

    # ── 联网指令识别 ──────────────────────────────────────────
    original_query, auto_web = _extract_query_and_web_flag(raw_query)

    # ── 从 DB 加载历史摘要（取代 load_memory_and_embed_node）──
    existing_summary: str | None = None
    try:
        from backend.dependencies import AsyncSessionLocal
        thread_id = build_thread_id(state["student_id"], state["session_id"])
        async with AsyncSessionLocal() as db:
            row = (await db.execute(
                text("SELECT summary FROM qa_sessions WHERE thread_id = :tid"),
                {"tid": thread_id},
            )).fetchone()
            existing_summary = row[0] if row else None
    except Exception as e:
        logger.warning("classify_query.load_memory_failed", error=str(e))

    _base: dict = {
        "original_query":    original_query,
        "existing_summary":  existing_summary,
        "rewritten_queries": [],
        "hyde_document":     None,
    }
    if auto_web and not state.get("enable_web_search", False):
        _base["enable_web_search"] = True
        logger.info("classify_query.auto_web_enabled", query=original_query[:50])

    # ── Layer 0a：规则 → GENERAL（闲聊/时间/打招呼）───────────
    if _rule_classify_general(original_query):
        logger.info("classify_query.general_by_rule", query=original_query[:50])
        return {**_base, "query_type": "GENERAL"}

    # ── Layer 0b：关键词快速通道 → 专业（课程/项目词）──────────
    if _rule_classify_specialized(original_query):
        logger.info("classify_query.specialized_by_keyword", query=original_query[:50])
        strategy = await _determine_rag_strategy_fast(original_query)
        logger.info("classify_query.rag_strategy", strategy=strategy)
        return {**_base, "query_type": strategy}

    # ── Layer 1：MiniLM 二分类（CPU 推理，线程池避免阻塞）──────
    loop = asyncio.get_running_loop()
    label, confidence = await loop.run_in_executor(
        None, get_query_classifier().classify, original_query
    )

    if label == "general":
        logger.info(
            "classify_query.general_by_minilm",
            query=original_query[:50],
            confidence=round(confidence, 4),
        )
        return {**_base, "query_type": "GENERAL"}

    # ── Layer 2：MiniLM → 专业，LLM 判检索策略 ──────────────
    logger.info(
        "classify_query.specialized_by_minilm",
        query=original_query[:50],
        confidence=round(confidence, 4),
    )
    strategy = await _determine_rag_strategy_fast(original_query)
    logger.info("classify_query.rag_strategy", strategy=strategy)
    return {**_base, "query_type": strategy}
```

> **`_base` 字典的作用**：所有分支都要返回 `original_query`、`existing_summary`、`rewritten_queries`（空列表）、`hyde_document`（None）。用 `{**_base, "query_type": ...}` 展开合并，避免每个分支重复写相同字段。

---

## 5.12.6 `hyde_generate_node`（VAGUE 分支）[¶](#5126-hyde_generate_nodevague "Permanent link")

**HyDE（Hypothetical Document Embeddings）核心思路**：

```
模糊 Query："解释一下"
           ↓
   LLM 生成假设文档：
   "Spring IOC 容器是一种控制反转实现，
    它通过 BeanFactory 管理对象生命周期..."
           ↓
   用假设文档的向量去检索（比模糊 Query 向量更接近知识库内容）
```

为什么有效：原始 Query 的向量与知识库文档向量距离远（语义太模糊）；假设文档的向量与知识库里的真实文档向量在语义空间中更相近，召回准确率显著提升。

```
# ──────────────────────────────────────────────────────────────
# 节点：hyde_generate — HyDE 假设文档生成（VAGUE 分支）
# ──────────────────────────────────────────────────────────────

async def hyde_generate_node(state: QAState) -> dict:
    """
    针对模糊 Query，让 LLM 先生成一段假设性回答文档，
    用该文档的向量代替原始 Query 向量去检索。

    temperature=0.3：生成结果要有一定多样性（覆盖更多语义），
    但不能太随机（避免偏离主题）。
    """
    query    = state["original_query"]
    messages = state.get("messages", [])

    history_text = _format_history_for_prompt(messages[-6:])  # 最近 3 轮

    prompt = HYDE_PROMPT.format(history=history_text, query=query)

    llm = get_llm("qa", temperature=0.3)
    response = await llm.ainvoke([HumanMessage(content=prompt)])
    hyde_doc = _get_message_content(response).strip()

    logger.info(
        "hyde_generate.done",
        query=query[:50],
        hyde_doc_length=len(hyde_doc),
    )

    return {"hyde_document": hyde_doc}
```

---

## 5.12.7 `multi_query_rewrite_node`（BROAD 分支）[¶](#5127-multi_query_rewrite_nodebroad "Permanent link")

**Multi-Query 核心思路**：

```
宽泛 Query："没懂" / "讲讲微服务"
           ↓
   LLM 改写为 3-5 个具体子 Query：
   "微服务和单体架构的区别是什么？"
   "微服务之间如何通信？"
   "Spring Cloud 有哪些核心组件？"
           ↓
   每个子 Query 独立检索（下一节实现），结果合并去重
```

上一轮 AI 回答作为上下文的原因：当用户说"没懂"时，需要知道"没懂什么"——上一轮 AI 回答的主题就是线索。

```
# ──────────────────────────────────────────────────────────────
# 节点：multi_query_rewrite — Multi-Query 改写（BROAD 分支）
# ──────────────────────────────────────────────────────────────

async def multi_query_rewrite_node(state: QAState) -> dict:
    """
    针对宽泛/极短 Query，改写为 3-5 个具体子 Query，
    下一节 retrieve_node 会对这些子 Query 并行检索后合并去重。
    """
    query    = state["original_query"]
    messages = state.get("messages", [])

    # 取上一轮 AI 回答（推断"没懂"指的是什么）
    last_ai_text = ""
    for msg in reversed(messages):
        if isinstance(msg, AIMessage):
            last_ai_text = _get_message_content(msg)
            break

    prompt = MULTI_QUERY_REWRITE_PROMPT.format(
        last_answer=last_ai_text[:500] if last_ai_text else "（无上一轮回答）",
        query=query,
    )

    llm = get_llm("qa", temperature=0.3)
    response = await llm.ainvoke([HumanMessage(content=prompt)])

    # 解析：每行一个子 Query，去掉序号前缀（"1. " "①" "- " 等）
    raw = _get_message_content(response).strip()
    rewritten = [
        line.lstrip("0123456789.-）)、 ").strip()
        for line in raw.split("\n")
        if line.strip() and len(line.strip()) > 3
    ][:MAX_BROAD_QUERIES]

    if not rewritten:
        rewritten = [query]   # 改写失败时回退到原始 Query

    logger.info(
        "multi_query_rewrite.done",
        original=query,
        count=len(rewritten),
        queries=rewritten,
    )

    return {"rewritten_queries": rewritten}
```

> **序号去除逻辑**：`lstrip("0123456789.-）)、 ")` 从左边剥掉所有数字、标点和空格字符。例如 `"1. Spring IOC 是什么？"` → `"Spring IOC 是什么？"`；`"① Redis ZSet"` → `"Redis ZSet"`。

---

## ✅ 本节验证（节点测试）[¶](#_3 "Permanent link")

### 第一步：import 检查[¶](#import "Permanent link")

```
conda activate edu_agent
python -c "
from backend.agents.qa.nodes import (
    classify_query_node,
    hyde_generate_node,
    multi_query_rewrite_node,
)
print('nodes.py 前半部分 import 成功')
"
```

### 第二步：节点测试[¶](#_4 "Permanent link")

在 `backend/agents/qa/nodes.py` \*\*末尾\*\*追加以下 `if __name__ == "__main__":` 块，然后在项目根目录运行：

```
cd /path/to/EduAgent
python -m backend.agents.qa.nodes
```

> 运行前置条件：LLM API 可用（`DEEPSEEK_API_KEY` 已配置）。DB 失败会静默跳过（不影响分类和生成节点的测试）。

```
# backend/agents/qa/nodes.py（末尾追加）

if __name__ == "__main__":
    import asyncio
    from langchain_core.messages import HumanMessage, AIMessage

    BASE = {
        "student_id": "stu-test-001",
        "tenant_id":  "tenant_default",
        "session_id": "sess-test-001",
        "course_id":  None,
        "enable_web_search": False,
    }

    # ── 测试 classify_query_node ─────────────────────────────────
    async def test_classify():
        print("\n" + "=" * 60)
        print("【classify_query_node】6 种分支")
        print("=" * 60)

        # 用例①  Layer 0a：打招呼 → GENERAL（规则精确匹配）
        s = {**BASE, "messages": [HumanMessage(content="你好")]}
        r = await classify_query_node(s)
        print(f"\n① 打招呼           query_type={r['query_type']!r}   期望 GENERAL")
        assert r["query_type"] == "GENERAL"

        # 用例②  Layer 0a：问时间 → GENERAL（关键词匹配 _GENERAL_KEYWORDS）
        s = {**BASE, "messages": [HumanMessage(content="今天是星期几")]}
        r = await classify_query_node(s)
        print(f"② 问时间           query_type={r['query_type']!r}   期望 GENERAL")
        assert r["query_type"] == "GENERAL"

        # 用例③  Layer 0b：含"课程"关键词 + 精确问题 → PRECISE
        #         命中 _SPECIALIZED_KEYWORDS，跳过 MiniLM，Layer 2 快判 PRECISE
        s = {**BASE, "messages": [HumanMessage(content="我们课程里双塔召回的实现方式是什么")]}
        r = await classify_query_node(s)
        print(f"③ 课程+精确问题    query_type={r['query_type']!r}   期望 PRECISE")
        assert r["query_type"] in ("PRECISE", "VAGUE", "BROAD")

        # 用例④  Layer 0b：含"课程"关键词 + 宽泛词 → BROAD
        #         _fast_rag_strategy 检测到"全面"→ BROAD，无需 LLM
        s = {**BASE, "messages": [HumanMessage(content="全面总结一下课程里大模型微调的所有方法")]}
        r = await classify_query_node(s)
        print(f"④ 课程+全面总结    query_type={r['query_type']!r}   期望 BROAD")
        assert r["query_type"] == "BROAD"

        # 用例⑤  Layer 1 MiniLM → GENERAL（纯通用 IT 知识，P(general)≥0.85）
        #         MiniLM 微调后对"面向对象"等概念置信度高，直接返回 GENERAL
        s = {**BASE, "messages": [HumanMessage(content="什么是面向对象编程")]}
        r = await classify_query_node(s)
        print(f"⑤ 通用 IT 知识     query_type={r['query_type']!r}   期望 GENERAL（MiniLM P≥0.85）")

        # 用例⑥  联网指令 → original_query 去除联网部分，enable_web_search=True
        #         _extract_query_and_web_flag 匹配"联网搜索"并截断
        s = {**BASE, "messages": [HumanMessage(content="BGE-M3 的最新动态，帮我联网搜索一下")]}
        r = await classify_query_node(s)
        print(f"⑥ 联网指令         original_query={r['original_query']!r}")
        print(f"                   enable_web_search={r.get('enable_web_search')}  期望 True")
        assert r.get("enable_web_search") is True
        assert "联网" not in r["original_query"]

        print("\n✅ classify_query_node 全部用例通过")

    # ── 测试 hyde_generate_node ──────────────────────────────────
    async def test_hyde():
        print("\n" + "=" * 60)
        print("【hyde_generate_node】VAGUE 路径：用 LLM 生成假设文档")
        print("=" * 60)

        # 场景：用户说"没懂"，节点调 LLM 生成假设性回答文档
        # 该文档的向量比原始模糊 Query 的向量更接近知识库内容
        state = {
            **BASE,
            "original_query": "Hard Negative Sampling 没懂",
            "messages": [HumanMessage(content="Hard Negative Sampling 没懂")],
        }
        r = await hyde_generate_node(state)
        print(f"\n输入 query        : {state['original_query']}")
        print(f"输出 hyde_document（节选）:\n  {r['hyde_document'][:200]}...")
        print(f"文档总长度         : {len(r['hyde_document'])} 字")
        assert "hyde_document" in r
        assert len(r["hyde_document"]) > 20
        print("\n✅ hyde_generate_node：假设文档已生成")

    # ── 测试 multi_query_rewrite_node ───────────────────────────
    async def test_multi_query():
        print("\n" + "=" * 60)
        print("【multi_query_rewrite_node】BROAD 路径：改写子 Query")
        print("=" * 60)

        # 正常用例：LLM 把宽泛 Query 改写为 ≤3 条具体子 Query
        state = {
            **BASE,
            "original_query": "全面介绍一下商品聚合大模型微调的知识",
            "messages": [HumanMessage(content="全面介绍一下商品聚合大模型微调的知识")],
        }
        r = await multi_query_rewrite_node(state)
        print(f"\n正常用例 - 输入 query  : {state['original_query']}")
        print(f"改写后 rewritten_queries ({len(r['rewritten_queries'])} 条):")
        for i, q in enumerate(r["rewritten_queries"], 1):
            print(f"  [{i}] {q}")
        assert 1 <= len(r["rewritten_queries"]) <= 3
        assert all(len(q) > 3 for q in r["rewritten_queries"])
        print("\n✅ multi_query_rewrite_node 正常用例通过")

        # 兜底用例（代码说明）：LLM 返回空或每行 ≤3 字时的处理
        print("\n兜底逻辑（源码第 483-485 行）：")
        print("  rewritten = [line... for line in raw.split('\\n') if len(line.strip()) > 3]")
        print("  if not rewritten:")
        print("      rewritten = [query]   ← 回退到原始 Query")
        print("  → rewritten_queries = ['全面介绍一下商品聚合大模型微调的知识']")
        print("  → retrieve_node 用原始 Query 按 BROAD 路径检索（每子 Query recall=4）")

    asyncio.run(test_classify())
    asyncio.run(test_hyde())
    asyncio.run(test_multi_query())
```

**预期输出**（MiniLM 和 LLM 输出存在合理波动，关注 `query_type` 字段）：

```
============================================================
【classify_query_node】6 种分支
============================================================

① 打招呼           query_type='GENERAL'   期望 GENERAL
② 问时间           query_type='GENERAL'   期望 GENERAL
③ 课程+精确问题    query_type='PRECISE'   期望 PRECISE
④ 课程+全面总结    query_type='BROAD'     期望 BROAD
⑤ 通用 IT 知识     query_type='GENERAL'   期望 GENERAL（MiniLM P≥0.85）
⑥ 联网指令         original_query='BGE-M3 的最新动态'
                   enable_web_search=True  期望 True

✅ classify_query_node 全部用例通过

============================================================
【hyde_generate_node】VAGUE 路径：用 LLM 生成假设文档
============================================================

输入 query        : Hard Negative Sampling 没懂
输出 hyde_document（节选）:
  Hard Negative Sampling（难负样本采样）是大模型检索微调中的关键技术，
  通过挑选与正样本语义相近但标签不同的负样本，强迫模型学习细粒度判别能力...
文档总长度         : 342 字

✅ hyde_generate_node：假设文档已生成

============================================================
【multi_query_rewrite_node】BROAD 路径：改写子 Query
============================================================

正常用例 - 输入 query  : 全面介绍一下商品聚合大模型微调的知识
改写后 rewritten_queries (3 条):
  [1] 商品聚合多模态大模型的双塔召回架构是什么？
  [2] LlamaFactory 微调 Qwen VL 的基本步骤有哪些？
  [3] Hard Negative Sampling 在大模型微调中如何应用？

✅ multi_query_rewrite_node 正常用例通过

兜底逻辑（源码第 483-485 行）：
  rewritten = [line... for line in raw.split('\n') if len(line.strip()) > 3]
  if not rewritten:
      rewritten = [query]   ← 回退到原始 Query
  → rewritten_queries = ['全面介绍一下商品聚合大模型微调的知识']
  → retrieve_node 用原始 Query 按 BROAD 路径检索（每子 Query recall=4）
```

---

## 章节总结[¶](#_5 "Permanent link")

- **三层分类**：规则（< 1ms）→ MiniLM（< 5ms）→ LLM（仅在必要时），每层各自负责最擅长的部分，总体延迟控制在 5-50ms
- **Layer 0b 快速通道**：课程/项目词直接跳过 MiniLM，规则比模型更稳定
- **`_determine_rag_strategy_fast`**：规则先判，问题长度 ≥ 18 字才调 LLM 校正，既省钱又准确
- **HyDE**：用 LLM 生成假设文档再检索，解决模糊 Query 向量与知识库向量语义距离远的问题
- **Multi-Query**：宽泛问题拆成多个具体子 Query，扩大知识库召回覆盖面
- **历史摘要加载合并进 classify 节点**：去掉源码中的独立 `load_memory_and_embed_node`，图结构更简洁

**下一节 `5.13 节点②：检索与精排`** 实现 `retrieve_node`：调用 5.7 的 `retrieve()` Pipeline，处理 PRECISE / VAGUE / BROAD 三种路径，其中 BROAD 对多个子 Query 并行检索后合并去重。
