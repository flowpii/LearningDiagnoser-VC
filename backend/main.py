# backend/main.py
# 学诊后端应用入口（FastAPI）：
#   启动时配置日志 + 执行幂等迁移 + 驱动 MCP session manager；关闭时清 LLM 缓存；
#   CORS；挂载 /api/v1 路由与 /mcp/* 两个 MCP 子应用；/health 健康检查。

import os
import sys

# Windows conda 专用：把 base 的 Library/bin 加入 DLL 搜索路径，
# 让 _lzma.pyd 能找到 liblzma.dll（非 Windows 跳过，不影响 Linux/Mac）
if sys.platform == "win32":
    _conda_base_lib_bin = os.path.normpath(
        os.path.join(os.path.dirname(sys.executable), "..", "..", "Library", "bin")
    )
    if os.path.isdir(_conda_base_lib_bin):
        os.add_dll_directory(_conda_base_lib_bin)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.config import get_settings
from backend.core.llm_factory import LLMFactory
from backend.core.logger import configure_logging, get_logger
from backend.db.migrations import run_migrations
from backend.mcp.graph_search_server import mcp as graph_search_mcp
from backend.mcp.rule_check_server import mcp as rule_check_mcp

logger = get_logger(__name__)

# MCP 子应用提前创建：streamable_http_app() 会懒创建 session_manager，
# 模块级先调一次，让下面的 lifespan（session_manager.run）与 mount 共享同一实例
_GRAPH_SEARCH_MCP_APP = graph_search_mcp.streamable_http_app()
_RULE_CHECK_MCP_APP = rule_check_mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("app.starting")
    try:
        await run_migrations()
    except Exception as e:  # noqa: BLE001 - 数据库未起时不阻断应用启动
        logger.warning("app.migrations_skipped", error=str(e))
    # app.mount() 不会传播子应用 lifespan，必须手动驱动 MCP 的 session manager
    # （否则首个 MCP 请求会抛 RuntimeError: Task group is not initialized）
    async with graph_search_mcp.session_manager.run():
        async with rule_check_mcp.session_manager.run():
            try:
                yield
            finally:
                LLMFactory.clear_cache()  # 关闭时清掉模型实例缓存
                logger.info("app.stopped")


app = FastAPI(
    title="学诊 LearningDiagnoser",
    description="基于《学习观》的多智能体学习诊断系统（LangGraph + FastAPI + SSE + MCP）",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS：允许本地前端开发端口跨域访问（课件 8.6：3000 / 5173 / 8080）
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

# MCP 子应用挂载（FastMCP 自动追加 /mcp）：
#   靶图检索 → /mcp/graphs/mcp    规则校验 → /mcp/rules/mcp
app.mount("/mcp/graphs", _GRAPH_SEARCH_MCP_APP)
app.mount("/mcp/rules", _RULE_CHECK_MCP_APP)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "learningdiagnoser"}


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "backend.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False,
    )
