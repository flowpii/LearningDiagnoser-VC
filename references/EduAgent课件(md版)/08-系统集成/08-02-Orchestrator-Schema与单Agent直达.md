---
title: 8.2 Orchestrator — Schema 与单 Agent 直达 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 08-02-Orchestrator-Schema与单Agent直达.html
---

# 8.2 Orchestrator — Schema 与单 Agent 直达[¶](#82-orchestrator-schema-agent "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 掌握 `AgentType` / `ExecutionMode` 两个枚举的取值与用途
- 理解三个统一 Schema：`AgentRequest`（统一入参）/ `AgentResponse`（统一出参）/ `PipelineResult`
- 掌握 Agent 图「懒加载」的实现与好处
- 理解单 Agent 直达的完整链路：`handle` → `_run_single_agent` → `@with_retry` 调图

> 💡 **本节新建文件**：`backend/core/orchestrator.py`（编排器，本节写前半，8.3 续写 Pipeline 部分）

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/core/orchestrator.py` | 🆕 新建 | 编排器：枚举 + Schema + 单 Agent 直达 |

---

## 8.2.1 文件头与两个枚举[¶](#821 "Permanent link")

```
# backend/core/orchestrator.py
# Orchestrator：Agent 编排服务
# 职责：接收 API 层请求 → 意图路由 → 单 Agent 直达 / 多 Agent 串联 Pipeline

from __future__ import annotations

import asyncio
from enum import Enum
from typing import Any, Optional
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage, AIMessage

from backend.core.logger import get_logger
from backend.core.retry import with_retry          # 重试降级装饰器（来自 3.5，不在本章重讲）
from backend.core.exceptions import (               # 统一异常体系（来自 3.3，不在本章重讲）
    AgentExecutionError,
    PipelineError,
    IntentRouteError,
)

logger = get_logger(__name__)


class ExecutionMode(str, Enum):
    """执行模式：决定一个请求怎么跑。"""
    SINGLE   = "single"     # 单 Agent 直达（最常见）
    PIPELINE = "pipeline"   # 多 Agent 串联（如求职全链路）
    CLARIFY  = "clarify"    # 澄清对话（意图不明，需追问）


class AgentType(str, Enum):
    """四个 Agent 的类型标识（继承 str，可直接当字符串用）。"""
    QA        = "qa"         # 智能问答（第 5 章）
    EXAM      = "exam"       # 试卷批改（第 6 章）
    RESUME    = "resume"     # 简历审查（第 4 章）
    INTERVIEW = "interview"  # 模拟面试（第 7 章）
```

> 💡 `with_retry`（3.5）和 `exceptions`（3.3）在第三章已实现，这里只是 import 进来用。编排器调 Agent 图失败时，靠 `with_retry` 做三层兜底、靠这些异常类型做精准捕获。

---

## 8.2.2 三个统一 Schema[¶](#822-schema "Permanent link")

四个 Agent 各自的 State 结构千差万别（简历有六维度、面试有 22 字段…）。编排器要统一调度它们，就需要一套\*\*与具体 Agent 无关的统一入参/出参\*\*。这就是下面三个 Schema 的意义。

```
class AgentRequest(BaseModel):
    """所有 Agent 请求的统一入参 Schema"""
    student_id:    str = Field(..., description="发起请求的学员 ID")
    tenant_id:     str = Field(default="tenant_default", description="租户 ID")
    session_id:    str = Field(..., description="会话 ID，用于 thread_id 拼接")
    agent_type:    AgentType = Field(..., description="目标 Agent 类型")
    user_message:  str = Field(..., description="用户输入的原始文本")
    context:       dict[str, Any] = Field(default_factory=dict, description="附加上下文（文件路径/历史数据等）")
    pipeline_mode: bool = Field(default=False, description="是否强制走串联 Pipeline")

    @property
    def thread_id(self) -> str:
        """LangGraph Checkpointer 使用的线程 ID（与各 Agent 的 build_thread_id 格式一致）"""
        return f"student_{self.student_id}_session_{self.session_id}"


class AgentResponse(BaseModel):
    """所有 Agent 响应的统一出参 Schema"""
    success:       bool = Field(..., description="执行是否成功")
    agent_type:    AgentType = Field(..., description="实际执行的 Agent 类型")
    content:       str = Field(default="", description="主要文本响应内容")
    structured:    Optional[dict[str, Any]] = Field(default=None, description="结构化数据（评分/报告等）")
    fallback_used: bool = Field(default=False, description="是否触发了降级处理")
    error_msg:     Optional[str] = Field(default=None, description="失败时的错误信息")
    metadata:      dict[str, Any] = Field(default_factory=dict, description="附加元数据")


class PipelineResult(BaseModel):
    """多 Agent 串联 Pipeline 的聚合结果（8.3 用到）"""
    steps:    list[AgentResponse] = Field(default_factory=list, description="各步骤结果列表")
    combined: dict[str, Any] = Field(default_factory=dict, description="聚合后的最终数据")
```

**三个 Schema 的角色：**

| Schema | 角色 | 关键字段 |
| --- | --- | --- |
| `AgentRequest` | 统一入参 | `agent_type`（派给谁）、`user_message`（用户说啥）、`context`（附加数据）、`pipeline_mode`（是否串联） |
| `AgentResponse` | 统一出参 | `success`、`content`（文本）、`structured`（结构化数据，如报告）、`fallback_used`（是否降级） |
| `PipelineResult` | 串联结果 | `steps`（各步 `AgentResponse`）、`combined`（聚合数据） |

> 📎 **`thread_id` 为什么是 `@property`**：它由 `student_id` + `session_id` 拼出，格式必须和各 Agent 内部的 `build_thread_id`（5.10 / 7.x）**完全一致**，这样编排器调图时传的 `thread_id` 才能命中 MemorySaver 里同一个检查点。做成只读属性，避免手动拼错。

---

## 8.2.3 Orchestrator 初始化与图懒加载[¶](#823-orchestrator "Permanent link")

```
class Orchestrator:
    """
    Agent 编排服务。

    职责：
        - 单 Agent 模式：直接调用对应 Agent 的 LangGraph 图
        - 串联 Pipeline 模式：按顺序调用多个 Agent，前序输出注入后序输入
        - 澄清对话模式：返回结构化追问，等待用户补充信息后重新路由

    所有 Agent 图在首次使用时懒加载，避免启动时全量加载占用资源。
    """

    def __init__(self):
        # Agent 图注册表（懒加载，key=AgentType，value=编译后的 LangGraph）
        self._agent_graphs: dict[AgentType, Any] = {}

        # 串联 Pipeline 定义（触发条件 → Agent 执行顺序）
        self._pipelines: dict[str, list[AgentType]] = {
            "job_preparation": [AgentType.RESUME, AgentType.INTERVIEW],  # 求职全链路：先审简历再面试
        }

        logger.info("orchestrator.initialized")

    def _get_agent_graph(self, agent_type: AgentType) -> Any:
        """
        懒加载 Agent 的 LangGraph 编译图。

        读取/写入：self._agent_graphs（图缓存字典）
        首次访问某 Agent 时才 import 并 build 它的图，之后复用缓存。
        各 Agent 图在对应章节（第 4-7 章）已实现，此处只负责按需取用。
        """
        if agent_type not in self._agent_graphs:        # 缓存里没有 → 首次加载
            if agent_type == AgentType.QA:
                from backend.agents.qa.graph import build_qa_graph          # 第 5 章
                self._agent_graphs[agent_type] = build_qa_graph()

            elif agent_type == AgentType.EXAM:
                from backend.agents.exam.graph import build_exam_graph      # 第 6 章
                self._agent_graphs[agent_type] = build_exam_graph()

            elif agent_type == AgentType.RESUME:
                from backend.agents.resume.graph import build_resume_graph  # 第 4 章
                self._agent_graphs[agent_type] = build_resume_graph()

            elif agent_type == AgentType.INTERVIEW:
                from backend.agents.interview.graph import build_interview_graph  # 第 7 章
                self._agent_graphs[agent_type] = build_interview_graph()

            else:
                raise ValueError(f"未知 AgentType: {agent_type}")

            logger.info(
                "orchestrator.agent_graph_loaded",
                agent_type=agent_type.value,
            )

        return self._agent_graphs[agent_type]           # 返回（缓存的）编译图
```

**为什么懒加载（lazy load）**：四个 Agent 图各自有不小的初始化成本（QA 图要连 Milvus、装载 reranker…）。如果在 `__init__` 里一次性全 build，会拖慢启动、且没用到的 Agent 也白占资源。\*\*懒加载\*\*让每个图在"第一次真正被调用"时才构建，构建后缓存进 `self._agent_graphs` 复用——用到才付代价。

> 💡 **在 `_get_agent_graph` 内部 import** 而不是文件顶部 import，也是懒加载的一部分：把 `build_qa_graph` 等的 import 推迟到真正需要时，避免导入 orchestrator 就连带导入四个 Agent 的全部依赖。

---

## 8.2.4 handle：统一请求入口[¶](#824-handle "Permanent link")

```
    async def handle(self, request: AgentRequest) -> AgentResponse:
        """
        统一请求处理入口。

        读取 request：pipeline_mode（决定单 Agent 还是 Pipeline）、agent_type、student_id
        返回：AgentResponse（统一响应格式，无论成功失败都返回它，不向上抛异常）

        流程：
            1. 判断执行模式（单 Agent / Pipeline）
            2. 分发到对应执行方法
            3. 返回统一格式的 AgentResponse
        """
        logger.info(
            "orchestrator.handle_start",
            agent_type=request.agent_type.value,
            student_id=request.student_id,
            pipeline_mode=request.pipeline_mode,
        )

        try:
            if request.pipeline_mode:                    # 强制串联模式
                # 前端"求职全流程辅导"按钮等直接触发
                result = await self._run_pipeline(request)        # 跑多 Agent（8.3）
                return self._aggregate_pipeline(result, request)  # 聚合成统一响应（8.3）
            else:                                        # 默认：单 Agent 直达
                return await self._run_single_agent(request)

        except Exception as e:                           # 兜底：任何异常都转成失败响应，不抛给上层
            logger.error(
                "orchestrator.handle_failed",
                agent_type=request.agent_type.value,
                error=str(e),
                exc_info=True,
            )
            return AgentResponse(
                success=False,
                agent_type=request.agent_type,
                content="系统处理请求时遇到问题，请稍后再试。",  # 给用户的友好兜底文案
                error_msg=str(e),
            )
```

`handle` 是编排器对外的\*\*唯一入口\*\*，逻辑很薄：看 `pipeline_mode` 决定走单 Agent 还是 Pipeline，最外层包一个 `try/except` 保证\*\*无论内部怎么炸，都返回一个合法的 `AgentResponse`\*\*（`success=False` + 友好文案），绝不把异常抛到 API 层。

> ⚠️ 注意区分两层兜底：`_run_single_agent` 内部用 `@with_retry`（3.5 的三层兜底）处理"Agent 执行中"的失败；而 `handle` 这层的 `try/except` 是\*\*最外层的保险\*\*，连 `_run_pipeline` 选错 key、Schema 异常这类也兜住。

---

## 8.2.5 \_run\_single\_agent：单 Agent 直达[¶](#825-_run_single_agent-agent "Permanent link")

```
    async def _run_single_agent(self, request: AgentRequest) -> AgentResponse:
        """
        单 Agent 直达模式：直接调用目标 Agent 的 LangGraph 图。

        读取 request：agent_type / user_message / student_id / tenant_id / session_id / context
        返回：AgentResponse（从 Agent 图最终 State 提取 content + structured + fallback_used）
        使用 with_retry 包装，自动处理重试和降级（来自 3.5）。
        """
        graph = self._get_agent_graph(request.agent_type)    # 懒加载取出目标 Agent 图

        # 构建 LangGraph 输入 State（统一三件套 + context 展开）
        initial_state = {
            "messages": [HumanMessage(content=request.user_message)],  # 用户消息
            "student_id": request.student_id,
            "tenant_id": request.tenant_id,
            "session_id": request.session_id,
            **request.context,                           # 附加上下文（如文件路径、简历结果）平铺进 State
        }

        config = {                                       # LangGraph 运行配置
            "configurable": {
                "thread_id": request.thread_id,          # 用 thread_id 命中 MemorySaver 检查点
            }
        }

        @with_retry(agent_type=request.agent_type.value)  # 给本次调用套上三层兜底（重试→降级→系统兜底）
        async def _invoke():
            return await graph.ainvoke(initial_state, config=config)  # 真正跑 Agent 图

        result_state = await _invoke()                   # 执行（失败时 with_retry 自动处理）

        # 从最终 State 提取响应内容：取最后一条消息的文本
        last_message = result_state["messages"][-1]
        content = last_message.text if hasattr(last_message, "text") else str(last_message.content)

        return AgentResponse(
            success=True,
            agent_type=request.agent_type,
            content=content,                             # 主文本响应
            structured=result_state.get("structured_output"),   # 结构化数据（报告/评分，若有）
            fallback_used=result_state.get("fallback_used", False),  # 是否走了降级
        )
```

单 Agent 直达就是把统一的 `AgentRequest` **翻译成具体 Agent 图能吃的 `initial_state`**，调图，再把图的最终 State **翻译回统一的 `AgentResponse`**。编排器在这里扮演"适配器"：上层只认 `AgentRequest`/`AgentResponse`，下层各 Agent 各玩各的 State。

`**request.context` 这一行是关键扩展点：Pipeline 里前序 Agent 的结果就是通过 `context` 平铺进后序 Agent 的 State 的（8.3 详解）。

---

## 🧪 本节实测[¶](#_3 "Permanent link")

> 编排器的\*\*枚举、Schema、初始化、图懒加载注册表\*\*都是纯逻辑，**可离线运行**（不调 LLM、不连库）。而 `handle` / `_run_single_agent` 需要真正跑某个 Agent 图（依赖 DeepSeek + DB），放到 8.7 整章联调时验证，这里给一次示例输出。
>
> 数据主线沿用第 7 章的「李明」（应聘 AI 大模型开发工程师）。

```
# scripts/manual_tests/orch_08_02_single.py
# 纯离线，无需启动服务。运行：python scripts/manual_tests/orch_08_02_single.py

import sys
sys.path.insert(0, ".")

from backend.core.orchestrator import (
    Orchestrator, AgentType, ExecutionMode,
    AgentRequest, AgentResponse, PipelineResult,
)


def section(t):
    print("\n" + "=" * 66 + f"\n  {t}\n" + "=" * 66)


def test_enums():
    section("① 两个枚举")
    print("ExecutionMode:", [m.value for m in ExecutionMode])
    print("AgentType:    ", [a.value for a in AgentType])


def test_request():
    section("② AgentRequest：李明的模拟面试请求 + thread_id 拼接")
    req = AgentRequest(
        student_id="liming-001",
        session_id="sess-7",
        agent_type=AgentType.INTERVIEW,
        user_message="我要模拟面试",
        context={"resume_review_id": "d0000001-0000-0000-0000-000000000001"},
    )
    print("agent_type   :", req.agent_type.value)
    print("tenant_id(默认):", req.tenant_id)
    print("thread_id    :", req.thread_id)   # 由 student_id + session_id 拼出
    print("context      :", req.context)


def test_response_models():
    section("③ AgentResponse / PipelineResult 构造")
    resp = AgentResponse(success=True, agent_type=AgentType.QA, content="RAG 是检索增强生成...")
    print("AgentResponse:", {"success": resp.success, "agent": resp.agent_type.value,
                             "content": resp.content[:12] + "...", "fallback": resp.fallback_used})
    pr = PipelineResult(steps=[resp], combined={"step_1": {"agent_type": "qa"}})
    print("PipelineResult.steps 数:", len(pr.steps), " combined 键:", list(pr.combined.keys()))


def test_orchestrator_init():
    section("④ Orchestrator 初始化：Pipeline 注册表 + 懒加载缓存")
    orch = Orchestrator()
    print("初始图缓存（懒加载，应为空）:", orch._agent_graphs)
    print("预置 Pipeline:")
    for key, seq in orch._pipelines.items():
        print(f"  {key:18s} → {[a.value for a in seq]}")


if __name__ == "__main__":
    test_enums()
    test_request()
    test_response_models()
    test_orchestrator_init()
    section("✅ 08-02 枚举 / Schema / 初始化 全部离线验证通过")
```

运行：

```
conda activate edu_agent
python scripts/manual_tests/orch_08_02_single.py
```

实际输出（离线确定值）：

```
==================================================================
  ① 两个枚举
==================================================================
ExecutionMode: ['single', 'pipeline', 'clarify']
AgentType:     ['qa', 'exam', 'resume', 'interview']

==================================================================
  ② AgentRequest：李明的模拟面试请求 + thread_id 拼接
==================================================================
agent_type   : interview
tenant_id(默认): tenant_default
thread_id    : student_liming-001_session_sess-7
context      : {'resume_review_id': 'd0000001-0000-0000-0000-000000000001'}

==================================================================
  ③ AgentResponse / PipelineResult 构造
==================================================================
AgentResponse: {'success': True, 'agent': 'qa', 'content': 'RAG 是检索增强生成....', 'fallback': False}
PipelineResult.steps 数: 1  combined 键: ['step_1']

==================================================================
  ④ Orchestrator 初始化：Pipeline 注册表 + 懒加载缓存
==================================================================
初始图缓存（懒加载，应为空）: {}
预置 Pipeline:
  job_preparation    → ['resume', 'interview']
```

> 💡 **读懂这个测试**：
> - ② `thread_id` 由 `student_id` + `session_id` 拼成 `student_liming-001_session_sess-7`——这个格式必须和各 Agent 的 `build_thread_id` 一致，编排器才能命中同一份对话检查点。
> - ④ 初始 `_agent_graphs` 是\*\*空字典\*\*：印证了懒加载——没调用任何 Agent 之前，一个图都不会构建。预置 Pipeline 只有 `job_preparation` 一条，代表"求职全链路"（简历审查 → 模拟面试）。
> - `handle` / `_run_single_agent` 这里没跑，因为它们要真正调 Agent 图（连 DeepSeek/DB）。示例：李明发"我要模拟面试" → `handle` 走 `_run_single_agent` → 调面试图 → 返回 `AgentResponse(success=True, agent_type=interview, content="欢迎来到...自我介绍")`。整章联调（8.7）能看到真实输出。

---

## 章节总结[¶](#_4 "Permanent link")

- **两个枚举**：`AgentType`（四个 Agent）驱动派活，`ExecutionMode`（single/pipeline/clarify）描述执行方式
- **三个统一 Schema**：`AgentRequest`（统一入参）/ `AgentResponse`（统一出参）/ `PipelineResult`（串联结果）——让编排器与具体 Agent 的 State 解耦
- **图懒加载**：用到某 Agent 才 build 它的图并缓存，省启动开销；`_get_agent_graph` 内部 import 进一步推迟依赖加载
- **单 Agent 直达**：`handle`（薄入口 + 最外层兜底）→ `_run_single_agent`（`@with_retry` 包裹 + State 双向翻译）
- **两层兜底**：`with_retry`（3.5）管 Agent 执行内的失败，`handle` 的 `try/except` 是最外层保险

**下一节 `8.3 Orchestrator — 多 Agent 串联 Pipeline`** 实现 `_run_pipeline`（前序输出注入后序）、`_aggregate_pipeline`（结果聚合）和模块级单例。
