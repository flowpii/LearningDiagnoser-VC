# pythonProject


## 一、项目概览

- 根目录：`I:/Inbox/LearningDiagnoser/pythonProject`
- 目录数：6
- 文件数：30
- 文件类型分布：.py 16，.json 10，(无扩展名) 2，.ini 1，.txt 1


## 二、目录骨架

```text
pythonProject/
├── m0/
│   ├── eval/
│   │   # 评测：基准与效果评估
│   │   ├── __init__.py
│   │   └── metrics.py
│   ├── tests/
│   │   # 测试：单元测试与集成测试
│   │   ├── data/
│   │   │
│   │   │   ├── gold_01_hybrid_recall.json
│   │   │   ├── gold_02_recall_vs_precision.json
│   │   │   ├── gold_03_recall_strategy.json
│   │   │   ├── gold_04_reranker.json
│   │   │   ├── gold_05_function.json
│   │   │   ├── gold_06_even_number.json
│   │   │   ├── gold_07_cephalosporin_alcohol.json
│   │   │   ├── gold_08_tcp_handshake.json
│   │   │   ├── gold_09_learning_rate.json
│   │   │   └── gold_10_routing_design.json
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_architect.py
│   │   ├── test_gold_drafts.py
│   │   ├── test_material.py
│   │   ├── test_material_smith.py
│   │   ├── test_metrics.py
│   │   └── test_target_graph.py
│   ├── validator/
│   │
│   │   ├── __init__.py
│   │   ├── material.py
│   │   └── target_graph.py
│   ├── __init__.py
│   ├── architect.py
│   ├── Makefile
│   └── material_smith.py
├── pytest.ini
├── Readme
└── requirements-m0.txt
```


### 2.1 各目录职责与内容

| 目录 | 子项数 | 内容摘要 | 职责推断 |
| --- | --- | --- | --- |
| `pythonProject（根）` | 3 | (无)×1、.ini×1、.txt×1 | — |
| `m0` | 4 | .py×3、(无)×1 | — |
| `m0/eval` | 2 | .py×2 | 评测：基准与效果评估 |
| `m0/tests` | 8 | .py×8 | 测试：单元测试与集成测试 |
| `m0/tests/data` | 10 | .json×10 | — |
| `m0/validator` | 3 | .py×3 | — |


## 三、文件清单

| 路径 | 类型 | 大小 | 行数 |
| --- | --- | --- | --- |
| `Readme` | — | 135.3KB | — |
| `pytest.ini` | ini | 0.1KB | — |
| `requirements-m0.txt` | txt | 0.1KB | — |
| `m0/Makefile` | — | 0.3KB | — |
| `m0/__init__.py` | py | 0.1KB | 1 |
| `m0/architect.py` | py | 5.9KB | 166 |
| `m0/material_smith.py` | py | 8.3KB | 224 |
| `m0/eval/__init__.py` | py | 0.1KB | 1 |
| `m0/eval/metrics.py` | py | 3.7KB | 106 |
| `m0/tests/__init__.py` | py | 0.0KB | 1 |
| `m0/tests/conftest.py` | py | 0.9KB | 36 |
| `m0/tests/test_architect.py` | py | 5.5KB | 148 |
| `m0/tests/test_gold_drafts.py` | py | 1.8KB | 50 |
| `m0/tests/test_material.py` | py | 5.0KB | 133 |
| `m0/tests/test_material_smith.py` | py | 6.2KB | 170 |
| `m0/tests/test_metrics.py` | py | 2.5KB | 83 |
| `m0/tests/test_target_graph.py` | py | 4.9KB | 180 |
| `m0/tests/data/gold_01_hybrid_recall.json` | json | 1.1KB | — |
| `m0/tests/data/gold_02_recall_vs_precision.json` | json | 1.7KB | — |
| `m0/tests/data/gold_03_recall_strategy.json` | json | 2.4KB | — |
| `m0/tests/data/gold_04_reranker.json` | json | 1.1KB | — |
| `m0/tests/data/gold_05_function.json` | json | 1.1KB | — |
| `m0/tests/data/gold_06_even_number.json` | json | 1.0KB | — |
| `m0/tests/data/gold_07_cephalosporin_alcohol.json` | json | 2.4KB | — |
| `m0/tests/data/gold_08_tcp_handshake.json` | json | 0.9KB | — |
| `m0/tests/data/gold_09_learning_rate.json` | json | 3.3KB | — |
| `m0/tests/data/gold_10_routing_design.json` | json | 2.1KB | — |
| `m0/validator/__init__.py` | py | 0.1KB | 1 |
| `m0/validator/material.py` | py | 6.0KB | 143 |
| `m0/validator/target_graph.py` | py | 11.3KB | 282 |


### 3.1 各文件关键符号速查

| 路径 | 说明 | 关键符号 |
| --- | --- | --- |
| `m0/__init__.py` | M0 期骨架：靶图校验（R0–R7）、Architect、MaterialSmith、材料校验（M1–M8）、离线评测。 | — |
| `m0/architect.py` | Architect 三段式：生成 → 校验 → 修复/降级。 | 类：LlmError、LlmClient、Request、ArchitectResult、Architect ｜ 函数：complete_json、ok、__init__、build、_call_with_transport_retry、_user_prompt、degrade、request_hash ｜ 依赖：__future__、asyncio、hashlib、json、dataclasses、typing、m0.validator.target_graph |
| `m0/material_smith.py` | MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。 | 类：LlmClient、Shard、Material、MaterialResult、MaterialSmith ｜ 函数：complete_json、ok、fully_valid、plan_explain_shards、plan_verify_shards、summarize_for_verify、parse_material、__init__、build、_collect、_make、_user_prompt ｜ 依赖：__future__、asyncio、json、dataclasses、typing、m0.validator.material |
| `m0/eval/__init__.py` | M0 离线评测：结构合法率、D1/D3 一致率、Cohen's κ。 | — |
| `m0/eval/metrics.py` | M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。 | 类：Report ｜ 函数：to_level、cohen_kappa、legal_rate、agreement_rate、passed、render、evaluate ｜ 依赖：__future__、json、collections、dataclasses、pathlib |
| `m0/tests/__init__.py` | M0 单测包。 | — |
| `m0/tests/conftest.py` | 共享夹具：金标数据的定位与加载。 | 函数：load_graph、gold_01、gold_03 ｜ 依赖：__future__、json、pathlib、pytest |
| `m0/tests/test_architect.py` | 用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。 | 类：FakeLlm ｜ 函数：gold、__init__、complete_json、no_sleep、make_architect、test_first_attempt_ok、test_semantic_retry_injects_errors_only、test_semantic_errors_are_capped、test_error_message_is_truncated、test_transport_retry_on_broken_json、test_transport_exhausted_raises、test_degrade_to_concept_only_after_exhausted_retries ｜ 依赖：json、pathlib、pytest、m0.architect、m0.validator.target_graph |
| `m0/tests/test_gold_drafts.py` | 草案 4–10 的结构体检：先把「草案本身没有结构错误」这件事固化成回归。 | 函数：load、test_draft_is_structurally_legal、test_gold_08_is_rejected_not_scored、test_gold_05_wrong_negative_slips_through_rule_layer、test_gold_10_create_origin_has_no_book_materials ｜ 依赖：json、pathlib、pytest、m0.validator.target_graph |
| `m0/tests/test_material.py` | 每条规则配一个反例；先建一份干净材料集，再逐项破坏。 | 函数：graph、mat、clean_materials、codes、test_clean_set_passes、test_m1_missing_type、test_m2_positive_too_few、test_m2b_positive_missing_concept、test_m2b_negative_missing_negation、test_m3_negative_not_from_graph、test_m4_contrast_needs_exactly_two、test_m5_causal_missing ｜ 依赖：m0.validator.material |
| `m0/tests/test_material_smith.py` | 只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。 | 类：FakeLlm ｜ 函数：payload、__init__、complete_json、silence_rules、test_explain_shards_exclude_verify、test_verify_shards_are_second_stage_only、test_concurrency_is_capped、test_rewrite_injects_previous_errors、flaky、test_template_fallback_after_two_rewrites、test_verify_prompt_carries_existing_titles、test_one_shard_failure_does_not_kill_batch ｜ 依赖：asyncio、json、pytest、m0、m0.material_smith |
| `m0/tests/test_metrics.py` | 评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。 | 函数：test_to_level_buckets、test_kappa_perfect_agreement、test_kappa_is_none_when_everything_in_one_bucket、test_kappa_rejects_length_mismatch、test_legal_rate_excludes_rejected、test_legal_rate_none_when_only_rejected、test_agreement_counts_paired_na_as_agreement、test_agreement_needs_second_annotator、test_report_passed_thresholds、test_report_render_says_unknown_when_missing ｜ 依赖：json、m0.eval.metrics |
| `m0/tests/test_target_graph.py` | 三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。 | 函数：load、codes、test_gold_passes_all_rules、test_r0_missing_knowledge_class、test_r0_unknown_knowledge_class、test_r1_concept_only_rejects_relation、test_r1_entry_mismatch、test_r1_concept_only_entry_exit_must_cover_all、test_r2_empty_negative、test_r2_synonym_is_not_detected_by_rule_layer、test_r3_missing_relation_type、test_r4_mediators_key_missing ｜ 依赖：copy、json、pathlib、pytest、m0.validator.target_graph |
| `m0/validator/__init__.py` | 纯规则校验层：靶图侧（R0–R7）与材料侧（M1–M8）。不调 LLM、不连库、不读文件。 | — |
| `m0/validator/material.py` | 材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。 | 函数：_norm、_bigrams、_jaccard、_submodel、validate_material、validate_materials、is_clean ｜ 依赖：__future__、m0.validator.target_graph |
| `m0/validator/target_graph.py` | M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。 | 类：Issue ｜ 函数：_issue、_submodels、_deps、_by_id、r0_knowledge_class、r1_topology、r2_negative、r3_relation_type、r4_mediators、r5_contrast、r6_acyclic_and_size、dfs ｜ 依赖：__future__、dataclasses、typing |


## 四、源码与文件内容


### 目录 `m0`


#### `m0/__init__.py`

> 类型 `py` ｜ 大小 0.1KB ｜ 行数 1

```python
"""M0 期骨架：靶图校验（R0–R7）、Architect、MaterialSmith、材料校验（M1–M8）、离线评测。"""
```


#### `m0/architect.py`

> 类型 `py` ｜ 大小 5.9KB ｜ 行数 166

```python
"""Architect 三段式：生成 → 校验 → 修复/降级。"""
from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass, field
from typing import Protocol

from m0.validator.target_graph import Issue, validate_target_graph

MAX_TRANSPORT_ATTEMPTS = 3
MAX_SEMANTIC_RETRIES = 2
MAX_ERRORS_IN_PROMPT = 20
MAX_ERROR_MESSAGE_CHARS = 120

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。
只输出 JSON，字段严格遵循给定 schema，不写任何解释文字。
knowledge_class 只能是 concept_only 或 relation_with_context。
判别模型必须给负概念；联结模型必须给 relation_type 与 mediators。"""

SCHEMA_HINT = """{knowledge_class, submodels[], deps[], entry[], exit[], four_dim{}}
role ∈ {input_concept, output_concept, relation}
model_type ∈ {discriminative, associative}
relation_type ∈ {constant, positive, negative, linear, nonlinear, proportional, inverse}"""


class LlmError(Exception):
    pass


class LlmClient(Protocol):
    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        ...


@dataclass
class Request:
    knowledge: str
    learner_profile: dict
    knowledge_class: str = "auto"


@dataclass
class ArchitectResult:
    graph: dict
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
    def __init__(self, llm: LlmClient, *, sleep=asyncio.sleep) -> None:
        self._llm = llm
        self._sleep = sleep

    async def build(self, req: Request) -> ArchitectResult:
        transport_total = 0
        issues: list[Issue] = []
        graph: dict | None = None

        for semantic_attempt in range(1, MAX_SEMANTIC_RETRIES + 2):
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
            semantic_attempts=MAX_SEMANTIC_RETRIES + 1,
            transport_attempts=transport_total,
            needs_human=need_human,
        )

    async def _call_with_transport_retry(self, user: str) -> tuple[dict, int]:
        last: Exception | None = None
        for attempt in range(1, MAX_TRANSPORT_ATTEMPTS + 1):
            try:
                raw = await self._llm.complete_json(
                    system=SYSTEM_PROMPT, user=user, schema_hint=SCHEMA_HINT
                )
                return json.loads(raw), attempt
            except (TimeoutError, json.JSONDecodeError) as exc:
                last = exc
                if attempt < MAX_TRANSPORT_ATTEMPTS:
                    await self._sleep(0.5 * 2 ** (attempt - 1))
        raise LlmError(f"传输层重试耗尽：{last!r}")

    def _user_prompt(self, req: Request, issues: list[Issue]) -> str:
        base = {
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


def degrade(graph: dict, issues: list[Issue]) -> tuple[dict, list[str], bool]:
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
```


#### `m0/material_smith.py`

> 类型 `py` ｜ 大小 8.3KB ｜ 行数 224

```python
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
```


### 目录 `m0/eval`——评测：基准与效果评估


#### `m0/eval/__init__.py`

> 类型 `py` ｜ 大小 0.1KB ｜ 行数 1

```python
"""M0 离线评测：结构合法率、D1/D3 一致率、Cohen's κ。"""
```


#### `m0/eval/metrics.py`

> 类型 `py` ｜ 大小 3.7KB ｜ 行数 106

```python
"""M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。"""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DIMS = ("D1", "D2", "D3", "D4")
LEGAL_RATE_TARGET = 0.95
KAPPA_TARGET = 0.60
D1D3_AGREEMENT_TARGET = 0.80


def to_level(score) -> str:
    """分数折成三档再算 κ：避免 1–5 分被当成连续量虚抬一致性。"""
    if score is None or score == "n/a":
        return "na"
    s = int(score)
    return "low" if s <= 2 else ("mid" if s == 3 else "high")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0 or n != len(b):
        return None
    labels = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    if pe == 1.0:
        return None          # 全部落在同一档，κ 无定义，不能报 1.0
    return (po - pe) / (1 - pe)


def legal_rate(records: list[dict]) -> float | None:
    scored = [r for r in records if r.get("expected_class") != "rejected"]
    if not scored:
        return None
    return sum(1 for r in scored if r.get("legal")) / len(scored)


def agreement_rate(records: list[dict], dims=("D1", "D3"), tol: int = 1) -> float | None:
    pairs = []
    for r in records:
        a, b = r.get("labels_a") or {}, r.get("labels_b") or {}
        if not a or not b:
            continue
        for d in dims:
            x, y = a.get(d), b.get(d)
            if x == "n/a" and y == "n/a":
                pairs.append(True)
            elif isinstance(x, int) and isinstance(y, int):
                pairs.append(abs(x - y) <= tol)
    return sum(pairs) / len(pairs) if pairs else None


@dataclass
class Report:
    n_records: int
    n_rejected: int
    legal: float | None
    agreement: float | None
    kappa: dict[str, float | None]

    def passed(self) -> bool:
        return (
            self.legal is not None and self.legal >= LEGAL_RATE_TARGET
            and self.agreement is not None and self.agreement >= D1D3_AGREEMENT_TARGET
            and all((v is None) or v >= KAPPA_TARGET for v in self.kappa.values())
        )

    def render(self) -> str:
        lines = [
            f"样本数 {self.n_records}（rejected {self.n_rejected}，不计入合法率分母）",
            f"结构合法率 {self.legal:.2%}  目标 ≥{LEGAL_RATE_TARGET:.0%}" if self.legal is not None
            else "结构合法率 无法计算",
            f"D1/D3 一致率 {self.agreement:.2%}  目标 ≥{D1D3_AGREEMENT_TARGET:.0%}" if self.agreement is not None
            else "D1/D3 一致率 无法计算（缺第二标注者）",
        ]
        for dim, v in self.kappa.items():
            lines.append(f"κ({dim}) {v:.3f}" if v is not None else f"κ({dim}) 无法计算")
        lines.append("结论：" + ("通过" if self.passed() else "未通过或数据不足"))
        return "\n".join(lines)


def evaluate(path: str | Path) -> Report:
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    rejected = sum(1 for r in records if r.get("expected_class") == "rejected")
    kappa: dict[str, float | None] = {}
    for d in ("D1", "D3"):
        a = [to_level((r.get("labels_a") or {}).get(d)) for r in records]
        b = [to_level((r.get("labels_b") or {}).get(d)) for r in records]
        kappa[d] = cohen_kappa(a, b) if all((r.get("labels_a") and r.get("labels_b")) for r in records) else None
    return Report(
        n_records=len(records),
        n_rejected=rejected,
        legal=legal_rate(records),
        agreement=agreement_rate(records),
        kappa=kappa,
    )


if __name__ == "__main__":
    import sys
    print(evaluate(sys.argv[1]).render())
```


### 目录 `m0/tests`——测试：单元测试与集成测试


#### `m0/tests/__init__.py`

> 类型 `py` ｜ 大小 0.0KB ｜ 行数 1

```python
"""M0 单测包。"""
```


#### `m0/tests/conftest.py`

> 类型 `py` ｜ 大小 0.9KB ｜ 行数 36

```python
"""共享夹具：金标数据的定位与加载。"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

DATA = Path(__file__).parent / "data"

GOLD_FILES = {
    "gold_01": "gold_01_hybrid_recall.json",
    "gold_02": "gold_02_recall_vs_precision.json",
    "gold_03": "gold_03_recall_strategy.json",
    "gold_04": "gold_04_reranker.json",
    "gold_05": "gold_05_function.json",
    "gold_06": "gold_06_even_number.json",
    "gold_07": "gold_07_cephalosporin_alcohol.json",
    "gold_08": "gold_08_tcp_handshake.json",
    "gold_09": "gold_09_learning_rate.json",
    "gold_10": "gold_10_routing_design.json",
}


def load_graph(key: str) -> dict:
    return json.loads((DATA / GOLD_FILES[key]).read_text(encoding="utf-8"))


@pytest.fixture
def gold_01() -> dict:
    return load_graph("gold_01")


@pytest.fixture
def gold_03() -> dict:
    return load_graph("gold_03")
```


#### `m0/tests/test_architect.py`

> 类型 `py` ｜ 大小 5.5KB ｜ 行数 148

```python
"""用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。"""
import json
from pathlib import Path

import pytest

from m0.architect import Architect, LlmError, Request, degrade, request_hash
from m0.validator.target_graph import Issue

DATA = Path(__file__).parent / "data"


def gold(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8")


class FakeLlm:
    def __init__(self, payloads: list[str]) -> None:
        self.payloads = list(payloads)
        self.calls: list[dict] = []

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        self.calls.append({"system": system, "user": user})
        if not self.payloads:
            raise AssertionError("FakeLlm 调用次数超出预期")
        return self.payloads.pop(0)


async def no_sleep(_seconds: float) -> None:
    return None


def make_architect(payloads: list[str]) -> tuple[Architect, FakeLlm]:
    fake = FakeLlm(payloads)
    return Architect(fake, sleep=no_sleep), fake


@pytest.mark.asyncio
async def test_first_attempt_ok():
    arch, fake = make_architect([gold("gold_01_hybrid_recall.json")])
    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))
    assert result.ok and result.semantic_attempts == 1
    assert len(fake.calls) == 1
    assert "previous_errors" not in fake.calls[0]["user"]


@pytest.mark.asyncio
async def test_semantic_retry_injects_errors_only():
    bad = json.loads(gold("gold_01_hybrid_recall.json"))
    bad["submodels"][0]["output_space"]["negative"] = []
    arch, fake = make_architect([json.dumps(bad), gold("gold_01_hybrid_recall.json")])

    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))

    assert result.ok and result.semantic_attempts == 2
    second = json.loads(fake.calls[1]["user"])
    assert second["previous_errors"][0]["rule"] == "R2"
    assert set(second["previous_errors"][0]) == {"rule", "code", "path", "message"}


@pytest.mark.asyncio
async def test_semantic_errors_are_capped():
    """errors 回灌要截断到 20 条，避免一次挂 80 条时 token 爆炸。"""
    bad = json.loads(gold("gold_01_hybrid_recall.json"))
    bad["submodels"][0]["materials_required"] = ["upper"]
    bad["deps"] = [{"from": f"sm_ghost_{i}", "to": "sm1", "kind": "bad"} for i in range(40)]
    arch, fake = make_architect([json.dumps(bad), gold("gold_01_hybrid_recall.json")])

    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))

    assert result.ok
    errors = json.loads(fake.calls[1]["user"])["previous_errors"]
    assert len(errors) == 20


def test_error_message_is_truncated():
    arch = Architect(FakeLlm([]))
    prompt = json.loads(arch._user_prompt(
        Request(knowledge="k", learner_profile={}),
        [Issue("R0", "knowledge_class_invalid", "/knowledge_class", "字" * 500)],
    ))
    assert len(prompt["previous_errors"][0]["message"]) == 120


@pytest.mark.asyncio
async def test_transport_retry_on_broken_json():
    arch, fake = make_architect(["这不是 JSON", gold("gold_01_hybrid_recall.json")])
    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))
    assert result.ok and result.transport_attempts == 2
    assert "previous_errors" not in fake.calls[1]["user"]


@pytest.mark.asyncio
async def test_transport_exhausted_raises():
    arch, _ = make_architect(["坏", "坏", "坏"])
    with pytest.raises(LlmError):
        await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))


@pytest.mark.asyncio
async def test_degrade_to_concept_only_after_exhausted_retries():
    bad = json.loads(gold("gold_03_recall_strategy.json"))
    bad["submodels"][2]["relation_type"] = None          # 每次都会挂 R3
    payloads = [json.dumps(bad)] * 3
    arch, _ = make_architect(payloads)

    result = await arch.build(Request(knowledge="召回策略", learner_profile={}))

    assert result.status == "degraded"
    assert result.semantic_attempts == 3
    assert result.warnings
    assert result.graph["exit"] and len(result.graph["submodels"]) == 3


@pytest.mark.asyncio
async def test_degraded_graph_is_draft_never_confirmed():
    """降级图没经过人确认，status 只能是 draft，否则「人工确认率」统计会失真。"""
    bad = json.loads(gold("gold_02_recall_vs_precision.json"))
    bad["submodels"][0]["contrast_set"] = []
    arch, _ = make_architect([json.dumps(bad)] * 3)

    result = await arch.build(Request(knowledge="召回率", learner_profile={}))

    assert result.status == "degraded"
    assert result.graph["status"] == "draft"


def test_degrade_without_relation_requires_human():
    g = {"knowledge_class": "relation_with_context",
         "submodels": [{"id": "sm1", "role": "input_concept",
                        "model_type": "discriminative"}]}
    graph, warnings, need_human = degrade(g, [])
    assert graph == {} and need_human is True and warnings


def test_degrade_concept_only_keeps_entry_exit_consistent():
    g = json.loads(gold("gold_02_recall_vs_precision.json"))
    graph, warnings, need_human = degrade(g, [])
    assert need_human is False
    assert graph["entry"] == graph["exit"] == [graph["submodels"][0]["id"]]


def test_request_hash_is_stable_and_sensitive():
    a = Request(knowledge="Hybrid 召回", learner_profile={"level": 0})
    b = Request(knowledge="Hybrid 召回", learner_profile={"level": 0})
    c = Request(knowledge="Hybrid 召回", learner_profile={"level": 3})
    assert request_hash(a) == request_hash(b)
    assert request_hash(a) != request_hash(c)
```


#### `m0/tests/test_gold_drafts.py`

> 类型 `py` ｜ 大小 1.8KB ｜ 行数 50

```python
"""草案 4–10 的结构体检：先把「草案本身没有结构错误」这件事固化成回归。"""
import json
from pathlib import Path

import pytest

from m0.validator.target_graph import validate_target_graph

DATA = Path(__file__).parent / "data"

STRUCTURED_DRAFTS = {
    "gold_04": "gold_04_reranker.json",
    "gold_05": "gold_05_function.json",
    "gold_06": "gold_06_even_number.json",
    "gold_07": "gold_07_cephalosporin_alcohol.json",
    "gold_09": "gold_09_learning_rate.json",
    "gold_10": "gold_10_routing_design.json",
}


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("key", list(STRUCTURED_DRAFTS))
def test_draft_is_structurally_legal(key):
    issues = validate_target_graph(load(STRUCTURED_DRAFTS[key]))
    assert issues == [], [f"{i.rule}:{i.code}:{i.path}" for i in issues]


def test_gold_08_is_rejected_not_scored():
    """否决样例不能喂给校验器：它没有 submodels，结构合法率的分母必须把它剔掉。"""
    rejected = load("gold_08_tcp_handshake.json")
    assert rejected["status"] == "rejected"
    assert "submodels" not in rejected
    assert {i.rule for i in validate_target_graph(rejected)} >= {"R0", "R1"}


def test_gold_05_wrong_negative_slips_through_rule_layer():
    """草案 5 故意把「多对一关系」写进负概念，规则层抓不到——这是 D2 的活。"""
    g = load("gold_05_function.json")
    assert "多对一关系" in g["submodels"][0]["output_space"]["negative"]
    assert validate_target_graph(g) == []


def test_gold_10_create_origin_has_no_book_materials():
    """创验学习分支：结构合法，但 origin=create 意味着材料没有可检索的下层例子。"""
    g = load("gold_10_routing_design.json")
    assert g["four_dim"]["origin"] == "create"
    assert validate_target_graph(g) == []
```


#### `m0/tests/test_material.py`

> 类型 `py` ｜ 大小 5.0KB ｜ 行数 133

```python
"""每条规则配一个反例；先建一份干净材料集，再逐项破坏。"""
from m0.validator.material import (
    is_clean,
    validate_material,
    validate_materials,
)


def graph():
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
             "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
             "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
            {"id": "sm3", "role": "relation", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"],
             "materials_required": ["upper", "factor", "relation", "verify"]},
        ],
    }


def mat(**kw):
    base = {
        "material_id": "m", "submodel_id": "sm1", "type": "positive",
        "title": "t", "content": "", "align": {}, "causal": None,
    }
    base.update(kw)
    return base


CAUSAL = {"cause": "两路合并", "effect": "归入 Hybrid"}


def clean_materials():
    """干净集：负例必须逐字引用靶图负概念，否则 M3 会先把「干净集」拦下。"""
    return [
        mat(type="upper", content="若并行两路召回且合并后统一排序，属 Hybrid 召回"),
        mat(type="positive", content="A 系统跑 BM25 加向量并合并，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="B 系统关键词与语义双路，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="C 系统两路结果混排后再截断，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="negative", content="D 系统只跑一路向量直接取 topK，属单路向量召回，不是 Hybrid 召回",
            causal=CAUSAL),
        mat(type="negative", content="E 系统关键词与向量串行只用一路，仍属单路向量召回，不是 Hybrid 召回",
            causal=CAUSAL),
        mat(type="contrast", content="长尾查询下的两路对比",
            align={"lower_refs": ["pos1", "neg1"]}, causal=CAUSAL),
        mat(type="verify", content="新场景：已有三路召回，再增加一路会怎样"),
        mat(submodel_id="sm3", type="upper", content="召回通路数增加，召回率非线性上升"),
        mat(submodel_id="sm3", type="factor", content="输入通路数，中介 topK",
            variables=["topK"]),
        mat(submodel_id="sm3", type="relation", content="非线性正相关，边际递减",
            relation_type="nonlinear", causal=CAUSAL),
        mat(submodel_id="sm3", type="verify", content="新场景：把过滤条件收紧会怎样"),
    ]


def codes(materials, g=None):
    return {i.code for i in validate_materials(g or graph(), materials)}


def test_clean_set_passes():
    assert is_clean(graph(), clean_materials())


def test_m1_missing_type():
    materials = [m for m in clean_materials() if m["type"] != "contrast"]
    assert "material_type_missing" in codes(materials)


def test_m2_positive_too_few():
    materials = [m for m in clean_materials()
                 if not (m["type"] == "positive" and m["submodel_id"] == "sm1")]
    assert "positive_too_few" in codes(materials)


def test_m2b_positive_missing_concept():
    materials = clean_materials()
    materials[1]["content"] = "A 系统跑 BM25 加向量并合并"
    assert "positive_missing_concept" in codes(materials)


def test_m2b_negative_missing_negation():
    materials = clean_materials()
    materials[4]["content"] = "D 系统只跑向量，属于 Hybrid 召回"
    assert "negative_missing_negation" in codes(materials)


def test_m3_negative_not_from_graph():
    materials = clean_materials()
    materials[4]["content"] = "D 系统只跑向量，不是 混合检索"
    assert "negative_not_from_graph" in codes(materials)


def test_m4_contrast_needs_exactly_two():
    materials = clean_materials()
    materials[6]["align"]["lower_refs"] = ["pos1"]
    assert "contrast_needs_two_examples" in codes(materials)


def test_m5_causal_missing():
    materials = clean_materials()
    materials[5]["causal"] = None
    assert "causal_missing" in codes(materials)


def test_m6_factor_variable_out_of_mediators():
    materials = clean_materials()
    materials[9]["variables"] = ["topK", "查询改写质量"]
    assert "factor_mediator_mismatch" in codes(materials)


def test_m7_relation_type_mismatch():
    materials = clean_materials()
    materials[10]["relation_type"] = "linear"
    assert "relation_type_mismatch" in codes(materials)


def test_m7_relation_direction_missing():
    materials = clean_materials()
    materials[10]["content"] = "通路数会影响召回率"
    assert "relation_direction_missing" in codes(materials)


def test_m8_verify_duplicates_example():
    materials = clean_materials()
    materials[7]["content"] = materials[1]["content"]
    assert "verify_duplicates_example" in codes(materials)


def test_unknown_submodel_is_reported():
    issues = validate_material(graph(), mat(submodel_id="sm_ghost"))
    assert [i.code for i in issues] == ["submodel_not_found"]
```


#### `m0/tests/test_material_smith.py`

> 类型 `py` ｜ 大小 6.2KB ｜ 行数 170

```python
"""只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。"""
import asyncio
import json

import pytest

from m0 import material_smith as ms
from m0.material_smith import Material, MaterialSmith, plan_explain_shards, plan_verify_shards

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
        {"id": "sm3", "role": "relation", "model_type": "associative", "mediators": ["topK"],
         "materials_required": ["upper", "factor", "relation", "verify"]},
    ],
}


def payload(submodel_id: str, type_: str) -> str:
    return json.dumps({
        "material_id": f"mat_{submodel_id}_{type_}",
        "submodel_id": submodel_id,
        "type": type_,
        "title": f"{submodel_id}-{type_}",
        "content": "内容",
        "align": {"upper_ref": "", "lower_refs": []},
        "causal": {"cause": "c", "effect": "e"},
    })


class FakeLlm:
    def __init__(self, *, fail_on=None):
        self.inflight = 0
        self.peak = 0
        self.calls: list[dict] = []
        self.fail_on = fail_on or set()

    async def complete_json(self, *, system, user, schema_hint):
        self.inflight += 1
        self.peak = max(self.peak, self.inflight)
        body = json.loads(user)
        self.calls.append(body)
        try:
            await asyncio.sleep(0.01)
            shard = f"{body['submodel']['id']}/{body['material_type']}"
            if shard in self.fail_on:
                raise RuntimeError("模型超时")
            return payload(body["submodel"]["id"], body["material_type"])
        finally:
            self.inflight -= 1


def silence_rules(monkeypatch) -> None:
    """编排测试不受语义规则影响：单条与整组规则一起置空。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])


def test_explain_shards_exclude_verify():
    shards = plan_explain_shards(GRAPH)
    assert all(s.type != "verify" for s in shards)
    assert len(shards) == 7


def test_verify_shards_are_second_stage_only():
    assert {s.submodel_id for s in plan_verify_shards(GRAPH)} == {"sm1", "sm3"}


@pytest.mark.asyncio
async def test_concurrency_is_capped(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    smith = MaterialSmith(fake)
    result = await smith.build(GRAPH, {})
    assert fake.peak <= ms.MAX_CONCURRENCY
    assert result.ok and result.fully_valid


@pytest.mark.asyncio
async def test_rewrite_injects_previous_errors(monkeypatch):
    """重写时必须把上一轮 Issue 回灌，否则重写只是一次重掷骰子。"""
    calls = {"n": 0}

    def flaky(graph, material):
        calls["n"] += 1
        return [] if calls["n"] > 1 else [ms.Issue("M5", "causal_missing", "/causal", "缺因果")]

    monkeypatch.setattr(ms, "validate_material", flaky)
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])
    fake = FakeLlm()

    result = await MaterialSmith(fake).build(GRAPH, {})

    assert result.ok
    retried = [c for c in fake.calls if "previous_errors" in c]
    assert len(retried) == 1
    assert retried[0]["previous_errors"][0]["rule"] == "M5"
    assert set(retried[0]["previous_errors"][0]) == {"rule", "code", "path", "message"}


@pytest.mark.asyncio
async def test_template_fallback_after_two_rewrites(monkeypatch):
    monkeypatch.setattr(
        ms, "validate_material",
        lambda g, m: [ms.Issue("M5", "causal_missing", "/causal", "缺因果")],
    )
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])
    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert not result.ok
    assert all(m.source == "template" for m in result.materials)
    assert len(result.degraded) == len(result.materials)


@pytest.mark.asyncio
async def test_verify_prompt_carries_existing_titles(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    await MaterialSmith(fake).build(GRAPH, {})
    verify_calls = [c for c in fake.calls if c["material_type"] == "verify"]
    assert verify_calls
    assert all("existing_examples" in c for c in verify_calls)
    assert all("instruction" in c for c in verify_calls)


@pytest.mark.asyncio
async def test_one_shard_failure_does_not_kill_batch(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm(fail_on={"sm3/factor"})
    result = await MaterialSmith(fake).build(GRAPH, {})
    assert len(result.materials) == 8      # 9 片 - 1 失败
    assert any("sm3/factor" in d for d in result.degraded)


@pytest.mark.asyncio
async def test_set_level_gaps_are_reported_not_silently_passed(monkeypatch):
    """只跑单条规则时，整套缺正例会被静默放行；整组规则必须在 build 里补一次。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    graph = {"knowledge_class": "concept_only", "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
         "materials_required": ["positive", "verify"]},
    ]}
    result = await MaterialSmith(FakeLlm()).build(graph, {})

    assert result.ok                          # 每片都合法
    assert not result.fully_valid             # 但整套缺正例数量
    assert "positive_too_few" in {i.code for i in result.issues}


def test_summarize_only_titles():
    materials = [
        Material("m1", "sm1", "positive", "正例A", "很长的正文" * 50),
        Material("m2", "sm1", "negative", "负例B", "很长的正文" * 50),
    ]
    hints = ms.summarize_for_verify(materials)
    assert hints == {"sm1": ["positive:正例A", "negative:负例B"]}


def test_unknown_payload_keys_are_dropped():
    """模型多给一个键不该让整片崩成异常：schema 外的字段直接丢弃。"""
    raw = json.dumps({
        "material_id": "m", "submodel_id": "sm1", "type": "factor",
        "title": "t", "content": "c", "variables": ["topK"], "extra_note": "多余",
    })
    material = ms.parse_material(raw)
    assert material.variables == ["topK"]
    assert not hasattr(material, "extra_note")
```


#### `m0/tests/test_metrics.py`

> 类型 `py` ｜ 大小 2.5KB ｜ 行数 83

```python
"""评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。"""
import json

from m0.eval.metrics import (
    Report,
    agreement_rate,
    cohen_kappa,
    evaluate,
    legal_rate,
    to_level,
)


def test_to_level_buckets():
    assert to_level(None) == "na"
    assert to_level("n/a") == "na"
    assert to_level(1) == "low"
    assert to_level(3) == "mid"
    assert to_level(5) == "high"


def test_kappa_perfect_agreement():
    a = ["high", "low", "mid", "high"]
    assert cohen_kappa(a, list(a)) == 1.0


def test_kappa_is_none_when_everything_in_one_bucket():
    """全部同一档时 κ 数学上无定义，报 1.0 就是造假。"""
    assert cohen_kappa(["high"] * 5, ["high"] * 5) is None


def test_kappa_rejects_length_mismatch():
    assert cohen_kappa(["high"], ["high", "low"]) is None


def test_legal_rate_excludes_rejected():
    records = [
        {"expected_class": "concept_only", "legal": True},
        {"expected_class": "concept_only", "legal": False},
        {"expected_class": "rejected", "legal": False},
    ]
    assert legal_rate(records) == 0.5


def test_legal_rate_none_when_only_rejected():
    assert legal_rate([{"expected_class": "rejected"}]) is None


def test_agreement_counts_paired_na_as_agreement():
    records = [{
        "labels_a": {"D1": 5, "D3": "n/a"},
        "labels_b": {"D1": 4, "D3": "n/a"},
    }]
    assert agreement_rate(records) == 1.0


def test_agreement_needs_second_annotator():
    assert agreement_rate([{"labels_a": {"D1": 5}}]) is None


def test_report_passed_thresholds():
    ok = Report(20, 2, legal=0.95, agreement=0.8, kappa={"D1": 0.6, "D3": 0.7})
    assert ok.passed()
    weak = Report(20, 2, legal=0.94, agreement=0.9, kappa={"D1": 0.9, "D3": 0.9})
    assert not weak.passed()


def test_report_render_says_unknown_when_missing(tmp_path):
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps([
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D2": 5, "D3": "n/a", "D4": 5}},
        {"case_id": "s02", "expected_class": "rejected", "legal": False},
    ], ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)
    text = report.render()

    assert report.n_records == 2 and report.n_rejected == 1
    assert report.legal == 1.0
    assert report.agreement is None and report.kappa["D1"] is None
    assert "无法计算（缺第二标注者）" in text
    assert "未通过或数据不足" in text
```


#### `m0/tests/test_target_graph.py`

> 类型 `py` ｜ 大小 4.9KB ｜ 行数 180

```python
"""三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。"""
import copy
import json
from pathlib import Path

import pytest

from m0.validator.target_graph import (
    check_factor_binding,
    is_valid,
    rules_hit,
    validate_target_graph,
)

DATA = Path(__file__).parent / "data"
GOLD = {
    "gold_01": "gold_01_hybrid_recall.json",
    "gold_02": "gold_02_recall_vs_precision.json",
    "gold_03": "gold_03_recall_strategy.json",
}


def load(key: str) -> dict:
    return json.loads((DATA / GOLD[key]).read_text(encoding="utf-8"))


def codes(g: dict) -> set[str]:
    return {i.code for i in validate_target_graph(g)}


# ---------- 正向：三条金标必须零 Issue ----------
@pytest.mark.parametrize("key", list(GOLD))
def test_gold_passes_all_rules(key):
    issues = validate_target_graph(load(key))
    assert issues == [], [f"{i.rule}:{i.code}:{i.path}" for i in issues]
    assert is_valid(load(key))


# ---------- R0 ----------
def test_r0_missing_knowledge_class():
    g = load("gold_01")
    del g["knowledge_class"]
    assert "knowledge_class_invalid" in codes(g)


def test_r0_unknown_knowledge_class():
    g = load("gold_03")
    g["knowledge_class"] = "procedural"
    assert "knowledge_class_invalid" in codes(g)


# ---------- R1 ----------
def test_r1_concept_only_rejects_relation():
    g = load("gold_01")
    g["submodels"].append({
        "id": "sm9", "role": "relation", "name": "无意义联结",
        "model_type": "associative", "mediators": [],
        "relation_type": "linear", "materials_required": ["verify"],
    })
    assert "concept_only_has_relation" in codes(g)


def test_r1_entry_mismatch():
    g = load("gold_03")
    g["entry"] = ["sm3"]
    assert "entry_mismatch" in codes(g)


def test_r1_concept_only_entry_exit_must_cover_all():
    g = load("gold_02")
    g["exit"] = ["sm1"]
    assert "entry_exit_mismatch" in codes(g)


# ---------- R2 ----------
def test_r2_empty_negative():
    g = load("gold_01")
    g["submodels"][0]["output_space"]["negative"] = []
    assert "negative_empty" in codes(g)


@pytest.mark.xfail(
    reason="同义改写属语义判断，规则层刻意不抓；该项由 D2 人工评分拦截",
    strict=True,
)
def test_r2_synonym_is_not_detected_by_rule_layer():
    g = load("gold_01")
    g["submodels"][0]["output_space"]["negative"] = ["不是 Hybrid 召回"]
    assert "negative_is_self" in codes(g)


# ---------- R3 ----------
def test_r3_missing_relation_type():
    g = load("gold_03")
    g["submodels"][2]["relation_type"] = None
    assert "relation_type_invalid" in codes(g)


# ---------- R4 ----------
def test_r4_mediators_key_missing():
    g = load("gold_03")
    del g["submodels"][2]["mediators"]
    assert "mediators_missing" in codes(g)


def test_r4_factor_binding_mismatch():
    g = load("gold_03")
    material = {
        "submodel_id": "sm3",
        "type": "factor",
        "variables": ["召回通路数", "topK", "过滤条件严格度", "查询改写质量"],
    }
    g["submodels"][2]["mediators"] = ["topK", "查询改写质量"]
    issues = check_factor_binding(g, material)
    assert [i.code for i in issues] == ["factor_mediator_mismatch"]


def test_r4_factor_binding_ok_on_gold():
    g = load("gold_03")
    material = {
        "submodel_id": "sm3",
        "type": "factor",
        "variables": ["topK", "过滤条件严格度", "查询改写质量"],
    }
    assert check_factor_binding(g, material) == []


# ---------- R5 ----------
def test_r5_concept_only_requires_contrast():
    g = load("gold_01")
    g["submodels"][0]["contrast_set"] = []
    assert "contrast_empty" in codes(g)


def test_r5_empty_contrast_needs_reason():
    g = load("gold_03")
    g["submodels"][0]["contrast_set"] = []
    g["submodels"][0]["notes"] = "无易混近邻（构造用例）"
    assert "contrast_empty_without_reason" not in codes(g)


# ---------- R6 ----------
def test_r6_cycle():
    g = load("gold_03")
    g["deps"].append({"from": "sm3", "to": "sm1", "kind": "soft"})
    assert "cycle" in codes(g)


def test_r6_too_many_submodels():
    g = load("gold_01")
    base = g["submodels"][0]
    for i in range(7):
        clone = copy.deepcopy(base)
        clone["id"] = f"sm_extra_{i}"
        g["submodels"].append(clone)
    assert "too_many_submodels" in codes(g)


# ---------- R7 ----------
def test_r7_associative_needs_factor_and_relation():
    g = load("gold_03")
    g["submodels"][2]["materials_required"] = ["upper", "verify"]
    found = codes(g)
    assert "material_required_missing" in found


def test_r7_verify_is_mandatory():
    g = load("gold_01")
    g["submodels"][0]["materials_required"] = ["upper", "positive", "negative"]
    assert "verify_required" in codes(g)


# ---------- 返回约定 ----------
def test_rules_hit_is_sorted_and_unique():
    g = load("gold_03")
    g["submodels"][2]["relation_type"] = None
    g["entry"] = ["sm3"]
    hits = rules_hit(g)
    assert hits == sorted(set(hits))
    assert hits == ["R1", "R3"]
```


### 目录 `m0/validator`


#### `m0/validator/__init__.py`

> 类型 `py` ｜ 大小 0.1KB ｜ 行数 1

```python
"""纯规则校验层：靶图侧（R0–R7）与材料侧（M1–M8）。不调 LLM、不连库、不读文件。"""
```


#### `m0/validator/material.py`

> 类型 `py` ｜ 大小 6.0KB ｜ 行数 143

```python
"""材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。"""
from __future__ import annotations

from m0.validator.target_graph import Issue, _issue, check_factor_binding  # noqa: F401

POSITIVE_MIN = 3
NEGATIVE_MIN = 2
SIMILARITY_THRESHOLD = 0.8
CAUSAL_REQUIRED = {"positive", "negative", "contrast", "lower", "relation"}
RELATION_KEYWORDS = {
    "constant": ("不变", "恒定", "constant"),
    "positive": ("正相关", "上升", "增加"),
    "negative": ("负相关", "下降", "减少"),
    "linear": ("线性",),
    "nonlinear": ("非线性", "边际递减", "饱和"),
    "proportional": ("正比",),
    "inverse": ("反比",),
}


def _norm(text: str) -> str:
    return "".join(ch for ch in (text or "") if not ch.isspace())


def _bigrams(text: str) -> set[str]:
    t = _norm(text)
    return {t[i:i + 2] for i in range(len(t) - 1)}


def _jaccard(a: str, b: str) -> float:
    x, y = _bigrams(a), _bigrams(b)
    if not x or not y:
        return 0.0
    return len(x & y) / len(x | y)


def _submodel(graph: dict, submodel_id: str) -> dict | None:
    for s in graph.get("submodels") or []:
        if s.get("id") == submodel_id:
            return s
    return None


# ---------------- 单条材料 ----------------
def validate_material(graph: dict, material) -> list[Issue]:
    """逐片校验：M2b / M3 / M4 / M5 / M7。material 可以是 dataclass 或 dict。"""
    m = material.__dict__ if hasattr(material, "__dict__") else material
    out: list[Issue] = []
    sub = _submodel(graph, m.get("submodel_id", ""))
    if sub is None:
        return [_issue("M1", "submodel_not_found", "/submodel_id",
                      f"材料指向的子模型不存在：{m.get('submodel_id')!r}")]

    mtype = m.get("type")
    content = m.get("content") or ""
    space = sub.get("output_space") or {}
    concept = (space.get("concept") or "").strip()
    negatives = [n for n in (space.get("negative") or []) if isinstance(n, str)]

    if mtype == "positive" and concept and concept not in content:
        out.append(_issue("M2b", "positive_missing_concept", "/content",
                         f"正例未点明它属于「{concept}」"))

    if mtype == "negative":
        if "不是" not in content and "不属于" not in content:
            out.append(_issue("M2b", "negative_missing_negation", "/content",
                             "负例须写成「现象 b 不是概念 A」的形式"))
        if negatives and not any(n in content for n in negatives):
            out.append(_issue("M3", "negative_not_from_graph", "/content",
                             f"负例未引用靶图负概念 {negatives}"))

    if mtype == "contrast":
        refs = (m.get("align") or {}).get("lower_refs") or []
        if len(refs) != 2:
            out.append(_issue("M4", "contrast_needs_two_examples", "/align/lower_refs",
                             f"对比例组必须恰含两个特定例子，当前 {len(refs)} 个"))

    if mtype in CAUSAL_REQUIRED:
        causal = m.get("causal") or {}
        if not (causal.get("cause") and causal.get("effect")):
            out.append(_issue("M5", "causal_missing", "/causal",
                             "该类型材料必须交代 cause 与 effect"))

    if mtype == "relation":
        rt = sub.get("relation_type")
        declared = m.get("relation_type") or rt
        if declared != rt:
            out.append(_issue("M7", "relation_type_mismatch", "/relation_type",
                             f"材料关系类型 {declared!r} 与靶图 {rt!r} 不一致"))
        keywords = RELATION_KEYWORDS.get(rt or "", ())
        if keywords and not any(k in content for k in keywords):
            out.append(_issue("M7", "relation_direction_missing", "/content",
                             f"关系材料未写出方向/类型关键词 {keywords}"))

    return out


# ---------------- 整组材料 ----------------
def validate_materials(graph: dict, materials: list) -> list[Issue]:
    """整组校验：M1 类型齐全 / M2 数量下限 / M6 因素变量 / M8 验证去重 + 每条单条规则。"""
    items = [m.__dict__ if hasattr(m, "__dict__") else m for m in materials]
    out: list[Issue] = []

    for sub in graph.get("submodels") or []:
        sid = sub.get("id")
        owned = [m for m in items if m.get("submodel_id") == sid]
        have = {m.get("type") for m in owned}

        for required in sub.get("materials_required") or []:
            if required not in have:
                out.append(_issue("M1", "material_type_missing", f"/{sid}",
                                 f"缺少必备材料类型：{required}"))

        if sub.get("model_type") == "discriminative":
            n_pos = sum(1 for m in owned if m.get("type") == "positive")
            n_neg = sum(1 for m in owned if m.get("type") == "negative")
            if n_pos < POSITIVE_MIN:
                out.append(_issue("M2", "positive_too_few", f"/{sid}",
                                 f"正例需 ≥{POSITIVE_MIN}，当前 {n_pos}"))
            if n_neg < NEGATIVE_MIN:
                out.append(_issue("M2", "negative_too_few", f"/{sid}",
                                 f"负例需 ≥{NEGATIVE_MIN}，当前 {n_neg}"))

        for m in owned:
            out.extend(validate_material(graph, m))
            if m.get("type") == "factor":
                out.extend(check_factor_binding(graph, m))

        verifies = [m for m in owned if m.get("type") == "verify"]
        examples = [m for m in owned if m.get("type") != "verify"]
        for v in verifies:
            for e in examples:
                sim = _jaccard(v.get("content", ""), e.get("content", ""))
                if sim >= SIMILARITY_THRESHOLD:
                    out.append(_issue("M8", "verify_duplicates_example", "/content",
                                     f"验证材料与 {e.get('type')}「{e.get('title')}」高度相似（{sim:.2f}）"))
                    break

    return out


def is_clean(graph: dict, materials: list) -> bool:
    return not validate_materials(graph, materials)
```


#### `m0/validator/target_graph.py`

> 类型 `py` ｜ 大小 11.3KB ｜ 行数 282

```python
"""M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

KNOWLEDGE_CLASSES = {"concept_only", "relation_with_context"}
ROLES = {"input_concept", "output_concept", "relation"}
MODEL_TYPES = {"discriminative", "associative"}
RELATION_TYPES = {
    "constant", "positive", "negative", "linear",
    "nonlinear", "proportional", "inverse",
}
MATERIAL_TYPES = {
    "upper", "lower", "positive", "negative", "contrast",
    "factor", "relation", "property", "verify",
}
REQUIRED_BY_MODEL = {
    "discriminative": {"upper", "positive", "negative", "verify"},
    "associative": {"upper", "factor", "relation", "verify"},
}
MAX_SUBMODELS = 7


@dataclass(frozen=True)
class Issue:
    rule: str
    code: str
    path: str
    message: str


def _issue(rule: str, code: str, path: str, message: str) -> Issue:
    return Issue(rule=rule, code=code, path=path, message=message)


def _submodels(g: dict) -> list[dict]:
    subs = g.get("submodels")
    return [s for s in subs if isinstance(s, dict)] if isinstance(subs, list) else []


def _deps(g: dict) -> list[dict]:
    deps = g.get("deps")
    return [d for d in deps if isinstance(d, dict)] if isinstance(deps, list) else []


def _by_id(g: dict) -> dict[str, dict]:
    return {s["id"]: s for s in _submodels(g) if isinstance(s.get("id"), str)}


def r0_knowledge_class(g: dict) -> list[Issue]:
    kc = g.get("knowledge_class")
    if kc not in KNOWLEDGE_CLASSES:
        return [_issue("R0", "knowledge_class_invalid", "/knowledge_class",
                      f"knowledge_class 必须是 {sorted(KNOWLEDGE_CLASSES)} 之一，当前为 {kc!r}")]
    return []


def r1_topology(g: dict) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if not subs:
        return [_issue("R1", "no_submodels", "/submodels", "靶图至少需要一个子模型")]

    seen: set[str] = set()
    for i, s in enumerate(subs):
        p = f"/submodels/{i}"
        sid, role, mt = s.get("id"), s.get("role"), s.get("model_type")
        if not isinstance(sid, str) or not sid:
            out.append(_issue("R1", "missing_id", p + "/id", "子模型缺少 id"))
            continue
        if sid in seen:
            out.append(_issue("R1", "duplicate_id", p + "/id", f"id 重复：{sid}"))
        seen.add(sid)
        if role not in ROLES:
            out.append(_issue("R1", "role_invalid", p + "/role", f"role 非法：{role!r}"))
        if mt not in MODEL_TYPES:
            out.append(_issue("R1", "model_type_invalid", p + "/model_type", f"model_type 非法：{mt!r}"))
        if role == "relation" and mt != "associative":
            out.append(_issue("R1", "relation_must_be_associative", p, "relation 子模型必须是 associative"))
        if role in {"input_concept", "output_concept"} and mt != "discriminative":
            out.append(_issue("R1", "concept_must_be_discriminative", p, "概念子模型必须是 discriminative"))

    ids = _by_id(g)
    edges: list[tuple[str, str]] = []
    for i, d in enumerate(_deps(g)):
        a, b = d.get("from"), d.get("to")
        if a not in ids or b not in ids:
            out.append(_issue("R1", "dep_endpoint_missing", f"/deps/{i}",
                             f"依赖端点不存在：{a!r} -> {b!r}"))
        else:
            edges.append((a, b))
        if d.get("kind") not in {"required", "soft"}:
            out.append(_issue("R1", "dep_kind_invalid", f"/deps/{i}/kind", "kind 必须是 required 或 soft"))

    kc = g.get("knowledge_class")
    if kc == "concept_only":
        if any(s.get("model_type") == "associative" or s.get("role") == "relation" for s in subs):
            out.append(_issue("R1", "concept_only_has_relation", "/submodels", "concept_only 靶图不得包含联结模型"))
        if edges:
            out.append(_issue("R1", "concept_only_has_deps", "/deps", "concept_only 靶图不应有依赖边"))
        expected = {s["id"] for s in subs if s.get("id")}
        if set(g.get("entry") or []) != expected or set(g.get("exit") or []) != expected:
            out.append(_issue("R1", "entry_exit_mismatch", "/entry",
                             f"concept_only 的 entry/exit 必须等于全部判别模型 {sorted(expected)}"))
    elif kc == "relation_with_context":
        for s in subs:
            if s.get("role") != "relation":
                continue
            rid = s.get("id")
            srcs = [a for a, b in edges if b == rid]
            if not any(ids[a].get("role") == "input_concept" for a in srcs):
                out.append(_issue("R1", "relation_missing_input", f"/submodels/{rid}",
                                 "relation 必须被至少一个 input_concept 指向"))
            if not any(ids[a].get("role") == "output_concept" for a in srcs):
                out.append(_issue("R1", "relation_missing_output", f"/submodels/{rid}",
                                 "relation 必须被至少一个 output_concept 指向"))
        indeg = {sid: 0 for sid in ids}
        outdeg = {sid: 0 for sid in ids}
        for a, b in edges:
            outdeg[a] += 1
            indeg[b] += 1
        entry_exp = {k for k, v in indeg.items() if v == 0}
        exit_exp = {k for k, v in outdeg.items() if v == 0}
        if set(g.get("entry") or []) != entry_exp:
            out.append(_issue("R1", "entry_mismatch", "/entry", f"entry 应为 {sorted(entry_exp)}"))
        if set(g.get("exit") or []) != exit_exp:
            out.append(_issue("R1", "exit_mismatch", "/exit", f"exit 应为 {sorted(exit_exp)}"))
    return out


def r2_negative(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "discriminative":
            continue
        p = f"/submodels/{i}/output_space/negative"
        space = s.get("output_space") or {}
        concept = (space.get("concept") or "").strip()
        negs = [n.strip() for n in (space.get("negative") or []) if isinstance(n, str) and n.strip()]
        if not negs:
            out.append(_issue("R2", "negative_empty", p, "判别模型必须有负概念"))
        elif any(n == concept for n in negs):
            out.append(_issue("R2", "negative_is_self", p, "负概念不能与正概念同名"))
    return out


def r3_relation_type(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        rt = s.get("relation_type")
        if rt not in RELATION_TYPES:
            out.append(_issue("R3", "relation_type_invalid", f"/submodels/{i}/relation_type",
                             f"relation_type 必须取自 {sorted(RELATION_TYPES)}，当前为 {rt!r}"))
    return out


def r4_mediators(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        p = f"/submodels/{i}/mediators"
        if "mediators" not in s:
            out.append(_issue("R4", "mediators_missing", p, "associative 必须显式给出 mediators（可为空数组）"))
        elif not isinstance(s.get("mediators"), list):
            out.append(_issue("R4", "mediators_not_list", p, "mediators 必须是数组"))
    return out


def r5_contrast(g: dict) -> list[Issue]:
    out: list[Issue] = []
    kc = g.get("knowledge_class")
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "discriminative":
            continue
        cs = s.get("contrast_set") or []
        p = f"/submodels/{i}/contrast_set"
        if kc == "concept_only" and not cs:
            out.append(_issue("R5", "contrast_empty", p, "concept_only 必须给出 contrast_set"))
        elif not cs:
            notes = (s.get("notes") or (s.get("input_space") or {}).get("notes") or "").strip()
            if not notes:
                out.append(_issue("R5", "contrast_empty_without_reason", p,
                                 "contrast_set 为空时必须在 notes 写明理由"))
    return out


def r6_acyclic_and_size(g: dict) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if len(subs) > MAX_SUBMODELS:
        out.append(_issue("R6", "too_many_submodels", "/submodels",
                         f"子模型数 {len(subs)} 超过上限 {MAX_SUBMODELS}，需先做层次拆分"))
    ids = {s["id"] for s in subs if isinstance(s.get("id"), str)}
    graph: dict[str, list[str]] = {sid: [] for sid in ids}
    for d in _deps(g):
        a, b = d.get("from"), d.get("to")
        if a in ids and b in ids:
            graph[a].append(b)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {sid: WHITE for sid in ids}
    stack: list[str] = []

    def dfs(u: str) -> bool:
        color[u] = GRAY
        stack.append(u)
        for v in graph[u]:
            if color[v] == GRAY:
                cycle = stack[stack.index(v):] + [v]
                out.append(_issue("R6", "cycle", "/deps", "依赖成环：" + " -> ".join(cycle)))
                return True
            if color[v] == WHITE and dfs(v):
                return True
        stack.pop()
        color[u] = BLACK
        return False

    for sid in ids:
        if color[sid] == WHITE and dfs(sid):
            break
    return out


def r7_materials(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        p = f"/submodels/{i}/materials_required"
        mats = s.get("materials_required")
        if not isinstance(mats, list):
            out.append(_issue("R7", "materials_missing", p, "materials_required 必须是数组"))
            continue
        unknown = set(mats) - MATERIAL_TYPES
        if unknown:
            out.append(_issue("R7", "material_type_unknown", p, f"未知材料类型：{sorted(unknown)}"))
        if "verify" not in mats:
            out.append(_issue("R7", "verify_required", p, "任何子模型都必须包含 verify"))
        missing = REQUIRED_BY_MODEL.get(s.get("model_type"), set()) - set(mats)
        if missing:
            out.append(_issue("R7", "material_required_missing", p,
                             f"{s.get('model_type')} 缺少必备材料：{sorted(missing)}"))
    return out


RULES: tuple[Callable[[dict], list[Issue]], ...] = (
    r0_knowledge_class, r1_topology, r2_negative, r3_relation_type,
    r4_mediators, r5_contrast, r6_acyclic_and_size, r7_materials,
)


def validate_target_graph(g: dict) -> list[Issue]:
    issues: list[Issue] = []
    for rule in RULES:
        issues.extend(rule(g))
    return issues


def is_valid(g: dict) -> bool:
    return not validate_target_graph(g)


def rules_hit(g: dict) -> list[str]:
    return sorted({i.rule for i in validate_target_graph(g)})


def check_factor_binding(g: dict, material: dict) -> list[Issue]:
    """R4 跨材料部分：factor 材料的变量必须落在对应 relation 的 mediators 内。"""
    if material.get("type") != "factor":
        return []
    sub = _by_id(g).get(material.get("submodel_id"))
    if sub is None or sub.get("model_type") != "associative":
        return [_issue("R4", "factor_submodel_missing", "/materials",
                      "factor 材料找不到对应的联结模型")]
    allowed = set(sub.get("mediators") or [])
    bad = [v for v in (material.get("variables") or []) if v not in allowed]
    if bad:
        return [_issue("R4", "factor_mediator_mismatch", "/materials",
                      f"因素材料变量不在 mediators 内：{bad}")]
    return []
```
