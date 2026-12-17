# backend/config.py
# 全项目唯一的「配置中心」：从 .env.local 读取所有配置项，供任何模块取用。
# 任何地方要用配置都从这里取，绝不在代码里硬编码。

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """配置模型：每个类属性对应 .env.local 里的一项配置（大小写不敏感）。"""

    # ── 数据库（PostgreSQL）──
    db_host: str = "localhost"
    db_port: int = 5433          # 宿主 5432 已占用，隔离到 5433
    db_name: str = "learningdiagnoser"
    db_user: str                 # 必填
    db_password: str             # 必填

    # ── Milvus 向量库 ──
    milvus_host: str = "localhost"
    milvus_port: int = 19531     # 宿主 19530 已占用，隔离到 19531

    # ── 大模型（DeepSeek）──
    deepseek_api_key: str        # 必填
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model_chat: str = "deepseek-chat"
    deepseek_model_coder: str = "deepseek-coder"
    # 运行模式：auto（默认；无有效 Key 时自动启用本地确定性引擎）| local | llm
    # 本地模式不访问任何外部大模型，仍完整运行《学习观》五步循环，便于离线演示与测试。
    llm_mode: str = "auto"

    # ── JWT 认证 ──
    jwt_secret_key: str          # 必填
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 10080

    # ── 可观测性（Langfuse）──
    langfuse_enabled: bool = False                     # 开关：默认关闭，未启用时观测层全部 Noop
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"  # 自托管改为 http://localhost:3000

    # ── 应用基础配置 ──
    app_env: str = "local"
    app_debug: bool = False
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    default_tenant_id: str = "tenant_default"

    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        """把数据库散件拼成 SQLAlchemy 异步连接串。"""
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache()
def get_settings() -> Settings:
    """获取全局唯一的配置对象（@lru_cache 保证只创建一次、只读一次文件）。"""
    return Settings()
