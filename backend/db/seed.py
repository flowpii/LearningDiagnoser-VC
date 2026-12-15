# backend/db/seed.py
# 灌入测试账号（幂等）：learner / teacher / admin。
# 由 scripts/seed_data.py 入口调用，测试也可直接 import seed_users()。

from sqlalchemy import text

from backend.core.logger import get_logger
from backend.core.security import hash_password
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

SEED_USERS = [
    ("learner", "learner@example.com", "Learner@123456", "learner"),
    ("teacher", "teacher@example.com", "Teacher@123456", "teacher"),
    ("admin", "admin@example.com", "Admin@123456", "admin"),
]


async def seed_users() -> int:
    """插入测试账号（已存在则跳过），返回新增条数。"""
    inserted = 0
    async with AsyncSessionLocal() as session:
        for username, email, password, role in SEED_USERS:
            result = await session.execute(
                text(
                    "INSERT INTO users (tenant_id, username, email, password_hash, role) "
                    "VALUES (:tenant_id, :username, :email, :password_hash, :role) "
                    "ON CONFLICT (tenant_id, email) DO NOTHING RETURNING id"
                ),
                {
                    "tenant_id": "tenant_default",
                    "username": username,
                    "email": email,
                    "password_hash": hash_password(password),
                    "role": role,
                },
            )
            if result.fetchone() is not None:
                inserted += 1
        await session.commit()
    logger.info("db.seed_users_done", inserted=inserted)
    return inserted
