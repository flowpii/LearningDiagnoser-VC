# backend/core/security.py
# 安全工具：bcrypt 密码哈希 与 JWT 令牌签发（认证与依赖注入共用）。

from datetime import datetime, timedelta, timezone

import bcrypt as _bcrypt_mod
import types as _types
from jose import jwt

# 兼容性补丁：passlib 1.7.4 要读 bcrypt.__about__.__version__，而 bcrypt>=4 删了它
if not hasattr(_bcrypt_mod, "__about__"):
    _bcrypt_mod.__about__ = _types.SimpleNamespace(  # type: ignore[attr-defined]
        __version__=getattr(_bcrypt_mod, "__version__", "4.x")
    )

from passlib.context import CryptContext  # noqa: E402

from backend.config import get_settings  # noqa: E402

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """bcrypt 哈希（绝不存明文密码）。"""
    return str(pwd_context.hash(password))


def verify_password(password: str, password_hash: str) -> bool:
    """校验明文密码与哈希是否匹配。"""
    return bool(pwd_context.verify(password, password_hash))


def create_access_token(data: dict, expires_minutes: int | None = None) -> str:
    """把身份信息 + 过期时间打包，用密钥签名成 JWT 字符串。"""
    settings = get_settings()
    if expires_minutes is None:
        expires_minutes = settings.jwt_access_token_expire_minutes
    payload = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    payload["exp"] = expire
    return str(
        jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    )
