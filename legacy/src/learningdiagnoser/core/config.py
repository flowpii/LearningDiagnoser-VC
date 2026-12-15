"""运行配置：默认值只写一处，代码里不再出现散落的魔法数。"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

ENV_PREFIX = "LD_"

# 两个 agent 回灌上一轮 Issue 时的展示上限：同一条契约只能写一处
MAX_ERRORS_IN_PROMPT = 20

# 传输重试的退避基数（秒）：第 n 次等待 base * 2**(n-1)
BACKOFF_BASE_SECONDS = 0.5


@dataclass(frozen=True)
class Settings:
    model: str = "deepseek-v3"
    max_concurrency: int = 6
    shard_timeout_s: float = 30.0
    semantic_retries: int = 2
    transport_attempts: int = 3

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        """从环境变量覆盖默认值；键名统一带 LD_ 前缀。"""
        source = os.environ if env is None else env
        return cls(
            model=source.get(f"{ENV_PREFIX}MODEL", cls.model),
            max_concurrency=int(source.get(f"{ENV_PREFIX}MAX_CONCURRENCY", cls.max_concurrency)),
            shard_timeout_s=float(source.get(f"{ENV_PREFIX}SHARD_TIMEOUT_S", cls.shard_timeout_s)),
            semantic_retries=int(source.get(f"{ENV_PREFIX}SEMANTIC_RETRIES", cls.semantic_retries)),
            transport_attempts=int(source.get(f"{ENV_PREFIX}TRANSPORT_ATTEMPTS", cls.transport_attempts)),
        )


settings = Settings.from_env()

# ===== 大模型 API =====
# 凭据只从环境变量读：仓库里不留密钥，缺了直接报错，绝不回退到写死的默认值
API_KEY_ENV = "DEEPSEEK_API_KEY"
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL_CHAT = os.environ.get("DEEPSEEK_MODEL_CHAT", "deepseek-chat")
DEEPSEEK_MODEL_CODER = os.environ.get("DEEPSEEK_MODEL_CODER", "deepseek-coder")


def api_key() -> str:
    """取 DeepSeek API Key；未配置就抛错——宁可启动失败，也不用仓库里的默认值。"""
    key = os.environ.get(API_KEY_ENV, "").strip()
    if not key:
        raise RuntimeError(f"未设置环境变量 {API_KEY_ENV}")
    return key
