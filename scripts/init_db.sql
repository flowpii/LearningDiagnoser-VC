-- ============================================================
-- LearningDiagnoser PostgreSQL 数据库初始化脚本（学诊版）
-- Docker 首次启动时自动执行（挂载到 /docker-entrypoint-initdb.d/）
-- 三大约定：UUID 主键 / tenant_id 多租户 / created_at·updated_at 时间戳
-- ============================================================

-- 启用 UUID 自动生成扩展
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================
-- 用户与权限表
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id       VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    username        VARCHAR(64) NOT NULL,
    email           VARCHAR(128) NOT NULL,
    password_hash   VARCHAR(256) NOT NULL,      -- bcrypt 哈希，绝不存明文
    role            VARCHAR(16) NOT NULL CHECK (role IN ('learner', 'teacher', 'admin')),
    is_active       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, email)
);
CREATE INDEX IF NOT EXISTS idx_users_tenant_id ON users (tenant_id);
CREATE INDEX IF NOT EXISTS idx_users_role ON users (role);

-- ============================================================
-- 渐构靶图（Architect Agent 产物）
-- ============================================================
CREATE TABLE IF NOT EXISTS target_graphs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id       VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    knowledge       TEXT NOT NULL,              -- 待学知识点
    knowledge_class VARCHAR(32)
                    CHECK (knowledge_class IN ('concept_only', 'relation_with_context')),
    status          VARCHAR(16) NOT NULL DEFAULT 'draft'
                    CHECK (status IN ('draft', 'confirmed', 'retired')),
    version         INT NOT NULL DEFAULT 1,
    graph           JSONB NOT NULL,             -- 完整 TargetGraph JSON
    rule_issues     JSONB,                      -- R0–R7 校验残留 Issue（无则不写）
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_target_graphs_tenant_id ON target_graphs (tenant_id);
CREATE INDEX IF NOT EXISTS idx_target_graphs_knowledge ON target_graphs (knowledge);

-- ============================================================
-- 材料集（MaterialSmith + Critic 产物）
-- ============================================================
CREATE TABLE IF NOT EXISTS material_sets (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id       VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    target_graph_id UUID REFERENCES target_graphs(id) ON DELETE CASCADE,
    materials       JSONB NOT NULL,             -- 整套材料 JSON 数组
    critic_report   JSONB,                      -- 语义评审六维报告
    slot_count      INT NOT NULL DEFAULT 0,     -- 必填槽位总数
    degraded_count  INT NOT NULL DEFAULT 0,     -- 模板兜底降级槽位数
    fully_valid     BOOLEAN NOT NULL DEFAULT FALSE,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_material_sets_target_graph_id ON material_sets (target_graph_id);

-- ============================================================
-- 全链路运行记录（Architect → MaterialSmith → Critic）
-- ============================================================
CREATE TABLE IF NOT EXISTS pipeline_runs (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id       VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    knowledge       TEXT NOT NULL,
    target_graph_id UUID REFERENCES target_graphs(id) ON DELETE SET NULL,
    material_set_id UUID REFERENCES material_sets(id) ON DELETE SET NULL,
    status          VARCHAR(16) NOT NULL DEFAULT 'running'
                    CHECK (status IN ('running', 'succeeded', 'failed', 'degraded')),
    fully_valid     BOOLEAN NOT NULL DEFAULT FALSE,
    duration_ms     INT,
    error           TEXT,
    created_by      UUID REFERENCES users(id),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    finished_at     TIMESTAMPTZ
);
CREATE INDEX IF NOT EXISTS idx_pipeline_runs_tenant_id ON pipeline_runs (tenant_id);
CREATE INDEX IF NOT EXISTS idx_pipeline_runs_created_at ON pipeline_runs (created_at DESC);

-- ============================================================
-- 对话会话（多轮记忆摘要 / 轮数 / 最近意图；thread_id 唯一）
-- ============================================================
CREATE TABLE IF NOT EXISTS chat_sessions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id       VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    user_id         UUID,
    session_id      VARCHAR(128) NOT NULL,
    thread_id       VARCHAR(256) NOT NULL UNIQUE,   -- user_{uid}_session_{sid}
    summary         TEXT,                           -- 摘要压缩后的学习画像摘要
    turn_count      INT NOT NULL DEFAULT 0,
    last_label      VARCHAR(32),                    -- 最近一轮的路由 label
    flow_state      JSONB,                          -- 对话式学习链路状态（材料/候选待学知识/队列）
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_chat_sessions_tenant_id ON chat_sessions (tenant_id);

-- ============================================================
-- 对话消息（每轮 user + assistant 两条，按 created_at 排序）
-- ============================================================
CREATE TABLE IF NOT EXISTS chat_messages (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id       VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    thread_id       VARCHAR(256) NOT NULL,
    role            VARCHAR(16) NOT NULL CHECK (role IN ('user', 'assistant')),
    content         TEXT NOT NULL,
    label           VARCHAR(32),
    metadata        JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_chat_messages_thread ON chat_messages (thread_id, created_at);

-- ============================================================
-- 知识结构库（H3：跨会话记录学习者知识结构与 mastery）
-- ============================================================
CREATE TABLE IF NOT EXISTS learner_knowledge (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id           VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    user_id             UUID NOT NULL,
    knowledge           TEXT NOT NULL,
    knowledge_kind      VARCHAR(16) NOT NULL DEFAULT 'knowledge',
    submodel_id         VARCHAR(64) NOT NULL,
    submodel_name       TEXT,
    model_type          VARCHAR(32),
    mastery_level       DOUBLE PRECISION NOT NULL DEFAULT 0,
    mastery_evidence    JSONB NOT NULL DEFAULT '[]'::jsonb,
    formulations        JSONB NOT NULL DEFAULT '{}'::jsonb,   -- {system_draft, learner}
    source_graph        JSONB,
    history             JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, user_id, knowledge, submodel_id)
);
CREATE INDEX IF NOT EXISTS idx_learner_knowledge_user
    ON learner_knowledge (tenant_id, user_id, knowledge);

-- ============================================================
-- 学习会话（H4：断点续学 / 五步循环状态 / failure_history）
-- ============================================================
CREATE TABLE IF NOT EXISTS learning_sessions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    tenant_id           VARCHAR(64) NOT NULL DEFAULT 'tenant_default',
    user_id             UUID NOT NULL,
    session_id          VARCHAR(128) NOT NULL,
    knowledge           TEXT NOT NULL,
    knowledge_kind      VARCHAR(16) NOT NULL DEFAULT 'knowledge',
    stage               VARCHAR(32) NOT NULL DEFAULT 'describe',
    phase               VARCHAR(32),
    current_submodel_id VARCHAR(64),
    cursor              INT NOT NULL DEFAULT 0,
    round_no            INT NOT NULL DEFAULT 1,
    state               JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, user_id, session_id)
);
CREATE INDEX IF NOT EXISTS idx_learning_sessions_user
    ON learning_sessions (tenant_id, user_id, updated_at DESC);

-- ============================================================
-- updated_at 自动刷新触发器
-- ============================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_users_updated_at ON users;
CREATE TRIGGER trg_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trg_target_graphs_updated_at ON target_graphs;
CREATE TRIGGER trg_target_graphs_updated_at
    BEFORE UPDATE ON target_graphs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trg_chat_sessions_updated_at ON chat_sessions;
CREATE TRIGGER trg_chat_sessions_updated_at
    BEFORE UPDATE ON chat_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trg_learner_knowledge_updated_at ON learner_knowledge;
CREATE TRIGGER trg_learner_knowledge_updated_at
    BEFORE UPDATE ON learner_knowledge
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS trg_learning_sessions_updated_at ON learning_sessions;
CREATE TRIGGER trg_learning_sessions_updated_at
    BEFORE UPDATE ON learning_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

