# backend/api/v1/auth.py
# 登录认证接口：/register（注册）、/login（签发 Token）与 /me（验证鉴权）

import asyncio

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import get_settings
from backend.core.logger import get_logger
from backend.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from backend.dependencies import get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)


class LoginRequest(BaseModel):
    """登录请求体。"""

    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")


class RegisterRequest(BaseModel):
    """注册请求体（注册角色固定 learner）。"""

    username: str = Field(..., min_length=2, max_length=64)
    email: str = Field(..., min_length=5, max_length=128)
    password: str = Field(..., min_length=8, max_length=128)


class TokenResponse(BaseModel):
    """登录成功的响应体。"""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    role: str
    user_id: str


@router.post("/register")
async def register(
    req: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """注册新学习者账号（用户名或邮箱已存在则 409）。"""
    settings = get_settings()
    exists = await db.execute(
        text(
            "SELECT id FROM users WHERE tenant_id = :tid "
            "AND (email = :email OR username = :username) LIMIT 1"
        ),
        {
            "tid": settings.default_tenant_id,
            "email": req.email,
            "username": req.username,
        },
    )
    if exists.fetchone() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="用户名或邮箱已存在"
        )

    result = await db.execute(
        text(
            "INSERT INTO users (tenant_id, username, email, password_hash, role) "
            "VALUES (:tid, :username, :email, :password_hash, 'learner') RETURNING id"
        ),
        {
            "tid": settings.default_tenant_id,
            "username": req.username,
            "email": req.email,
            "password_hash": hash_password(req.password),
        },
    )
    row = result.fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="注册失败"
        )
    logger.info("auth.register_success", user_id=str(row.id))
    return {"user_id": str(row.id), "message": "注册成功"}


@router.post("/login", response_model=TokenResponse)
async def login(
    req: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录，返回 JWT Access Token（支持用户名或邮箱登录）。"""
    settings = get_settings()

    result = await db.execute(
        text(
            "SELECT id, password_hash, role, tenant_id, is_active "
            "FROM users WHERE username = :val OR email = :val LIMIT 1"
        ),
        {"val": req.username},
    )
    row = result.fetchone()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误"
        )
    if not row.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="账号已被禁用，请联系管理员"
        )

    # 密码校验是 CPU 密集型，放线程池避免阻塞事件循环
    loop = asyncio.get_running_loop()
    password_ok = await loop.run_in_executor(
        None, verify_password, req.password, row.password_hash
    )
    if not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误"
        )

    token = create_access_token(
        data={"sub": str(row.id), "role": row.role, "tenant_id": row.tenant_id},
        expires_minutes=settings.jwt_access_token_expire_minutes,
    )
    logger.info("auth.login_success", user_id=str(row.id), role=row.role)

    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
        role=row.role,
        user_id=str(row.id),
    )


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    """获取当前登录用户信息（用于验证 Token 是否有效）。"""
    return current_user
