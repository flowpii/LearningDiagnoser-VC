# tests/test_db.py
# 数据库链路验证：get_db 连通、四张业务表就绪、迁移幂等。
import pytest
from sqlalchemy import text

from backend.db.migrations import run_migrations
from backend.dependencies import engine, get_db

EXPECTED_TABLES = {"users", "target_graphs", "material_sets", "pipeline_runs"}


@pytest.fixture(autouse=True)
async def _dispose_engine():
    """每个测试结束释放连接池（pytest-asyncio 每测试独立事件循环）。"""
    yield
    await engine.dispose()


async def test_get_db_connects_and_tables_exist():
    async for db in get_db():
        r = await db.execute(text("SELECT current_database()"))
        assert r.scalar() == "learningdiagnoser"
        r = await db.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            )
        )
        tables = {row[0] for row in r.fetchall()}
        assert EXPECTED_TABLES <= tables


async def test_run_migrations_idempotent():
    await run_migrations()
    await run_migrations()


async def test_pipeline_runs_columns_after_migration():
    await run_migrations()
    async for db in get_db():
        r = await db.execute(
            text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name = 'pipeline_runs'"
            )
        )
        cols = {row[0] for row in r.fetchall()}
        assert {"duration_ms", "error", "fully_valid", "status"} <= cols
