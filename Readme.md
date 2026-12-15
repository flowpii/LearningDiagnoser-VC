基于Vibe-Coding的Mutil-Agent学习项目：学诊 LearningDiagnoser

Readme表达结构：
续写项目Readme。
原则：按照PREP的表达结构。
1-描述当前项目骨架。
2-M0现阶段介绍项目实现过程，节点式描述。PREP结构介绍学诊系统现小阶段节点目标，项目代码实现思路，具体动作（创建哪些文件，测试等动作），总结目标和成果。
3-M1阶段开头描述（类比M0循环描述

# 学诊 LearningDiagnoser

#d 系统·定义

学诊 LearningDiagnoser 是把《学习观》第 34 章「诊断 → 评估学况 → 制定材料 → 组织材料 → 验证反馈 → 再诊断」落成多智能体流水线的系统：输入一个待学知识与学习者画像，输出渐构靶图、配套学习材料、分阶段学习会话与泛化验证报告，并依据验证反馈自动改方。

三条硬约束（来自原书，不可协商）：

1. 学习成果以「能否泛化未见情况」判定，不以「能否重现讲解」判定（第 21、31 章）；

2. 任何待学知识拆成三件套：输入概念的判别模型、输出概念的判别模型、输入到输出的联结模型（第 34 章）；

3. 材料按固定类型枚举：上料、下料、正例、负例、对比例组、因素材料、关系材料、性质材料、验证材料（第 32–33 章）。

系统的自我定位不是「给方法清单」，而是「学习诊断师」：先判断学习者当前缺哪类材料，再给材料，再靠验证反馈纠正判断。

---

# 项目骨架（M0/M1 第一代 · 已归档 legacy/）

#d 骨架总述

**观点**：当前骨架是「core 打地基 → schema 定契约 → validators 立规则 → agents 干活 → eval 量结果 → cli 给出口」的六层单向依赖结构，全部源码收在 src/learningdiagnoser 包里，tests、scripts、runs 各司其职。

**理由**：依赖方向单向（agents → validators → schema → core；eval → schema；cli 可依赖全部），每层只能向下求助、不能向上指挥——这是多智能体系统不腐烂的最低保障。validators 全是纯函数（不读文件、不联网、不调 LLM、无全局状态），规则可以离线复算、单独测试；LLM 客户端分 Fake（离线测试）与 Live（真实调用）两个实现，测试永远不联网。

**例证**：

```
src/learningdiagnoser/
├── core/         config·env·exceptions·live·llm·logging·retry —— 设置 / 异常 / LLM 客户端（Fake+Live）/ 退避重试
├── schema/       issue·material —— Issue 与 Material 的唯一数据契约
├── validators/   target_graph_rules（R0–R7）·material_rules（M1–M8）—— 靶图与材料的纯函数规则闸
├── agents/       architect（拆靶图）·material_smith（产材料）·critic（语义评审 C1–C6）
├── eval/         metrics（合法率/一致率/κ）·labels（标注校验）·backfill（实测回填）
└── cli.py        check 子命令；全仓库唯一 __main__
tests/            17 个测试文件 + fixtures/gold 10 条金标 + 评测集与抽样集 JSON
scripts/          12 个脚本：真跑落盘、回填评测、标注工具、冒烟诊断
runs/             真实运行落盘：每案例 graph / materials / critic 三件套
```

**落点**：每一层职责一句话说清、每个验收命令可复现——这条骨架是 M0 打出来的施工地面，后续阶段只在其上施工，边界由 tests/test_architecture.py 用 ast 扫描把守。

---

# M0 阶段：地基层、规则闸与评测闭环

#d 阶段总述

**观点**：M0 交付 Architect + MaterialSmith（单 Agent 直达），验收门槛：靶图三件套结构合法率 ≥ 95%。M0 不接数据库只落 JSON、不接真实模型只跑 FakeLlm——先把「什么是合法靶图」定义成可执行判据，再谈真跑。

**理由**：方法论闸门（R0–R7 / M1–M8）必须先于模型存在：模型会幻觉，规则不会；离线批处理先把规则闸立稳，后面接真实模型时才有对错可判。

**E（例证）**：施工按指令卡推进（P0 为每次新会话必贴的上下文卡，P1–P7 为施工节点），每张卡走 PREP 四步：节点目标 → 实现思路 → 具体动作 → 成果；硬规矩：任何「完成」必须由命令输出证明，禁止只写「已完成」。

**落点**：以下按节点复述 M0 全程；人工标注数据闭环（κ 与一致率）发卡顺延至 P14–P16。

## 节点 P1 · 目录迁移：m0/ → src 包

**节点目标**：把散在 m0/ 的代码重构成 src 布局的 learningdiagnoser 包，只搬位置，不改任何逻辑。

**实现思路**：src 布局 + pip install -e . 是包边界最清晰的标准姿势；迁移是全流程唯一允许测试变红的步骤，红着开工、同一次会话修到全绿，修不绿不进下一节点。

**具体动作**：新建 src/learningdiagnoser/{core,schema,validators,agents,eval}/ 空包；git mv 迁移校验器、双 Agent、metrics、tests 与金标 JSON；把 Issue 从校验器拆到 schema/issue.py（原模块 re-export 兼容）；全部改成 learningdiagnoser.* 绝对导入；新建 pyproject.toml（requires-python≥3.11、testpaths=["tests"]、asyncio_mode="auto"）；删除 m0/ 与 requirements-m0.txt。

**成果**：pip install -e . 通过；pytest 73 passed, 1 xfailed 与迁移前完全一致；import learningdiagnoser.agents.architect 无报错——搬完家，行为零变化。

## 节点 P2 · 地基层与契约层

**节点目标**：补 core 地基与 schema 契约层，消除两个 Agent 各养一套 Protocol / FakeLlm / Material 的重复定义。

**实现思路**：契约与地基先行，上层才有唯一真相源：数据结构只有 schema 一份，配置只有 settings 一份，FakeLlm 只有 core 一份；硬编码的并发 6 / 超时 30.0 / 语义重试 2 / 传输 3 全部改读 settings，改配置不再改代码。

**具体动作**：建 schema/issue.py（frozen dataclass Issue）、schema/material.py（Material 含 variables / relation_type / source / warnings）；建 core/exceptions.py（EduError / LlmError / ValidationFailed）、core/config.py（frozen Settings + from_env）、core/logging.py（JSON 日志）、core/llm.py（LlmClient Protocol + FakeLlm：payloads 队列、calls 记录、inflight/peak 统计）、core/retry.py（async call_with_backoff）；两个 Agent 改接 core.llm 并删本地实现，测试统一 from learningdiagnoser.core.llm import FakeLlm。

**成果**：pytest 全绿；grep "class FakeLlm" 全仓库只命中 core/llm.py 一处——重复定义清零，契约从此单源。

## 节点 P3 · 统一入口与架构约束

**节点目标**：给项目唯一 CLI 出口，并把「分层不许反向依赖」从口头纪律变成 CI 可断言的测试。

**实现思路**：架构约束靠人肉 review 迟早失守，改用 ast 扫描每层 import 与白名单比对，反向依赖直接 fail 并打印「文件 → 目标层」；同时断言全仓库只有 cli.py 允许 if __name__ == "__main__"，杜绝旁路入口。

**具体动作**：建 src/learningdiagnoser/cli.py（argparse 子命令 check <graph.json>，逐条打印如 "R2:negative_empty /submodels/0/output_space/negative 说明"，零 Issue exit 0、有 Issue exit 1）；建 tests/test_architecture.py（ALLOWED 依赖白名单 + ast 扫描 + __main__ 断言）。

**成果**：check gold_01 无输出退出码 0、check gold_08 打印 R0 错误退出码 1；架构测试全绿——项目边界由测试把守。

## 节点 P4 · 修分片缺口：让 fully_valid 能真为 True

**节点目标**：修掉「一片只产一条材料 vs M2 要求正例≥3、负例≥2」的契约缺口；明确不改成一片返回数组。

**实现思路**：保持「一片一材料」结构，按 MIN_COUNT 把同一分片展开成多个槽位（slot 编号进 material_id，形如 mat_sm1_positive_1）；单个槽位失败只降级该槽位落模板兜底，不牵连兄弟槽位。

**具体动作**：Shard 增加 slot 字段；MIN_COUNT = {"positive": 3, "negative": 2}，其余类型默认 1；plan_explain_shards / plan_verify_shards 按数量展开成多槽位；fully_valid 收紧为「无 issues 且所有必填槽位都拿到 source=generated 的材料」；新增 3 条测试：槽位数量正确、FakeLlm 全合法时 fully_valid 为 True、单槽位连挂两次只该槽位落 template 且其余不受影响。

**成果**：pytest 全绿且新增测试可见；demo 脚本跑 gold_03 + FakeLlm 打印 fully_valid=True——可交付判定从口号变成可算布尔值。

## 节点 P5 · mypy 门禁

**节点目标**：让 make lint 真正可执行，类型错误挡在合入前。

**实现思路**：strict 模式一步到位；禁止用 # type: ignore 掩盖类型错误（确需 ignore 必须同行写明原因，总数不超过 3 处）；顺序上先修 P4 再上 mypy，避免类型报错刷屏淹没真问题。

**具体动作**：pyproject 增加 dev 依赖组（pytest / pytest-asyncio / mypy）与 [tool.mypy] strict 配置；pip install -e ".[dev]"；全库修到零错；Makefile 的 check 目标固定为 test + lint。

**成果**：mypy 输出 Success: no issues found；make check 一条命令跑完测试与类型检查。

## 节点 P6 · 把「缺第二标注者」变成仓库可见状态

**节点目标**：提交 eval 模板并把「算不出 κ」写进程序行为，而不是写在注释里。

**实现思路**：缺第二标注者时 κ 与 D1/D3 一致率必须返回 None 并打印「无法计算（缺第二标注者）」，严禁回退成 1.0 或 0——宁可暴露缺口，不可伪造数字；pe == 1.0 时 κ 同样返回 None。

**具体动作**：建 tests/fixtures/eval_runs.template.json（10 条：labels_a 填草案分、labels_b 全 null、含 2 条 rejected）；metrics 支持 python -m learningdiagnoser.eval.metrics <file> 打印 Report.render()；新增 3 条测试：缺 labels_b 两指标均 None、单标注者合法率仍可算、同档 κ 为 None。

**成果**：对模板跑 metrics 打印「无法计算（缺第二标注者）」，评测缺口在报告里可见、可复现。

## 节点 P7 · Critic 六维评审骨架

**节点目标**：新增第三个 Agent——Critic 的语义评审骨架，为 M1「语义闸」预留接口，本期不接真实模型。

**实现思路**：规则闸（M1–M8）管结构对不对，语义闸（C1–C6）管材料好不好，两闸分立；骨架期评审结果用 FakeLlm 注入，输入 graph + materials 不可变（深比较证明不改输入）。

**具体动作**：建 agents/critic.py：CriticReport（scores / issues / passed），六维固定键 alignment / causal / contrast / abstraction / anti_rote / verify_unseen，任一维低于阈值 3.0 即 passed=False 且 issues 记 rule="C1".."C6"；新增 7 条测试：六维反例各一条 + 全过一条 + 不改输入证明一条。

**成果**：pytest 全绿，全过案例 CriticReport 可打印——语义闸的形状在 M0 定型，M1 只需换上真模型。

## 节点 P14–P16 · 标注数据闭环（M0 的人工评测环节）

**节点目标**：M0 验收第 3/4 条（κ ≥ 0.6、D1/D3 一致率 ≥ 80%）是纯人工环节，程序只能等数据到位后闭环，发卡顺延为 P14–P16。

**实现思路**：人工环节也要程序护栏——打分工作单与已有分数物理隔离（防抄分，红线有测试）；发现「金标集上 κ(D1) 数学上不可能 ≥ 0.6」后按规矩先修规范再动代码（候选 A：κ 移到未筛选抽样集上算，零方差列报无法计算）；终算未达标不粉饰，根因定性后拍板处置。

**具体动作**：建 docs/annotation_worksheet.md（金标打分工作单）与 docs/annotation_worksheet_samples.md（抽样工作单）；建 scripts/fill_labels.py（分数写回：n/a 仅限 concept_only 的 D3、rejected 拒写、写完自动报完成度、--column a|b）与 scripts/build_sample_runs.py（组装抽样标注集，legal 实算、labels 初始 null）；metrics.cohen_kappa 零方差列返回 None 并与「缺第二标注者」区分渲染；tests/fixtures/eval_runs.json 金标 8/8 与 sample_runs.json 抽样 18 条 × 2 遍实标。

**成果**：抽样集实测：结构合法率 100%（18/18 实算）、一致率 100%、κ(D3)=0.693 达标、κ(D1)=0.217 未达标——3↔4 边界摆动（4/18，无跨大档）叠加分布偏斜，指向 D1 量表锚定描述不可操作而非标注者不可靠；第 4 条原文口径 D3 一致率 75%（gold_02/04 的 knowledge_class 判定分歧）。已拍板候选 C：两条未达标如实入档为已知限制带入后续阶段，M0 不重标、不重跑。

## M0 终版台账

| 验收项 | 门槛 | 实测 | 结论 |
| :-- | :-- | :-- | :-- |
| 结构合法率 | ≥ 95% | 100%（18/18 实算） | 达标 |
| 金标标注 | 完成且无不合格 | 8 条可测全标注；2 条 rejected 结论入档 | 达标 |
| Cohen's κ | ≥ 0.6 | κ(D3)=0.693 达标；κ(D1)=0.217 未达标 | 定性入档 |
| D1/D3 一致率 | ≥ 80% | D1 100%；D3 75%（类型判定分歧 2/8） | 定性入档 |
| 否决结论入档 | 2 条 | gold_08 / extra_memory_options | 达标 |

回归基线（本文写作时实测复跑）：pytest 167 passed, 1 xfailed；mypy 24 文件零错。

---

# M1 阶段：材料闭环（Architect → MaterialSmith → Critic）

#d 阶段总述（类比 M0 的节点循环）

**观点**：M1 把里程碑表的「三 Agent Pipeline」收窄为 Architect → MaterialSmith → Critic，Diagnostician 顺延 M1.5——诊断依赖 LearnerProfile 前置条件最多，Critic 接在已有产物上就能跑，先闭「能真跑出合法材料」这条最短闭环。

**理由**：目标定义为「给一个真实知识点，系统能自己拆出靶图、配齐整套材料，且规则闸（R0–R7 / M1–M8）与语义闸（C1–C6）同时放行」。M0 已把两道闸立稳，M1 只补三件事：真客户端、可重试、全链路真跑取证。

**E（例证）**：施工延续 M0 的节点 PREP 循环（目标 → 思路 → 动作 → 成果，验收贴输出），指令卡 P8–P13；配套六条新契约不得随意放宽：可重试口径（408/409/425/429/5xx → RetryableLlmError，401/403 不可重试）、超时单独成类、重试位置分家（Architect 传输层 / MaterialSmith 分片层）、凭据只从环境变量读、M 规则与 C 规则 Issue 分家、fully_valid 三条件（无 M Issue + 必填槽位全 generated + critic.passed）。

**落点**：以下按节点复述 M1 全程。

## 节点 P8 · 真实模型客户端与 .env

**节点目标**：让系统能真调 DeepSeek，同时不在仓库里留任何密钥。

**实现思路**：stdlib urllib + asyncio.to_thread，不新增第三方依赖；transport 可注入使测试离线可跑；凭据只从环境变量读，缺 key 构造即报错，异常文本不得含 key。

**具体动作**：建 core/live.py（DeepSeekLlm：OpenAI 兼容 /chat/completions，response_format=json_object）与 core/env.py（parse_dotenv / load_dotenv，不覆盖已有环境变量，由入口显式调用）；建 tests/test_live.py（请求形状：URL / Bearer / json_object / 角色顺序 / 超时；401 不泄露 key；四种烂响应形状）与 tests/test_secrets.py（哨兵：扫 src/ 全部 .py 断言无密钥、无 env 时 api_key() 报错）。

**成果**：pytest 全绿；无凭据时脚本 exit 2 并打印三条配置方式；全 ref 历史 sk- 零命中。

## 节点 P9 · 可重试传输错误

**节点目标**：429/5xx 不该被当成不可恢复失败，401 重试一万次也是错的——把「重发有意义」与「重发纯属浪费」分开。

**实现思路**：新增 RetryableLlmError(LlmError)，RETRYABLE_STATUS = {408,409,425,429,500,502,503,504} 与连接重置入内，认证错排除；TimeoutError 单独透传（传输重试只认它）；重试位置分家：Architect 在传输层同一 prompt 退避重发，MaterialSmith 在分片层退避重发——不得因一次 429 就把槽位降成模板。

**具体动作**：core/exceptions.py 加 RetryableLlmError；Architect 的 retry_on 挂新类；MaterialSmith._make 把单次调用包进 call_with_backoff；测试覆盖：429 走传输重试而非语义重试、重试耗尽抛「传输层重试耗尽」且次数受 settings 控制、401 不可重试、口径内每个状态码都可重试。

**成果**：pytest 全绿，重试语义由测试钉死。

## 节点 P10 · 全链路真跑与提示词补充

**节点目标**：用真实模型跑通 Architect → MaterialSmith → Critic，把首跑挂掉的规则变成提示词里的硬约束。

**实现思路**：首跑 27 槽位挂 4 个（M3 负例未引用靶图负概念、M5 causal 缺 cause/effect、M2b 正例没点明概念）——不是规则缺失，是模型不知道约束；修正手段是 Architect 10 条硬约束 + 完整靶图示例、MaterialSmith 10 条硬约束 + 完整材料示例、role 写成结构模板；提示词不可单测，改用三次真实跑取证。

**具体动作**：改写两个 Agent 的提示词与 role 模板；三个知识点真跑取证：Hybrid 召回 vs 单路向量召回、召回率 vs 准确率、头孢类抗生素与酒。

**成果**：三个知识点均 fully_valid=True；make check 全绿。

## 节点 P11 · 第二标注者格式校验

**节点目标**：让「填完就能算 κ」这件事可校验，而不是靠肉眼。

**实现思路**：格式合法性前置：四维齐全、取值 1–5 或 n/a、bool 不算 1 分、rejected 不进分母、非法必须报原因——人工填数也要机器把门。

**具体动作**：建 eval/labels.py（label_problems / annotation_status / ready）与 scripts/check_labels.py（完成度报告，exit 0/1/2）；新增 7 条测试：合法 / 缺维度 / 越界 / 字符串 / bool / 非对象 / 模板 8 条全缺 / 填完 ready / 非法挡路。

**成果**：pytest 全绿；check_labels 对模板打印 0/8 并 exit 1。

## 节点 P12 · 真实结果落盘并回填评测数据

**节点目标**：让「合法率」从手填常量变成测量值。

**实现思路**：每跑一次落一次盘（graph / materials / critic 三件套到 runs/<case>/），回填函数把实测写回评测集；「没测」与「不合法」必须能区分——没跑过的 case 置 legal=null 而非 false；校验器作为参数注入，eval 层不依赖 validators，架构约束不破。

**具体动作**：scripts/run_pipeline_live.py 加 --case-id / --out 落盘；建 eval/backfill.py（纯函数 backfill(records, runs_dir, *, validate)）与 scripts/backfill_eval.py（生成 tests/fixtures/eval_runs.real.json）；metrics.legal_rate 跳过 legal=None，Report.n_unmeasured 单列未测条数。

**成果**：回填 3 条、未测 5 条、rejected 跳 2 条，实测结构合法率 100%（3/3）；pytest 152 passed, 1 xfailed。

## 节点 P13 · 20 条抽样合法率

**节点目标**：把 M0 的 95% 门槛从金标扩展到未筛选样本，真正跑一次。

**实现思路**：抽样清单 = 金标 10 条 + 新增 10 条（6 concept + 4 relation）；已有 run 复用，缺的只跑 Architect 落盘 graph.json（不展开材料，省配额）；金标 8/8 补齐全链路后回填，eval_runs.real.json 的 legal 全部实算。

**具体动作**：建 tests/fixtures/m0_samples.json 与 scripts/sample_m0.py；金标 gold_02/04/06/09/10 补齐全链路；两个发现如实记录——gold_06 被 Critic C5 拦下（同一子模型正例同值同句重复，anti_rote=2.0；M1–M8 规则查不出这类问题，第三道闸门首次真实生效，runs/gold_06/critic.json 留档）；gold_08 与 extra_memory_options 两条人工判 rejected 的知识被 Architect 照常生成合法靶图（拒绝责任目前在人工评审环节，机器侧前移记入 M2 候选）。

**成果**：样本 20 条（rejected 2），结构合法率 18/18 = 100%；金标 8/8 全链路 fully_valid；pytest 156 passed, 1 xfailed。

## M1 验收与已知缺口

**验收（7 项全过）**：真实模型合法靶图 3/3（status=ok）、材料整套合法 3/3（degraded=0 且 missing_slots=0）、语义评审 critic.passed 3/3、整套可交付 fully_valid 3/3、make check 全绿、密钥 sk- 全历史零命中、成本单次 8–33 次请求 / 7–11 秒（门槛 ≤35 次 / ≤15s）。三个知识点实测：27 / 23 / 32 槽位，Critic 六维 3–4 分，均 fully_valid=True。

**已知缺口（不粉饰）**：生成与评审同源（同一模型同一套偏见既写材料也放行，缓解靠 temperature=0.2 + 独立 prompt + 人工抽检）；429 用固定退避未读 Retry-After；架构测试不扫相对导入；κ(D1)=0.217 与 D3 一致率 75% 按候选 C 入档带入后续阶段；Architect knowledge_class 判定 2/8 误判（与 rejected 知识照常生成同属「知识类型判定」缺口，记入 M2 候选）。

#e 复跑命令

```
python scripts/run_pipeline_live.py "召回率 与 准确率 的关系"   # 退出码 0 可交付 / 1 有缺口 / 2 凭据或连接问题
make check                                                     # pytest 167 passed, 1 xfailed + mypy 24 文件零错
```

---

M0 已按候选 C 闭环，M1 验收全过。下一卡待定：先看 M1 材料实验对 D1 精细区分与 knowledge_class 路由的依赖度，再决定是否启动候选 A/B。

---

# 阶段 B（Rebuild）：EduAgent 技术栈重建（学诊 v2.0）

#d 阶段总述

**观点**：以三项既定决策为前提（学诊领域重建 / 旧码归档并存 / docker-compose 课件同款基础设施），把 M0/M1 的纯 stdlib 实现整体归档到 legacy/，用 EduAgent 课件的工程范式（Python 3.11 + FastAPI + LangChain/LangGraph + Pydantic + PostgreSQL + Milvus + 三层兜底）从零重建学诊后端。

**理由**：第一代实现验证了「规则闸 + 多 Agent + 评测环」的方法论可行，但缺 HTTP 接口、状态图编排、真实数据库与统一容错；课件技术栈正好补齐「多 Agent 系统怎么工程化」：LangGraph 把流程画成图（State / Node / Edge / Checkpointer）、FastAPI 暴露接口、PostgreSQL 落业务数据、LLM Factory 收口模型调用、三层兜底保证可靠性。

**例证**：重建按节点推进（B1–B10），每节点沿用 Readme 的节点循环（节点目标 → 实现思路 → 具体动作 → 成果），每个节点都以命令输出验收；旧 M0/M1 记录保留在前文作为第一代存档。

**落点**：以下按节点复述重建全程，收尾给 B 阶段台账与已知缺口。

## 节点 B1 · 工程地基与基础设施

**节点目标**：归档旧实现并搭起新工程地基：目录骨架、依赖锁定、docker-compose 基础设施（PostgreSQL 5433 / Milvus 19531 / Attu 30000）、环境变量与建表脚本。

**实现思路**：旧码用 git mv 整体移入 legacy/（git 历史可追溯），新架构用 backend/ 与课件目录结构对齐；端口隔离（+1）避开宿主默认端口；密钥只进 .env.local（已入 .gitignore），.env.example 只放占位符；建表脚本挂载到容器首次启动自动执行。

**具体动作**：git mv src / tests / scripts / pyproject.toml / Makefile → legacy/；新建 docker-compose.yml（postgres/milvus/attu + etcd/minio 内部服务，共 5 容器）、requirements.txt（版本锁定：LangChain 1.2.10 / LangGraph 1.0.9）、.env.local（DEEPSEEK_API_KEY 从既有 .env 迁移 + 随机 JWT_SECRET_KEY）与 .env.example 模板、backend/ 包骨架（core/db/api/agents/rules）、scripts/init_db.sql（users / target_graphs / material_sets / pipeline_runs 四表 + updated_at 触发器）、scripts/verify_env.py（连通性自检）、pytest.ini。

**成果**：docker compose up -d 后 5 容器全部 healthy；verify_env 输出「PostgreSQL 连通，库: learningdiagnoser；public 表: material_sets / pipeline_runs / target_graphs / users；Milvus 连通，已有集合: []」，exit 0。

## 节点 B2 · 配置、日志与异常体系

**节点目标**：搭公共底座三件套——配置中心、结构化日志、统一异常层次（附带测试通过）。

**实现思路**：用 pydantic-settings 的 BaseSettings 从 .env.local 读配置，database_url 用 @property 拼装、@lru_cache 保证全局单例；日志在标准库 logging 上包一层支持「事件 + key=value」结构化写法；异常以 LearningDiagnoserError 为基类带 agent_type / details，按「可重试 / 不可重试」埋分类伏笔。

**具体动作**：建 backend/config.py（Settings + get_settings）、backend/core/logger.py（_Logger + configure_logging + get_logger）、backend/core/exceptions.py（基类 + LLMAPIError / RetryableLlmError / AgentExecutionError / PipelineError / IntentRouteError / RuleValidationError / DatabaseError / InvalidInputError / AuthenticationError）、tests/conftest.py + test_config / test_logger / test_exceptions。

**成果**：pytest 12 passed——配置读 .env.local（db_port=5433、lru_cache 单例）、结构化日志格式正确、异常基类可统一捕获且带上下文属性。

## 节点 B3 · 数据库接入与自动迁移

**节点目标**：把 config 与 PostgreSQL 接通：异步会话依赖 get_db + 幂等自动迁移机制。

**实现思路**：create_async_engine 连接池 + async_sessionmaker；get_db 用 yield 依赖实现「正常提交 / 出错回滚 / 结束关闭」；迁移只增不毁（ADD COLUMN IF NOT EXISTS / CREATE INDEX IF NOT EXISTS），应用启动时跑一遍无副作用。

**具体动作**：建 backend/dependencies.py（engine、AsyncSessionLocal、get_db）、backend/db/migrations.py（_MIGRATIONS 4 条补丁 + run_migrations）、tests/test_db.py（连通 + 四表存在 + 迁移幂等 + 列存在），并在测试里加 autouse fixture 每测试结束 engine.dispose()（修掉 pytest-asyncio 每测试独立事件循环导致的连接池清理告警）。

**成果**：pytest 15 passed；get_db 连到 learningdiagnoser 库、四张业务表齐全、迁移连跑两遍不报错。

## 节点 B4 · LLM Factory 与三层兜底重试

**节点目标**：收口所有大模型调用与容错：按 Agent 类型路由的模型工厂 + 「重试 → Agent 级降级 → 系统级兜底」三层保护。

**实现思路**：LLMFactory 用 init_chat_model + 缓存 + 路由表（architect / material_smith / critic / intent 统一走 deepseek-chat），httpx 客户端 trust_env=False 绕过 Windows 系统代理；max_retries=0 把重试权收归 retry.py；with_retry 是三层嵌套装饰器工厂，降级函数返回 LangGraph 节点约定的 dict。

**具体动作**：建 backend/core/llm_factory.py（get_llm / get_structured_llm / clear_cache）、backend/core/retry.py（RETRYABLE_ERRORS / NON_RETRYABLE_ERRORS、MAX_RETRIES=2、RETRY_DELAYS=[1.0,3.0]、AgentFallbackHandler 四个降级策略 + _system_fallback_response）、tests/test_llm_factory.py + test_retry.py（成功即返 / 429 重试后成功 / 不可重试立即抛 / 耗尽走 Agent 降级 / 未知类型走系统兜底 / 超时触发重试）。

**成果**：pytest 26 passed；模型实例缓存命中、结构化绑定为 Runnable、三层兜底各层行为都被测试钉死。

## 节点 B5 · 认证与依赖注入

**节点目标**：给系统装上 JWT 认证：密码哈希、令牌签发、登录接口与鉴权依赖。

**实现思路**：bcrypt 哈希不存明文（附 passlib/bcrypt 兼容补丁）；JWT 带 sub/role/tenant_id 并设过期时间；get_current_user 用 HTTPBearer 解析 Authorization 头；密码校验放线程池不阻塞事件循环；seed 脚本幂等灌测试账号。

**具体动作**：建 backend/core/security.py（hash_password / verify_password / create_access_token）、更新 backend/dependencies.py 增 get_current_user、建 backend/api/v1/auth.py（POST /register、POST /login、GET /me）、backend/db/seed.py + scripts/seed_data.py、tests/test_auth.py（哈希 / JWT 解码 / 登录与 /me 端到端 / 错密码 401 / 无 token 拒访 / 坏 token 401）。

**成果**：pytest 33 passed；scripts/seed_data.py 灌入 learner / teacher / admin 三个测试账号（重复执行不重复插入）。

## 节点 B6 · 规则层与学诊 Schema 迁移

**节点目标**：把第一代验证过的 R0–R7 / M1–M8 纯函数规则闸从 legacy 迁入 backend/rules，并让金标夹具可回放。

**实现思路**：规则层是整个系统唯一「零 Token、可离线复算」的法官，迁移只改 import 路径（learningdiagnoser.* → backend.*），不改任何规则逻辑；金标 JSON 原样复制到 tests/fixtures/gold/。

**具体动作**：迁移 backend/rules/{issue.py, material.py, target_graph_rules.py, material_rules.py}（Issue / Material dataclass + validate_target_graph / validate_material / validate_materials）；复制 10 条金标；建 tests/test_rules.py（gold_01 零 Issue 回放、最小合法图、R0 缺失、R2 负概念空、M2b 正例未点概念、M2 数量不足）。

**成果**：pytest 39 passed——规则闸在新架构下行为不变。

## 节点 B7 · Architect Agent（LangGraph 图）

**节点目标**：用 LangGraph 状态图重写靶图拆解器：生成 → 规则校验 → 修复 / 降级，外层套三层兜底。

**实现思路**：State 用 TypedDict 贯穿图（knowledge / graph / issues / attempt / status）；节点返回增量更新；条件边按 R0–R7 结果分流 ok / repair / degrade；修复轮把 Issue 清单写进 prompt；降级产物 status 必须是 draft；结构化输出用 Pydantic TargetGraphOutput（DepOutput 用 alias 保住 from 字段）；测试用注入的 Fake LLM 离线跑。

**具体动作**：建 backend/agents/architect/{state.py, prompts.py, nodes.py, graph.py}（图：START → generate → validate → 条件边 → repair / degrade → END）；建 tests/test_architect.py 7 条（节点齐全 / 首过 / 修复后过 / 修复耗尽降级 / 空输入报错 / LLM 挂三次走 fallback / alias 保留）。

**成果**：pytest +7，累计 46 passed。

## 节点 B8 · MaterialSmith Agent（LangGraph 图）

**节点目标**：用 LangGraph 重写材料生成器：槽位规划 + 两阶段 fan-out（verify 必须在第二阶段）+ 模板兜底。

**实现思路**：plan_slots 按「子模型 × materials_required × MIN_COUNT（positive 三 / negative 二 / 其余一）」展开必填槽位，material_id 形如 mat_sm1_positive_1；explain 槽位与 verify 槽位分两个节点并行生成（Semaphore 并发 6），verify 的 prompt 带已有材料摘要；单槽位重写 ≤2 次，仍不合法落模板兜底（source=template，模板结构合法）；validate 节点跑 M1–M8 整组校验并统计 degraded_count / slot_count。

**具体动作**：建 backend/agents/material_smith/{state.py, prompts.py, nodes.py, graph.py}（含 MaterialOutput Schema、plan_slots、template_fallback、_run_slots 并行）；建 tests/test_material_smith.py 7 条（槽位数量 / 节点齐全 / 全合法 / 单类型坏落模板不影响他槽 / verify 看到已有材料 / LLM 挂走 fallback / 非法图报错）。

**成果**：pytest +7，累计 53 passed；7 槽位全 generated 且 issues 为空。

## 节点 B9 · Critic Agent（LangGraph 图）

**节点目标**：用 LangGraph 重写语义评审员：六维打分 → 阈值判定出 C1–C6，输入只读不改。

**实现思路**：六维固定键 alignment / causal / contrast / abstraction / anti_rote / verify_unseen 映射 C1–C6；score 节点只认固定键（缺省或 bool 按 0 分记缺失——bool 是 int 子类必须先排除）；judge 节点按阈值 3.0 出 score_missing / below_threshold Issue；passed = 无 Issue；评审服务不可用时一律判不通过（宁可不交付，不可误放行）。

**具体动作**：建 backend/agents/critic/{state.py, prompts.py, nodes.py, graph.py}（图：START → score → judge → END；CriticScoresOutput Schema）；建 tests/test_critic.py 7 条（节点齐全 / 全过 / 低分出 C5 / 缺维度出 C6 / bool 不算分 / 输入不被改 / LLM 挂走 fallback）。

**成果**：pytest +7，累计 60 passed。

## 节点 B10 · Orchestrator 编排 + FastAPI 接口层 + main

**节点目标**：把三个 Agent 串成全链路编排，并用 FastAPI 暴露 HTTP 接口、结果落 PostgreSQL。

**实现思路**：Orchestrator 两层职责——识别意图（full_pipeline / build_graph，失败退 full_pipeline）与串联执行；fully_valid 严格按四条件：靶图 status=ok + 无 M Issue + degraded_count=0（必填槽位全 generated） + critic.passed；落库三张表（target_graphs → material_sets → pipeline_runs，run status 映射 succeeded/degraded/failed）；main.py 的 lifespan 启动时配置日志 + 跑幂等迁移；所有接口挂 JWT 鉴权。

**具体动作**：建 backend/core/orchestrator.py（recognize_intent + run_pipeline，支持 agent 函数注入以便测试）、backend/db/pipeline_store.py（save_pipeline_result，JSONB 显式 CAST）、backend/api/v1/pipeline.py（POST /run 落库返回、GET /runs 历史）、backend/api/router.py、backend/main.py（lifespan + /health + uvicorn 入口）；建 tests/test_orchestrator.py 7 条（fully_valid 各阻断条件 + 意图路由三条）与 tests/test_api.py 3 条（health / 未鉴权拒访 / run 落库后能列出）。

**成果**：pytest 70 passed；lifespan 冒烟输出「app.starting → db.migrations_done count=4 → app.stopped」，路由表：/health、/api/v1/auth/{register,login,me}、/api/v1/pipeline/{run,runs}。

## B 阶段台账

| 验收项 | 结果 |
| :-- | :-- |
| 测试基线 | pytest 70 passed（全离线；db/auth/api 走真实 PostgreSQL） |
| 基础设施 | docker compose 5 容器 healthy；PG 4 表；Milvus 连通 |
| LangGraph 图 | architect（4 节点 3 分支）、material_smith（4 节点两阶段 fan-out）、critic（2 节点） |
| 三层兜底 | with_retry 覆盖 architect / material_smith / critic / intent 四类 |
| 规则层 | R0–R7 / M1–M8 纯函数从 legacy 迁入 backend/rules，金标 10 条可回放 |
| API 路由 | /health、/api/v1/auth/{register,login,me}、/api/v1/pipeline/{run,runs} |
| 旧版归档 | legacy/{src,tests,scripts,Makefile,pyproject.toml} |
| 密钥安全 | .env.local 已入 .gitignore；源码零硬编码 |

#d 已知缺口（不粉饰）

1. **真实 DeepSeek 联调未在本轮跑**：70 条测试全部注入 Fake LLM 离线执行；真实调用需有效 DEEPSEEK_API_KEY，启动 `python -m uvicorn backend.main:app --port 8000` 后 `POST /api/v1/pipeline/run` 真跑取证（会消耗配额）。
2. **Milvus 已就绪但学诊暂无向量检索用途**：为后续知识库 / 材料检索预留。
3. **课件中的 MCP 工具层、统一对话入口（HTTP 版意图路由）、SSE 流式输出、多轮记忆 Checkpointer、Langfuse 监控未实现**：记入后续节点。
4. **langgraph 库自身有一条 LangChainPendingDeprecationWarning**：非本项目代码问题。

#e 复跑命令

```
docker compose --env-file .env.local up -d      # 起基础设施（5 容器）
python scripts/seed_data.py                     # 灌测试账号（幂等）
python scripts/verify_env.py                    # 连通性自检
python -m pytest -q                             # 70 passed
python -m uvicorn backend.main:app --port 8000  # /docs 可见全部接口
```

---

# 阶段 C：统一入口与 SSE 分发（课件 8.4–8.6 学诊版）

#d 阶段总述

**观点**：给学诊 v2.0 装一个「总机」——统一入口 `POST /api/v1/chat/stream`：用户一句话进来，先过规则前置拦截（五类社交/元场景零 Token 秒回），再过 LLM 意图路由（full_pipeline / build_graph / materials / review / clarify 五类 label），最后按路由结果做 SSE 分发（进度 / 结果 / 引导 / 追问）。

**理由**：`/api/v1/pipeline/run` 是专线接口（前端表单直接传知识点）；聊天框式交互需要「先理解意图、再决定跑什么、并实时拿到进度与结果」。前置拦截拦住寒暄省 Token；意图路由决定直接跑全链路、只拆靶图还是引导用户；SSE 把「拆靶图 → 配材料 → 语义评审」三阶段进度与最终结果流式推给前端。

**例证**：按课件 8.4–8.6 学诊化拆成三节点：C1 路由层（前置拦截 + LLM 路由）→ C2 SSE 分发端点 → C3 路由聚合与 main 集成；每完成一个节点同步续写本记录。

**落点**：以下按节点复述，收尾给 C 阶段台账。

## 节点 C1 · 统一入口路由层（前置拦截 + LLM 路由）

**节点目标**：建 backend/api/v1/unified_chat.py 的路由层——五类社交/元场景规则前置拦截（零 Token 模板回复）+ LLM 意图路由（五类 label，异常一律降级 full_pipeline）。

**实现思路**：问候/感谢/道别用精确匹配（整句相等，不是包含：「谢谢」命中、「谢谢你」放行给路由，防误伤真实诉求）；身份/功能询问用正则（说法多变）；路由 prompt 让模型输出 {"label","reason"} JSON，_extract_json 兼容 ```json 围栏与前后废话；非法 label 与调用异常都降级 full_pipeline，不阻断流；label → ExecutionMode 映射（pipeline / single / guidance / clarify），confidence=0.85 仅前端展示占位。

**具体动作**：建 backend/api/v1/unified_chat.py（_pre_filter + 五类模板 _REPLY_* + _ROUTE_PROMPT + _LABEL_TO_MODE + _RouteResult + _extract_json + _llm_route）；建 tests/test_unified_chat_route.py 13 条（五类命中 / 精确匹配不等于包含 / 真实问题放行 / 合法 label 路由 / 非法 label 降级 / 异常降级 / 围栏 JSON 解析 / 映射表）。

**成果**：pytest +13，累计 83 passed——「你好/谢谢/再见/你是谁/你能做什么」零 Token 命中模板；「谢谢你」「什么是向量召回」放行给 LLM 路由；路由输出任何异常都降级 full_pipeline。

## 节点 C2 · SSE 分发端点（统一入口流式化）

**节点目标**：把 C1 的路由层接上执行层：新增 `POST /api/v1/chat/stream` SSE 端点，按路由 label 做四分支分发（full_pipeline 流式跑全链路并落库 / build_graph 只跑 Architect / materials·review 引导 / clarify 追问），并让全链路可逐阶段推进度。

**实现思路**：课件 8.5 的「四分支分发 + 事件流」学诊化——前置拦截命中直接推 token 模板 + done（零 Token）；未命中则 `_llm_route` 后推 routing_decision 卡片；full_pipeline 分支先推 pipeline_plan（三步计划），再逐阶段推 progress；进度来源不重写编排逻辑，而是把 orchestrator 的核心抽取成 async generator `_pipeline_events`（先 yield ("progress", stage) 再 yield ("result", 汇总)），对外暴露 `iter_pipeline`，`run_pipeline` 变成消费它的薄包装（行为不变，既有 7 条编排测试全绿）；material_smith 无需文件上传，学诊的 full_pipeline / build_graph 都能在聊天框直接跑；guidance/追问分支与课件一致推卡片。

**具体动作**：改 `backend/core/orchestrator.py`（抽 `_pipeline_events` + 新增 `iter_pipeline`，run_pipeline 消费同一实现）；改 `backend/api/v1/unified_chat.py`（追加 UnifiedChatRequest / _sse 小工具 / _PIPELINE_PLAN_STEPS / _PROGRESS_LABELS / _stream_pipeline / _stream_build_graph / unified_chat_stream，落库复用 save_pipeline_result）；`requirements.txt` 锁定 sse-starlette==2.1.3；建 `tests/test_unified_chat_stream.py` 6 条（前置拦截零 LLM / full_pipeline 事件序列+落库参数 / build_graph 单 Agent / materials 引导 / clarify 追问 / 链路异常转 error 事件）并加 autouse fixture 重置 sse-starlette 的 AppStatus 全局状态（跨测试 anyio.Event 绑定旧事件循环会炸）；`tests/test_orchestrator.py` 补 3 条（iter_pipeline 进度顺序 / architect 失败短路 / 空输入报错）。

**成果**：pytest +9，累计 92 passed——full_pipeline 的 SSE 事件序列钉死为 routing_decision → pipeline_plan → progress(architect/material_smith/critic) → result(含 run_id/target_graph_id/material_set_id 与 fully_valid) → done；任何分支都保证 done 收尾，链路异常转 error 事件不断流。

## 节点 C3 · 路由聚合与 main 集成

**节点目标**：把统一入口挂进总路由并完成应用装配：/chat 路由入 api_router、main.py 补 CORS 与关闭钩子、端到端验证真实 JWT 下的 SSE 流。

**实现思路**：照课件 8.6 的装配顺序——router.py 带前缀聚合（/chat 放最前，语义上是「总机」主入口，/auth 与 /pipeline 是「分机」）；main.py 只做连线：lifespan 启动跑幂等迁移、关闭时 LLMFactory.clear_cache()；CORSMiddleware 放开本地前端开发端口（3000/5173/8080）；Windows conda 的 _lzma DLL 搜索路径修复照课件保留。

**具体动作**：改 backend/api/router.py（include unified_chat 到 /chat 前缀）、backend/main.py（CORS 中间件 + lifespan 关闭清 LLM 缓存 + Windows DLL 修复）；建 tests/test_integration_chat.py 4 条（/api/v1/chat/stream 已挂载 / CORSMiddleware 已安装 / 未带 token 拒访 / 真实登录拿 JWT 后走 SSE 流收到 token+done）。

**成果**：pytest +4，累计 96 passed；路由表：POST /api/v1/chat/stream、POST /api/v1/auth/{register,login}、GET /api/v1/auth/me、POST /api/v1/pipeline/run、GET /api/v1/pipeline/runs。

## C 阶段台账

| 验收项 | 结果 |
| :-- | :-- |
| 测试基线 | pytest 96 passed（阶段 B 70 → C 阶段 +26：C1 13 条 + C2 9 条 + C3 4 条） |
| 统一入口 | POST /api/v1/chat/stream（SSE，JWT 鉴权） |
| 前置拦截 | 五类社交/元场景（问候/感谢/道别/身份/功能）零 Token 模板回复；精确匹配整句相等，不进 LLM |
| LLM 路由 | 五类 label（full_pipeline / build_graph / materials / review / clarify），异常/非法降级 full_pipeline |
| SSE 事件 | routing_decision / pipeline_plan / progress / result / guidance / token / error / done |
| 四分支分发 | full_pipeline 流式全链路+落库 / build_graph 只跑 Architect / materials·review 引导 / clarify 追问 |
| 编排流式版 | orchestrator.iter_pipeline（progress: architect→material_smith→critic + result），run_pipeline 共用同一实现 |
| 应用装配 | router 聚合 /chat /auth /pipeline；main.py CORS + 关闭清 LLM 缓存 + Windows DLL 修复 |
| 依赖 | requirements.txt 锁定 sse-starlette==2.1.3 |

#d 阶段 C 已知缺口（不粉饰）

1. **真实 DeepSeek 联调未在本轮跑**：C 阶段 26 条新测试全部离线（Fake LLM / monkeypatch 路由与链路）；真实链路需 `python -m uvicorn backend.main:app --port 8000` 后带 JWT 调 `POST /api/v1/chat/stream`（会消耗配额）。
2. **多轮记忆 Checkpointer 未接**：统一入口按单轮执行，session_id 仅作标识透传，未挂 LangGraph checkpointer 做上下文延续。
3. **token 事件只用于前置拦截模板**：学诊三个 Agent 的输出是结构化 JSON（靶图/材料/评审），以 result 事件整体推送；未做逐字流式 token。
4. **MCP 工具层、Langfuse 监控未实现**：课件其余扩展仍记入后续节点。

#e 阶段 C 复跑命令

```
python -m pytest -q                             # 96 passed
python -m uvicorn backend.main:app --port 8000  # /docs 可见 /api/v1/chat/stream
# 带 JWT 调统一入口（登录后）：POST /api/v1/chat/stream {"session_id":"s1","message":"你好"}
```

---

# 阶段 D：Checkpointer 多轮记忆与对话历史（课件 5.9 / 7.4 / 7.10 学诊版）

#d 阶段总述

**观点**：给学诊统一入口补上「记忆」两件套——进程内多轮记忆（LangGraph Checkpointer `MemorySaver` 按 thread_id 隔离会话）+ 可持久化对话历史（PostgreSQL `chat_sessions` / `chat_messages` 两表），并让 `/api/v1/chat/stream` 每轮读写上下文。

**理由**：C 阶段统一入口按单轮执行，`session_id` 只做标识透传——用户上一轮问过「什么是向量召回」，下一轮说「那它的负例材料呢」，系统完全不记得上下文。课件用「MemorySaver（图状态）+ 摘要表（跨进程持久化）+ 滑动窗口/摘要压缩（Token 控制）」三件套解决这个问题；学诊照着落地，同时因为学诊三个专家图（Architect / MaterialSmith / Critic）是「输入知识点 → 输出结构化靶图/材料/评审」的单轮流水线（State 里还放着 LLM 对象、不可 msgpack 序列化），多轮记忆挂在「统一入口的对话会话」这一层，而不是挂到三个专家图上。

**例证**：拆成三节点推进：D1 记忆管理底座（memory.py）→ D2 对话历史落库（chat_sessions / chat_messages + chat_store）→ D3 Checkpointer 会话记忆图 + 统一入口接入 + 历史查询接口；每完成一节点同步续写本记录并提交一次 git commit。

**落点**：以下按节点复述，收尾给 D 阶段台账与已知缺口。

## 节点 D1 · 记忆管理底座（backend/core/memory.py）

**节点目标**：落地课件的记忆管理基础工具：MemorySaver 单例管理 + thread_id 构造 + 滑动窗口裁剪 + 摘要压缩（LLM）。

**实现思路**：`get_memory_saver(agent_type)` 按 Agent 类型缓存独立 MemorySaver（不同图 State schema 不同，共用会 msgpack 冲突）；`build_thread_id(user_id, session_id)` 用 `user_{id}_session_{sid}` 隔离会话、`build_config` 拼 configurable 字典；滑动窗口 `trim_messages_to_window` 保留最近 N 轮（1 轮 = 2 条），SystemMessage 置顶不占配额；`should_trigger_summary` 按「轮数 ≥ 阈值且是阈值整数倍」触发（10→20→30 轮），`compress_to_summary` 调 LLMFactory 的 summarize 路由做增量压缩（把旧摘要与新对话合并）；消息文本提取 `msg_text` 兼容 str / list content。

**具体动作**：`backend/core/llm_factory.py` 路由表加 `summarize`（deepseek-chat）；新建 `backend/core/memory.py`（get_memory_saver / build_thread_id / build_config / msg_text / trim_messages_to_window / should_trigger_summary / compress_to_summary + 学诊版摘要 prompt）；新建 `tests/test_memory.py` 7 条（thread_id/config 格式 / saver 单例与隔离 / 窗口裁剪保 System 与最近 3 轮 / 窗口内不裁剪 / 摘要触发 9 不触发 10 触发 / 压缩 prompt 带旧摘要与新对话且 strip / list content 提取）。

**成果**：pytest +7，累计 103 passed——记忆控制两策略（窗口 + 摘要）与 Checkpointer 管理底座离线验证通过。

## 节点 D2 · 对话历史落库（chat_sessions / chat_messages + chat_store）

**节点目标**：给「对话历史」一个可跨进程持久化的落脚点：两新表（会话元数据 + 逐条消息）+ 读写 store（写一轮 UPSERT、摘要 UPSERT、查询排序）。

**实现思路**：照课件 interview_sessions 的「thread_id 唯一 + summary + UPSERT」模式：chat_sessions 存会话级状态（thread_id UNIQUE、summary 摘要、turn_count 轮数、last_label 最近路由意图）；chat_messages 存逐条消息（role user/assistant、content、label、metadata JSONB）。两张表同时进 scripts/init_db.sql（新库首启一次建全）与 migrations._MIGRATIONS（旧库启动自动补建，只增不毁）；写消息用 clock_timestamp() 作 created_at——同一事务内 user/assistant 两条也有先后，排序可靠；查询取「最近 limit 条」再恢复正序，同时间戳按 user 在前兜底。

**具体动作**：改 scripts/init_db.sql（chat_sessions / chat_messages 两表 + chat_sessions 的 updated_at 触发器）；改 backend/db/migrations.py（+4 条幂等补丁：两表 CREATE TABLE IF NOT EXISTS + 两索引）；新建 backend/db/chat_store.py（save_chat_turn / save_chat_summary / list_chat_messages / get_chat_session）；新建 tests/test_chat_store.py 5 条（写两轮+按序查回 4 条 / 会话 turn_count 与 last_label / 摘要 UPSERT 两次覆盖且不改轮数 / 会话不存在时摘要 UPSERT 补建 / limit 取最近 2 条）。

**成果**：pytest +5，累计 108 passed——旧库自动补建两表；一轮对话 = 2 条 chat_messages + chat_sessions.turn_count+1；摘要 UPSERT 幂等。

## 节点 D3 · Checkpointer 会话记忆图 + 统一入口接入 + 历史查询接口

**节点目标**：把 D1 的 Checkpointer/窗口/摘要底座与 D2 的持久化表接进统一入口：新建 LangGraph 会话记忆图（绑定 chat 专属 MemorySaver）、/chat/stream 每轮读写会话记忆、新增 GET /api/v1/chat/history/{session_id}。

**实现思路**：照课件 5.15 的 `compile(checkpointer=...)` 模式建「会话记忆图」：State 的 messages 用 `add_messages` reducer（同 thread_id 跨轮自动累加）；图两节点 `load_memory`（滑动窗口裁剪 + 重算轮数 + 判定是否触发摘要压缩）→ `save_memory`（到 10 轮压缩点调 LLM 生成摘要并 UPSERT 到 chat_sessions）；`record_chat_turn` 走 `graph.ainvoke(state, config=build_config(user_id, session_id))` 把本轮 user/assistant 消息写进对应 thread，`load_chat_history` 先 `aget_state` 读 Checkpointer（窗口裁剪），进程重启后回退 DB chat_messages + chat_sessions.summary。统一入口接入：进入流时读历史→有历史推 `history` 事件并把摘要+最近对话拼进路由 prompt（理解「那它呢」指代）；结束前调 `_record_turn` 双写（DB chat_messages/chat_sessions + Checkpointer 图）；新增 GET /chat/history/{session_id}（JWT）。

**踩坑与修正**：实测发现 FastAPI 的 `yield` 依赖（get_db）在 streaming 响应开始前就已 commit/close，SSE 流内用注入 session 的写入不会落库（turn_saved 日志出现在 commit 之后）——流内 DB 写入一律改独立短事务 `AsyncSessionLocal() + commit`；该修法同时覆盖 `save_pipeline_result` 的流内落库。

**具体动作**：新建 backend/agents/chat_memory/{__init__,state,nodes,graph}.py（ChatMemoryState + load_memory_node/save_memory_node + build_chat_memory_graph/CHAT_MEMORY_GRAPH + record_chat_turn/load_chat_history）；改 backend/api/v1/unified_chat.py（`_build_route_prompt` 注入历史；`_load_history`/`_record_turn`/`_pipeline_summary`/`_graph_summary`；`_stream_pipeline`/`_stream_build_graph` 收集本轮 assistant 摘要；`history` SSE 事件；记录前置拦截/引导/澄清轮次；新增 GET /history/{session_id}；流内 DB 写入改独立事务）；旧测试适配（test_unified_chat_stream / test_integration_chat 加 fake 记忆 fixture；fake route 接收 history）；新建 tests/test_chat_memory.py 6 条（图节点 / 两轮累加与读回 / thread 隔离 / 窗口裁剪 / 第 10 轮触发摘要并 UPSERT chat_sessions / Checkpointer 空时回退 DB）、tests/test_unified_chat_history.py 3 条（多轮 SSE 含 history 事件+路由上下文+历史接口 / 前置拦截轮次入库 / 历史接口挂载且需鉴权）；tests/test_unified_chat_route.py 加 1 条（_build_route_prompt 带/不带历史）。

**成果**：pytest +10，累计 118 passed——第 1 轮无 history 事件、第 2 轮起推 history（turn_count + recent）+ 路由收到上下文；GET /api/v1/chat/history/{session_id} 返回持久化消息按 user→assistant 正序；第 10 轮触发摘要压缩并 UPSERT chat_sessions.summary；Checkpointer 为空时自动回退 DB 历史。

## D 阶段台账

| 验收项 | 结果 |
| :-- | :-- |
| 测试基线 | pytest 118 passed（阶段 C 96 → D 阶段 +22：D1 7 + D2 5 + D3 10） |
| 记忆底座 | backend/core/memory.py：get_memory_saver / build_thread_id(user_{uid}_session_{sid}) / build_config / trim_messages_to_window / should_trigger_summary / compress_to_summary（LLMFactory summarize 路由） |
| 对话历史表 | chat_sessions（thread_id UNIQUE / summary / turn_count / last_label）+ chat_messages（role / content / label / metadata）进 init_db.sql + 4 条幂等迁移 |
| 历史 store | backend/db/chat_store.py：save_chat_turn（2 消息 + 会话 UPSERT）/ save_chat_summary / list_chat_messages / get_chat_session |
| Checkpointer 记忆图 | backend/agents/chat_memory/：ChatMemoryState(add_messages) → load_memory → save_memory，compile(checkpointer=get_memory_saver("chat")) |
| 统一入口接入 | /api/v1/chat/stream：history 事件 + 路由 prompt 注入上下文 + 每轮 _record_turn 双写（DB + 记忆图，前置拦截/引导/澄清也记） |
| 历史查询 | GET /api/v1/chat/history/{session_id}（JWT，返回 messages/turn_count/summary/last_label） |
| 双写落库 | SSE 流内 DB 写入改独立短事务（AsyncSessionLocal + commit），修掉 yield 依赖在流开始前关闭导致的未提交 |
| Git 提交 | 基线 86e0a82（B/C）、D1 1629692、D2 db17b26、D3 本次提交 |

#d 阶段 D 已知缺口（不粉饰）

1. **真实 DeepSeek 联调未在本轮跑**：摘要压缩的 LLM 调用用 Fake 验证；真实摘要质量需 DEEPSEEK_API_KEY 真跑 10 轮对话取证。
2. **Checkpointer 仅进程内 MemorySaver**：服务重启后热状态丢失，靠 DB chat_messages/chat_sessions 回退（已测）；跨实例部署需换 AsyncPostgresSaver。
3. **get_db 的 streaming 语义限制**：SSE 流内不能用 Depends(get_db) 注入的 session 写入——已改为独立短事务；其他新增流式接口需沿用此约定。
4. **MCP 工具层、Langfuse 监控未实现**：课件其余扩展仍记入后续节点。

#e 阶段 D 复跑命令

```
python -m pytest -q                             # 118 passed
python -m uvicorn backend.main:app --port 8000  # /docs 可见 /api/v1/chat/history/{session_id}
# 多轮：POST /api/v1/chat/stream 同一 session_id 连发两轮，第 2 轮 SSE 首事件为 history
```

---

# 阶段 E：MCP 工具层与可观测性（课件 5.10 + Langfuse 指南学诊版）

#d 阶段总述

**观点**：给学诊装上「对外接口层 + 对内观测层」：MCP 工具层把靶图检索与 R0–R7 / M1–M8 规则闸以标准 MCP 协议暴露（挂载进 FastAPI 主进程，不另起进程）；Langfuse 可观测层按配置驱动接入，未启用时零开销 Noop，启用后每轮 /chat/stream 一条 trace（含路由/链路 span 与 fully_valid score）。

**理由**：课件 5.10 的 MCP 让「工具实现一次，所有 Client 通用」——学诊里天然适合做 MCP 工具的两件事：① 检索已生成的靶图（对应课件的知识库 MCP，Milvus → 学诊是 PostgreSQL target_graphs）；② 纯函数规则闸校验（R0–R7 / M1–M8 零 Token 可离线复算，教师端/外部 Agent 可拿任意靶图 JSON 来校验）。可观测性解决「Token 不透明 / 问题难定位」：学诊链路是三 Agent 串联 + 意图路由，出问题必须能按 session 回看每一段。

**例证**：拆三节点：E1 MCP 工具层（两 Server + Client）→ E2 FastAPI 主进程挂载（lifespan 驱动 session manager + 集成测试）→ E3 Langfuse 可观测层（observability.py + 配置 + /chat/stream 接入）；每节点写 Readme 并单独 commit。

**落点**：以下按节点复述，收尾给 E 阶段台账与已知缺口。

## 节点 E1 · MCP 工具层（两 Server + 通用 Client）

**节点目标**：按课件 5.10 的模式实现学诊 MCP 工具层：靶图检索 MCP Server（search_target_graphs）、规则校验 MCP Server（validate_target_graph / validate_materials）、通用 JSON-RPC MCP Client（call_mcp_tool / list_mcp_tools）。

**实现思路**：FastMCP(stateless_http=True, json_response=True) 让每次 POST 自包含（无需 initialize 握手）；靶图检索查 PostgreSQL target_graphs（ILIKE 关键词 + tenant_id 隔离 + top_k 上限 20，JSONB graph 统一转 dict）；规则校验直接包 backend/rules 的 validate_target_graph / validate_materials（dict 入参天然支持，Issue dataclass → asdict 成 {valid, issue_count, issues}）；Client 走 JSON-RPC 2.0 tools/call，Accept: application/json、trust_env=False 绕代理，解析时遍历全部 content 条目（兼容 FastMCP 不同版本对 list 的序列化），单个 dict 解包返回本体，错误信封抛 ValueError；两个 Server 各自带独立运行入口（默认 8001/8002 端口）。

**具体动作**：新建 backend/mcp/{__init__, graph_search_server, rule_check_server, client}.py；requirements.txt 锁 mcp==1.26.0；新建 tests/test_mcp_tools.py 11 条（靶图校验合法/非法、材料校验缺 M1、检索命中/未命中、Client 单 dict 解包、JSON list 文本、多 TextContent、错误信封、空 content、tools/list）。

**成果**：pytest +11，累计 129 passed——MCP 工具函数离线可用（真实 DB 检索 target_graphs、规则闸复算）；Client 解析四类 JSON-RPC 响应形态经 MockTransport 验证。

## 节点 E2 · MCP 挂载 FastAPI 主进程（lifespan 驱动 + 集成验证）

**节点目标**：把两个 MCP Server 挂载进 FastAPI 主 app（不另起进程）：/mcp/graphs/mcp 与 /mcp/rules/mcp，一个端口同时提供 REST/SSE 与 MCP。

**实现思路**：照课件 5.10.5——FastMCP 的 `streamable_http_app()` 懒创建 `session_manager`，先在模块级调一次拿到子应用（让 lifespan 与 mount 共享同一实例），lifespan 内 `async with graph_search_mcp.session_manager.run(): async with rule_check_mcp.session_manager.run(): yield` 手动驱动 anyio task group（`app.mount()` 不传播子应用 lifespan，不驱动则首个请求抛 RuntimeError: Task group is not initialized）。挂载路径 `/mcp/graphs`、`/mcp/rules`（FastMCP 自动追加 `/mcp`）。

**踩坑**：① mcp 1.26 默认 DNS rebinding 防护只放行 localhost / 127.0.0.1 Host（测试基址用 http://localhost:8000，否则 421 Misdirected Request）；② `StreamableHTTPSessionManager.run()` 每实例只能调用一次 → 集成测试每个 Server 只在一个测试里启动一次（不按每个场景重复 run）。

**具体动作**：改 backend/main.py（import 两个 mcp + 模块级 `streamable_http_app()` + lifespan 嵌套 `session_manager.run()` + `app.mount` 两个子应用）；新建 tests/test_mcp_integration.py 2 条（rules 挂载端到端：原生 JSON-RPC tools/list、tools/call 合法靶图 valid、通用 Client 走同一挂载端点非法图出 R0；graphs 挂载端到端：tools/list + 空检索）；TestClient 冒烟验证 lifespan + 挂载。

**成果**：pytest +2，累计 131 passed；`/mcp/rules/mcp` → ['validate_target_graph', 'validate_materials']，`/mcp/graphs/mcp` → ['search_target_graphs']；TestClient 冒烟输出「lifespan + mcp mount smoke ok」。

## 节点 E3 · 可观测性（Langfuse 适配层 + 统一入口接入）

**节点目标**：按课件《Langfuse 监控与评估完整指南》的「手动 SDK + 回调」思路做学诊可观测层：每轮 /api/v1/chat/stream = 一条 trace（user_id / session_id / tags / 输入），子 span 记 routing / pipeline / build_graph 阶段，收尾 update 输出摘要、回写 fully_valid score；且配置驱动、默认关闭零开销。

**实现思路**：新建 backend/core/observability.py 作为薄适配层——is_observability_enabled（langfuse_enabled 且双 key 非空）、get_langfuse_client（懒加载单例，未启用/初始化失败返回 None）、TurnTrace（with 上下文：enter 用 langfuse.propagate_attributes 带 user/session/tags/trace_name + start_as_current_observation(chain)；span(name) 返回子 observation 或 nullcontext；update/score 走 update_current_span / score_current_trace；exit 统一 flush）。所有 SDK 调用包 try/except：观测失败只告警不阻断业务（课件「测试环境不想产生真实数据」用 LANGFUSE_ENABLED=false 静默跳过）。Settings 加 4 个 langfuse_* 字段（默认 False / 空串）；.env.example 补占位。

**具体动作**：
- 新建 backend/core/observability.py；
- backend/config.py 加 langfuse_enabled / langfuse_public_key / langfuse_secret_key / langfuse_host；
- .env.example 加可观测性配置段；requirements.txt 锁 langfuse==5.3.0；
- unified_chat.py：event_generator 用 turn_trace 包住整轮（前置拦截分支也记 update label=pre_filter）；routing / pipeline / build_graph 各包 trace.span；_stream_pipeline 把 fully_valid 写入 turn；收尾 trace.update(output=label+summary) + 有 fully_valid 时 trace.score("fully_valid", 1.0/0.0, comment=label=...)；
- 新建 tests/test_observability.py 5 条（默认 Noop 且 trace_id None；注入 fake client 验证调用序列 chain→span、update、score、flush；观测异常（update/score/flush/enter 抛错）不阻断；e2e full_pipeline 接 trace 断言 created 参数/spans=[routing,pipeline]/score=("fully_valid",1.0)；e2e 前置拦截只 update 不 score 不建 span）。

**成果**：pytest +5，累计 136 passed；默认配置下观测层零开销（不 import langfuse、不触网）；启用开关打开后按 fake client 验证的序列上报（真实 Langfuse 服务联调需用户提供 cloud/自托管 key，见缺口）。

## E 阶段台账

| 验收项 | 结果 |
| :-- | :-- |
| 测试基线 | pytest 136 passed（阶段 D 118 → E 阶段 +18：E1 11 + E2 2 + E3 5） |
| MCP Server 1 | backend/mcp/graph_search_server.py：search_target_graphs（PG target_graphs ILIKE + tenant 隔离 + top_k≤20） |
| MCP Server 2 | backend/mcp/rule_check_server.py：validate_target_graph（R0–R7）/ validate_materials（M1–M8）→ {valid, issue_count, issues} |
| MCP Client | backend/mcp/client.py：call_mcp_tool / list_mcp_tools（JSON-RPC 2.0，Accept: application/json，trust_env=False，单 dict 解包） |
| 主进程挂载 | main.py：模块级 streamable_http_app + lifespan 嵌套 session_manager.run + mount /mcp/graphs、/mcp/rules（端点 /mcp/graphs/mcp、/mcp/rules/mcp） |
| 可观测层 | backend/core/observability.py：turn_trace / TurnTrace（Noop by default，Langfuse v5 propagate_attributes + start_as_current_observation + score_current_trace） |
| 统一入口接入 | /chat/stream：每轮一条 chat-stream trace，span=routing/pipeline/build_graph，fully_valid score 1.0/0.0 |
| Git 提交 | E1 6d52ddb、E2 5c386d8、E3 本次提交 |

#d 阶段 E 已知缺口（不粉饰）

1. **真实 Langfuse 联调未跑**：无 cloud/自托管 key，启用路径用 fake client 验证调用序列；开 LANGFUSE_ENABLED=true 后需真 key 人工查验 trace 面板。
2. **观测只覆盖统一入口**：/api/v1/pipeline/run（直连接口）与三专家图内部 LLM 调用未挂 CallbackHandler 节点级追踪（仅 /chat/stream 一个 trace + 阶段 span）；如需 token 级细粒度可再挂 langfuse.langchain.CallbackHandler。
3. **MCP 传输安全用默认 localhost 限制**：mcp 1.26 默认 DNS rebinding 防护只放行 localhost/127.0.0.1 Host；外部域名部署需配置 TransportSecuritySettings.allowed_hosts。
4. **MCP 靶图检索是 ILIKE 关键词匹配**（Milvus 向量库未接），大库检索性能与召回质量未验证。

#e 阶段 E 复跑命令

```
python -m pytest -q                                   # 136 passed
# MCP 挂载端点（uvicorn 启动后）
python -m uvicorn backend.main:app --port 8000
#   POST http://localhost:8000/mcp/rules/mcp  {"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
#   POST http://localhost:8000/mcp/graphs/mcp {"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}
# 独立运行两个 MCP Server
python backend/mcp/graph_search_server.py   # 8001
python backend/mcp/rule_check_server.py     # 8002
# 启用 Langfuse：.env.local 设 LANGFUSE_ENABLED=true + PUBLIC/SECRET KEY → 跑一轮 /chat/stream 后在 Langfuse 面板看 trace
```

---

# 阶段 F：Agent 名册补齐与前端联调（《学习观》第 34 章 + docs/Readme Agent 名册）

#d 阶段总述

**观点**：按 docs/Readme 的 Agent 名册把学诊八角色补齐——本轮新增 Intake 学情采集、Diagnostician 学况诊断、Coach 学习执行、Examiner 验证、Replanner 复诊五个 Agent（Architect / MaterialSmith / Critic 已在阶段 B 落地），再把课件 09 章的 Vue3+Vite 前端架构复用为学诊前端并做前后端联调。

**理由**：《学习观》第 34 章的五步循环「描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型」此前只落了「描述知识（Architect）」与「制定材料（MaterialSmith + Critic）」；缺的是「评估学况」（第 34 章七项诊断，输入是学习者历史信息或一般新手先验）、「继承模型」（Coach 例规/规例编排五阶段）、「验证模型」（Examiner 未见情境题 + 泛化度分级）以及验证后的「复诊」（Replanner 依据失败类型决定改材料还是重拆靶图）。

**例证**：拆节点 F1 Intake → F2 Diagnostician → F3 Coach → F4 Examiner → F5 Replanner（各含 agent 包 + /api/v1/learning/* 接口 + 测试），再 F6 前端骨架 → F7 前端学诊页面 → F8 前后端联调；每节点先对照第 34 章复核需求，写入本 Readme 后单独 commit。

**落点**：以下按节点复述，收尾给 F 阶段台账与已知缺口。

## 节点 F1 · Intake 学情采集 Agent

**节点目标**：对照名册「Intake 学情采集：采集已学知识、自下/自上偏好、既有正负迁移、学习目标；对话 + 历史画像 → LearnerProfile；多轮对话」。第 34 章复核：「评估学况」要求依据学习者的知识结构（历史信息）推测状态，并规定「倘若连学习者的知识结构（历史信息）也没有，那就只能将一般人在学习该知识时的普遍状态作为先验信息来实施推测」——Intake 负责采集这份历史信息，兜底必须能回落一般新手先验。

**实现思路**：LangGraph 两节点图 extract（结构化 LLM 抽 LearnerProfile 原始字段：goal / known / preferred_direction / positive_transfer / negative_transfer / notes）→ merge（纯函数合并：goal 抽取>既有>goal_hint；known 与 transfer 取「既有+抽取」并集保序去重；direction 非法枚举回退 bottom_up；记 source=conversation）。输入支持字符串或消息列表；空输入抛 InvalidInputError。外层 @with_retry(agent_type="intake") 三层兜底：LLM 连续失败 → AgentFallbackHandler._intake_fallback → run_intake 回落 default_profile(goal)（source=default_prior，保留既有画像事实）。

**具体动作**：新建 backend/agents/intake/{__init__, state, prompts, nodes, graph}.py、backend/api/v1/learning.py（POST /api/v1/learning/intake，JWT，返回 {profile, status, fallback_used, learner_id}）；router.py 挂 /learning；llm_factory 路由表加 intake；retry.py 注册 _intake_fallback；tests/test_intake.py 8 条（图节点、正常抽取、既有画像合并、direction 非法回退、消息列表输入、空输入拒绝、LLM 失败三次重试后回落先验、API 200）。

**成果**：pytest +8，累计 144 passed；Intake 单 Agent 与 /api/v1/learning/intake 接口可用。

## 节点 F2 · Diagnostician 学况诊断 Agent

**节点目标**：对照名册「Diagnostician 学况诊断：按第 34 章七项诊断：学习误区、学习偏好、坍缩误区、适配解释、既有知识迁移、适配拆分、掌握情况；画像 + 靶图 → Diagnosis；RAG + 结构化输出」。第 34 章复核：七项诊断逐条落到 prompt；有验证反馈时要「结合验证反馈再次推测」；无历史画像时按「一般人学习该知识的普遍状态」作先验。

**实现思路**：LangGraph 两节点图 diagnose（LLM 结构化输出七项 → 按固定顺序规范化：乱序重排、未知维度丢弃、重复取首、severity 非法归 low、缺项用 prior_item 先验补齐并标 missing=True）→ advise（纯函数：方向 = LLM 建议 > 画像偏好 > bottom_up；按第 34 章「制定材料」规则从非先验条目文本提炼 material_hints：下层丢失→补下层例子与对比例组降低抽象层级；上层丢失→验证材料引导接触上层；下上错配→核对对应关系；概念混淆/负迁移→对比例组；记言待学→用验证材料测未见；掌握度中高→优先补验证材料）。三层兜底：LLM 失败→_diagnostician_fallback→run_diagnostician 七项全部回落先验并走同一 advise。

**踩坑与修正**：① 先验条目文案「暂未见下层丢失」会被 advise 的关键词匹配误命中 → 规约 missing=True 的先验条目不参与文本匹配；② test 预期 mastery 先验含「先验」字样，补齐文案。

**具体动作**：新建 backend/agents/diagnostician/{__init__, state, prompts, nodes, graph}.py（prompts.py 定义 DIAGNOSIS_DIMENSIONS 七项枚举）；learning.py 加 POST /api/v1/learning/diagnose（graph 必填，profile / verification 可选）；llm_factory 加 diagnostician 路由；retry.py 加 _diagnostician_fallback；tests/test_diagnostician.py 8 条（图节点、七项规范化+缺项先验+非法 severity、验证反馈进 prompt、默认先验画像、画像方向偏好、三层兜底回落先验、非法输入、API 200）。

**成果**：pytest +8，累计 152 passed；Diagnostician 单 Agent 与 /api/v1/learning/diagnose 接口可用。

## 节点 F3 · Coach 学习执行 Agent

**节点目标**：对照名册「Coach 学习执行：例规编排或规例编排推进：定向 → 示范 → 练习 → 变式 → 反馈；材料集 → 阶段化会话；状态机 + SSE」。第 34 章复核：「继承模型」指正确使用学习材料在脑中重建知识，围绕可泛化模型；组织材料必须按模型分开（避免 A 的例子和 B 的例子混在一起）；下上维度决定例规编排（先例子后规则）或规例编排（先规则后例子）。

**实现思路**：纯状态机（不耗 LLM），LangGraph 四节点循环图 organize（deps 拓扑排序 Kahn + 同层保声明序 + 有环兜底；材料按 submodel_id 分组，未知子模型材料丢弃）→ schedule（每个子模型展开五阶段 orient/demonstrate/practice/variant/feedback；示范阶段 bottom_up 先例后规、top_down 先规后例；练习引用 verify；变式优先 contrast 否则 lower；反馈回看 upper）→ step（按 cursor 取当前阶段，越界置 finished）→ advance（cursor+1，条件边 route_after_step 回到 step 或结束）。另提供 CoachSession（基于 plan 的游标分步器：current/advance/finished/progress/to_dict/from_dict）供 SSE 逐步推演。

**具体动作**：新建 backend/agents/coach/{__init__, state, prompts, nodes, graph, session}.py；learning.py 加 POST /learning/coach/session（返回 plan + session + current_stage）与 POST /learning/coach/session/stream（SSE：session → stage×N → done）；tests/test_coach.py 9 条（图节点、拓扑序+五阶段+孤儿材料忽略、bottom_up 示范顺序+练习/变式/反馈材料映射、top_down 示范顺序、direction 取 diagnosis、CoachSession 步进与序列化、非法输入、JSON 接口、SSE 接口 15 stage + done）。

**成果**：pytest +9，累计 161 passed；Coach 单 Agent 与两个接口（JSON/SSE）可用。

## 节点 F4 · Examiner 验证 Agent

**节点目标**：对照名册「Examiner 验证：生成未见情境题，区分记忆验证与学习验证，输出泛化度分级；靶图 → VerificationReport；规则判分 + LLM 评分」。第 34 章复核：验证模型——记忆验证看重现已见、学习验证看泛化未见；学习验证材料必须是学习材料之外的未见情况；掌握情况要靠验证材料评估而非复述三个表述；验证需能暴露知识坍缩。

**实现思路**：LangGraph 三节点图 generate（结构化 LLM 为每个子模型出一题：question/expected_answer/reasoning/kind=learn|memory；按靶图子模型顺序整理，漏项用未见情境模板题补齐）→ grade（有答案才判分：先 rule_grade 规则判分——规范化后相同/互相包含得 1.0，否则按期望答案 bigram 召回率；learn 题若传 judge_llm 则用 LLM 评分并限幅 0~1，judge 异常退回规则分）→ summarize（passed/failed 子模型按 0.6 阈值；泛化度分级：未作答 pending；只有记忆题 → none（重现≠学会，附 no_learn_item）；否则均分≥0.85 high / ≥0.6 medium / ≥0.3 low / 否则 none；失败标签 <sid>:failed）。三层兜底：LLM 失败 → _examiner_fallback → run_examiner 返回 pending 报告（不能把未验证当学会）。

**具体动作**：新建 backend/agents/examiner/{__init__, state, prompts, nodes, graph}.py；learning.py 加 POST /api/v1/learning/verify（graph 必填，materials / answers 可选）；llm_factory 加 examiner 路由；retry.py 加 _examiner_fallback；tests/test_examiner.py 9 条（图节点、rule_grade 纯函数、出题+模板补漏项、规则判分汇总/分级、LLM 评分覆盖与异常退回规则分、只有记忆题→none+no_learn_item、三层兜底 pending、非法输入、API 200）。

**成果**：pytest +9，累计 170 passed；Examiner 单 Agent 与 /api/v1/learning/verify 接口可用。

## 节点 F5 · Replanner 复诊 Agent

**节点目标**：对照名册「Replanner 复诊：定位失败类型（记言待学/下层丢失/上层丢失/下上错配/判联错配/编码繁重），决定改材料还是重拆靶图；验证报告 → ReplanAction；条件回环」。第 34 章复核：获得验证反馈后流程回到「评估学况」重新进入循环（评估学况→制定材料→继承模型→验证模型）直至泛化能力达标；材料应对治（混淆→对比例组、上层丢失→验证材料+上层引导、下层缺失→补下料、例子失效→降抽象层级）。

**实现思路**：LangGraph 两节点图 classify（无失败子模型直接返回不耗 Token；否则 LLM 为每个失败子模型归类六种失败类型，未知类型/漏项按规则兜底记言待学）→ decide（纯函数条件回环：① 无失败：pending→continue+examiner，否则 continue+done 保持；② 任一失败类型 ∈ {下上错配、判联错配、编码繁重} → rebuild_graph（next_step=architect）；③ 同类型历史连续 ≥2 次（本次+历史末尾连续）→ rebuild_graph（材料反复不过说明拆错了）；④ 其余 → rematerialize（next_step=material_smith）并输出对应 material_hints）。三层兜底：LLM 失败→_replanner_fallback→rule_classify 规则兜底（默认记言待学）后走同一 decide。

**踩坑与修正**：并列平分（lower_lost + mismatch_judge_relation 各 1）时「取多数」会选到 lower_lost 而漏掉错配类 → 改为错配类一旦出现即重拆，dominant 取首个错配类型。

**具体动作**：新建 backend/agents/replanner/{__init__, state, prompts, nodes, graph}.py；learning.py 加 POST /api/v1/learning/replan（verification 必填，diagnosis / failure_history 可选）；llm_factory 加 replanner 路由；retry.py 加 _replanner_fallback；tests/test_replanner.py 10 条（图节点、达标不调 LLM 保持、pending 先验证、记言→改材料、错配→重拆、连续 2 次触发重拆、非法类型规范化+漏项兜底、LLM 失败规则兜底、非法输入、API 200）。

**成果**：pytest +10，累计 180 passed；Replanner 单 Agent 与 /api/v1/learning/replan 接口可用。

## 节点 F6 · 前端骨架（Vue3+Vite+ElementPlus+Pinia+Router）

**节点目标**：复用课件 09 章前端架构（Vue3 Composition API + Vite 5 + Element Plus + Pinia + Vue Router 4 + Axios），改为学诊对应前端：先搭骨架（登录页、主布局、Dashboard 三入口），为 F7 学诊页面与 F8 前后端联调打好地基。

**实现思路**：dev 服务器 :3000，vite proxy 把 `/api` 转发到 `http://localhost:8000`；Axios 实例 baseURL `/api/v1`，请求拦截器从 localStorage 注入 `Bearer ld_token`，响应拦截器 401 清 token 并跳 `/login`；Pinia `useAuthStore` 管理 token/userId/role（初始化读 localStorage）；Router 守卫未登录跳 `/login?redirect=...`、已登录访问 `/login` 跳 `/dashboard`；SSE 后续走 `VITE_API_BASE_URL` 直连（绕过代理缓冲）。侧边菜单预留 `/chat`、`/pipeline`、`/learning` 三项，路由在 F7 补齐。

**踩坑与修正**：`npm install` 报 allowScripts 未批准 esbuild/vue-demi 的 postinstall，担心 esbuild 平台二进制缺失；实测 `npm run build` 通过（optionalDependencies 已装 win32-x64 二进制），无需额外批准。

**具体动作**：修改 `.gitignore`（加 `node_modules/`、`frontend/dist/`）；新建 `frontend/` 下 package.json、vite.config.ts、tsconfig.json、index.html、.env.example、src/env.d.ts、src/main.ts、src/App.vue、src/api/client.ts、src/api/auth.ts、src/stores/auth.ts、src/router/index.ts（login + dashboard）、src/components/layout/AppLayout.vue、src/views/LoginView.vue、src/views/DashboardView.vue；执行 `npm install --no-fund --no-audit` 与 `npm run build`。

**成果**：`npm run build` 成功（1681 modules，dist 产物生成）；学诊前端骨架就绪，登录/守卫/布局/Dashboard 三入口可用（测试账号 seed：learner/Learner@123456）。

## 节点 F7 · 前端学诊页面（统一对话 SSE / 全链路 / 学习会话）

**节点目标**：把学诊四大功能落成可操作页面：① AI 学诊助手（统一入口 SSE）② 全链路（Pipeline）③ 学习会话（Intake→诊断→Coach 五阶段→验证→复诊），并补齐 F6 预留的 `/chat`、`/pipeline`、`/learning` 路由。

**实现思路**：新增 SSE 直连工具 `api/sse.ts`（fetch + ReadableStream 逐行解析 `data:{...}`，带 Bearer token，直连 `VITE_API_BASE_URL` 绕过 vite 代理缓冲）；`api/chat.ts` 封装 `/chat/stream` 与 `/chat/history/{id}`；`api/pipeline.ts` 封装 `/pipeline/run` 与 `/pipeline/runs`；`api/learning.ts` 封装 `/learning/{intake,diagnose,verify,replan}` 与 `/coach/session`、`/coach/session/stream`。UnifiedChatView 按事件类型渲染：routing_decision（路由卡片）/pipeline_plan（三步计划）/progress（阶段标签）/result（结果摘要卡）/guidance（引导）/token（流式文本）/error/history/done；LearningView 用五段卡片串起整条学习闭环，Coach 阶段用 SSE 收齐后本地游标「上一步/下一步」浏览。

**具体动作**：新建 `frontend/src/api/{sse,chat,pipeline,learning}.ts`、`views/chat/UnifiedChatView.vue`、`views/pipeline/PipelineView.vue`、`views/learning/LearningView.vue`；`router/index.ts` 补三条子路由；执行 `npm run build`。

**成果**：`npm run build` 成功（1694 modules，新增 3 个异步页面 chunk 与 sse 公共 chunk）；前端三个学诊页面与全部后端接口对接完成。

## 节点 F8 · 前后端联调测试（vite proxy + SSE + 真实登录）

**节点目标**：启动真实后端 uvicorn :8000 与前端 vite dev :3000，验证三条链路：① 经 vite proxy `/api` 的真实登录 + JWT 鉴权访问受保护接口；② SSE 直连后端（绕过代理缓冲）的统一入口对话与 Coach 五阶段会话流；③ 前端页面可访问。把联调固定成可复跑脚本。

**踩坑与修正**：系统 `python` 指向 Anaconda base（无 uvicorn）→ 必须用项目环境 `C:\ProgramData\Anaconda3\envs\edu_agent\python.exe` 启动；后端真实登录依赖 PostgreSQL（docker ld_postgres 映射 5433）与 seed 账号，启动时迁移 8 条幂等运行成功。

**具体动作**：新增 `scripts/verify_frontend.py`（httpx，7 项检查：GET / 页面、proxy 登录 learner、proxy /auth/me、proxy /pipeline/runs、proxy /learning/coach/session 五阶段、SSE 直连 /chat/stream 「你好」→ token+done、SSE 直连 /learning/coach/session/stream → session+stage×5+done）；实跑：启动 `python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000` 与 `frontend/npm run dev -- --host 127.0.0.1`，执行 `python scripts/verify_frontend.py`。

**成果**：联调 7 项全部 PASS（frontend dev page / proxy login role=learner / /auth/me / /pipeline/runs / coach/session stages=5 / SSE chat/stream events=[token, done] / SSE coach/session/stream stages=5 events=7）；pytest 回归 180 passed。

## F 阶段台账

| 验收项 | 结果 |
| :-- | :-- |
| 测试基线 | pytest 180 passed（阶段 E 136 → F 阶段 +44：F1 8 + F2 8 + F3 9 + F4 9 + F5 10） |
| Agent 名册补齐 | Intake（b3f0d0b）、Diagnostician（bf38f00）、Coach（175b0d8）、Examiner（53ae201）、Replanner（7ef9746），加上 B 阶段 Architect / MaterialSmith / Critic 八角色齐全 |
| 学习闭环接口 | backend/api/v1/learning.py：POST /intake、/diagnose、/coach/session、/coach/session/stream(SSE)、/verify、/replan（全部 JWT） |
| 前端骨架 | frontend/（Vue3 + Vite 5 + Element Plus + Pinia + Router + Axios）：登录/守卫/AppLayout/Dashboard（fbbf950） |
| 前端学诊页面 | UnifiedChatView（SSE 全事件渲染）、PipelineView（全链路+历史）、LearningView（Intake→诊断→Coach 五阶段→验证→复诊）（c1567e3） |
| 前后端联调 | scripts/verify_frontend.py：proxy 登录 + 受保护接口 + SSE 直连 7 项全 PASS |
| 构建验证 | `npm run build` 成功（1694 modules） |
| Git 提交 | F1 b3f0d0b、F2 bf38f00、F3 175b0d8、F4 53ae201、F5 7ef9746、F6 fbbf950、F7 c1567e3、F8 本次提交 |

#d 阶段 F 已知缺口（不粉饰）

1. **联调脚本未自动化进 pytest**：`scripts/verify_frontend.py` 需人工先启动 uvicorn + vite dev（依赖本地 docker PostgreSQL 与 seed 账号），不在 `pytest -q` 里；CI 无数据库/无 dev server 时不会跑。
2. **浏览器 UI 交互未做自动化**：联调覆盖 HTTP/SSE 协议层（登录、代理、流解析），页面渲染与点击未跑 E2E（无 Playwright）；前端仅 `npm run build` 通过，未装 vue-tsc 做完整模板类型检查。
3. **LLM 路径联调未覆盖**：联调只跑了零 Token 路径（「你好」前置拦截）与纯规则路径（Coach），未端到端调真模型跑 Intake/Diagnostician/Examiner/Replanner 与全链路（依赖 DeepSeek 额度，单 Agent 层已用 fake LLM 单测覆盖）。
4. **学习会话状态未落库**：LearningView 的五阶段会话/画像/诊断/验证/复诊为前端会话内状态，未持久化（无学习会话表），换页需重跑；Replanner 的 failure_history 也未在前端跨轮累积。
5. **前端构建 chunk 过大**：Element Plus 全量引入，主 chunk >1.1MB（gzip 374KB）；后续可按需引入或 manualChunks 切分。
6. **全链路/学习会话未能控制成本**：PipelineView 的「运行全链路」直接调真模型，耗时数十秒，未做取消/进度流（已有 /chat/stream 流式替代）。

#e 阶段 F 复跑命令

```
python -m pytest -q                                   # 180 passed
# 前端构建
cd frontend && npm install && npm run build           # dist 产物
# 前后端联调（需 docker ld_postgres 已启动 + .env.local 配置）
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
cd frontend && npm run dev -- --host 127.0.0.1        # http://127.0.0.1:3000
python scripts/verify_frontend.py                     # 7 项全 PASS
```

---

# 阶段 G：联调缺陷修复（知识点清洗 / concept_only 一致性 / 降级后复检）

#d 阶段总述

**观点**：修掉前后端联调实际跑出的三处缺陷：① 用户口语「我想学求导法则」被当成整句知识点落库与入 prompt；② Architect 把知识点判为 concept_only 却产出带 deps/错误 entry-exit 的靶图，修复两轮仍不通过 R1；③ 降级后未重跑校验，落库的 rule_issues 仍指向降级前的图。

**理由**：第一处污染 knowledge 入参与展示；第二处直接导致 target_graph_status=degraded → fully_valid 永远为 false；第三处让降级后已合法的图仍带着 2 条过期 issue，误导排查。

**例证**：run_id=3b2bbbfa-0259-4bbe-a9d4-d90ad3c36824：knowledge=「我想学求导法则」、target_graphs.rule_issues 写 concept_only_has_deps + entry_exit_mismatch（提到 sm1..sm6），而实际降级后的 graph 只有 sm1、deps=[]、entry=exit=[sm1]。

**落点**：以下按节点复述，收尾给 G 阶段台账与已知缺口。

## 节点 G1 · 知识点清洗（extract_knowledge）

**节点目标**：在进入 Architect/pipeline 前把用户口语中的请求前缀与标点清洗掉，拿到知识点本体；避免 knowledge 落库与 prompt 入参被「我想学」污染。

**实现思路**：新建纯函数 `backend/core/knowledge.py::extract_knowledge`：去首尾空白与句尾标点 → 去外层引号 → 按长前缀优先剥一层请求前缀（我想学/我想学习一下/帮我学/怎么学/请问等）→ 去前缀后「一下」→ 再去首尾标点与引号；清洗后为空（如只说「我想学」）回退原句保证非空。接线两处：orchestrator `_pipeline_events` 统一清洗（覆盖 `/chat/stream` 全链路与 `/pipeline/run`）；统一入口 `_stream_pipeline` / `_stream_build_graph` 显式清洗后传参（build_graph 不经 orchestrator）。

**具体动作**：新建 `backend/core/knowledge.py`、`tests/test_knowledge.py`（15 条：12 条参数化清洗用例 + 全链路入参/结果清洗 + build_graph 与 pipeline 两条 SSE 分支入参清洗）；修改 `backend/core/orchestrator.py`、`backend/api/v1/unified_chat.py`。

**成果**：`extract_knowledge(「我想学求导法则」) == 「求导法则」`；相关测试 31 passed（knowledge + orchestrator + unified_chat_stream）。

## 节点 G2 · Architect 对 concept_only 的一致性约束

**节点目标**：LLM 把知识点判为 concept_only 却产出带 deps/relation 或错误 entry/exits 的自相矛盾靶图时，不再消耗修复轮次直至降级，而是在校验前确定性纠偏，并强化 prompt 约束。

**实现思路**：① 在 `backend/agents/architect/nodes.py` 新增纯函数 `normalize_concept_only_graph`：仅当 `knowledge_class == "concept_only"` 时，过滤掉非 discriminative 或 role=relation 的子模型，`deps` 置空，`entry`/`exit` 置为保留判别模型 id 全量（无判别模型时原样返回交规则闸报错）；在 `_call_llm` 返回后调用（generate/repair 共用，校验前生效）。② 在 `backend/agents/architect/prompts.py` 第 4 条硬约束写明：concept_only 不得含 associative/relation、deps 必须空数组、entry/exit 必须等于全部子模型 id 集合；多规则带依赖（如求导法则含和差/积/商/链式）必须判 relation_with_context。

**具体动作**：修改 `backend/agents/architect/nodes.py`、`backend/agents/architect/prompts.py`；`tests/test_architect.py` 新增 5 条测试（concept_only 带 deps 与错误 entry/exit 首次即校验通过、concept_only 丢弃 relation 子模型、relation_with_context 不受影响、无判别模型时不变、prompt 含约束）。

**成果**：`test_architect.py` 共 12 条全过（连同 rules/api 共 21 passed）；「concept_only + deps/entry-exit 不一致」不再触发修复/降级。

## 节点 G3 · 降级后重跑校验覆盖 rule_issues

**节点目标**：降级后的靶图必须重新跑 R0–R7，`rule_issues` / `architect_issues` 反映降级后图上的真实问题，不再把降级前的 2 条过期 Issue 写进库。

**实现思路**：在 `degrade_node` 两个成功降级分支（concept_only 单判别模型 / relation_with_context 单联结模型含两端）里，新增局部 `_revalidate(g)` 调 `validate_target_graph`，降级后覆盖 `issues`；降级前 Issue 摘要仍保留在 `warnings`（`本次拆分未通过完整性校验：…`）供排查；降级失败分支维持原行为。

**具体动作**：修改 `backend/agents/architect/nodes.py`；`tests/test_architect.py` 新增 2 条测试：① R6 子模型过多（8→降为 3）降级后图合法 → `issues == []` 且 warnings 含 R6；② 降级后仍不合法（R2 负概念为空）→ `issues` 只保留降级后的 `negative_empty`。

**成果**：`test_architect.py` 共 14 条全过；`pytest -q` 全量 202 passed。

## G 阶段台账

| 验收项 | 结果 |
| :-- | :-- |
| 测试基线 | pytest 202 passed（阶段 F 180 → G 阶段 +22：G1 15 + G2 5 + G3 2） |
| G1 知识点清洗 | backend/core/knowledge.py::extract_knowledge，接 orchestrator 与 unified_chat 两条 SSE 分支；「我想学求导法则」→「求导法则」（b260cc2） |
| G2 concept_only 一致性 | architect/nodes.py::normalize_concept_only_graph（校验前纠偏）+ prompts.py 第 4 条硬约束（2ce51bf） |
| G3 降级后重检 | degrade_node 两个降级分支重跑 validate_target_graph 并覆盖 issues（本次提交） |
| Git 提交 | G1 b260cc2、G2 2ce51bf、G3 本次提交 |

#d 阶段 G 已知缺口（不粉饰）

1. **知识点清洗是前缀规则表**：覆盖常见口语（我想学/帮我学/怎么学…），非常规表达（如「能不能教教我求导法则」）可能清洗不彻底，后续可改 LLM 抽取或双向规则。
2. **concept_only 规范化会丢 relation 内容**：若 LLM 把其实是多规则依赖的知识（如求导法则）错判 concept_only，规范化会删掉 relation 子模型而丢失信息；根因在 knowledge_class 判定（auto 交 LLM）质量，prompt 已引导但尚无法保证。
3. **降级前 warnings 未落库**：warnings 只存在于本轮返回体，`pipeline_store` 只存 `architect_issues`（已是降级后的校验结果）。
4. **真实模型复测未自动化**：用 fake LLM 覆盖了「concept_only + deps/entry-exit」「降级后重检」场景；对真实 DeepSeek 重跑「我想学求导法则」得到 `fully_valid=true` 需手动验证。

#e 阶段 G 复跑命令

```
python -m pytest -q                                   # 202 passed
# 真实链路复核（需 docker ld_postgres + .env.local）：启动后端后注册/登录，POST /api/v1/chat/stream
#   {"session_id":"g1","message":"我想学求导法则"}
#   预期 result.knowledge="求导法则"；不再出现 concept_only_has_deps / entry_exit_mismatch 导致的降级
```

---

# 阶段 H：按《学习观》第 34 章审核意见重构（6 项调整 + 前端 7 功能 + 交互重设计）

#d 阶段总述

**观点**：审核意见以第 6 部分 PDF 第 13–27 页（第 34 章原文）为口径，指出 6 处需要严格贴合书本的调整：① 靶图三个表述主体是学习者（Architect 产物应为初稿脚手架，前端需分系统初稿/学习者表述两层）；② 循环单位是子模型而非知识点，复诊后回到评估学况；③ 知识结构库跨会话持久化；④ 知识/信息前置判别；⑤ 验证材料在「制定材料」阶段前置设计与 Examiner 打通；⑥ 渐构段落作为前端一等公民 + 靶图双视图。同时按医生看诊隐喻重设计前端主线（单一主线、靶图中央画布、流式增量、循环时间线、断点续学）。

**理由**：第 34 章明确「渐构理论是一种学习诊断学」；三个表述由学习者自己总结、只作提示；评估学况依赖历史知识结构；验证材料应在制定材料环节针对性设计；官方文字载体为 #d/#e/#t/#v/#c 渐构段落。

**落点**：以下按节点复述，收尾给 H 阶段台账与已知缺口。

## 节点 H1 · 知识 vs 信息前置判别（路由层）

**节点目标**：拿到任务先判断内容属于「知识」还是「信息」（第 34 章：学习针对知识、记忆针对信息；信息走记忆流程，不适用渐构靶图全链路）。

**实现思路**：在统一入口 LLM 意图路由 prompt 前置知识/信息判别，新增 `info` label（`_LABEL_TO_MODE["info"]="guidance"`、`_LABEL_DISPLAY["info"]="信息（记忆流程）"`）；命中 `info` 时走现有 guidance 分支，返回引导文案（记忆对象是信息、学习对象是知识，建议走记忆流程），不调用后续 Agent。保留路由降级（异常/非法 label → full_pipeline）。

**具体动作**：修改 `backend/api/v1/unified_chat.py`（路由 prompt、label 映射、展示名、`_GUIDANCE["info"]`）；新增 `tests/test_h1_knowledge_info.py` 4 条（prompt 含知识/信息与 info 选项、info label 可路由、映射/展示名、引导文案）；同步 `tests/test_unified_chat_route.py::test_label_to_mode_mapping` 期望表。

**成果**：路由层新增知识/信息前置判别；测试 24 条通过（h1 + route + stream）。

## 节点 H2 · 验证材料在制定材料阶段前置设计并与 Examiner 打通

**节点目标**：按第 34 章「验证材料是在制定材料环节中根据学习者的学习状态有针对性地设计的」，让 MaterialSmith 的 `verify` 材料就携带验证要素，Examiner 优先承接它们而不是在验证阶段另起一套题。

**实现思路**：MaterialSmith `MaterialOutput` 新增 `expected_answer / reasoning / kind`（默认 learn，仅 verify 材料落盘 `kind` 与验证要素，模板兜底同步补齐）；prompt 第 7 条要求 verify 在制定材料阶段设计未见情境题并给出答案要点/推测过程/kind。Examiner `generate_node` 先取 `materials` 中 `type=verify` 的材料按子模型建题（`source=material_smith`，不调 LLM）；仅为缺失 verify 材料的子模型调 LLM 补题，漏项模板题补齐；prompt 同步告知优先承接 verify 材料。

**具体动作**：修改 `backend/agents/material_smith/{nodes,prompts}.py`、`backend/rules/material.py`、`backend/agents/examiner/{nodes,prompts}.py`；新增 `tests/test_h2_verify_materials.py` 4 条（verify 字段保留、模板兜底字段、全子模型有 verify 时零 LLM 调用、部分缺失时只补缺失子模型）。

**成果**：`h2 + material_smith + examiner + rules` 共 26 passed；验证材料与 Examiner 打通。

## 节点 H3 · 知识结构库（跨会话持久层 + mastery 写回 + 两层表述）

**节点目标**：按第 34 章「AI 最大优势是能每时每刻记录和更新你的知识结构」，建立跨会话的 learner_knowledge 持久层：以「知识 → 子模型」记录 mastery、系统初稿/学习者表述两层、验证历史；评估学况不再只依赖当次对话画像。

**实现思路**：新增表 learner_knowledge（tenant/user/knowledge/submodel 唯一，mastery_level + mastery_evidence + formulations{system_draft,learner} + source_graph + history）与 learning_sessions（断点续学）；_system_draft 从 Architect 子模型派生系统初稿三表述（只是脚手架），save_learner_formulation 单独写 ormulations.learner 且冲突更新时用 jsonb_set 保留学习者表述；
ecord_verification_mastery 只为已判分（score 非空）的子模型写回 mastery，未验证不动（不把未验证当学会）；全链路 /pipeline/run 与统一对话 _stream_pipeline 落库后顺手同步知识结构（用 savepoint 包裹，失败不阻断主流程）。

**具体动作**：新建 ackend/db/learning_store.py；ackend/db/migrations.py、scripts/init_db.sql 加两张表与索引/触发器；ackend/api/v1/learning.py 新增 GET /knowledge-structure、POST /knowledge-structure/sync、PUT /knowledge-structure/formulation，/verify 判分后写回 mastery；ackend/api/v1/pipeline.py、ackend/api/v1/unified_chat.py 接入同步；新增 	ests/test_h3_knowledge_structure.py 16 条（初稿生成/关联模型、逐子模型 upsert 保留学习者表述、非法用户忽略、未判分跳过、分数截断、表述分层保存、档案分组、API 读/同步/表述/422/verify 写回）。

**成果**：pytest tests/test_h3_knowledge_structure.py tests/test_api.py -q 19 passed；全链路与统一对话产物自动进入学习者知识结构库。

## 节点 H4 · 五步循环服务端编排（以子模型为单位 + 断点续学）

**节点目标**：按第 34 章「五步循环以模型为单位、第二次起从评估学况开始」，把循环编排放到服务端状态机里：复诊（rematerialize）后回到「评估学况」诊断步而非描述知识第一屏；只有涉及知识拆分（Replanner 判 rebuild_graph）才回到「描述知识」；学习会话落库支持断点续学（子模型 + Coach 阶段游标 + 轮次 + failure_history）。

**实现思路**：新增纯逻辑状态机 ackend/core/learning_loop.py（
ew_session_state / 
ormalize_state / execute_step / current_coach_stage），阶段序列 describe → evaluate → materials → inherit → verify → replan → done，Agent 函数全部可注入便于测试；inherit 阶段首次调 Coach 生成阶段化计划，dvance=True 按游标推进一个 Coach 阶段（current_submodel_id/phase 标注当前子模型）直到 erify；verify 不带答案只出题（pending 期间复用已有题不重复调 LLM），带答案判分后进 
eplan；replan 把 dominant_failure 追加进 ailure_history、把每轮 验证报告→失败类型→改方 追加进 	imeline，并按 action/next_step 决定回 evaluate / describe / verify / done。ackend/api/v1/learning.py 新增 POST /sessions/start（已有会话直接恢复 resumed=true，新会话有 graph 从 evaluate 开始、否则从 describe 开始；graph 写入知识结构库）、GET /sessions、GET /sessions/{id}、POST /sessions/{id}/step（执行一步并落库；describe 同步知识结构、verify_graded 写回 mastery 并带轮次）；恢复会话时 current_submodel_id 可从当前 Coach 阶段卡片推导。

**具体动作**：新建 ackend/core/learning_loop.py；修改 ackend/api/v1/learning.py；新增 	ests/test_h4_learning_loop.py 27 条（状态构造/清洗/起始阶段、describe 成功与失败、evaluate 传画像与验证反馈、materials 双 Agent、inherit 按游标推进与空计划、verify 出题→pending 复用→判分、replan 三种回环与回到评估学况、缺图回退描述知识、done 幂等、会话 start 清洗/恢复/同步、GET 404 与恢复、step 落库与同步/写 mastery、列表、空白 knowledge 422）。

**成果**：pytest tests/test_h4_learning_loop.py -q 27 passed；全量 pytest -q 253 passed。

## 节点 H5 · 前端 7 功能与医生看诊式交互重设计（含教师调试视图 SSE）

**节点目标**：按审核意见「前端 7 功能」与「医生看诊隐喻」重设计：① 统一对话入口（已有，补 Markdown 渲染）；② 靶图工作台（双视图 + 学习者三表述编辑 + mastery 标记，新增核心）；③ 按子模型推进的学习会话（改造）；④ 材料按模型分组浏览、渐构段落色标；⑤ 验证-复诊环（答题 + 泛化报告 + failure_history/timeline 跨轮累积）；⑥ 知识结构档案页（新增）；⑦ PipelineView 降级为教师/调试视图，补取消与进度流。交互原则：单一主线（登录后默认「我的诊断」，调试入口收进「教师 / 调试」）、状态驱动标注在靶图上、Coach 逐段推进、循环时间线、断点续学。

**实现思路**：新增 `utils/jianggou.ts` 渐构段落解析器（`#d` 蓝上层规述 / `#e` 红下层例述 / `#t` 黄迁移 / `#v` 紫验证 / `#c` 灰自定义（后接两个汉字交代类型）），含材料类型映射、材料→段落、靶图（系统初稿/学习者表述）→段落；`utils/markdown.ts` 轻量转义后行内 Markdown；`components/JianggouParagraph.vue` / `JianggouList.vue` 色标呈现。新增 `/graph` 靶图工作台（选择知识点或重算初稿、图形/段落双视图、系统初稿 vs 学习者表述分层编辑保存、mastery 进度、当前循环状态与复诊建议标注）、`/knowledge` 知识结构档案（mastery、两层表述、验证历史时间线）。学习会话改为服务端状态机驱动（会话列表断点续学、阶段条、按当前步执行、Coach 当前阶段逐段推进 + 已完成阶段折叠、验证出题/作答/报告、材料按子模型分组以渐构段落呈现、循环时间线）；`DashboardView` 改为「我的诊断」单一主线（当前会话 + 开始诊断 + 知识结构/靶图入口）；侧栏菜单分组「教师 / 调试」。教师端全链路调试新增后端 `POST /api/v1/pipeline/stream`（与 `/run` 同链路 SSE：progress → result → done，断开/取消静默停止，落库并同步知识结构），前端 `streamPipeline` + AbortController 取消；AI 助手回复改为轻量 Markdown 渲染（修复加粗不渲染），并补 favicon 去除 404。

**具体动作**：新增 `frontend/src/utils/{jianggou,markdown}.ts`、`components/{JianggouParagraph,JianggouList}.vue`、`views/graph/TargetGraphWorkbench.vue`、`views/knowledge/KnowledgeStructureView.vue`、`views/learning/LearningSessionView.vue`、`views/pipeline/PipelineDebugView.vue`；修改 `views/DashboardView.vue`、`views/chat/UnifiedChatView.vue`、`components/layout/AppLayout.vue`、`router/index.ts`、`api/{learning,pipeline}.ts`、`index.html`；后端修改 `backend/api/v1/pipeline.py`（`/stream`）与 `backend/api/v1/learning.py`（知识结构档案返回 source_graph，`_session_payload` 从当前 Coach 阶段推导子模型）；新增 `tests/test_h5_pipeline_stream.py` 3 条（进度→结果→完成与落库同步、异常出 error 事件、空 knowledge 422）。注：旧 `views/learning/LearningView.vue`、`views/pipeline/PipelineView.vue` 在编辑时 IDE 工作区保存返回错误，按约束未强行覆盖；路由已指向新视图，旧文件待 IDE 恢复后清理。

**成果**：`npm run build` 成功（新视图与工具全部打包）；`pytest tests/test_h5_pipeline_stream.py -q` 3 passed；全量 `pytest -q` 256 passed。

#d 阶段 H 台账（按审核 6 项调整 + 前端 7 功能 + 交互重设计）

| 审核项 | 落点节点 | 状态 | 关键产物 |
| :-- | :-- | :-- | :-- |
| ④ 知识 vs 信息前置判断 | H1 | 完成 | 路由 prompt + `info` label → 记忆流程引导 |
| ⑤ 验证材料产生时机错位 | H2 | 完成 | MaterialSmith verify 携带验证要素；Examiner 优先承接 |
| ③ 知识结构库缺失 | H3 | 完成 | `learner_knowledge` 持久层 + mastery 写回 + 两层表述 + 档案接口 |
| ② 循环单位是模型 | H4 | 完成 | `learning_loop.py` 状态机 + 会话接口；复诊回评估学况；断点续学 |
| ① 靶图三表述主体 | H5 | 完成 | 靶图工作台：系统初稿/学习者表述分层编辑 + mastery 标记 |
| ⑥ 渐构段落未落地 | H5 | 完成 | 渐构段落解析器 + 色标组件 + 靶图双视图 + 材料分组色标 |
| 前端 7 功能 + 交互重设计 | H5 | 完成 | 我的诊断单一主线 / 靶图工作台 / 学习会话 / 知识结构 / 教师调试视图 |
| 设计方案同步 | H6 | 完成 | 根 `AI学诊助手设计方案.md` 更新 H 整改落点与已知边界 |

#e 复跑命令

```powershell
& "C:\ProgramData\Anaconda3\envs\edu_agent\python.exe" -m pytest -q
cd frontend; npm run build
# 联调（需先起后端 :8000 与前端 :3000）
& "C:\ProgramData\Anaconda3\envs\edu_agent\python.exe" scripts\verify_frontend.py
```

#f H 阶段已知缺口

1. ~~旧 `frontend/src/views/learning/LearningView.vue`、`frontend/src/views/pipeline/PipelineView.vue` 因编辑期 IDE 保存错误未删除（路由已切到新视图，不影响构建）；待 IDE 状态恢复后可删除。~~ ✅ **已闭环（第 1 步）**：两个旧视图已删除，路由收敛为 登录/我的诊断/统一对话/学习会话/知识档案（+ 调试视图受 `teacher|admin` 守卫）。
2. 学习会话按步调用单阶段 Agent（LLM 实时耗时），未做后台任务队列与失败重试；Coach 逐段推进依赖 `advance` 调用，非推送式流。
3. 知识结构 `source_graph` 只存最近一次靶图，无版本历史；学习者表述更新不会自动触发旧靶图失效或重新拆解。
4. 知识/信息判别依赖 LLM 路由 label；规则层未做硬判；Markdown 由 markdown-it + highlight.js 渲染（聊天流/事件流统一经 JianggouParagraph）。
5. ~~前端仍无 `vue-tsc` 模板类型门禁与 Playwright E2E；真实 DeepSeek 端到端需人工复核。~~ ✅ **已闭环（第 7 步）**：`npm run build` 已接入 `vue-tsc --noEmit`；Playwright 三条 E2E 全绿（`npm run test:e2e` 3 passed）；E2E 中 LLM 重接口用 route 拦截返回确定性响应，真实 DeepSeek 端到端仍保留 `scripts/verify_frontend.py` 与人工复核。

## 步骤 1–7 整改台账（前端收敛与工程收尾）

| 步骤 | 内容 | 验收结果 |
| :-- | :-- | :-- |
| 0 自查基线 | 输出 `docs/页面接口对照表.md`：路由/按钮/数据源清单，标出 LearningView 与 LearningSessionView 消费 API 与旧接口 | 对照表存在 |
| 1 收敛入口 | 删除 `LearningView.vue`/`PipelineView.vue`；路由仅剩 登录/我的诊断/统一对话/学习会话/知识档案（+ 调试视图 `role ∈ {teacher, admin}` 守卫）；`DashboardView` 单一入口「我的诊断」（有进行中会话列 GET /sessions，无会话显示新建引导） | `npm run build` 通过 |
| 2 靶图画布 | `TargetGraphCanvas.vue` 可嵌入组件（props: graph/session/materials，emit saved/select）：上层=概念+映射规律、下层=常量+具体推测、横向扩展 mediators 链；常驻 LearningSessionView 右侧；系统初稿（灰底只读）与学习者表述（可编辑）分层，PUT formulation 就地更新；mastery 角标；阶段横幅来自 session state | 浏览器验证通过 |
| 3 会话流式增量 | LearningSessionView 改为 step 事件逐条插入事件流（不做批量缓冲）；verify 答题提交后 replan 失败类型用原书词（记言待学/下层丢失/上层丢失/下上错配/判联错配/编码繁重）；rematerialize/rebuild_graph 转场可见时间线标注「回到评估学况/描述知识」 | 浏览器验证通过 |
| 4 渐构段落渲染 | `JianggouParagraph.vue` 按 `#d` 蓝 / `#e` 红 / `#t` 黄 / `#v` 紫 / `#c` 灰上色，段落名作折叠标题、长例默认折叠；同一组件用于 UnifiedChatView 聊天流与材料浏览；表 34-2 偶数示例两端渲染一致 | 浏览器验证通过，`npm run build` 通过 |
| 5 断点续学闭环 | KnowledgeStructureView 每条知识「继续学习」：有未完成 session → GET /sessions/{id} 恢复游标跳转，否则 POST /sessions/start；`stores/learning.ts` 在 step 成功后增量写回 failure_history 并随 step 请求携带（后端 `SessionStepRequest.failure_history` 增量并入会话状态） | 浏览器验证通过 |
| 6 H1 判别 + 术语核对 | UnifiedChatView 对路由 `label=info` 渲染「这是信息，走记忆流程」引导卡片，不渲染靶图/计划/结果；失败类型与材料类型展示统一原书词 | 输入「背单词列表」浏览器验证通过 |
| 7 工程收尾 | `vite.config.ts` manualChunks 拆分 vendor：主入口 `index` 5.82 kB（gzip 2.48 kB），`vendor-element-plus` gzip 256.46 kB，主包远低于 700 KB gzip；`build` 接入 `vue-tsc --noEmit`；Playwright 三条 E2E 全绿 | `npm run build` 通过；`npm run test:e2e` 3 passed |

### CI 命令（本地 / CI）

```powershell
# 1) 后端全量单测
& "C:\ProgramData\Anaconda3\envs\edu_agent\python.exe" -m pytest -q

# 2) 前端类型门禁 + 生产构建（build 已包含 vue-tsc --noEmit）
cd frontend
npm ci
npm run build

# 3) Playwright E2E（三条链路）
#    自动复用/启动 :3000 dev server；LLM 重接口由测试内 page.route 返回与后端同形的确定性响应，
#    登录与页面交互真实走前端。本机使用系统 Chrome（channel=chrome），若机器无 Chrome 可先执行下一条：
npx playwright install chrome
npm run test:e2e
```

> E2E 覆盖：① 登录 → 新建会话 → 五步循环（describe/evaluate/materials/inherit/verify）→ replan 回环回到 evaluate；② 登录 → 统一对话 SSE → info「这是信息，走记忆流程」引导卡片（不渲染靶图）；③ 知识档案（mastery 与最近验证结果一致）→ 断点续学恢复同一子模型 + 同一 Coach 阶段，并校验 localStorage 中 active session 与 failure_history。真实 DeepSeek 端到端仍可用 `scripts/verify_frontend.py` 与浏览器人工复核。

### 已闭环的遗留缺口（第 1–7 步同步更新）

- **旧页面/旧接口并存**（H 缺口 #1）：旧 `LearningView.vue`、`PipelineView.vue` 已在第 1 步删除，`/learning` 指向 `LearningSessionView.vue`、`/pipeline` 指向 `PipelineDebugView.vue` 并加 `role ∈ {teacher, admin}` 守卫；`/graph` 独立页取消，靶图改为 `TargetGraphCanvas` 嵌入学习会话右侧。
- **构建 chunk 过大**（F 缺口 #5）：第 7 步 `manualChunks` 拆分 vendor，主入口 `index` 5.82 kB（gzip 2.48 kB）、`vendor-element-plus` gzip 256.46 kB，远低于 700 KB gzip 目标。
- **无模板类型门禁 / 无浏览器 E2E**（F 缺口 #2、H 缺口 #5）：第 7 步 `build` 接入 `vue-tsc --noEmit`，新增 `frontend/e2e/flows.spec.ts` 三条 Playwright E2E（3 passed）。
- **断点续学与 failure_history 仅服务端**（第 5 步）：新增 `stores/learning.ts` 本地持久化并在 step 成功后增量回写、随 step 请求携带（后端 `SessionStepRequest.failure_history` 一并增量并入）。
- **前端路由最终态**：`/login`、`/dashboard`（学诊工作台：恢复横幅 + 三卡）、`/chat`（AI 诊学助手：info 走记忆流程引导卡片，全链路结果卡可「开始学习」）、`/learning`（知识渐构：顶栏 + 左主区单操作卡 + 右栏三 Tab）、`/knowledge`（知识档案，继续学习恢复断点）、`/pipeline`（调试视图，仅 teacher/admin）。
- **仍保持开放的边界**：E2E 不调真实 LLM（重接口由 `page.route` 拦截）；真实 DeepSeek 端到端仍需 `scripts/verify_frontend.py` 与人工复核；Element Plus 仍全量引入（仅 chunk 拆分）；Markdown 已接入 markdown-it + highlight.js（聊天流/事件流统一走 JianggouParagraph）。

# 阶段 I：前端 IA 重构与命名统一

> 本阶段按第 0 步确认的新 IA 完成命名收敛、学诊工作台三卡、知识渐构三区布局与「AI 诊学助手 → 知识渐构」通路；下方总览为最终态，节点 I1–I5 保留每步产物与当时验收记录。当前基线：pytest **258 passed**、`npm run build` 通过、Playwright E2E **4 passed**。

## 阶段 I 总览：最终路由表与命名/布局决策

### 最终路由表

| 路径 | 页名（菜单/页头/title 主体） | 视图 | 守卫 | 职责一句话 | 布局分区 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| `/login` | 登录 | `LoginView.vue` | 否 | 登录认证并按角色落地 | 居中登录卡 |
| `/dashboard` | 学诊工作台 | `DashboardView.vue` | 仅登录 | 登录落地调度台：当前进度恢复 + 三选一 | 顶部恢复横幅 + 三张功能卡（AI 诊学助手 / 继续学习 / 知识档案），无其他入口 |
| `/chat` | AI 诊学助手 | `views/chat/UnifiedChatView.vue` | 仅登录 | 「判断你要学什么、带你该去的地方」：判别/路由/产料并交接学习 | 页头 + 工具栏 + SSE 消息流 + 输入区；info 引导卡保持；全链路结果卡「开始学习」 |
| `/learning` | 知识渐构 | `views/learning/LearningSessionView.vue` | 仅登录 | 唯一学习执行场：按子模型推进五步循环 | 顶栏（子模型进度 + 六阶段指示 + 当前子模型）+ 左主区 60%（唯一操作卡）+ 右栏 40% 三 Tab（靶图画布默认 / 材料包 / 循环时间线）；无会话列表与新建表单 |
| `/knowledge` | 知识档案 | `views/knowledge/KnowledgeStructureView.vue` | 仅登录 | 跨会话 mastery / 两层表述 / 验证历史 + 续学入口 | 工具条 + 知识卡列表（继续学习恢复或新建） |
| `/pipeline` | 调试视图 | `views/pipeline/PipelineDebugView.vue` | `teacher/admin` | 全链路 SSE 调试与历史（教师/调试分组） | 表单/进度 + 结果详情 + 历史表 |
| `/` | — | — | — | 重定向 `/dashboard` | — |

### 命名决策（全站页面名以 `router.meta.title` 为唯一来源）

| 旧页面名 | 最终页面名 | 落地位置 |
| :-- | :-- | :-- |
| 我的诊断 | 学诊工作台 | 侧栏、面包屑、h2、document.title、E2E |
| 学习会话 | 知识渐构 | 同上；全站禁止把「学习会话」当页面名（仅后端技术标识 `learning_sessions`/接口路径保留） |
| 知识结构档案 | 知识档案 | 同上 |
| 统一对话 | AI 诊学助手 | 同上；定位副标题「判断你要学什么、带你该去的地方」 |
| 全链路调试 | 调试视图 | 侧栏「教师 / 调试」分组、h2、title |
| — | document.title | `{页名} · 学诊 LearningDiagnoser`（`router.afterEach`） |
| — | 面包屑 | `学诊 LearningDiagnoser / {当前页名}`（`AppLayout.vue`） |

### 布局与交互决策

- **学诊工作台**：仅保留恢复横幅 + 三卡：AI 诊学助手（开新对话 → `/chat`）、继续学习（`GET /sessions` 未完成列表，一键 `GET /sessions/{id}` 恢复并写回 store）、知识档案（→ `/knowledge`）；移除新建表单及其他入口。
- **知识渐构三区（60/40）**：一次只突出一个主任务。顶栏 `LearningTopBar`（子模型进度 `sm1→sm2…` + 五循环 `describe→evaluate→materials→inherit→verify→replan` + 当前子模型/Coach 阶段）；左主区 `StepActionCard` 只渲染当前步骤唯一操作卡（inherit 为当前 Coach 阶段之一；verify 出题作答；replan 失败类型原书词 + 改方动作；已完成 Coach 阶段折叠为卡内时间线）；右栏 `RightTabsPanel` 三 Tab 默认靶图画布，材料包按子模型分组 + 渐构段落色标，循环时间线含逐事件流，后两个 Tab `lazy` 不同时展开；无 session 仅显示引导主卡。
- **AI 诊学助手 → 知识渐构**：`label=info` 引导卡片保持现状；全链路结果卡「开始学习」仅 `fully_valid=true && target_graph_id` 时高亮可点，点击 `POST /sessions/start { knowledge, target_graph_id }`（后端复用 `target_graphs` + 最新 `material_sets`）→ 写回本地 store → `/learning?session=...`。
- **组件拆分**：`LearningSessionView.vue` 255 行；`components/learning/*` 与 `utils/learningEvents.ts` 均 ≤300 行（明细见节点 I3）。
- **Markdown 渲染管线**：`utils/markdown.ts` 改用 markdown-it（`html:false`、`linkify`、`breaks`）+ highlight.js 常用语言高亮；聊天流与事件流统一经 `JianggouParagraph` 渲染（渐构段落 `parseJianggou`；普通内容 `plainParagraph`/`plainParagraphs`）。

### E2E 断言（`frontend/e2e/flows.spec.ts`，4 条）

- **链路1**：登录 → 工作台恢复 → 五步循环 → 复诊回环；断言工作台仅横幅 + 三卡（无输入框）；知识渐构三区存在、左主区仅 1 张 `.el-card/.step-card`、右栏三 Tab 名称集合与默认仅 1 个可见 pane、主区/整页无「学习会话」「我的诊断」旧页面名；切「循环时间线」查逐事件流后切回「靶图画布」验证阶段状态。
- **链路2**：AI 诊学助手 SSE → info 引导卡片保持（无计划/靶图/结果/重复 alert）。
- **链路3**：知识档案 → 断点续学恢复同一子模型 + 同一 Coach 阶段；断言侧栏命名集合精确为 学诊工作台/知识渐构/知识档案/AI 诊学助手、面包屑与 `document.title`、工作台三卡、知识渐构三区与顶栏 6 阶段 + 当前子模型，切时间线验证恢复事件流与 `failure_history` 持久化。
- **链路4**：AI 诊学助手全链路结果 → 开始学习 → 知识渐构；`fully_valid=false` 按钮可见禁用；`fully_valid=true` 两击内进入并校验请求体 `target_graph_id` / `knowledge`。
- **命名断言口径**：步 5 原文「无『知识渐构』文案」已确认为笔误，以步 1 为准——断言页名包含「知识渐构」，且全站不把「学习会话」作为页面名。

## 节点 I1 · 命名收敛（步 1）

**节点目标**：按第 0 步已确认的新 IA 统一命名：`/chat` 保留「AI 诊学助手」并收敛定位为「判断你要学什么、带你该去的地方」；`/learning` 页名恢复「知识渐构」；全站不再把「学习会话」作为页面名；侧栏、页头、面包屑、`document.title` 与 E2E 断言同步改名。

**实现思路**：路由 `meta.title` 作为全站页名的唯一来源——侧栏菜单、顶部面包屑、`document.title`（`router.afterEach` 统一设为 `{页名} · 学诊 LearningDiagnoser`）与各页 `h2` 均对齐该名称；技术标识（后端表 `learning_sessions`、路由 `/learning`、API 路径）不变。

**具体动作**：修改 `frontend/src/router/index.ts`（meta.title：登录/学诊工作台/AI 诊学助手/知识渐构/知识档案/调试视图 + afterEach title）、`components/layout/AppLayout.vue`（侧栏菜单名 + 面包屑 `学诊 LearningDiagnoser / {当前页名}`）、`views/DashboardView.vue`、`views/chat/UnifiedChatView.vue`（页头「AI 诊学助手」+ 定位副标题）、`views/learning/LearningSessionView.vue`、`views/knowledge/KnowledgeStructureView.vue`、`views/pipeline/PipelineDebugView.vue`、`frontend/e2e/flows.spec.ts`（选择器/文案/title/侧栏命名集合断言）。

**文案表（每处命名的原文）**：

| 位置 | 命名原文 | 说明（原值） |
| :-- | :-- | :-- |
| 侧栏 `/dashboard` | 学诊工作台 | 原「我的诊断」 |
| 侧栏 `/learning` | 知识渐构 | 原「学习会话」 |
| 侧栏 `/knowledge` | 知识档案 | 原「知识结构档案」 |
| 侧栏 `/chat` | AI 诊学助手 | 原「统一对话」 |
| 侧栏「教师 / 调试」分组 | 调试视图 | 仅 `role ∈ {teacher, admin}` 可见 |
| 页头 `/dashboard` | 学诊工作台 | `DashboardView.vue` h2（“开始学习”按钮；进行中的知识渐构） |
| 页头 `/chat` | AI 诊学助手｜判断你要学什么、带你该去的地方 | `UnifiedChatView.vue` h2 + 定位副标题 |
| 页头 `/learning` | 知识渐构 | `LearningSessionView.vue` h2；辅助文案「进行中的知识渐构（断点续学）」「开始新的知识渐构」「开始知识渐构」 |
| 页头 `/knowledge` | 知识档案 | `KnowledgeStructureView.vue` h2（原「知识结构档案」） |
| 页头 `/pipeline` | 调试视图 | `PipelineDebugView.vue` h2 + 标签「教师 / 调试」；返回按钮「回到学诊工作台」 |
| 面包屑 | 学诊 LearningDiagnoser / {当前页名} | `AppLayout.vue` 顶栏（如 `学诊 LearningDiagnoser / 学诊工作台`） |
| document.title | `{页名} · 学诊 LearningDiagnoser` | `router.afterEach`；登录/学诊工作台/AI 诊学助手/知识渐构/知识档案/调试视图 |
| E2E 断言 | heading：学诊工作台、AI 诊学助手、知识渐构、知识档案；menuitem：AI 诊学助手、知识档案；title 断言；侧栏命名集合含四页名且不含「学习会话」 | `frontend/e2e/flows.spec.ts` |
| 禁用词 | 「学习会话」（禁止作为页面名） | 后端表名 `learning_sessions` 与历史阶段记录除外；`frontend/src` 已无该词页面名用法 |

**验收**：`frontend/src` 全局搜索无「学习会话 / 我的诊断 / 统一对话 / 知识结构档案 / 靶图工作台 / AI 学诊助手」页面名；`npm run build` 通过；`npx playwright test` → 3 passed（含 title、侧栏命名集合、面包屑与页头断言）。

**成果**：命名收敛完成，路由/侧栏/页头/面包屑/document.title/E2E 命名一致；下一步进入第 2 步「学诊工作台三卡」。

## 节点 I2 · 学诊工作台三卡（步 2）

**节点目标**：`/dashboard` 改为登录落地「学诊工作台」：顶部保留当前进行中会话恢复横幅；下方仅保留三张功能卡——AI 诊学助手（开新对话）/ 继续学习（GET /sessions 未完成会话列表，一键恢复）/ 知识档案；移除原「开始诊断」表单等其它入口。

**实现思路**：`DashboardView.vue` 重写为 `resume-banner` + `.cards` 三列 `el-card.dash-card`；当前会话优先取 `stores/learning.activeSessionId` 命中的未完成会话，否则取最近更新的未完成会话；「继续学习」卡直接渲染 `GET /sessions` 过滤 `stage !== 'done'` 列表，单项点击调用 `GET /sessions/{id}` 恢复游标、写回 `stores/learning` 的 activeSession/failureHistory 后跳 `/learning?session=...`；AI 诊学助手卡 `router.push('/chat')` 开新对话；知识档案卡跳 `/knowledge`。无未完成会话时横幅与继续学习卡仅展示空态提示，不提供额外入口。

**具体动作**：重写 `frontend/src/views/DashboardView.vue`；更新 `frontend/e2e/flows.spec.ts`：登录后断言 `.resume-banner` 1 个、`.dash-card` 3 张、`.dashboard input` 0 个、按钮「开新对话」「查看知识档案」存在；链路1改为从工作台「继续学习」卡一键恢复 s-e2e-1 后走五步循环；链路2/3 改用工作台卡片「开新对话」「查看知识档案」进入。

**验收**：`npm run build` 通过；`npx playwright test` → 3 passed（登录落地页只有恢复横幅 + 三张卡，无其他入口/表单；继续学习一键恢复到原 session）。

**成果**：学诊工作台三卡落地，登录落地页入口收敛完成；下一步进入第 3 步「知识渐构三区布局重构」。

## 节点 I3 · 知识渐构三区布局重构（步 3）

**节点目标**：`/learning` 移除会话列表与新建表单，只保留三区布局；任一时刻左主区只有一个操作卡片；顶栏回答靶图三问；右栏三 Tab 默认靶图画布；单组件文件 ≤300 行。

**实现思路**：
- **顶栏（`LearningTopBar.vue`）**：`学什么 · 子模型进度（sm1 → sm2 → …）`（来自 `session.graph.submodels`，当前/已完成着色）+ `现在在哪一步 · 五步循环 → 复诊`（describe→evaluate→materials→inherit→verify→replan，当前/已完成着色）+ `当前子模型`（含 Coach 阶段）+ 断点续学阶段与「材料页示例」按钮。
- **左主区 60%（`StepActionCard.vue`）**：只渲染当前步骤操作卡（describe/evaluate/materials 操作；inherit 按 Coach 当前阶段定向/示范/练习/变式/反馈之一；verify 出题作答；replan 失败类型原书词 + 改方动作；done 收尾）；继承阶段已完成 Coach 阶段折叠为 `el-collapse` 时间线，不占主区；`main-col` 只此一张 `.step-card`。
- **右栏 40%（`RightTabsPanel.vue`）**：Tab 默认「靶图画布」（`TargetGraphCanvas`）/「材料包」（`MaterialsPanel`，按子模型分组 + `JianggouList` 渐构段落色标）/「循环时间线」（`LoopTimeline` + `SessionEventStream` 逐事件增量流）；后两个 Tab 使用 `lazy`，未切换时不展开。
- **逻辑抽离**：事件映射/标签/时间线转换移至 `utils/learningEvents.ts`；`LearningSessionView.vue` 只保留会话加载、step 推进、`failure_history` 同步与三区编排；无 session 时只显示一个引导主卡（去学诊工作台 / 去 AI 诊学助手）。

**组件行数（均 ≤300 行）**：

| 文件 | 行数 | 职责 |
| :-- | --: | :-- |
| `views/learning/LearningSessionView.vue` | 255 | 三区编排 + 会话加载/step/failure_history |
| `components/learning/LearningTopBar.vue` | 200 | 顶栏：子模型进度 + 五步循环 + 当前子模型 |
| `components/learning/StepActionCard.vue` | 295 | 左主区唯一当前步骤操作卡 |
| `components/learning/RightTabsPanel.vue` | 69 | 右栏三 Tab（靶图/材料/循环时间线） |
| `components/learning/MaterialsPanel.vue` | 55 | 材料包：按子模型分组 + 渐构段落色标 |
| `components/learning/LoopTimeline.vue` | 53 | 循环时间线（每轮验证报告→失败类型→改方） |
| `components/learning/SessionEventStream.vue` | 133 | 会话事件流（逐事件增量渲染） |
| `utils/learningEvents.ts` | 207 | 步骤事件→消息流/时间线纯函数与标签 |

**具体动作**：新增 `components/learning/*` 与 `utils/learningEvents.ts`；重写 `LearningSessionView.vue`（移除 `listSessions/startSession/intake` 调用与左栏会话列表/新建表单，移除全链路 `loadSessions`）；更新 `frontend/e2e/flows.spec.ts`：链路1 断言三区结构、主区单卡、默认仅靶图画布 Tab、切换「循环时间线」查看逐事件流、末尾切回靶图画布验证状态；链路3 回归三区结构 + 无新建表单/输入框 + 顶栏 6 个循环阶段与当前子模型，并切到时间线验证恢复事件流。

**验收**：`npm run build` 通过；`npx playwright test` → 3 passed（任一时刻左主区 `.step-card` 仅 1 张；右栏可见 Tab 仅 1 个；三区结构、顶栏六阶段/当前子模型、无会话列表与新建表单均断言通过）。

**成果**：知识渐构页三区布局落地，页面组件均 ≤300 行；下一步进入第 4 步「AI 诊学助手 → 知识渐构的通路」。

## 节点 I4 · AI 诊学助手 → 知识渐构的通路（步 4）

**节点目标**：`/chat` 全链路结果卡片增加「开始学习」按钮，携带 `target_graph_id` 调 `POST /api/v1/learning/sessions/start` 建会话并进入 `/learning`；仅 `fully_valid=true` 时高亮可点；`label=info` 引导卡片保持现状。

**实现思路**：
- **后端（契约扩展）**：`SessionStartRequest` 新增可选 `target_graph_id`；`start_learning_session` 收到该字段时调用 `fetch_pipeline_artifact` 按租户从 `target_graphs` + 最新 `material_sets` 取回 knowledge/graph/materials/critic，复用全链路产物建会话（起始阶段自动从 `evaluate` 开始，并同步知识档案）；产物不存在返回 404，兼容原 `graph/materials` 显式入参。
- **前端（`UnifiedChatView.vue`）**：结果卡增加 `.result-actions`：`开始学习` 按钮仅在 `fully_valid=true && target_graph_id` 时 `type=primary` 且可点，其余为 `info` 且禁用并显示原因（缺产物 / `fully_valid=false`）；点击后 `startSession({ knowledge, target_graph_id })`，写回 `stores/learning` 的 activeSession 与 failure_history，跳 `/learning?session=...`；结果摘要补展示 `target_graph_id`。`label=info` 引导卡片（`.info-guide-card`）未改动。

**具体动作**：修改 `backend/db/learning_store.py`（新增 `fetch_pipeline_artifact`）、`backend/api/v1/learning.py`、`tests/test_h4_learning_loop.py`（新增产物启动与 404 两条用例）；修改 `frontend/src/api/learning.ts`、`frontend/src/views/chat/UnifiedChatView.vue`；`frontend/e2e/flows.spec.ts` 新增链路4：`fully_valid=false` 时按钮可见禁用不高亮，新会话 `fully_valid=true` 时发送 + 点击「开始学习」两击内进入知识渐构并校验请求体 `target_graph_id`。

**验收**：后端 `pytest -q` → **258 passed**（含新增 2 条）；`npm run build` 通过；`npx playwright test` → **4 passed**（链路2 info 引导卡片回归保持现状，链路4 完成通路与 gating）。

**成果**：对话内容到知识渐构的交接闭环；下一步进入第 5 步「文档同步与 E2E 断言」。

## 节点 I5 · 文档同步与 E2E 断言（步 5）

**节点目标**：将本轮改名与布局决策同步到 Readme 阶段 I 小节与设计方案 6.3 前端表（含最终路由表），补全 E2E 断言，保证文档与代码零漂移。

**文档同步**：
- `Readme.md`：「阶段 I」新增总览（最终路由表 7 行、命名决策映射、布局与交互决策、4 条 E2E 断言口径），并保留节点 I1–I5 每步产物与验收记录；更新「前端路由最终态」与遗留缺口口径。
- `AI学诊助手设计方案.md`：基线/技术栈行更新为 `pytest -q 258 passed`、Playwright E2E 4 条；6.2 的 `POST /api/v1/learning/sessions/start` 补充 `target_graph_id` 复用全链路产物；**6.3 前端整节重写**：最终路由表（页名/视图/功能/布局分区）、命名收敛（`meta.title` 唯一来源、面包屑、`document.title`）、工作台三卡、知识渐构三区（`LearningTopBar` / `StepActionCard` / `RightTabsPanel`）、AI 诊学助手「开始学习」通路与 `fully_valid` gating、组件行数约束与 4 条 E2E；8 节补阶段 I 验证与 CI 注释、9/10 节与附录 B 同步口径。

**E2E 断言补全（`frontend/e2e/flows.spec.ts`）**：
- 侧栏命名集合精确断言：`.el-menu .el-menu-item` 文本为 `学诊工作台 / 知识渐构 / 知识档案 / AI 诊学助手`，且菜单/工作台不含「学习会话」「我的诊断」。
- 学诊工作台：`.resume-banner` 1 个、`.dash-card` 3 张、`.dashboard input` 0 个，无其他入口。
- 知识渐构三区：顶栏 6 个循环阶段与当前子模型、左主区 `.main-col .el-card`/`.step-card` 均仅 1 张、右栏 `.right-tabs .el-tabs__item` 为 `靶图画布 / 材料包 / 循环时间线`、默认可见 tab-pane 仅 1 个、页面无「学习会话」「我的诊断」旧页面名、无新建表单输入框；时间线 Tab 懒加载后查看逐事件流。
- 链路回环与交接：五步循环 + 复诊回 evaluate、info 引导卡片保持、断点续学恢复同一子模型/Coach 阶段与 failure_history、全链路结果卡 `fully_valid` gating 与 `target_graph_id` 两击内进入知识渐构。
- 命名断言口径：步 5 原文「无『知识渐构』文案」确认为笔误，以步 1 为准（断言包含「知识渐构」页名且无「学习会话」页面名）。

**验收**：`npm run build`（含 `vue-tsc --noEmit`）通过；`npx playwright test` → **4 passed**；后端 `pytest -q` → **258 passed**；设计文档/Readme 与当前代码零漂移。

**成果**：阶段 I 步 1–5 交付闭环；下一步进入第 6 步「markdown-it 替换行内 Markdown，聊天流与事件流统一走 JianggouParagraph 渲染管线」。

## 节点 I6 · markdown-it 替换行内 Markdown，统一渲染管线（步 6）

**节点目标**：按 EduAgent 09-01 技术栈用 markdown-it（+ highlight.js）替换轻量行内 Markdown；聊天流与事件流统一走 JianggouParagraph 渲染管线。

**实现思路**：
- `frontend/src/utils/markdown.ts` 改用 `markdown-it`（`html:false` 防注入、`linkify:true`、`breaks:true`）+ `highlight.js/lib/core`（注册 bash/css/javascript/json/python/sql/typescript/xml 常用语言），提供 `renderMarkdown`（块级）与 `renderMarkdownInline`；代码块输出 `<pre class="hljs"><code>`，高亮失败回退转义纯文本。
- `JianggouParagraph.vue` 成为唯一 Markdown 渲染出口：内容经 `renderMarkdown` 输出；新增普通段落透明样式（`.jg-paragraph.plain`）与 p/列表/引用/行内代码/代码块（hljs）样式；支持长段落折叠预览。
- 聊天流 `UnifiedChatView.vue`：删除 `v-if hasJianggou` 分支与裸 `v-html`，所有消息内容统一 `<JianggouList :items="parseJianggou(m.content)" />`（渐构段落带色标，普通段落透明渲染）；用户气泡做白字兼容。
- 事件流 `SessionEventStream.vue`：事件 `lines` 经 `plainParagraphs` 逐行交由 `JianggouParagraph` 渲染（不再裸 `{{ line }}`）；失败标签与转场行保留结构化展示；`utils/jianggou.ts` 新增 `plainParagraph/plainParagraphs`。
- 依赖：`frontend/package.json` + `package-lock.json` 新增 `markdown-it`（^15.1.0）与 `highlight.js`（^11.13.0）。

**具体动作**：重写 `utils/markdown.ts`；修改 `components/JianggouParagraph.vue`、`views/chat/UnifiedChatView.vue`、`components/learning/SessionEventStream.vue`、`utils/jianggou.ts`、`frontend/e2e/flows.spec.ts`；同步 Readme 阶段 I 总览/节点与设计方案 6.3 渲染说明。

**E2E 补强**：链路2 SSE token 返回 `**这是信息**`、行内 `` `记忆流程` `` 与 ```js 代码块，断言 `.bubble .jg-content strong` / `code` / `pre.hljs` / `.hljs-keyword`；链路1 断言事件流 `.stream-box .jg-paragraph.plain` 可见，证明聊天流/事件流共用 JianggouParagraph 管线。

**验收**：`npm run build` 通过（主入口 `index` 5.96 kB / gzip 2.55 kB，`vendor` gzip 135.06 kB，`vendor-element-plus` gzip 256.46 kB）；`npm run test:e2e` → **4 passed**；后端 `pytest -q` → 258 passed。

**浏览器实测**：真实后端 + 浏览器（登录 learner）在 AI 诊学助手发送含 `**加粗内容**`、`` `行内代码` `` 与 ```python 代码块``` 的消息（路由判为信息，走「这是信息，走记忆流程」引导卡片）：用户气泡正确渲染 `strong` / 行内 `code` / `pre code`，不出现原始 Markdown 标记；「偶数示例（表 34-2）」的渐构段落与普通段落粗体正常；进入知识渐构→右栏「循环时间线」查看会话事件流，恢复事件与复诊回环各 `lines` 均由 `JianggouParagraph` 渲染正常，控制台无错误。实测发现用户蓝底气泡代码块白字对比度偏低，已补充用户气泡代码块底色与文字色覆盖，并补齐 highlight.js 常用 token 配色（`.hljs-keyword/string/number/comment/title/built_in` 等）。

**成果**：markdown-it + highlight.js 落地，聊天流与事件流统一走 JianggouParagraph 渲染管线；阶段 I 步 1–6 完成。
