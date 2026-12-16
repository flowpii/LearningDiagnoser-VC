---
title: 8.3 Orchestrator — 多 Agent 串联 Pipeline - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 08-03-Orchestrator-多Agent串联Pipeline.html
---

# 8.3 Orchestrator — 多 Agent 串联 Pipeline[¶](#83-orchestrator-agent-pipeline "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解多 Agent 串联的价值：前序 Agent 的输出成为后序 Agent 的输入
- 掌握 `_run_pipeline` 的实现：按序执行 + 上下文传递 + 失败保留成果
- 掌握 `_aggregate_pipeline` 如何把多步结果聚合成一个统一响应
- 理解模块级单例 `get_orchestrator` 的作用

> 💡 **本节续写 `backend/core/orchestrator.py`**，补上 Pipeline 串联部分（接 8.2）。

---

## 📁 本节修改的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/core/orchestrator.py` | ✏️ 追加 | 续写 `_run_pipeline` / `_aggregate_pipeline` / 单例 |

---

## 8.3.1 为什么需要串联：求职全链路[¶](#831 "Permanent link")

有些需求一个 Agent 答不完。比如「帮我准备求职」，理想流程是：

```
简历审查 Agent ──────→ 模拟面试 Agent
（六维度评分 +          （拿到简历项目背景，
  提取项目/技能）         针对性深挖面试）
        │                      ▲
        └──── 简历的结构化结果 ──┘
              注入面试的输入
```

如果让用户先去 `/resume` 跑一遍、再手动把结果复制到 `/interview`，体验很割裂。**串联 Pipeline** 把这件事自动化：编排器按顺序跑「简历 → 面试」，**自动把前一步的结构化输出喂给后一步**——面试官于是"看过了"你的简历，能问出简历里才有的项目细节。

8.2 里 `__init__` 预置的两条 Pipeline 就是干这个的：

| Pipeline key | 顺序 | 上下文传递 |
| --- | --- | --- |
| `job_preparation` | 简历审查 → 模拟面试 | 简历的 `review_id` + 项目/技能 → 面试的出题依据 |

---

## 8.3.2 \_run\_pipeline 完整实现[¶](#832-_run_pipeline "Permanent link")

```
    async def _run_pipeline(self, request: AgentRequest) -> PipelineResult:
        """
        多 Agent 串联 Pipeline 模式。

        读取 request：context["pipeline_key"]（选哪条 Pipeline）、student_id 等
        返回：PipelineResult（steps=各步 AgentResponse 列表）

        前序 Agent 的 structured_output 自动注入后序 Agent 的 context，
        已完成步骤的结果持久化保存，失败不丢弃前序成果。
        """
        # 根据 context 中的 pipeline_key 选择对应 Pipeline（默认求职全链路）
        pipeline_key = request.context.get("pipeline_key", "job_preparation")

        if pipeline_key not in self._pipelines:          # 未知 key → 抛 PipelineError（来自 3.3）
            raise PipelineError(f"未知 Pipeline 类型: {pipeline_key}")

        agent_sequence = self._pipelines[pipeline_key]   # 取出该 Pipeline 的 Agent 执行顺序
        result = PipelineResult()                        # 准备收集各步结果

        # 初始上下文：从请求的 context 拷一份，后续逐步往里塞前序结果
        current_context = dict(request.context)

        for idx, agent_type in enumerate(agent_sequence):  # 按序执行每个 Agent
            # 为这一步构造独立的 AgentRequest（session_id 加 _step{idx} 后缀，避免检查点串台）
            step_request = AgentRequest(
                student_id=request.student_id,
                tenant_id=request.tenant_id,
                session_id=f"{request.session_id}_step{idx}",
                agent_type=agent_type,
                user_message=request.user_message,
                context=current_context,                 # 带上累积的上下文（含前序结果）
                pipeline_mode=False,                     # 单步内不再触发 Pipeline，防止递归
            )

            logger.info(
                "orchestrator.pipeline_step_start",
                step=idx + 1,
                total=len(agent_sequence),
                agent_type=agent_type.value,
            )

            step_response = await self._run_single_agent(step_request)  # 复用单 Agent 直达跑这一步
            result.steps.append(step_response)           # 记录本步结果

            if not step_response.success:                # 本步失败 → 保留已完成成果，终止后续
                logger.warning(
                    "orchestrator.pipeline_step_failed",
                    step=idx + 1,
                    agent_type=agent_type.value,
                    error=step_response.error_msg,
                )
                break                                    # 不再跑后面的步骤（但前面的结果已保存）

            # ★ 上下文传递：把本步的结构化输出注入累积上下文，供下一步使用
            if step_response.structured:
                current_context[f"{agent_type.value}_result"] = step_response.structured
                logger.info(
                    "orchestrator.pipeline_context_passed",
                    from_agent=agent_type.value,
                    keys=list(step_response.structured.keys()),
                )

                # Resume → Interview 衔接：注入 review_id + 评分门槛
                if agent_type == AgentType.RESUME:
                    review_id = step_response.structured.get("review_id")
                    if review_id:
                        current_context["resume_review_id"] = review_id  # Interview 期望的 key
                    score = step_response.structured.get("weighted_score", 0)
                    if score < 60:
                        logger.info(
                            "orchestrator.pipeline_threshold_not_met",
                            score=score,
                            threshold=60,
                        )
                        break  # 简历不合格，终止 Pipeline，不进入面试

        return result                                    # 返回各步聚合前的原始结果
```

---

## 8.3.3 上下文传递机制（Pipeline 的灵魂）[¶](#833-pipeline "Permanent link")

`_run_pipeline` 最关键的是这三行：

```
if step_response.structured:
    current_context[f"{agent_type.value}_result"] = step_response.structured
```

它把\*\*前一步的结构化输出\*\*，以 `{agent}_result` 为 key 塞进 `current_context`；下一步构造 `step_request` 时 `context=current_context`，于是 8.2 的 `_run_single_agent` 里那行 `**request.context` 就会把它\*\*平铺进下一个 Agent 的 `initial_state`\*\*。

以求职全链路为例，数据是这样流动的：

```
第1步：简历审查
  输入 context: {pipeline_key, ...}
  输出 structured: {review_id, weighted_score, projects, skills_list, ...}
        │
        ▼ 注入 current_context：
          "resume_result"    = {review_id, weighted_score, ...}  ← 完整审查结果
          "resume_review_id" = "uuid-xxx"                        ← Interview 专用 key
          （若 weighted_score < 60 → break，不启动面试）
第2步：模拟面试
  输入 context: {pipeline_key, resume_result: {...}, resume_review_id: "uuid-xxx"}
        │
        ▼ **context 平铺进面试 initial_state
  面试 load_context_node 用 resume_review_id 查 DB，拿到简历项目和技能，针对性出题
```

> 📎 **失败处理的取舍**：某一步失败时 `break`，\*\*保留已完成步骤的结果\*\*而不是整体回滚。设计理由：如果"简历审查"成功了、"模拟面试"那步挂了，用户至少能拿到简历评分，不至于前功尽弃。这就是 docstring 说的"失败不丢弃前序成果"。
>
> ⚠️ **每步独立 session\_id**：`session_id=f"{request.session_id}_step{idx}"` 给每一步加后缀，是为了让不同 Agent 的检查点（MemorySaver）**互不干扰**——简历的 thread 和面试的 thread 分开，不会串台。

---

## 8.3.4 \_aggregate\_pipeline 结果聚合[¶](#834-_aggregate_pipeline "Permanent link")

`_run_pipeline` 返回的 `PipelineResult` 是"各步原始结果"。要返回给上层，还得聚合成一个统一的 `AgentResponse`：

```
    def _aggregate_pipeline(
        self,
        pipeline_result: PipelineResult,                # 各步结果
        request: AgentRequest,                          # 原始请求
    ) -> AgentResponse:
        """
        聚合 Pipeline 各步骤结果，返回统一 AgentResponse。

        读取 pipeline_result.steps（各步 AgentResponse）
        返回 AgentResponse：content=各步文本拼接，structured=combined（含每步明细）
        combined 字段包含所有步骤的结构化数据。
        """
        combined = {}                                    # 汇总每步的结构化明细
        all_contents = []                                # 收集每步的文本，最后拼接
        any_success = False                              # 只要有一步成功，整体就算部分成功

        for idx, step in enumerate(pipeline_result.steps):
            step_key = f"step_{idx + 1}"                 # step_1 / step_2 ...
            combined[step_key] = {                       # 记录这一步的元信息
                "agent_type": step.agent_type.value,
                "success": step.success,
                "structured": step.structured,
            }
            if step.success:
                any_success = True
                if step.content:
                    all_contents.append(step.content)    # 成功且有文本 → 收进待拼接列表

        return AgentResponse(
            success=any_success,                         # 任一步成功即 True
            agent_type=request.agent_type,
            content="\n\n---\n\n".join(all_contents),    # 各步文本用分隔线拼成一段
            structured=combined,                         # 结构化里带每步明细
            fallback_used=any(s.fallback_used for s in pipeline_result.steps),  # 任一步降级即标记
        )
```

聚合策略很务实：\*\*文本\*\*用 `---` 分隔线拼成一篇（前端可整体展示），\*\*结构化数据\*\*按 `step_1`/`step_2` 分层保留每步明细，\*\*成功标志\*\*取"任一步成功"（部分成功也算有价值），\*\*降级标志\*\*取"任一步降级"。

---

## 8.3.5 模块级单例[¶](#835 "Permanent link")

```
# ──────────────────────────────────────────────────────────────
# 模块级单例（应用生命周期内复用）
# ──────────────────────────────────────────────────────────────
_orchestrator_instance: Optional[Orchestrator] = None    # 全局唯一实例（初始为空）


def get_orchestrator() -> Orchestrator:
    """获取 Orchestrator 单例（FastAPI 依赖注入使用）"""
    global _orchestrator_instance
    if _orchestrator_instance is None:                   # 第一次调用才创建
        _orchestrator_instance = Orchestrator()
    return _orchestrator_instance                        # 之后都返回同一个实例
```

**为什么要单例**：`Orchestrator` 内部缓存了懒加载的 Agent 图（`_agent_graphs`）。如果每个请求都 `new` 一个 Orchestrator，懒加载的缓存就白费了——每次都得重新 build 图。用单例让整个应用共享同一个编排器，图只 build 一次，全程复用。FastAPI 端点通过 `get_orchestrator()` 拿到它。

---

## 🧪 本节实测[¶](#_3 "Permanent link")

> `_aggregate_pipeline`（结果聚合）和 `get_orchestrator`（单例）是\*\*纯逻辑，可离线运行\*\*。`_run_pipeline` 要真正按序跑简历图 + 面试图（依赖 DeepSeek + DB），放到 8.7 联调验证，这里给数据流示例。
>
> 数据主线：「李明」的求职全链路——简历审查（78 分）→ 模拟面试（76 分）。

```
# scripts/manual_tests/orch_08_03_pipeline.py
# 纯离线，无需启动服务。运行：python scripts/manual_tests/orch_08_03_pipeline.py

import sys
sys.path.insert(0, ".")

from backend.core.orchestrator import (
    Orchestrator, AgentType, AgentRequest, AgentResponse, PipelineResult, get_orchestrator,
)


def section(t):
    print("\n" + "=" * 66 + f"\n  {t}\n" + "=" * 66)


def test_aggregate():
    section("① _aggregate_pipeline：聚合李明的「简历→面试」两步结果")
    orch = Orchestrator()
    req = AgentRequest(
        student_id="liming-001", session_id="job-prep",
        agent_type=AgentType.RESUME, user_message="帮我准备求职",
        pipeline_mode=True, context={"pipeline_key": "job_preparation"},
    )
    # 模拟 _run_pipeline 已跑完两步（真实场景由 Agent 图产生）
    pr = PipelineResult(steps=[
        AgentResponse(success=True, agent_type=AgentType.RESUME,
                      content="简历六维度评分：78分...",
                      structured={"overall_score": 78, "dimensions": 6}),
        AgentResponse(success=True, agent_type=AgentType.INTERVIEW,
                      content="模拟面试报告：76分...",
                      structured={"overall_score": 76}),
    ])
    agg = orch._aggregate_pipeline(pr, req)
    print("聚合 success     :", agg.success)
    print("聚合 content     :", repr(agg.content))
    print("combined 键      :", list(agg.structured.keys()))
    print("  step_1         :", agg.structured["step_1"])
    print("  step_2         :", agg.structured["step_2"])
    print("fallback_used    :", agg.fallback_used)


def test_singleton():
    section("② get_orchestrator：模块级单例（图缓存全程复用）")
    a = get_orchestrator()
    b = get_orchestrator()
    print("两次获取是同一实例 (a is b):", a is b)


if __name__ == "__main__":
    test_aggregate()
    test_singleton()
    section("✅ 08-03 聚合 / 单例 离线验证通过")
```

运行：

```
conda activate edu_agent
python scripts/manual_tests/orch_08_03_pipeline.py
```

实际输出（离线确定值）：

```
==================================================================
  ① _aggregate_pipeline：聚合李明的「简历→面试」两步结果
==================================================================
聚合 success     : True
聚合 content     : '简历六维度评分：78分...\n\n---\n\n模拟面试报告：76分...'
combined 键      : ['step_1', 'step_2']
  step_1         : {'agent_type': 'resume', 'success': True, 'structured': {'overall_score': 78, 'dimensions': 6}}
  step_2         : {'agent_type': 'interview', 'success': True, 'structured': {'overall_score': 76}}
fallback_used    : False

==================================================================
  ② get_orchestrator：模块级单例（图缓存全程复用）
==================================================================
两次获取是同一实例 (a is b): True
```

> 💡 **读懂这个测试**：
> - ① 聚合后 `content` 把两步文本用 `\n\n---\n\n` 拼成一篇；`structured` 按 `step_1`/`step_2` 保留了每步的 agent 类型、成功标志和结构化数据。这正是前端"求职全链路结果页"要展示的数据形状。
> - ② 两次 `get_orchestrator()` 返回\*\*同一个对象\*\*（`a is b` 为 `True`）——保证懒加载的 Agent 图缓存全程只 build 一次。
> - 真实的 `_run_pipeline` 会在第 1 步（简历）跑完后：把 `review_id` 注入为 `resume_review_id`（面试的 `load_context_node` 用它查 DB，拿到李明简历里的项目和技能）；若 `weighted_score < 60` 则终止 Pipeline，不进入面试。这条真实链路在 8.7 端到端测试里跑通。

---

## 章节总结[¶](#_4 "Permanent link")

- **串联 Pipeline 的价值**：把"前序输出 → 后序输入"自动化，如求职全链路「简历审查 → 模拟面试」
- **`_run_pipeline`**：按序复用 `_run_single_agent` 跑每步；**前序 `structured` 以 `{agent}_result` 注入后序 `context`**；某步失败则 `break` 保留已完成成果；每步独立 `session_id` 防检查点串台
- **`_aggregate_pipeline`**：文本用 `---` 拼接，结构化按 `step_N` 分层，成功/降级取"任一步"
- **单例 `get_orchestrator`**：全应用共享一个编排器，懒加载的图缓存只 build 一次

**至此 `orchestrator.py` 全部完成。** 下一节 `8.4 统一入口 — 前置拦截与 LLM 路由` 进入 `unified_chat.py`，实现规则前置拦截（五类零 Token 回复）和 LLM 意图路由。
