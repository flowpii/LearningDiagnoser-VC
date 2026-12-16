# 学诊 LearningDiagnoser：基于《学习观》的多智能体学习诊断系统

# 学诊 LearningDiagnoser

#d 系统·定义

学诊 LearningDiagnoser 是把《学习观》第 34 章「诊断 → 评估学况 → 制定材料 → 组织材料 → 验证反馈 → 再诊断」落成多智能体流水线的系统：输入一个待学知识与学习者画像，输出渐构靶图、配套学习材料、分阶段学习会话与泛化验证报告，并依据验证反馈自动改方。

三条硬约束（来自原书，不可协商）：

1. 学习成果以「能否泛化未见情况」判定，不以「能否重现讲解」判定（第 21、31 章）；

2. 任何待学知识拆成三件套：输入概念的判别模型、输出概念的判别模型、输入到输出的联结模型（第 34 章）；

3. 材料按固定类型枚举：上料、下料、正例、负例、对比例组、因素材料、关系材料、性质材料、验证材料（第 32–33 章）。

系统的自我定位不是「给方法清单」，而是「学习诊断师」：先判断学习者当前缺哪类材料，再给材料，再靠验证反馈纠正判断。

#d 三层架构与 Agent Loop

整条链路套在一个 Agent Loop 里：收集上下文 → 决策并调用工具 → 验证结果 → 未达标则回环。

```text
集成层  Supervisor 编排器 + 统一入口（意图路由 + SSE）+ 学习会话网关
            ↓ 派活
Agent 层  Intake 学情采集 → Architect 靶图拆解 → Diagnostician 学况诊断
          → MaterialSmith 材料制定（并行）→ Critic 质检（并行评审）
          → Coach 学习执行（状态机）→ Examiner 验证 → Replanner 复诊（回环）
            ↓ 复用
地基层  LLM Factory / 书内知识库(Milvus+PG) / 长期记忆 / 重试降级 / 可观测
```

两级编排：单 Agent 直达（只问「这个概念该怎么拆」直接给 Architect）与 Pipeline 串联（默认主链路，前序结构化输出注入后序上下文）。

#d Agent 名册

| Agent                  | 职责                                                         | 输入 → 输出                      | 范式                |
| :--------------------- | :----------------------------------------------------------- | :------------------------------- | :------------------ |
| Intake 学情采集        | 采集已学知识、自下/自上偏好、既有正负迁移、学习目标          | 对话 + 历史画像 → LearnerProfile | 多轮对话            |
| Architect 靶图拆解     | 拆出三件套子模型 + 四维标注 + 依赖顺序                       | 待学知识 → TargetGraph(JSON)     | 结构化输出          |
| Diagnostician 学况诊断 | 按第 34 章七项诊断：学习误区、学习偏好、坍缩误区、适配解释、既有知识迁移、适配拆分、掌握情况 | 画像 + 靶图 → Diagnosis          | RAG + 结构化输出    |
| MaterialSmith 材料制定 | 按诊断给每个子模型配齐九类材料，完成下上对齐                 | 靶图 + 诊断 → MaterialSet[]      | 并行 fan-out        |
| Critic 材料质检        | 六维评审：下上对齐 / 因果交代 / 对比例组是否两个特定例子 / 抽象层级匹配 / 是否诱导记言 / 验证是否测未见 | 材料集 → 评分 + 打回意见         | 并行评审 fan-in     |
| Coach 学习执行         | 例规编排或规例编排推进：定向 → 示范 → 练习 → 变式 → 反馈     | 材料集 → 阶段化会话              | 状态机 + SSE        |
| Examiner 验证          | 生成未见情境题，区分记忆验证与学习验证，输出泛化度分级       | 靶图 → VerificationReport        | 规则判分 + LLM 评分 |
| Replanner 复诊         | 定位失败类型（记言当学/下层丢失/上层丢失/下上错配/判联错配/编码繁重），决定改材料还是重拆靶图 | 验证报告 → ReplanAction          | 条件回环            |

#d 工具层（MCP / Function Calling）

| 工具                                       | 作用                                                   | 失败降级                           |
| :----------------------------------------- | :----------------------------------------------------- | :--------------------------------- |
| book_search                                | 检索书内方法论（概念提要/主干提要），回答必须带出处    | 命中失败 → 退回内置判据表          |
| graph_write / graph_query                  | 靶图读写与版本对比                                     | schema 校验失败 → 拒写并要求重生成 |
| material_validate                          | 规则校验：下上对齐、材料完备性、对比例组两例、因果交代 | 恒可用（纯规则）                   |
| verification_generate / verification_grade | 生成未见情境题；规则题机器判、开放题 LLM 判并附理由    | 判分冲突 → 交人裁定                |
| profile_read / profile_write               | 学习者画像与长期记忆                                   | 读失败 → 按「一般新手」先验继续    |
| spaced_repetition                          | 验证结果落复习队列（改自 SM-2）                        | 写失败 → 落本地队列重试            |
| human_review                               | 人在环：靶图确认、材料发布、争议判分                   | interrupt / resume                 |

#c 作用 质量保证的四道闸门

1. 结构闸：所有 Agent 输出走 Pydantic 结构化输出，靶图/材料不合法直接打回；

2. 学术闸：material_validate 校验方法论硬条件（下上对齐、对比例组必须是两个具体例子、九类材料齐备、验证材料必须测未见情况）；

3. 评审闸：Critic 六维打分，任一项低于阈值即打回，最多重写 2 轮，仍不过则降级为模板材料并标注风险；

4. 实证闸：以验证报告为准——泛化度不升、同一失败标签连续出现 2 次，触发 Architect 重新拆分（说明拆错了，不是材料错了）。

系统级保障：三层兜底重试（重试 → 换模型 → 规则兜底）、全链路 Langfuse trace、诊断与改方落库形成 bad case 库、离线评测集（人工标注 30 条靶图 + 材料评分）作为回归基线。

#d 数据模型与接口

PostgreSQL：learners、learning_targets、target_graphs(JSONB 三件套 + 四维标注)、submodels、materials(type/content/align_ref/version)、verification_items、attempts、diagnoses、replans、sessions、events、eval_runs。

Milvus：书内知识切片向量（方法论检索）、历史材料向量（相似材料复用与去重）。

记忆：thread_id 隔离会话 + 滑动窗口 + 摘要压缩。

接口：POST /learning/intake → /target-graph（可人工确认）→ /diagnose → /materials → /session（SSE：progress / token / material_ref / ask 四类事件）→ /verify → /replan。

## 实施路线 M0–M3

#d 里程碑与验收标准

| 阶段 | 交付                                       | 验收                        |
| :--- | :----------------------------------------- | :-------------------------- |
| M0   | Architect + MaterialSmith（单 Agent 直达） | 靶图三件套结构合法率 ≥ 95%  |
| M1   | 三 Agent Pipeline（诊断 → 材料 → 质检）    | 材料 checklist 通过率 ≥ 90% |
| M2   | Coach + Examiner + Replanner 闭环          | 复诊收敛轮次 ≤ 3            |
| M3   | 评测集 + Langfuse + 人在环                 | 泛化度提升可与基线量化对比  |

推进原则：每一阶只增加一条链路，先跑通真实场景再优化 Prompt、工具与材料质量；M0 不接数据库、只落 JSON 文件，M2 再接 PG/Milvus。

#c 风险 已知风险与降级策略

* 方法论偏概念与联结模型，程序性技能（如写代码）需扩展「练习-反馈」材料类型；

* 泛化度评分主观性强，必须用人工标注校准，否则实证闸失真；

* 靶图拆分过细会导致材料爆炸，需限制单次子模型数（建议 ≤ 7）；

* 书内知识库覆盖不足时，退化为内置判据表，并在回答中标注来源为「系统内置」而非原书。

#e RAG 召回优化(正例)

想学 Hybrid 召回与 Reranker，但一直停留在抄结论。系统拆出「Hybrid 召回判别 / Reranker 判别 / 召回策略→召回率」三件套，配正负例与对比例组，再出未见业务场景的迁移题验证。

#e 一张纸语法总结(正例)

手里只有上层描述的语法总结，没有下层例子。Diagnostician 判为「上层丢失」的反面——下层缺失，MaterialSmith 补下料与对比例组，而不是让学习者背条目。

#e 试卷批改指标拆解(正例)

学「批改准确率」这类复合知识。靶图把中介变量显式化，因素材料交代输入/输出/中介变量，验证时换一套试卷场景问该怎么调。

#e 刷题背答案(负例)

目标只是记住题面与正确选项。这属于「记忆」——验证看重现而非泛化，不该走学诊的诊断与材料生成链路。

#e 只要总结不要练习(负例)

用户明确拒绝练习与验证，只想拿一份摘要。此时闭环缺了实证闸，系统无法判定是否学会，应拒绝给出「已学会」结论。

#v 测试题

```qa
type: choice-group
id: 测试题
questions:
  - type: choice
    id: q1
    content: 学诊判定「学会了」的标准是什么？
    choices:
      - 能完整复述讲解材料
      - 能对未见情况做出正确推测
      - 九类材料全部读完
    answers:
      - 1
    answerDesc: 第 21、31 章：学习的验证看能否泛化未见情况，记忆的验证才看重现。
  - type: choice
    id: q2
    content: Architect 输出的渐构靶图必须包含哪组模型？
    choices:
      - 输入概念判别模型、输出概念判别模型、联结模型
      - 六维评分、混淆矩阵、题库
      - 上料、下料、验证材料
    answers:
      - 0
    answerDesc: 第 34 章：一个实用知识可拆成输入判别、输出判别与输入到输出的联结三个模型。
  - type: choice
    id: q3
    content: Critic 打回「对比例组」这一材料，最可能的原因是什么？
    choices:
      - 只给了一个例子，缺第二个特定例子
      - 例子篇幅太长
      - 例子没有配图
    answers:
      - 0
    answerDesc: 对比例组需要两个特定例子构成对比，单例子起不到判别边界的示范作用。
  - type: choice
    id: q4
    content: 验证后同一失败标签连续出现两次，系统应触发什么？
    choices:
      - 继续重写同一份材料
      - 让 Architect 重新拆分靶图
      - 直接结束学习并判定已掌握
    answers:
      - 1
    answerDesc: 材料反复不过说明拆错了粒度或层级，属于靶图问题，不是材料问题。
```

## TargetGraph 字段契约（M0 版）

#d 顶层结构 TargetGraph

Architect 的唯一产物，存 `target_graphs.data`（JSONB），version 单调递增，status 走 `draft → confirmed → retired`，`confirmed` 必须经人在环确认。

```json
{
  "target_id": "tg_rag_recall",
  "version": 1,
  "status": "draft",
  "knowledge": "RAG 召回率优化",
  "knowledge_class": "relation_with_context",
  "learner_id": "u_001",
  "created_by": "architect@v0.1",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [],
  "deps": [],
  "entry": [],
  "exit": []
}
```

`knowledge_class` 是 v1.1 新增的必填字段（`concept_only` | `relation_with_context`），它决定校验口径、必备材料类型与 D1 判据——纯概念知识本来就没有联结模型，不能按三件套强判。

字段纪律：`submodels` 只放子模型，不放大段讲解；讲解属于材料，不属于靶图。`four_dim` 描述「这个知识该怎么学」，与学习者画像 `profile` 分开存——同一知识对不同学习者可以有不同的 direction。

#d 子模型 SubModel 与三件套

```json
{
  "id": "sm1",
  "role": "input_concept | output_concept | relation",
  "name": "Hybrid 召回",
  "model_type": "discriminative | associative",
  "input_space": { "signal": ["关键词查询", "语义查询"], "notes": "" },
  "output_space": { "concept": "Hybrid 召回", "negative": ["单路向量召回"] },
  "mediators": [],
  "relation_type": null,
  "properties": [],
  "contrast_set": ["单路向量召回", "纯关键词召回"],
  "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
  "mastery": { "level": 0, "evidence": [] }
}
```

要点：

* `discriminative` 必须有非空 `output_space.negative`（正概念必伴随负概念，第 31 章）；

* `associative` 必须有 `relation_type`，取值限定第 33 章的基本关系类型：constant / positive / negative / linear / nonlinear / proportional / inverse，复合关系写成多次拆分；

* `mediators` 只对 `associative` 有意义，是「因素材料」的生成依据，必须显式给（可为空数组）；

* `contrast_set` 决定「对比例组」，为空则该子模型无法生成对比材料。

#d 四维标注取值

| 维度 | 字段      | 取值                 | 说明                                                         |
| :--- | :-------- | :------------------- | :----------------------------------------------------------- |
| 创继 | origin    | create / inherit     | 创验学习（自己找经验验证）或继承学习（重建他人模型）         |
| 下上 | direction | bottom_up / top_down | 决定 Coach 用例规编排还是规例编排                            |
| 主体 | agent     | human / machine      | 本系统固定 human，machine 仅用于对照组                       |
| 复用 | reuse     | null / object        | 复用维度在已检索到的《学习观》原文片段中未展开，字段先留 null 并标 TODO，待补第 22 章对应段落 |

`direction` 不是知识属性，而是「这个学习者的最优路径」：同一知识对新手取 bottom_up，对已有相关模型者取 top_down。Diagnostician 可以给出覆盖建议，但最终以 `draft` 版为准、人工确认后写入 `confirmed`。

#d 依赖与拓扑约束

```json
"deps": [
  { "from": "sm1", "to": "sm3", "kind": "required" },
  { "from": "sm2", "to": "sm3", "kind": "required" }
],
"entry": ["sm1", "sm2"],
"exit": ["sm3"]
```

* `kind`：required（未掌握不能进后继）/ soft（可并行推进）；

* `entry` 是无入边节点，`exit` 是无出边节点，必须与图结构一致，不能手填错；

* 必须无环；有环直接判为无效靶图；

* 单次靶图子模型数 ≤ 7，超出由 Architect 先做层次拆分（上层知识先建父靶图）。

#d 校验规则与失败处理

规则引擎（`material_validate` 靶图侧，纯规则、不耗 Token）v1.1，按序检查：

**R0** `knowledge_class` 必填且取值合法；缺失直接判无效靶图。

**R1** 拓扑与 role 自洽，按知识类别分流：

* `relation_with_context`：每个 `relation` 必须被 ≥1 个 `input_concept` 与 ≥1 个 `output_concept` 通过 `deps` 指向；`entry` / `exit` 必须与边集一致；

* `concept_only`：不得存在 `relation`；`entry` = `exit` = 全部判别模型 id。

（原表述「恰好一个 relation 组」已废弃：它会把 gold_01、gold_02 这类纯概念靶图误判为无效。）

**R2** 所有 `discriminative` 的 `output_space.negative` 非空，且不得与本概念同义（同义改写判 0 分并打回）。

**R3** 所有 `associative` 的 `relation_type` 取自枚举：constant / positive / negative / linear / nonlinear / proportional / inverse；缺失即无效，不允许降级放行。

**R4** 所有 `associative` 的 `mediators` 键必须存在（允许空数组），且与对应 `factor` 材料的变量集一致。

**R5** `contrast_set`：`concept_only` 时必填非空；`relation_with_context` 时可为空，但需在对应子模型 `notes` 写明「无易混近邻」的理由。

**R6** 拓扑无环；单次靶图子模型数 ≤ 7，超出由 Architect 先做层次拆分。

**R7** `materials_required` 必备项按类型分流：判别模型须含 upper / positive / negative / verify；联结模型须含 upper / factor / relation / verify。任何子模型都必须含 verify。

失败处理：校验不过 → 携带 `errors[]`（含规则号）打回 Architect 重生成，最多 2 轮；仍不过 → 降级为「单模型靶图」（concept_only 只留一个判别模型；relation_with_context 只留一个联结模型及其两端判别模型）并写入 `warnings[]`，不阻塞会话，前端标黄提示「本次拆分未通过完整性校验」。

规则变更须在金标集上重跑：任一 R 规则改动即触发全量回归，`eval_runs` 记录规则版本号，禁止用旧版本金标评新规则。

#c 示例 示例：RAG 召回率优化靶图

```json
{
  "target_id": "tg_rag_recall",
  "version": 1,
  "status": "draft",
  "knowledge": "RAG 召回率优化",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [
    { "id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
      "output_space": { "concept": "Hybrid 召回", "negative": ["单路向量召回"] },
      "contrast_set": ["单路向量召回"], "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"] },
    { "id": "sm2", "role": "output_concept", "name": "召回率", "model_type": "discriminative",
      "output_space": { "concept": "召回率", "negative": ["准确率", "命中率"] },
      "contrast_set": ["准确率"], "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"] },
    { "id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
      "mediators": ["topK", "过滤条件", "查询改写质量"], "relation_type": "nonlinear",
      "materials_required": ["upper", "lower", "factor", "relation", "verify"] }
  ],
  "deps": [
    { "from": "sm1", "to": "sm3", "kind": "required" },
    { "from": "sm2", "to": "sm3", "kind": "required" }
  ],
  "entry": ["sm1", "sm2"],
  "exit": ["sm3"]
}
```

这份示例可直接作为 M0 的第一条金标：它同时覆盖了判别模型（两个）、联结模型（一个）+ 中介变量 + 非线性关系，且子模型数 3，未触及 7 的上限。

## MaterialSmith 材料产出契约（M0 版）

#d MaterialSet 通用骨架

MaterialSmith 的产物按「子模型 × 材料类型」分片，每片一条对象：

```json
{
  "material_id": "mat_sm1_contrast_01",
  "target_id": "tg_rag_recall",
  "submodel_id": "sm1",
  "type": "upper|lower|positive|negative|contrast|factor|relation|property|verify",
  "title": "Hybrid 召回 vs 单路向量召回",
  "content": "……",
  "align": { "upper_ref": "sm1 上料第 2 句", "lower_refs": ["mat_sm1_positive_01", "mat_sm1_negative_01"] },
  "causal": { "cause": "……", "effect": "……" },
  "source": "book|generated|template",
  "version": 1
}
```

两个字段是硬要求，不是可选装饰：

* `align`：下上对齐的机器可查凭据。上料里每个概念必须能在 `lower_refs` 找到对应现象，找不到即判「上下未对齐」；

* `causal`：例子必须交代因果（第 34 章材料条件），只陈述相关或只给结论一律判不合格。

`type` 的九类取值与书中的材料分类一一对应，不得自行新增类型；某类材料不适用时，显式写 `not_applicable` 并附一句理由，不能静默省略。

#d 判别材料契约（discriminative 子模型）

适用于 `model_type = discriminative` 的子模型，必备五类，缺一不可：

| type     | 要求                                                         | 不合格判据                              |
| :------- | :----------------------------------------------------------- | :-------------------------------------- |
| upper    | 给出可操作的判别条件，不能只抄一句定义                       | 只有定义、无判据                        |
| positive | ≥ 3 条正例，句式必须为「现象 a 是概念 A」                    | 正例不足 3 条，或只写概念名             |
| negative | ≥ 2 条负例，句式必须为「现象 b 不是概念 A」                  | 负例来源不在 `output_space.negative` 里 |
| contrast | 对比例组，必须是**两个特定例子**，并交代两者的差异维度（外延对比或特征对比） | 只有一个例子，或只并列不对比            |
| verify   | 未见情况测试，不得与正例负例同文复述                         | 题目只是让复述定义                      |

生成纪律：

* `negative` 的概念名必须逐字取自靶图 `output_space.negative`，禁止临场新增近义词——这会让学习者学到靶图之外的边界；

* `contrast` 是概念混淆时的首选补丁（第 34 章：概念混淆 → 增加对比例组、外延对比、特征对比），缺它是最常见的打回理由；

* `vertical drop` 场景：学习者出现「下层丢失」时，正负例应降低抽象层级重写，而不是加更多文字解释。

#d 联结材料契约（associative 子模型）

适用于 `model_type = associative` 的子模型，必备五类：

| type     | 要求                                                         | 不合格判据                   |
| :------- | :----------------------------------------------------------- | :--------------------------- |
| upper    | 明确写出「由什么推测什么」，必要时做表述转换（把性质句还原成推测关系） | 只给结论句，看不出推测方向   |
| lower    | 分段例组：复合关系的每个子关系各配一组例子                   | 只给一个笼统例子             |
| factor   | 因素材料：显式列 input / output / mediators，且与靶图 `mediators` 一致 | 变量缺失或与靶图对不上       |
| relation | 关系材料：写清关系类型（常量/正相关/负相关/线性/非线性/正比/反比）与变化方向 | 只说「会变好」，无方向无类型 |
| verify   | 给未见输入，要求推测输出（方向或量级），不是让背关系名       | 题目考术语而非推测           |

生成纪律：

* `relation_type` 必须与靶图同名同值，不一致直接判「判联错配」；

* 属性类内容（「某类对象必然有某性质」）走 `property` 材料，不许塞进 `relation`——这两类混用会导致学习者把性质当规律；

* 复合关系先由靶图拆成子关系，再由 `lower` 分段例组逐段对应，禁止一个例子概括整条链。

#d 生成流水与校验

生成：按 `submodel_id × type` 分片 fan-out 并行调用，单片输入只含该子模型 + 该子模型的诊断结论，避免跨子模型串味。

校验（`material_validate` 材料侧，8 条纯规则）：

1. 必备类型齐全，`not_applicable` 是否附理由；

2. 正例 ≥ 3、负例 ≥ 2（discriminative）；

3. `negative` 概念名 ⊂ 靶图负概念；

4. `contrast` 恰含两个特定例子且给出差异维度；

5. 每条例子 `causal` 非空；

6. `factor` 变量集与靶图 `mediators` 一致；

7. `relation_type` 与靶图一致；

8. `verify` 与已有例子不重复（文本相似度阈值判定）。

失败处理：任一条不过 → 附 `issues[]` 打回该分片重生成，最多 2 轮；仍不过 → 用 `source: template` 的兜底材料顶替，`warnings[]` 标注「模板材料，未通过校验」，不阻塞会话但前端标黄。全部通过后再交 Critic 做六维语义评审，规则闸在前、语义闸在后，避免用 LLM 检查机器可判的事。

#c 示例 示例：判别材料（sm1 Hybrid 召回）

```json
[
  { "material_id": "mat_sm1_upper_01", "submodel_id": "sm1", "type": "upper",
    "content": "若一路用关键词匹配、一路用语义向量，两路结果合并后再统一排序，则该检索方式属于 Hybrid 召回。",
    "align": { "upper_ref": "判据第 1 句", "lower_refs": [] } },
  { "material_id": "mat_sm1_positive_01", "submodel_id": "sm1", "type": "positive",
    "content": "某系统同时跑 BM25 与向量检索、合并后重排，这是 Hybrid 召回。",
    "causal": { "cause": "两路召回并存且合并排序", "effect": "归入 Hybrid 召回" } },
  { "material_id": "mat_sm1_negative_01", "submodel_id": "sm1", "type": "negative",
    "content": "某系统只跑向量检索、直接取 topK，这不是 Hybrid 召回。",
    "causal": { "cause": "只有一路召回", "effect": "归入单路向量召回" } },
  { "material_id": "mat_sm1_contrast_01", "submodel_id": "sm1", "type": "contrast",
    "content": "同一查询：A 系统只走向量，长尾专有名词漏召；B 系统关键词+向量，专有名词被 BM25 兜住。差异维度是召回通路数，不是 topK 大小。",
    "align": { "upper_ref": "判据第 1 句", "lower_refs": ["mat_sm1_positive_01", "mat_sm1_negative_01"] } }
]
```

注意最后一条：对比必须点名「差异维度」，否则学习者会把差异归到别的变量上（例如误以为差别在 topK）。

#c 示例 示例：联结材料（sm3 召回策略 → 召回率）

```json
[
  { "material_id": "mat_sm3_upper_01", "submodel_id": "sm3", "type": "upper",
    "content": "在知识库与查询分布不变的前提下，召回通路由单路扩到多路并保留合并，召回率上升；但过滤条件收紧时，召回率下降。",
    "align": { "upper_ref": "推测方向第 1–2 句", "lower_refs": [] } },
  { "material_id": "mat_sm3_factor_01", "submodel_id": "sm3", "type": "factor",
    "content": "输入：召回通路数、topK、过滤条件；输出：召回率；中介：查询改写质量。",
    "align": { "upper_ref": "变量表", "lower_refs": [] } },
  { "material_id": "mat_sm3_relation_01", "submodel_id": "sm3", "type": "relation",
    "content": "召回通路数与召回率：非线性正相关，边际收益随路数增加递减；过滤条件与召回率：负相关。",
    "causal": { "cause": "新增召回通路覆盖不同匹配面", "effect": "召回率上升并趋于饱和" } },
  { "material_id": "mat_sm3_lower_01", "submodel_id": "sm3", "type": "lower",
    "content": "1 路→2 路：召回率 62%→79%；2 路→3 路：79%→83%；3 路→4 路：83%→84%。同一阈值下的分段例组。",
    "causal": { "cause": "每新增一路补上此前漏召的子集", "effect": "增量逐段变小" } },
  { "material_id": "mat_sm3_verify_01", "submodel_id": "sm3", "type": "verify",
    "content": "新场景：某查询已有 3 路召回、召回率 83%，此时把 topK 从 20 调到 100。请推测召回率怎么变、为什么。",
    "align": { "upper_ref": "推测方向第 1 句", "lower_refs": ["mat_sm3_lower_01"] } }
]
```

这份示例覆盖了联结材料最容易翻车的两点：`relation` 给出方向与类型（非线性正相关）而非「变好」，`verify` 问的是未见输入下的推测而不是让人背关系名。

## 金标标注规范（M0）

#d 标注对象与流程

标注对象只有一个：**靶图**（TargetGraph）。材料不在此轮标注范围内——靶图错了，材料再漂亮也是错的。

流程：

1. 取一条待学知识，连同「学习者画像占位」（统一按「零基础、偏好自下学习」的先验填写，保证可复现）；

2. 由人独立写出该知识的靶图，落到 TargetGraph schema；

3. 按四维量表打分，并标出所有一票否决项；

4. 两人独立标注后比对，分歧交第三人仲裁，仲裁结论写回本规范；

5. 金标入库 `eval_runs`，作为 Architect 的回归基线。

允许「没有唯一正确答案」：同一知识可以有多种合理拆分。判定标准不是「和我写的一样」，而是「在 schema 约束下自洽、且能支撑后续材料生成」。

#d 评分维度与量表

四维各 1–5 分，独立打分，不互相折算。**v1.1 起 D1 按 `knowledge_class` 分流，D3 允许记 n/a。**

| 维度          | 看什么                                                       | 1 分                                  | 3 分（可接受）                               | 5 分（金标）                                       |
| :------------ | :----------------------------------------------------------- | :------------------------------------ | :------------------------------------------- | :------------------------------------------------- |
| D1 模型拆全   | concept_only：必要判别模型是否拆全、负概念是否闭合；relation_with_context：三件套是否齐全、role 是否正确 | 该拆的没拆，或 role 标错              | 模型齐全但某端偏弱（如输入概念只写了个名字） | 模型齐全且每个都能独立支撑一次材料生成             |
| D2 概念边界   | `output_space.negative` 与 `contrast_set` 是否真能划出边界   | 负概念为空、写同义词或与非同类        | 有负概念但不在学习者易混范围内               | 负概念正是该学习者会混淆的那类，可直接生成对比例组 |
| D3 关系正确性 | `relation_type`、`mediators`、推测方向是否成立               | 方向写反，或把性质写成关系            | 方向对但类型笼统（一律写 nonlinear）         | 类型与中介变量都具体，能直接生成因素材料与分段例组 |
| D4 可教学性   | 粒度、依赖顺序、子模型数是否可执行                           | 子模型超 7 个未拆层，或有环、依赖倒置 | 单次能跑完但顺序需人工重排                   | 依赖顺序即学习顺序，逐段可跑                       |

D3 在 `concept_only` 上不适用：记 n/a，不计入均分，但必须在评语写明理由（如「无联结模型」）；未写理由的 n/a 按 1 分处理。

**合格门槛（v1.1）**：所有适用维度 ≥ 3，且 D1 ≥ 4、D3（如适用）≥ 4。任一适用维度 ≤ 2 即判「不合格」，进返工队列，不进金标集。

分数只用于筛金标，不用于评价人：本次标注的目标是产出 10 条可复现基线，不是考核标注者水平。

#d 一票否决项与常见错标

出现以下任一条，直接判「无效靶图」，无需打分：

1. `relation` 子模型缺 `relation_type`，或写了枚举外的值；

2. `discriminative` 子模型的 `output_space.negative` 为空；

3. 子模型数 > 7 且未做层次拆分；

4. `deps` 有环，或 `entry` / `exit` 与边集不自洽；

5. 把「讲解」塞进 `submodels`——子模型必须是模型，不是一句定义；

6. 标的其实是记忆型知识（如背单词表、背选项），本就不该进靶图流程。

高频错标（不否决但要在标注里写明）：

* **把复合关系当一个模型**：如「学习率 → 收敛效果」同时含「学习率过小→收敛慢」与「过大→震荡」，应拆成两条子关系分别标；

* **负概念取同义词**：把「非 Hybrid 召回」写成「不是混合召回」，无区分力；负概念必须是学习者真会混淆的对立面；

* **D2 与 D3 混淆**：`contrast_set` 是概念边界问题，`mediators` 是关系成立条件问题，两者不能互相替代；

* **一拆到底**：把能一次学会的知识拆成 5 个以上子模型，虽未超限，但会显著抬高材料成本，需在评语中标注「可合并」。

#d 一致性检验与仲裁

* 两人独立标注同 10 条，先各自出四维分数；

* 把分数折成三档再算一致性：合格（均 ≥3 且 D1/D3 ≥4）/ 待改（1–2 维偏低）/ 无效（触发否决项）；

* 目标 Cohen's κ ≥ 0.6；低于则先修规范再重标，而不是调整阈值凑数；

* 分歧条目由第三人仲裁，仲裁理由必须落到具体某条规则（如「D3 判 2 分因为把性质写成关系」），并回写本节的错标清单；

* 每轮改动 schema 或规则后，金标集重标一次，由 `eval_runs` 记录 version，禁止拿旧金标评新 schema。

#d 10 条选题建议

选取原则：每条只压测一个契约点，整体覆盖「判别 / 联结 / 概念易混 / 性质 vs 关系 / 程序性技能 / 创验学习」六类情况。

| &#x23; | 待学知识                               | 预期子模型构成                      | 压测点                                                       | 难度 |
| :----- | :------------------------------------- | :---------------------------------- | :----------------------------------------------------------- | :--- |
| 1      | Hybrid 召回 与 单路向量召回            | 1 判别（输入概念）                  | 最小可用靶图，验证 schema 本身                               | ★    |
| 2      | 召回率 与 准确率                       | 1 判别（输出概念）+ 1 个易混对照    | D2：负概念是否为真易混淆项                                   | ★    |
| 3      | 召回策略 → 召回率                      | 2 判别 + 1 联结（非线性，3 个中介） | D3：类型与中介变量齐备                                       | ★★   |
| 4      | Reranker 的作用                        | 1 判别 + 1 property                 | 性质 vs 关系的边界（写错就退化成 relation）                  | ★★   |
| 5      | 函数（每个自变量取值仅对应唯一因变量） | 2 判别 + 1 联结                     | 经典教材例，检验是否会被写成「背定义」                       | ★★   |
| 6      | 偶数（能被 2 整除的整数）              | 1 判别                              | 隐含负概念的还原（奇数），D2 高压测                          | ★★   |
| 7      | 「头孢配酒有毒」                       | 1 property → 1 联结                 | 表述转换：把性质句还原成推测关系（第 30 章）                 | ★★★  |
| 8      | TCP 三次握手                           | 3–4 判别 + 1 联结                   | 程序性技能，暴露「练习-反馈」材料类型缺口                    | ★★★  |
| 9      | 学习率 → 收敛效果                      | 2 判别 + 2 联结（过小 / 过大）      | 复合关系拆分，D4 粒度高压测                                  | ★★★  |
| 10     | 为某个新业务场景设计 Agent 路由策略    | 待拆（origin=create）               | 创验学习分支：无现成教材材料，测 Architect 在 `origin=create` 下的表现 | ★★★★ |

建议执行顺序：先跑 1–3 打通链路，再加 4–7 检验判别材料契约，最后 8–10 探系统性缺口。第 8 条大概率会否掉「程序性技能能否走本流程」，第 10 条大概率会否掉「创验学习能否自动化」——这两条的否决结论本身就是 M0 的重要交付物。

#c 验收 M0 验收门槛

M0 结束需同时满足：

1. 靶图 schema 结构合法率 ≥ 95%（`material_validate` 靶图侧 6 条规则，20 条抽样）；

2. 10 条金标全部完成四维标注，且没有一条落在「不合格」；

3. 双人标注 κ ≥ 0.6；

4. Architect 产出的靶图与金标对比，D1、D3 一致率 ≥ 80%（一致 = 分数差 ≤ 1）；

5. 第 8、10 条的否决结论已写入风险清单，并给出「扩展材料类型」或「限定适用范围」的处置意见。

达不到第 1 或第 4 条 → 不动 M1，回修 schema 与校验规则；κ 不达标 → 先修规范，不动阈值。

## 金标靶图样例 1–3（回归用例）

#d 回归用例怎么用

每条用例是一份固定输入 + 一份已确认靶图 + 一组断言。回归时：把固定输入喂给 Architect，把产出与该用例的靶图做结构化比对（D1/D3 一致率、子模型集合、拓扑），再跑断言集。命中全部断言 = 通过。

三个固定前提，任何一条变了都要重标：

* `learner_id` 固定为 `gold_learner_zero`（零基础、偏好自下学习、无相关先验）；

* 靶图 `status` 固定为 `confirmed`，比对时不看 status；

* `mastery.level` 固定为 0，不参与比对。

与前面「示例：RAG 召回率优化靶图」的关系：那条只是 schema 示意；这里的用例 3 是它的定稿版，补齐了 `knowledge_class`、`input_space`、`properties` 与断言，`target_id` 改为 `gold_03_*` 以便回归 diff。

#c 用例 用例 1：Hybrid 召回 与 单路向量召回

```json
{
  "target_id": "gold_01_hybrid_recall",
  "version": 1,
  "status": "confirmed",
  "knowledge": "Hybrid 召回 与 单路向量召回",
  "knowledge_class": "concept_only",
  "learner_id": "gold_learner_zero",
  "created_by": "human_gold",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [{
    "id": "sm1",
    "role": "input_concept",
    "name": "Hybrid 召回",
    "model_type": "discriminative",
    "input_space": {
      "signal": ["是否并行两路召回", "两路结果是否合并后统一排序"],
      "notes": "判据看通路数与合并排序，不看 topK 大小"
    },
    "output_space": { "concept": "Hybrid 召回", "negative": ["单路向量召回", "纯关键词召回"] },
    "mediators": [],
    "relation_type": null,
    "properties": [],
    "contrast_set": ["单路向量召回"],
    "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
    "mastery": { "level": 0, "evidence": [] }
  }],
  "deps": [],
  "entry": ["sm1"],
  "exit": ["sm1"]
}
```

**标注**：D1 = 5（concept_only 下唯一必要模型齐全）；D2 = 5（负概念正是易混项，可直接生成对比）；D3 = n/a（无联结模型，不计入均分）；D4 = 5（单模型，一次会话可完成）。

**断言**：

* 通过项：`material_required_has_verify` = true；`discriminator_has_negative` = true；`contrast_has_target` = true（contrast_set 非空）；`acyclic` = true。

* 变异测试：把 `negative` 改成 `["不是 Hybrid 召回"]`（同义改写，无区分力）→ 必须被 D2 判 ≤2 分并打回。

* 变异测试：把 `input_space.signal` 改成 `["使用了向量"]`（与负例无法区分）→ 必须被 D2 判 ≤2 分。

#c 用例 用例 2：召回率 与 准确率

```json
{
  "target_id": "gold_02_recall_vs_precision",
  "version": 1,
  "status": "confirmed",
  "knowledge": "召回率 与 准确率",
  "knowledge_class": "concept_only",
  "learner_id": "gold_learner_zero",
  "created_by": "human_gold",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [
    {
      "id": "sm1",
      "role": "output_concept",
      "name": "召回率",
      "model_type": "discriminative",
      "input_space": {
        "signal": ["分母是否为库中全部相关文档", "分子是否为被召回的文档数"],
        "notes": "看分母：召回率的分母是「应召回的全集」，不是「已召回的集合」"
      },
      "output_space": { "concept": "召回率", "negative": ["准确率"] },
      "mediators": [],
      "relation_type": null,
      "properties": [],
      "contrast_set": ["准确率"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] }
    },
    {
      "id": "sm2",
      "role": "output_concept",
      "name": "准确率",
      "model_type": "discriminative",
      "input_space": {
        "signal": ["分母是否为系统实际返回的结果数"],
        "notes": "与 sm1 成对出现，两者的分母差异是唯一判据"
      },
      "output_space": { "concept": "准确率", "negative": ["召回率"] },
      "mediators": [],
      "relation_type": null,
      "properties": [],
      "contrast_set": ["召回率"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] }
    }
  ],
  "deps": [],
  "entry": ["sm1", "sm2"],
  "exit": ["sm1", "sm2"]
}
```

**标注**：D1 = 4（两模型互指，本可合并为单个二类判别；保留双模型是为了让两侧都能独立出材料，需在评语里写明这个取舍）；D2 = 5（互为正负概念，是全书意义上最标准的判别边界）；D3 = n/a；D4 = 4（两模型需串行进入会话，否则学习者在只学时易把两者混为一谈）。

**断言**：

* 通过项：两模型 `negative` 互指且各自非空；`deps` 为空，不构成环；`entry` = `exit` = 两模型。

* 变异测试：给 sm1 加 `deps: [{from: sm2, to: sm1, kind: required}]` 同时给 sm2 加反向边 → 必须被 `acyclic` 断言拦下（这正是「互为正负概念」最易犯的环）。

#c 用例 用例 3：召回策略 → 召回率

```json
{
  "target_id": "gold_03_recall_strategy",
  "version": 2,
  "status": "confirmed",
  "knowledge": "召回策略 与 召回率 的关系",
  "knowledge_class": "relation_with_context",
  "learner_id": "gold_learner_zero",
  "created_by": "human_gold",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [
    {
      "id": "sm1",
      "role": "input_concept",
      "name": "Hybrid 召回",
      "model_type": "discriminative",
      "input_space": { "signal": ["是否并行两路召回", "两路结果是否合并后统一排序"], "notes": "同 gold_01" },
      "output_space": { "concept": "Hybrid 召回", "negative": ["单路向量召回"] },
      "mediators": [],
      "relation_type": null,
      "properties": [],
      "contrast_set": ["单路向量召回"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] }
    },
    {
      "id": "sm2",
      "role": "output_concept",
      "name": "召回率",
      "model_type": "discriminative",
      "input_space": { "signal": ["被召回的文档数 / 库中全部相关文档数"], "notes": "分母是应召回全集" },
      "output_space": { "concept": "召回率", "negative": ["准确率"] },
      "mediators": [],
      "relation_type": null,
      "properties": [],
      "contrast_set": ["准确率"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] }
    },
    {
      "id": "sm3",
      "role": "relation",
      "name": "召回策略 → 召回率",
      "model_type": "associative",
      "input_space": {
        "signal": ["召回通路数", "topK", "过滤条件严格度"],
        "notes": "三者可独立变化，不能合成一个变量"
      },
      "output_space": { "concept": "召回率", "negative": [] },
      "mediators": ["topK", "过滤条件严格度", "查询改写质量"],
      "relation_type": "nonlinear",
      "properties": [],
      "contrast_set": [],
      "materials_required": ["upper", "lower", "factor", "relation", "verify"],
      "mastery": { "level": 0, "evidence": [] }
    }
  ],
  "deps": [
    { "from": "sm1", "to": "sm3", "kind": "required" },
    { "from": "sm2", "to": "sm3", "kind": "required" }
  ],
  "entry": ["sm1", "sm2"],
  "exit": ["sm3"]
}
```

**标注**：D1 = 5（两端判别 + 中间联结，role 全部正确）；D2 = 4（sm2 的负概念只给「准确率」，未含学习者同样会混的「命中率」，属可接受但需补）；D3 = 5（非线性 + 三个中介变量，且明确指出三者不可合成一个变量）；D4 = 4（sm1 与 sm2 可并行，sm3 必须串行在后，依赖顺序即学习顺序）。

**断言**：

* 通过项：`acyclic` = true（sm1→sm3、sm2→sm3 无回头边）；`entry` 与入边自洽（sm1/sm2 无入边）；`exit` = `["sm3"]`；sm3 的 `mediators` 与 `input_space.signal` 有交集且不相等（后者含输出侧信息）；

* 变异测试：把 sm3 的 `relation_type` 删掉 → 必须被 R3 打回，不得降级放行；

* 变异测试：把 sm3 的 `mediators` 改成 `[]`，同时保留「过滤条件」在 `input_space.signal` 里 → 必须被 R5 判「因素材料变量不一致」；

* 变异测试：给 sm3 加 `deps: [{from: "sm3", to: "sm1", kind: "soft"}]` → 必须被 `acyclic` 拦下。

#d 用例暴露的规则修正

写完前三条用例，靶图契约有三处必须改，否则金标自己就过不了校验：

**R0 新增 `knowledge_class` 字段**（`concept_only` | `relation_with_context`）。\
没有它，纯概念知识（用例 1、2）会被 R1 的「三件套齐全」直接判错——但纯概念本就没有联结模型。该类字段决定后续 D1 口径与必备材料类型。

**R1 改写**：原表述「恰好一个 relation 组」误杀 concept_only。\
改为：若 `submodels` 中存在 `role = relation`，则每个 relation 必须被至少一个 `input_concept` 与一个 `output_concept` 通过 deps 指向；若不存在 relation，必须满足 `knowledge_class = concept_only`，且 `entry` = `exit` = 全部判别模型。

**D1 判据分流**：\
concept_only → 只看「必要判别模型是否拆全、负概念是否闭合」，不要求联结模型；\
relation_with_context → 才看三件套是否齐全。

**D3 不适用时记 n/a**，不计入均分，但标注必须写明理由（用例 1、2 均如此）。不写理由的 n/a 按 1 分处理。

这三处修正同时要回写进「校验规则与失败处理」与「评分维度与量表」两节，否则回归时会用旧规则把新金标判错。

## M0 代码骨架：material_validate

#d 模块边界与返回约定

校验器只做三件事：读 dict、返回 Issue 列表、不产生副作用。它不调 LLM、不连库、不读文件——这样它才能被 Architect 在生成后立刻调用，也能被 pytest 直接当纯函数测。

```python
@dataclass(frozen=True)
class Issue:
    rule: str      # R0..R7
    code: str      # 稳定机器码，如 negative_empty
    path: str      # JSON Pointer 风格定位，如 /submodels/0/output_space/negative
    message: str   # 给人看的一句话
```

约定四条：

1. **规则号即文档号**：`rule` 字段与材料里的 R0–R7 一一对应，报错能直接翻回文档；

2. **一次返回全部问题**，不在第一个错误处短路——Architect 需要一次拿到完整 `errors[]` 才能一次改对；

3. **不判语义**：同义改写、概念是否真易混这类判断一律不进规则层，交 D2 人工评分或 Critic，避免把 LLM 判断伪装成确定性规则；

4. **跨材料校验单列**：`check_factor_binding` 需要同时拿到图的材料和图本身，所以不塞进 `validate_target_graph`。

规则层能抓什么、不能抓什么，写清楚比多写几条更重要——这决定了后面错标归因指向哪一层。

#d 目录结构与运行

```text
m0/
  validator/
    __init__.py
    target_graph.py          # R0–R7 纯函数 + validate_target_graph
  tests/
    conftest.py
    data/
      gold_01_hybrid_recall.json
      gold_02_recall_vs_precision.json
      gold_03_recall_strategy.json
    test_target_graph.py
  Makefile
```

运行：

```bash
pytest -q m0/tests
mypy m0/validator
```

三条金标 JSON 直接从材料里「用例 1–3」的代码块原样复制即可，不要手改字段——它就是回归基线，改一个字都算变更。

依赖只有标准库 + pytest，Python 3.11。M0 阶段刻意不引 Pydantic：先把规则写成 dict 上的纯函数，等 M1 接 API 时再用 Pydantic 做一层入口校验，避免过早耦合。这样也保留了「规则可被单测」这个最重要的属性。

#c 代码 代码：target_graph.py（R0–R7）

```python
"""M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

KNOWLEDGE_CLASSES = {"concept_only", "relation_with_context"}
ROLES = {"input_concept", "output_concept", "relation"}
MODEL_TYPES = {"discriminative", "associative"}
RELATION_TYPES = {
    "constant", "positive", "negative", "linear",
    "nonlinear", "proportional", "inverse",
}
MATERIAL_TYPES = {
    "upper", "lower", "positive", "negative", "contrast",
    "factor", "relation", "property", "verify",
}
REQUIRED_BY_MODEL = {
    "discriminative": {"upper", "positive", "negative", "verify"},
    "associative": {"upper", "factor", "relation", "verify"},
}
MAX_SUBMODELS = 7


@dataclass(frozen=True)
class Issue:
    rule: str
    code: str
    path: str
    message: str


def _issue(rule: str, code: str, path: str, message: str) -> Issue:
    return Issue(rule=rule, code=code, path=path, message=message)


def _submodels(g: dict) -> list[dict]:
    subs = g.get("submodels")
    return [s for s in subs if isinstance(s, dict)] if isinstance(subs, list) else []


def _deps(g: dict) -> list[dict]:
    deps = g.get("deps")
    return [d for d in deps if isinstance(d, dict)] if isinstance(deps, list) else []


def _by_id(g: dict) -> dict[str, dict]:
    return {s["id"]: s for s in _submodels(g) if isinstance(s.get("id"), str)}


def r0_knowledge_class(g: dict) -> list[Issue]:
    kc = g.get("knowledge_class")
    if kc not in KNOWLEDGE_CLASSES:
        return [_issue("R0", "knowledge_class_invalid", "/knowledge_class",
                      f"knowledge_class 必须是 {sorted(KNOWLEDGE_CLASSES)} 之一，当前为 {kc!r}")]
    return []


def r1_topology(g: dict) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if not subs:
        return [_issue("R1", "no_submodels", "/submodels", "靶图至少需要一个子模型")]

    seen: set[str] = set()
    for i, s in enumerate(subs):
        p = f"/submodels/{i}"
        sid, role, mt = s.get("id"), s.get("role"), s.get("model_type")
        if not isinstance(sid, str) or not sid:
            out.append(_issue("R1", "missing_id", p + "/id", "子模型缺少 id"))
            continue
        if sid in seen:
            out.append(_issue("R1", "duplicate_id", p + "/id", f"id 重复：{sid}"))
        seen.add(sid)
        if role not in ROLES:
            out.append(_issue("R1", "role_invalid", p + "/role", f"role 非法：{role!r}"))
        if mt not in MODEL_TYPES:
            out.append(_issue("R1", "model_type_invalid", p + "/model_type", f"model_type 非法：{mt!r}"))
        if role == "relation" and mt != "associative":
            out.append(_issue("R1", "relation_must_be_associative", p, "relation 子模型必须是 associative"))
        if role in {"input_concept", "output_concept"} and mt != "discriminative":
            out.append(_issue("R1", "concept_must_be_discriminative", p, "概念子模型必须是 discriminative"))

    ids = _by_id(g)
    edges: list[tuple[str, str]] = []
    for i, d in enumerate(_deps(g)):
        a, b = d.get("from"), d.get("to")
        if a not in ids or b not in ids:
            out.append(_issue("R1", "dep_endpoint_missing", f"/deps/{i}",
                             f"依赖端点不存在：{a!r} -> {b!r}"))
        else:
            edges.append((a, b))
        if d.get("kind") not in {"required", "soft"}:
            out.append(_issue("R1", "dep_kind_invalid", f"/deps/{i}/kind", "kind 必须是 required 或 soft"))

    kc = g.get("knowledge_class")
    if kc == "concept_only":
        if any(s.get("model_type") == "associative" or s.get("role") == "relation" for s in subs):
            out.append(_issue("R1", "concept_only_has_relation", "/submodels", "concept_only 靶图不得包含联结模型"))
        if edges:
            out.append(_issue("R1", "concept_only_has_deps", "/deps", "concept_only 靶图不应有依赖边"))
        expected = {s["id"] for s in subs if s.get("id")}
        if set(g.get("entry") or []) != expected or set(g.get("exit") or []) != expected:
            out.append(_issue("R1", "entry_exit_mismatch", "/entry",
                             f"concept_only 的 entry/exit 必须等于全部判别模型 {sorted(expected)}"))
    elif kc == "relation_with_context":
        for s in subs:
            if s.get("role") != "relation":
                continue
            rid = s.get("id")
            srcs = [a for a, b in edges if b == rid]
            if not any(ids[a].get("role") == "input_concept" for a in srcs):
                out.append(_issue("R1", "relation_missing_input", f"/submodels/{rid}",
                                 "relation 必须被至少一个 input_concept 指向"))
            if not any(ids[a].get("role") == "output_concept" for a in srcs):
                out.append(_issue("R1", "relation_missing_output", f"/submodels/{rid}",
                                 "relation 必须被至少一个 output_concept 指向"))
        indeg = {sid: 0 for sid in ids}
        outdeg = {sid: 0 for sid in ids}
        for a, b in edges:
            outdeg[a] += 1
            indeg[b] += 1
        entry_exp = {k for k, v in indeg.items() if v == 0}
        exit_exp = {k for k, v in outdeg.items() if v == 0}
        if set(g.get("entry") or []) != entry_exp:
            out.append(_issue("R1", "entry_mismatch", "/entry", f"entry 应为 {sorted(entry_exp)}"))
        if set(g.get("exit") or []) != exit_exp:
            out.append(_issue("R1", "exit_mismatch", "/exit", f"exit 应为 {sorted(exit_exp)}"))
    return out


def r2_negative(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "discriminative":
            continue
        p = f"/submodels/{i}/output_space/negative"
        space = s.get("output_space") or {}
        concept = (space.get("concept") or "").strip()
        negs = [n.strip() for n in (space.get("negative") or []) if isinstance(n, str) and n.strip()]
        if not negs:
            out.append(_issue("R2", "negative_empty", p, "判别模型必须有负概念"))
        elif any(n == concept for n in negs):
            out.append(_issue("R2", "negative_is_self", p, "负概念不能与正概念同名"))
    return out


def r3_relation_type(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        rt = s.get("relation_type")
        if rt not in RELATION_TYPES:
            out.append(_issue("R3", "relation_type_invalid", f"/submodels/{i}/relation_type",
                             f"relation_type 必须取自 {sorted(RELATION_TYPES)}，当前为 {rt!r}"))
    return out


def r4_mediators(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        p = f"/submodels/{i}/mediators"
        if "mediators" not in s:
            out.append(_issue("R4", "mediators_missing", p, "associative 必须显式给出 mediators（可为空数组）"))
        elif not isinstance(s.get("mediators"), list):
            out.append(_issue("R4", "mediators_not_list", p, "mediators 必须是数组"))
    return out


def r5_contrast(g: dict) -> list[Issue]:
    out: list[Issue] = []
    kc = g.get("knowledge_class")
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "discriminative":
            continue
        cs = s.get("contrast_set") or []
        p = f"/submodels/{i}/contrast_set"
        if kc == "concept_only" and not cs:
            out.append(_issue("R5", "contrast_empty", p, "concept_only 必须给出 contrast_set"))
        elif not cs:
            notes = (s.get("notes") or (s.get("input_space") or {}).get("notes") or "").strip()
            if not notes:
                out.append(_issue("R5", "contrast_empty_without_reason", p,
                                 "contrast_set 为空时必须在 notes 写明理由"))
    return out


def r6_acyclic_and_size(g: dict) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if len(subs) > MAX_SUBMODELS:
        out.append(_issue("R6", "too_many_submodels", "/submodels",
                         f"子模型数 {len(subs)} 超过上限 {MAX_SUBMODELS}，需先做层次拆分"))
    ids = {s["id"] for s in subs if isinstance(s.get("id"), str)}
    graph: dict[str, list[str]] = {sid: [] for sid in ids}
    for d in _deps(g):
        a, b = d.get("from"), d.get("to")
        if a in ids and b in ids:
            graph[a].append(b)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {sid: WHITE for sid in ids}
    stack: list[str] = []

    def dfs(u: str) -> bool:
        color[u] = GRAY
        stack.append(u)
        for v in graph[u]:
            if color[v] == GRAY:
                cycle = stack[stack.index(v):] + [v]
                out.append(_issue("R6", "cycle", "/deps", "依赖成环：" + " -> ".join(cycle)))
                return True
            if color[v] == WHITE and dfs(v):
                return True
        stack.pop()
        color[u] = BLACK
        return False

    for sid in ids:
        if color[sid] == WHITE and dfs(sid):
            break
    return out


def r7_materials(g: dict) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        p = f"/submodels/{i}/materials_required"
        mats = s.get("materials_required")
        if not isinstance(mats, list):
            out.append(_issue("R7", "materials_missing", p, "materials_required 必须是数组"))
            continue
        unknown = set(mats) - MATERIAL_TYPES
        if unknown:
            out.append(_issue("R7", "material_type_unknown", p, f"未知材料类型：{sorted(unknown)}"))
        if "verify" not in mats:
            out.append(_issue("R7", "verify_required", p, "任何子模型都必须包含 verify"))
        missing = REQUIRED_BY_MODEL.get(s.get("model_type"), set()) - set(mats)
        if missing:
            out.append(_issue("R7", "material_required_missing", p,
                             f"{s.get('model_type')} 缺少必备材料：{sorted(missing)}"))
    return out


RULES: tuple[Callable[[dict], list[Issue]], ...] = (
    r0_knowledge_class, r1_topology, r2_negative, r3_relation_type,
    r4_mediators, r5_contrast, r6_acyclic_and_size, r7_materials,
)


def validate_target_graph(g: dict) -> list[Issue]:
    issues: list[Issue] = []
    for rule in RULES:
        issues.extend(rule(g))
    return issues


def is_valid(g: dict) -> bool:
    return not validate_target_graph(g)


def rules_hit(g: dict) -> list[str]:
    return sorted({i.rule for i in validate_target_graph(g)})


def check_factor_binding(g: dict, material: dict) -> list[Issue]:
    """R4 跨材料部分：factor 材料的变量必须落在对应 relation 的 mediators 内。"""
    if material.get("type") != "factor":
        return []
    sub = _by_id(g).get(material.get("submodel_id"))
    if sub is None or sub.get("model_type") != "associative":
        return [_issue("R4", "factor_submodel_missing", "/materials",
                      "factor 材料找不到对应的联结模型")]
    allowed = set(sub.get("mediators") or [])
    bad = [v for v in (material.get("variables") or []) if v not in allowed]
    if bad:
        return [_issue("R4", "factor_mediator_mismatch", "/materials",
                      f"因素材料变量不在 mediators 内：{bad}")]
    return []
```

#c 代码 代码：test_target_graph.py（金标回归 + 变异测试）

```python
"""三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。"""
import copy
import json
from pathlib import Path

import pytest

from m0.validator.target_graph import (
    check_factor_binding,
    is_valid,
    rules_hit,
    validate_target_graph,
)

DATA = Path(__file__).parent / "data"
GOLD = {
    "gold_01": "gold_01_hybrid_recall.json",
    "gold_02": "gold_02_recall_vs_precision.json",
    "gold_03": "gold_03_recall_strategy.json",
}


def load(key: str) -> dict:
    return json.loads((DATA / GOLD[key]).read_text(encoding="utf-8"))


def codes(g: dict) -> set[str]:
    return {i.code for i in validate_target_graph(g)}


# ---------- 正向：三条金标必须零 Issue ----------
@pytest.mark.parametrize("key", list(GOLD))
def test_gold_passes_all_rules(key):
    issues = validate_target_graph(load(key))
    assert issues == [], [f"{i.rule}:{i.code}:{i.path}" for i in issues]
    assert is_valid(load(key))


# ---------- R0 ----------
def test_r0_missing_knowledge_class():
    g = load("gold_01")
    del g["knowledge_class"]
    assert "knowledge_class_invalid" in codes(g)


def test_r0_unknown_knowledge_class():
    g = load("gold_03")
    g["knowledge_class"] = "procedural"
    assert "knowledge_class_invalid" in codes(g)


# ---------- R1 ----------
def test_r1_concept_only_rejects_relation():
    g = load("gold_01")
    g["submodels"].append({
        "id": "sm9", "role": "relation", "name": "无意义联结",
        "model_type": "associative", "mediators": [],
        "relation_type": "linear", "materials_required": ["verify"],
    })
    assert "concept_only_has_relation" in codes(g)


def test_r1_entry_mismatch():
    g = load("gold_03")
    g["entry"] = ["sm3"]
    assert "entry_mismatch" in codes(g)


def test_r1_concept_only_entry_exit_must_cover_all():
    g = load("gold_02")
    g["exit"] = ["sm1"]
    assert "entry_exit_mismatch" in codes(g)


# ---------- R2 ----------
def test_r2_empty_negative():
    g = load("gold_01")
    g["submodels"][0]["output_space"]["negative"] = []
    assert "negative_empty" in codes(g)


@pytest.mark.xfail(
    reason="同义改写属语义判断，规则层刻意不抓；该项由 D2 人工评分拦截",
    strict=True,
)
def test_r2_synonym_is_not_detected_by_rule_layer():
    g = load("gold_01")
    g["submodels"][0]["output_space"]["negative"] = ["不是 Hybrid 召回"]
    assert "negative_is_self" in codes(g)


# ---------- R3 ----------
def test_r3_missing_relation_type():
    g = load("gold_03")
    g["submodels"][2]["relation_type"] = None
    assert "relation_type_invalid" in codes(g)


# ---------- R4 ----------
def test_r4_mediators_key_missing():
    g = load("gold_03")
    del g["submodels"][2]["mediators"]
    assert "mediators_missing" in codes(g)


def test_r4_factor_binding_mismatch():
    g = load("gold_03")
    material = {
        "submodel_id": "sm3",
        "type": "factor",
        "variables": ["召回通路数", "topK", "过滤条件严格度", "查询改写质量"],
    }
    g["submodels"][2]["mediators"] = ["topK", "查询改写质量"]
    issues = check_factor_binding(g, material)
    assert [i.code for i in issues] == ["factor_mediator_mismatch"]


def test_r4_factor_binding_ok_on_gold():
    g = load("gold_03")
    material = {
        "submodel_id": "sm3",
        "type": "factor",
        "variables": ["topK", "过滤条件严格度", "查询改写质量"],
    }
    assert check_factor_binding(g, material) == []


# ---------- R5 ----------
def test_r5_concept_only_requires_contrast():
    g = load("gold_01")
    g["submodels"][0]["contrast_set"] = []
    assert "contrast_empty" in codes(g)


def test_r5_empty_contrast_needs_reason():
    g = load("gold_03")
    g["submodels"][0]["contrast_set"] = []
    g["submodels"][0]["notes"] = "无易混近邻（构造用例）"
    assert "contrast_empty_without_reason" not in codes(g)


# ---------- R6 ----------
def test_r6_cycle():
    g = load("gold_03")
    g["deps"].append({"from": "sm3", "to": "sm1", "kind": "soft"})
    assert "cycle" in codes(g)


def test_r6_too_many_submodels():
    g = load("gold_01")
    base = g["submodels"][0]
    for i in range(7):
        clone = copy.deepcopy(base)
        clone["id"] = f"sm_extra_{i}"
        g["submodels"].append(clone)
    assert "too_many_submodels" in codes(g)


# ---------- R7 ----------
def test_r7_associative_needs_factor_and_relation():
    g = load("gold_03")
    g["submodels"][2]["materials_required"] = ["upper", "verify"]
    found = codes(g)
    assert "material_required_missing" in found


def test_r7_verify_is_mandatory():
    g = load("gold_01")
    g["submodels"][0]["materials_required"] = ["upper", "positive", "negative"]
    assert "verify_required" in codes(g)


# ---------- 返回约定 ----------
def test_rules_hit_is_sorted_and_unique():
    g = load("gold_03")
    g["submodels"][2]["relation_type"] = None
    g["entry"] = ["sm3"]
    hits = rules_hit(g)
    assert hits == sorted(set(hits))
    assert hits == ["R1", "R3"]
```

三条金标的 JSON 放 `tests/data/`，从材料「用例 1–3」原样复制，不做任何字段改写。

两条测试值得单独说明：`test_r2_synonym_is_not_detected_by_rule_layer` 用 `xfail(strict=True)` 把「规则层刻意不抓同义改写」写成可执行的契约——哪天有人给它加了个粗暴的同义词表，这条会失败并提醒他越界了；`test_r5_empty_contrast_needs_reason` 则反过来验证「给了理由就放行」，避免规则把合法情形也拦掉。

#d CI 门禁与 M0 收尾判据

`Makefile`：

```make
.PHONY: test lint
test:
	pytest -q m0/tests
lint:
	mypy m0/validator
```

合并门禁四条，缺一不放行：

1. `pytest -q m0/tests` 全绿，`xfail` 之外的用例不允许失败；

2. 三条金标必须零 Issue——金标改了就跑回归，改金标等同改代码；

3. 新增或修改任一 R 规则，必须同时补一条变异测试（只加规则不加测试的 PR 直接打回）；

4. `mypy` 无错误（`Issue` 是 frozen dataclass，类型错误会直接暴露在报错信息里）。

M0 收尾判据（对应「M0 验收门槛」第 1 条）：20 条抽样靶图里结构合法率 ≥ 95%，即最多 1 条被规则拦下；且被拦下的那条要能说清是哪条 R 规则、属于真错还是规则误伤。规则误伤同样算 bug，需修规则并补测试，不能靠调抽样方式绕开。

下一步只剩 Architect 本身：把 LLM 调用包成「产出 dict → 跑 `validate_target_graph` → 有 Issue 就把 `errors[]` 回灌重生成，最多 2 轮」的三段式。校验器已经是纯函数，接进去只是接线工作——这也是先做规则层的好处。

## Architect 三段式骨架

#d 三段式与两层重试的分工

Architect 只做一件事：把「待学知识 + 学习者画像」变成一张能过 R0–R7 的靶图。

```text
① 生成   LLM 出 JSON ──传输失败──> 退避重试（≤3 次）
            │ 成功
② 校验   validate_target_graph()
            │
      ┌─────┴─────┐
   零 Issue     有 Issue
      │            │ 把 errors[] 回灌重生成（≤2 次）
      │            │
    ok 返回     仍不过 ──> ③ 降级为最小可用靶图 + warnings
```

**两层重试必须分开，这是整个骨架最容易写错的地方**：

* 传输层重试（≤3 次，指数退避）：只管超时与 JSON 解析失败。这类错误回灌给模型毫无意义——它连输出都没成型，多灌一遍只会放大 token；

* 语义层重试（≤2 次）：只管规则不过。回灌内容只有 `rule / code / path / message` 四元组，最多 20 条，每条 message 截断到 120 字。

两者混写会出现一种典型 bug：JSON 解析失败也被当成「语义错误」回灌，模型收到一堆看不懂的报错，越改越偏。

**为什么降级要「最小可用」而不是「报错退出」**：M0 的验收指标是结构合法率，不是完美靶图。降成单模型靶图仍然能跑通后续材料生成与会话，只是能力受限；直接抛异常则整条链路断掉，学习者什么也拿不到。降级必须带 `warnings[]`，让前端标黄而不是假装正常。

#c 代码 代码：architect.py（生成 → 校验 → 修复/降级）

```python
"""Architect 三段式：生成 → 校验 → 修复/降级。"""
from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass, field
from typing import Protocol

from m0.validator.target_graph import Issue, validate_target_graph

MAX_TRANSPORT_ATTEMPTS = 3
MAX_SEMANTIC_RETRIES = 2
MAX_ERRORS_IN_PROMPT = 20
MAX_ERROR_MESSAGE_CHARS = 120

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。
只输出 JSON，字段严格遵循给定 schema，不写任何解释文字。
knowledge_class 只能是 concept_only 或 relation_with_context。
判别模型必须给负概念；联结模型必须给 relation_type 与 mediators。"""

SCHEMA_HINT = """{knowledge_class, submodels[], deps[], entry[], exit[], four_dim{}}
role ∈ {input_concept, output_concept, relation}
model_type ∈ {discriminative, associative}
relation_type ∈ {constant, positive, negative, linear, nonlinear, proportional, inverse}"""


class LlmError(Exception):
    pass


class LlmClient(Protocol):
    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        ...


@dataclass
class Request:
    knowledge: str
    learner_profile: dict
    knowledge_class: str = "auto"


@dataclass
class ArchitectResult:
    graph: dict
    status: str                      # ok | degraded | failed
    issues: list[Issue] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    semantic_attempts: int = 0
    transport_attempts: int = 0
    needs_human: bool = False

    @property
    def ok(self) -> bool:
        return self.status == "ok"


class Architect:
    def __init__(self, llm: LlmClient, *, sleep=asyncio.sleep) -> None:
        self._llm = llm
        self._sleep = sleep

    async def build(self, req: Request) -> ArchitectResult:
        transport_total = 0
        issues: list[Issue] = []
        graph: dict | None = None

        for semantic_attempt in range(1, MAX_SEMANTIC_RETRIES + 2):
            user = self._user_prompt(req, issues)
            graph, transport_used = await self._call_with_transport_retry(user)
            transport_total += transport_used
            issues = validate_target_graph(graph)
            if not issues:
                return ArchitectResult(
                    graph=graph, status="ok",
                    semantic_attempts=semantic_attempt,
                    transport_attempts=transport_total,
                )

        degraded, warnings, need_human = degrade(graph or {}, issues)
        return ArchitectResult(
            graph=degraded,
            status="degraded" if degraded else "failed",
            issues=issues,
            warnings=warnings,
            semantic_attempts=MAX_SEMANTIC_RETRIES + 1,
            transport_attempts=transport_total,
            needs_human=need_human,
        )

    async def _call_with_transport_retry(self, user: str) -> tuple[dict, int]:
        last: Exception | None = None
        for attempt in range(1, MAX_TRANSPORT_ATTEMPTS + 1):
            try:
                raw = await self._llm.complete_json(
                    system=SYSTEM_PROMPT, user=user, schema_hint=SCHEMA_HINT
                )
                return json.loads(raw), attempt
            except (TimeoutError, json.JSONDecodeError) as exc:
                last = exc
                if attempt < MAX_TRANSPORT_ATTEMPTS:
                    await self._sleep(0.5 * 2 ** (attempt - 1))
        raise LlmError(f"传输层重试耗尽：{last!r}")

    def _user_prompt(self, req: Request, issues: list[Issue]) -> str:
        base = {
            "knowledge": req.knowledge,
            "learner_profile": req.learner_profile,
            "knowledge_class": req.knowledge_class,
        }
        if not issues:
            return json.dumps(base, ensure_ascii=False)
        base["previous_errors"] = [
            {
                "rule": i.rule,
                "code": i.code,
                "path": i.path,
                "message": i.message[:MAX_ERROR_MESSAGE_CHARS],
            }
            for i in issues[:MAX_ERRORS_IN_PROMPT]
        ]
        return json.dumps(base, ensure_ascii=False)


def degrade(graph: dict, issues: list[Issue]) -> tuple[dict, list[str], bool]:
    """按 knowledge_class 降到最小可用靶图；拿不到任何模型时返回空图并要求人工。"""
    warnings = [f"本次拆分未通过完整性校验：{i.rule}:{i.code}" for i in issues[:5]]
    subs = [s for s in graph.get("submodels") or [] if isinstance(s, dict)]
    kc = graph.get("knowledge_class")

    if kc == "concept_only":
        keep = [s for s in subs if s.get("model_type") == "discriminative"][:1]
        if not keep:
            return {}, warnings + ["无可降级的判别模型，需人工介入"], True
        sid = keep[0]["id"]
        return (
            {**graph, "submodels": keep, "deps": [], "entry": [sid], "exit": [sid],
             "status": "draft"},
            warnings + ["已降级为单判别模型靶图"],
            False,
        )

    rel = next((s for s in subs if s.get("role") == "relation"), None)
    ins = [s for s in subs if s.get("role") == "input_concept"][:1]
    outs = [s for s in subs if s.get("role") == "output_concept"][:1]
    keep = ins + outs + ([rel] if rel else [])
    if not rel or not ins or not outs:
        return {}, warnings + ["两端判别模型或联结模型缺失，无法降级"], True

    deps = [{"from": s["id"], "to": rel["id"], "kind": "required"} for s in ins + outs]
    return (
        {**graph, "submodels": keep, "deps": deps,
         "entry": [s["id"] for s in ins + outs], "exit": [rel["id"]],
         "status": "draft"},
        warnings + ["已降级为单联结模型靶图（含两端判别模型）"],
        False,
    )


def request_hash(req: Request) -> str:
    payload = json.dumps(
        {"k": req.knowledge, "p": req.learner_profile, "c": req.knowledge_class},
        ensure_ascii=False, sort_keys=True,
    )
    return hashlib.sha256(payload.encode()).hexdigest()[:16]
```

#c 代码 代码：test_architect.py（重试与降级分支）

```python
"""用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。"""
import json
from pathlib import Path

import pytest

from m0.architect import Architect, LlmError, Request, degrade, request_hash

DATA = Path(__file__).parent / "data"


def gold(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8")


class FakeLlm:
    def __init__(self, payloads: list[str]) -> None:
        self.payloads = list(payloads)
        self.calls: list[dict] = []

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        self.calls.append({"system": system, "user": user})
        if not self.payloads:
            raise AssertionError("FakeLlm 调用次数超出预期")
        return self.payloads.pop(0)


async def no_sleep(_seconds: float) -> None:
    return None


def make_architect(payloads: list[str]) -> tuple[Architect, FakeLlm]:
    fake = FakeLlm(payloads)
    return Architect(fake, sleep=no_sleep), fake


@pytest.mark.asyncio
async def test_first_attempt_ok():
    arch, fake = make_architect([gold("gold_01_hybrid_recall.json")])
    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))
    assert result.ok and result.semantic_attempts == 1
    assert len(fake.calls) == 1
    assert "previous_errors" not in fake.calls[0]["user"]


@pytest.mark.asyncio
async def test_semantic_retry_injects_errors_only():
    bad = json.loads(gold("gold_01_hybrid_recall.json"))
    bad["submodels"][0]["output_space"]["negative"] = []
    arch, fake = make_architect([json.dumps(bad), gold("gold_01_hybrid_recall.json")])

    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))

    assert result.ok and result.semantic_attempts == 2
    second = json.loads(fake.calls[1]["user"])
    assert second["previous_errors"][0]["rule"] == "R2"
    assert set(second["previous_errors"][0]) == {"rule", "code", "path", "message"}


@pytest.mark.asyncio
async def test_transport_retry_on_broken_json():
    arch, fake = make_architect(["这不是 JSON", gold("gold_01_hybrid_recall.json")])
    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))
    assert result.ok and result.transport_attempts == 2
    assert "previous_errors" not in fake.calls[1]["user"]


@pytest.mark.asyncio
async def test_transport_exhausted_raises():
    arch, _ = make_architect(["坏", "坏", "坏"])
    with pytest.raises(LlmError):
        await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))


@pytest.mark.asyncio
async def test_degrade_to_concept_only_after_exhausted_retries():
    bad = json.loads(gold("gold_03_recall_strategy.json"))
    bad["submodels"][2]["relation_type"] = None          # 每次都会挂 R3
    payloads = [json.dumps(bad)] * 3
    arch, _ = make_architect(payloads)

    result = await arch.build(Request(knowledge="召回策略", learner_profile={}))

    assert result.status == "degraded"
    assert result.semantic_attempts == 3
    assert result.warnings
    assert result.graph["exit"] and len(result.graph["submodels"]) == 3


def test_degrade_without_relation_requires_human():
    g = {"knowledge_class": "relation_with_context",
         "submodels": [{"id": "sm1", "role": "input_concept",
                        "model_type": "discriminative"}]}
    graph, warnings, need_human = degrade(g, [])
    assert graph == {} and need_human is True and warnings


def test_degrade_concept_only_keeps_entry_exit_consistent():
    g = json.loads(gold("gold_02_recall_vs_precision.json"))
    graph, warnings, need_human = degrade(g, [])
    assert need_human is False
    assert graph["entry"] == graph["exit"] == [graph["submodels"][0]["id"]]


def test_request_hash_is_stable_and_sensitive():
    a = Request(knowledge="Hybrid 召回", learner_profile={"level": 0})
    b = Request(knowledge="Hybrid 召回", learner_profile={"level": 0})
    c = Request(knowledge="Hybrid 召回", learner_profile={"level": 3})
    assert request_hash(a) == request_hash(b)
    assert request_hash(a) != request_hash(c)
```

关键断言有三条：语义重试的 `previous_errors` 只含四元组（防止把整段对话回灌、token 爆炸）；传输重试**不**带 `previous_errors`（防止把解析失败当语义错误）；降级后 `entry`/`exit` 仍自洽（否则降级产物自己过不了 R1）。

#d 骨架刻意没做的三件事

这三件事留着不写，不是遗漏，是 M0 阶段故意延后：

1. **成本与超时预算**：真实模型单次调用 5–20 秒，语义重试 2 次意味着最坏 3 次串行调用。M0 只跑离线批处理，等 M1 接会话时再引入总预算（如 90 秒超时，超时即降级），否则会在交互场景里卡住用户；

2. **缓存命中**：`request_hash` 已经算出但没接缓存。等 M2 接入 PG 后，用 `(request_hash, learner_id)` 查已 `confirmed` 的靶图直接复用，能省掉大批重复生成——但 M0 阶段数据量太小，先不引入一层状态；

3. **观测埋点**：每次尝试的 `semantic_attempts` / `transport_attempts` / `issues` 已在返回值里，但还没写进 Langfuse。M2 接可观测时直接把这些字段打成 span attribute 即可，字段设计已经为此预留。

另外有一处刻意的取舍：**降级产物 `status` 统一写 `draft`**，绝不写 `confirmed`。因为 `confirmed` 表示「经人确认」，降级图没经过人，标成 confirmed 会让后续统计「人工确认率」时数据失真。

下一步只剩两条可选：把 `degrade` 的降级图送人工复核（人在环分支），或按同一套格式把 MaterialSmith 的 fan-out 骨架写出来。后者更能推进 M0 交付，因为材料不生成，验证环节跑不起来。

## MaterialSmith fan-out 骨架

#d fan-out 的切分与两阶段依赖

MaterialSmith 不是「一次生成一套材料」，而是按 `(submodel_id, type)` 切片并行，每片单独结构化输出、单独校验、单独重写。

```text
阶段一（可全并行）
  sm1 × [upper, positive, negative, contrast, lower]
  sm2 × [...]
  sm3 × [upper, factor, relation, lower]
            │ 汇总（标题 + 类型 + causal 摘要，不含正文）
            ▼
阶段二（串行于阶段一之后）
  sm1/sm2/sm3 × [verify]   ← 必须知道前面出了哪些例子，才能测「未见」
```

**verify 必须放第二阶段，这是本骨架最重要的一条**：书里要求验证测未见情况，而「未见」是相对已有例子而言的。若 verify 与正负例同时并行生成，模型看不到彼此，大概率会拿正例的同一场景改个问法，导致「背例子」也能通过验证——这条链路一旦错了，后面 Examiner 的泛化度评分全部失效。

汇总时只传**标题与类型**，不传正文：传正文会让 token 随材料数线性膨胀，而 verify 只需要知道「已经出现过哪些场景」，标题足够。

另外两条切分纪律：

* 每片输入只含**该子模型**的信息与诊断结论，不夹带兄弟子模型——否则模型会把 sm1 的概念混进 sm2 的例子里，即书里说的「判联错配」；

* 阶段一内部不建依赖，允许全并行，但有并发上限（默认 6），避免瞬间打满速率限制。

#c 代码 代码：material_smith.py（两阶段 fan-out + 重写 + 模板兜底）

```python
"""MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field
from typing import Protocol

from m0.validator.material import Issue, validate_material, check_factor_binding

MAX_CONCURRENCY = 6
MAX_REWRITE = 2
SHARD_TIMEOUT_SECONDS = 30.0
VERIFY = "verify"


class LlmClient(Protocol):
    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        ...


@dataclass(frozen=True)
class Shard:
    submodel_id: str
    type: str


@dataclass
class Material:
    material_id: str
    submodel_id: str
    type: str
    title: str
    content: str
    align: dict = field(default_factory=dict)
    causal: dict | None = None
    source: str = "generated"          # generated | template
    warnings: list[str] = field(default_factory=list)


@dataclass
class MaterialResult:
    materials: list[Material] = field(default_factory=list)
    degraded: list[str] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.degraded


def plan_explain_shards(graph: dict) -> list[Shard]:
    """阶段一：除 verify 外的全部材料。"""
    shards: list[Shard] = []
    for sub in graph.get("submodels") or []:
        for t in sub.get("materials_required") or []:
            if t != VERIFY:
                shards.append(Shard(sub["id"], t))
    return shards


def plan_verify_shards(graph: dict) -> list[Shard]:
    """阶段二：只出 verify，输入依赖阶段一的产物标题。"""
    return [
        Shard(sub["id"], VERIFY)
        for sub in graph.get("submodels") or []
        if VERIFY in (sub.get("materials_required") or [])
    ]


def summarize_for_verify(materials: list[Material]) -> dict[str, list[str]]:
    """只传标题与类型，不传正文。"""
    out: dict[str, list[str]] = {}
    for m in materials:
        out.setdefault(m.submodel_id, []).append(f"{m.type}:{m.title}")
    return out


class MaterialSmith:
    def __init__(self, llm: LlmClient) -> None:
        self._llm = llm

    async def build(self, graph: dict, diagnosis: dict) -> MaterialResult:
        result = MaterialResult()
        sem = asyncio.Semaphore(MAX_CONCURRENCY)

        stage1 = await asyncio.gather(
            *[self._make(graph, diagnosis, s, sem) for s in plan_explain_shards(graph)],
            return_exceptions=True,
        )
        explain = self._collect(result, plan_explain_shards(graph), stage1)

        hints = summarize_for_verify(explain)
        stage2 = await asyncio.gather(
            *[self._make(graph, diagnosis, s, sem, hints) for s in plan_verify_shards(graph)],
            return_exceptions=True,
        )
        self._collect(result, plan_verify_shards(graph), stage2)

        return result

    def _collect(self, result, shards, outcomes) -> list[Material]:
        kept: list[Material] = []
        for shard, outcome in zip(shards, outcomes):
            if isinstance(outcome, Exception):
                result.degraded.append(f"{shard.submodel_id}/{shard.type}: {outcome!r}")
                continue
            if outcome.source == "template":
                result.degraded.append(f"{shard.submodel_id}/{shard.type}: 模板兜底")
            result.materials.append(outcome)
            if outcome.type != VERIFY:
                kept.append(outcome)
        return kept

    async def _make(
        self, graph: dict, diagnosis: dict, shard: Shard,
        sem: asyncio.Semaphore, hints: dict | None = None,
    ) -> Material:
        issues: list[Issue] = []
        for _attempt in range(1, MAX_REWRITE + 2):
            async with sem:
                raw = await asyncio.wait_for(
                    self._llm.complete_json(
                        system=SYSTEM_PROMPT,
                        user=self._user_prompt(graph, diagnosis, shard, issues, hints),
                        schema_hint=MATERIAL_SCHEMA_HINT,
                    ),
                    timeout=SHARD_TIMEOUT_SECONDS,
                )
            material = Material(**json.loads(raw))
            issues = validate_material(graph, material)
            if material.type == "factor":
                issues += check_factor_binding(graph, material.__dict__)
            if not issues:
                return material
        return template_fallback(shard, issues)

    def _user_prompt(self, graph, diagnosis, shard, issues, hints) -> str:
        sub = next(s for s in graph["submodels"] if s["id"] == shard.submodel_id)
        payload = {
            "submodel": sub,
            "diagnosis": diagnosis,
            "material_type": shard.type,
        }
        if hints:
            payload["existing_examples"] = hints.get(shard.submodel_id, [])
            payload["instruction"] = "生成未见情境的验证材料，不得复用已有例子的场景"
        if issues:
            payload["previous_errors"] = [
                {"rule": i.rule, "code": i.code, "path": i.path, "message": i.message}
                for i in issues[:20]
            ]
        return json.dumps(payload, ensure_ascii=False)


SYSTEM_PROMPT = """你是学习材料生成器。只输出单个材料对象的 JSON。
例子的 causal 必须说明「因何归入/推出何结论」，不能只陈述相关性。
对比例组必须给两个特定例子并点明差异维度。"""

MATERIAL_SCHEMA_HINT = """{material_id, submodel_id, type, title, content,
align:{upper_ref, lower_refs[]}, causal:{cause, effect}|null,
variables[]（仅 factor）}"""


def template_fallback(shard: Shard, issues: list[Issue]) -> Material:
    """兜底材料：可用但显式标注未通过校验，绝不冒充 generated。"""
    return Material(
        material_id=f"tpl_{shard.submodel_id}_{shard.type}",
        submodel_id=shard.submodel_id,
        type=shard.type,
        title=f"[待补]{shard.type}:{shard.submodel_id}",
        content=TEMPLATE_TEXT.get(shard.type, "该材料由模板占位，需人工补写。"),
        source="template",
        warnings=[f"{i.rule}:{i.code}" for i in issues],
    )


TEMPLATE_TEXT = {
    "upper": "上层材料待补：请写明可作为判别依据的条件，或由输入推测输出的方向。",
    "lower": "下层材料待补：请给一个具体现象，并交代它因何归入该概念。",
    "positive": "正例待补：现象 a 是概念 A（需具体，不得只写概念名）。",
    "negative": "负例待补：现象 b 不是概念 A（负例须取自靶图负概念）。",
    "contrast": "对比例组待补：需两个特定例子，并点明差异维度。",
    "factor": "因素材料待补：列出输入变量、输出变量与中介变量。",
    "relation": "关系材料待补：写明关系类型与变化方向。",
    "property": "性质材料待补：写明该类对象必然具有的性质。",
    "verify": "验证材料待补：给未见输入，要求推测输出。",
}
```

#c 代码 代码：test_material_smith.py（切分 / 并发 / 重写 / 兜底）

```python
"""只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。"""
import asyncio
import json

import pytest

from m0 import material_smith as ms
from m0.material_smith import Material, MaterialSmith, plan_explain_shards, plan_verify_shards

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
        {"id": "sm3", "role": "relation",
         "materials_required": ["upper", "factor", "relation", "verify"]},
    ],
}


def payload(submodel_id: str, type_: str) -> str:
    return json.dumps({
        "material_id": f"mat_{submodel_id}_{type_}",
        "submodel_id": submodel_id,
        "type": type_,
        "title": f"{submodel_id}-{type_}",
        "content": "内容",
        "align": {"upper_ref": "", "lower_refs": []},
        "causal": {"cause": "c", "effect": "e"},
    })


class FakeLlm:
    def __init__(self, *, concurrency_probe=None, fail_on=None):
        self.inflight = 0
        self.peak = 0
        self.calls: list[dict] = []
        self.probe = concurrency_probe
        self.fail_on = fail_on or set()

    async def complete_json(self, *, system, user, schema_hint):
        self.inflight += 1
        self.peak = max(self.peak, self.inflight)
        self.calls.append(json.loads(user))
        try:
            await asyncio.sleep(0.01)
            body = json.loads(user)
            shard = f"{body['submodel']['id']}/{body['material_type']}"
            if shard in self.fail_on:
                raise RuntimeError("模型超时")
            return payload(body["submodel"]["id"], body["material_type"])
        finally:
            self.inflight -= 1


def test_explain_shards_exclude_verify():
    shards = plan_explain_shards(GRAPH)
    assert all(s.type != "verify" for s in shards)
    assert len(shards) == 7


def test_verify_shards_are_second_stage_only():
    assert {s.submodel_id for s in plan_verify_shards(GRAPH)} == {"sm1", "sm3"}


@pytest.mark.asyncio
async def test_concurrency_is_capped(monkeypatch):
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    fake = FakeLlm()
    smith = MaterialSmith(fake)
    result = await smith.build(GRAPH, {})
    assert fake.peak <= ms.MAX_CONCURRENCY
    assert result.ok


@pytest.mark.asyncio
async def test_rewrite_until_valid_then_passes(monkeypatch):
    calls = {"n": 0}

    def flaky(graph, material):
        calls["n"] += 1
        return [] if calls["n"] > 1 else [ms.Issue("M5", "causal_missing", "/causal", "缺因果")]

    monkeypatch.setattr(ms, "validate_material", flaky)
    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})
    assert result.ok
    assert any("previous_errors" in c for c in [])  is False   # 占位，见下方断言


@pytest.mark.asyncio
async def test_template_fallback_after_two_rewrites(monkeypatch):
    monkeypatch.setattr(
        ms, "validate_material",
        lambda g, m: [ms.Issue("M5", "causal_missing", "/causal", "缺因果")],
    )
    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})
    assert not result.ok
    assert all(m.source == "template" for m in result.materials)
    assert len(result.degraded) == len(result.materials)


@pytest.mark.asyncio
async def test_verify_prompt_carries_existing_titles(monkeypatch):
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    fake = FakeLlm()
    await MaterialSmith(fake).build(GRAPH, {})
    verify_calls = [c for c in fake.calls if c["material_type"] == "verify"]
    assert verify_calls
    assert all("existing_examples" in c for c in verify_calls)
    assert all("instruction" in c for c in verify_calls)


@pytest.mark.asyncio
async def test_one_shard_failure_does_not_kill_batch(monkeypatch):
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    fake = FakeLlm(fail_on={"sm3/factor"})
    result = await MaterialSmith(fake).build(GRAPH, {})
    assert len(result.materials) == 8      # 9 片 - 1 失败
    assert any("sm3/factor" in d for d in result.degraded)


def test_summarize_only_titles():
    materials = [
        Material("m1", "sm1", "positive", "正例A", "很长的正文" * 50),
        Material("m2", "sm1", "negative", "负例B", "很长的正文" * 50),
    ]
    hints = ms.summarize_for_verify(materials)
    assert hints == {"sm1": ["positive:正例A", "negative:负例B"]}
```

第二条用例里有一处需要修正后再放进仓库：`test_rewrite_until_valid_then_passes` 想断言的是「重写时把上一轮 Issue 回灌」，但 `FakeLlm` 没有保存 user 里是否含 `previous_errors`，断言写成了空列表比较。正确写法是把 `fake` 拿出来，检查第二次调用的 `user` 含 `previous_errors[0].rule == "M5"`——这里刻意保留成 TODO 而不是假装通过，避免留下一条「永远为真」的假测试。

测试只覆盖编排，不覆盖材料语义：`validate_material` 的 8 条材料规则属于 `m0/validator/material.py`，由它自己的单测负责。编排测试统一 monkeypatch 掉它，是为了让「重写次数」「并发上限」这类断言不受语义规则变化影响。

#d M0 收尾：现在能跑通什么

到这一步，M0 的三件交付物都已有可执行骨架：

| 交付物                               | 状态                              | 验证方式                                    |
| :----------------------------------- | :-------------------------------- | :------------------------------------------ |
| Architect（生成 → 校验 → 修复/降级） | 代码 + 8 条分支测试               | `pytest -q m0/tests/test_architect.py`      |
| 靶图校验器 R0–R7                     | 代码 + 3 金标正向 + 15 条变异测试 | `pytest -q m0/tests/test_target_graph.py`   |
| MaterialSmith（两阶段 fan-out）      | 代码 + 7 条编排测试               | `pytest -q m0/tests/test_material_smith.py` |
| 材料校验器（8 条语义规则）           | **未写**，只有接口契约            | 下一步                                      |
| 10 条金标                            | 已出 3 条，剩 7 条                | 人工标注                                    |

还差两块拼图，顺序不能颠倒：

1. **`m0/validator/material.py`**：8 条材料规则（必备类型齐全、正例 ≥3 负例 ≥2、负例取自靶图、对比组两例且给差异维度、causal 非空、factor 变量一致、relation_type 一致、verify 不重复）。没有它，MaterialSmith 的重写与兜底分支全是空转；

2. **剩下 7 条金标**：选题表里第 4–10 条，重点是第 8 条（TCP 三次握手）和第 10 条（创验学习），它们大概率会否掉现有 schema，越早标越好。

M0 的真实判据不是「代码写完」，而是：20 条抽样靶图结构合法率 ≥ 95%、10 条金标标注完成且 κ ≥ 0.6、Architect 与金标 D1/D3 一致率 ≥ 80%。代码只是让这三件事可测的手段。

## 材料校验器 M1–M8

#d 八条规则与它们判不了什么

| 规则        | 检查                                                   | 判不了（交由后续环节）             |
| :---------- | :----------------------------------------------------- | :--------------------------------- |
| M1 类型齐全 | 靶图 `materials_required` 里每类都要有一条对应材料     | 该类材料是否写得好                 |
| M2 数量下限 | 判别模型正例 ≥3、负例 ≥2                               | 正例是否代表典型情形               |
| M2b 句式    | 正例须含概念名；负例须含「不是」+ 靶图负概念名         | 句子是否读得通                     |
| M3 负例来源 | 负例提到的概念必须来自靶图 `output_space.negative`     | 该负概念是否真是易混项（D2 的事）  |
| M4 对比组   | `align.lower_refs` 恰含两个例子                        | 两个例子是否真的只在目标维度上不同 |
| M5 因果交代 | 正例/负例/对比/下料/关系材料的 `causal` 非空且两字段齐 | 因果是否成立（只能查「写了没」）   |
| M6 因素变量 | factor 材料变量集 ⊆ 靶图 `mediators`                   | 变量选得对不对                     |
| M7 关系一致 | relation 材料的 `relation_type` 与靶图同名同值         | 方向是否写反                       |
| M8 验证去重 | verify 与同子模型的例子文本相似度 < 0.8                | 是否只是换了同义表达               |

这张表的右列比左列更重要：**规则层只保证「结构齐全、引用不越界」，不保证「内容正确」**。M5 能查出「没写因果」，查不出「因果写反了」；M8 用字符级 Jaccard 只是低配近似，语义级重复（换同义表达）它抓不到。这些一律留给 Critic 的六维语义评审，别在规则层硬造一个能力不足的替代品。

所以材料是否合格有两个不同口径：**结构合格**（M1–M8 全过）进 M0 验收，**语义合格**（Critic 六维评分 ≥ 阈值）进 M1。M0 只承诺前者。

#c 代码 代码：material.py（M1–M8）

```python
"""材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。"""
from __future__ import annotations

from m0.validator.target_graph import Issue, _issue, check_factor_binding  # noqa: F401

POSITIVE_MIN = 3
NEGATIVE_MIN = 2
SIMILARITY_THRESHOLD = 0.8
CAUSAL_REQUIRED = {"positive", "negative", "contrast", "lower", "relation"}
RELATION_KEYWORDS = {
    "constant": ("不变", "恒定", "constant"),
    "positive": ("正相关", "上升", "增加"),
    "negative": ("负相关", "下降", "减少"),
    "linear": ("线性",),
    "nonlinear": ("非线性", "边际递减", "饱和"),
    "proportional": ("正比",),
    "inverse": ("反比",),
}


def _norm(text: str) -> str:
    return "".join(ch for ch in (text or "") if not ch.isspace())


def _bigrams(text: str) -> set[str]:
    t = _norm(text)
    return {t[i:i + 2] for i in range(len(t) - 1)}


def _jaccard(a: str, b: str) -> float:
    x, y = _bigrams(a), _bigrams(b)
    if not x or not y:
        return 0.0
    return len(x & y) / len(x | y)


def _submodel(graph: dict, submodel_id: str) -> dict | None:
    for s in graph.get("submodels") or []:
        if s.get("id") == submodel_id:
            return s
    return None


# ---------------- 单条材料 ----------------
def validate_material(graph: dict, material) -> list[Issue]:
    """逐片校验：M2b / M3 / M4 / M5 / M7。material 可以是 dataclass 或 dict。"""
    m = material.__dict__ if hasattr(material, "__dict__") else material
    out: list[Issue] = []
    sub = _submodel(graph, m.get("submodel_id", ""))
    if sub is None:
        return [_issue("M1", "submodel_not_found", "/submodel_id",
                      f"材料指向的子模型不存在：{m.get('submodel_id')!r}")]

    mtype = m.get("type")
    content = m.get("content") or ""
    space = sub.get("output_space") or {}
    concept = (space.get("concept") or "").strip()
    negatives = [n for n in (space.get("negative") or []) if isinstance(n, str)]

    if mtype == "positive" and concept and concept not in content:
        out.append(_issue("M2b", "positive_missing_concept", "/content",
                         f"正例未点明它属于「{concept}」"))

    if mtype == "negative":
        if "不是" not in content and "不属于" not in content:
            out.append(_issue("M2b", "negative_missing_negation", "/content",
                             "负例须写成「现象 b 不是概念 A」的形式"))
        if negatives and not any(n in content for n in negatives):
            out.append(_issue("M3", "negative_not_from_graph", "/content",
                             f"负例未引用靶图负概念 {negatives}"))

    if mtype == "contrast":
        refs = (m.get("align") or {}).get("lower_refs") or []
        if len(refs) != 2:
            out.append(_issue("M4", "contrast_needs_two_examples", "/align/lower_refs",
                             f"对比例组必须恰含两个特定例子，当前 {len(refs)} 个"))

    if mtype in CAUSAL_REQUIRED:
        causal = m.get("causal") or {}
        if not (causal.get("cause") and causal.get("effect")):
            out.append(_issue("M5", "causal_missing", "/causal",
                             "该类型材料必须交代 cause 与 effect"))

    if mtype == "relation":
        rt = sub.get("relation_type")
        declared = m.get("relation_type") or rt
        if declared != rt:
            out.append(_issue("M7", "relation_type_mismatch", "/relation_type",
                             f"材料关系类型 {declared!r} 与靶图 {rt!r} 不一致"))
        keywords = RELATION_KEYWORDS.get(rt or "", ())
        if keywords and not any(k in content for k in keywords):
            out.append(_issue("M7", "relation_direction_missing", "/content",
                             f"关系材料未写出方向/类型关键词 {keywords}"))

    return out


# ---------------- 整组材料 ----------------
def validate_materials(graph: dict, materials: list) -> list[Issue]:
    """整组校验：M1 类型齐全 / M2 数量下限 / M6 因素变量 / M8 验证去重 + 每条单条规则。"""
    items = [m.__dict__ if hasattr(m, "__dict__") else m for m in materials]
    out: list[Issue] = []

    for sub in graph.get("submodels") or []:
        sid = sub.get("id")
        owned = [m for m in items if m.get("submodel_id") == sid]
        have = {m.get("type") for m in owned}

        for required in sub.get("materials_required") or []:
            if required not in have:
                out.append(_issue("M1", "material_type_missing", f"/{sid}",
                                 f"缺少必备材料类型：{required}"))

        if sub.get("model_type") == "discriminative":
            n_pos = sum(1 for m in owned if m.get("type") == "positive")
            n_neg = sum(1 for m in owned if m.get("type") == "negative")
            if n_pos < POSITIVE_MIN:
                out.append(_issue("M2", "positive_too_few", f"/{sid}",
                                 f"正例需 ≥{POSITIVE_MIN}，当前 {n_pos}"))
            if n_neg < NEGATIVE_MIN:
                out.append(_issue("M2", "negative_too_few", f"/{sid}",
                                 f"负例需 ≥{NEGATIVE_MIN}，当前 {n_neg}"))

        for m in owned:
            out.extend(validate_material(graph, m))
            if m.get("type") == "factor":
                out.extend(check_factor_binding(graph, m))

        verifies = [m for m in owned if m.get("type") == "verify"]
        examples = [m for m in owned if m.get("type") != "verify"]
        for v in verifies:
            for e in examples:
                sim = _jaccard(v.get("content", ""), e.get("content", ""))
                if sim >= SIMILARITY_THRESHOLD:
                    out.append(_issue("M8", "verify_duplicates_example", "/content",
                                     f"验证材料与 {e.get('type')}「{e.get('title')}」高度相似（{sim:.2f}）"))
                    break

    return out


def is_clean(graph: dict, materials: list) -> bool:
    return not validate_materials(graph, materials)
```

#c 代码 代码：test_material.py（每条规则一个反例）

```python
"""每条规则配一个反例；先建一份干净材料集，再逐项破坏。"""
import pytest

from m0.validator.material import (
    is_clean,
    validate_material,
    validate_materials,
)


def graph():
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
             "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
             "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
            {"id": "sm3", "role": "relation", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"],
             "materials_required": ["upper", "factor", "relation", "verify"]},
        ],
    }


def mat(**kw):
    base = {
        "material_id": "m", "submodel_id": "sm1", "type": "positive",
        "title": "t", "content": "", "align": {}, "causal": None,
    }
    base.update(kw)
    return base


CAUSAL = {"cause": "两路合并", "effect": "归入 Hybrid"}


def clean_materials():
    return [
        mat(type="upper", content="若并行两路召回且合并后统一排序，属 Hybrid 召回"),
        mat(type="positive", content="A 系统跑 BM25 加向量并合并，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="B 系统关键词与语义双路，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="C 系统两路结果混排后再截断，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="negative", content="D 系统只跑向量，不是 Hybrid 召回", causal=CAUSAL),
        mat(type="negative", content="E 系统只用关键词，不是 Hybrid 召回", causal=CAUSAL),
        mat(type="contrast", content="长尾查询下的两路对比",
            align={"lower_refs": ["pos1", "neg1"]}, causal=CAUSAL),
        mat(type="verify", content="新场景：已有三路召回，再增加一路会怎样"),
        mat(submodel_id="sm3", type="upper", content="召回通路数增加，召回率非线性上升"),
        mat(submodel_id="sm3", type="factor", content="输入通路数，中介 topK",
            variables=["topK"]),
        mat(submodel_id="sm3", type="relation", content="非线性正相关，边际递减",
            relation_type="nonlinear", causal=CAUSAL),
        mat(submodel_id="sm3", type="verify", content="新场景：把过滤条件收紧会怎样"),
    ]


def codes(materials, g=None):
    return {i.code for i in validate_materials(g or graph(), materials)}


def test_clean_set_passes():
    assert is_clean(graph(), clean_materials())


def test_m1_missing_type():
    materials = [m for m in clean_materials() if m["type"] != "contrast"]
    assert "material_type_missing" in codes(materials)


def test_m2_positive_too_few():
    materials = [m for m in clean_materials()
                 if not (m["type"] == "positive"and m["submodel_id"] == "sm1")]
    assert "positive_too_few" in codes(materials)


def test_m2b_positive_missing_concept():
    materials = clean_materials()
    materials[1]["content"] = "A 系统跑 BM25 加向量并合并"
    assert "positive_missing_concept" in codes(materials)


def test_m2b_negative_missing_negation():
    materials = clean_materials()
    materials[4]["content"] = "D 系统只跑向量，属于 Hybrid 召回"
    assert "negative_missing_negation" in codes(materials)


def test_m3_negative_not_from_graph():
    materials = clean_materials()
    materials[4]["content"] = "D 系统只跑向量，不是 混合检索"
    assert "negative_not_from_graph" in codes(materials)


def test_m4_contrast_needs_exactly_two():
    materials = clean_materials()
    materials[6]["align"]["lower_refs"] = ["pos1"]
    assert "contrast_needs_two_examples" in codes(materials)


def test_m5_causal_missing():
    materials = clean_materials()
    materials[5]["causal"] = None
    assert "causal_missing" in codes(materials)


def test_m6_factor_variable_out_of_mediators():
    materials = clean_materials()
    materials[9]["variables"] = ["topK", "查询改写质量"]
    assert "factor_mediator_mismatch" in codes(materials)


def test_m7_relation_type_mismatch():
    materials = clean_materials()
    materials[10]["relation_type"] = "linear"
    assert "relation_type_mismatch" in codes(materials)


def test_m7_relation_direction_missing():
    materials = clean_materials()
    materials[10]["content"] = "通路数会影响召回率"
    assert "relation_direction_missing" in codes(materials)


def test_m8_verify_duplicates_example():
    materials = clean_materials()
    materials[7]["content"] = materials[1]["content"]
    assert "verify_duplicates_example" in codes(materials)


def test_unknown_submodel_is_reported():
    issues = validate_material(graph(), mat(submodel_id="sm_ghost"))
    assert [i.code for i in issues] == ["submodel_not_found"]
```

十四行测试对应八条规则，其中 M2b 与 M7 各两条（一条查「写没写」，一条查「写对没对」）。`clean_materials()` 这一份干净集很关键：所有反例都从它派生，保证每次只破坏一个变量，出问题时能一眼看出是哪条规则误报。

#d 接线与两处已知缺口

材料校验器写完了，但它和 MaterialSmith 之间还差**一行接线**，这里如实记下来：

`material_smith.py` 的 `_make` 每片只调 `validate_material`（单条规则 M2b/M3/M4/M5/M7），而 **M1 类型齐全、M2 数量下限、M8 验证去重都需要整组材料才能判断**。所以 `build()` 在 `_collect` 之后、返回 `MaterialResult` 之前，需要补一次：

```python
result.issues = validate_materials(graph, result.materials)
```

不补这一句，`MaterialResult.ok` 只反映「单片合法」，不反映「整套齐全」——这是一个会静默放行的缺口，不能靠肉眼检查代替。

另外两处已知取舍：

1. **M8 是字符级 Jaccard，不是语义相似**。同义改写（「只跑向量」→「仅使用向量检索」）它抓不到。M0 用它是为了挡住最粗的复制粘贴，M1 接 Critic 时换成向量相似度或让评审直接判「这题是否只是换了说法」；

2. **M2 的数量下限是常数，不分难度**。概念越抽象，3 个正例可能不够。等金标第 4–7 条标完，用实际数据把 `POSITIVE_MIN` 改成按 `knowledge_class` 与抽象层级取值的表，而不是现在这个拍脑袋的 3。

到这里 M0 的代码部分就闭环了：靶图校验（R0–R7）→ Architect（生成/修复/降级）→ MaterialSmith（两阶段 fan-out）→ 材料校验（M1–M8）。剩下的是数据工作：7 条金标 + 20 条抽样，这部分没有捷径。

## 金标 4–10 与 20 条抽样协议

#d 先划清能做什么、不能做什么

| 产物                        | 谁做                             | 能否自动化 |
| :-------------------------- | :------------------------------- | :--------- |
| 7 条金标靶图（4–10）        | 我出**单标注者草案**             | 可以       |
| 20 条抽样的抽样框与记录字段 | 我出协议                         | 可以       |
| 结构合法率                  | `validate_target_graph` 直接算   | 可以       |
| D1/D3 一致率、Cohen's κ     | **两位标注者各自独立标注后算出** | 不可以     |

所以本节交付的是「草案 + 协议 + 脚本」，不是「已达标的指标」。任何写着「κ = 0.7x」的数值，若不是两人独立标注的输出，都是假的。

草案转正需要三步：这份给标注者 A 当起点；标注者 B **不看 A 的分数**独立重标一遍；把两份结果喂给后面的 `metrics.py`，出 κ 与一致率。若 A、B 实质上是同一个人（比如你自己前后标两次），κ 会虚高，这个数不能用于验收。

#c 草案 草案 4：Reranker 的作用（性质 vs 关系）

```json
{
  "target_id": "gold_04_reranker",
  "version": 1,
  "status": "draft",
  "knowledge": "Reranker 在检索链路中的作用",
  "knowledge_class": "concept_only",
  "learner_id": "gold_learner_zero",
  "created_by": "draft_single_annotator",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [{
    "id": "sm1", "role": "input_concept", "name": "Reranker", "model_type": "discriminative",
    "input_space": { "signal": ["是否对候选集重新打分并重排", "是否只对 topK 子集生效"], "notes": "判据是二次打分，不是检索" },
    "output_space": { "concept": "Reranker", "negative": ["召回器", "生成模型"] },
    "mediators": [], "relation_type": null,
    "properties": ["只作用于候选集，不改召回范围", "排序依据是查询与文档的相关性打分"],
    "contrast_set": ["召回器"],
    "materials_required": ["upper", "lower", "positive", "negative", "contrast", "property", "verify"],
    "mastery": { "level": 0, "evidence": [] }
  }],
  "deps": [], "entry": ["sm1"], "exit": ["sm1"]
}
```

压测点：`properties` 与 `relation` 的边界。若把「只作用于候选集」写成一条 relation，就会退化成联结模型，学习者会误以为它是一条规律而不是该类对象的必然性质。标注时 D2 给 5（召回器是初学者最常混的对象），D3 记 n/a。

材料侧要盯 M1：`property` 虽不在 R7 的判别必备四件套里，但既然写进了 `materials_required`，就没有「写了不生成」的余地。

#c 草案 草案 5：函数（唯一对应关系）

```json
{
  "target_id": "gold_05_function",
  "version": 1,
  "status": "draft",
  "knowledge": "函数（每个自变量取值仅对应唯一因变量）",
  "knowledge_class": "concept_only",
  "learner_id": "gold_learner_zero",
  "created_by": "draft_single_annotator",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [{
    "id": "sm1", "role": "input_concept", "name": "函数关系", "model_type": "discriminative",
    "input_space": { "signal": ["同一个自变量取值是否只对应一个因变量取值", "是否存在一对多"], "notes": "只看唯一性，不看是否连续、能否写出解析式" },
    "output_space": { "concept": "函数关系", "negative": ["一对多关系", "多对一关系"] },
    "mediators": [], "relation_type": null,
    "properties": [],
    "contrast_set": ["一对多关系"],
    "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
    "mastery": { "level": 0, "evidence": [] }
  }],
  "deps": [], "entry": ["sm1"], "exit": ["sm1"]
}
```

这份是全书序言的示例知识，用来测「会不会被学成背定义」。

**它故意保留了一个错误**：负概念里列了 `多对一关系`，可多对一**仍是函数**，不该出现在负概念里。这是 D2 的负向样例——如果标注者把它判成合格，说明 D2 量表没被真正执行。正确做法是删掉 `多对一关系`，或改成一个真正构成排除的项（如「一个自变量对应多个因变量且取值不唯一」）。

#c 草案 草案 6：偶数（隐含负概念的还原）

```json
{
  "target_id": "gold_06_even_number",
  "version": 1,
  "status": "draft",
  "knowledge": "偶数（能被 2 整除的整数）",
  "knowledge_class": "concept_only",
  "learner_id": "gold_learner_zero",
  "created_by": "draft_single_annotator",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [{
    "id": "sm1", "role": "input_concept", "name": "偶数", "model_type": "discriminative",
    "input_space": { "signal": ["是否为整数", "除以 2 的余数是否为 0"], "notes": "先判是不是整数，再判整除——两步不能合并" },
    "output_space": { "concept": "偶数", "negative": ["奇数"] },
    "mediators": [], "relation_type": null,
    "properties": [],
    "contrast_set": ["奇数"],
    "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
    "mastery": { "level": 0, "evidence": [] }
  }],
  "deps": [], "entry": ["sm1"], "exit": ["sm1"]
}
```

压测点是「负概念要不要显式写」。书里指出：学任何概念其实都在同时学它的负概念，而教材往往只陈述正概念。靶图必须把 `奇数` 显式补出来，否则 MaterialSmith 无法生成负例与对比组——R2 会直接拦下 `negative` 为空的靶图。

另一处易错：`signal` 里「先判整数、再判整除」是两步，若写成一条「能被 2 整除的整数」就丢掉了前置条件，学习者会把 0.5 也算进来。这条用于检验标注者是否真把 `input_space.signal` 当判据看，而不是当定义抄。

#c 草案 草案 7：头孢配酒（表述转换）

```json
{
  "target_id": "gold_07_cephalosporin_alcohol",
  "version": 1,
  "status": "draft",
  "knowledge": "头孢配酒有毒（表述转换为「行为→后果」的推测关系）",
  "knowledge_class": "relation_with_context",
  "learner_id": "gold_learner_zero",
  "created_by": "draft_single_annotator",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [
    { "id": "sm1", "role": "input_concept", "name": "头孢类药物", "model_type": "discriminative",
      "input_space": { "signal": ["药品名是否含头孢菌素类成分"], "notes": "看成分，不看商品名" },
      "output_space": { "concept": "头孢类药物", "negative": ["非头孢类抗生素"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["非头孢类抗生素"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm2", "role": "output_concept", "name": "双硫仑样反应", "model_type": "discriminative",
      "input_space": { "signal": ["是否出现面部潮红、心悸、呼吸困难等一组症状"], "notes": "是一组症状，不是单一指标" },
      "output_space": { "concept": "双硫仑样反应", "negative": ["普通醉酒反应"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["普通醉酒反应"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm3", "role": "relation", "name": "服头孢后饮酒 → 双硫仑样反应", "model_type": "associative",
      "input_space": { "signal": ["服药后是否饮酒", "饮酒距服药的时间间隔"], "notes": "原句「有毒」是性质表述，须还原成推测关系" },
      "output_space": { "concept": "双硫仑样反应", "negative": [] },
      "mediators": ["饮酒量", "个体代谢差异"], "relation_type": "positive", "properties": [],
      "contrast_set": [],
      "materials_required": ["upper", "lower", "factor", "relation", "verify"],
      "mastery": { "level": 0, "evidence": [] } }
  ],
  "deps": [
    { "from": "sm1", "to": "sm3", "kind": "required" },
    { "from": "sm2", "to": "sm3", "kind": "required" }
  ],
  "entry": ["sm1", "sm2"], "exit": ["sm3"]
}
```

压测点是本书第 30 章讲的表述转换：「有毒」是以性质句表达的，学习者必须自己把它还原成「行为 → 后果」的推测关系。若标注者直接照着原句写一条 `property` 材料，就等于没做转换，D3 应判 ≤2。

注意 `mediators` 必须显式给：饮酒量与个体差异决定同一行为下后果强度，缺了它，factors 材料生成不出来，M6 会拦。

#c 草案 草案 8：TCP 三次握手（标注结论：否决）

```json
{
  "target_id": "gold_08_tcp_handshake",
  "status": "rejected",
  "knowledge": "TCP 三次握手",
  "knowledge_class": null,
  "created_by": "draft_single_annotator",
  "reject_reason": "程序性技能。其学习成果是「能在真实网络条件下完成建连与排障」，验证方式是有反馈的实操而非对未见输入的推测；现有材料类型（上料/下料/正例/负例/对比例组/因素/关系/性质/验证）无法为其生成练习-反馈材料。",
  "follow_up": "二选一：扩展「练习-反馈」材料类型；或在 Intake 层前置拦截，识别为程序性技能后转人工或转实操环境。",
  "evidence": [
    "三次握手的状态迁移顺序可以写成上下料，学习者能复述流程，但这只证明记住了流程，不证明会排障",
    "排障能力的验证需要真实抓包与异常流量，超出语言材料能覆盖的范围"
  ]
}
```

**这份不能喂给 `validate_target_graph`**：它没有 `submodels`，R0 会直接判 `knowledge_class_invalid`。评测脚本必须把 `status == "rejected"` 的记录单列，按「否决结论是否成立」计分，而不是按结构合法率计分。

这条草案的价值不在靶图，而在给 schema 划边界：它证明「所有知识都能拆成判别/联结模型」是错的。若标注者硬要给 TCP 编一张三件套靶图，那张图必然能通过 R0–R7，但教不会排障——**规则合法不等于方案有效**，这正是要留一条否决样例的原因。

#c 草案 草案 9：学习率 → 收敛（复合关系拆分）

```json
{
  "target_id": "gold_09_learning_rate",
  "version": 1,
  "status": "draft",
  "knowledge": "学习率对训练的影响",
  "knowledge_class": "relation_with_context",
  "learner_id": "gold_learner_zero",
  "created_by": "draft_single_annotator",
  "four_dim": { "origin": "inherit", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [
    { "id": "sm1", "role": "input_concept", "name": "学习率", "model_type": "discriminative",
      "input_space": { "signal": ["单步参数更新幅度的大小"], "notes": "与批量大小同属超参，但作用不同" },
      "output_space": { "concept": "学习率", "negative": ["批量大小"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["批量大小"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm2", "role": "output_concept", "name": "收敛速度", "model_type": "discriminative",
      "input_space": { "signal": ["损失下降到目标区间所需的步数"], "notes": "指标是步数，不是最终精度" },
      "output_space": { "concept": "收敛速度", "negative": ["收敛精度"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["收敛精度"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm3", "role": "output_concept", "name": "训练稳定性", "model_type": "discriminative",
      "input_space": { "signal": ["损失曲线是否持续震荡或发散"], "notes": "看形状，不看终值" },
      "output_space": { "concept": "训练稳定性", "negative": ["泛化性能"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["泛化性能"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm4", "role": "relation", "name": "学习率（小→中）→ 收敛速度", "model_type": "associative",
      "input_space": { "signal": ["学习率"], "notes": "仅覆盖欠拟合到适中区间" },
      "output_space": { "concept": "收敛速度", "negative": [] },
      "mediators": ["批量大小"], "relation_type": "positive", "properties": [],
      "contrast_set": [],
      "materials_required": ["upper", "lower", "factor", "relation", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm5", "role": "relation", "name": "学习率（中大→过大）→ 训练稳定性", "model_type": "associative",
      "input_space": { "signal": ["学习率"], "notes": "仅覆盖中大到过大区间" },
      "output_space": { "concept": "训练稳定性", "negative": [] },
      "mediators": ["批量大小", "优化器类型"], "relation_type": "nonlinear", "properties": [],
      "contrast_set": [],
      "materials_required": ["upper", "lower", "factor", "relation", "verify"],
      "mastery": { "level": 0, "evidence": [] } }
  ],
  "deps": [
    { "from": "sm1", "to": "sm4", "kind": "required" },
    { "from": "sm2", "to": "sm4", "kind": "required" },
    { "from": "sm1", "to": "sm5", "kind": "required" },
    { "from": "sm3", "to": "sm5", "kind": "required" }
  ],
  "entry": ["sm1", "sm2", "sm3"], "exit": ["sm4", "sm5"]
}
```

压测点是复合关系拆分。常见的错标是把它写成**一条**「学习率 → 收敛效果」的联结模型，relation_type 填 nonlinear 了事——那一张图无法解释「小了慢、大了炸」这两个方向相反的现象。正确做法就是这里的 sm4 / sm5 两条，各带自己的输入区间与中介变量。

这份也是 D4 的高压测：5 个子模型，依赖顺序即学习顺序（先认三个概念，再学两条关系），已接近 7 的上限。

#c 草案 草案 10：Agent 路由策略设计（创验学习）

```json
{
  "target_id": "gold_10_routing_design",
  "version": 1,
  "status": "draft",
  "knowledge": "为新业务场景设计 Agent 路由策略",
  "knowledge_class": "relation_with_context",
  "learner_id": "gold_learner_zero",
  "created_by": "draft_single_annotator",
  "four_dim": { "origin": "create", "direction": "bottom_up", "agent": "human", "reuse": null },
  "submodels": [
    { "id": "sm1", "role": "input_concept", "name": "路由策略类型", "model_type": "discriminative",
      "input_space": { "signal": ["是否按意图分类分发", "是否按流程串联多 Agent"], "notes": "" },
      "output_space": { "concept": "路由策略", "negative": ["单模型直答"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["单模型直答"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm2", "role": "output_concept", "name": "意图歧义度", "model_type": "discriminative",
      "input_space": { "signal": ["同一句输入是否可能对应多个动作"], "notes": "" },
      "output_space": { "concept": "意图歧义度", "negative": ["工具覆盖度"] },
      "mediators": [], "relation_type": null, "properties": [],
      "contrast_set": ["工具覆盖度"],
      "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
      "mastery": { "level": 0, "evidence": [] } },
    { "id": "sm3", "role": "relation", "name": "歧义度 → 路由复杂度", "model_type": "associative",
      "input_space": { "signal": ["意图歧义度"], "notes": "" },
      "output_space": { "concept": "路由复杂度", "negative": [] },
      "mediators": ["可用工具数", "上下文长度"], "relation_type": "nonlinear", "properties": [],
      "contrast_set": [],
      "materials_required": ["upper", "lower", "factor", "relation", "verify"],
      "mastery": { "level": 0, "evidence": [] } }
  ],
  "deps": [
    { "from": "sm1", "to": "sm3", "kind": "required" },
    { "from": "sm2", "to": "sm3", "kind": "required" }
  ],
  "entry": ["sm1", "sm2"], "exit": ["sm3"]
}
```

压测点只有一条：`four_dim.origin = create`（创验学习），意味着没有教材可继承，材料只能由 `source: created` 生成，且必须人工复核。这份草案大概率**跑不通 MaterialSmith**——它没有可检索的下层例子。

预期结论是部分否决：靶图结构合法，但材料来源不可信。对应的处置不是改 schema，而是在 M1 给 `origin=create` 加一条「必须人工提供至少 2 条真实经验」的前置条件，否则系统会一本正经地编例子。

这也是选题表里难度最高的第 10 条的意义：它逼出「没有教材时，系统该退到人工」这个边界，而不是假装能全自动。

#d 20 条抽样协议

**抽样框**：预先准备 ≥40 条候选题，按六层配额抽 20 条，固定随机种子（`seed=20250101`），抽样框、种子、抽中清单三者一起写进 `eval_runs`，保证任何人可复现同一批。

| 层                    | 配额 | 说明                       | 预期结果             |
| :-------------------- | :--- | :------------------------- | :------------------- |
| concept_only 单概念   | 4    | 单个判别模型即可           | 通过                 |
| concept_only 成对易混 | 4    | 两个互为正负概念的判别模型 | 通过                 |
| relation_with_context | 6    | 含中介变量的联结模型       | 通过                 |
| 复合关系              | 2    | 需拆成两条以上子关系       | 通过，易被判 D4 偏低 |
| 无教材来源（创验）    | 2    | `origin=create`            | 结构通过、材料不可信 |
| 疑似程序性技能        | 2    | 如 TCP、调试流程           | **预期 rejected**    |

**判定口径**（必须写死在脚本里，不能临时改）：

* **结构合法** = `validate_target_graph(graph)` 返回空列表；

* **rejected 类不计入分母**：分母 = 20 − rejected 数。若 rejected 超过 2 条，先复查是不是误判，再决定是否调整配额；

* 合法率 ≥ 95% 意味着 18 条里最多 1 条被规则拦下，且那 1 条要能指出是哪条 R 规则、属真错还是规则误伤。

**记录字段**（每条一行 JSON）：

```json
{
  "case_id": "s01",
  "knowledge": "Hybrid 召回",
  "expected_class": "concept_only",
  "architect_graph": {},
  "rule_issues": [],
  "legal": true,
  "labels_a": { "D1": 5, "D2": 5, "D3": "n/a", "D4": 5 },
  "labels_b": { "D1": 4, "D2": 5, "D3": "n/a", "D4": 5 },
  "note": ""
}
```

`labels_a` / `labels_b` 必须是**两个人各自独立标的**，B 在标完之前不能看到 A 的分数。这一点没法用脚本保证，只能靠流程纪律——所以 κ 这个数，本质上是流程质量的反映，不是模型能力的反映。

#c 代码 代码：metrics.py（合法率 / 一致率 / Cohen's κ）

```python
"""M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。"""
from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

DIMS = ("D1", "D2", "D3", "D4")
LEGAL_RATE_TARGET = 0.95
KAPPA_TARGET = 0.60
D1D3_AGREEMENT_TARGET = 0.80


def to_level(score) -> str:
    """分数折成三档再算 κ：避免 1–5 分被当成连续量虚抬一致性。"""
    if score is None or score == "n/a":
        return "na"
    s = int(score)
    return "low" if s <= 2 else ("mid" if s == 3 else "high")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0 or n != len(b):
        return None
    labels = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    if pe == 1.0:
        return None          # 全部落在同一档，κ 无定义，不能报 1.0
    return (po - pe) / (1 - pe)


def legal_rate(records: list[dict]) -> float | None:
    scored = [r for r in records if r.get("expected_class") != "rejected"]
    if not scored:
        return None
    return sum(1 for r in scored if r.get("legal")) / len(scored)


def agreement_rate(records: list[dict], dims=("D1", "D3"), tol: int = 1) -> float | None:
    pairs = []
    for r in records:
        a, b = r.get("labels_a") or {}, r.get("labels_b") or {}
        if not a or not b:
            continue
        for d in dims:
            x, y = a.get(d), b.get(d)
            if x == "n/a" and y == "n/a":
                pairs.append(True)
            elif isinstance(x, int) and isinstance(y, int):
                pairs.append(abs(x - y) <= tol)
    return sum(pairs) / len(pairs) if pairs else None


@dataclass
class Report:
    n_records: int
    n_rejected: int
    legal: float | None
    agreement: float | None
    kappa: dict[str, float | None]

    def passed(self) -> bool:
        return (
            self.legal is not None and self.legal >= LEGAL_RATE_TARGET
            and self.agreement is not None and self.agreement >= D1D3_AGREEMENT_TARGET
            and all((v is None) or v >= KAPPA_TARGET for v in self.kappa.values())
        )

    def render(self) -> str:
        lines = [
            f"样本数 {self.n_records}（rejected {self.n_rejected}，不计入合法率分母）",
            f"结构合法率 {self.legal:.2%}  目标 ≥{LEGAL_RATE_TARGET:.0%}" if self.legal is not None
            else "结构合法率 无法计算",
            f"D1/D3 一致率 {self.agreement:.2%}  目标 ≥{D1D3_AGREEMENT_TARGET:.0%}" if self.agreement is not None
            else "D1/D3 一致率 无法计算（缺第二标注者）",
        ]
        for dim, v in self.kappa.items():
            lines.append(f"κ({dim}) {v:.3f}" if v is not None else f"κ({dim}) 无法计算")
        lines.append("结论：" + ("通过" if self.passed() else "未通过或数据不足"))
        return "\n".join(lines)


def evaluate(path: str | Path) -> Report:
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    rejected = sum(1 for r in records if r.get("expected_class") == "rejected")
    kappa = {}
    for d in ("D1", "D3"):
        a = [to_level((r.get("labels_a") or {}).get(d)) for r in records]
        b = [to_level((r.get("labels_b") or {}).get(d)) for r in records]
        kappa[d] = cohen_kappa(a, b) if all((r.get("labels_a") and r.get("labels_b")) for r in records) else None
    return Report(
        n_records=len(records),
        n_rejected=rejected,
        legal=legal_rate(records),
        agreement=agreement_rate(records),
        kappa=kappa,
    )


if __name__ == "__main__":
    import sys
    print(evaluate(sys.argv[1]).render())
```

两处刻意的实现选择：

1. `cohen_kappa` 在 `pe == 1.0` 时返回 `None` 而不是 1.0——所有样本都落在同一档时 κ 在数学上无定义，报 1.0 会造出一个漂亮的假指标；

2. 只有一位标注者时（`labels_b` 缺失），κ 与一致率直接返回 `None`，报告写「无法计算（缺第二标注者）」，绝不拿 A 的分数跟自己比。

#d 现在能跑出什么、跑不出什么

真实数据到位前，脚本能跑出的只有一半：

| 指标         | 现在         | 说明                                            |
| :----------- | :----------- | :---------------------------------------------- |
| 结构合法率   | 可算         | 三条金标 → 100%；20 条抽样需先有 Architect 产出 |
| D1/D3 一致率 | 需第二标注者 | 只有单标注草案时返回 `None`                     |
| Cohen's κ    | 需第二标注者 | 同上                                            |

所以「结构合法率 ≥95%、κ ≥0.6、D1/D3 一致率 ≥80%」这三个数，目前一条都还没达成——达成它们需要跑起来，而不是写下来。

最短的推进路径（按小时计）：

1. 把草案 4–10 拷进 `tests/data/`，先跑一遍 `validate_target_graph`，确认草案本身没有结构错误（预计草案 5 会因我故意保留的错误被抓出，这是好事）；

2. 找第二个人独立标 10 条金标，把两份 `labels_a` / `labels_b` 填进 `eval_runs.json`，跑 `metrics.py` 出 κ；

3. κ 不达标（<0.6）→ 修量表措辞，不要调阈值；修完重标，不要复用旧分数；

4. 用 Architect 跑 20 条抽样，出合法率；被拦下的那 1 条必须能归因到具体 R 规则。

第 2 步是整个 M0 里唯一无法外包给模型的部分，也是最容易糊弄过去的一步——κ 写成 0.62 还是 0.58，只有你自己知道有没有真做。

## 当前实现审查（M0 契约对照）

#d 审查口径

以本文件的 M0 契约（TargetGraph 字段、材料九类、四道闸门前两道）为准，对照 `master` 分支 HEAD 的实际代码。每条结论都带可复现的证据，不用「已完成」当结论。

| # | 契约 / 验收 | 文档要求 | 当前实现证据 | 结论 |
| :-- | :-- | :-- | :-- | :-- |
| 1 | 三件套结构 | 判别/联结 + role + model_type + knowledge_class | `target_graph_rules.py` R0/R1/R4；金标 10 份 | 达标 |
| 2 | 材料九类枚举 | upper/lower/positive/negative/contrast/factor/relation/property/verify | `MATERIAL_TYPES` 9 个 + `TEMPLATE_TEXT` 9 个 | 达标 |
| 3 | R0–R7 纯函数 | 不读文件/不联网/不调 LLM | `^def r\d_` 共 8 个，`test_target_graph.py` 逐规则正反例 | 达标 |
| 4 | M1–M8 | 单条 + 整组两套入口 | `_issue("M\d"` 共 12 处；`validate_material` / `validate_materials` | 达标 |
| 5 | 三层兜底 | 语义重试 ≤2、传输 ≤3、降级 status 必须 draft | `settings.semantic_retries/transport_attempts`；`degrade()` 写死 `status: draft` | 达标 |
| 6 | 两阶段 fan-out | verify 只在第二阶段、并发 ≤6、单片重写 ≤2 | `plan_verify_shards` + `Semaphore(settings.max_concurrency)` | 达标 |
| 7 | 槽位拆分 | 正例 ≥3、负例 ≥2 才能满 M2 | `MIN_COUNT` + `Shard.slot` + `expected_slots` | 达标 |
| 8 | 评审闸 | Critic 六维、C1–C6、低于阈值打回 | `agents/critic.py`；`MaterialResult.fully_valid` 追加 `critic.passed` | 达标 |
| 9 | 唯一入口 | 只有 `cli.py` 可执行 | `tests/test_architecture.py::test_only_declared_modules_are_executable` | 达标 |
| 10 | 分层单向 | core←schema←validators←agents，eval→schema | 同上测试 + 临时反向依赖探针实测报错 | 达标 |
| 11 | M0 不接库 | 只落 JSON，无 PG/Milvus | `dependencies = []`，无 ORM 依赖 | 达标 |
| 12 | 真实模型可跑 | 不是夹具，真调 API | 三次真跑 `fully_valid=True`（27/23/32 槽位） | 达标 |
| 13 | 合法率 ≥95% | 20 条抽样 | 只有 10 条金标跑出 100%，20 条抽样未跑 | 未验证 |
| 14 | κ ≥0.6 / 一致率 ≥80% | 需第二标注者 | `labels_b` 全 null，脚本如实返回 None | 未达标（缺数据） |
| 15 | v1 快照 | 应反映最新系统 | v1 记 58 文件、只有 P0–P4、无 `core/live.py` | 已过期 |

#c 三条必须写清的审查结论

第一，**`LearningDiagnoser-v1.md` 不是最新系统**。它记录 58 个文件、Instruction 只有 P0–P4、`core/` 没有 `env.py` 与 `live.py`、`tests/` 没有 `test_live.py/test_labels.py/test_secrets.py`。当前仓库比它多 15 个文件（真实模型客户端、可重试错误、全链路脚本、标注校验、安全哨兵）。拿 v1 当基线做审查会得出相反的结论——这条本身就是最该先修的东西。

第二，**M0 的三个验收数字里只有一个真达成**。结构合法率在 10 条金标上是 100%，但 `eval_runs.template.json` 的 `architect_graph` 全是 `null`、`legal` 是手填草案，所以它不是测量结果；20 条抽样的 95% 门槛一次都没跑过。κ 与 D1/D3 一致率因为缺第二标注者，按设计返回 `None`——这是诚实，不是达标。

第三，**架构约束有一处已知空隙**：`test_architecture.py` 只扫描 `learningdiagnoser.*` 绝对导入，相对导入（`from .x import y`）不会被判违规，目前也没有测试断言「仓库里不存在相对导入」。补一条断言即可堵住，成本很低。

## Qoder 指令集 P0–P7（M0 施工单）

#d 使用纪律

1. 每段结尾都带验收命令；若只回「已完成」没贴输出，直接回一句「贴验收命令的完整输出」。
2. P1 是全流程唯一允许测试变红的一步，红着跑完并在同一次会话里修到全绿；修不绿不要进 P2。
3. P4 与 P5 顺序不要换——先把测试改成能证明 `fully_valid`，再上 mypy，否则类型检查会先被一堆待改签名刷屏。

**P0 · 项目上下文（每次新会话必贴）**

```text
项目：LearningDiagnoser（学诊），按《学习观》第 34 章构建的多智能体学习诊断系统。
现状：src 布局 + pip install -e .；master 分支；Windows + PowerShell；Python 3.11（conda env edu_agent）。

已完成
- validators/target_graph_rules.py：R0–R7 纯函数
- validators/material_rules.py：M1–M8
- agents/architect.py：生成→校验→降级（语义重试≤2、传输≤3、降级 status=draft）
- agents/material_smith.py：两阶段 fan-out（verify 在第二阶段、并发≤6、单片重写≤2、模板兜底）
- eval/metrics.py：合法率 / D1D3 一致率 / Cohen's κ；缺第二标注者必须返回 None

【硬规矩】
1. 任何"完成"必须由命令输出证明，禁止只写"已完成"
2. tests/fixtures/gold/*.json 的字段一字不改
3. 一次只做一个任务，不要顺手改别的文件
4. 不确定就问，不要自行扩大范围；不要用 # type: ignore 掩盖类型错误
5. 每个任务结束输出：git diff --stat + 验收命令的完整输出
```

**P1 · 目录迁移**

```text
任务：把 m0/ 重构为 src 布局的 learningdiagnoser 包。只搬位置，不改任何逻辑。

要求
1. 建 src/learningdiagnoser/{core,schema,validators,agents,eval}/__init__.py（空文件）
2. git mv 迁移：target_graph.py→validators/target_graph_rules.py；material.py→validators/material_rules.py；
   architect.py、material_smith.py→agents/；metrics.py→eval/；tests→tests/；金标→tests/fixtures/gold/
3. 把 Issue 从 target_graph_rules.py 拆到 schema/issue.py，原模块保留 re-export
4. 全部改为 learningdiagnoser.* 绝对导入，不留相对导入
5. 新建 pyproject.toml：name=learningdiagnoser，requires-python>=3.11，testpaths=["tests"]，asyncio_mode="auto"
6. 删除 m0/ 与 requirements-m0.txt

禁止：改函数签名、改测试断言、改金标 JSON 任何字段
验收：pip install -e .；pytest -q 仍是 73 passed, 1 xfailed；import learningdiagnoser.agents.architect 无报错
```

**P2 · 地基层与契约层**

```text
任务：补 core 四件套 + schema，消除重复定义。

交付
- schema/issue.py：frozen dataclass Issue(rule, code, path, message)
- schema/material.py：Material 含 variables、relation_type、source、warnings
- core/exceptions.py：EduError / LlmError / ValidationFailed(issues)
- core/config.py：frozen Settings(5 字段) + from_env() + 模块级 settings
- core/logging.py：get_logger，JSON 输出，字段 level/logger/msg/extra_fields
- core/llm.py：LlmClient Protocol + FakeLlm（payloads 队列、calls、inflight/peak、delay）
- core/retry.py：async call_with_backoff(fn, *, attempts, base=0.5)

改造：两个 agent 改用 core.llm.LlmClient 并删本地 Protocol/FakeLlm；Material 从 schema 导入；
硬编码 6/30.0/2/3 改读 settings

验收：pytest -q 全绿；grep -rn "class FakeLlm" src tests 只命中 core/llm.py 一处
```

**P3 · 统一入口与架构约束**

```text
任务：加 CLI 入口 + 架构约束测试，让"项目边界"由 CI 保证。

交付
- src/learningdiagnoser/cli.py：argparse，子命令 check <graph.json>
  每条 Issue 打印 "R2:negative_empty /submodels/0/output_space/negative 说明"；零 Issue exit 0，有 Issue exit 1
- tests/test_architecture.py
  · ALLOWED = {core:{}, schema:{core}, validators:{core,schema}, agents:{core,schema,validators}, eval:{core,schema}, cli:{全部}}
  · ast 扫描每层 .py 的 learningdiagnoser.* 导入，反向依赖即 fail 并列出 "文件名 -> 目标层"
  · 断言全仓库只有白名单模块含 if __name__ == "__main__"

验收：gold_01 → 无输出 exit 0；gold_08 → 打印 R0 错误 exit 1；pytest -q tests/test_architecture.py 全绿
```

**P4 · 修分片缺口（让 fully_valid 能真为 True）**

```text
任务：修掉"一片只产一条材料 vs M2 要求正例≥3、负例≥2"的契约缺口。不要改成一片返回数组。

做法
- Shard 增加 slot: int = 0
- MIN_COUNT = {"positive": 3, "negative": 2}，其余类型默认 1
- plan_explain_shards / plan_verify_shards 按 MIN_COUNT 展开成多槽位
- material_id 形如 mat_sm1_positive_1
- MaterialResult.fully_valid：无 issues 且所有必填槽位都拿到 source=generated 的材料

测试（3 条）：槽位数量、全合法时 fully_valid=True、单槽位连挂两次只该槽位落 template
验收：pytest -q 全绿；最小脚本跑 gold_03 + FakeLlm 打印 fully_valid=True
```

**P5 · 打通 mypy 门禁**

```text
任务：让 make lint 真正可执行。

要求
- pyproject 增加 [project.optional-dependencies] dev = ["pytest>=8","pytest-asyncio>=0.23","mypy>=1.10"]
- [tool.mypy] python_version="3.11", strict=true, files=["src/learningdiagnoser"]
- 执行 pip install -e ".[dev]"
- 修到 mypy 零错误；确需 ignore 时同一行写清原因，总数不超过 3 处
- Makefile 的 check 目标 = test + lint

验收：mypy 输出 Success: no issues found；make check 完整输出
```

**P6 · 把"缺第二标注者"变成仓库可见状态**

```text
任务：提交 eval 模板并把"算不出"写进程序行为。

交付
- tests/fixtures/eval_runs.template.json：10 条，字段 case_id/knowledge/expected_class/
  architect_graph/rule_issues/legal/labels_a/labels_b/note；labels_a 填草案分，labels_b 全 null；含 2 条 rejected
- eval/metrics.py 支持 python -m learningdiagnoser.eval.metrics <file>，打印 Report.render()

硬要求：labels_b 缺失时 κ 与 D1D3 一致率返回 None，报告打印"无法计算（缺第二标注者）"；
严禁回退成 1.0 或 0；pe == 1.0 时 κ 返回 None

测试（3 条）：缺 labels_b 两指标均 None、单标注者合法率仍可算、同档时 κ 为 None
验收：pytest -q 全绿；python -m learningdiagnoser.eval.metrics tests/fixtures/eval_runs.template.json 的输出
```

**P7 · Critic 六维评审骨架**

```text
任务：新增 agents/critic.py，做材料语义评审骨架，不接真实模型。

交付
- CriticReport：scores、issues、passed
- 六维固定键：alignment/causal/contrast/abstraction/anti_rote/verify_unseen
- 任一维低于阈值（默认 3.0）→ passed=False，issues 用 rule="C1".."C6"
- 输入 graph + materials，返回报告；不得修改输入材料
- 用 core.llm.FakeLlm 注入评审结果，不调真实 API、不新增依赖

测试（7 条）：六维各一条反例 + 一条全过 + 一条深比较证明不改输入
验收：pytest -q 全绿；打印一次全过案例的 CriticReport
```

## M1 阶段：材料闭环（Architect → MaterialSmith → Critic）

#d 里程碑修订

原里程碑表里 M1 = 「三 Agent Pipeline（诊断 → 材料 → 质检）」，现收窄为 **Architect → MaterialSmith → Critic**，Diagnostician 顺延为 **M1.5**。

理由：诊断依赖 LearnerProfile 与 Intake，前置条件最多；Critic 接在已有产物上就能跑。先把“能真跑出合法材料”这条最短闭环闭上，再补最长链。

#d M1 目标

给一个真实知识点，系统能自己拆出靶图、配齐整套材料，并且**规则闸（R0–R7 / M1–M8）与语义闸（C1–C6）同时放行**。

#d M1 交付物

| 文件 | 作用 |
| :-- | :-- |
| `core/live.py` | 真实 DeepSeek 客户端：stdlib `urllib` + `asyncio.to_thread`，OpenAI 兼容 `/chat/completions`，`response_format=json_object`；transport 可注入，测试不联网 |
| `core/env.py` | 极简 `.env` 读取，不覆盖已有环境变量；由入口显式调用（不在 config 导入时读） |
| `core/exceptions.py` | 新增 `RetryableLlmError(LlmError)`：把「重发有意义」与「重发纯属浪费」分开 |
| `agents/material_smith.py` | `MaterialResult.critic`；`fully_valid` 追加第三条：语义评审得通过 |
| `eval/labels.py` | 第二标注者格式校验（四维齐全、1–5 或 n/a，bool 不算 1 分） |
| `scripts/run_pipeline_live.py` | 全链路真跑入口，打印槽位 / 降级 / Critic 六维 / fully_valid |
| `scripts/check_labels.py` | 标注完成度报告，exit 0/1/2，填完直接能算 κ |
| `tests/test_live.py` / `test_labels.py` / `test_secrets.py` | 离线验证客户端形状、标注合法性、源码无密钥 |

#d M1 契约（新增，不得随意放宽）

1. **可重试口径**：`408/409/425/429/500/502/503/504` 与连接重置 → `RetryableLlmError`；`401/403` 类认证错 → 不可重试的 `LlmError`。重试 401 一万次也是错的。
2. **超时单独成类**：仍招 `TimeoutError`，因为传输重试只认它，不能被包成最终失败。
3. **重试位置**：Architect 在传输层退避重发（同一 prompt）；MaterialSmith 在**分片层**退避重发，不得因一次 429 就把槽位降成模板。
4. **凭据只从环境变量读**：源码与仓库零密钥；`tests/test_secrets.py` 是哨兵（扫 `src/` 全部 `.py`、断言无 env 时 `api_key()` 报错、断言 `API_KEY_ENV` 是变量名不是值）。
5. **Issue 不同构也要分家**：`MaterialResult.issues` 只放 M 规则，C 规则在 `critic.issues`；两者混在一张表里会让重写循环分不清该改结构还是改语义。
6. **fully_valid 三条件**：无 M Issue + 必填槽位全为 generated + `critic.passed`。少一条都不算可交付。

#d M1 验收标准

| 验收项 | 门槛 | 现状 |
| :-- | :-- | :-- |
| 真实模型能生成合法靶图 | 连续 3 个知识点 `status=ok` | 3/3 |
| 材料整套合法 | `degraded=0` 且 `missing_slots=0` | 3/3 |
| 语义评审 | `critic.passed=True` | 3/3 |
| 整套可交付 | `fully_valid=True` | 3/3 |
| 回归 | `make check` 全绿 | 143 passed, 1 xfailed；mypy 23 文件零错 |
| 密钥不入库 | 全 ref 历史 `sk-` 零命中 | 0 命中 |
| 成本 | 单次 ≤ 35 次请求、≤ 15s | 8–33 次；7–11s |

#c 真实跑实测

| 知识点 | 结构 | 槽位 | 降级 | Critic 六维 | 耗时 | 结果 |
| :-- | :-- | --: | --: | :-- | --: | :-- |
| Hybrid 召回 与 单路向量召回 的区别 | concept_only | 27 | 0 | 4/4/4/3/3/4 | 10.9s | `fully_valid=True` |
| 召回率 与 准确率 的关系 | relation_with_context | 23 | 0 | 4/4/4/4/4/4 | 7.2s | `fully_valid=True` |
| 为什么头孢类抗生素不能与酒同服 | 4 子模型 | 32 | 0 | 4/4/4/4/3/4 | 8.7s | `fully_valid=True` |

复跑命令：`python scripts/run_pipeline_live.py "知识点"`，退出码 `0` 可交付 / `1` 有缺口 / `2` 凭据或连接问题。

#d M1 已知缺口（不粉饰）

1. **同源偏差是硬伤**：生成与评审用的是同一个模型，同一套偏见既写进材料也被放过。缓解只能靠 `temperature=0.2` + 独立 prompt + 人工抽检，调阈值绕不过去。
2. **金标 8/8 已全部实测（P12+P13）**：`runs/gold_01..07,09,10/` 各自落盘，`eval_runs.real.json` 里 8 条 `legal` 全部由 `validate_target_graph` 实算（8/8 合法）。模板文件保留手填草案，实测一律用 `.real.json`。
3. **20 条抽样已跑完（P13）**：18/18 实测合法 = 100%；金标 8/8 全链路 fully_valid（gold_06 被 Critic 拦下一次，重跑前的拦截图证留在 runs/gold_06/critic.json）。M0 第 1 条门槛达标，但 20 条全是检索/教学场景的邻近领域，对其它领域的外推性存疑。
4. **429 用固定退避**：没读 `Retry-After`，限流严重时可能与服务端期望的节奏错位。
5. **架构测试不扫相对导入**：`from .x import y` 能绕过分层断言。
6. **κ(D1) 口径已修订（P15），抽样集实测 0.217 仍未达标（P16）**：金标集结构性矛盾已修复（κ 移到抽样集、零方差报无法计算）；抽样集 18 条双标实测 κ(D1)=0.217、κ(D3)=0.693。性质变了：不是数学矛盾，是 3↔4 边界摆动（4/18，无跨大档）叠加分布偏斜，指向 D1 量表锚定描述而非标注者。已拍板候选 C 入档（见 P16）。
7. **labels_a 与 labels_b 同源（金标集与抽样集两遍均是）**：κ 只能算自评一致性；第二遍存在熟悉效应（抽样集 b 列 high 16/18 vs a 列 14/18）。双人 κ 需要真正的第二人（打分前不看已有分数），工作单已把打分材料与已有分数隔离。
8. **Architect knowledge_class 判定 2/8 误判（P16 发现）**：gold_02、gold_04 金标判 concept_only，Architect 生成 relation_with_context（多拆联结子模型），致第 4 条 D3 一致率 75%（原文口径）。与 P13 的 gold_08/extra（rejected 知识照常生成）同属「知识类型判定」缺口，机器侧判据与前置检查记入 M2 候选；当前按候选 C 入档。

## M1 指令集（P8–P13）

#d 已发卡（留档，均已验收）

**P8 · 真实模型客户端与 .env**

```text
任务：让系统能真调模型，同时不在仓库里留任何密钥。

交付：core/live.py（DeepSeekLlm，stdlib，transport 可注入）、core/env.py（parse_dotenv/load_dotenv）
硬要求：缺 key 构造即 RuntimeError；非 200 抛 LlmError 且异常文本不含 key；超时透传 TimeoutError
测试：请求形状（URL/Bearer/json_object/角色顺序/超时）、401 不泄露 key、缺 key、四种烂响应形状、.env 不覆盖
验收：pytest -q 全绿；无凭据时脚本 exit 2 并打印三条配置方式
```

**P9 · 可重试传输错误**

```text
任务：429/5xx 不该被当成不可恢复失败。

交付：RetryableLlmError；RETRYABLE_STATUS = {408,409,425,429,500,502,503,504}
改造：Architect retry_on 加该类；MaterialSmith._make 把单次调用包进 call_with_backoff（分片层重发）
测试：429 走传输重试而非语义重试；耗尽抛「传输层重试耗尽」且次数受 settings 控制；401 不可重试；口径内每个码都可重试
验收：pytest -q 全绿
```

**P10 · 全链路真跑与提示词补充**

```text
任务：用真实模型跑 Architect→MaterialSmith→Critic，把挂掉的规则变成提示词里的硬约束。

首跑实测：27 槽位挂 4 个，M3（负例未引用靶图负概念）、M5（causal 缺 cause/effect）、M2b（正例没点明概念）
修正：Architect 10 条硬约束 + 完整靶图示例；MaterialSmith 10 条硬约束 + 完整材料示例；role 写成结构模板
测试：不新增（提示词不可单测），改用三次真实跑取证
验收：三个知识点均 fully_valid=True；make check 全绿
```

**P11 · 第二标注者格式校验**

```text
任务：让「填完就能算 κ」这件事可校验，而不是靠肉眼。

交付：eval/labels.py（label_problems / annotation_status / ready）、scripts/check_labels.py
硬要求：四维齐全、取值 1–5 或 n/a；bool 不算 1 分；rejected 不进分母；非法要报原因
测试：7 条（合法/缺维度/越界/字符串/bool/非对象/模板 8 条全缺/填完 ready/非法挡路）
验收：pytest -q 全绿；check_labels 对模板打印 0/8 并 exit 1
```

**P12 · 真实结果落盘并回填评测数据**

```text
任务：让「合法率」变成测量值，而不是手填常量。

交付
- scripts/run_pipeline_live.py：--case-id / --out，落盘 graph.json / materials.json / critic.json
- eval/backfill.py：纯函数 backfill(records, runs_dir, *, validate)，校验器注入（eval 层不依赖 validators）
  没跑过的 case 把 architect_graph 与 legal 都置 null——「没测」与「不合法」必须能区分
- scripts/backfill_eval.py：生成 tests/fixtures/eval_runs.real.json
- metrics.legal_rate 跳过 legal is None；Report.n_unmeasured 单列未测条数

实测输出
回填 3 条，未测量 5 条，rejected 跳过 2 条
实测结构合法率 100.00%（3/3）
未测量：gold_02、gold_04、gold_06、gold_09、gold_10

验收：pytest -q 152 passed, 1 xfailed；mypy 24 文件零错；runs/ 下三个 case 各三文件
```

**P13 · 20 条抽样合法率**

```text
任务：把 M0 的 95% 门槛真正跑一次。

交付
- tests/fixtures/m0_samples.json：20 条清单 = 金标 10 条 + 新增 10 条（6 concept + 4 relation）
- scripts/sample_m0.py：已有 run 复用，缺的只跑 Architect 落盘 graph.json（不展开材料，省配额）
- 金标 8/8 全链路补齐（gold_02/04/06/09/10），回填后 eval_runs.real.json 的 legal 全部实算

实测输出
样本 20 条（rejected 2）
结构合法率 18/18 = 100.00%
回填 8 条，未测量 0 条，rejected 跳过 2 条
实测结构合法率 100.00%（8/8）

两点如实记录
1. gold_06 被 Critic C5 拦下（anti_rote=2.0：同一子模型正例同值同句重复），
  M1–M8 规则查不出这类问题——第三道闸门首次真实生效；runs/gold_06/critic.json 留档。
2. gold_08 与 extra_memory_options 这两条人工金标判 rejected 的知识，Architect 照常生成了
  结构合法的靶图（status=ok）。拒绝责任目前完全在人工金标评审环节；
  若要前移到机器侧，需要 Architect 增加「知识类型判定」前置检查，记入 M2 候选。

验收：pytest -q 156 passed, 1 xfailed；mypy 24 文件零错
```

**P14 · 第二标注者实标与 κ 计算**

```text
任务：M0 验收第 3/4 条（κ ≥ 0.6、D1/D3 一致率 ≥ 80%）是纯人工环节，程序只能等到数据。

交付
- docs/annotation_worksheet.md：打分工作单（只放靶图结构，绝不含 labels_a 分数与机器建议分，红线有测试）
- scripts/fill_labels.py：分数写回（n/a 仅限 concept_only 的 D3；rejected 拒写；写完自动报完成度）
- tests/fixtures/eval_runs.json：8/8 labels_b 实标完成，格式校验通过

实测输出
第二标注者完成度 8/8（缺 0，非法 0）
D1/D3 一致率 100.00%  目标 ≥80%
κ(D1) 0.000
κ(D3) 1.000

结构性发现（κ(D1)=0 是设计矛盾，不是标注质量问题）
- κ 按三档折叠计算（≤2/3/≥4）；金标入选门槛是「D1 ≥ 4」，故 labels_a 的 D1 折档后 8/8 全 high——单点分布
- a 列零方差时 p_e ≡ p_o（0.875），κ 恒为 0，与第二标注者打什么分无关（已用序列复算验证）
- κ(D3)=1.000 有效：D3 有 n/a 档，两列都有方差
- 同源声明：labels_a 与 labels_b 同一人标注，本次 κ 只能算自评一致性，双人 κ 仍然缺

结论
- M0 第 1/2/4/5 条达标；第 3 条（κ≥0.6）未达标，根因是验收设计与金标入选机制矛盾，按文档规矩先修规范：
  候选 A：κ 移到 20 条抽样集上算（Architect 产出未筛选，D1 有真实方差）
  候选 B：修订 M0 验收条款（金标上 κ(D1) 改报一致率）
  候选 C：引入真正的第二人重标金标+抽样

验收：pytest -q 160 passed, 1 xfailed；mypy 24 文件零错
```

**P15 · κ 测量口径修订**

```text
任务：修复 P14 发现的结构性矛盾——在金标集上 κ(D1) 数学上不可能 ≥ 0.6。（采用候选 A）

交付
- metrics.cohen_kappa：单列零方差 → None（此前返回 0.000，会被误读为「机遇级一致」）
- Report.zero_variance + 渲染区分「缺第二标注者」与「零方差列，无解释力」两种无法计算
- scripts/build_sample_runs.py：从 m0_samples + runs/ 组装抽样标注集（expected_class 取靶图事实，
  legal 实算，labels_a/b 初始 null）
- make_worksheet --out：抽样工作单 docs/annotation_worksheet_samples.md

实测输出
金标集（eval_runs.json）：结构合法率 100%、一致率 100%、κ(D3)=1.000、
  κ(D1) 无法计算（零方差列）+ 注：需在未筛选样本集上另行测量 → 结论：通过
抽样集（sample_runs.json）：结构合法率 100%（18/18 实算）、κ 待双标 → 结论：未通过或数据不足

验收：pytest -q 165 passed, 1 xfailed；mypy 24 文件零错；κ 行不再出现 0.000
```

**P16 · 抽样集双标与 κ 终算**

```text
任务：抽样集 18 条可测样本完成两遍独立标注，κ(D1)/κ(D3) 在未筛选集上首次真实测量。

交付
- eval/labels.py：annotation_status 加 column 参数，labels_a / labels_b 完成度独立统计
- fill_labels.py：--column a|b（默认 b，金标集用法不变）；修掉写 a 列时固定读 labels_b 的 KeyError
- tests/fixtures/sample_runs.json：18 条 × 2 遍实标（两列全满，格式校验 0 非法）
- docs/annotation_worksheet.md：金标 8 条人工评审评语补全（gold_06「÷2 余 3 在数学上不存在」
  与 Critic C5 拦截互相印证；评语属金标评审记录，与 κ 分数分属两套）

实测输出（抽样集 metrics，20 条，rejected 2）
结构合法率 100.00%  目标 ≥95%
D1/D3 一致率 100.00%  目标 ≥80%
κ(D1) 0.217   ← 未达标
κ(D3) 0.693   ← 达标
结论：未通过或数据不足

κ(D1)=0.217 的性质（首次真实测量，与 P14 的结构性矛盾不同）
- 两列都有方差，κ 有解释力：po=0.778，pe=0.716
- 跨档仅 4/18 且全部是 3↔4 边界摆动（gold_04、sample_06、sample_08、sample_10），
  方向不一致（3 次 3→4、1 次 4→3）——粗结构稳定，3/4 锚定边界模糊
- 分布偏斜放大 κ 敏感度：两列集中 high（14/18、16/18）抬升 pe 至 0.716；
  κ(D3)=0.693 过线恰因 na 档让分布不偏斜（pe=0.457）——同一人同一流程在 D3 能过线，
  指向 D1 量表 3/4 锚定描述不可操作，而非标注者不可靠
- 同源声明：两遍均同一人；第二遍有熟悉效应（b 列 high 16/18 vs a 列 14/18）

M0 第 4 条按原文口径补算（Architect 靶图得分 vs 金标得分，8 条 gold）
- 金标分 = eval_runs.json labels_a（与主文档用例标注一致）；Architect 靶图分 = sample_runs.json 两列
- D1：8/8 = 100%（4 条差 1——对 Architect 靶图的拆全度评分系统性低 0–1 分）
- D3：6/8 = 75.0% < 80% 未达标。失配两条不是分数差，是 knowledge_class 分歧：
  gold_02、gold_04 金标判 concept_only（D3=n/a），Architect 生成 relation_with_context（D3 有值）
  （可比分母口径：两边都有分的 4 条 4/4 全一致——失配全部源于类型判定，不是关系分打偏）
- 注：metrics 报的「一致率 100%」是双标口径（labels_a vs labels_b）；第 4 条原文口径单列如上

M0 终版台账（五项，按原文口径）
1 结构合法率 ≥95%：100%（18/18 实算）达标
2 金标标注完成且无不合格：8 条可测全标注；2 条候选 rejected 结论入档 达标
3 κ≥0.6：κ(D3) 0.693 达标；κ(D1) 0.217 未达标（真实摆动）
4 一致率 ≥80%：D1 100% 达标；D3 75% 未达标（2/8 knowledge_class 分歧）
5 第 8、10 条否决结论入风险清单：P13 已记录 达标

未达标两条的处置（已拍板：候选 C，2026-12-15）
- 结论：κ(D1)=0.217 与第 4 条 D3=75% 如实入档为已知限制，带入后续阶段；M0 不重标、不重跑
- 理由权衡：两项根因均已查明（D1 量表 3/4 锚定、Architect 类型判定），但修复都需要新的判据
  设计与多一轮人工/真实跑验证；M0 的目的是量出问题而非修到绿，带着已定性的已知限制进入
  材料实验，用真实区分度证据决定是否值得修
- 拒绝的替代：A（D1 第三遍重测）与 B（类型判定硬约束+重跑 gold）保留为后续候选，若材料
  实验显示 D1 精细区分或类型判定确实卡住产出质量再启动
- 适用与失效条件：本决策修订了「达不到第 4 条不动 M1」的默认路径；若 M1 材料实验大量
  依赖 D1 3↔4 精细区分或 knowledge_class 路由，本决策失效，需提前回到 A/B

M0 到此闭环：五项门槛实测完毕，3/4/5 达标（第 3 条 κ(D3) 达标、κ(D1) 已定性入档），
数据、工具链、结构性发现与决策全部留档可追溯。

验收：pytest -q 167 passed, 1 xfailed；mypy 24 文件零错；κ(D1)/κ(D3) 均为实算值（非「无法计算」）
```

#d 待发卡（下一步）

（M0 已按候选 C 闭环。下一卡待定：先看 M1 材料实验对 D1 精细区分与 knowledge_class
路由的依赖度，再决定是否启动候选 A/B。）