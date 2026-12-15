# tests/test_auth.py
# 认证链路验证：密码哈希 / JWT 编解码 / 登录与 /me 端到端（走真实 PostgreSQL）。
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from jose import jwt

from backend.api.v1 import auth
from backend.config import get_settings
from backend.core.security import create_access_token, hash_password, verify_password
from backend.db.seed import seed_users
from backend.dependencies import engine


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


def _app() -> FastAPI:
    app = FastAPI()
    app.include_router(auth.router, prefix="/api/v1/auth")
    return app


def test_password_hash_and_verify():
    h = hash_password("Learner@123456")
    assert h != "Learner@123456"
    assert verify_password("Learner@123456", h) is True
    assert verify_password("wrong", h) is False


def test_create_access_token_decode():
    s = get_settings()
    token = create_access_token(
        {"sub": "u-1", "role": "learner", "tenant_id": "tenant_default"}, 10
    )
    decoded = jwt.decode(token, s.jwt_secret_key, algorithms=[s.jwt_algorithm])
    assert decoded["sub"] == "u-1"
    assert decoded["role"] == "learner"


async def test_seed_users_idempotent():
    await seed_users()
    await seed_users()


async def test_login_and_me():
    await seed_users()
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/auth/login",
            json={"username": "learner@example.com", "password": "Learner@123456"},
        )
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["token_type"] == "bearer"
        assert body["role"] == "learner"
        token = body["access_token"]

        r2 = await client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert r2.status_code == 200
        assert r2.json()["role"] == "learner"
        assert r2.json()["user_id"] == body["user_id"]


async def test_login_wrong_password_401():
    await seed_users()
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/auth/login",
            json={"username": "learner@example.com", "password": "wrong-password"},
        )
        assert r.status_code == 401


async def test_me_without_token_rejected():
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/auth/me")
        assert r.status_code in (401, 403)


async def test_me_with_invalid_token_rejected():
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get(
            "/api/v1/auth/me", headers={"Authorization": "Bearer not-a-token"}
        )
        assert r.status_code == 401
