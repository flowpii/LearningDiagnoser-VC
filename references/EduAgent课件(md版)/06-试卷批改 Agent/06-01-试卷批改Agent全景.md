---
title: 6.1 试卷批改 Agent 全景 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 06-01-试卷批改Agent全景.html
---

# 6.1 试卷批改 Agent 全景[¶](#61-agent "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解试卷批改 Agent 的整体流程和数据流转
- 掌握三轨并行批改的设计思路：客观题规则引擎、简答题 LLM、代码题 LLM
- 理解 Human-in-the-Loop（HitL）的核心机制：`interrupt()` 暂停图执行、`Command(resume=...)` 恢复

---

## 6.1.1 为什么需要 HitL[¶](#611-hitl "Permanent link")

AI 批改不能完全自动发布，原因有三：

1. **简答题有歧义**：学员用不同表述正确回答了同一个知识点，AI 有时会低估——这种边缘情况 AI 自己也不确定（`confidence < 0.7`），需要教师裁定。
2. **代码题无法自动运行**：代码批改只有 LLM 质量评估，教师需要人工确认分数是否合理。
3. **成绩有法律效力**：发布的分数是最终成绩，教师必须有最终确认权。

因此 Agent 的设计是：**AI 全自动批改 → 人工确认窗口 → 教师发布**。这条线用 LangGraph 的 `interrupt()` 机制实现。

---

## 6.1.2 完整数据流[¶](#612 "Permanent link")

```
学员提交 .docx
      │
      ▼
parse_word ──────── 解析 Word 文件，提取各题作答内容
      │
      ▼
load_questions_meta ─ 从 DB 加载题目元数据（类型/得分点/正确答案）
      │               与解析结果合并，得到 parsed_questions
      ▼
run_three_tracks ─── 三轨并行批改（asyncio.gather）
      │               ├─ 第一轨：客观题 → 规则引擎（精确比对）
      │               ├─ 第二轨：简答题 → Think Tool + LLM 语义评分
      │               └─ 第三轨：代码题 → LLM 代码质量评估（标记教师复核）
      ▼
aggregate_results ── 三轨结果合并 → 按题号排序 → 计算总分/需复核题数
      │
      ▼
analyze_weak_points  分析知识薄弱点
      │               ├─ 有 knowledge_tag → 直接聚合
      │               └─ 无标签题目 → LLM 推断知识点
      ▼
notify_teacher ───── 更新 DB 状态为 pending_review
      │
      ▼
teacher_review ───── [interrupt()] ← 图在此暂停，等待教师确认
      │               教师通过 POST /confirm 传入 Command(resume=decision) 恢复
      ▼
apply_teacher_decision ── approve → 直接采用 AI 分数
      │                   modify  → 按教师修改列表覆盖对应题目
      ▼
publish_results ──── 写入 exam_reviews + 更新 exam_submissions.status='published'
      │
      ▼
     END
```

整个图是\*\*线性链\*\*，没有条件分支。唯一的控制流复杂性来自第三步的三轨并行（`asyncio.gather`）和第七步的 `interrupt()` 暂停。

---

## 6.1.3 三轨并行设计[¶](#613 "Permanent link")

```
                    ┌─ 第一轨：规则引擎 ──────────────────────────────────┐
                    │   单选题/多选题/判断题                                │
run_three_tracks ──►│   标准化答案（大写去空格排序）→ 精确比对 → is_correct   ├──► asyncio.gather
                    │                                                      │
                    ├─ 第二轨：LLM 语义评分 ───────────────────────────────┤
                    │   简答题，每 3 题一组并行                              │
                    │   先 Think Tool 推理分析 → 再结构化评分               │
                    │                                                      │
                    └─ 第三轨：LLM 代码质量评估 ────────────────────────────┘
                        代码题，LLM 从5个维度评估代码质量，全部标记教师复核
```

三轨用 `asyncio.gather(return_exceptions=True)` 并行启动：哪轨失败不影响其他两轨，失败的那轨在 `aggregate_results` 阶段表现为空列表，教师可人工补充。

---

## 6.1.4 HitL 机制（interrupt / Command）[¶](#614-hitl-interrupt-command "Permanent link")

```
图执行到 teacher_review_node
      │
      ▼
  interrupt(display_data)   ← 图在此"冻结"，完整 State 保存到 MemorySaver
      │
      │  教师打开后台，读 GET /submissions/{id}/review
      │  看到 AI 预批改结果和薄弱点
      │  选择 approve 或 modify（附带修改列表）
      │
      ▼
  POST /confirm 传入 Command(resume=decision)
      │
      ▼
  图从 teacher_review_node 出口继续执行
  apply_teacher_decision → publish_results → END
```

这是 LangGraph 的标准 HitL 模式：
- **暂停**：`interrupt(value)` 把 `value` 作为"当前需要人工决策的数据"暴露出去，图自动保存状态并停止
- **恢复**：`graph.ainvoke(Command(resume=decision), config=config)` 让图从暂停点继续，`decision` 成为 `teacher_review_node` 的返回值

关键约束：**编译图时不传 `interrupt_before`**，只在节点内调用 `interrupt()`。这是 LangGraph 1.0 的新写法。

---

## 6.1.5 涉及的数据库表[¶](#615 "Permanent link")

| 表名 | 用途 |
| --- | --- |
| `exams` | 试卷基本信息 |
| `questions` | 试题列表（含 question\_type / correct\_answer / score） |
| `scoring_points` | 简答题得分点明细 |
| `exam_submissions` | 学员提交记录（状态流转：ai\_processing → pending\_review → published） |
| `exam_reviews` | 逐题批改结果（含 ai\_score / teacher\_score / final\_score） |

---

## 6.1.6 本章文件清单[¶](#616 "Permanent link")

| 文件 | 说明 |
| --- | --- |
| `backend/agents/exam/state.py` | ExamState + 5 个 Pydantic 子模型 |
| `backend/agents/exam/prompts.py` | 4 个 Prompt 模板 |
| `backend/agents/exam/nodes.py` | 9 个节点函数（含三轨批改内部辅助函数） |
| `backend/agents/exam/graph.py` | 图装配与编译 |
| `backend/api/v1/exam.py` | 6 个 HTTP 接口 |

---

## 章节总结[¶](#_2 "Permanent link")

- **三轨并行**：客观题（规则）、简答题（LLM + Think Tool）、代码题（LLM 质量评估）三路同时运行，互不阻塞
- **线性图 + 单个 interrupt**：图结构比 QA Agent 简单，复杂性集中在三轨批改逻辑和 HitL 暂停/恢复
- **HitL = interrupt() + Command(resume=...)**：节点内暂停，API 层恢复，State 由 MemorySaver 全程保存

**下一节 `6.2 State 与 Prompts`** 定义 ExamState 和5个子模型，以及4个 Prompt 模板。
