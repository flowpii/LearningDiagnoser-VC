"""MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field, fields
from typing import Any

from learningdiagnoser.agents.critic import Critic, CriticReport
from learningdiagnoser.core.config import (
    BACKOFF_BASE_SECONDS,
    MAX_ERRORS_IN_PROMPT,
    settings,
)
from learningdiagnoser.core.exceptions import RetryableLlmError
from learningdiagnoser.core.llm import LlmClient
from learningdiagnoser.core.retry import call_with_backoff
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.schema.material import Material
from learningdiagnoser.validators.material_rules import validate_material, validate_materials
from learningdiagnoser.validators.target_graph_rules import check_factor_binding

VERIFY = "verify"

# 每类材料的最少条数：不足这个数，M2 无论如何过不了
MIN_COUNT = {"positive": 3, "negative": 2}
DEFAULT_MIN_COUNT = 1


def min_count(material_type: str) -> int:
    return MIN_COUNT.get(material_type, DEFAULT_MIN_COUNT)


@dataclass(frozen=True)
class Shard:
    """一个槽位 = 一条材料。同一子模型的同类材料按 slot 展开成多片，
    否则「一片只产一条」永远凑不满 M2 的正例 3 / 负例 2。"""

    submodel_id: str
    type: str
    slot: int = 0

    @property
    def material_id(self) -> str:
        return f"mat_{self.submodel_id}_{self.type}_{self.slot + 1}"


@dataclass
class MaterialResult:
    materials: list[Material] = field(default_factory=list)
    degraded: list[str] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
    expected_slots: list[str] = field(default_factory=list)
    critic: CriticReport | None = None

    @property
    def ok(self) -> bool:
        """逐片层面：没有兜底材料、没有分片异常。"""
        return not self.degraded

    @property
    def missing_slots(self) -> list[str]:
        """必填槽位里没能拿到 generated 材料的那些（模板兜底、分片异常都算缺）。"""
        generated = {m.material_id for m in self.materials if m.source == "generated"}
        return [slot for slot in self.expected_slots if slot not in generated]

    @property
    def fully_valid(self) -> bool:
        """整套层面：无 Issue、必填槽位全拿到 generated 材料，且语义评审通过。

        `ok` 只反映逐片结果，不反映整套齐全；`issues` 只放 M 规则，C 规则在 `critic` 里，
        两者分开存，避免「规则全过但语义没眼看」被静默放行。
        """
        return (bool(self.expected_slots) and not self.issues and not self.missing_slots
                and self.critic is not None and self.critic.passed)


def plan_explain_shards(graph: dict[str, Any]) -> list[Shard]:
    """阶段一：除 verify 外的全部材料，按 MIN_COUNT 展开成多槽位。"""
    shards: list[Shard] = []
    for sub in graph.get("submodels") or []:
        for t in sub.get("materials_required") or []:
            if t == VERIFY:
                continue
            for slot in range(min_count(t)):
                shards.append(Shard(sub["id"], t, slot))
    return shards


def plan_verify_shards(graph: dict[str, Any]) -> list[Shard]:
    """阶段二：只出 verify，输入依赖阶段一的产物标题。"""
    shards: list[Shard] = []
    for sub in graph.get("submodels") or []:
        if VERIFY not in (sub.get("materials_required") or []):
            continue
        for slot in range(min_count(VERIFY)):
            shards.append(Shard(sub["id"], VERIFY, slot))
    return shards


def summarize_for_verify(materials: list[Material]) -> dict[str, list[str]]:
    """只传标题与类型，不传正文。"""
    out: dict[str, list[str]] = {}
    for m in materials:
        out.setdefault(m.submodel_id, []).append(f"{m.type}:{m.title}")
    return out


_MATERIAL_FIELDS = {f.name for f in fields(Material)}


def parse_material(raw: str) -> Material:
    """只取 schema 内的字段：模型多给一个键不该把整片打成异常。"""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("单个材料必须是 JSON 对象")
    return Material(**{k: v for k, v in data.items() if k in _MATERIAL_FIELDS})


class MaterialSmith:
    def __init__(self, llm: LlmClient, *, critic: Critic | None = None) -> None:
        self._llm = llm
        # 默认用同一个客户端做语义评审；需要单独打分器时直接注入
        self._critic = critic if critic is not None else Critic(llm)

    async def build(self, graph: dict[str, Any], diagnosis: dict[str, Any]) -> MaterialResult:
        result = MaterialResult()
        sem = asyncio.Semaphore(settings.max_concurrency)

        stage1_shards = plan_explain_shards(graph)
        stage1 = await asyncio.gather(
            *[self._make(graph, diagnosis, s, sem) for s in stage1_shards],
            return_exceptions=True,
        )
        explain = self._collect(result, stage1_shards, stage1)

        stage2_shards = plan_verify_shards(graph)
        hints = summarize_for_verify(explain)
        stage2 = await asyncio.gather(
            *[self._make(graph, diagnosis, s, sem, hints) for s in stage2_shards],
            return_exceptions=True,
        )
        self._collect(result, stage2_shards, stage2)

        result.expected_slots = [s.material_id for s in stage1_shards + stage2_shards]
        # M1 / M2 / M8 只有拿到整组材料才判得了，必须在这里补一次
        result.issues = validate_materials(graph, result.materials)
        # 四道闸门的第三道：规则只能证伪结构，语义得由 Critic 打分
        result.critic = await self._critic.review(graph, result.materials)
        return result

    def _collect(self, result: MaterialResult, shards: list[Shard],
                 outcomes: list[Any]) -> list[Material]:
        kept: list[Material] = []
        for shard, outcome in zip(shards, outcomes):
            if isinstance(outcome, Exception):
                result.degraded.append(
                    f"{shard.submodel_id}/{shard.type}/{shard.slot + 1}: {outcome!r}"
                )
                continue
            if outcome.source == "template":
                result.degraded.append(f"{shard.submodel_id}/{shard.type}/{shard.slot + 1}: 模板兜底")
            result.materials.append(outcome)
            if outcome.type != VERIFY:
                kept.append(outcome)
        return kept

    async def _make(
        self, graph: dict[str, Any], diagnosis: dict[str, Any], shard: Shard,
        sem: asyncio.Semaphore, hints: dict[str, list[str]] | None = None,
    ) -> Material:
        issues: list[Issue] = []
        for _attempt in range(1, settings.semantic_retries + 2):
            user = self._user_prompt(graph, diagnosis, shard, issues, hints)

            async def once() -> str:
                return await self._llm.complete_json(
                    system=SYSTEM_PROMPT, user=user, schema_hint=MATERIAL_SCHEMA_HINT
                )

            async with sem:
                # 限流/网关错误在分片层重发；语义重试只管「材料不合法」，两者不混用
                raw = await asyncio.wait_for(
                    call_with_backoff(
                        once,
                        attempts=settings.transport_attempts,
                        base=BACKOFF_BASE_SECONDS,
                        retry_on=(TimeoutError, RetryableLlmError),
                    ),
                    timeout=settings.shard_timeout_s,
                )
            material = parse_material(raw)
            # 槽位由编排决定，不让模型自己编号（否则多槽位很容易撞车）
            material.material_id = shard.material_id
            issues = validate_material(graph, material)
            if material.type == "factor":
                issues += check_factor_binding(graph, material.__dict__)
            if not issues:
                return material
        return template_fallback(shard, issues)

    def _user_prompt(self, graph: dict[str, Any], diagnosis: dict[str, Any], shard: Shard,
                     issues: list[Issue], hints: dict[str, list[str]] | None) -> str:
        sub = next(s for s in graph["submodels"] if s["id"] == shard.submodel_id)
        payload: dict[str, Any] = {
            "submodel": sub,
            "diagnosis": diagnosis,
            "material_type": shard.type,
            "slot": shard.slot,
            "material_id": shard.material_id,
        }
        if hints:
            payload["existing_examples"] = hints.get(shard.submodel_id, [])
            payload["instruction"] = "生成未见情境的验证材料，不得复用已有例子的场景"
        if issues:
            payload["previous_errors"] = [
                {"rule": i.rule, "code": i.code, "path": i.path, "message": i.message}
                for i in issues[:MAX_ERRORS_IN_PROMPT]
            ]
        return json.dumps(payload, ensure_ascii=False)


SYSTEM_PROMPT = """你是学习材料生成器。只输出一个材料对象的 JSON，不写解释、不包代码块。

硬约束（任一条不满足都会被重写）：
1. type 只能是请求里的 material_type；material_id 与 submodel_id 照请求原样填。
2. positive：content 必须逐字包含子模型 output_space.concept，并给具体现象，不得只写概念名。
3. negative：content 必须写成「现象 b 不是 <靶图负概念>」，且必须逐字引用请求里 negatives 中的至少一个。
4. contrast：align.lower_refs 必须恰含 2 个已有例子的 material_id（一个 positive、一个 negative）。
5. causal：positive/negative/contrast/lower/relation 必须给 {"cause": "...", "effect": "..."} 且两者非空；
   cause 写「因何满足判据」，effect 写「因此归入或推出什么」，不能只陈述相关性。
6. relation：relation_type 必须与请求里的 relation_type 原文一致（不得自创），content 要写出方向关键词：
   constant=不变/恒定；positive=正相关/上升/增加；negative=负相关/下降/减少；
   linear=线性；nonlinear=非线性/边际递减/饱和；proportional=正比；inverse=反比。
7. factor：variables 取请求里 mediators 的子集且至少 1 个，content 写出「输入→中介→输出」。
8. verify：给一个未见场景并要求推测输出；不得复用已有例子的措辞，与任一例子高度相似即打回。
9. upper：写可作为判别依据的条件（满足什么就能归类）。
10. lower：给一个具体现象，并说明它因何归入该概念。"""

MATERIAL_SCHEMA_HINT = """{
 "material_id": "mat_sm1_positive_1",
 "submodel_id": "sm1",
 "type": "positive",
 "title": "正例 1：两路召回合并排序",
 "content": "某电商搜索同时跑向量与关键词两路召回，再把两路结果合并统一排序，这属于 Hybrid 召回。",
 "align": {},
 "causal": {"cause": "两路召回并存且结果融合排序", "effect": "归入 Hybrid 召回"},
 "variables": [],
 "relation_type": null
}
factor 才填 variables；relation 才填 relation_type；contrast 用 align.lower_refs 给两个已有 material_id。"""


def template_fallback(shard: Shard, issues: list[Issue]) -> Material:
    """兜底材料：可用但显式标注未通过校验，绝不冒充 generated。"""
    return Material(
        material_id=f"tpl_{shard.submodel_id}_{shard.type}_{shard.slot + 1}",
        submodel_id=shard.submodel_id,
        type=shard.type,
        title=f"[待补]{shard.type}:{shard.submodel_id}",
        content=TEMPLATE_TEXT.get(shard.type, "该材料由模板占位，需人工补写。"),
        source="template",
        warnings=[f"{i.rule}:{i.code}" for i in issues],
    )


TEMPLATE_TEXT = {
    "upper": "上层材料待补：请写明可作为判别依据的条件，或由输入推测输出的方向。",
    "lower": "下层材料待补：请给一个具体现象，并交代它因何归入该概念。",
    "positive": "正例待补：现象 a 是概念 A（需具体，不得只写概念名）。",
    "negative": "负例待补：现象 b 不是概念 A（负例须取自靶图负概念）。",
    "contrast": "对比例组待补：需两个特定例子，并点明差异维度。",
    "factor": "因素材料待补：列出输入变量、输出变量与中介变量。",
    "relation": "关系材料待补：写明关系类型与变化方向。",
    "property": "性质材料待补：写明该类对象必然具有的性质。",
    "verify": "验证材料待补：给未见输入，要求推测输出。",
}
