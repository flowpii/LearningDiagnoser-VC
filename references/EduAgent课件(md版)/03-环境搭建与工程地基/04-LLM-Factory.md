---
title: 3.4 LLM Factory：统一的大模型工厂 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 04-LLM-Factory.html
---

# 3.4 LLM Factory：统一的大模型工厂[¶](#34-llm-factory "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解为什么要把「创建大模型」这件事封装成一个工厂，而不是到处 `init_chat_model`
- 实现 `LLMFactory`：按 Agent 类型路由模型、带缓存、统一配置
- 掌握 `get_llm`（普通模型）与 `get_structured_llm`（结构化输出）两个核心入口
- 理解一个真实坑：用自定义 httpx 客户端\*\*绕过系统代理\*\*
- 写完即测：离线部分实测，真正调用 DeepSeek 的部分标注清楚

> 📁 **本节要创建的文件**（目录骨架见 3.1.2）：
>
> | 文件路径 | 作用 | 进度 |
> | --- | --- | --- |
> | `backend/core/llm_factory.py` | 全项目统一的大模型工厂 | 🔨 本节创建 |

---

## 3.4.1 为什么需要 LLM Factory[¶](#341-llm-factory "Permanent link")

回顾 2.3，我们已经会用 `init_chat_model` 创建一个 DeepSeek 模型了。那为什么不在每个 Agent 里直接调用它，而要再封装一层「工厂」？因为直接调用会带来一堆重复和隐患：

- **配置重复**：每处都要写一遍 `model_provider="openai"`、`base_url`、`api_key`、`temperature`…… 改一个就要改一片。
- **无法复用实例**：同样的模型被反复创建，浪费资源。
- **难以统一管控**：想给所有模型加超时、关掉模型层重试、绕过代理，得改无数处。

LLM Factory 把这些\*\*收口到一处\*\*：所有 Agent 都通过 `get_llm("qa")` 这样的统一入口拿模型，工厂负责按 Agent 类型路由、缓存实例、统一配置。这也是项目的一条硬规矩——**禁止 Agent 代码里直接调用 `init_chat_model`，一律走工厂**。

它对外主要提供两个入口：

- **`get_llm(agent_type)`**：拿一个普通模型，用于自由文本对话。
- **`get_structured_llm(agent_type, 模型)`**：拿一个绑定了 Pydantic 结构的模型（回顾 2.3 的 `with_structured_output`），调用后直接返回结构化对象。

---

## 3.4.2 逐段理解[¶](#342 "Permanent link")

### ① 绕过系统代理的 httpx 客户端（一个真实的坑）[¶](#1-httpx "Permanent link")

这是项目踩过的一个坑：Windows 的系统代理、或环境变量 `HTTPS_PROXY`，会被 httpx 默认探测到（`trust_env=True`），导致请求被强行走代理、TLS 握手失败。DeepSeek 在国内可直连、不需要代理，所以我们创建\*\*关闭环境探测\*\*（`trust_env=False`）的 httpx 客户端，交给模型使用：

```
_HTTP_ASYNC_CLIENT = httpx.AsyncClient(
    trust_env=False,                              # 忽略系统代理/环境变量
    timeout=httpx.Timeout(120.0, connect=15.0),   # 总超时 120s，连接超时 15s
)
```

### ② Agent 类型 → 模型 路由表[¶](#2-agent "Permanent link")

用一张字典把「业务类型」映射到「具体模型」。这样将来想给某类业务换更强的模型，只改这张表即可：

```
_AGENT_MODEL_ROUTING = {
    "qa":              "deepseek-chat",
    "exam_subjective": "deepseek-chat",
    "exam_code":       "deepseek-chat",   # deepseek-coder 已并入 deepseek-chat
    "resume":          "deepseek-chat",
    "interview":       "deepseek-chat",
    "intent":          "deepseek-chat",
    "summarize":       "deepseek-chat",
}
```

> 当前所有业务都用 `deepseek-chat`（DeepSeek 已把 coder 能力合并进 chat）。但\*\*保留这张路由表的意义在于扩展性\*\*——哪天想让代码批改用更强的模型，只改这一行。

### ③ get\_llm：带缓存地获取模型[¶](#3-get_llm "Permanent link")

`get_llm` 是核心入口。它做三件事：校验 `agent_type` 合法 → 按 `模型_温度_是否流式` 组合成缓存键 → 缓存里有就直接返回、没有才新建。**相同参数的模型只会被创建一次**。

### ④ get\_structured\_llm：结构化输出[¶](#4-get_structured_llm "Permanent link")

它在 `get_llm` 基础上，调用 2.3 学的 `with_structured_output(模型, method="function_calling")`，返回一个绑定了 Pydantic 结构的模型，调用后直接返回结构化对象。

---

## 3.4.3 完整代码：`backend/core/llm_factory.py`[¶](#343-backendcorellm_factorypy "Permanent link")

```
# backend/core/llm_factory.py
# LLM Factory：统一封装大模型调用，按 Agent 类型路由。
# 规矩：所有 Agent 必须通过此模块获取模型，禁止直接调用 init_chat_model。

from typing import Type, Any                          # 类型注解用：Type 表示「某个类本身」，Any 表示任意类型
from pydantic import BaseModel                        # 结构化输出的 Schema 都是它的子类
import httpx                                          # HTTP 客户端库（用来自定义网络行为）
from langchain.chat_models import init_chat_model     # 2.3 学的：创建聊天模型（1.x 写法）
from langchain_core.language_models import BaseChatModel  # 聊天模型的基类（类型注解用）
from langchain_core.runnables import Runnable         # 「可运行对象」基类，结构化模型属于它

from backend.config import get_settings               # 读配置（API Key、base_url 等）
from backend.core.logger import get_logger            # 结构化日志

logger = get_logger(__name__)                         # 本模块的日志器，name 用当前模块名

# ── 自定义 httpx 客户端：绕过系统代理 ───────────────────────────
# 背景：Windows 系统代理或 HTTPS_PROXY 环境变量会被 httpx 默认探测到，
#       导致 DeepSeek 请求经代理后 TLS 握手失败。DeepSeek 国内可直连，无需代理。
# trust_env=False 表示：完全忽略系统代理和相关环境变量。
_HTTP_ASYNC_CLIENT = httpx.AsyncClient(               # 异步客户端（给 ainvoke/astream 用）
    trust_env=False,
    timeout=httpx.Timeout(120.0, connect=15.0),       # 总超时 120 秒，建立连接超时 15 秒
)
_HTTP_SYNC_CLIENT = httpx.Client(                     # 同步客户端（给 invoke 用）
    trust_env=False,
    timeout=httpx.Timeout(120.0, connect=15.0),
)

# ── Agent 类型 → 模型标识符 的路由表 ────────────────────────────
# 想给某类业务换模型，只改这里一行即可。
_AGENT_MODEL_ROUTING: dict[str, str] = {
    "qa":               "deepseek-chat",   # 智能问答
    "exam_subjective":  "deepseek-chat",   # 试卷-简答题批改
    "exam_code":        "deepseek-chat",   # 试卷-代码题批改（coder 已并入 chat）
    "resume":           "deepseek-chat",   # 简历审查
    "interview":        "deepseek-chat",   # 模拟面试
    "intent":           "deepseek-chat",   # 意图识别
    "summarize":        "deepseek-chat",   # 对话摘要压缩
}

# 模型标识符 → DeepSeek API 实际接受的 model 名称
_MODEL_ID_MAP: dict[str, str] = {
    "deepseek-chat": "deepseek-chat",
}


class LLMFactory:
    """大模型工厂（统一获取模型的唯一入口）。
    用 @classmethod 定义方法，意味着不用创建对象、直接用 LLMFactory.get_llm(...) 调用。

    用法：
        llm = LLMFactory.get_llm("qa")                              # 普通模型
        structured = LLMFactory.get_structured_llm("resume", 某Schema)  # 结构化输出模型
        response = await llm.ainvoke(messages)
    """

    _instances: dict[str, BaseChatModel] = {}   # 类变量：模型实例缓存（缓存键 → 模型），全类共享

    @classmethod
    def _get_settings(cls):
        """内部小工具：取配置对象。"""
        return get_settings()

    @classmethod
    def _build_model_kwargs(cls, model_key: str) -> dict[str, Any]:
        """内部方法：组装 init_chat_model 需要的所有参数（DeepSeek 走 OpenAI 兼容接口）。"""
        settings = cls._get_settings()             # 取配置
        model_id = _MODEL_ID_MAP[model_key]        # 把模型标识符转成 API 实际的 model 名

        return {
            "model": model_id,                     # 模型名，如 "deepseek-chat"
            "model_provider": "openai",            # 强制走 langchain-openai（DeepSeek 兼容 OpenAI 接口）
            "temperature": 0,                      # 默认 0：评分/批改要稳定输出
            "api_key": settings.deepseek_api_key,  # 来自 .env.local
            "base_url": settings.deepseek_base_url,# DeepSeek 接口地址
            "max_retries": 0,                      # 模型层不重试；重试统一由 retry.py（3.5）管
            "http_async_client": _HTTP_ASYNC_CLIENT,  # 用上面绕过代理的异步客户端
            "http_client": _HTTP_SYNC_CLIENT,         # 同步客户端
        }

    @classmethod
    def get_llm(
        cls,
        agent_type: str,             # Agent 类型，必须在路由表里
        temperature: float = 0,      # 温度：对话类可传 0.3~0.7，评分类保持 0
        streaming: bool = False,     # 是否流式输出（问答/面试对话用）
    ) -> BaseChatModel:
        """按 Agent 类型获取模型实例（带缓存）。
        相同 (模型, 温度, 是否流式) 的组合只会创建一次，之后复用。"""
        if agent_type not in _AGENT_MODEL_ROUTING:        # 校验：不认识的类型直接报错（早暴露问题）
            raise ValueError(
                f"未知 agent_type: '{agent_type}'，"
                f"可用类型：{list(_AGENT_MODEL_ROUTING.keys())}"
            )

        model_key = _AGENT_MODEL_ROUTING[agent_type]      # 查路由表，拿到模型标识符

        # 用「模型_温度_是否流式」拼一个缓存键：不同组合各缓存一份
        cache_key = f"{model_key}_{temperature}_{streaming}"
        if cache_key not in cls._instances:               # 缓存里没有才新建
            kwargs = cls._build_model_kwargs(model_key)   # 组装基础参数
            kwargs["temperature"] = temperature           # 覆盖温度
            kwargs["streaming"] = streaming               # 设置是否流式

            llm = init_chat_model(**kwargs)               # 真正创建模型（** 表示把字典展开成关键字参数）
            cls._instances[cache_key] = llm               # 存进缓存

            logger.info(                                  # 记一条结构化日志，便于观察
                "llm_factory.model_initialized",
                agent_type=agent_type, model_key=model_key,
                temperature=temperature, streaming=streaming,
            )

        return cls._instances[cache_key]                  # 返回缓存中的实例

    @classmethod
    def get_structured_llm(
        cls,
        agent_type: str,
        output_schema: Type[BaseModel],   # 期望的输出结构（一个 Pydantic 模型类）
        temperature: float = 0,
    ) -> Runnable:
        """获取「绑定了结构化输出 Schema」的模型。
        调用它的 ainvoke 后，直接返回一个 output_schema 类型的对象（不是文本）。"""
        llm = cls.get_llm(agent_type, temperature=temperature)             # 先拿普通模型
        # 绑定 Pydantic 结构；method="function_calling" 是 DeepSeek 必须的（回顾 2.3）
        return llm.with_structured_output(output_schema, method="function_calling")

    @classmethod
    def clear_cache(cls) -> None:
        """清空模型实例缓存（测试时用）。"""
        cls._instances.clear()
        logger.info("llm_factory.cache_cleared")


# ── 模块级便捷函数（Agent 代码里的推荐写法）────────────────────────
# 比写 LLMFactory.get_llm(...) 更简洁，直接 from llm_factory import get_llm 即可。

def get_llm(agent_type: str, temperature: float = 0, streaming: bool = False) -> BaseChatModel:
    """LLMFactory.get_llm 的便捷入口。"""
    return LLMFactory.get_llm(agent_type, temperature=temperature, streaming=streaming)


def get_structured_llm(agent_type: str, output_schema: Type[BaseModel]) -> Runnable:
    """LLMFactory.get_structured_llm 的便捷入口。"""
    return LLMFactory.get_structured_llm(agent_type, output_schema)
```

---

## 3.4.4 ✅ 测试 llm\_factory（离线部分，无需 Key）[¶](#344-llm_factory-key "Permanent link")

\*\*创建模型实例、缓存、路由校验、结构化绑定\*\*这些都不需要联网，可以直接测。在项目根目录新建 `test_llm_factory.py`：

```
# test_llm_factory.py（项目根目录）
from pydantic import BaseModel, Field
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable
from backend.core.llm_factory import LLMFactory

# ① 按类型拿到模型实例
llm = LLMFactory.get_llm("qa")
print("① 是 BaseChatModel:", isinstance(llm, BaseChatModel), "|", type(llm).__name__)

# ② 相同参数有缓存，返回同一实例
print("② 缓存命中(同一实例):", LLMFactory.get_llm("qa") is llm)

# ③ 未知 agent_type 会报错
try:
    LLMFactory.get_llm("not_exist")
except ValueError as e:
    print("③ 未知类型报错:", str(e)[:38], "...")

# ④ 结构化输出：绑定 Pydantic，返回 Runnable
class Demo(BaseModel):
    name: str = Field(description="姓名")
print("④ 结构化模型是 Runnable:", isinstance(LLMFactory.get_structured_llm("resume", Demo), Runnable))

# ⑤ 清空缓存
LLMFactory.clear_cache()
print("⑤ clear_cache 后缓存为空:", len(LLMFactory._instances) == 0)
```

运行 `python test_llm_factory.py`，实际输出（日志行省略）：

```
① 是 BaseChatModel: True | ChatOpenAI
② 缓存命中(同一实例): True
③ 未知类型报错: 未知 agent_type: 'not_exist'，可用类型：['qa', ...
④ 结构化模型是 Runnable: True
⑤ clear_cache 后缓存为空: True
```

说明：`get_llm` 内部用的是 `init_chat_model`，它创建的是一个 `ChatOpenAI` 实例（我们从不直接 `ChatOpenAI(...)`，而是通过工厂，符合规范）。这些都在\*\*不联网\*\*的情况下验证了工厂的路由、缓存、校验、结构化绑定逻辑。

## 3.4.5 ✅ 测试 llm\_factory（联网部分，需 DeepSeek Key）[¶](#345-llm_factory-deepseek-key "Permanent link")

真正向 DeepSeek 发请求需要你在 `.env.local` 里配好真实的 `DEEPSEEK_API_KEY`。测试代码如下：

```
# test_llm_call.py（项目根目录，需要真实 DEEPSEEK_API_KEY）
import asyncio
from langchain_core.messages import HumanMessage
from backend.core.llm_factory import get_llm

async def main():
    llm = get_llm("qa")                                   # 通过工厂拿模型
    resp = await llm.ainvoke([HumanMessage(content="用一句话介绍 Python")])
    print("DeepSeek 回复:", resp.text)                     # .text 取文本（回顾 2.3）

asyncio.run(main())
```

运行 `python test_llm_call.py`，预期输出（大致如下）：

```
DeepSeek 回复: Python 是一种简洁易读、应用广泛的高级编程语言。
```

> ⚠️ 这个测试需要\*\*真实 API Key + 能访问 `api.deepseek.com`\*\* 才能跑出结果。如果报认证错误，检查 `.env.local` 的 `DEEPSEEK_API_KEY`；如果报网络/超时，确认网络可直连 DeepSeek。**工厂的逻辑本身（路由/缓存/绑定）已在上一节离线验证过，这里只是验证「真能调通模型」。**

---

## 章节总结[¶](#_2 "Permanent link")

本节我们实现了全项目调用大模型的统一工厂 `LLMFactory`：

- **为什么要它**：把模型配置收口到一处、复用实例、统一管控；规定 Agent 一律走工厂，禁止直接 `init_chat_model`。
- **两个核心入口**：`get_llm(agent_type)` 拿普通模型、`get_structured_llm(agent_type, 模型)` 拿结构化输出模型（绑定 Pydantic，`method="function_calling"`）。
- **关键设计**：Agent→模型路由表（易扩展）、按「模型\_温度\_流式」缓存实例、`trust_env=False` 的 httpx 客户端绕过系统代理、`max_retries=0` 把重试交给 3.5。
- **测试**：离线实测了路由/缓存/校验/结构化绑定；联网调用给出测试代码并标注需 Key。

下一节 `3.5 三层兜底与重试机制`，我们实现 `retry.py`——当大模型超时、网络抖动时自动重试，重试失败再逐级降级，让系统「不会一出错就崩」。同时会把本节 `max_retries=0` 的那部分重试逻辑接管过来。
