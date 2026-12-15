"""Material：材料的结构化载体，生成侧与校验侧共用同一份定义。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Material:
    material_id: str
    submodel_id: str
    type: str
    title: str
    content: str
    align: dict[str, Any] = field(default_factory=dict)
    causal: dict[str, Any] | None = None
    source: str = "generated"          # generated | template
    warnings: list[str] = field(default_factory=list)
    # 只有 factor / relation 材料会用到；缺了它们，M6 与 M7 拿不到材料侧声明
    variables: list[str] = field(default_factory=list)
    relation_type: str | None = None
    # 仅 verify 验证材料使用：与 Examiner 共用，在「制定材料」阶段就设计好验证要素
    expected_answer: str = ""
    reasoning: str = ""
    kind: str | None = None
