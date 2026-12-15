# backend/main.py
# 学诊后端应用入口（FastAPI）：
#   启动时配置日志 + 执行幂等迁移；关闭时清 LLM 缓存；CORS；挂载 /api/v1 路由；/health 健康检查。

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

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("app.starting")
    try:
        await run_migrations()
    except Exception as e:  # noqa: BLE001 - 数据库未起时不阻断应用启动
        logger.warning("app.migrations_skipped", error=str(e))
    yield
    LLMFactory.clear_cache()  # 关闭时清掉模型实例缓存
    logger.info("app.stopped")


app = FastAPI(
    title="学诊 LearningDiagnoser",
    description="基于《学习观》的多智能体学习诊断系统（LangGraph + FastAPI + SSE）",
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
