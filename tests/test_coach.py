# tests/test_coach.py
# F3 Coach 学习执行 Agent 验证：拓扑排序 / 材料分组 / 五阶段展开（例规 vs 规例）/
# 状态机游标推进 / CoachSession 分步 / 输入校验 / JSON + SSE 接口。
import json

import httpx
import pytest
from fastapi import FastAPI

from backend.agents.coach.graph import COACH_GRAPH, run_coach
from backend.agents.coach.prompts import PHASES
from backend.agents.coach.session import CoachSession
from backend.core.exceptions import InvalidInputError
from backend.dependencies import get_current_user


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "Hybrid 召回",
                "model_type": "discriminative",
            },
            {
                "id": "sm2",
                "role": "output_concept",
                "name": "召回率",
                "model_type": "discriminative",
            },
            {
                "id": "sm3",
                "role": "relation",
                "name": "召回策略 → 召回率",
                "model_type": "associative",
                "relation_type": "nonlinear",
                "mediators": ["topK"],
            },
        ],
        "deps": [
            {"from": "sm1", "to": "sm3", "kind": "required"},
            {"from": "sm2", "to": "sm3", "kind": "required"},
        ],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
    }


def _materials() -> list[dict]:
    def m(mid: str, sid: str, typ: str, title: str) -> dict:
        return {
            "material_id": mid,
            "submodel_id": sid,
            "type": typ,
            "title": title,
            "content": f"{title} 内容",
        }

    return [
        m("m_sm1_upper", "sm1", "upper", "Hybrid 召回判据"),
        m("m_sm1_pos", "sm1", "positive", "正例 1"),
        m("m_sm1_neg", "sm1", "negative", "负例 1"),
        m("m_sm1_contrast", "sm1", "contrast", "对比例组"),
        m("m_sm1_verify", "sm1", "verify", "验证题"),
        m("m_sm2_pos", "sm2", "positive", "召回率正例"),
        m("m_sm3_upper", "sm3", "upper", "非线性正相关"),
        m("m_sm3_factor", "sm3", "factor", "因素材料"),
        m("m_sm3_relation", "sm3", "relation", "关系材料"),
        m("m_sm3_lower", "sm3", "lower", "分段例组"),
        m("m_orphan", "smX", "upper", "孤儿材料"),
    ]


def test_graph_has_expected_nodes():
    assert {"organize", "schedule", "step", "advance"} <= set(
        COACH_GRAPH.get_graph().nodes.keys()
    )


async def test_run_coach_topological_order_and_five_phases():
    result = await run_coach(_graph(), _materials())
    assert result["status"] == "ok"
    assert result["finished"] is True
    assert result["submodels_order"] == ["sm1", "sm2", "sm3"]
    assert result["total_steps"] == 15
    assert result["direction"] == "bottom_up"
    stages = result["stages"]
    assert [s["phase"] for s in stages[:5]] == [p for p, _ in PHASES]
    assert [s["phase_label"] for s in stages[:5]] == ["定向", "示范", "练习", "变式", "反馈"]
    assert all(s["submodel_id"] == "sm1" for s in stages[:5])
    assert stages[0]["kind"] == "prompt"  # 定向无材料
    all_ids = [mid for s in stages for mid in s["material_ids"]]
    assert "m_orphan" not in all_ids  # 未知子模型的材料被忽略


async def test_coach_bottom_up_demo_lower_before_upper():
    result = await run_coach(_graph(), _materials())
    demo = result["stages"][1]  # sm1 demonstrate（bottom_up）
    types = [m["type"] for m in demo["materials"]]
    # 例（lower 类）在前，规（upper）在后
    first_upper = types.index("upper")
    assert all(t == "upper" for t in types[first_upper:])
    assert result["stages"][2]["material_ids"] == ["m_sm1_verify"]  # 练习用 verify
    assert result["stages"][3]["material_ids"] == ["m_sm1_contrast"]  # 变式优先对比例组
    assert result["stages"][4]["material_ids"] == ["m_sm1_upper"]  # 反馈回看 upper


async def test_coach_top_down_demo_upper_before_lower():
    result = await run_coach(_graph(), _materials(), direction="top_down")
    demo = result["stages"][1]
    types = [m["type"] for m in demo["materials"]]
    assert types[0] == "upper"
    assert "positive" in types


async def test_coach_direction_from_diagnosis():
    result = await run_coach(
        _graph(), _materials(), diagnosis={"recommended_direction": "top_down"}
    )
    assert result["direction"] == "top_down"


async def test_coach_session_advance():
    plan = await run_coach(_graph(), _materials())
    session = CoachSession(plan)
    assert session.total_steps == 15
    first = session.current()
    assert first is not None
    assert first["phase"] == "orient" and first["submodel_id"] == "sm1"
    session.advance()
    assert session.current()["phase"] == "demonstrate"
    for _ in range(14):  # 1 + 14 = 15 步走完
        session.advance()
    assert session.finished is True
    assert session.current() is None
    assert session.advance() is None
    data = session.to_dict()
    restored = CoachSession.from_dict(data)
    assert restored.finished is True and restored.cursor == 15


async def test_coach_rejects_invalid_input():
    with pytest.raises(InvalidInputError):
        await run_coach({}, [])
    with pytest.raises(InvalidInputError):
        await run_coach(_graph(), "not-a-list")  # type: ignore[arg-type]


# ── API（JSON + SSE）─────────────────────────────────────────
@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


def _app():
    from backend.api.v1 import learning

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-3", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user
    return app


async def test_coach_session_api():
    app = _app()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/coach/session",
            json={"graph": _graph(), "materials": _materials()},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["total_steps"] == 15
    assert body["current_stage"]["phase"] == "orient"
    assert body["session"]["progress"] == {"step": 0, "total": 15}


async def test_coach_session_stream_sse():
    app = _app()
    transport = httpx.ASGITransport(app=app)
    events: list[dict] = []
    async with httpx.AsyncClient(
        transport=transport, base_url="http://test"
    ) as client:
        async with client.stream(
            "POST",
            "/api/v1/learning/coach/session/stream",
            json={"graph": _graph(), "materials": _materials()},
        ) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    assert events[0]["type"] == "session"
    assert events[0]["total_steps"] == 15
    stages = [e for e in events if e["type"] == "stage"]
    assert len(stages) == 15
    assert stages[0]["stage"]["phase"] == "orient"
    assert stages[0]["index"] == 0
    assert events[-1]["type"] == "done"
