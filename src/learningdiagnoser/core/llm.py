"""LLM 客户端协议与测试替身：所有 Agent 共用这一份定义。"""
from __future__ import annotations

import asyncio
import json
from typing import Any, Iterable, Protocol, Sequence


class LlmClient(Protocol):
    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        ...


# 关系材料的措辞必须含 M7 认的方向关键词，否则夹具自己就过不了规则
_RELATION_TEXT = {
    "constant": "恒定不变，不随输入变化",
    "positive": "正相关，随输入上升而上升",
    "negative": "负相关，随输入上升而下降",
    "linear": "线性关系，等幅变化",
    "nonlinear": "非线性关系，边际递减并趋于饱和",
    "proportional": "成正比",
    "inverse": "成反比",
}


def _material_payload(body: dict[str, Any]) -> str:
    """按请求里的子模型 + 槽位造一份能过 M1–M8 的最小材料，供 fan-out 编排测试使用。"""
    sub = body["submodel"]
    sid = str(sub.get("id"))
    mtype = str(body["material_type"])
    slot = int(body.get("slot", 0))
    n = slot + 1
    space = sub.get("output_space") or {}
    concept = (space.get("concept") or "").strip() or sid
    negatives = [x for x in (space.get("negative") or []) if isinstance(x, str)]
    rival = negatives[0] if negatives else "其他概念"
    signals = [x for x in ((sub.get("input_space") or {}).get("signal") or [])
               if isinstance(x, str)]
    mediators = [x for x in (sub.get("mediators") or []) if isinstance(x, str)]
    causal = {"cause": f"现象满足第 {n} 条判据", "effect": f"归入 {concept}"}

    content = f"{mtype} 第 {n} 条：关于 {concept} 的材料。"
    align: dict[str, Any] = {}
    variables: list[str] = []
    relation_type: str | None = None
    causal_out: dict[str, Any] | None = None

    if mtype == "positive":
        content, causal_out = f"现象 {n} 是 {concept}", causal
    elif mtype == "negative":
        content, causal_out = f"现象 {n} 不是 {rival}", causal
    elif mtype == "lower":
        content = f"现象 {n}：{concept} 与 {rival} 在同一情境下的差异维度是通路数。"
        causal_out = causal
    elif mtype == "contrast":
        content = f"对比例组：{concept} 与 {rival} 在同一查询下不同，差异维度是通路数。"
        align = {"lower_refs": [f"mat_{sid}_positive_1", f"mat_{sid}_negative_1"]}
        causal_out = causal
    elif mtype == "factor":
        variables = list(mediators)
        content = (f"输入：{'、'.join(signals) or '输入变量'}；"
                   f"输出：{concept}；中介：{'、'.join(variables) or '无'}")
    elif mtype == "relation":
        relation_type = sub.get("relation_type")
        content = (f"{_RELATION_TEXT.get(str(relation_type), '关系类型明确')}："
                   f"输入变化时 {concept} 随之变化。")
        causal_out = causal
    elif mtype == "verify":
        content = f"未见场景 {n}：换一个全新业务场景，{concept} 会怎么变？"
    elif mtype == "property":
        content = f"{concept} 必然具有该性质：只作用于候选集。"
    elif mtype == "upper":
        content = f"判据 {n}：满足「{concept}」的成立条件时，即可据此归类。"

    return json.dumps(
        {
            "material_id": str(body.get("material_id") or f"mat_{sid}_{mtype}_{n}"),
            "submodel_id": sid,
            "type": mtype,
            "title": f"{mtype} {n}:{sid}",
            "content": content,
            "align": align,
            "causal": causal_out,
            "variables": variables,
            "relation_type": relation_type,
        },
        ensure_ascii=False,
    )


DEFAULT_REVIEW_SCORE = 4.0


def _review_payload(body: dict[str, Any], overrides: dict[str, float]) -> str:
    """评审请求的回显：维度名由调用方在 prompt 里给出，core 因此不必认识 agents.critic。"""
    dims = [str(name) for name in (body.get("dimensions") or [])] or list(overrides)
    return json.dumps(
        {"scores": {name: overrides.get(name, DEFAULT_REVIEW_SCORE) for name in dims}},
        ensure_ascii=False,
    )


class FakeLlm:
    """测试替身，三种取数模式：

    - 队列模式：传了 payloads 就按顺序返回；队列见底后再被调用即 AssertionError，
      用来抓「调用次数超出预期」。
    - 评审回显：请求里带 materials 时，按请求给出的维度名回显分数（默认 4.0，
      可用 review_scores 逐维压低），供 Critic 与材料流水线联调。
    - 材料回显：按请求里的 submodel / material_type 造一份材料，
      供 MaterialSmith 这类 fan-out 编排测试使用。

    无论哪种模式都记录 calls（原始 user 串 + 解析后的字段）、统计 inflight / peak，
    并支持 delay、fail_on（按 "submodel_id/type" 注入失败）。
    """

    def __init__(
        self,
        payloads: Sequence[str] | None = None,
        *,
        delay: float = 0.01,
        fail_on: Iterable[str] = (),
        review_scores: dict[str, float] | None = None,
    ) -> None:
        self.payloads = list(payloads or [])
        self.delay = delay
        self.fail_on = set(fail_on)
        self.review_scores = dict(review_scores or {})
        self.calls: list[dict[str, Any]] = []
        self.inflight = 0
        self.peak = 0

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        body = _parse_body(user)
        record: dict[str, Any] = {"system": system, "schema_hint": schema_hint, "user": user}
        record.update(body)
        self.calls.append(record)
        self.inflight += 1
        self.peak = max(self.peak, self.inflight)
        try:
            if self.delay:
                await asyncio.sleep(self.delay)
            shard = _shard_key(body)
            if shard is not None and shard in self.fail_on:
                raise RuntimeError("模型超时")
            if self.payloads:
                return self.payloads.pop(0)
            if "materials" in body:          # 评审请求：按维度回显分数
                return _review_payload(body, self.review_scores)
            if shard is not None:
                return _material_payload(body)
            raise AssertionError("FakeLlm 调用次数超出预期")
        finally:
            self.inflight -= 1


def _parse_body(user: str) -> dict[str, Any]:
    try:
        body = json.loads(user)
    except json.JSONDecodeError:
        return {}
    return body if isinstance(body, dict) else {}


def _shard_key(body: dict[str, Any]) -> str | None:
    sub, mtype = body.get("submodel"), body.get("material_type")
    if isinstance(sub, dict) and isinstance(mtype, str):
        return f"{sub.get('id')}/{mtype}"
    return None
