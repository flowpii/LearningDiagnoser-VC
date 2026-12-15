# backend/mcp/rule_check_server.py
# 学诊规则校验 MCP Server（对标课件 5.10 的 web_search_server 定位：第二个工具 Server）：
#   把零 Token 的纯函数规则闸（R0–R7 靶图校验 / M1–M8 材料校验）以 MCP 工具暴露，
#   任意 MCP Client 可离线校验任意靶图 / 整组材料 JSON。

from dataclasses import asdict
from typing import Any

from mcp.server.fastmcp import FastMCP

from backend.core.logger import get_logger
from backend.rules.issue import Issue
from backend.rules.material_rules import validate_materials as _validate_materials
from backend.rules.target_graph_rules import validate_target_graph as _validate_target_graph

logger = get_logger(__name__)

mcp = FastMCP(
    name="LearningDiagnoser-RuleCheck",
    stateless_http=True,
    json_response=True,
)


def _issues_payload(issues: list[Issue]) -> dict[str, Any]:
    return {
        "valid": not issues,
        "issue_count": len(issues),
        "issues": [asdict(i) for i in issues],
    }


@mcp.tool()
async def validate_target_graph(graph: dict) -> dict:
    """校验渐构靶图是否通过 R0–R7 规则闸（零 Token 纯函数，不调 LLM）。

    Args:
        graph: 渐构靶图 JSON（含 knowledge_class / submodels / deps / entry / exit）

    Returns:
        {valid: bool, issue_count: int, issues: [{rule, code, path, message}, ...]}
    """
    issues = _validate_target_graph(graph if isinstance(graph, dict) else {})
    logger.info("rule_check_mcp.validate_graph", valid=not issues, issues=len(issues))
    return _issues_payload(issues)


@mcp.tool()
async def validate_materials(graph: dict, materials: list) -> dict:
    """校验整组学习材料是否通过 M1–M8 规则闸（类型齐全 / 数量下限 / 因果 / 对比 / 去重等）。

    Args:
        graph:     渐构靶图 JSON
        materials: 学习材料 JSON 数组

    Returns:
        {valid: bool, issue_count: int, issues: [{rule, code, path, message}, ...]}
    """
    issues = _validate_materials(
        graph if isinstance(graph, dict) else {},
        materials if isinstance(materials, list) else [],
    )
    logger.info("rule_check_mcp.validate_materials", valid=not issues, issues=len(issues))
    return _issues_payload(issues)


# ── 独立运行入口（python backend/mcp/rule_check_server.py）──────────────────
if __name__ == "__main__":
    import os

    import uvicorn

    port = int(os.getenv("RULE_CHECK_MCP_SERVER_PORT", "8002"))
    print(f"Rule Check MCP Server → http://localhost:{port}/mcp")
    uvicorn.run(mcp.streamable_http_app(), host="0.0.0.0", port=port)
