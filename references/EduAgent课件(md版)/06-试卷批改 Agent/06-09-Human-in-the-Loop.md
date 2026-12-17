---
title: 6.9 Human-in-the-Loop（HitL） - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 06-09-Human-in-the-Loop.html
---

# 6.9 Human-in-the-Loop（HitL）[¶](#69-human-in-the-loophitl "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 深入理解 LangGraph `interrupt()` 的工作原理：暂停图执行、保存 State
- 掌握 `Command(resume=...)` 恢复图的方法
- 理解 `notify_teacher_node` 和 `teacher_review_node` 的职责分工

> 💡 **本节继续追加 `nodes.py`**，写节点6（notify\_teacher）和节点7（teacher\_review）。

---

## 📁 本节修改的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/exam/nodes.py` | ✏️ 追加 | 继续追加节点6、7 |

---

## 6.9.1 interrupt() 的工作原理[¶](#691-interrupt "Permanent link")

```
教师视角的时间线：

  [学员提交]       [AI 批改完成]              [教师审核]           [结果发布]
      │                  │                       │                    │
      ▼                  ▼                       ▼                    ▼
  POST /submit     notify_teacher_node    GET /submissions/{id}/review
      │                  │               POST /submissions/{id}/confirm
      │           interrupt(display_data)        │
      │                  │               Command(resume=decision)
      │         ← 图在此冻结 →                   │
      │         State 存入 MemorySaver           │
      │                               graph.ainvoke 恢复执行
      │                               apply_teacher_decision_node
      │                               publish_results_node → END
```

**LangGraph interrupt() 的内部机制：**

1. 执行到 `interrupt(value)` 时，LangGraph 抛出一个内部 `Interrupt` 异常
2. `graph.ainvoke` 捕获这个异常，把当前完整 State 保存到 MemorySaver（按 `thread_id` 存储）
3. `ainvoke` 返回（不是等待，而是真正返回），调用方（background task）的 `await _graph.ainvoke(...)` 完成
4. 图进入"暂停"状态，State 里包含中断点的位置信息（`next=["teacher_review"]`）
5. 后续调用 `graph.ainvoke(Command(resume=decision), config=config)` 时，LangGraph 从 MemorySaver 恢复 State，从 `teacher_review_node` 的 `interrupt()` 调用处继续，`decision` 作为 `interrupt()` 的返回值

关键约束：**编译图时不传 `interrupt_before`**，只在节点内调用 `interrupt()`。这是 LangGraph 1.0 的新 API，旧写法（`compile(interrupt_before=["teacher_review"])`）已废弃。

---

## 6.9.2 `notify_teacher_node`[¶](#692-notify_teacher_node "Permanent link")

```
# backend/agents/exam/nodes.py（接 6.8）

# ──────────────────────────────────────────────────────────────
# 节点6：notify_teacher — 通知教师，更新提交状态
# ──────────────────────────────────────────────────────────────

async def notify_teacher_node(state: ExamState) -> dict:
    """
    将提交状态推进到 pending_review，等待教师确认。

    职责：
        1. 更新 exam_submissions.status = 'pending_review'
        2. 记录日志
    """
    async with AsyncSessionLocal() as session:
        async with session.begin():
            await session.execute(
                text("""
                    UPDATE exam_submissions
                    SET status = 'pending_review', updated_at = NOW()
                    WHERE id = :submission_id
                """),
                {"submission_id": state["submission_id"]},
            )

    logger.info("notify_teacher.done", submission_id=state["submission_id"])
    return {"teacher_notified": True}
```

这个节点只做一件事：更新数据库状态为 `pending_review`。教师轮询 `GET /pending-reviews` 接口就能看到新提交。

---

## 6.9.3 `teacher_review_node`[¶](#693-teacher_review_node "Permanent link")

```
# ──────────────────────────────────────────────────────────────
# 节点7：teacher_review — Human-in-the-Loop 暂停点
# ──────────────────────────────────────────────────────────────

async def teacher_review_node(state: ExamState) -> dict:
    """
    Human-in-the-Loop 核心节点。

    interrupt(display_data) 做两件事：
        1. 把 display_data 暴露给外部（教师可通过 GET 接口读取）
        2. 冻结图执行，State 自动保存到 MemorySaver

    图在此暂停，直到教师通过 POST /confirm 传入 Command(resume=decision) 恢复。
    恢复后，interrupt() 的返回值就是 decision（teacher_decision 字段）。
    """
    display_data = {
        "submission_id":       state["submission_id"],
        "student_id":          state["student_id"],
        "pre_review_summary":  state.get("pre_review_summary", {}),
        "weak_points":         state.get("weak_points", []),
        "weak_points_summary": state.get("weak_points_summary", ""),
        "message":             "请检查 AI 预批改结果和知识薄弱点分析，确认无误后点击发布。",
    }

    # interrupt() 在此暂停图执行
    teacher_decision = interrupt(display_data)

    logger.info(
        "teacher_review.resumed",
        submission_id=state["submission_id"],
        action=teacher_decision.get("action", "unknown"),
    )

    return {"teacher_decision": teacher_decision}
```

**`display_data` 的用途**

`interrupt(display_data)` 中的 `display_data` 会作为图的"中断值"存入 MemorySaver。教师端通过 `GET /submissions/{id}/review` 读取图的当前 State（`graph.aget_state(config)`），从 State 中获取 `pre_review_summary` 和 `weak_points` 展示给教师。

实际上 `display_data` 里的数据和 State 里的字段有一定重复。直接读 State 是更规范的方式，`display_data` 更多是为了语义清晰——告诉维护者"这是暴露给教师看的数据"。

---

## 6.9.4 恢复流程（API 层实现）[¶](#694-api "Permanent link")

恢复逻辑在 `exam.py` 里，这里先理解核心调用：

```
# 教师 POST /confirm，传入 decision 后：
result = await _graph.ainvoke(
    Command(resume=decision),
    config={"configurable": {"thread_id": thread_id}},
)
```

`Command(resume=decision)` 不是从头执行图，而是：
1. 从 MemorySaver 加载 `thread_id` 对应的 State
2. 找到 `interrupt()` 调用的位置（`teacher_review_node`）
3. 让 `interrupt()` 返回 `decision`
4. 继续执行 `teacher_review_node` 后面的代码（`return {"teacher_decision": ...}`）
5. 沿图边继续：`apply_teacher_decision → publish_results → END`

---

## ✅ 验证（import 检查）[¶](#import "Permanent link")

```
conda activate edu_agent
python -c "
import sys
sys.path.insert(0, '.')
from dotenv import load_dotenv
load_dotenv('.env.local')

from backend.agents.exam.nodes import notify_teacher_node, teacher_review_node
print('notify_teacher_node import 成功')
print('teacher_review_node import 成功')
"
```

预期输出：

```
notify_teacher_node import 成功
teacher_review_node import 成功
```

---

## 章节总结[¶](#_3 "Permanent link")

- **`interrupt(value)`**：图在此处冻结，State 存入 MemorySaver，`ainvoke` 返回
- **`Command(resume=decision)`**：从 MemorySaver 恢复 State，`interrupt()` 返回 `decision`，图继续执行
- **不传 `interrupt_before`**：LangGraph 1.0 新写法，只在节点内调用 `interrupt()`
- **`notify_teacher` 与 `teacher_review` 职责清晰**：前者更新 DB 状态，后者专职 HitL 暂停

**下一节 `6.10 合并教师决策与发布`** 实现 `apply_teacher_decision_node` 和 `publish_results_node`，完成试卷批改的最后两步。
