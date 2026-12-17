---
title: 5.14 节点③：生成、Web 兜底、存记忆 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-14-节点③生成WebSearch存记忆.html
---

# 5.14 节点③：生成、Web 兜底、存记忆[¶](#514-3web "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解高置信度 RAG 生成与低置信度直答的区别，掌握两条生成路径的实现
- 掌握 `web_search_node` 的静默降级设计，理解为什么搜索失败不能中断回答
- 实现 `enqueue_pending_node` 和 `save_memory_node` 这两个纯副作用节点

> 💡 **本节继续写 `nodes.py`**（接 5.13），追加最后五个节点，`nodes.py` 全部完成。

---

## 📁 本节修改的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/qa/nodes.py` | ✏️ 追加 | 在 5.13 末尾追加，完成 nodes.py |

---

## 5.14.1 `generate_rag_node`（高置信度 RAG 生成）[¶](#5141-generate_rag_node-rag "Permanent link")

当 `is_high_confidence=True` 时走这个节点。把精排后的 Top-3 文档拼成 context，让 LLM 严格基于知识库内容回答。

```
# ──────────────────────────────────────────────────────────────
# 节点：generate_rag — 高置信度 RAG 生成
# ──────────────────────────────────────────────────────────────

async def generate_rag_node(state: QAState) -> dict:
    """
    高置信度 RAG 生成节点。

    将精排后的 Top-3 文档拼成 context，让 LLM 严格基于知识库内容回答。
    回答末尾附加 📚 参考来源，支持历史摘要注入保持多轮连贯性。
    """
    ranked_chunks = state.get("ranked_chunks", [])
    query         = state["original_query"]
    messages      = state.get("messages", [])
    summary       = state.get("existing_summary")

    # 构建知识库上下文与来源列表
    context_parts = []
    sources = []
    for i, chunk in enumerate(ranked_chunks, 1):
        context_parts.append(f"【参考{i}】\n{chunk['content']}")
        source_name = chunk.get("metadata", {}).get("source_name", "课程文档")
        if source_name not in sources:
            sources.append(source_name)

    context_text = "\n\n".join(context_parts)

    # 消息列表：SystemMessage（含当前时间 + 历史摘要）
    llm_messages = [SystemMessage(content=_build_system_content(summary))]

    # 注入历史对话窗口（排除最后一条 HumanMessage）
    # 最后一条 HumanMessage 已拼入 RAG_ANSWER_PROMPT 的 {query}，
    # 再传一次会让问题在上下文里出现两次，影响生成质量。
    windowed = trim_messages_to_window(messages[:-1], window_size=10)
    for msg in windowed:
        if not isinstance(msg, SystemMessage):
            llm_messages.append(msg)

    rag_prompt = RAG_ANSWER_PROMPT.format(context=context_text, query=query)
    llm_messages.append(HumanMessage(content=rag_prompt))

    llm = get_llm("qa", streaming=True)
    response = await llm.ainvoke(llm_messages)
    answer_text = _get_message_content(response).strip()

    sources_text = "\n".join([f"  • {s}" for s in sources])
    final_answer = f"{answer_text}\n\n📚 **参考来源**\n{sources_text}"

    logger.info(
        "generate_rag.done",
        answer_length=len(final_answer),
        sources=sources,
        confidence=round(state.get("confidence", 0), 4),
    )

    return {
        "answer":      final_answer,
        "sources":     sources,
        "answer_mode": "rag",
        "messages":    [AIMessage(content=final_answer)],
        "should_summarize": should_trigger_summary(messages),
        "structured_output": {
            "answer":      final_answer,
            "sources":     sources,
            "confidence":  state.get("confidence", 0),
            "answer_mode": "rag",
        },
    }
```

> **`messages[:-1]` 的原因**：`messages` 最后一条是当前轮的 HumanMessage（学员问题）。它已经被格式化进 `RAG_ANSWER_PROMPT` 的 `{query}` 占位符里。如果再把它传进历史窗口，LLM 上下文里同一个问题会出现两次，会干扰生成质量。`[:-1]` 切掉最后一条，只传历史轮次。

---

## 5.14.2 `web_search_node`（低置信度 Web 搜索）[¶](#5142-web_search_node-web "Permanent link")

低置信度时先跑这个节点收集网络信息，再交给 `generate_direct_node` 生成回答。

```
# ──────────────────────────────────────────────────────────────
# 节点：web_search — Web 搜索补充（低置信度分支）
# ──────────────────────────────────────────────────────────────

async def web_search_node(state: QAState) -> dict:
    """
    低置信度分支的 Web 搜索节点。

    知识库置信度不足时，调用 Web Search MCP Server 补充互联网信息。
    MCP Server 不可用时静默降级，返回空列表，不阻断后续生成节点。
    """
    from backend.mcp.client import call_mcp_tool

    settings = get_settings()

    if not settings.web_search_mcp_url:
        return {"web_search_results": []}

    try:
        results = await call_mcp_tool(
            server_url=settings.web_search_mcp_url,
            tool_name="web_search",
            arguments={
                "query":       state["original_query"],
                "max_results": 3,
            },
            timeout=10.0,
        )
        count = len(results or [])
        logger.info("web_search.done", count=count)
        return {"web_search_results": results or []}
    except Exception as e:
        logger.warning("web_search.failed", error=str(e))
        return {"web_search_results": []}
```

**为什么失败必须静默降级？**

Web 搜索是可选增强，不是核心链路。如果这里抛异常中断流程，学员会收到 500 错误，而不是一个即便没有网络补充也能正常回答的结果。`except Exception` 兜住所有异常，返回空列表，`generate_direct_node` 照常运行。

---

## 5.14.3 `generate_direct_node`（低置信度 LLM 直答）[¶](#5143-generate_direct_node-llm "Permanent link")

知识库没有足够相关内容时，走 LLM 通用知识回答。根据 `web_search_results` 是否为空，有两种模式：

```
web_search_results 非空 → 注入搜索结果作为上下文
                           answer_mode = "web_augmented"
                           sources = web URLs（不在正文追加，由前端折叠展示）

web_search_results 为空 → 纯 LLM 直答
                           answer_mode = "llm_direct"
                           正文末尾追加 ⚠️ 说明
```

```
# ──────────────────────────────────────────────────────────────
# 节点：generate_direct — 低置信度 LLM 直答（含 Web 搜索补充）
# ──────────────────────────────────────────────────────────────

async def generate_direct_node(state: QAState) -> dict:
    """
    低置信度 LLM 直答节点。

    知识库无足够相关内容时，直接用 LLM 参数知识回答。
    有 Web 搜索结果时注入为上下文（web_augmented 模式）；
    无搜索结果时在回答末尾追加 ⚠️ 提示（llm_direct 模式）。
    """
    query    = state["original_query"]
    messages = state.get("messages", [])
    summary  = state.get("existing_summary")

    llm_messages = [SystemMessage(content=_build_system_content(summary))]

    windowed = trim_messages_to_window(messages[:-1], window_size=10)
    for msg in windowed:
        if not isinstance(msg, SystemMessage):
            llm_messages.append(msg)

    # ── Web 搜索结果注入 ──────────────────────────────────────
    web_results = state.get("web_search_results") or []
    web_context = ""
    web_sources: list[str] = []
    if web_results:
        snippets = "\n".join(
            f"  [{i + 1}] {r.get('title', '')}（{r.get('url', '')}）\n"
            f"      {r.get('snippet', '')[:300]}"
            for i, r in enumerate(web_results)
        )
        web_context = f"\n\n【Web 搜索补充参考】\n{snippets}"
        web_sources = [r.get("url", "") for r in web_results if r.get("url")]

    direct_prompt = DIRECT_ANSWER_PROMPT.format(query=query) + web_context
    llm_messages.append(HumanMessage(content=direct_prompt))

    llm = get_llm("qa", streaming=True)
    response = await llm.ainvoke(llm_messages)
    answer_text = _get_message_content(response).strip()

    if web_sources:
        # URL 通过 sources 字段传给前端，由 UI 折叠面板展示，不拼进正文
        final_answer = answer_text
        answer_mode  = "web_augmented"
    else:
        final_answer = (
            f"{answer_text}\n\n"
            f"⚠️ **说明**：以上为 AI 基于通用知识的回答，课程知识库中暂无相关内容。"
            f"建议以教师讲解为准，或联系教师补充相关资料。"
        )
        answer_mode = "llm_direct"

    logger.info(
        "generate_direct.done",
        answer_length=len(final_answer),
        confidence=round(state.get("confidence", 0), 4),
        web_sources=len(web_sources),
    )

    return {
        "answer":      final_answer,
        "sources":     web_sources,
        "answer_mode": answer_mode,
        "messages":    [AIMessage(content=final_answer)],
        "should_summarize": should_trigger_summary(messages),
        "structured_output": {
            "answer":      final_answer,
            "sources":     web_sources,
            "confidence":  state.get("confidence", 0),
            "answer_mode": answer_mode,
        },
    }
```

---

## 5.14.4 `generate_general_node`（GENERAL 分支直答）[¶](#5144-generate_general_nodegeneral "Permanent link")

`query_type=GENERAL` 时完全跳过检索，直接用 `GENERAL_ANSWER_PROMPT` 回答。该 Prompt 含四个占位符：`{current_time}` / `{query}` / `{web_context}` / `{history}`，`web_context` 为空字符串时占位符自然消失，不留多余空行。

```
# ──────────────────────────────────────────────────────────────
# 节点：generate_general — 通用问题直答（跳过 RAG）
# ──────────────────────────────────────────────────────────────

async def generate_general_node(state: QAState) -> dict:
    """
    通用问题直答节点（query_type=GENERAL）。

    适用于：打招呼、问时间、闲聊等与课程无关的问题。
    联网模式下若 web_search_results 非空，注入搜索结果提供时效性信息。
    """
    query       = state["original_query"]
    messages    = state.get("messages", [])
    web_results = state.get("web_search_results") or []

    web_context = ""
    web_sources: list[str] = []
    if web_results:
        snippets = "\n".join(
            f"  [{i + 1}] {r.get('title', '')}（{r.get('url', '')}）\n"
            f"      {r.get('snippet', '')[:300]}"
            for i, r in enumerate(web_results)
        )
        web_context = f"【Web 搜索结果】\n{snippets}\n\n"
        web_sources = [r.get("url", "") for r in web_results if r.get("url")]

    history_text = _format_history_for_prompt(messages[-6:])
    prompt = GENERAL_ANSWER_PROMPT.format(
        query=query,
        history=history_text,
        current_time=_current_datetime_str(),
        web_context=web_context,
    )

    llm = get_llm("qa", streaming=True)
    response = await llm.ainvoke([HumanMessage(content=prompt)])
    answer_text = _get_message_content(response).strip()

    answer_mode = "web_augmented" if web_sources else "general"

    logger.info(
        "generate_general.done",
        answer_length=len(answer_text),
        web_sources=len(web_sources),
    )

    return {
        "answer":      answer_text,
        "sources":     web_sources,
        "answer_mode": answer_mode,
        "messages":    [AIMessage(content=answer_text)],
        "should_summarize": should_trigger_summary(messages),
        "structured_output": {
            "answer":      answer_text,
            "sources":     web_sources,
            "confidence":  1.0,
            "answer_mode": answer_mode,
        },
    }
```

> **`generate_general_node` 里 `confidence=1.0`**：GENERAL 问题不走检索，置信度字段对这条路径无意义。写 1.0 是为了让 `structured_output` 结构完整，前端不需要对这个字段做特殊处理。

---

## 5.14.5 `enqueue_pending_node`（低置信度问题入队）[¶](#5145-enqueue_pending_node "Permanent link")

低置信度问题说明知识库里没有足够的相关内容。把这类问题记录到 `knowledge_pending_queue` 表，供教师在管理后台审查并补充知识库。

```
# ──────────────────────────────────────────────────────────────
# 节点：enqueue_pending — 低置信度问题入队（纯副作用）
# ──────────────────────────────────────────────────────────────

async def enqueue_pending_node(state: QAState) -> dict:
    """
    将低置信度问题写入 knowledge_pending_queue，供教师审查补充知识库。

    ON CONFLICT DO NOTHING：幂等写入，同一问题重复触发不会产生重复记录。
    失败静默，不影响已生成的回答。返回 {} 不修改 State。
    """
    from backend.dependencies import AsyncSessionLocal

    try:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                await session.execute(
                    text("""
                        INSERT INTO knowledge_pending_queue
                            (id, tenant_id, question, student_id, confidence, status)
                        VALUES (:id, :tenant_id, :question, :student_id, :confidence, 'pending')
                        ON CONFLICT DO NOTHING
                    """),
                    {
                        "id":         str(uuid.uuid4()),
                        "tenant_id":  state["tenant_id"],
                        "question":   state["original_query"],
                        "student_id": state["student_id"],
                        "confidence": state.get("confidence", 0.0),
                    },
                )
        logger.info(
            "enqueue_pending.done",
            question=state["original_query"][:50],
            confidence=state.get("confidence", 0),
        )
    except Exception as e:
        logger.warning("enqueue_pending.failed", error=str(e))

    return {}
```

---

## 5.14.6 `save_memory_node`（记忆保存）[¶](#5146-save_memory_node "Permanent link")

每轮回答结束后触发，完成两件事：

```
① should_summarize=True → 调 compress_to_summary() 把历史消息压缩为摘要
② UPSERT qa_sessions（ON CONFLICT thread_id DO UPDATE）
   → 首次写入 INSERT；后续 UPDATE summary + summary_version + updated_at
```

```
# ──────────────────────────────────────────────────────────────
# 节点：save_memory — 记忆保存（纯副作用）
# ──────────────────────────────────────────────────────────────

async def save_memory_node(state: QAState) -> dict:
    """
    记忆保存节点：条件触发摘要压缩 + 写回 qa_sessions 表。

    should_summarize=True（对话超过 10 轮）时先压缩历史再写库。
    两步均失败静默，不中断流程。返回 {} 不修改 State。
    """
    from backend.dependencies import AsyncSessionLocal

    messages   = state.get("messages", [])
    student_id = state["student_id"]
    session_id = state["session_id"]
    tenant_id  = state["tenant_id"]
    thread_id  = build_thread_id(student_id, session_id)
    summary    = state.get("existing_summary")

    # ── 条件触发摘要压缩 ─────────────────────────────────────────
    if state.get("should_summarize", False):
        try:
            # 只压缩最近 10 轮（≤20 条消息），旧知识由 existing_summary 保留。
            # 若直接传全量 messages，随对话增长输入会线性膨胀，
            # 最终超出 DeepSeek-V3 的 64k context 上限。
            msgs_to_compress = trim_messages_to_window(messages, window_size=10)
            summary = await compress_to_summary(
                messages=msgs_to_compress,
                existing_summary=summary,
            )
            logger.info("save_memory.summary_compressed", thread_id=thread_id)
        except Exception as e:
            logger.warning("save_memory.compress_failed", error=str(e))

    # ── UPSERT 到 qa_sessions 表 ──────────────────────────────────
    try:
        async with AsyncSessionLocal() as session:
            async with session.begin():
                await session.execute(
                    text("""
                        INSERT INTO qa_sessions
                            (id, tenant_id, student_id, thread_id, summary, summary_version)
                        VALUES (:id, :tenant_id, :student_id, :thread_id, :summary, 1)
                        ON CONFLICT (thread_id) DO UPDATE
                            SET summary         = EXCLUDED.summary,
                                summary_version = qa_sessions.summary_version + 1,
                                updated_at      = NOW()
                    """),
                    {
                        "id":         str(uuid.uuid4()),
                        "tenant_id":  tenant_id,
                        "student_id": student_id,
                        "thread_id":  thread_id,
                        "summary":    summary,
                    },
                )
    except Exception as e:
        logger.warning("save_memory.db_write_failed", error=str(e))

    return {}
```

**`should_summarize` 的来源**：每个生成节点都会调用 `should_trigger_summary(messages)` 写这个字段——轮数 ≥ 10 返回 True，`save_memory_node` 读到 True 才压缩。

**为什么只传最近 10 轮而不是全量 messages**：`should_trigger_summary` 一旦触发就\*\*每轮都触发\*\*，若每轮都把全量历史喂给 LLM，输入随对话线性增长（第 200 轮约 80k token，超出 DeepSeek-V3 的 64k 上限）。正确的增量设计：

```
第 10 轮：existing_summary=None    + 最近10轮 → summary_v1（摘要第1~10轮）
第 11 轮：existing_summary=v1      + 最近10轮 → summary_v2（增量更新）
第 50 轮：existing_summary=v49     + 最近10轮 → summary_v50（输入永远 ≤20条）
```

`existing_summary` 积累了之前所有轮次的知识，每次只让 LLM 处理新增的最近 10 轮，上下文完全可控。

**UPSERT 逻辑**：同一个 `thread_id` 首次写是 INSERT，后续每轮写是 UPDATE summary + summary\_version +1 + updated\_at。`summary_version` 是版本号，方便排查摘要压缩是否正常递增。

---

## ✅ 验证（节点测试）[¶](#_3 "Permanent link")

### 第一步：import 检查[¶](#import "Permanent link")

```
conda activate edu_agent
python -c "
from backend.agents.qa.nodes import (
    generate_rag_node, web_search_node,
    generate_direct_node, generate_general_node,
    enqueue_pending_node, save_memory_node,
)
print('nodes.py 全部节点 import 成功，共', 10, '个节点函数')
"
```

### 第二步：节点测试[¶](#_4 "Permanent link")

在 `backend/agents/qa/nodes.py` 的 `if __name__ == "__main__":` 块中，在 `test_retrieve` 函数\*\*之后\*\*、`asyncio.run(...)` 调用\*\*之前\*\*，追加以下内容：

> 运行前置条件：LLM API 可用；DB 节点（enqueue / save\_memory）失败会静默跳过。

```
    # ── 公用：模拟精排输出（无需 Milvus）──────────────────────────
    MOCK_CHUNKS = [
        {
            "content":  "双塔召回模型由用户塔和商品塔组成，分别编码用户特征和商品特征，"
                        "通过内积计算相似度，在离线完成商品向量化后可实现毫秒级在线召回。",
            "score":    0.89,
            "metadata": {"source_name": "sample2.md"},
        },
        {
            "content":  "Hard Negative Sampling 从与查询语义相近但标签不同的样本中选取负例，"
                        "强迫模型学习细粒度判别能力，显著提升 Recall@K 指标。",
            "score":    0.82,
            "metadata": {"source_name": "sample2.md"},
        },
    ]

    # ── 测试 generate_rag_node ──────────────────────────────────
    async def test_generate_rag():
        print("\n" + "=" * 60)
        print("【generate_rag_node】高置信度 RAG 生成")
        print("=" * 60)

        state = {
            **BASE,
            "original_query":     "商品聚合大模型的双塔召回是怎么实现的",
            "messages":           [HumanMessage(content="商品聚合大模型的双塔召回是怎么实现的")],
            "ranked_chunks":      MOCK_CHUNKS,
            "confidence":         0.89,
            "is_high_confidence": True,
            "existing_summary":   None,
        }
        r = await generate_rag_node(state)

        print(f"\n输入 ranked_chunks : {len(MOCK_CHUNKS)} 条")
        print(f"输出 answer_mode   : {r['answer_mode']!r}   ← 期望 rag")
        print(f"输出 sources       : {r['sources']}")
        print(f"输出 answer（节选）:\n  {r['answer'][:150]}...")
        print(f"should_summarize   : {r['should_summarize']}  （消息数 < 20 → False）")

        assert r["answer_mode"] == "rag"
        assert "📚 **参考来源**" in r["answer"]
        assert "sample2.md" in r["sources"]

        print("\n✅ generate_rag_node 通过")

    # ── 测试 web_search_node ─────────────────────────────────────
    async def test_web_search():
        print("\n" + "=" * 60)
        print("【web_search_node】静默降级验证")
        print("=" * 60)

        state = {**BASE, "original_query": "BGE-M3 向量模型最新进展"}

        # 情况①  WEB_SEARCH_MCP_URL 未配置 → if not settings.web_search_mcp_url 直接返回 []
        # 情况②  URL 已配置但 Server 未启动 → call_mcp_tool 抛异常 → except 捕获 → 返回 []
        # 两种情况都不会抛出异常，节点始终正常返回
        r = await web_search_node(state)
        print(f"\n情况①/②  web_search_results={r['web_search_results']!r}   期望 []")
        assert isinstance(r["web_search_results"], list)

        print("\n  ℹ️  情况③ Server 正常运行（5.10 节已启动 web_search_server.py）:")
        print("     web_search_results 返回含 title / url / snippet 的列表，≥1 条")
        print("     → generate_direct_node 进入 web_augmented 模式")

        print("\n✅ web_search_node：无论 Server 状态如何，节点均正常返回（不抛异常）")

    # ── 测试 generate_direct_node ───────────────────────────────
    async def test_generate_direct():
        print("\n" + "=" * 60)
        print("【generate_direct_node】低置信度直答：两种模式")
        print("=" * 60)

        base_state = {
            **BASE,
            "original_query":   "LlamaFactory 怎么配置 LoRA 微调 Qwen VL",
            "messages":         [HumanMessage(content="LlamaFactory 怎么配置 LoRA 微调 Qwen VL")],
            "confidence":       0.30,
            "existing_summary": None,
        }

        # 模式①  web_search_results 为空 → llm_direct
        #         正文末尾追加 ⚠️ 说明，提示来自通用知识而非课程内容
        s1 = {**base_state, "web_search_results": []}
        r1 = await generate_direct_node(s1)
        print(f"\n模式①  无 Web 结果  → answer_mode={r1['answer_mode']!r}   期望 llm_direct")
        print(f"  ⚠️ 说明已追加     : {'⚠️' in r1['answer']}")
        assert r1["answer_mode"] == "llm_direct"
        assert "⚠️" in r1["answer"]

        # 模式②  web_search_results 非空 → web_augmented
        #         URL 通过 sources 字段传前端折叠展示，正文不追加 ⚠️
        s2 = {**base_state, "web_search_results": [
            {"title": "LlamaFactory 官方文档",
             "url":   "https://example.com/llamafactory",
             "snippet": "LlamaFactory 支持 LoRA、QLoRA 等多种微调方式，"
                        "通过 YAML 配置文件指定模型路径和数据集..."},
        ]}
        r2 = await generate_direct_node(s2)
        print(f"\n模式②  有 Web 结果  → answer_mode={r2['answer_mode']!r}   期望 web_augmented")
        print(f"  sources（URL）   : {r2['sources']}")
        assert r2["answer_mode"] == "web_augmented"
        assert len(r2["sources"]) > 0

        print("\n✅ generate_direct_node 两种模式通过")

    # ── 测试 generate_general_node ──────────────────────────────
    async def test_generate_general():
        print("\n" + "=" * 60)
        print("【generate_general_node】通用问题直答：两种模式")
        print("=" * 60)

        base_state = {
            **BASE,
            "original_query": "今天是几号",
            "messages":       [HumanMessage(content="今天是几号")],
        }

        # 模式①  无 Web 结果 → general 模式
        #         structured_output.confidence 写死 1.0（通用问题不走检索）
        s1 = {**base_state, "web_search_results": []}
        r1 = await generate_general_node(s1)
        print(f"\n模式①  无 Web 结果  → answer_mode={r1['answer_mode']!r}   期望 general")
        print(f"  confidence       : {r1['structured_output']['confidence']}   期望 1.0")
        assert r1["answer_mode"] == "general"
        assert r1["structured_output"]["confidence"] == 1.0

        # 模式②  有 Web 结果 → web_augmented 模式
        #         联网搜索结果注入 {web_context} 占位符，web_context 空时占位符自然消失
        s2 = {
            **base_state,
            "original_query": "BGE-M3 最新版本是什么",
            "messages":       [HumanMessage(content="BGE-M3 最新版本是什么")],
            "web_search_results": [
                {"title": "BGE-M3 GitHub",
                 "url":   "https://example.com/bge-m3",
                 "snippet": "BGE-M3 v1.2 已发布，新增混合检索支持..."},
            ],
        }
        r2 = await generate_general_node(s2)
        print(f"\n模式②  有 Web 结果  → answer_mode={r2['answer_mode']!r}   期望 web_augmented")
        assert r2["answer_mode"] == "web_augmented"

        print("\n✅ generate_general_node 两种模式通过")

    # ── 测试 enqueue_pending_node ────────────────────────────────
    async def test_enqueue_pending():
        print("\n" + "=" * 60)
        print("【enqueue_pending_node】低置信度问题入队（纯副作用）")
        print("=" * 60)

        state = {
            **BASE,
            "original_query": "Qwen VL 微调的最佳学习率应该设多少",
            "confidence":     0.28,
        }

        # DB 可用时写入 knowledge_pending_queue（ON CONFLICT DO NOTHING 幂等）
        # DB 不可用时 except 静默捕获
        # 两种情况都返回 {}，不影响已生成的回答
        r = await enqueue_pending_node(state)
        print(f"\n返回值  : {r!r}   期望 {{}}（DB 可用写入，不可用静默跳过）")
        assert r == {}

        print("\n✅ enqueue_pending_node 始终返回 {}")

    # ── 测试 save_memory_node ────────────────────────────────────
    async def test_save_memory():
        print("\n" + "=" * 60)
        print("【save_memory_node】摘要保存：两种触发情况")
        print("=" * 60)

        # 模拟 10 轮有实质内容的课程对话（供 compress_to_summary 压缩）
        real_msgs = [
            HumanMessage(content="商品聚合大模型的双塔召回和 ANN 近似近邻检索有什么关系"),
            AIMessage(content="双塔召回离线生成商品向量并存入向量库，ANN 在线阶段用用户向量找最近邻。双塔生成向量，ANN 完成检索，分工明确。"),
            HumanMessage(content="Hard Negative Sampling 怎么选负样本"),
            AIMessage(content="从与正样本语义相近但标签不同的样本中选负例。BM25 Hard Negative 用关键词召回困难负例，In-Batch Hard Negative 在同批次选最近负例。"),
            HumanMessage(content="LlamaFactory 支持哪些微调方式"),
            AIMessage(content="支持 Full Fine-Tuning、LoRA、QLoRA 和 DoRA 四种。QLoRA 通过 4bit 量化大幅降低显存需求，是主流选择。"),
            HumanMessage(content="Qwen VL 微调的数据格式是什么"),
            AIMessage(content="ShareGPT 格式，每条样本含 messages 列表，图文交错内容放 content 数组，image 字段指本地路径或 base64 编码。"),
            HumanMessage(content="BGE-M3 的三种检索模式分别是什么"),
            AIMessage(content="稠密检索（Dense 向量内积）、稀疏检索（类 BM25 关键词权重）和多向量检索（ColBERT MaxSim）。三种模式可 RRF 融合使用。"),
            HumanMessage(content="混合检索里稀疏和稠密分数怎么融合"),
            AIMessage(content="RRF 倒数排名融合：score=1/(k+rank_dense)+1/(k+rank_sparse)，k 取 60。或线性加权 α*dense+(1-α)*sparse，α 按任务调节。"),
            HumanMessage(content="Reranker 精排阈值怎么定"),
            AIMessage(content="在验证集画 P-R 曲线选 F1 最高点。课程默认 0.75：≥0.75 高置信度走 RAG 生成，低于此值走低置信度分支兜底。"),
            HumanMessage(content="多模态对齐训练是什么意思"),
            AIMessage(content="让视觉编码器输出空间与 LLM token 空间对齐。通过 MLP Projector 把图像特征映射为 LLM 可理解向量，预训练阶段先固定 LLM 只训练 Projector。"),
            HumanMessage(content="课程里 ANN 索引参数 ANN_EF 是什么意思"),
            AIMessage(content="ANN_EF 是 HNSW 索引搜索时的 ef 参数，控制搜索范围大小。ef=64 维护 64 个候选节点，值越大召回率越高但速度越慢。"),
            HumanMessage(content="MemorySaver 和 DB 存摘要有什么区别"),
            AIMessage(content="MemorySaver 保存完整 State 对象进程重启后丢失，是会话级缓存。DB 存摘要持久化压缩后文本，重启可恢复，是跨会话记忆核心。"),
        ]

        # 情况①  should_summarize=False（< 10 轮）→ 直接 UPSERT，跳过 compress_to_summary
        s1 = {
            **BASE,
            "messages":         real_msgs[:6],   # 3 轮对话
            "should_summarize": False,
            "existing_summary": None,
        }
        r1 = await save_memory_node(s1)
        print(f"\n情况①  should_summarize=False（3 轮）→ 返回 {r1!r}")
        print("         跳过 compress_to_summary，直接 UPSERT qa_sessions")
        assert r1 == {}

        # 情况②  should_summarize=True（10 轮实质对话）→ LLM 压缩 → UPSERT
        #         compress_to_summary 接收 real_msgs（含课程实质内容），
        #         生成结构化"学员画像摘要"后存入 qa_sessions.summary
        s2 = {
            **BASE,
            "messages":         real_msgs,       # 10 轮有实质内容的对话
            "should_summarize": True,
            "existing_summary": None,
        }
        r2 = await save_memory_node(s2)
        print(f"\n情况②  should_summarize=True（10 轮）→ 返回 {r2!r}")
        print("         compress_to_summary 已被调用，LLM 将 10 轮对话压缩为学员画像摘要")
        print("\n  验证压缩结果（DB 可用时执行）：")
        print("  SELECT summary, summary_version FROM qa_sessions")
        print(f"  WHERE thread_id = 'student_{BASE['student_id']}_session_{BASE['session_id']}';")
        assert r2 == {}

        print("\n✅ save_memory_node 两种情况均返回 {}")
```

然后在 `asyncio.run` 调用区追加：

```
    asyncio.run(test_generate_rag())
    asyncio.run(test_web_search())
    asyncio.run(test_generate_direct())
    asyncio.run(test_generate_general())
    asyncio.run(test_enqueue_pending())
    asyncio.run(test_save_memory())
```

**预期输出**（LLM 生成内容有波动，关注 `answer_mode` / 断言字段）：

```
============================================================
【generate_rag_node】高置信度 RAG 生成
============================================================

输入 ranked_chunks : 2 条
输出 answer_mode   : 'rag'   ← 期望 rag
输出 sources       : ['sample2.md']
输出 answer（节选）:
  双塔召回模型由用户塔和商品塔两部分组成，用户塔负责实时编码用户特征...
should_summarize   : False  （消息数 < 20 → False）

✅ generate_rag_node 通过

============================================================
【web_search_node】静默降级验证
============================================================

情况①/②  web_search_results=[]   期望 []

  ℹ️  情况③ Server 正常运行（5.10 节已启动 web_search_server.py）:
     web_search_results 返回含 title / url / snippet 的列表，≥1 条
     → generate_direct_node 进入 web_augmented 模式

✅ web_search_node：无论 Server 状态如何，节点均正常返回（不抛异常）

============================================================
【generate_direct_node】低置信度直答：两种模式
============================================================

模式①  无 Web 结果  → answer_mode='llm_direct'   期望 llm_direct
  ⚠️ 说明已追加     : True

模式②  有 Web 结果  → answer_mode='web_augmented'   期望 web_augmented
  sources（URL）   : ['https://example.com/llamafactory']

✅ generate_direct_node 两种模式通过

============================================================
【generate_general_node】通用问题直答：两种模式
============================================================

模式①  无 Web 结果  → answer_mode='general'   期望 general
  confidence       : 1.0   期望 1.0

模式②  有 Web 结果  → answer_mode='web_augmented'   期望 web_augmented

✅ generate_general_node 两种模式通过

============================================================
【enqueue_pending_node】低置信度问题入队（纯副作用）
============================================================

返回值  : {}   期望 {}（DB 可用写入，不可用静默跳过）

✅ enqueue_pending_node 始终返回 {}

============================================================
【save_memory_node】摘要保存：两种触发情况
============================================================

情况①  should_summarize=False（3 轮）→ 返回 {}
         跳过 compress_to_summary，直接 UPSERT qa_sessions

情况②  should_summarize=True（10 轮）→ 返回 {}
         compress_to_summary 已被调用，LLM 将 10 轮对话压缩为学员画像摘要

  验证压缩结果（DB 可用时执行）：
  SELECT summary, summary_version FROM qa_sessions
  WHERE thread_id = 'student_stu-test-001_session_sess-test-001';

✅ save_memory_node 两种情况均返回 {}
```

---

## 章节总结[¶](#_5 "Permanent link")

- **`generate_rag_node`**：`messages[:-1]` 去掉最后一条 HumanMessage，避免问题在上下文里重复出现
- **`web_search_node`**：Web 搜索是可选增强，任何异常必须静默降级，不能阻断回答流程
- **`generate_direct_node`**：有 Web 结果 → `web_augmented`（URL 走 sources 字段由前端展示）；无结果 → `llm_direct`（正文追加 ⚠️ 说明）
- **`generate_general_node`**：`web_context` 空字符串技巧——占位符自然消失，Prompt 模板无需 if/else 分支
- **`enqueue_pending_node` / `save_memory_node`**：纯副作用节点，失败静默，都返回 `{}`
- **`should_summarize`**：由生成节点写入，`save_memory_node` 读取，≥10 轮触发摘要压缩

**下一节 `5.15 图装配（graph.py）`** 将上述 10 个节点连接成 LangGraph `StateGraph`，定义条件边（`is_high_confidence` / `query_type` 路由），编译图并挂载 `MemorySaver`。
