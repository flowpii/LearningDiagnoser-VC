# backend/agents/coach/session.py
# CoachSession：基于 run_coach 计划的分步推演器（给 SSE / 前端逐步驱动用）。

from typing import Any


class CoachSession:
    """把阶段化会话计划包装成可逐步推进的游标会话。"""

    def __init__(self, plan: dict[str, Any], cursor: int = 0):
        self.plan = plan
        self.cursor = max(0, int(cursor))

    @property
    def stages(self) -> list[dict[str, Any]]:
        return list(self.plan.get("stages") or [])

    @property
    def total_steps(self) -> int:
        return len(self.stages)

    @property
    def finished(self) -> bool:
        return self.cursor >= self.total_steps

    def current(self) -> dict[str, Any] | None:
        return None if self.finished else self.stages[self.cursor]

    def advance(self) -> dict[str, Any] | None:
        if not self.finished:
            self.cursor += 1
        return self.current()

    def progress(self) -> dict[str, int]:
        return {"step": self.cursor, "total": self.total_steps}

    def to_dict(self) -> dict[str, Any]:
        return {
            "plan": self.plan,
            "cursor": self.cursor,
            "progress": self.progress(),
            "finished": self.finished,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CoachSession":
        return cls(data.get("plan") or {}, cursor=int(data.get("cursor") or 0))
