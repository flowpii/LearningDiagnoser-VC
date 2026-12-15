# scripts/verify_env.py — 环境连通性自检（学诊版）
# 验证 PostgreSQL（端口 5433）与 Milvus（端口 19531）是否连通、业务表是否就绪。
# 运行：python scripts/verify_env.py
import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymilvus import connections, utility
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env.local")

DB_URL = (
    f"postgresql+asyncpg://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5433')}/{os.getenv('DB_NAME')}"
)


async def check_postgres() -> bool:
    engine = create_async_engine(DB_URL)
    try:
        async with engine.connect() as conn:
            r = await conn.execute(text("SELECT current_database()"))
            print("PostgreSQL 连通，库:", r.scalar())
            r2 = await conn.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name"
                )
            )
            tables = [row[0] for row in r2.fetchall()]
            print("public 表:", tables)
            return True
    except Exception as e:  # noqa: BLE001 - 自检脚本需要打印任何失败原因
        print("PostgreSQL 连通失败:", type(e).__name__, str(e)[:200])
        return False
    finally:
        await engine.dispose()


def check_milvus() -> bool:
    try:
        connections.connect(
            alias="default",
            host=os.getenv("MILVUS_HOST", "localhost"),
            port=os.getenv("MILVUS_PORT", "19531"),
        )
        print("Milvus 连通，已有集合:", utility.list_collections())
        return True
    except Exception as e:  # noqa: BLE001
        print("Milvus 连通失败:", type(e).__name__, str(e)[:200])
        return False


async def main() -> int:
    pg_ok = await check_postgres()
    milvus_ok = check_milvus()
    return 0 if (pg_ok and milvus_ok) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
