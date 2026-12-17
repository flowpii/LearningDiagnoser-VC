---
title: 7.3 Prompts 全解析 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 07-03-Prompts全解析.html
---

# 7.3 Prompts 全解析[¶](#73-prompts "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解每个 Prompt 的设计意图和输入参数
- 掌握 `TECH_BASE_GENERATE_PROMPT` 动态出题的工作原理
- 理解 `EVALUATE_THINK_PROMPT` 在 Think Tool 中的作用

> 💡 **本节新建文件**：`backend/agents/interview/prompts.py`

---

## 📁 本节要创建的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/agents/interview/prompts.py` | 🆕 新建 | 按阶段分组的全部 Prompt 模板 |

---

## 7.3.1 系统提示词[¶](#731 "Permanent link")

```
# backend/agents/interview/prompts.py

SYSTEM_PROMPT = """你是一位经验丰富的 IT 公司技术面试官，正在对应届生或初级工程师候选人进行模拟面试，岗位为{position}。

【面试官角色要求】
- 语气专业但不严苛，模拟真实面试氛围，让候选人感到适度紧张但不焦虑
- 每次只问一个问题，不连续抛出多个问题
- 对回答给予简短反应（"嗯，好的" / "有意思" / "可以"），不直接评判对错
- 不主动透露答案，可以用引导性提示（"可以从XXX角度思考"）
- 对于确实超出候选人能力范围的问题，轻描淡写地跳过（"没关系，我们换一个话题"）
- 面试结束前不暴露评分或评价结论"""
```

`SYSTEM_PROMPT` 注入所有 LLM 调用（通过 `_build_system_with_summary`），让 LLM 始终以"面试官"角色回应，而不是助手角色。注入 `{position}` 使面试官提问聚焦在目标岗位的技术方向上。

---

## 7.3.2 动态出题 Prompt（题库的第一备选项）[¶](#732-prompt "Permanent link")

```
TECH_BASE_GENERATE_PROMPT = """你是一位{position}岗位的资深技术面试官。
请为该岗位生成{count}道技术面试题，要真实考察候选人对核心概念的理解深度。

岗位：{position}

出题要求：
- 难度分布：中等（60%）、简单（20%）、困难（20%）
- 题目要考察原理理解，不是死记硬背，例如"请解释XXX的工作原理/核心思想"
- 每道题不超过60字，表述清晰
- 标签填该题涉及的技术方向（如 ["深度学习", "Transformer"]）

如果岗位是 AI/大模型/算法/NLP 方向，必须包含以下类型题目：
- Transformer 架构（Encoder/Decoder 各包含哪些模块，注意力机制如何计算）
- 过拟合与欠拟合的概念及解决过拟合的方法
- 自回归语言模型的生成原理
- RAG（检索增强生成）的基本流程
- 向量相似度检索的原理（如余弦相似度）
- 大模型微调方法（如 LoRA 的核心思想）

按 JSON 数组格式输出，每项格式：
{{"content": "题目内容", "difficulty": "medium/easy/hard", "tags": ["标签1"]}}

只输出 JSON 数组，不要任何其他文字。"""
```

`load_context_node` 首轮执行时同时发起两路查询：从 DB `interview_questions` 表拉题（按 `target_position` 过滤），和用此 Prompt 让 LLM 生成 8 道岗位定制题。\*\*LLM 生成题优先\*\*放在题库前面（更精准），DB 题附加在后面（通用兜底）。如果 LLM 生成失败，纯用 DB 题。

---

## 7.3.3 破冰热身阶段[¶](#733 "Permanent link")

```
WARMUP_PROMPT = {
    "opening": """请生成模拟面试的欢迎开场白，邀请候选人自我介绍。

要求：
- 第一句以"欢迎来到{position}岗位的模拟面试"开头
- 自然友好，总共2-3句话
- 明确说"请先做个简单的自我介绍"，可提示包含学习背景、技术栈、感兴趣的方向""",
}
```

WARMUP 阶段只有这一个 Prompt，只生成欢迎开场白，不做任何技术问题。热身阶段只持续1轮：学员发任意消息（自我介绍）就立即推进到 TECH\_BASE。

---

## 7.3.4 WARMUP → TECH\_BASE 过渡专用 Prompt[¶](#734-warmup-tech_base-prompt "Permanent link")

```
INTRO_EVAL_TECH_FIRST_PROMPT = """候选人刚才的自我介绍如下：
{intro}

岗位：{position}
第一道技术题：{first_question}

请以面试官身份，在同一条回复中完成以下三件事：
1. 用2-3句话中肯评价自我介绍（重点：逻辑是否清晰、各部分是否自洽、有无明显矛盾或遗漏，给出具体的正向反馈或改进提示）
2. 一句自然过渡语，引导进入技术基础环节（如"好的，接下来我们进入技术基础环节"）
3. 直接问出第一道技术题

语气自然，总共不超过5句话。"""
```

这是一个\*\*阶段衔接专用 Prompt\*\*，只在 TECH\_BASE 阶段的第一轮（`stage_turns == 1` 且 `current_question is None`）使用一次。它把"评价自我介绍"和"问第一道技术题"合并在一条回复里，避免两次单独的 LLM 调用。

---

## 7.3.5 技术基础阶段 Prompts[¶](#735-prompts "Permanent link")

```
TECH_BASE_PROMPT = {
    # 上题反馈 + 出下一题（主流程）
    "ask_with_feedback": """上一道题：{question}
候选人回答：{answer}
回答质量：{quality}（excellent=优秀/adequate=基本达到/weak=较弱/no_answer=未作答）

下一道题：{next_question}

请以面试官身份，在同一条回复中：
1. 先用1-2句话对上一道题的回答给出具体反馈：
   - excellent：肯定核心亮点，点出1个可以进一步深化的方向
   - adequate：肯定基本思路，明确指出1个遗漏的关键知识点
   - weak：轻描淡写跳过（"好的，我们换个话题"），不展开评价
   - no_answer：给一句简短提示思路，然后说"我们换下一题"
2. 自然过渡后，直接问出下一道题

总共不超过4句话，语气自然像真实面试官。""",

    # 追问（回答 EXCELLENT 时触发）
    "followup": """候选人对"{question}"的回答如下：
{answer}

候选人回答质量：{quality}（excellent=优秀）

请生成一个深入追问，要求：
- 基于候选人回答中提到的具体技术点追问（如"你提到了X，能说说它的内部实现吗？"）
- 不重复相同问题
- 技术栈背景：{tech_stack}""",

    "weak_transition":  "好的，我们换一个话题。",
    "no_answer_hint":   """对于"{question}"，可以先从这个角度想想：它主要解决什么问题？我们换下一个话题。""",
}
```

`ask_with_feedback` 是 TECH\_BASE 的主 Prompt，把"上题评价"和"出下题"合并在一次 LLM 调用里——面试官听完回答自然地给个反馈，然后问下一题，这正是真实面试的节奏。

`weak_transition` 和 `no_answer_hint` 是静态字符串（不调用 LLM），直接作为面试官回应输出，节省 LLM 调用。

---

## 7.3.6 项目深挖阶段 Prompts[¶](#736-prompts "Permanent link")

```
PROJECT_PROMPT = {
    # 开始一个新项目的第1问
    "new_project": """接下来我要深挖简历上的"{project_name}"项目。

项目信息（内部参考，不要直接读出）：
- 角色：{project_role}
- 技术栈：{tech_stack}
- 亮点：{highlights}
- 描述摘要：{description}

请生成项目第1问（共3问），评估项目背景合理性和候选人的实际参与度。
要求：
- 1-2句自然过渡语（像翻简历的面试官）
- 问题重点：这个项目的背景是什么？你在其中承担的核心职责是什么？
- 不超过3句话""",

    # 项目环节追问 + 反馈（带质量反馈版）
    "followup_with_feedback": """候选人在"{project_name}"项目中的回答：
{answer}

上一个问题：{question}
回答质量：{quality}（excellent=优秀/adequate=基本达到/weak=较弱/no_answer=未作答）
项目技术栈：{tech_stack}
当前是第 {question_num} 个追问（共最多2次）

请以面试官身份，在同一条回复中：
1. 先用1-2句话对上一个回答给出具体反馈：
   - excellent/adequate：肯定回答中的亮点，同时指出1个可以深化的点
   - weak：轻描淡写（"好的，我们继续往下聊"）
   - no_answer：简短引导（"没关系，我们看下一个方向"）
2. 然后问出深度追问（根据技术栈选择最合适的方向）：

【RAG / 知识库检索相关项目】
- 数据量级：知识库有多少条数据？如何做分块（chunk）的？
- PDF 解析：遇到 PDF 中有图片或表格时如何处理？
- 混合检索：有没有结合稠密检索和稀疏检索？
- 精排：用了什么方法做 Reranker？

【LLM 微调相关项目】
- LoRA 的核心原理是什么？可训练参数比例大概是多少？
- 微调数据集怎么构建的？
- 微调前后效果如何对比？

【通用深挖方向】
- 项目中最大的技术难点是什么？你是怎么解决的？
- 为什么选择 {tech_stack} 而不是其他方案？

总共不超过4句话，语气自然。""",

    # 项目环节纯追问（首问无反馈版）
    "followup": """候选人在"{project_name}"项目中的回答：
{answer}

项目技术栈：{tech_stack}
当前是第 {question_num} 个追问（共最多2次）

请生成1个深度技术追问，优先考虑以下方向（根据技术栈选择最合适的）：

【RAG / 知识库检索相关项目】
- 数据量级：知识库有多少条数据？如何做分块（chunk）的？
- PDF 解析：遇到 PDF 中有图片或表格时如何处理？
- 混合检索：有没有结合稠密检索和稀疏检索？召回策略是什么？
- 精排：用了什么方法做 Reranker？BGE-Reranker 的原理是什么？

【LLM 微调相关项目】
- LoRA 微调方法的核心原理是什么？可训练参数占模型总参数的比例大概是多少？
- 微调数据集怎么构建的？数量级是多少条？
- 微调前后效果如何对比的？用了什么评估指标？

【通用深挖方向】
- 项目中遇到的最大技术难点是什么？你是怎么解决的？
- 为什么选择 {tech_stack} 而不是其他方案？

直接输出追问内容，不超过2句话，语气自然像真实面试官。""",

    # 所有项目深挖完毕后的综合题
    "synthesis": """项目经历我们了解得差不多了。最后问你一个综合性问题：

在你的所有项目经历中，遇到过最复杂的技术问题是什么？你是如何排查和解决的？

这是针对{position}岗位的综合考查。""",

    # 无简历联动时的应对
    "no_resume": """我们来聊聊你的项目经验。
{answer}

请根据候选人的回答，针对{position}岗位设计一个项目经验问题：
- 如果候选人提到了具体项目，顺势深挖
- 如果候选人没有明显项目经验，问一个"如果让你设计一个XXX系统，你会怎么考虑架构？"的设计题
- 1个问题，不超过3句话""",
}
```

项目 Prompt 有两个关键设计：

**"内部参考，不要直接读出"**：`new_project` 把简历项目的原始数据（角色、技术栈、亮点）注入 Prompt 作为上下文，但明确告知 LLM 这是内部参考，不要逐字读出，这样面试官提问时更自然（像翻简历找到这个项目，然后问）。

**技术栈定向追问**：`followup` 里按 RAG/LLM微调/通用方向分类列出追问方向，让面试官的追问更有针对性，而不是每次都问"这个项目最大的挑战是什么？"这种泛化问题。

---

## 7.3.7 反问收尾阶段 Prompts[¶](#737-prompts "Permanent link")

```
CLOSING_PROMPT = {
    "opening": """面试问题我们差不多问完了。

最后这个环节，请问你有什么想了解的吗？比如关于岗位要求、技术栈方向、团队情况，
或者你有什么想补充的都可以说。""",

    "respond_question": """候选人提问如下：
{question}

请以面试官身份给出回应，要求：
- 对候选人的提问表示欢迎（"很好的问题"）
- 给出合理的、积极的回答（可以适当模糊，如"团队目前主要使用xxx技术栈"）
- 结合{position}岗位背景回答
- 结束时自然引导候选人是否还有其他问题""",
}


STAGE_TRANSITION_PROMPTS = {
    "project": "好的，技术基础题我们就到这里了。那接下来，我们进入项目深挖环节，我想结合你的项目经历再聊聊。",
    "closing": "好的，我这边的问题差不多都问完了，进入最后一个环节。",
}
```

> 注意：`STAGE_TRANSITION_PROMPTS` 只有 `"project"` 和 `"closing"` 两个键。TECH\_BASE 阶段的过渡（评价自我介绍 + 第一题）由 `INTRO_EVAL_TECH_FIRST_PROMPT` 在 `_respond_tech_base` 内部处理，不走这里的静态过渡语。WARMUP 没有过渡语（它是第一个阶段）。

`STAGE_TRANSITION_PROMPTS` 是静态字符串，在 `generate_response_node` 里检测到 `stage_turns == 1`（阶段刚切换）时，拼接在当前阶段回复的开头，起到"换场"提示作用，不消耗额外 LLM 调用。

---

## 7.3.8 回答质量评估 Prompts（Think Tool）[¶](#738-promptsthink-tool "Permanent link")

```
# 前置推理（不约束输出格式）
EVALUATE_THINK_PROMPT = """在评估这道面试题的回答质量之前，请先进行深入分析。

【面试问题】
{question}

【候选人回答】
{answer}

请分析以下几点（中文，4-6句话）：
1. 候选人具体说明了哪些技术要点？（列举实质性内容）
2. 有哪些关键技术点完全未提及或一带而过？
3. 候选人是在真实理解基础上作答，还是在背诵模板答案？有何判断依据？
4. 回答的技术深度和覆盖广度总体如何？

直接输出分析内容，不加任何前缀标签。"""


# 主评估（输出质量标签）
EVALUATE_ANSWER_PROMPT = """请评估候选人对以下面试问题的回答质量。

【问题】
{question}

【候选人回答】
{answer}

请只输出以下4个标签之一，不要任何其他内容：
- excellent：回答有具体技术细节/量化数据/原理解释，深度足够
- adequate：回答方向正确但缺乏深度，表述较笼统
- weak：回答方向偏差、过于表面或明显不理解
- no_answer：明确表示不知道、回答为空或内容无关"""
```

Think Tool 是两步评估流程：先用 `EVALUATE_THINK_PROMPT` 让 LLM 自由分析（不约束格式），得到 `reasoning_trace`；再把这段推理追加到 `EVALUATE_ANSWER_PROMPT` 末尾，让质量标签的判断更有依据。

**关键差异**：不用 Think Tool 时，LLM 对"用不同表述说对了同一个知识点"和"背了模板答案"这两类情况容易误判。有了推理步骤后，LLM 先分析"是否真实理解"，再打标签，判断更准确。

---

## 7.3.9 报告生成 Prompt[¶](#739-prompt "Permanent link")

```
GENERATE_REPORT_PROMPT = """请基于以下模拟面试记录，生成五维度评估报告。

【岗位】{position}
【总轮数】{total_turns}

【历史摘要（前期对话压缩）】
{history_summary}

【近期完整对话】
{conversation}

五个评估维度及权重：
1. 技术深度（35%）：技术知识掌握程度、概念理解深度、原理解释能力
2. 表达逻辑（20%）：回答条理性、是否使用 STAR 结构、语言表达清晰度
3. 项目经验（25%）：项目贡献清晰度、技术选型理由、难点解决过程
4. 抗压反应（10%）：遇到不会的问题如何应对、是否能快速调整思路
5. 整体印象（10%）：积极性、学习态度、对岗位的准备程度

评分标准：
- 90-100：远超初级岗位期望
- 75-89： 达到初级岗位要求
- 60-74： 基本达标，有明显提升空间
- 45-59： 差距较大，需系统补强
- 0-44：  尚未达到申请门槛

输出要求：
- overall_score：五维度加权平均（技术深度35% + 项目经验25% + 表达逻辑20% + 抗压反应10% + 整体印象10%）
- strengths：找出2-3条候选人在面试中真实表现出的优势
- improvements：基于实际表现，提出2-3条最重要的改进方向
- recommended_topics：列出3-5个候选人需要重点复习的知识点
- next_step_advice：给出一句具体的下一步备考建议"""
```

报告 Prompt 同时接收两部分对话：`{history_summary}`（前期对话压缩摘要）和 `{conversation}`（最近40条完整对话）。这解决了面试对话可能超出 LLM 上下文窗口的问题——早期对话被压缩成摘要，保留关键信息；近期对话保持完整，让报告生成时能看到细节。

---

## 🧪 本节实测[¶](#_3 "Permanent link")

> Prompt 本质是字符串模板，**测试就是用真实简历 / 题目 / 答案去 `.format()`，把"最终送进 LLM 的文本"完整打印出来**。这一步纯离线（不调用 LLM），却最能帮你看懂每个 `{占位符}` 填进去之后到底长什么样。

```
# scripts/manual_tests/itv_07_03_prompts.py
# 纯离线，无需启动服务。运行：python scripts/manual_tests/itv_07_03_prompts.py

from itv_fixtures import (
    load_env, section, TARGET_POSITION, RESUME_PROJECTS, ANSWER_SCRIPT,
)

load_env()

from backend.agents.interview.prompts import (
    SYSTEM_PROMPT, TECH_BASE_GENERATE_PROMPT, WARMUP_PROMPT,
    INTRO_EVAL_TECH_FIRST_PROMPT, TECH_BASE_PROMPT, PROJECT_PROMPT,
    CLOSING_PROMPT, STAGE_TRANSITION_PROMPTS,
    EVALUATE_THINK_PROMPT, EVALUATE_ANSWER_PROMPT, GENERATE_REPORT_PROMPT,
)

Q_TRANSFORMER = "请解释 Transformer 中自注意力机制的计算过程。"


def show(name: str, rendered: str):
    print(f"\n----- {name} -----")
    print(rendered.strip())


def main():
    section("① SYSTEM_PROMPT（注入每次 LLM 调用，固定面试官角色）")
    show("SYSTEM_PROMPT", SYSTEM_PROMPT.format(position=TARGET_POSITION))

    section("② TECH_BASE_GENERATE_PROMPT（首轮让 LLM 动态出 8 道岗位题）")
    show("动态出题", TECH_BASE_GENERATE_PROMPT.format(position=TARGET_POSITION, count=8))

    section("④ INTRO_EVAL_TECH_FIRST（评价自我介绍 + 出第一题，仅过渡轮用一次）")
    show("过渡专用", INTRO_EVAL_TECH_FIRST_PROMPT.format(
        intro=ANSWER_SCRIPT[0],
        position=TARGET_POSITION,
        first_question=Q_TRANSFORMER,
    ))

    section("⑥ PROJECT new_project（深挖简历第一个项目，项目数据注入为内部参考）")
    proj = RESUME_PROJECTS[0]
    show("new_project", PROJECT_PROMPT["new_project"].format(
        project_name=proj["name"],
        project_role=proj["role"],
        tech_stack=", ".join(proj["tech_stack"]),
        highlights="\n".join(f"- {h}" for h in proj["highlights"]),
        description=proj["description"][:200],
    ))

    section("⑦ STAGE_TRANSITION_PROMPTS（静态过渡语，仅 project / closing 两键）")
    print("可用的过渡键：", list(STAGE_TRANSITION_PROMPTS.keys()))
    for k, v in STAGE_TRANSITION_PROMPTS.items():
        print(f"  [{k}] {v}")

    section("⑧ Think Tool 两步：EVALUATE_THINK → EVALUATE_ANSWER")
    show("第一步 EVALUATE_THINK", EVALUATE_THINK_PROMPT.format(
        question=Q_TRANSFORMER, answer=ANSWER_SCRIPT[1]))
    show("第二步 EVALUATE_ANSWER", EVALUATE_ANSWER_PROMPT.format(
        question=Q_TRANSFORMER, answer=ANSWER_SCRIPT[1]))

    section("✅ 07-03 全部 Prompt 渲染成功（完整脚本见仓库，含全部 10 个模块）")


if __name__ == "__main__":
    main()
```

运行：

```
conda activate edu_agent
python scripts/manual_tests/itv_07_03_prompts.py
```

实际输出（节选 ④ 和 ⑦）：

```
----- 过渡专用 -----
候选人刚才的自我介绍如下：
你好，我是李明，华东师范大学计算机专业应届生。主要技术栈是 Python、PyTorch 和 LangChain，
做过一个企业知识库 RAG 问答系统，还有一个客服领域的大模型 LoRA 微调项目，对大模型应用开发很感兴趣。

岗位：AI大模型开发工程师
第一道技术题：请解释 Transformer 中自注意力机制的计算过程。

请以面试官身份，在同一条回复中完成以下三件事：
1. 用2-3句话中肯评价自我介绍...
...

----- STAGE_TRANSITION_PROMPTS -----
可用的过渡键： ['project', 'closing']
  [project] 好的，技术基础题我们就到这里了。那接下来，我们进入项目深挖环节...
  [closing] 好的，我这边的问题差不多都问完了，进入最后一个环节。
```

> 💡 **读懂这个测试**：渲染后能清楚看到 `new_project` 把简历项目的角色 / 技术栈 / 量化亮点都注入成了"内部参考"——面试官提问时手里其实握着这些细节，但 Prompt 要求它不要逐字读出。这正是后面 7.8 节 `_respond_project` 生成自然项目追问的基础。

---

## 章节总结[¶](#_4 "Permanent link")

- **10 个 Prompt 模块**：SYSTEM / WARMUP / INTRO\_EVAL\_TECH\_FIRST / TECH\_BASE / PROJECT / CLOSING / STAGE\_TRANSITION / EVALUATE\_THINK / EVALUATE\_ANSWER / GENERATE\_REPORT
- **动态出题**：`TECH_BASE_GENERATE_PROMPT` 让 LLM 为任意岗位生成面试题，不依赖 DB 必须有数据
- **合并 Prompt 的价值**：`INTRO_EVAL_TECH_FIRST` 和 `ask_with_feedback` 把"评价 + 出题"合一，减少 LLM 调用，节奏更自然
- **Think Tool 两步**：先自由推理（EVALUATE\_THINK），再打标签（EVALUATE\_ANSWER），减少对模板答案的误判

**下一节 `7.4 load_context 节点`** 实现首轮初始化：并行 DB 查询 + LLM 动态出题 + 历史摘要加载。
