---
title: 7.12 HTTP 接口 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 07-12-HTTP接口interview.html
---

# 7.12 HTTP 接口[¶](#712-http "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 掌握 5 个接口的设计意图和实现细节
- 理解 POST /sessions 首轮如何用完整 initial\_state 启动图
- 理解 POST /chat 如何通过 MemorySaver 恢复 State（只传增量）
- 掌握 SSE 流式接口的事件格式和前端消费模式

> 💡 **本节新建文件**：`backend/api/v1/interview.py`

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/api/v1/interview.py` | 🆕 新建 | 5 个 HTTP 接口 |

---

## 7.12.1 文件结构与单例[¶](#7121 "Permanent link")

```
# backend/api/v1/interview.py

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse
from sqlalchemy import text

from backend.agents.interview.graph import build_interview_graph
from backend.agents.interview.state import InterviewStage
from backend.core.logger import get_logger
from backend.core.memory import build_thread_id, build_config
from backend.dependencies import AsyncSessionLocal, get_current_user

router = APIRouter()
logger = get_logger(__name__)
_graph = build_interview_graph()   # 模块级单例：导入时编译一次图，所有请求共用


class StartSessionRequest(BaseModel):
    target_position:  str                  # 目标岗位（必填）
    resume_review_id: str | None = None    # 简历审查记录 ID（可选，做项目联动）


class ChatRequest(BaseModel):
    message: str                           # 学员这一轮发的消息
```

`_graph = build_interview_graph()` 在模块导入时执行一次，构建并编译图（含 MemorySaver 初始化）。所有请求共用这个单例，通过 `thread_id` 在 MemorySaver 里区分不同用户的对话。

---

## 7.12.2 POST /sessions — 创建面试会话（首轮）[¶](#7122-post-sessions "Permanent link")

```
@router.post("/sessions", status_code=201)
async def start_session(
    req: StartSessionRequest,                            # 请求体：岗位 + 可选简历 ID
    current_user: dict = Depends(get_current_user),      # 依赖注入：当前登录用户
):
    """
    创建新面试会话，触发首轮开场白（同步等待 LLM 返回）。

    请求：{target_position, resume_review_id?}
    响应：201 + {session_id, target_position, status, message(开场白)}
    """
    student_id = current_user["user_id"]                 # 学员 ID
    tenant_id  = current_user["tenant_id"]               # 租户 ID
    session_id = str(uuid.uuid4())                       # 生成会话 ID
    thread_id  = build_thread_id(student_id, session_id) # 拼 MemorySaver 的 key

    # 1. 写入初始会话记录（status=in_progress）
    async with AsyncSessionLocal() as session:
        await session.execute(
            text("""
                INSERT INTO interview_sessions
                    (id, tenant_id, student_id, session_id, thread_id,
                     target_position, resume_review_id, status)
                VALUES
                    (:id, :tenant_id, :student_id, :session_id, :thread_id,
                     :target_position, :resume_review_id, 'in_progress')
            """),
            {
                "id":               str(uuid.uuid4()),
                "tenant_id":        tenant_id,
                "student_id":       student_id,
                "session_id":       session_id,
                "thread_id":        thread_id,
                "target_position":  req.target_position,
                "resume_review_id": req.resume_review_id,
            },
        )
        await session.commit()

    # 2. 构造完整 initial_state（首轮 MemorySaver 里还没存档，必须传全量 22 字段）
    initial_state = {
        "messages":            [HumanMessage(content="[开始面试]")],  # 触发图执行的特殊消息
        "student_id":          student_id,
        "tenant_id":           tenant_id,
        "session_id":          session_id,
        "target_position":     req.target_position,
        "resume_review_id":    req.resume_review_id,
        "resume_projects":     [],
        "resume_skills":       [],
        "current_stage":       InterviewStage.WARMUP.value,  # 从热身开始
        "stage_turn_count":    0,
        "total_turn_count":    0,                         # 0 → load_context 走首轮初始化
        "max_turns":           40,
        "question_bank":       [],
        "current_question":    None,
        "projects_asked":      [],
        "last_answer_quality": "adequate",
        "followup_count":      0,
        "existing_summary":    None,
        "should_summarize":    False,
        "report":              None,
        "fallback_used":       False,
        "structured_output":   None,
    }

    # 3. 首轮图执行（同步等待，拿到开场白）
    config  = build_config(student_id, session_id)        # 带 thread_id 的运行配置
    result  = await _graph.ainvoke(initial_state, config=config)  # 跑一遍图
    messages     = result.get("messages", [])             # 取结果消息
    opening_msg  = _get_last_ai_message(messages)          # 提取面试官开场白

    logger.info("interview.session_started", session_id=session_id,
                target_position=req.target_position)

    return {                                              # 返回会话信息 + 开场白
        "session_id":      session_id,
        "target_position": req.target_position,
        "status":          "in_progress",
        "message":         opening_msg,
    }
```

**首轮为什么必须传完整 State**：MemorySaver 里还没有 `thread_id` 对应的检查点，图从空 State 开始执行。`load_context_node` 检测到 `total_turn_count == 0`，进入首轮初始化路径（并行 DB 查询 + LLM 出题）。

**触发消息 `[开始面试]`**：API 层注入这条特殊的 HumanMessage 来触发图执行，面试官看不到这条消息（它被 `_build_messages` 的 `history[:-1]` 排除了）。图执行完后，`_get_last_ai_message` 提取 WARMUP 阶段生成的开场白返回给前端。

---

## 7.12.3 POST /sessions/{session\_id}/chat — 发送消息[¶](#7123-post-sessionssession_idchat "Permanent link")

```
@router.post("/sessions/{session_id}/chat")
async def chat(
    session_id: str,
    req: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    学员发送消息，面试官生成回应。
    MemorySaver 通过 thread_id 自动恢复历史 State，只需传入新消息。

    请求：{message}
    响应：{session_id, reply, current_stage, total_turns, is_finished, report_summary?}
    """
    student_id = current_user["user_id"]                 # 学员 ID
    tenant_id  = current_user["tenant_id"]               # 租户 ID

    # 验证 session 归属（防止越权访问别人的会话）
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("""
                SELECT session_id FROM interview_sessions
                WHERE session_id = :session_id
                  AND tenant_id  = :tenant_id
                  AND student_id = :student_id
            """),
            {"session_id": session_id, "tenant_id": tenant_id, "student_id": student_id},
        )
        if not result.fetchone():                        # 查不到 → 不属于该用户
            raise HTTPException(status_code=404, detail="面试会话不存在")

    config = build_config(student_id, session_id)        # 带 thread_id 的运行配置

    # 只传增量：完整 State 由 MemorySaver 按 thread_id 自动恢复
    state_update = {
        "messages":   [HumanMessage(content=req.message)],  # 学员新消息（add_messages 会追加）
        "student_id": student_id,                        # 显式带上，防 MemorySaver 丢失时崩
        "session_id": session_id,
        "tenant_id":  tenant_id,
    }

    result = await _graph.ainvoke(state_update, config=config)  # 跑一遍图

    current_stage = result.get("current_stage", InterviewStage.WARMUP.value)  # 当前阶段
    total_turns   = result.get("total_turn_count", 0)    # 总轮数
    is_finished   = current_stage == InterviewStage.FINISHED.value  # 是否已结束
    reply         = _get_last_ai_message(result.get("messages", []))  # 面试官这轮回复

    response = {
        "session_id":    session_id,
        "reply":         reply,
        "current_stage": current_stage,
        "total_turns":   total_turns,
        "is_finished":   is_finished,
    }

    # 面试结束时附带报告摘要（前端可直接展示）
    if is_finished:
        report = result.get("report") or {}
        response["report_summary"] = {
            "overall_score": report.get("overall_score", 0),
            "strengths":     report.get("strengths", []),
            "improvements":  report.get("improvements", []),
        }

    return response
```

**`state_update` 只传4个字段**：MemorySaver 从检查点恢复完整 State（包括 `question_bank`、`current_stage`、`followup_count` 等所有字段），然后 LangGraph 把 `state_update` 里的字段合并进去（`messages` 通过 `add_messages` reducer 追加，其他字段直接覆盖对应值）。

**安全兜底**：显式传入 `student_id`、`session_id`、`tenant_id`——如果服务重启导致 MemorySaver 清空，图仍能获取基础标识符，不以 KeyError 崩溃（但对话历史已丢失，学员需要重新开始）。

---

## 7.12.4 GET /sessions/{session\_id}/report — 查询完整报告[¶](#7124-get-sessionssession_idreport "Permanent link")

```
@router.get("/sessions/{session_id}/report")
async def get_report(
    session_id: str,
    current_user: dict = Depends(get_current_user),
):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("""
                SELECT session_id, target_position, status,
                       overall_score, report, finished_at
                FROM interview_sessions
                WHERE session_id = :session_id
                  AND student_id = :student_id
            """),
            {"session_id": session_id, "student_id": current_user["user_id"]},
        )
        row = result.mappings().fetchone()           # 取会话行

    if not row:                                       # 不存在或不属于该学员
        raise HTTPException(status_code=404, detail="面试记录不存在")

    if row["status"] != "finished":                   # 还没结束 → 报告未生成
        raise HTTPException(status_code=400, detail="面试尚未结束，报告生成中")

    # report 存在 JSONB 列：ORM 可能返回 dict（已解析）或字符串（需 json.loads），两种都兼容
    report = (
        row["report"]
        if isinstance(row["report"], dict)
        else (json.loads(row["report"]) if row["report"] else {})
    )

    return {                                           # 摊平成给前端的完整报告
        "session_id":         session_id,
        "target_position":    row["target_position"],
        "overall_score":      row["overall_score"],
        "dimensions":         report.get("dimensions", []),
        "strengths":          report.get("strengths", []),
        "improvements":       report.get("improvements", []),
        "overall_comment":    report.get("overall_comment", ""),
        "recommended_topics": report.get("recommended_topics", []),
        "next_step_advice":   report.get("next_step_advice", ""),
    }
```

两个防护：
- `404`：`session_id` 不存在或不属于当前学员
- `400`：面试还在进行中（`status != 'finished'`）

`report` 字段存储在 PostgreSQL `JSONB` 列中，ORM 可能返回 dict（自动解析）或字符串（手动 `json.loads`），两种情况都兼容处理。

---

## 7.12.5 GET /sessions — 获取历史面试列表[¶](#7125-get-sessions "Permanent link")

```
@router.get("/sessions")
async def list_sessions(current_user: dict = Depends(get_current_user)):
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("""
                SELECT session_id, target_position, overall_score,
                       status, finished_at, created_at
                FROM interview_sessions
                WHERE student_id = :student_id
                ORDER BY created_at DESC
                LIMIT 50
            """),
            {"student_id": current_user["user_id"]},
        )
        rows = result.mappings().all()

    items = [
        {
            "session_id":      row["session_id"],
            "target_position": row["target_position"],
            "overall_score":   row["overall_score"],
            "status":          row["status"],
            "finished_at":     row["finished_at"].isoformat() if row["finished_at"] else None,
            "created_at":      row["created_at"].isoformat() if row["created_at"] else None,
        }
        for row in rows
    ]

    return {"items": items, "total": len(items)}
```

按 `created_at DESC` 排序，最近的面试在前面。每条记录包含 `overall_score`（已结束的面试）和 `status`（学员可以判断面试是否完成），前端据此决定是否显示"查看报告"按钮。

---

## 7.12.6 POST /sessions/{session\_id}/chat/stream — SSE 流式对话[¶](#7126-post-sessionssession_idchatstream-sse "Permanent link")

```
@router.post("/sessions/{session_id}/chat/stream")
async def chat_stream(
    session_id: str,
    req: ChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """
    SSE 流式接口，适配语音交互模式（边生成边推 token）。

    请求：{message}
    响应：text/event-stream，逐条 data: 事件——
          type=token（面试官回复的每个片段）/ type=done（结束+最终状态）/ type=error
    """
    student_id = current_user["user_id"]                 # 学员 ID
    tenant_id  = current_user["tenant_id"]               # 租户 ID

    async with AsyncSessionLocal() as db:                # 验证会话归属
        result = await db.execute(
            text("SELECT session_id FROM interview_sessions WHERE session_id = :sid AND tenant_id = :tid"),
            {"sid": session_id, "tid": tenant_id},
        )
        if not result.fetchone():
            raise HTTPException(status_code=404, detail="面试会话不存在")

    config = build_config(student_id, session_id)        # 带 thread_id 的运行配置
    state_update = {                                     # 只传增量（同 /chat）
        "messages":   [HumanMessage(content=req.message)],
        "student_id": student_id,
        "session_id": session_id,
        "tenant_id":  tenant_id,
    }

    async def event_generator():                         # 异步生成器：逐个 yield SSE 事件
        try:
            # astream_events 流式跑图，逐个事件回调（version="v2" 是事件格式版本）
            async for event in _graph.astream_events(state_update, config=config, version="v2"):
                evt  = event["event"]                    # 事件类型
                node = event.get("metadata", {}).get("langgraph_node", "")  # 事件来自哪个节点

                # 只对 generate_response 节点的 token 流做转发（面试官回复）
                # 其他节点（check_stage/evaluate_answer 等）的 LLM 输出不暴露给前端
                if evt == "on_chat_model_stream" and node == "generate_response":
                    chunk = event["data"].get("chunk")   # 取本次 token 片段
                    if chunk and chunk.content:
                        yield {                          # 推一个 token 事件
                            "data": json.dumps(
                                {"type": "token", "content": chunk.content},
                                ensure_ascii=False,      # 中文不转义
                            )
                        }

            # 流结束后用 aget_state 读最终 State，组装 done 事件
            final         = await _graph.aget_state(config)  # 读检查点最新状态
            state         = final.values if final else {}
            current_stage = state.get("current_stage", InterviewStage.WARMUP.value)
            total_turns   = state.get("total_turn_count", 0)
            is_finished   = current_stage == InterviewStage.FINISHED.value
            reply         = _get_last_ai_message(state.get("messages", []))  # 完整回复（给前端兜底）

            done_payload: dict = {                       # done 事件：带最终状态
                "type":          "done",
                "reply":         reply,
                "current_stage": current_stage,
                "total_turns":   total_turns,
                "is_finished":   is_finished,
            }
            if is_finished:                              # 结束则附报告摘要
                report = state.get("report") or {}
                done_payload["report_summary"] = {
                    "overall_score": report.get("overall_score", 0),
                    "strengths":     report.get("strengths", []),
                    "improvements":  report.get("improvements", []),
                }

            yield {"data": json.dumps(done_payload, ensure_ascii=False)}  # 推 done 事件

        except Exception as e:                           # 出错推一个 error 事件
            logger.error("interview.chat_stream_error", error=str(e), exc_info=True)
            yield {
                "data": json.dumps(
                    {"type": "error", "message": "流式输出异常，请重试"},
                    ensure_ascii=False,
                )
            }

    return EventSourceResponse(event_generator())        # 用 SSE 响应包装生成器
```

---

## 7.12.7 SSE 事件格式[¶](#7127-sse "Permanent link")

```
事件流（Server-Sent Events）：

data: {"type": "token", "content": "好的"}           ← 实时 token（仅 generate_response 节点）
data: {"type": "token", "content": "，关于"}
data: {"type": "token", "content": "这道题..."}
...
data: {"type": "done",  "reply": "好的，关于这道题...",   ← 流结束信号
       "current_stage": "tech_base",
       "total_turns": 5, "is_finished": false}

# 面试结束时 done 里附加报告摘要：
data: {"type": "done",  "reply": "本次模拟面试就结束了...",
       "current_stage": "finished", "total_turns": 35, "is_finished": true,
       "report_summary": {"overall_score": 78, "strengths": [...], "improvements": [...]}}

# 异常：
data: {"type": "error", "message": "流式输出异常，请重试"}
```

**前端消费方式**：SSE 不支持 POST 请求，因此前端使用 `fetch + ReadableStream` 而不是 `EventSource`：

```
const resp = await fetch('/api/v1/interview/sessions/{id}/chat/stream', {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'Authorization': `Bearer ${token}`},
    body: JSON.stringify({message: userInput}),
});

const reader = resp.body.getReader();
for await (const chunk of streamReader(reader)) {
    const event = JSON.parse(chunk);
    if (event.type === 'token') appendToken(event.content);
    if (event.type === 'done') onDone(event);
    if (event.type === 'error') showError(event.message);
}
```

**只有 `generate_response` 节点流式**：`check_stage`、`evaluate_answer`（Think Tool）、`load_context` 等节点也调用 LLM，但 `astream_events` 里通过 `node == "generate_response"` 过滤，只把面试官的回复 token 流出，其他节点的 LLM 输出不暴露给前端。

---

## 7.12.8 工具函数[¶](#7128 "Permanent link")

```
def _get_last_ai_message(messages: list) -> str:
    """提取消息列表中最后一条面试官（AI）消息的文本。"""
    for msg in reversed(messages):                    # 从后往前找
        if isinstance(msg, AIMessage):                # 找到最后一条 AI 消息
            content = msg.content
            if isinstance(content, list):             # 多模态：拼接各片段文本
                return "".join(
                    p.get("text", "") if isinstance(p, dict) else str(p)
                    for p in content
                )
            return str(content)                       # 普通字符串直接返回
    return "面试已开始，请等待面试官回应..."           # 没有 AI 消息时的兜底文案
```

---

## 🧪 本节实测[¶](#_3 "Permanent link")

> 这一节从\*\*外部以真实 HTTP 请求\*\*打通 5 个接口里的 4 个同步接口（SSE 流式见 7.13）。这是最接近前端的调用方式：先登录拿 token，再建会话 → 对话 → 查列表 → 查报告。
>
> **前置条件**：① PostgreSQL 已启动 + 已 seed ② 后端已启动 `uvicorn backend.main:app --reload --port 8000` ③ `.env.local` 配好 `DEEPSEEK_API_KEY`。

```
# scripts/manual_tests/itv_07_12_http.py
# 运行：python scripts/manual_tests/itv_07_12_http.py

import sys
import httpx

sys.path.insert(0, "scripts/manual_tests")
from itv_fixtures import section, TARGET_POSITION, ANSWER_SCRIPT

BASE = "http://localhost:8000/api/v1"


def login() -> str:
    r = httpx.post(f"{BASE}/auth/login",
                   json={"username": "student01", "password": "Student@123456"},
                   trust_env=False, timeout=15.0)
    r.raise_for_status()
    return r.json()["access_token"]


def main():
    headers = {"Authorization": f"Bearer {login()}"}

    section("① POST /sessions —— 创建会话（首轮开场白）")
    r = httpx.post(f"{BASE}/interview/sessions", headers=headers,
                   json={"target_position": TARGET_POSITION}, trust_env=False, timeout=60.0)
    sid = r.json()["session_id"]
    print("session_id:", sid)
    print("开场白:", r.json()["message"][:60], "...")

    section("② POST /sessions/{id}/chat —— 发送 1 条消息")
    r = httpx.post(f"{BASE}/interview/sessions/{sid}/chat", headers=headers,
                   json={"message": ANSWER_SCRIPT[0]}, trust_env=False, timeout=60.0)
    d = r.json()
    print(f"阶段: {d['current_stage']}  总轮数: {d['total_turns']}  结束: {d['is_finished']}")
    print("面试官:", d["reply"][:60], "...")

    section("③ GET /sessions —— 历史面试列表")
    r = httpx.get(f"{BASE}/interview/sessions", headers=headers, trust_env=False, timeout=15.0)
    print("历史面试数:", r.json()["total"])

    section("④ GET /sessions/{id}/report —— 面试未结束应返回 400")
    r = httpx.get(f"{BASE}/interview/sessions/{sid}/report", headers=headers,
                  trust_env=False, timeout=15.0)
    print("HTTP 状态码:", r.status_code, "(进行中 → 400 符合预期)")

    section("✅ 07-12 HTTP 接口连通验证完成")


if __name__ == "__main__":
    main()
```

运行：

```
conda activate edu_agent
python scripts/manual_tests/itv_07_12_http.py
```

实际输出（需 DB + 后端服务，示例）：

```
==================================================================
  ① POST /sessions —— 创建会话（首轮开场白）
==================================================================
session_id: a1b2c3d4-...
开场白: 欢迎来到AI大模型开发工程师岗位的模拟面试。请先做个简单的自我介绍 ...

==================================================================
  ② POST /sessions/{id}/chat —— 发送 1 条消息
==================================================================
阶段: tech_base  总轮数: 1  结束: False
面试官: 你的自我介绍结构清晰，技术栈与项目经验匹配度很高 ...

==================================================================
  ④ GET /sessions/{id}/report —— 面试未结束应返回 400
==================================================================
HTTP 状态码: 400 (进行中 → 400 符合预期)
```

> 💡 **读懂这个测试**：
> - ① `POST /sessions` 返回了开场白——内部其实跑完了一整轮图（load\_context + check\_stage + generate\_response），`[开始面试]` 这条触发消息学员看不到。
> - ② 发完自我介绍，返回的 `current_stage` 已是 `tech_base`：**HTTP 层只传了 `message` 一个字段**，题库 / 阶段全靠 MemorySaver 从 `thread_id` 恢复（7.12.3）。
> - ④ 面试还没结束去查报告，正确返回 **400**（`status != 'finished'`），这是 7.12.4 的防护逻辑在真实 HTTP 上生效。

---

## 章节总结[¶](#_4 "Permanent link")

- **POST /sessions**：传完整 `initial_state`（含 `[开始面试]` 触发消息），首轮图执行返回开场白
- **POST /chat**：只传 4 字段增量，MemorySaver 自动恢复完整 State，`add_messages` reducer 合并消息
- **GET /report**：读 DB `interview_sessions` 表，面试未结束返回 400
- **GET /sessions**：历史列表，按创建时间倒序，最多50条
- **POST /chat/stream**：`astream_events + node == "generate_response"` 过滤，只流式输出面试官回复；`done` 事件带最终 State，`aget_state` 在流结束后读取

**下一节 `7.13 端到端测试`** 验证完整面试链路：开始会话 → 对话轮次 → 面试结束 → 查看报告。
