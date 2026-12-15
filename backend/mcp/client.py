# backend/mcp/client.py
# 通用 MCP Client：JSON-RPC 2.0 over HTTP（stateless Streamable HTTP）。
# Agent 节点 / 脚本通过 call_mcp_tool 调 MCP Server，无需关心协议细节。

import json
from typing import Any

import httpx

from backend.core.logger import get_logger

logger = get_logger(__name__)

# json_response=True 的 Server 要求客户端声明 Accept: application/json
_MCP_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
}


async def call_mcp_tool(
    server_url: str,
    tool_name: str,
    arguments: dict[str, Any],
    timeout: float = 30.0,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> Any:
    """调用 stateless MCP Server 的单个工具。

    Args:
        server_url: MCP Server 基础 URL，如 "http://localhost:8000/mcp/rules"
        tool_name:  工具名称，与 @mcp.tool() 注册名一致
        arguments:  工具参数字典
        timeout:    请求超时（秒）
        transport:  可选 httpx transport（测试注入 MockTransport 用）

    Returns:
        工具返回值（JSON 反序列化后的 Python 对象）

    Raises:
        httpx.HTTPStatusError:   Server 返回 4xx/5xx
        ValueError:              JSON-RPC 错误（工具内部异常）
        httpx.TimeoutException:  请求超时
    """
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    # trust_env=False：本地 MCP 调用不走系统代理（与 LLMFactory 的 httpx 客户端约定一致）
    async with httpx.AsyncClient(
        timeout=timeout, trust_env=False, transport=transport
    ) as client:
        resp = await client.post(f"{server_url}/mcp", json=payload, headers=_MCP_HEADERS)
        resp.raise_for_status()

    data = resp.json()
    if "error" in data:  # JSON-RPC 错误信封
        raise ValueError(
            f"MCP tool '{tool_name}' error: "
            f"{data['error'].get('message', str(data['error']))}"
        )

    # FastMCP 对 list[dict] 的序列化行为因版本而异：
    #   ① 每个 dict 单独放进一个 TextContent；② 整个列表序列化成一个 TextContent。
    # 必须遍历所有 content 条目，不能只取 content[0]。
    content = data.get("result", {}).get("content", [])
    if not content:
        return []

    items: list[Any] = []
    for item in content:
        if not isinstance(item, dict):
            continue
        text = item.get("text", "")
        if not text:
            continue
        try:
            parsed = json.loads(text)
        except (json.JSONDecodeError, TypeError):
            parsed = text
        if isinstance(parsed, list):
            return parsed
        items.append(parsed)
    if len(items) == 1:  # 单个 dict / 标量结果解包返回本体
        return items[0]
    return items if items else content


async def list_mcp_tools(
    server_url: str,
    timeout: float = 10.0,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> list[dict]:
    """列出 MCP Server 提供的所有工具（调试 / 验证用）。

    Returns:
        工具列表，每项含 name / description / inputSchema
    """
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    async with httpx.AsyncClient(
        timeout=timeout, trust_env=False, transport=transport
    ) as client:
        resp = await client.post(f"{server_url}/mcp", json=payload, headers=_MCP_HEADERS)
        resp.raise_for_status()
    return resp.json().get("result", {}).get("tools", [])
