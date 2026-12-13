"""MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field, fields
from typing import Protocol

from m0.validator.material import (
    Issue,
    check_factor_binding,
    validate_material,
    validate_materials,
)

MAX_CONCURRENCY = 6
MAX_REWRITE = 2
SHARD_TIMEOUT_SECONDS = 30.0
MAX_ERRORS_IN_PROMPT = 20
VERIFY = "verify"


class LlmClient(Protocol):
    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        ...


@dataclass(frozen=True)
class Shard:
    submodel_id: str
    type: str


@dataclass
class Material:
    material_id: str
    submodel_id: str
    type: str
    title: str
    content: str
    align: dict = field(default_factory=dict)
    causal: dict | None = None
    source: str = "generated"          # generated | template
    warnings: list[str] = field(default_factory=list)
    # 只有 factor / relation 材料会用到；缺了它们，M6 与 M7 拿不到材料侧声明
    variables: list[str] = field(default_factory=list)
    relation_type: str | None = None


@dataclass
class MaterialResult:
    materials: list[Material] = field(default_factory=list)
    degraded: list[str] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """逐片层面：没有兜底材料、没有分片异常。"""
        return not self.degraded

    @property
    def fully_valid(self) -> bool:
        """整套层面：M1 齐全 / M2 数量下限 / M8 去重 也全过。

        `ok` 只反映单片结果，不反映整套齐全；两者分开，避免「分片都合法、
        整套缺一半」被静默放行。
        """
        return self.ok and not self.issues


def plan_explain_shards(graph: dict) -> list[Shard]:
    """阶段一：除 verify 外的全部材料。"""
    shards: list[Shard] = []
    for sub in graph.get("submodels") or []:
        for t in sub.get("materials_required") or []:
            if t != VERIFY:
                shards.append(Shard(sub["id"], t))
    return shards


def plan_verify_shards(graph: dict) -> list[Shard]:
    """阶段二：只出 verify，输入依赖阶段一的产物标题。"""
    return [
        Shard(sub["id"], VERIFY)
        for sub in graph.get("submodels") or []
        if VERIFY in (sub.get("materials_required") or [])
    ]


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
    def __init__(self, llm: LlmClient) -> None:
        self._llm = llm

    async def build(self, graph: dict, diagnosis: dict) -> MaterialResult:
        result = MaterialResult()
        sem = asyncio.Semaphore(MAX_CONCURRENCY)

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

        # M1 / M2 / M8 只有拿到整组材料才判得了，必须在这里补一次
        result.issues = validate_materials(graph, result.materials)
        return result

    def _collect(self, result: MaterialResult, shards: list[Shard],
                 outcomes: list) -> list[Material]:
        kept: list[Material] = []
        for shard, outcome in zip(shards, outcomes):
            if isinstance(outcome, Exception):
                result.degraded.append(f"{shard.submodel_id}/{shard.type}: {outcome!r}")
                continue
            if outcome.source == "template":
                result.degraded.append(f"{shard.submodel_id}/{shard.type}: 模板兜底")
            result.materials.append(outcome)
            if outcome.type != VERIFY:
                kept.append(outcome)
        return kept

    async def _make(
        self, graph: dict, diagnosis: dict, shard: Shard,
        sem: asyncio.Semaphore, hints: dict | None = None,
    ) -> Material:
        issues: list[Issue] = []
        for _attempt in range(1, MAX_REWRITE + 2):
            async with sem:
                raw = await asyncio.wait_for(
                    self._llm.complete_json(
                        system=SYSTEM_PROMPT,
                        user=self._user_prompt(graph, diagnosis, shard, issues, hints),
                        schema_hint=MATERIAL_SCHEMA_HINT,
                    ),
                    timeout=SHARD_TIMEOUT_SECONDS,
                )
            material = parse_material(raw)
            issues = validate_material(graph, material)
            if material.type == "factor":
                issues += check_factor_binding(graph, material.__dict__)
            if not issues:
                return material
        return template_fallback(shard, issues)

    def _user_prompt(self, graph: dict, diagnosis: dict, shard: Shard,
                     issues: list[Issue], hints: dict | None) -> str:
        sub = next(s for s in graph["submodels"] if s["id"] == shard.submodel_id)
        payload: dict = {
            "submodel": sub,
            "diagnosis": diagnosis,
            "material_type": shard.type,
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


SYSTEM_PROMPT = """你是学习材料生成器。只输出单个材料对象的 JSON。
例子的 causal 必须说明「因何归入/推出何结论」，不能只陈述相关性。
对比例组必须给两个特定例子并点明差异维度。"""

MATERIAL_SCHEMA_HINT = """{material_id, submodel_id, type, title, content,
align:{upper_ref, lower_refs[]}, causal:{cause, effect}|null,
variables[]（仅 factor）, relation_type（仅 relation，须与靶图同名同值）}"""


def template_fallback(shard: Shard, issues: list[Issue]) -> Material:
    """兜底材料：可用但显式标注未通过校验，绝不冒充 generated。"""
    return Material(
        material_id=f"tpl_{shard.submodel_id}_{shard.type}",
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
