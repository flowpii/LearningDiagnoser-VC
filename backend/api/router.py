# backend/api/router.py
# 路由汇总：所有业务路由统一挂到 /api/v1 前缀下。
# 顺序：统一入口 /chat 放最前（主入口「总机」），其余 /auth、/pipeline 为分机。

from fastapi import APIRouter

from backend.api.v1 import auth, learning, pipeline, unified_chat

api_router = APIRouter()
api_router.include_router(unified_chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(pipeline.router, prefix="/pipeline", tags=["pipeline"])
api_router.include_router(learning.router, prefix="/learning", tags=["learning"])
