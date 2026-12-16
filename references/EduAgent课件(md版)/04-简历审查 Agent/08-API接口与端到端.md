---
title: 4.8 API 接口与端到端 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 08-API接口与端到端.html
---

# 4.8 API 接口与端到端[¶](#48-api "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 掌握上传接口：202 立即返回 + 后台异步执行图（GC 保护、线程本地图）
- 掌握轮询查询接口：状态机 + 超时兜底 + JSONB 自动反序列化
- 掌握删除、列表接口（带越权防护）
- 把整个简历 Agent **端到端串起来跑一次**
- 写完即测：API 行为离线实测，完整审查流水线标注需 Key

> 📁 **本节要创建的文件**：
>
> | 文件路径 | 作用 | 进度 |
> | --- | --- | --- |
> | `backend/api/v1/resume.py` | 上传 / 查询 / 删除 / 列表 接口 | 🔨 本节创建 |

---

## 4.8.1 接口总览[¶](#481 "Permanent link")

`resume.py` 提供 4 个接口，把前面写好的 Agent 暴露成 HTTP 服务：

| 方法 | 路径 | 作用 |
| --- | --- | --- |
| POST | `/resume/upload` | 上传 PDF，触发异步审查，返回 202 + `review_id` |
| GET | `/resume/reviews/{id}` | 轮询查询状态/结果 |
| DELETE | `/resume/reviews/{id}` | 删除审查记录 |
| GET | `/resume/reviews` | 列出历史记录 |

核心是 4.1 讲过的"**上传立即返回、后台异步审查、前端轮询**"模式。下面重点讲上传和查询。

---

## 4.8.2 upload：上传接口[¶](#482-upload "Permanent link")

这是本节最复杂的接口。它做四件事：校验文件 → 存临时文件 → 写初始记录 → **后台启动图**。最值得学的是后两个工程细节：**GC 保护** 和 **线程本地图**。

### 后台任务的 GC 保护[¶](#gc "Permanent link")

回顾 2.1.5：`asyncio.create_task` 创建的任务，如果没有变量持有它的\*\*强引用\*\*，可能被垃圾回收（GC）提前杀掉。所以这里用一个\*\*模块级集合\*\*持有所有后台任务的引用，任务完成后再移除：

```
_background_tasks: set[asyncio.Task] = set()   # 模块级集合，持有强引用防 GC

# 启动任务
task = asyncio.create_task(graph.ainvoke(initial_state))
_background_tasks.add(task)                      # 加入集合（强引用）
task.add_done_callback(_on_task_done)            # 完成后回调（清理 + 移除引用）
```

`_on_task_done` 回调在任务结束时触发，负责：从集合移除任务、删临时 PDF、若任务失败/被取消则把记录标为 `failed`。**这种"集合持引用 + 完成回调清理"是后台任务的标准健壮写法。**

### 线程本地图（thread-local graph）[¶](#thread-local-graph "Permanent link")

图实例 `build_resume_graph()` 编译一次即可复用，但\*\*多线程并发时共享一个实例可能有竞争\*\*。所以用 `threading.local()` 给每个线程一份独立的图：

```
import threading
_graph_local = threading.local()                # 线程本地存储

def _get_graph():
    if not hasattr(_graph_local, "graph"):      # 当前线程还没有图就建一个
        _graph_local.graph = build_resume_graph()
    return _graph_local.graph                   # 每个线程拿到自己的图实例
```

### 为什么先返回再审查[¶](#_2 "Permanent link")

上传接口标了 `status_code=202`（Accepted，回顾 2.5），表示"已接受、正在处理"。它写完初始记录、启动后台任务后\*\*立即返回 `review_id`\*\*，不等审查跑完（审查要 30–60 秒）。学员拿着 `review_id` 去轮询查询接口即可。

---

## 4.8.3 get\_review：轮询查询[¶](#483-get_review "Permanent link")

查询接口是个小状态机：

- **`processing`**：审查还在跑 → 返回 `{status: "processing"}`，让前端继续轮询；
- **`done`**：完成 → 返回完整报告；
- **`failed`**：失败 → 返回错误信息；
- **不存在/无权限**：404。

两个细节值得注意：

**① 超时兜底**。万一后台任务因服务重启中断，记录会永远卡在 `processing`。所以查询时检查"距上次更新是否超过 15 分钟"，超了就标记 `failed`，避免学员无限轮询：

```
if row["status"] == "processing":
    elapsed = (datetime.now(timezone.utc) - last_ts).total_seconds()
    if elapsed >= RESUME_REVIEW_TIMEOUT_SECONDS:    # 超 15 分钟
        await _mark_review_failed(review_id, "审查任务超时或被中断，请重新上传后重试。")
        return {"review_id": review_id, "status": "failed", ...}
    return {"review_id": review_id, "status": "processing"}
```

**② JSONB 自动反序列化**。从 JSONB 列读出来时，**asyncpg 驱动已经自动把 JSON 反序列化成 Python dict/list 了**，不需要再 `json.loads`（这点和写入时要 `json.dumps` 是相反的——写要序列化、读已自动反序列化）。代码里用一个 `_to_dict` 小helper容错处理。

---

## 4.8.4 delete 与 list：越权防护与 JSONB 查询[¶](#484-delete-list-jsonb "Permanent link")

- **`delete_review`**：删除时 WHERE 条件带上 `student_id`——**只能删自己的记录**，防止越权删别人的。删除返回 204（No Content）；`rowcount == 0` 说明记录不存在或不属于自己，返回 404。
- **`list_reviews`**：列出本人记录，按时间倒序。这里用了 JSONB 查询 `(scores::jsonb ->> 'weighted_score')::float` 直接从 JSONB 列里取出综合分（回顾 2.6），不必把整个 `scores` 读出来再解析。

---

## 4.8.5 完整代码：`backend/api/v1/resume.py`[¶](#485-backendapiv1resumepy "Permanent link")

```
# backend/api/v1/resume.py

import asyncio
import os
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import text

from backend.agents.resume.graph import build_resume_graph
from backend.core.logger import get_logger
from backend.dependencies import AsyncSessionLocal, get_current_user

router = APIRouter()
logger = get_logger(__name__)

# ── 线程本地图：每个线程一份独立的图实例，避免并发竞争 ──
import threading
_graph_local = threading.local()

def _get_graph():
    """获取线程本地的图实例（当前线程没有就编译一个）。"""
    if not hasattr(_graph_local, "graph"):
        _graph_local.graph = build_resume_graph()
    return _graph_local.graph

# ── GC 保护：模块级集合持有后台任务的强引用，防止被垃圾回收 ──
_background_tasks: set[asyncio.Task] = set()
RESUME_REVIEW_TIMEOUT_SECONDS = 15 * 60          # 审查超时阈值：15 分钟


async def _mark_review_failed(review_id: str, error_msg: str) -> None:
    """把仍处于 processing 的记录标记为 failed（幂等：仅当当前是 processing 才改）。"""
    async with AsyncSessionLocal() as session:
        await session.execute(
            text("""
                UPDATE resume_reviews
                SET status = 'failed', error_msg = :error_msg, updated_at = NOW()
                WHERE id = :review_id AND status = 'processing'
            """),
            {"review_id": review_id, "error_msg": error_msg[:1000]},
        )
        await session.commit()


@router.post("/upload", status_code=202)         # 202 Accepted：已接受、正在处理
async def upload_resume(
    file: UploadFile = File(...),                # 上传的文件
    current_user: dict = Depends(get_current_user),   # 鉴权：拿到当前用户
):
    """上传 PDF 简历，触发异步审查，立即返回 review_id。"""
    if not file.filename.lower().endswith(".pdf"):       # 只收 PDF
        raise HTTPException(status_code=400, detail="仅支持 PDF 格式")

    review_id  = str(uuid.uuid4())
    student_id = current_user["user_id"]
    tenant_id  = current_user["tenant_id"]

    # 1. 读取并校验文件（用 await 读，避免阻塞事件循环）
    MAX_PDF_SIZE = 20 * 1024 * 1024              # 20MB 上限
    file_bytes = await file.read()
    if len(file_bytes) > MAX_PDF_SIZE:
        raise HTTPException(status_code=413, detail="文件过大，最大支持 20MB")
    if not file_bytes:
        raise HTTPException(status_code=400, detail="上传文件为空")

    # 暂存到临时目录
    import tempfile
    tmp_path = os.path.join(tempfile.gettempdir(), f"{review_id}_upload.pdf")
    with open(tmp_path, "wb") as f:
        f.write(file_bytes)
    logger.info("upload_resume.file_saved", review_id=review_id, tmp_path=tmp_path)

    # 2. 写入 resume_reviews 初始记录（status=processing）
    async with AsyncSessionLocal() as session:
        await session.execute(
            text("""
                INSERT INTO resume_reviews (id, tenant_id, student_id, pdf_minio_path, status)
                VALUES (:id, :tenant_id, :student_id, :pdf_minio_path, 'processing')
            """),
            {"id": review_id, "tenant_id": tenant_id, "student_id": student_id,
             "pdf_minio_path": f"resumes/{student_id}/{review_id}.pdf"},
        )
        await session.commit()

    # 3. 准备初始 State，后台启动图执行
    initial_state = {
        "messages": [], "student_id": student_id, "tenant_id": tenant_id,
        "review_id": review_id, "pdf_minio_path": "", "pdf_local_path": tmp_path,
        "raw_text": "", "page_count": 0, "structured": None,
        "dimension_scores": [], "weighted_score": 0.0, "issues": [],
        "summary": None, "fallback_used": False, "structured_output": None,
    }

    def _on_task_done(t: asyncio.Task):
        """任务结束回调：移除引用、清理临时文件、失败则标记 failed。"""
        _background_tasks.discard(t)                  # 从集合移除（释放强引用）
        if os.path.exists(tmp_path):                  # 清理临时 PDF
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        mark_failed_msg = None
        if t.cancelled():                             # 任务被取消（如服务重启）
            mark_failed_msg = "审查任务被服务重启中断，请重试。"
            logger.warning("resume.background_task_cancelled", review_id=review_id)
        else:
            exc = t.exception()                       # 任务抛了异常
            if exc:
                mark_failed_msg = f"审查任务执行失败：{exc}"
                logger.error("resume.background_task_failed", review_id=review_id,
                             error=str(exc), exc_info=exc)
        if mark_failed_msg:                           # 异步把记录标记为 failed
            try:
                loop = asyncio.get_running_loop()
                loop.create_task(_mark_review_failed(review_id, mark_failed_msg))
            except RuntimeError:
                pass                                  # 循环已关闭：下次查询走超时兜底

    graph = _get_graph()                              # 拿线程本地图
    task = asyncio.create_task(graph.ainvoke(initial_state))   # 后台执行
    _background_tasks.add(task)                       # GC 保护：持有强引用
    task.add_done_callback(_on_task_done)             # 注册完成回调
    logger.info("upload_resume.task_started", review_id=review_id)

    return {                                          # 立即返回（不等审查完成）
        "review_id": review_id, "status": "processing",
        "message": "简历已上传，正在审查中，预计 30-60 秒完成。",
    }


@router.get("/reviews/{review_id}")
async def get_review(review_id: str, current_user: dict = Depends(get_current_user)):
    """查询审查状态/结果。processing / done / failed / 404。"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("""
                SELECT id, status, scores, issues, summary, error_msg, created_at, updated_at
                FROM resume_reviews
                WHERE id = :review_id AND student_id = :student_id
            """),
            {"review_id": review_id, "student_id": current_user["user_id"]},
        )
        row = result.mappings().fetchone()

    if not row:                                       # 不存在或不属于自己
        raise HTTPException(status_code=404, detail="审查记录不存在")

    if row["status"] == "processing":
        # 超时兜底：防止后台任务中断后长期卡 processing
        last_ts = row["updated_at"] or row["created_at"]
        if isinstance(last_ts, datetime):
            elapsed = (datetime.now(timezone.utc) - last_ts).total_seconds()
            if elapsed >= RESUME_REVIEW_TIMEOUT_SECONDS:
                timeout_msg = "审查任务超时或被中断，请重新上传后重试。"
                await _mark_review_failed(review_id, timeout_msg)
                return {"review_id": review_id, "status": "failed", "error_msg": timeout_msg}
        return {"review_id": review_id, "status": "processing"}

    if row["status"] == "failed":
        return {"review_id": review_id, "status": "failed",
                "error_msg": row.get("error_msg") or "审查任务失败，请重新上传。"}

    # status == done：JSONB 列已被 asyncpg 自动反序列化为 dict/list，无需 json.loads
    def _to_dict(v):
        if v is None:
            return {}
        if isinstance(v, (dict, list)):
            return v
        import json as _json
        return _json.loads(v)

    scores_data = _to_dict(row["scores"])
    return {
        "review_id": review_id, "status": "done",
        "weighted_score": scores_data.get("weighted_score", 0),
        "dimension_scores": scores_data.get("dimension_scores", []),
        "issues": _to_dict(row["issues"]) if not isinstance(row["issues"], list) else row["issues"],
        "summary": _to_dict(row["summary"]),
    }


@router.delete("/reviews/{review_id}", status_code=204)
async def delete_review(review_id: str, current_user: dict = Depends(get_current_user)):
    """删除审查记录（WHERE 带 student_id，只能删自己的）。"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("""
                DELETE FROM resume_reviews
                WHERE id = :review_id AND student_id = :student_id
            """),
            {"review_id": review_id, "student_id": current_user["user_id"]},
        )
        await session.commit()
    if result.rowcount == 0:                          # 没删到任何行 = 不存在/无权限
        raise HTTPException(status_code=404, detail="记录不存在")


@router.get("/reviews")
async def list_reviews(current_user: dict = Depends(get_current_user)):
    """列出本人历史审查记录（摘要，按时间倒序）。"""
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            text("""
                SELECT id, status, created_at,
                       (scores::jsonb ->> 'weighted_score')::float AS weighted_score
                FROM resume_reviews
                WHERE student_id = :student_id
                ORDER BY created_at DESC
                LIMIT 50
            """),
            {"student_id": current_user["user_id"]},
        )
        rows = result.mappings().all()

    items = [
        {"review_id": row["id"], "status": row["status"],
         "created_at": row["created_at"].isoformat() if row["created_at"] else None,
         "weighted_score": row["weighted_score"]}
        for row in rows
    ]
    return {"items": items, "total": len(items)}
```

---

## 4.8.6 ✅ 测试[¶](#486 "Permanent link")

### API 行为测试（离线，实测）[¶](#api "Permanent link")

把 auth 和 resume 路由挂到一个临时 app（正式 `main.py` 在第八章），用脚本走一遍上传/查询/列表/删除（这部分不依赖大模型）：

```
import asyncio, httpx, fitz
from httpx import ASGITransport
from fastapi import FastAPI
from backend.api.v1.auth import router as auth_router
from backend.api.v1.resume import router as resume_router

app = FastAPI()
app.include_router(auth_router)
app.include_router(resume_router, prefix="/resume")

# 造一个测试 PDF
_d = fitz.open(); _p = _d.new_page()
_p.insert_text((50, 60), "张三 后端开发\n技能 Java Spring Boot", fontsize=11, fontname="china-s")
_d.save("/tmp/upload_test.pdf"); _d.close()

async def main():
    async with httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://t") as c:
        tok = (await c.post("/login", json={"username": "student01", "password": "Student@123456"})).json()["access_token"]
        H = {"Authorization": f"Bearer {tok}"}

        with open("/tmp/upload_test.pdf", "rb") as f:
            r = await c.post("/resume/upload", headers=H, files={"file": ("resume.pdf", f, "application/pdf")})
        print("① 上传:", r.status_code, "| status:", r.json()["status"])
        rid = r.json()["review_id"]

        r2 = await c.get(f"/resume/reviews/{rid}", headers=H)
        print("② 查询:", r2.status_code, "| status:", r2.json()["status"])

        r3 = await c.get("/resume/reviews", headers=H)
        print("③ 列表 total>=1:", r3.json()["total"] >= 1)

        r4 = await c.post("/resume/upload", headers=H, files={"file": ("x.txt", b"hello", "text/plain")})
        print("④ 非PDF:", r4.status_code, "|", r4.json()["detail"])

        r5 = await c.post("/resume/upload", files={"file": ("r.pdf", b"%PDF", "application/pdf")})
        print("⑤ 无token:", r5.status_code)

        r6 = await c.delete(f"/resume/reviews/{rid}", headers=H)
        print("⑥ 删除:", r6.status_code)

        r7 = await c.get(f"/resume/reviews/{rid}", headers=H)
        print("⑦ 删后查询:", r7.status_code)

asyncio.run(main())
```

实际输出：

```
① 上传: 202 | status: processing
② 查询: 200 | status: processing
③ 列表 total>=1: True
④ 非PDF: 400 | 仅支持 PDF 格式
⑤ 无token: 401
⑥ 删除: 204
⑦ 删后查询: 404
```

API 的全部行为都符合预期：上传 202、查询状态机、列表、文件校验、鉴权、删除、越权/不存在 404。

### 端到端完整审查（需 DeepSeek Key）[¶](#deepseek-key "Permanent link")

完整跑通"上传 → 审查 → 出报告"需要真实 Key（审查要多次调大模型）。流程是：

```
# ① 登录拿 token（同 3.6）
# ② 上传 PDF → 拿到 review_id（202）
curl -X POST http://localhost:8000/resume/upload \
  -H "Authorization: Bearer <token>" -F "file=@/path/to/resume.pdf"

# ③ 轮询查询，直到 status 变成 done（约 30-60 秒）
curl http://localhost:8000/resume/reviews/<review_id> -H "Authorization: Bearer <token>"
```

`done` 时返回的报告大致长这样：

```
{
  "review_id": "...", "status": "done", "weighted_score": 76.5,
  "dimension_scores": [
    {"dimension": "项目深度", "score": 72, "weight": 0.3, "issues": ["..."], "suggestions": ["..."]},
    "...（共6个维度）"
  ],
  "issues": [
    {"priority": "high", "dimension": "量化程度", "description": "项目缺少量化数据",
     "location": "项目经历-电商系统", "suggestion": "补充 QPS、用户量等指标"}
  ],
  "summary": {"highlights": ["..."], "core_improvements": ["..."],
              "overall_comment": "...", "fit_assessment": "..."}
}
```

> ⚠️ 这一步需要真实 Key。API 的行为（上传/轮询/状态机/越权防护）已离线实测；六维度评分、诊断、评价的逻辑也已在 4.4–4.7 各自验证过。接上 Key，整条流水线就会产出真实报告。

---

## 章节总结[¶](#_3 "Permanent link")

本节我们写好了简历 Agent 的 HTTP 接口，并端到端串通：

- **upload**：校验 → 存临时文件 → 写初始记录 → 后台启动图，立即返回 202 + `review_id`。两个工程要点——**GC 保护**（集合持引用 + 完成回调清理）、**线程本地图**（每线程独立实例）。
- **get\_review**：状态机（processing/done/failed/404）+ **超时兜底**（防卡死）+ JSONB **读时自动反序列化**（与写时 `json.dumps` 相反）。
- **delete / list**：WHERE 带 `student_id` 防越权；列表用 JSONB 操作符直接取综合分。
- **测试**：API 全部行为离线实测；完整审查流水线给出端到端流程并标注需 Key。

---

## 🎉 第四章收官[¶](#_4 "Permanent link")

**简历审查 Agent——你的第一个真实 Agent，完成了！** 回顾这一章你搭起的东西：

| 文件 | 内容 |
| --- | --- |
| `state.py` | 数据模型 + State（4.2） |
| `prompts.py` | 各阶段提示词（4.3） |
| `nodes.py` | 8 个节点（4.4–4.7） |
| `graph.py` | 8 节点线性图（4.7） |
| `resume.py` | 上传/查询/删除/列表接口（4.8） |

更重要的是，它把前面两章的"零件"全部串成了一个能跑的系统——LangGraph 的图与 State、LLM 工厂与结构化输出、Pydantic 建模、`asyncio.gather` 并行、JSONB 读写、FastAPI 上传与后台任务。**你已经完整走过一遍"心智模型 → 真实 Agent"的落地。**

下一章 `第五章 RAG 问答系统` 是项目里\*\*最复杂\*\*的 Agent。它不再是一条直线，而是有意图分流、HyDE/多查询改写、稠密+稀疏混合检索、重排序、置信度路由、Web 搜索兜底、多轮记忆——你会用到 LangGraph 的条件边、checkpointer，以及 Milvus 向量库。有了第四章的基础，我们一步步拆。
