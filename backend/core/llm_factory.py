# backend/core/llm_factory.py
# LLM Factory：统一封装大模型调用，按 Agent 类型路由。
# 规矩：所有 Agent 必须通过此模块获取模型，禁止直接调用 init_chat_model。

from typing import Any, Type

import httpx
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable
from pydantic import BaseModel

from backend.config import get_settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

# ── 自定义 httpx 客户端：绕过系统代理 ───────────────────────────
# Windows 系统代理或 HTTPS_PROXY 环境变量会导致请求经代理后 TLS 握手失败；
# DeepSeek 国内可直连，trust_env=False 完全忽略系统代理与环境变量。
_HTTP_ASYNC_CLIENT = httpx.AsyncClient(
    trust_env=False,
    timeout=httpx.Timeout(120.0, connect=15.0),
)
_HTTP_SYNC_CLIENT = httpx.Client(
    trust_env=False,
    timeout=httpx.Timeout(120.0, connect=15.0),
)

# ── Agent 类型 → 模型标识符 的路由表（学诊版）──────────────────
_AGENT_MODEL_ROUTING: dict[str, str] = {
    "architect": "deepseek-chat",       # 拆靶图
    "material_smith": "deepseek-chat",  # 产材料
    "critic": "deepseek-chat",          # 六维语义评审
    "intent": "deepseek-chat",          # 意图识别
    "summarize": "deepseek-chat",       # 对话摘要压缩（记忆管理）
    "intake": "deepseek-chat",          # 学情采集（Intake）
    "diagnostician": "deepseek-chat",   # 学况诊断（Diagnostician）
    "examiner": "deepseek-chat",       # 验证出题与评分（Examiner）
    "replanner": "deepseek-chat",      # 复诊失败归类（Replanner）
    "scout": "deepseek-chat",           # 材料待学知识抽取（Scout）
}

# 模型标识符 → DeepSeek API 实际接受的 model 名称
_MODEL_ID_MAP: dict[str, str] = {
    "deepseek-chat": "deepseek-chat",
}

# ── 本地确定性引擎开关 ─────────────────────────────────────────
# 当未配置可用的大模型 Key（或显式设置 LLM_MODE=local）时，Agents 走本地
# 确定性算法：仍按《学习观》五步循环完整执行描述→评估→制定→继承→验证，
# 只是不访问外部模型。显式传入 llm 的测试/调用方永远优先使用传入的 llm。
_LOCAL_MODE_VALUES = {"local", "offline", "mock", "deterministic"}
_REMOTE_MODE_VALUES = {"llm", "remote", "online", "api"}
_PLACEHOLDER_KEY_MARKERS = (
    "placeholder",
    "your-api-key",
    "your_api_key",
    "your-key",
    "changeme",
    "change-me",
    "not-used",
    "dummy",
    "sk-local",
    "sk-test",
    "test-key",
)


def is_local_llm_mode(settings: Any = None) -> bool:
    """判断当前是否应启用本地确定性引擎（不调用外部大模型）。"""
    cfg = settings or get_settings()
    mode = str(getattr(cfg, "llm_mode", "auto") or "auto").strip().lower()
    if mode in _LOCAL_MODE_VALUES:
        return True
    if mode in _REMOTE_MODE_VALUES:
        return False
    key = str(getattr(cfg, "deepseek_api_key", "") or "").strip().lower()
    if not key:
        return True
    return any(marker in key for marker in _PLACEHOLDER_KEY_MARKERS)


class LLMFactory:
    """大模型工厂：全项目获取模型的唯一入口。

    用法：
        llm = LLMFactory.get_llm("architect")                     # 普通模型
        structured = LLMFactory.get_structured_llm("critic", 某Schema)  # 结构化输出模型
    """

    _instances: dict[str, BaseChatModel] = {}

    @classmethod
    def _get_settings(cls):
        return get_settings()

    @classmethod
    def _build_model_kwargs(cls, model_key: str) -> dict[str, Any]:
        """组装 init_chat_model 需要的参数（DeepSeek 走 OpenAI 兼容接口）。"""
        settings = cls._get_settings()
        model_id = _MODEL_ID_MAP[model_key]
        return {
            "model": model_id,
            "model_provider": "openai",
            "temperature": 0,
            "api_key": settings.deepseek_api_key,
            "base_url": settings.deepseek_base_url,
            "max_retries": 0,  # 模型层不重试；重试统一由 retry.py 管
            "http_async_client": _HTTP_ASYNC_CLIENT,
            "http_client": _HTTP_SYNC_CLIENT,
        }

    @classmethod
    def get_llm(
        cls,
        agent_type: str,
        temperature: float = 0,
        streaming: bool = False,
    ) -> BaseChatModel:
        """按 Agent 类型获取模型实例（带缓存）。相同 (模型, 温度, 流式) 只创建一次。"""
        if agent_type not in _AGENT_MODEL_ROUTING:
            raise ValueError(
                f"未知 agent_type: '{agent_type}'，"
                f"可用类型：{list(_AGENT_MODEL_ROUTING.keys())}"
            )

        model_key = _AGENT_MODEL_ROUTING[agent_type]
        cache_key = f"{model_key}_{temperature}_{streaming}"
        if cache_key not in cls._instances:
            kwargs = cls._build_model_kwargs(model_key)
            kwargs["temperature"] = temperature
            kwargs["streaming"] = streaming
            llm = init_chat_model(**kwargs)
            cls._instances[cache_key] = llm
            logger.info(
                "llm_factory.model_initialized",
                agent_type=agent_type,
                model_key=model_key,
                temperature=temperature,
                streaming=streaming,
            )
        return cls._instances[cache_key]

    @classmethod
    def get_structured_llm(
        cls,
        agent_type: str,
        output_schema: Type[BaseModel],
        temperature: float = 0,
    ) -> Runnable:
        """获取绑定了结构化输出 Schema 的模型（DeepSeek 必须 method=function_calling）。"""
        llm = cls.get_llm(agent_type, temperature=temperature)
        return llm.with_structured_output(output_schema, method="function_calling")

    @classmethod
    def clear_cache(cls) -> None:
        """清空模型实例缓存（测试时用）。"""
        cls._instances.clear()
        logger.info("llm_factory.cache_cleared")


# ── 模块级便捷函数（Agent 代码里的推荐写法）─────────────────────

def get_llm(agent_type: str, temperature: float = 0, streaming: bool = False) -> BaseChatModel:
    """LLMFactory.get_llm 的便捷入口。"""
    return LLMFactory.get_llm(agent_type, temperature=temperature, streaming=streaming)


def get_structured_llm(agent_type: str, output_schema: Type[BaseModel]) -> Runnable:
    """LLMFactory.get_structured_llm 的便捷入口。"""
    return LLMFactory.get_structured_llm(agent_type, output_schema)
