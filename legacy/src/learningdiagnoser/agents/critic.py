"""Critic：材料语义评审骨架（六维打分）。

只做「打分 → 判阈值 → 出 C1–C6」这三件事，评审结果由注入的 LlmClient 提供：
M0 阶段用 core.llm.FakeLlm 注入，不调真实模型；六维只认固定键，不接受模型自造维度。
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any

from learningdiagnoser.core.llm import LlmClient
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.schema.material import Material

DEFAULT_THRESHOLD = 3.0

# 维度 → 规则号固定映射；顺序即 C1..C6，改顺序等于改契约
DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("alignment", "C1"),       # 下上对齐
    ("causal", "C2"),          # 因果交代
    ("contrast", "C3"),        # 对比例组是否两个特定例子
    ("abstraction", "C4"),     # 抽象层级匹配
    ("anti_rote", "C5"),       # 是否诱导记言
    ("verify_unseen", "C6"),   # 验证是否测未见
)
DIMENSION_KEYS: tuple[str, ...] = tuple(name for name, _ in DIMENSIONS)

SYSTEM_PROMPT = """你是学习材料质检员。只输出 JSON，不写解释文字。
对六个维度各打 1–5 分，低于 3 分的维度必须说明材料哪里不满足要求。
维度含义：alignment 下上对齐；causal 因果交代；contrast 对比例组是否两个特定例子；
abstraction 抽象层级匹配；anti_rote 是否诱导记言；verify_unseen 验证是否测未见。"""

SCHEMA_HINT = """{"scores": {"alignment": 1-5, "causal": 1-5, "contrast": 1-5,
"abstraction": 1-5, "anti_rote": 1-5, "verify_unseen": 1-5},
"issues": [{"dimension": "维度名", "message": "不给分的理由"}]}"""


@dataclass(frozen=True)
class CriticReport:
    scores: dict[str, float] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        """任一一维低于阈值就会产生 Issue；没有 Issue 即视为通过。"""
        return not self.issues

    def render(self) -> str:
        lines = [" ".join(f"{name}={score:.1f}" for name, score in self.scores.items())]
        lines.extend(f"{i.rule}:{i.code} {i.path} {i.message}" for i in self.issues)
        lines.append("结论：" + ("通过" if self.passed else "打回"))
        return "\n".join(lines)


class Critic:
    """材料语义评审：拿 LLM 的六维分数，按阈值判通过/打回。"""

    def __init__(self, llm: LlmClient, *, threshold: float = DEFAULT_THRESHOLD) -> None:
        self._llm = llm
        self._threshold = threshold

    async def review(self, graph: dict[str, Any], materials: list[Material]) -> CriticReport:
        """graph 与 materials 只读：payload 里放的是 asdict 副本，原对象不被触碰。"""
        raw = await self._llm.complete_json(
            system=SYSTEM_PROMPT,
            user=self._user_prompt(graph, materials),
            schema_hint=SCHEMA_HINT,
        )
        return self._to_report(json.loads(raw))

    def _user_prompt(self, graph: dict[str, Any], materials: list[Material]) -> str:
        payload = {
            "knowledge_class": graph.get("knowledge_class"),
            # 显式给出待评维度：模型只许在这六个键上打分，注入的替身也靠它回显
            "dimensions": list(DIMENSION_KEYS),
            "submodels": [
                {"id": sub.get("id"), "role": sub.get("role"), "model_type": sub.get("model_type"),
                 "materials_required": sub.get("materials_required")}
                for sub in graph.get("submodels") or []
                if isinstance(sub, dict)
            ],
            # asdict 生成副本：评审不该改动生成侧的 Material 实例
            "materials": [asdict(material) for material in materials],
        }
        return json.dumps(payload, ensure_ascii=False)

    def _to_report(self, payload: Any) -> CriticReport:
        if not isinstance(payload, dict):
            raise ValueError("Critic 输出必须是一个 JSON 对象")
        raw_scores = payload.get("scores")
        given: dict[str, Any] = raw_scores if isinstance(raw_scores, dict) else {}
        comments = {
            str(item.get("dimension")): str(item.get("message", ""))
            for item in (payload.get("issues") or [])
            if isinstance(item, dict) and item.get("dimension")
        }

        scores: dict[str, float] = {}
        issues: list[Issue] = []
        for name, rule in DIMENSIONS:
            raw = given.get(name)
            # bool 是 int 的子类，必须先排除，否则 True 会被当成 1 分
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                scores[name] = 0.0
                issues.append(Issue(rule, "score_missing", f"/scores/{name}",
                                    f"{name} 未给出可用分数，按 0 分计（阈 {self._threshold:.1f}）"))
                continue
            score = float(raw)
            scores[name] = score
            if score < self._threshold:
                detail = f"：{comments[name]}" if comments.get(name) else ""
                issues.append(Issue(rule, "below_threshold", f"/scores/{name}",
                                    f"{name} 得分 {score:.1f} 低于阈值 {self._threshold:.1f}{detail}"))
        return CriticReport(scores=scores, issues=issues)
