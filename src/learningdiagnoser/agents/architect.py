"""Architect 三段式：生成 → 校验 → 修复/降级。"""
from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, cast

from learningdiagnoser.core.config import (
    BACKOFF_BASE_SECONDS,
    MAX_ERRORS_IN_PROMPT,
    settings,
)
from learningdiagnoser.core.exceptions import LlmError, RetryableLlmError
from learningdiagnoser.core.llm import LlmClient
from learningdiagnoser.core.retry import call_with_backoff
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

MAX_ERROR_MESSAGE_CHARS = 120

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。
只输出 JSON，字段严格遵循给定 schema，不写任何解释文字。
knowledge_class 只能是 concept_only 或 relation_with_context。
判别模型必须给负概念；联结模型必须给 relation_type 与 mediators。"""

SCHEMA_HINT = """{knowledge_class, submodels[], deps[], entry[], exit[], four_dim{}}
role ∈ {input_concept, output_concept, relation}
model_type ∈ {discriminative, associative}
relation_type ∈ {constant, positive, negative, linear, nonlinear, proportional, inverse}"""


@dataclass
class Request:
    knowledge: str
    learner_profile: dict[str, Any]
    knowledge_class: str = "auto"


@dataclass
class ArchitectResult:
    graph: dict[str, Any]
    status: str                      # ok | degraded | failed
    issues: list[Issue] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    semantic_attempts: int = 0
    transport_attempts: int = 0
    needs_human: bool = False

    @property
    def ok(self) -> bool:
        return self.status == "ok"


class Architect:
    def __init__(self, llm: LlmClient,
                 *, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> None:
        self._llm = llm
        self._sleep = sleep

    async def build(self, req: Request) -> ArchitectResult:
        transport_total = 0
        issues: list[Issue] = []
        graph: dict[str, Any] | None = None

        for semantic_attempt in range(1, settings.semantic_retries + 2):
            user = self._user_prompt(req, issues)
            graph, transport_used = await self._call_with_transport_retry(user)
            transport_total += transport_used
            issues = validate_target_graph(graph)
            if not issues:
                return ArchitectResult(
                    graph=graph, status="ok",
                    semantic_attempts=semantic_attempt,
                    transport_attempts=transport_total,
                )

        degraded, warnings, need_human = degrade(graph or {}, issues)
        return ArchitectResult(
            graph=degraded,
            status="degraded" if degraded else "failed",
            issues=issues,
            warnings=warnings,
            semantic_attempts=settings.semantic_retries + 1,
            transport_attempts=transport_total,
            needs_human=need_human,
        )

    async def _call_with_transport_retry(self, user: str) -> tuple[dict[str, Any], int]:
        used = {"n": 0}

        async def once() -> dict[str, Any]:
            used["n"] += 1
            raw = await self._llm.complete_json(
                system=SYSTEM_PROMPT, user=user, schema_hint=SCHEMA_HINT
            )
            return cast(dict[str, Any], json.loads(raw))

        try:
            graph = await call_with_backoff(
                once,
                attempts=settings.transport_attempts,
                base=BACKOFF_BASE_SECONDS,
                retry_on=(TimeoutError, json.JSONDecodeError, RetryableLlmError),
                sleep=self._sleep,
            )
        except (TimeoutError, json.JSONDecodeError, RetryableLlmError) as exc:
            raise LlmError(f"传输层重试耗尽：{exc!r}") from exc
        return graph, used["n"]

    def _user_prompt(self, req: Request, issues: list[Issue]) -> str:
        base: dict[str, Any] = {
            "knowledge": req.knowledge,
            "learner_profile": req.learner_profile,
            "knowledge_class": req.knowledge_class,
        }
        if not issues:
            return json.dumps(base, ensure_ascii=False)
        base["previous_errors"] = [
            {
                "rule": i.rule,
                "code": i.code,
                "path": i.path,
                "message": i.message[:MAX_ERROR_MESSAGE_CHARS],
            }
            for i in issues[:MAX_ERRORS_IN_PROMPT]
        ]
        return json.dumps(base, ensure_ascii=False)


def degrade(graph: dict[str, Any], issues: list[Issue]) -> tuple[dict[str, Any], list[str], bool]:
    """按 knowledge_class 降到最小可用靶图；拿不到任何模型时返回空图并要求人工。"""
    warnings = [f"本次拆分未通过完整性校验：{i.rule}:{i.code}" for i in issues[:5]]
    subs = [s for s in graph.get("submodels") or [] if isinstance(s, dict)]
    kc = graph.get("knowledge_class")

    if kc == "concept_only":
        keep = [s for s in subs if s.get("model_type") == "discriminative"][:1]
        if not keep:
            return {}, warnings + ["无可降级的判别模型，需人工介入"], True
        sid = keep[0]["id"]
        return (
            {**graph, "submodels": keep, "deps": [], "entry": [sid], "exit": [sid],
             "status": "draft"},
            warnings + ["已降级为单判别模型靶图"],
            False,
        )

    rel = next((s for s in subs if s.get("role") == "relation"), None)
    ins = [s for s in subs if s.get("role") == "input_concept"][:1]
    outs = [s for s in subs if s.get("role") == "output_concept"][:1]
    keep = ins + outs + ([rel] if rel else [])
    if not rel or not ins or not outs:
        return {}, warnings + ["两端判别模型或联结模型缺失，无法降级"], True

    deps = [{"from": s["id"], "to": rel["id"], "kind": "required"} for s in ins + outs]
    return (
        {**graph, "submodels": keep, "deps": deps,
         "entry": [s["id"] for s in ins + outs], "exit": [rel["id"]],
         "status": "draft"},
        warnings + ["已降级为单联结模型靶图（含两端判别模型）"],
        False,
    )


def request_hash(req: Request) -> str:
    payload = json.dumps(
        {"k": req.knowledge, "p": req.learner_profile, "c": req.knowledge_class},
        ensure_ascii=False, sort_keys=True,
    )
    return hashlib.sha256(payload.encode()).hexdigest()[:16]
