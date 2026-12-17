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
    (
        "chat_sessions.create",
        "CREATE TABLE IF NOT EXISTS chat_sessions ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " user_id UUID,"
        " session_id VARCHAR(128) NOT NULL,"
        " thread_id VARCHAR(256) NOT NULL UNIQUE,"
        " summary TEXT,"
        " turn_count INT NOT NULL DEFAULT 0,"
        " last_label VARCHAR(32),"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW())",
    ),
    (
        "chat_messages.create",
        "CREATE TABLE IF NOT EXISTS chat_messages ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " thread_id VARCHAR(256) NOT NULL,"
        " role VARCHAR(16) NOT NULL CHECK (role IN ('user', 'assistant')),"
        " content TEXT NOT NULL,"
        " label VARCHAR(32),"
        " metadata JSONB,"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW())",
    ),
    (
        "idx_chat_messages_thread",
        "CREATE INDEX IF NOT EXISTS idx_chat_messages_thread "
        "ON chat_messages (thread_id, created_at)",
    ),
    (
        "idx_chat_sessions_tenant_id",
        "CREATE INDEX IF NOT EXISTS idx_chat_sessions_tenant_id "
        "ON chat_sessions (tenant_id)",
    ),
    (
        "learner_knowledge.create",
        "CREATE TABLE IF NOT EXISTS learner_knowledge ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " user_id UUID NOT NULL,"
        " knowledge TEXT NOT NULL,"
        " knowledge_kind VARCHAR(16) NOT NULL DEFAULT 'knowledge',"
        " submodel_id VARCHAR(64) NOT NULL,"
        " submodel_name TEXT,"
        " model_type VARCHAR(32),"
        " mastery_level DOUBLE PRECISION NOT NULL DEFAULT 0,"
        " mastery_evidence JSONB NOT NULL DEFAULT '[]'::jsonb,"
        " formulations JSONB NOT NULL DEFAULT '{}'::jsonb,"
        " source_graph JSONB,"
        " history JSONB NOT NULL DEFAULT '[]'::jsonb,"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " UNIQUE (tenant_id, user_id, knowledge, submodel_id))",
    ),
    (
        "idx_learner_knowledge_user",
        "CREATE INDEX IF NOT EXISTS idx_learner_knowledge_user "
        "ON learner_knowledge (tenant_id, user_id, knowledge)",
    ),
    (
        "learning_sessions.create",
        "CREATE TABLE IF NOT EXISTS learning_sessions ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " user_id UUID NOT NULL,"
        " session_id VARCHAR(128) NOT NULL,"
        " knowledge TEXT NOT NULL,"
        " knowledge_kind VARCHAR(16) NOT NULL DEFAULT 'knowledge',"
        " stage VARCHAR(32) NOT NULL DEFAULT 'describe',"
        " phase VARCHAR(32),"
        " current_submodel_id VARCHAR(64),"
        " cursor INT NOT NULL DEFAULT 0,"
        " round_no INT NOT NULL DEFAULT 1,"
        " state JSONB NOT NULL DEFAULT '{}'::jsonb,"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " UNIQUE (tenant_id, user_id, session_id))",
    ),
    (
        "idx_learning_sessions_user",
        "CREATE INDEX IF NOT EXISTS idx_learning_sessions_user "
        "ON learning_sessions (tenant_id, user_id, updated_at DESC)",
    ),
    (
        "chat_sessions.flow_state",
        "ALTER TABLE chat_sessions ADD COLUMN IF NOT EXISTS flow_state JSONB",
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
