# tests/test_mcp_tools.py
# MCP 工具层（E1）验证：规则校验工具 / 靶图检索工具 / 通用 Client 的 JSON-RPC 解析。
import json
import uuid

import httpx
import pytest
from sqlalchemy import text

from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine
from backend.mcp.client import call_mcp_tool, list_mcp_tools
from backend.mcp.graph_search_server import search_target_graphs
from backend.mcp.rule_check_server import validate_materials, validate_target_graph


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


# ── 规则校验 MCP 工具 ─────────────────────────────────────────────
async def test_validate_target_graph_tool_valid():
    payload = await validate_target_graph(_simple_graph())
    assert payload["valid"] is True
    assert payload["issue_count"] == 0
    assert payload["issues"] == []


async def test_validate_target_graph_tool_invalid():
    payload = await validate_target_graph({"submodels": []})
    assert payload["valid"] is False
    assert payload["issue_count"] >= 1
    assert any(i["rule"] == "R0" for i in payload["issues"])
    assert set(payload["issues"][0].keys()) == {"rule", "code", "path", "message"}


async def test_validate_materials_tool_reports_missing():
    payload = await validate_materials(_simple_graph(), [])
    assert payload["valid"] is False
    rules = {i["rule"] for i in payload["issues"]}
    assert "M1" in rules


# ── 靶图检索 MCP 工具 ─────────────────────────────────────────────
async def test_search_target_graphs_hits_inserted_row():
    kw = f"向量召回-{uuid.uuid4().hex[:8]}"
    async with AsyncSessionLocal() as s:
        await s.execute(
            text(
                "INSERT INTO target_graphs "
                "(tenant_id, knowledge, knowledge_class, status, graph) "
                "VALUES ('tenant_default', :knowledge, 'concept_only', 'draft', "
                " CAST(:graph AS JSONB))"
            ),
            {"knowledge": kw, "graph": json.dumps(_simple_graph(), ensure_ascii=False)},
        )
        await s.commit()

    rows = await search_target_graphs(kw, tenant_id="tenant_default", top_k=3)
    assert len(rows) == 1
    assert rows[0]["knowledge"] == kw
    assert rows[0]["knowledge_class"] == "concept_only"
    assert rows[0]["status"] == "draft"
    assert isinstance(rows[0]["graph"], dict)
    assert rows[0]["graph"]["knowledge_class"] == "concept_only"


async def test_search_target_graphs_no_hit():
    rows = await search_target_graphs(f"不存在的知识点-{uuid.uuid4().hex}")
    assert rows == []


# ── 通用 MCP Client（httpx.MockTransport 离线验证）────────────────
def _jsonrpc_response(result: dict) -> httpx.Response:
    return httpx.Response(
        200, json={"jsonrpc": "2.0", "id": 1, "result": result}
    )


async def test_call_mcp_tool_single_dict():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/mcp/rules/mcp"
        body = json.loads(request.content)
        assert body["method"] == "tools/call"
        assert body["params"]["name"] == "validate_target_graph"
        assert body["params"]["arguments"] == {"graph": {}}
        return _jsonrpc_response(
            {
                "content": [
                    {"type": "text", "text": json.dumps({"valid": True, "issue_count": 0})}
                ]
            }
        )

    out = await call_mcp_tool(
        "http://test/mcp/rules",
        "validate_target_graph",
        {"graph": {}},
        transport=httpx.MockTransport(handler),
    )
    assert out == {"valid": True, "issue_count": 0}


async def test_call_mcp_tool_json_list_text():
    def handler(request: httpx.Request) -> httpx.Response:
        return _jsonrpc_response(
            {"content": [{"type": "text", "text": json.dumps([{"id": "g1"}, {"id": "g2"}])}]}
        )

    out = await call_mcp_tool(
        "http://test/mcp/graphs",
        "search_target_graphs",
        {"query": "向量召回"},
        transport=httpx.MockTransport(handler),
    )
    assert out == [{"id": "g1"}, {"id": "g2"}]


async def test_call_mcp_tool_multiple_text_items():
    def handler(request: httpx.Request) -> httpx.Response:
        return _jsonrpc_response(
            {
                "content": [
                    {"type": "text", "text": json.dumps({"id": "g1"})},
                    {"type": "text", "text": json.dumps({"id": "g2"})},
                ]
            }
        )

    out = await call_mcp_tool(
        "http://test/mcp/graphs",
        "search_target_graphs",
        {"query": "x"},
        transport=httpx.MockTransport(handler),
    )
    assert out == [{"id": "g1"}, {"id": "g2"}]


async def test_call_mcp_tool_error_envelope_raises():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "error": {"code": -32603, "message": "工具内部异常"}},
        )

    with pytest.raises(ValueError, match="工具内部异常"):
        await call_mcp_tool(
            "http://test/mcp/rules",
            "validate_target_graph",
            {},
            transport=httpx.MockTransport(handler),
        )


async def test_call_mcp_tool_empty_content():
    def handler(request: httpx.Request) -> httpx.Response:
        return _jsonrpc_response({"content": []})

    out = await call_mcp_tool(
        "http://test/mcp/rules",
        "validate_target_graph",
        {},
        transport=httpx.MockTransport(handler),
    )
    assert out == []


async def test_list_mcp_tools():
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["method"] == "tools/list"
        return _jsonrpc_response(
            {
                "tools": [
                    {"name": "validate_target_graph", "description": "d", "inputSchema": {}},
                    {"name": "validate_materials", "description": "d", "inputSchema": {}},
                ]
            }
        )

    tools = await list_mcp_tools(
        "http://test/mcp/rules", transport=httpx.MockTransport(handler)
    )
    assert [t["name"] for t in tools] == ["validate_target_graph", "validate_materials"]
