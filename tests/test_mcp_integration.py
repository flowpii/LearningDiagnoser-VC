# tests/test_mcp_integration.py
# MCP 主进程集成（E2）：两个 MCP Server 挂载在 FastAPI 主 app，
# 用 ASGI 内存传输直接打 JSON-RPC 端点（/mcp/rules/mcp、/mcp/graphs/mcp）。
# 注意：StreamableHTTPSessionManager.run() 每实例只能调用一次 → 每个 Server 只在一个测试里启动。
import json

import httpx
import pytest

from backend.dependencies import engine
from backend.main import app as main_app
from backend.mcp.client import call_mcp_tool, list_mcp_tools
from backend.mcp.graph_search_server import mcp as graph_mcp
from backend.mcp.rule_check_server import mcp as rules_mcp

# mcp 1.26 的 transport security 默认只放行 localhost / 127.0.0.1 Host
_BASE = "http://localhost:8000"
_RPC_HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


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


async def test_rules_mcp_mounted_end_to_end():
    async with rules_mcp.session_manager.run():
        transport = httpx.ASGITransport(app=main_app)

        # ① 原生 JSON-RPC：tools/list
        async with httpx.AsyncClient(
            transport=transport, base_url=_BASE
        ) as client:
            r = await client.post(
                "/mcp/rules/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
                headers=_RPC_HEADERS,
            )
            assert r.status_code == 200, r.text
            names = [t["name"] for t in r.json()["result"]["tools"]]
            assert "validate_target_graph" in names
            assert "validate_materials" in names

            # ② 原生 JSON-RPC：tools/call 合法靶图 → valid=True
            r2 = await client.post(
                "/mcp/rules/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "validate_target_graph",
                        "arguments": {"graph": _simple_graph()},
                    },
                },
                headers=_RPC_HEADERS,
            )
            assert r2.status_code == 200, r2.text
            payload = json.loads(r2.json()["result"]["content"][0]["text"])
            assert payload["valid"] is True
            assert payload["issue_count"] == 0

        # ③ 通用 Client 走同一挂载端点：合法→valid，非法→R0
        tools = await list_mcp_tools(f"{_BASE}/mcp/rules", transport=transport)
        assert "validate_target_graph" in [t["name"] for t in tools]

        out = await call_mcp_tool(
            f"{_BASE}/mcp/rules",
            "validate_target_graph",
            {"graph": {"submodels": []}},
            transport=transport,
        )
        assert out["valid"] is False
        assert any(i["rule"] == "R0" for i in out["issues"])


async def test_graphs_mcp_mounted_end_to_end():
    async with graph_mcp.session_manager.run():
        transport = httpx.ASGITransport(app=main_app)

        tools = await list_mcp_tools(f"{_BASE}/mcp/graphs", transport=transport)
        assert [t["name"] for t in tools] == ["search_target_graphs"]

        out = await call_mcp_tool(
            f"{_BASE}/mcp/graphs",
            "search_target_graphs",
            {"query": "肯定不存在的知识点-xyz-000"},
            transport=transport,
        )
        assert out == []
