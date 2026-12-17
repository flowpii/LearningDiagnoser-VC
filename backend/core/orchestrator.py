# backend/core/orchestrator.py
# Orchestrator（编排者）：
#   ① 意图识别 recognize_intent：判断请求走「全链路 pipeline」还是「只拆靶图」
#   ② 多 Agent 串联：Architect → MaterialSmith → Critic，汇总 fully_valid 四条件
#      fully_valid = 靶图 status=ok + 无 M Issue + 必填槽位全 generated(degraded=0) + critic.passed
#   ③ 两种消费形态：run_pipeline（一次性返回结果）/ iter_pipeline（逐阶段 yield 进度+结果，供 SSE）

import time
from typing import Any, AsyncIterator, Literal

from pydantic import BaseModel

from backend.agents.architect.graph import run_architect
from backend.agents.critic.graph import run_critic
from backend.agents.material_smith.graph import run_material_smith
from backend.core.exceptions import InvalidInputError
from backend.core.knowledge import extract_knowledge
from backend.core.llm_factory import get_structured_llm, is_local_llm_mode
from backend.core.logger import get_logger
from backend.core.retry import with_retry

logger = get_logger(__name__)

INTENT_FULL_PIPELINE = "full_pipeline"
INTENT_BUILD_GRAPH = "build_graph"
ALLOWED_INTENTS = (INTENT_FULL_PIPELINE, INTENT_BUILD_GRAPH)

INTENT_SYSTEM_PROMPT = """你是学习诊断系统的意图路由器。判断用户请求属于哪一类：
- full_pipeline：用户给出一个待学知识点，希望系统完成「拆靶图 → 配材料 → 语义评审」全链路；
- build_graph：用户明确只要求拆出渐构靶图，不需要生成材料。
只输出 intent 字段。"""


class IntentOutput(BaseModel):
    intent: Literal["full_pipeline", "build_graph"]
    reason: str = ""


async def recognize_intent(message: str, *, llm: Any = None) -> str:
    """意图识别（带三层兜底）：无法识别或失败一律退回 full_pipeline。"""
    if not isinstance(message, str) or not message.strip():
        raise InvalidInputError("message 不能为空", agent_type="intent")

    # 本地确定性模式：不访问外部大模型，按关键词判断是否「只拆靶图」。
    if llm is None and is_local_llm_mode():
        low = message.strip().lower()
        only_graph = ("靶图" in low) and any(
            w in low for w in ("只", "仅", "单独", "不要材料", "拆个", "拆一下", "拆出")
        )
        return INTENT_BUILD_GRAPH if only_graph else INTENT_FULL_PIPELINE

    @with_retry(agent_type="intent")
    async def _invoke() -> dict[str, Any]:
        _llm = llm or get_structured_llm("intent", IntentOutput)
        out = await _llm.ainvoke(
            [
                {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                {"role": "user", "content": f"用户请求：{message.strip()}"},
            ]
        )
        if isinstance(out, dict):
            data = out
        elif hasattr(out, "model_dump"):
            data = out.model_dump()
        else:
            data = {}
        intent = data.get("intent")
        if intent not in ALLOWED_INTENTS:
            intent = INTENT_FULL_PIPELINE
        return {"intent": intent}

    result = await _invoke()
    return str(result.get("intent", INTENT_FULL_PIPELINE))


async def _pipeline_events(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    architect_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """全链路核心实现（async generator）：阶段开始先 yield ("progress", stage)，结束时 yield ("result", 汇总)。"""
    if not isinstance(knowledge, str) or not knowledge.strip():
        raise InvalidInputError("knowledge 不能为空", agent_type="orchestrator")

    started = time.monotonic()
    knowledge = extract_knowledge(knowledge)
    _architect = architect_fn or run_architect
    _smith = material_smith_fn or run_material_smith
    _critic = critic_fn or run_critic

    # ── Agent 1：Architect 拆靶图 ──
    yield ("progress", "architect")
    arch = await _architect(
        knowledge, knowledge_class=knowledge_class, max_repair=max_repair
    )
    graph = arch.get("graph")
    arch_status = arch.get("status") or ("failed" if arch.get("fallback_used") else "ok")
    arch_issues = arch.get("issues") or []
    if not graph or arch_status == "failed":
        duration_ms = int((time.monotonic() - started) * 1000)
        logger.warning(
            "pipeline.architect_failed", knowledge=knowledge, status=arch_status
        )
        yield (
            "result",
            {
                "knowledge": knowledge,
                "status": "failed",
                "fully_valid": False,
                "target_graph": graph,
                "target_graph_status": arch_status,
                "architect_issues": arch_issues,
                "materials": [],
                "material_issues": [],
                "slot_count": 0,
                "degraded_count": 0,
                "critic": {"scores": {}, "issues": [], "passed": False},
                "duration_ms": duration_ms,
                "error": arch.get("error") or "靶图拆解失败",
            },
        )
        return

    # ── Agent 2：MaterialSmith 产材料 ──
    yield ("progress", "material_smith")
    sm = await _smith(graph)
    materials = sm.get("materials") or []
    material_issues = sm.get("issues") or []
    degraded_count = int(sm.get("degraded_count") or 0)
    slot_count = int(sm.get("slot_count") or 0)

    # ── Agent 3：Critic 语义评审 ──
    yield ("progress", "critic")
    critic = await _critic(graph, materials)
    critic_passed = bool(critic.get("passed"))

    fully_valid = (
        arch_status == "ok"
        and not material_issues
        and degraded_count == 0
        and critic_passed
    )
    status = "ok" if fully_valid else "degraded"
    duration_ms = int((time.monotonic() - started) * 1000)
    logger.info(
        "pipeline.finished",
        knowledge=knowledge,
        status=status,
        fully_valid=fully_valid,
        slots=slot_count,
        degraded=degraded_count,
        duration_ms=duration_ms,
    )
    yield (
        "result",
        {
            "knowledge": knowledge,
            "status": status,
            "fully_valid": fully_valid,
            "target_graph": graph,
            "target_graph_status": arch_status,
            "architect_issues": arch_issues,
            "materials": materials,
            "material_issues": material_issues,
            "slot_count": slot_count,
            "degraded_count": degraded_count,
            "critic": {
                "scores": critic.get("scores") or {},
                "issues": critic.get("issues") or [],
                "passed": critic_passed,
            },
            "duration_ms": duration_ms,
            "error": None,
        },
    )


async def iter_pipeline(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    architect_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """流式版全链路：先 yield ("progress", stage) 再 yield ("result", result)。

    stage ∈ {"architect", "material_smith", "critic"}（与 SSE 进度映射对齐）。
    """
    async for kind, payload in _pipeline_events(
        knowledge,
        knowledge_class=knowledge_class,
        max_repair=max_repair,
        architect_fn=architect_fn,
        material_smith_fn=material_smith_fn,
        critic_fn=critic_fn,
    ):
        yield (kind, payload)


async def run_pipeline(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    architect_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
) -> dict[str, Any]:
    """全链路：Architect → MaterialSmith → Critic，汇总 fully_valid。

    支持 agent 函数注入（测试用 Fake 替换真实 LLM 调用）。
    """
    result: dict[str, Any] | None = None
    async for kind, payload in _pipeline_events(
        knowledge,
        knowledge_class=knowledge_class,
        max_repair=max_repair,
        architect_fn=architect_fn,
        material_smith_fn=material_smith_fn,
        critic_fn=critic_fn,
    ):
        if kind == "result":
            result = payload
    assert result is not None  # _pipeline_events 必定 yield 一次 result
    return result

