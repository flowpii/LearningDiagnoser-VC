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

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。只输出一个 JSON 对象，不写解释、不包 Markdown 代码块。

必须同时满足以下硬约束（任一条不满足都会被打回重写）：
1. knowledge_class 只能是 concept_only 或 relation_with_context。
2. 子模型数量 1–7，id 唯一。
3. role 只能是 input_concept / output_concept / relation；model_type 只能是 discriminative / associative。
4. concept_only 靶图里不得出现 associative 或 relation 子模型。
5. 每个 discriminative 子模型必须在 output_space 给 concept 与至少一个 negative；负概念不得与 concept 同名。
6. 每个 associative 子模型必须给 relation_type（constant/positive/negative/linear/nonlinear/proportional/inverse）与非空 mediators。
7. role 是子模型在靶图中的位置，不是内容的标签。当 knowledge_class 为 relation_with_context 时，
   必须恰好有一个 role=relation 的子模型，并同时存在 role=input_concept 与 role=output_concept 的子模型；
   deps 必须同时包含 {"from": "<input_concept 的 id>", "to": "<relation 的 id>", "kind": "required"}
   与 {"from": "<output_concept 的 id>", "to": "<relation 的 id>", "kind": "required"} 两条。
8. deps 里 kind 只能是 required 或 soft；deps 不得成环。
9. 每个子模型的 materials_required 必须是数组且必含 verify：
   discriminative 用 ["upper", "lower", "positive", "negative", "contrast", "verify"]；
   associative 用 ["upper", "lower", "factor", "relation", "verify"]。
10. entry 为入度为 0 的子模型 id 列表，exit 为出度为 0 的子模型 id 列表，两者都不能为空。"""

SCHEMA_HINT = """{
 "knowledge_class": "concept_only | relation_with_context",
 "submodels": [{"id": "sm1", "role": "...", "name": "...", "model_type": "...",
   "input_space": {"signal": ["..."], "notes": "..."},
   "output_space": {"concept": "...", "negative": ["..."]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": [],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
   "mastery": {"level": 0, "evidence": []}}],
 "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
 "entry": ["sm1"], "exit": ["sm3"],
 "four_dim": {"origin": "generated", "direction": "bottom_up", "agent": "architect", "reuse": null},
 "status": "draft"
}

完整示例（知识点：召回策略 与 召回率 的关系）：
{"knowledge_class": "relation_with_context",
 "submodels": [
  {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
   "input_space": {"signal": ["是否并行两路召回", "两路结果是否合并后统一排序"], "notes": "两路都要有"},
   "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["单路向量召回"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
   "mastery": {"level": 0, "evidence": []}},
  {"id": "sm2", "role": "output_concept", "name": "召回率", "model_type": "discriminative",
   "input_space": {"signal": ["被召回的文档数 / 库中全部相关文档数"], "notes": "分母是应召回全集"},
   "output_space": {"concept": "召回率", "negative": ["准确率"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["准确率"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
   "mastery": {"level": 0, "evidence": []}},
  {"id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
   "input_space": {"signal": ["召回通路数", "topK", "过滤条件严格度"], "notes": "三者可独立变化"},
   "output_space": {"concept": "召回率", "negative": []},
   "mediators": ["topK", "过滤条件严格度", "查询改写质量"], "relation_type": "nonlinear",
   "properties": [], "contrast_set": [],
   "materials_required": ["upper", "lower", "factor", "relation", "verify"],
   "mastery": {"level": 0, "evidence": []}}],
 "deps": [{"from": "sm1", "to": "sm3", "kind": "required"},
          {"from": "sm2", "to": "sm3", "kind": "required"}],
 "entry": ["sm1", "sm2"], "exit": ["sm3"],
 "four_dim": {"origin": "generated", "direction": "bottom_up", "agent": "architect", "reuse": null},
 "status": "draft"}"""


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
