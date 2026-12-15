# backend/mcp/graph_search_server.py
# 学诊靶图库 MCP Server（对标课件 5.10 的 knowledge_base_server）：
#   把「已生成的渐构靶图」以标准 MCP 工具暴露给任意 MCP Client（教师端 / 其他 Agent / Claude Desktop）。
#   工具：search_target_graphs —— 按知识点关键词检索 PostgreSQL target_graphs 表。

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from backend.core.logger import get_logger

logger = get_logger(__name__)

mcp = FastMCP(
    name="LearningDiagnoser-GraphSearch",
    stateless_http=True,
    json_response=True,
)


def _maybe_json(value: Any) -> Any:
    """JSONB 列在 asyncpg 下可能以 str 或 dict 返回，统一成 Python 对象。"""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


@mcp.tool()
async def search_target_graphs(
    query: str,
    tenant_id: str = "tenant_default",
    top_k: int = 3,
) -> list[dict]:
    """搜索已生成的渐构靶图（按知识点关键词模糊匹配，最新优先）。

    Args:
        query:     待学知识点关键词（中文或英文）
        tenant_id: 租户标识（数据隔离，默认 tenant_default）
        top_k:     返回条数上限（默认 3，最多 20）

    Returns:
        List of target graphs, each with:
        - id:              靶图 UUID
        - knowledge:       待学知识点
        - knowledge_class: concept_only / relation_with_context
        - status:          draft / confirmed / retired
        - graph:           完整 TargetGraph JSON
        - created_at:      生成时间（ISO 字符串）
    """
    from sqlalchemy import text

    from backend.dependencies import AsyncSessionLocal

    top_k = max(1, min(int(top_k or 3), 20))
    kw = f"%{(query or '').strip()}%"
    async with AsyncSessionLocal() as s:
        rows = (
            await s.execute(
                text(
                    "SELECT id, knowledge, knowledge_class, status, graph, created_at "
                    "FROM target_graphs "
                    "WHERE tenant_id = :tenant_id AND knowledge ILIKE :kw "
                    "ORDER BY created_at DESC LIMIT :top_k"
                ),
                {"tenant_id": tenant_id, "kw": kw, "top_k": top_k},
            )
        ).fetchall()

    result = [
        {
            "id": str(r.id),
            "knowledge": r.knowledge,
            "knowledge_class": r.knowledge_class,
            "status": r.status,
            "graph": _maybe_json(r.graph),
            "created_at": r.created_at.isoformat()
            if hasattr(r.created_at, "isoformat")
            else str(r.created_at),
        }
        for r in rows
    ]
    logger.info("graph_search_mcp.search_done", query=query[:50], hits=len(result))
    return result


# ── 独立运行入口（python backend/mcp/graph_search_server.py）────────────────
if __name__ == "__main__":
    import os

    import uvicorn

    port = int(os.getenv("GRAPH_SEARCH_MCP_SERVER_PORT", "8001"))
    print(f"Graph Search MCP Server → http://localhost:{port}/mcp")
    uvicorn.run(mcp.streamable_http_app(), host="0.0.0.0", port=port)
