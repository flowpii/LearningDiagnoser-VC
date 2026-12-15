# backend/db/migrations.py
# 幂等的自动迁移补丁：全新库由 scripts/init_db.sql 一次建全，
# 已存在的库由本模块在应用启动时补齐增量字段/索引。
# 规矩：只增不毁（ADD / CREATE IF NOT EXISTS），严禁 DROP / TRUNCATE。

from sqlalchemy import text

from backend.core.logger import get_logger
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

# 所有补丁，按时间顺序追加。SQL 必须幂等（带 IF NOT EXISTS）
_MIGRATIONS: list[tuple[str, str]] = [
    (
        "pipeline_runs.duration_ms",
        "ALTER TABLE pipeline_runs ADD COLUMN IF NOT EXISTS duration_ms INT",
    ),
    (
        "pipeline_runs.error",
        "ALTER TABLE pipeline_runs ADD COLUMN IF NOT EXISTS error TEXT",
    ),
    (
        "idx_target_graphs_knowledge",
        "CREATE INDEX IF NOT EXISTS idx_target_graphs_knowledge "
        "ON target_graphs (knowledge)",
    ),
    (
        "idx_pipeline_runs_created_at",
        "CREATE INDEX IF NOT EXISTS idx_pipeline_runs_created_at "
        "ON pipeline_runs (created_at DESC)",
    ),
]


async def run_migrations() -> None:
    """应用启动时执行所有 Schema 补丁；单条失败只警告，不阻断启动。"""
    async with AsyncSessionLocal() as session:
        for desc, sql in _MIGRATIONS:
            try:
                await session.execute(text(sql))
                await session.commit()
            except Exception as e:  # noqa: BLE001 - 补丁失败不应阻断启动
                await session.rollback()
                if "already exists" not in str(e):
                    logger.warning("db.migration_failed", column=desc, error=str(e))
    logger.info("db.migrations_done", count=len(_MIGRATIONS))
