# pythonProject


## 一、项目概览

- 根目录：`I:/Inbox/LearningDiagnoser/pythonProject`
- 目录数：53
- 文件数：217
- 文件类型分布：.md 94，.py 55，.json 51，(无扩展名) 10，.txt 5，.example 1，.toml 1


## 二、目录骨架

```text
pythonProject/
├── docs/
│   # 文档：说明与设计文档
│   ├── annotation_worksheet.md
│   └── annotation_worksheet_samples.md
├── Instruction/
│   ├── M0/
│   │
│   │   ├── P0 项目上下文（每次新会话必贴）
│   │   ├── P1 · 目录迁移
│   │   ├── P2 · 地基层与契约层
│   │   ├── P3 · 统一入口与架构约束
│   │   └── P4 · 修分片缺口（让 fully_valid 能真为 True）
│   ├── M1/
│   │
│   ├── M2/
│   │
│   ├── M3/
│   │
│   └── references/
│       ├── EduAgent课件(md版)/
│       │
│       │   ├── 01-项目简介/
│       │   │
│       │   │   ├── 01-项目全景介绍.md
│       │   │   └── 02-多Agent系统核心概念.md
│       │   ├── 02-工具介绍/
│       │   │
│       │   │   ├── 01-Python异步编程速成.md
│       │   │   ├── 02-Pydantic速成.md
│       │   │   ├── 03-LangChain速成.md
│       │   │   ├── 04-LangGraph速成.md
│       │   │   ├── 05-FastAPI速成.md
│       │   │   ├── 06-PostgreSQL实操.md
│       │   │   ├── 07-用SQLAlchemy异步操作数据库.md
│       │   │   ├── 08-拓展-状态合并与Reducer(扩展).md
│       │   │   ├── 09-后台任务与异步上下文管理器(扩展).md
│       │   │   └── 10-测试FastAPI(扩展).md
│       │   ├── 03-环境搭建与工程地基/
│       │   │
│       │   │   ├── 01-环境与基础设施.md
│       │   │   ├── 02-数据库设计与建表.md
│       │   │   ├── 03-配置日志与异常体系.md
│       │   │   ├── 04-LLM-Factory.md
│       │   │   ├── 05-三层兜底与重试机制.md
│       │   │   ├── 06-认证与依赖注入.md
│       │   │   └── 07-数据库表结构说明(扩展).md
│       │   ├── 04-简历审查 Agent/
│       │   │
│       │   │   ├── 01-简历Agent全景与数据流.md
│       │   │   ├── 02-State与数据模型.md
│       │   │   ├── 03-提示词.md
│       │   │   ├── 04-PDF解析与结构化提取.md
│       │   │   ├── 05-六维度并行评审.md
│       │   │   ├── 06-问题诊断与整体评价.md
│       │   │   ├── 07-持久化与图装配.md
│       │   │   ├── 08-API接口与端到端.md
│       │   │   └── 09-拓展-简历API常见疑问.md
│       │   ├── 05- RAG 问答系统/
│       │   │
│       │   │   ├── 05-01-RAG问答系统全景.md
│       │   │   ├── 05-02-文档读取.md
│       │   │   ├── 05-03-智能分块.md
│       │   │   ├── 05-04-BGE-M3嵌入.md
│       │   │   ├── 05-05-Milvus初始化与知识库写入.md
│       │   │   ├── 05-06-Hybrid召回与WeightedRanker.md
│       │   │   ├── 05-07-重排序（Reranker）.md
│       │   │   ├── 05-08-意图分类器（Query Classifier）.md
│       │   │   ├── 05-09-记忆管理（Memory）.md
│       │   │   ├── 05-10-MCP工具.md
│       │   │   ├── 05-11-State与Prompts.md
│       │   │   ├── 05-12-节点①分类HyDE多Query.md
│       │   │   ├── 05-13-节点②检索与精排.md
│       │   │   ├── 05-14-节点③生成WebSearch存记忆.md
│       │   │   ├── 05-15-图装配graph.md
│       │   │   ├── 05-16-HTTP接口qa.md
│       │   │   └── 05-17-端到端测试.md
│       │   ├── 06-试卷批改 Agent/
│       │   │
│       │   │   ├── 06-01-试卷批改Agent全景.md
│       │   │   ├── 06-02-State与Prompts.md
│       │   │   ├── 06-03-Word文件解析.md
│       │   │   ├── 06-04-题目元数据加载.md
│       │   │   ├── 06-05-三轨并行-客观题规则引擎.md
│       │   │   ├── 06-06-三轨并行-简答题LLM评分.md
│       │   │   ├── 06-07-三轨并行-代码题评估.md
│       │   │   ├── 06-08-三轨组装与汇总.md
│       │   │   ├── 06-09-Human-in-the-Loop.md
│       │   │   ├── 06-10-合并决策与发布.md
│       │   │   ├── 06-11-图装配graph.md
│       │   │   ├── 06-12-HTTP接口exam.md
│       │   │   └── 06-13-端到端测试.md
│       │   ├── 07-模拟面试 Agent/
│       │   │
│       │   │   ├── 07-00-模拟面试Agent概览.md
│       │   │   ├── 07-01-模拟面试Agent全景.md
│       │   │   ├── 07-02-State与枚举.md
│       │   │   ├── 07-03-Prompts全解析.md
│       │   │   ├── 07-04-会话初始化与上下文加载.md
│       │   │   ├── 07-05-阶段推进与状态机控制.md
│       │   │   ├── 07-06-回答质量评估与Think工具.md
│       │   │   ├── 07-07-面试官回应生成（上）.md
│       │   │   ├── 07-08-面试官回应生成（下）.md
│       │   │   ├── 07-09-面试报告生成.md
│       │   │   ├── 07-10-结果持久化与记忆保存.md
│       │   │   ├── 07-11-图装配.md
│       │   │   ├── 07-12-HTTP接口interview.md
│       │   │   └── 07-13-端到端测试.md
│       │   ├── 08-系统集成/
│       │   │
│       │   │   ├── 08-01-系统集成全景.md
│       │   │   ├── 08-02-Orchestrator-Schema与单Agent直达.md
│       │   │   ├── 08-03-Orchestrator-多Agent串联Pipeline.md
│       │   │   ├── 08-04-统一入口-前置拦截与LLM路由.md
│       │   │   ├── 08-05-统一入口-SSE分发.md
│       │   │   ├── 08-06-路由聚合与main集成.md
│       │   │   └── 08-07-端到端测试.md
│       │   ├── 09-前端集成扩展/
│       │   │
│       │   │   ├── 09-01-前端集成全景.md
│       │   │   ├── 09-02-四大功能页面解读.md
│       │   │   └── 09-03-完整系统启动与联调验证.md
│       │   └── 10-收尾与扩展/
│       │
│       │       ├── 10-01-全景回顾与系统总览.md
│       │       ├── 10-02-多Agent能力迁移场景.md
│       │       ├── 10-03-多Agent系统面试题集.md
│       │       └── 扩展-Langfuse监控与评估完整指南.md
│       ├── 学习观拆分/
│       │
│       ├── LearningDiagnoser-v0.md
│       ├── LearningDiagnoser-v1.md
│       ├── LearningDiagnoser-v2.md
│       ├── 历史对话01-系统设计.md
│       ├── 历史对话02-Pycharm-Qoder.md
│       └── 学诊 LearningDiagnoser：基于《学习观》的多智能体学习诊断系统.md
├── runs/
│   ├── extra_memory_options/
│   │
│   │   └── graph.json
│   ├── gold_01/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_02/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_03/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_04/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_06/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_07/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_08/
│   │
│   │   └── graph.json
│   ├── gold_09/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── gold_10/
│   │
│   │   ├── critic.json
│   │   ├── graph.json
│   │   └── materials.json
│   ├── sample_01/
│   │
│   │   └── graph.json
│   ├── sample_02/
│   │
│   │   └── graph.json
│   ├── sample_03/
│   │
│   │   └── graph.json
│   ├── sample_04/
│   │
│   │   └── graph.json
│   ├── sample_05/
│   │
│   │   └── graph.json
│   ├── sample_06/
│   │
│   │   └── graph.json
│   ├── sample_07/
│   │
│   │   └── graph.json
│   ├── sample_08/
│   │
│   │   └── graph.json
│   ├── sample_09/
│   │
│   │   └── graph.json
│   └── sample_10/
│       └── graph.json
├── scripts/
│   # 脚本：部署、初始化、运维脚本
│   ├── _diag_labels.py
│   ├── _diag_sample_labels.py
│   ├── _diag_worksheet.py
│   ├── _transcribe_labels.py
│   ├── backfill_eval.py
│   ├── build_sample_runs.py
│   ├── check_labels.py
│   ├── demo_critic.py
│   ├── demo_fully_valid.py
│   ├── fill_labels.py
│   ├── make_worksheet.py
│   ├── run_architect_live.py
│   ├── run_pipeline_live.py
│   └── sample_m0.py
├── src/
│   ├── learningdiagnoser/
│   │
│   │   ├── agents/
│   │   │   # Agent 模块：智能体定义与协作
│   │   │   ├── __init__.py
│   │   │   ├── architect.py
│   │   │   ├── critic.py
│   │   │   └── material_smith.py
│   │   ├── core/
│   │   │   # 核心层：主流程、编排、公共逻辑
│   │   │   ├── __init__.py
│   │   │   ├── config.py
│   │   │   ├── env.py
│   │   │   ├── exceptions.py
│   │   │   ├── live.py
│   │   │   ├── llm.py
│   │   │   ├── logging.py
│   │   │   └── retry.py
│   │   ├── eval/
│   │   │   # 评测：基准与效果评估
│   │   │   ├── __init__.py
│   │   │   ├── backfill.py
│   │   │   ├── labels.py
│   │   │   └── metrics.py
│   │   ├── schema/
│   │   │   # 数据模型：ORM / Pydantic 结构与表定义
│   │   │   ├── __init__.py
│   │   │   ├── issue.py
│   │   │   └── material.py
│   │   ├── validators/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── material_rules.py
│   │   │   └── target_graph_rules.py
│   │   ├── __init__.py
│   │   └── cli.py
│   └── learningdiagnoser.egg-info/
│       ├── dependency_links.txt
│       ├── entry_points.txt
│       ├── PKG-INFO
│       ├── requires.txt
│       ├── SOURCES.txt
│       └── top_level.txt
├── tests/
│   # 测试：单元测试与集成测试
│   ├── fixtures/
│   │
│   │   ├── gold/
│   │   │
│   │   │   ├── gold_01_hybrid_recall.json
│   │   │   ├── gold_02_recall_vs_precision.json
│   │   │   ├── gold_03_recall_strategy.json
│   │   │   ├── gold_04_reranker.json
│   │   │   ├── gold_05_function.json
│   │   │   ├── gold_06_even_number.json
│   │   │   ├── gold_07_cephalosporin_alcohol.json
│   │   │   ├── gold_08_tcp_handshake.json
│   │   │   ├── gold_09_learning_rate.json
│   │   │   └── gold_10_routing_design.json
│   │   ├── eval_runs.json
│   │   ├── eval_runs.real.json
│   │   ├── eval_runs.template.json
│   │   ├── m0_samples.json
│   │   └── sample_runs.json
│   ├── conftest.py
│   ├── test_architect.py
│   ├── test_architecture.py
│   ├── test_backfill.py
│   ├── test_build_sample_runs.py
│   ├── test_core.py
│   ├── test_critic.py
│   ├── test_gold_drafts.py
│   ├── test_labels.py
│   ├── test_live.py
│   ├── test_material.py
│   ├── test_material_smith.py
│   ├── test_metrics.py
│   ├── test_p14_tools.py
│   ├── test_sample_m0.py
│   ├── test_secrets.py
│   └── test_target_graph.py
├── .env
├── .env.example
├── .gitignore
├── Makefile
├── pyproject.toml
└── Readme
```


### 2.1 各目录职责与内容

| 目录 | 子项数 | 内容摘要 | 职责推断 |
| --- | --- | --- | --- |
| `pythonProject（根）` | 6 | (无)×4、.example×1、.toml×1 | — |
| `Instruction/M0` | 5 | (无)×5 | — |
| `Instruction/references` | 6 | .md×6 | — |
| `Instruction/references/EduAgent课件(md版)/01-项目简介` | 2 | .md×2 | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍` | 10 | .md×10 | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基` | 7 | .md×7 | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent` | 9 | .md×9 | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统` | 17 | .md×17 | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent` | 13 | .md×13 | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent` | 14 | .md×14 | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成` | 7 | .md×7 | — |
| `Instruction/references/EduAgent课件(md版)/09-前端集成扩展` | 3 | .md×3 | — |
| `Instruction/references/EduAgent课件(md版)/10-收尾与扩展` | 4 | .md×4 | — |
| `docs` | 2 | .md×2 | 文档：说明与设计文档 |
| `runs/extra_memory_options` | 1 | .json×1 | — |
| `runs/gold_01` | 3 | .json×3 | — |
| `runs/gold_02` | 3 | .json×3 | — |
| `runs/gold_03` | 3 | .json×3 | — |
| `runs/gold_04` | 3 | .json×3 | — |
| `runs/gold_06` | 3 | .json×3 | — |
| `runs/gold_07` | 3 | .json×3 | — |
| `runs/gold_08` | 1 | .json×1 | — |
| `runs/gold_09` | 3 | .json×3 | — |
| `runs/gold_10` | 3 | .json×3 | — |
| `runs/sample_01` | 1 | .json×1 | — |
| `runs/sample_02` | 1 | .json×1 | — |
| `runs/sample_03` | 1 | .json×1 | — |
| `runs/sample_04` | 1 | .json×1 | — |
| `runs/sample_05` | 1 | .json×1 | — |
| `runs/sample_06` | 1 | .json×1 | — |
| `runs/sample_07` | 1 | .json×1 | — |
| `runs/sample_08` | 1 | .json×1 | — |
| `runs/sample_09` | 1 | .json×1 | — |
| `runs/sample_10` | 1 | .json×1 | — |
| `scripts` | 14 | .py×14 | 脚本：部署、初始化、运维脚本 |
| `src/learningdiagnoser` | 2 | .py×2 | — |
| `src/learningdiagnoser.egg-info` | 6 | .txt×5、(无)×1 | — |
| `src/learningdiagnoser/agents` | 4 | .py×4 | Agent 模块：智能体定义与协作 |
| `src/learningdiagnoser/core` | 8 | .py×8 | 核心层：主流程、编排、公共逻辑 |
| `src/learningdiagnoser/eval` | 4 | .py×4 | 评测：基准与效果评估 |
| `src/learningdiagnoser/schema` | 3 | .py×3 | 数据模型：ORM / Pydantic 结构与表定义 |
| `src/learningdiagnoser/validators` | 3 | .py×3 | — |
| `tests` | 17 | .py×17 | 测试：单元测试与集成测试 |
| `tests/fixtures` | 5 | .json×5 | — |
| `tests/fixtures/gold` | 10 | .json×10 | — |


## 三、文件清单

| 路径 | 类型 | 大小 | 行数 |
| --- | --- | --- | --- |
| `.env` | — | 0.4KB | — |
| `.env.example` | example | 0.4KB | — |
| `.gitignore` | — | 0.3KB | — |
| `Makefile` | — | 0.2KB | — |
| `Readme` | — | 135.3KB | — |
| `pyproject.toml` | toml | 0.7KB | — |
| `Instruction/M0/P0 项目上下文（每次新会话必贴）` | — | 1.6KB | — |
| `Instruction/M0/P1 · 目录迁移` | — | 1.4KB | — |
| `Instruction/M0/P2 · 地基层与契约层` | — | 1.2KB | — |
| `Instruction/M0/P3 · 统一入口与架构约束` | — | 1.0KB | — |
| `Instruction/M0/P4 · 修分片缺口（让 fully_valid 能真为 True）` | — | 0.9KB | — |
| `Instruction/references/LearningDiagnoser-v0.md` | md | 75.2KB | — |
| `Instruction/references/LearningDiagnoser-v1.md` | md | 126.6KB | — |
| `Instruction/references/LearningDiagnoser-v2.md` | md | 209.5KB | — |
| `Instruction/references/历史对话01-系统设计.md` | md | 45.0KB | — |
| `Instruction/references/历史对话02-Pycharm-Qoder.md` | md | 140.9KB | — |
| `Instruction/references/学诊 LearningDiagnoser：基于《学习观》的多智能体学习诊断系统.md` | md | 159.4KB | — |
| `Instruction/references/EduAgent课件(md版)/01-项目简介/01-项目全景介绍.md` | md | 7.9KB | — |
| `Instruction/references/EduAgent课件(md版)/01-项目简介/02-多Agent系统核心概念.md` | md | 10.2KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/01-Python异步编程速成.md` | md | 14.8KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/02-Pydantic速成.md` | md | 14.1KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/03-LangChain速成.md` | md | 14.0KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/04-LangGraph速成.md` | md | 15.4KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/05-FastAPI速成.md` | md | 14.1KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/06-PostgreSQL实操.md` | md | 21.9KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/07-用SQLAlchemy异步操作数据库.md` | md | 13.0KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/08-拓展-状态合并与Reducer(扩展).md` | md | 7.5KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/09-后台任务与异步上下文管理器(扩展).md` | md | 12.0KB | — |
| `Instruction/references/EduAgent课件(md版)/02-工具介绍/10-测试FastAPI(扩展).md` | md | 13.2KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/01-环境与基础设施.md` | md | 22.3KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/02-数据库设计与建表.md` | md | 46.4KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/03-配置日志与异常体系.md` | md | 22.4KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/04-LLM-Factory.md` | md | 16.7KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/05-三层兜底与重试机制.md` | md | 20.6KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/06-认证与依赖注入.md` | md | 21.5KB | — |
| `Instruction/references/EduAgent课件(md版)/03-环境搭建与工程地基/07-数据库表结构说明(扩展).md` | md | 16.7KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/01-简历Agent全景与数据流.md` | md | 9.1KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/02-State与数据模型.md` | md | 16.8KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/03-提示词.md` | md | 19.2KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/04-PDF解析与结构化提取.md` | md | 21.3KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/05-六维度并行评审.md` | md | 16.3KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/06-问题诊断与整体评价.md` | md | 18.1KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/07-持久化与图装配.md` | md | 28.0KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/08-API接口与端到端.md` | md | 21.4KB | — |
| `Instruction/references/EduAgent课件(md版)/04-简历审查 Agent/09-拓展-简历API常见疑问.md` | md | 16.2KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-01-RAG问答系统全景.md` | md | 12.0KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-02-文档读取.md` | md | 12.0KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-03-智能分块.md` | md | 19.5KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-04-BGE-M3嵌入.md` | md | 20.7KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-05-Milvus初始化与知识库写入.md` | md | 25.9KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-06-Hybrid召回与WeightedRanker.md` | md | 13.1KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-07-重排序（Reranker）.md` | md | 15.6KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-08-意图分类器（Query Classifier）.md` | md | 23.4KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-09-记忆管理（Memory）.md` | md | 14.8KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-10-MCP工具.md` | md | 26.8KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-11-State与Prompts.md` | md | 16.8KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-12-节点①分类HyDE多Query.md` | md | 30.6KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-13-节点②检索与精排.md` | md | 14.4KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-14-节点③生成WebSearch存记忆.md` | md | 38.1KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-15-图装配graph.md` | md | 12.6KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-16-HTTP接口qa.md` | md | 17.4KB | — |
| `Instruction/references/EduAgent课件(md版)/05- RAG 问答系统/05-17-端到端测试.md` | md | 16.1KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-01-试卷批改Agent全景.md` | md | 6.9KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-02-State与Prompts.md` | md | 13.5KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-03-Word文件解析.md` | md | 11.8KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-04-题目元数据加载.md` | md | 8.0KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-05-三轨并行-客观题规则引擎.md` | md | 6.3KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-06-三轨并行-简答题LLM评分.md` | md | 10.1KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-07-三轨并行-代码题评估.md` | md | 8.5KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-08-三轨组装与汇总.md` | md | 12.0KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-09-Human-in-the-Loop.md` | md | 8.2KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-10-合并决策与发布.md` | md | 10.8KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-11-图装配graph.md` | md | 12.6KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-12-HTTP接口exam.md` | md | 23.2KB | — |
| `Instruction/references/EduAgent课件(md版)/06-试卷批改 Agent/06-13-端到端测试.md` | md | 13.3KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-00-模拟面试Agent概览.md` | md | 19.4KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-01-模拟面试Agent全景.md` | md | 11.1KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-02-State与枚举.md` | md | 16.2KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-03-Prompts全解析.md` | md | 21.3KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-04-会话初始化与上下文加载.md` | md | 22.4KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-05-阶段推进与状态机控制.md` | md | 16.6KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-06-回答质量评估与Think工具.md` | md | 13.6KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-07-面试官回应生成（上）.md` | md | 19.6KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-08-面试官回应生成（下）.md` | md | 14.8KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-09-面试报告生成.md` | md | 13.0KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-10-结果持久化与记忆保存.md` | md | 14.3KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-11-图装配.md` | md | 12.1KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-12-HTTP接口interview.md` | md | 25.6KB | — |
| `Instruction/references/EduAgent课件(md版)/07-模拟面试 Agent/07-13-端到端测试.md` | md | 9.0KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-01-系统集成全景.md` | md | 11.1KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-02-Orchestrator-Schema与单Agent直达.md` | md | 20.2KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-03-Orchestrator-多Agent串联Pipeline.md` | md | 16.8KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-04-统一入口-前置拦截与LLM路由.md` | md | 21.7KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-05-统一入口-SSE分发.md` | md | 18.3KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-06-路由聚合与main集成.md` | md | 14.8KB | — |
| `Instruction/references/EduAgent课件(md版)/08-系统集成/08-07-端到端测试.md` | md | 12.8KB | — |
| `Instruction/references/EduAgent课件(md版)/09-前端集成扩展/09-01-前端集成全景.md` | md | 5.3KB | — |
| `Instruction/references/EduAgent课件(md版)/09-前端集成扩展/09-02-四大功能页面解读.md` | md | 5.7KB | — |
| `Instruction/references/EduAgent课件(md版)/09-前端集成扩展/09-03-完整系统启动与联调验证.md` | md | 7.1KB | — |
| `Instruction/references/EduAgent课件(md版)/10-收尾与扩展/10-01-全景回顾与系统总览.md` | md | 11.8KB | — |
| `Instruction/references/EduAgent课件(md版)/10-收尾与扩展/10-02-多Agent能力迁移场景.md` | md | 23.0KB | — |
| `Instruction/references/EduAgent课件(md版)/10-收尾与扩展/10-03-多Agent系统面试题集.md` | md | 15.8KB | — |
| `Instruction/references/EduAgent课件(md版)/10-收尾与扩展/扩展-Langfuse监控与评估完整指南.md` | md | 26.4KB | — |
| `docs/annotation_worksheet.md` | md | 8.2KB | — |
| `docs/annotation_worksheet_samples.md` | md | 14.7KB | — |
| `runs/extra_memory_options/graph.json` | json | 3.0KB | — |
| `runs/gold_01/critic.json` | json | 0.3KB | — |
| `runs/gold_01/graph.json` | json | 2.1KB | — |
| `runs/gold_01/materials.json` | json | 13.8KB | — |
| `runs/gold_02/critic.json` | json | 0.3KB | — |
| `runs/gold_02/graph.json` | json | 3.1KB | — |
| `runs/gold_02/materials.json` | json | 18.4KB | — |
| `runs/gold_03/critic.json` | json | 0.3KB | — |
| `runs/gold_03/graph.json` | json | 2.9KB | — |
| `runs/gold_03/materials.json` | json | 19.6KB | — |
| `runs/gold_04/critic.json` | json | 0.3KB | — |
| `runs/gold_04/graph.json` | json | 3.2KB | — |
| `runs/gold_04/materials.json` | json | 19.6KB | — |
| `runs/gold_06/critic.json` | json | 0.8KB | — |
| `runs/gold_06/graph.json` | json | 2.9KB | — |
| `runs/gold_06/materials.json` | json | 16.5KB | — |
| `runs/gold_07/critic.json` | json | 0.3KB | — |
| `runs/gold_07/graph.json` | json | 3.3KB | — |
| `runs/gold_07/materials.json` | json | 17.8KB | — |
| `runs/gold_08/graph.json` | json | 3.1KB | — |
| `runs/gold_09/critic.json` | json | 0.3KB | — |
| `runs/gold_09/graph.json` | json | 3.1KB | — |
| `runs/gold_09/materials.json` | json | 18.8KB | — |
| `runs/gold_10/critic.json` | json | 0.3KB | — |
| `runs/gold_10/graph.json` | json | 3.3KB | — |
| `runs/gold_10/materials.json` | json | 20.0KB | — |
| `runs/sample_01/graph.json` | json | 3.0KB | — |
| `runs/sample_02/graph.json` | json | 2.0KB | — |
| `runs/sample_03/graph.json` | json | 3.8KB | — |
| `runs/sample_04/graph.json` | json | 3.0KB | — |
| `runs/sample_05/graph.json` | json | 3.2KB | — |
| `runs/sample_06/graph.json` | json | 3.4KB | — |
| `runs/sample_07/graph.json` | json | 3.3KB | — |
| `runs/sample_08/graph.json` | json | 3.5KB | — |
| `runs/sample_09/graph.json` | json | 3.2KB | — |
| `runs/sample_10/graph.json` | json | 3.2KB | — |
| `scripts/_diag_labels.py` | py | 0.8KB | 17 |
| `scripts/_diag_sample_labels.py` | py | 0.6KB | 13 |
| `scripts/_diag_worksheet.py` | py | 0.6KB | 14 |
| `scripts/_transcribe_labels.py` | py | 3.3KB | 87 |
| `scripts/backfill_eval.py` | py | 1.9KB | 53 |
| `scripts/build_sample_runs.py` | py | 3.1KB | 67 |
| `scripts/check_labels.py` | py | 1.2KB | 38 |
| `scripts/demo_critic.py` | py | 1.7KB | 46 |
| `scripts/demo_fully_valid.py` | py | 1.1KB | 31 |
| `scripts/fill_labels.py` | py | 3.6KB | 86 |
| `scripts/make_worksheet.py` | py | 3.9KB | 105 |
| `scripts/run_architect_live.py` | py | 2.4KB | 68 |
| `scripts/run_pipeline_live.py` | py | 4.7KB | 113 |
| `scripts/sample_m0.py` | py | 5.4KB | 143 |
| `src/learningdiagnoser/__init__.py` | py | 0.0KB | — |
| `src/learningdiagnoser/cli.py` | py | 1.8KB | 61 |
| `src/learningdiagnoser.egg-info/PKG-INFO` | — | 0.3KB | — |
| `src/learningdiagnoser.egg-info/SOURCES.txt` | txt | 1.2KB | — |
| `src/learningdiagnoser.egg-info/dependency_links.txt` | txt | 0.0KB | — |
| `src/learningdiagnoser.egg-info/entry_points.txt` | txt | 0.1KB | — |
| `src/learningdiagnoser.egg-info/requires.txt` | txt | 0.0KB | — |
| `src/learningdiagnoser.egg-info/top_level.txt` | txt | 0.0KB | — |
| `src/learningdiagnoser/agents/__init__.py` | py | 0.0KB | — |
| `src/learningdiagnoser/agents/architect.py` | py | 10.2KB | 223 |
| `src/learningdiagnoser/agents/critic.py` | py | 5.3KB | 115 |
| `src/learningdiagnoser/agents/material_smith.py` | py | 12.4KB | 277 |
| `src/learningdiagnoser/core/__init__.py` | py | 0.0KB | — |
| `src/learningdiagnoser/core/config.py` | py | 2.0KB | 53 |
| `src/learningdiagnoser/core/env.py` | py | 1.4KB | 40 |
| `src/learningdiagnoser/core/exceptions.py` | py | 1.0KB | 31 |
| `src/learningdiagnoser/core/live.py` | py | 4.6KB | 109 |
| `src/learningdiagnoser/core/llm.py` | py | 6.7KB | 169 |
| `src/learningdiagnoser/core/logging.py` | py | 1.5KB | 44 |
| `src/learningdiagnoser/core/retry.py` | py | 1.2KB | 35 |
| `src/learningdiagnoser/eval/__init__.py` | py | 0.0KB | — |
| `src/learningdiagnoser/eval/backfill.py` | py | 4.0KB | 108 |
| `src/learningdiagnoser/eval/labels.py` | py | 3.2KB | 79 |
| `src/learningdiagnoser/eval/metrics.py` | py | 6.7KB | 164 |
| `src/learningdiagnoser/schema/__init__.py` | py | 0.0KB | — |
| `src/learningdiagnoser/schema/issue.py` | py | 0.4KB | 16 |
| `src/learningdiagnoser/schema/material.py` | py | 0.7KB | 21 |
| `src/learningdiagnoser/validators/__init__.py` | py | 0.0KB | — |
| `src/learningdiagnoser/validators/material_rules.py` | py | 6.1KB | 146 |
| `src/learningdiagnoser/validators/target_graph_rules.py` | py | 11.6KB | 274 |
| `tests/conftest.py` | py | 0.9KB | 36 |
| `tests/test_architect.py` | py | 6.8KB | 178 |
| `tests/test_architecture.py` | py | 4.1KB | 116 |
| `tests/test_backfill.py` | py | 4.5KB | 129 |
| `tests/test_build_sample_runs.py` | py | 3.6KB | 76 |
| `tests/test_core.py` | py | 5.5KB | 165 |
| `tests/test_critic.py` | py | 3.0KB | 85 |
| `tests/test_gold_drafts.py` | py | 1.9KB | 50 |
| `tests/test_labels.py` | py | 2.4KB | 71 |
| `tests/test_live.py` | py | 5.7KB | 149 |
| `tests/test_material.py` | py | 5.1KB | 133 |
| `tests/test_material_smith.py` | py | 9.6KB | 244 |
| `tests/test_metrics.py` | py | 7.7KB | 199 |
| `tests/test_p14_tools.py` | py | 5.1KB | 109 |
| `tests/test_sample_m0.py` | py | 1.7KB | 49 |
| `tests/test_secrets.py` | py | 2.0KB | 53 |
| `tests/test_target_graph.py` | py | 5.0KB | 180 |
| `tests/fixtures/eval_runs.json` | json | 33.8KB | — |
| `tests/fixtures/eval_runs.real.json` | json | 32.4KB | — |
| `tests/fixtures/eval_runs.template.json` | json | 3.9KB | — |
| `tests/fixtures/m0_samples.json` | json | 2.3KB | — |
| `tests/fixtures/sample_runs.json` | json | 77.7KB | — |
| `tests/fixtures/gold/gold_01_hybrid_recall.json` | json | 1.1KB | — |
| `tests/fixtures/gold/gold_02_recall_vs_precision.json` | json | 1.7KB | — |
| `tests/fixtures/gold/gold_03_recall_strategy.json` | json | 2.4KB | — |
| `tests/fixtures/gold/gold_04_reranker.json` | json | 1.1KB | — |
| `tests/fixtures/gold/gold_05_function.json` | json | 1.1KB | — |
| `tests/fixtures/gold/gold_06_even_number.json` | json | 1.0KB | — |
| `tests/fixtures/gold/gold_07_cephalosporin_alcohol.json` | json | 2.4KB | — |
| `tests/fixtures/gold/gold_08_tcp_handshake.json` | json | 0.9KB | — |
| `tests/fixtures/gold/gold_09_learning_rate.json` | json | 3.3KB | — |
| `tests/fixtures/gold/gold_10_routing_design.json` | json | 2.1KB | — |


### 3.1 各文件关键符号速查

| 路径 | 说明 | 关键符号 |
| --- | --- | --- |
| `scripts/_diag_labels.py` | 临时诊断：核对 labels_a 与 labels_b 的逐条分数与分布（看完删除）。 | 依赖：json |
| `scripts/_diag_sample_labels.py` | 临时诊断：逐条打印抽样集 20 条记录的原始字段（转录对照用，看完删除）。 | 依赖：json |
| `scripts/_diag_worksheet.py` | 临时诊断：确认金标工作单的用户评语完好、分数行确实为空（看完删除）。 | 依赖：re |
| `scripts/_transcribe_labels.py` | 临时转录：把用户亲报的两遍分数写入 sample_runs.json（一次性，闭环后删除）。 数据完整性红线： - SCORES 里只允许出现用户消息中逐条给出的分数；缺一条就拒绝写盘（exit 2） | 函数：parse、main ｜ 依赖：json、sys、pathlib |
| `scripts/backfill_eval.py` | 把 runs/<case_id>/graph.json 回填进评测数据，legal 由 validate_target_graph 实算。 用法： python scripts/backfill_ev | 函数：build_parser、main ｜ 依赖：argparse、json、sys、pathlib、learningdiagnoser.eval.backfill、learningdiagnoser.validators.target_graph_rules |
| `scripts/build_sample_runs.py` | 组装抽样标注集（候选 A 的数据底座）：m0_samples 清单 + runs/ 里已落盘的 Architect 靶图。 κ(D1) 在金标集上因入选门槛（D1 ≥ 4）零方差、无解释力，必须在未筛 | 函数：build、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing、learningdiagnoser.eval.backfill、learningdiagnoser.validators.target_graph_rules |
| `scripts/check_labels.py` | 检查第二标注者填得对不对，填齐了就能直接算 κ。 用法： python scripts/check_labels.py [eval_runs.json] 默认读 tests/fixtures/eval | 函数：main ｜ 依赖：json、sys、pathlib、learningdiagnoser.eval.labels |
| `scripts/demo_critic.py` | 最小演示：全过案例下的 CriticReport。 用法：python scripts/demo_critic.py | 函数：main ｜ 依赖：asyncio、json、learningdiagnoser.agents.critic、learningdiagnoser.core.llm、learningdiagnoser.schema.material |
| `scripts/demo_fully_valid.py` | 最小验证脚本：gold_03 靶图 + FakeLlm，检查整套槽位是否全部拿到 generated 材料。 用法：python scripts/demo_fully_valid.py | 函数：main ｜ 依赖：asyncio、json、pathlib、learningdiagnoser.agents.material_smith、learningdiagnoser.core.llm |
| `scripts/fill_labels.py` | 把标注分数写进 eval_runs / sample_runs 的 labels_a 或 labels_b。 用法（每条一条命令，打分依据见 docs/annotation_worksheet*.md | 函数：build_parser、collect_scores、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing、learningdiagnoser.eval.labels |
| `scripts/make_worksheet.py` | 生成第二标注者的打分工作单。 κ 的有效性取决于独立性：工作单只放靶图结构材料（打分要看的一切）， 绝不放 labels_a 的分数，也不放任何机器建议分——否则第二标注就不独立了。 用法：pytho | 函数：fmt_list、submodel_row、render_case、render_worksheet、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing |
| `scripts/run_architect_live.py` | 用真实 DeepSeek 跑一次 Architect，打印靶图与校验结果。 用法： python scripts/run_architect_live.py ["知识点描述"] 凭据来源（任选其一，源 | 函数：explain_missing_key、main ｜ 依赖：asyncio、json、sys、pathlib、learningdiagnoser.agents.architect、learningdiagnoser.core.env、learningdiagnoser.core.exceptions、learningdiagnoser.core.live |
| `scripts/run_pipeline_live.py` | 用真实 DeepSeek 跑完整材料链路：Architect → MaterialSmith → Critic。 用法： python scripts/run_pipeline_live.py ["知 | 函数：build_parser、write_run、main ｜ 依赖：argparse、asyncio、json、sys、time、dataclasses、pathlib、learningdiagnoser.agents.architect |
| `scripts/sample_m0.py` | M0 验收第 1 条：20 条抽样，靶图结构合法率 ≥ 95%。 清单 = 金标 10 条 + 新增 10 条（tests/fixtures/m0_samples.json）。 金标里已落盘的 run | 函数：build_parser、summarize、run_missing、main ｜ 依赖：argparse、asyncio、json、sys、pathlib、typing、learningdiagnoser.agents.architect、learningdiagnoser.core.env |
| `src/learningdiagnoser/cli.py` | 命令行入口：读一份靶图 JSON，跑 R0–R7，逐条打印 Issue。 它是唯一允许 `if __name__ == "__main__"` 的模块（见 tests/test_architectur | 函数：format_issue、load_graph、check、build_parser、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing、learningdiagnoser.schema.issue、learningdiagnoser.validators.target_graph_rules |
| `src/learningdiagnoser/agents/architect.py` | Architect 三段式：生成 → 校验 → 修复/降级。 | 类：Request、ArchitectResult、Architect ｜ 函数：ok、__init__、build、_call_with_transport_retry、_user_prompt、degrade、request_hash ｜ 依赖：__future__、asyncio、hashlib、json、dataclasses、typing、learningdiagnoser.core.config、learningdiagnoser.core.exceptions |
| `src/learningdiagnoser/agents/critic.py` | Critic：材料语义评审骨架（六维打分）。 只做「打分 → 判阈值 → 出 C1–C6」这三件事，评审结果由注入的 LlmClient 提供： M0 阶段用 core.llm.FakeLlm 注入， | 类：CriticReport、Critic ｜ 函数：passed、render、__init__、review、_user_prompt、_to_report ｜ 依赖：__future__、json、dataclasses、typing、learningdiagnoser.core.llm、learningdiagnoser.schema.issue、learningdiagnoser.schema.material |
| `src/learningdiagnoser/agents/material_smith.py` | MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。 | 类：Shard、MaterialResult、MaterialSmith ｜ 函数：min_count、material_id、ok、missing_slots、fully_valid、plan_explain_shards、plan_verify_shards、summarize_for_verify、parse_material、__init__、build、_collect ｜ 依赖：__future__、asyncio、json、dataclasses、typing、learningdiagnoser.agents.critic、learningdiagnoser.core.config、learningdiagnoser.core.exceptions |
| `src/learningdiagnoser/core/config.py` | 运行配置：默认值只写一处，代码里不再出现散落的魔法数。 | 类：Settings ｜ 函数：from_env、api_key ｜ 依赖：__future__、os、dataclasses、typing |
| `src/learningdiagnoser/core/env.py` | 极简 .env 读取：本地开发放凭据用，不引第三方依赖。 为什么不自动加载：测试要断言「没有凭据就必须报错」，若 config 一导入就读 .env， 本机存在 .env 时这条断言会失真。由入口（s | 函数：parse_dotenv、load_dotenv ｜ 依赖：__future__、os、pathlib |
| `src/learningdiagnoser/core/exceptions.py` | 核心异常：全系统共用的错误类型，不依赖任何上层模块。 | 类：EduError、LlmError、RetryableLlmError、ValidationFailed ｜ 函数：__init__ ｜ 依赖：__future__、typing |
| `src/learningdiagnoser/core/live.py` | 真实 LLM 客户端：DeepSeek 的 OpenAI 兼容 chat/completions。 只用标准库（urllib + asyncio.to_thread），不引第三方依赖； 凭据从环境变量 | 类：DeepSeekLlm ｜ 函数：urllib_post、__init__、complete_json、extract_content ｜ 依赖：__future__、asyncio、json、socket、urllib.error、urllib.request、collections.abc、typing |
| `src/learningdiagnoser/core/llm.py` | LLM 客户端协议与测试替身：所有 Agent 共用这一份定义。 | 类：LlmClient、FakeLlm ｜ 函数：complete_json、_material_payload、_review_payload、__init__、complete_json、_parse_body、_shard_key ｜ 依赖：__future__、asyncio、json、typing |
| `src/learningdiagnoser/core/logging.py` | JSON 结构化日志：每条日志固定 level / logger / msg / extra_fields 四个字段。 | 类：JsonFormatter ｜ 函数：format、_ensure_handler、get_logger ｜ 依赖：__future__、json、logging、sys |
| `src/learningdiagnoser/core/retry.py` | 指数退避重试：只管「重试几次、间隔多久」，不做任何业务判断。 | 函数：call_with_backoff ｜ 依赖：__future__、asyncio、typing |
| `src/learningdiagnoser/eval/backfill.py` | 把真实跑出来的靶图回填进 eval_runs，并把 legal 从手填常量变成实算值。 纯函数：不读配置、不联网、不改输入 records。校验器由调用方注入—— eval 层只允许依赖 core/s | 类：BackfillResult ｜ 函数：legal_rate、render、load_graph、_issue_payload、backfill ｜ 依赖：__future__、json、dataclasses、pathlib、typing、learningdiagnoser.schema.issue |
| `src/learningdiagnoser/eval/labels.py` | 第二标注者的格式校验：真人填完之后，先确认「能算」再谈「算得对」。 不产生任何分数，只回答三个问题：谁还没填、谁填了但格式非法、还差几条才能算 κ。 | 类：AnnotationStatus ｜ 函数：label_problems、ready、render、annotation_status ｜ 依赖：__future__、dataclasses、typing |
| `src/learningdiagnoser/eval/metrics.py` | M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。 | 类：Report ｜ 函数：to_level、cohen_kappa、scored_records、unannotated_cases、legal_rate、agreement_rate、passed、render、evaluate、main ｜ 依赖：__future__、json、sys、collections、dataclasses、pathlib、typing |
| `src/learningdiagnoser/schema/issue.py` | Issue：校验问题的统一数据结构，靶图侧（R0–R7）与材料侧（M1–M8）共用。 | 类：Issue ｜ 函数：issue ｜ 依赖：__future__、dataclasses |
| `src/learningdiagnoser/schema/material.py` | Material：材料的结构化载体，生成侧与校验侧共用同一份定义。 | 类：Material ｜ 依赖：__future__、dataclasses、typing |
| `src/learningdiagnoser/validators/material_rules.py` | 材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。 | 函数：_norm、_bigrams、_jaccard、_submodel、validate_material、validate_materials、is_clean ｜ 依赖：__future__、typing、learningdiagnoser.schema.issue、learningdiagnoser.validators.target_graph_rules |
| `src/learningdiagnoser/validators/target_graph_rules.py` | M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。 | 函数：_submodels、_deps、_by_id、r0_knowledge_class、r1_topology、r2_negative、r3_relation_type、r4_mediators、r5_contrast、r6_acyclic_and_size、dfs、r7_materials ｜ 依赖：__future__、typing、learningdiagnoser.schema.issue |
| `tests/conftest.py` | 共享夹具：金标数据的定位与加载。 | 函数：load_graph、gold_01、gold_03 ｜ 依赖：__future__、json、pathlib、pytest |
| `tests/test_architect.py` | 用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。 | 类：FlakyLlm ｜ 函数：__init__、complete_json、gold、no_sleep、make_architect、test_first_attempt_ok、test_semantic_retry_injects_errors_only、test_semantic_errors_are_capped、test_error_message_is_truncated、test_transport_retry_on_broken_json、test_transport_exhausted_raises、test_rate_limit_is_retried_not_semantic_retried ｜ 依赖：json、pathlib、pytest、learningdiagnoser.agents.architect、learningdiagnoser.core.exceptions、learningdiagnoser.core.llm、learningdiagnoser.schema.issue |
| `tests/test_architecture.py` | 架构约束：分层依赖只能单向，且可执行入口限定在白名单内。 依赖方向（P0 约定）：agents → validators → schema → core；eval → schema；cli 可依赖全部 | 函数：_python_files、_layer_files、_imported_modules、_layer_of、find_violations、_qualified、has_main_guard、test_layer_dependencies_are_one_way、test_every_layer_is_declared、test_only_declared_modules_are_executable ｜ 依赖：__future__、ast、pathlib |
| `tests/test_backfill.py` | 回填的诚实性测试：没跑过 ≠ 不合法，跑过就必须按规则实算。 | 函数：all_legal、never_legal、make_runs、record、test_fills_graph_and_computes_legal、test_illegal_run_records_issue_evidence、test_unmeasured_case_stays_null_not_false、test_rejected_cases_are_skipped、test_backfill_does_not_mutate_input、test_unmatched_run_directory_is_reported、test_missing_runs_dir_measures_nothing、test_load_graph_rejects_non_object ｜ 依赖：copy、json、pathlib、typing、learningdiagnoser.eval.backfill、learningdiagnoser.schema.issue |
| `tests/test_build_sample_runs.py` | 抽样集组装的测试：expected_class 以靶图事实为准，legal 实算，缺 run 不许空转。 | 函数：make_run、test_build_uses_graph_knowledge_class_and_computes_legal、test_build_rejects_missing_run、test_build_keeps_rejected_classification ｜ 依赖：json、pathlib、typing、pytest、scripts.build_sample_runs |
| `tests/test_core.py` | core 四件套 + schema 的契约测试：默认值只此一处、日志字段固定、退避与替身行为可断言。 | 函数：test_settings_defaults、test_settings_is_frozen、test_settings_from_env_overrides、test_exception_hierarchy_and_issues、test_json_logger_emits_fixed_fields、test_call_with_backoff_retries_then_succeeds、fn、fake_sleep、test_call_with_backoff_exhausts_and_raises_last、fn、fake_sleep、test_call_with_backoff_does_not_swallow_other_errors ｜ 依赖：asyncio、json、dataclasses、pytest、learningdiagnoser.core.config、learningdiagnoser.core.exceptions、learningdiagnoser.core.llm、learningdiagnoser.core.logging |
| `tests/test_critic.py` | Critic 六维评审骨架：六维各一条反例 + 一条全过 + 一条「不改输入」。 | 函数：materials、scores、review、test_each_dimension_failure_hits_its_rule、test_all_dimensions_above_threshold_passes、test_review_does_not_mutate_inputs ｜ 依赖：copy、json、pytest、learningdiagnoser.agents.critic、learningdiagnoser.core.llm、learningdiagnoser.schema.material |
| `tests/test_gold_drafts.py` | 草案 4–10 的结构体检：先把「草案本身没有结构错误」这件事固化成回归。 | 函数：load、test_draft_is_structurally_legal、test_gold_08_is_rejected_not_scored、test_gold_05_wrong_negative_slips_through_rule_layer、test_gold_10_create_origin_has_no_book_materials ｜ 依赖：json、pathlib、pytest、learningdiagnoser.validators.target_graph_rules |
| `tests/test_labels.py` | 第二标注者的格式校验：「填完就能算」这件事本身要有测试。 | 函数：test_valid_labels_have_no_problems、test_missing_dimension_is_reported、test_out_of_range_and_wrong_type_are_reported、test_non_dict_labels_are_rejected、test_template_status_waits_for_all_eight、test_ready_once_every_case_is_valid、test_invalid_labels_block_readiness_with_reason ｜ 依赖：json、pathlib、learningdiagnoser.eval.labels |
| `tests/test_live.py` | 真实客户端的离线测试：只验请求形状与错误映射，测试里绝不联网。 真实调用放在 scripts/run_architect_live.py，那里才需要真凭据。 | 函数：recording_transport、transport、test_request_shape_is_openai_compatible、test_http_error_becomes_llm_error_and_hides_key、test_rate_limit_is_retryable_but_auth_is_not、test_every_declared_status_is_retryable、test_connection_error_is_retryable、test_timeout_is_reraised_for_transport_retry、test_missing_key_fails_at_construction、test_extract_content_rejects_bad_shapes、test_parse_dotenv_skips_comments_and_strips_quotes、test_load_dotenv_does_not_override_existing ｜ 依赖：json、os、urllib.error、collections.abc、typing、pytest、learningdiagnoser.core.env、learningdiagnoser.core.exceptions |
| `tests/test_material.py` | 每条规则配一个反例；先建一份干净材料集，再逐项破坏。 | 函数：graph、mat、clean_materials、codes、test_clean_set_passes、test_m1_missing_type、test_m2_positive_too_few、test_m2b_positive_missing_concept、test_m2b_negative_missing_negation、test_m3_negative_not_from_graph、test_m4_contrast_needs_exactly_two、test_m5_causal_missing ｜ 依赖：learningdiagnoser.validators.material_rules |
| `tests/test_material_smith.py` | 只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。 | 函数：silence_rules、test_explain_shards_exclude_verify、test_verify_shards_are_second_stage_only、test_concurrency_is_capped、test_rewrite_injects_previous_errors、flaky、test_template_fallback_after_two_rewrites、test_verify_prompt_carries_existing_titles、test_one_shard_failure_does_not_kill_batch、test_set_level_gaps_are_reported_not_silently_passed、test_summarize_only_titles、test_unknown_payload_keys_are_dropped ｜ 依赖：json、pytest、learningdiagnoser.agents、learningdiagnoser.agents.critic、learningdiagnoser.agents.material_smith、learningdiagnoser.core.config、learningdiagnoser.core.exceptions、learningdiagnoser.core.llm |
| `tests/test_metrics.py` | 评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。 | 函数：test_to_level_buckets、test_kappa_perfect_agreement、test_kappa_is_none_when_everything_in_one_bucket、test_kappa_none_when_one_column_zero_variance、test_kappa_rejects_length_mismatch、test_legal_rate_excludes_rejected、test_legal_rate_none_when_only_rejected、test_legal_rate_ignores_unmeasured、test_agreement_counts_paired_na_as_agreement、test_agreement_needs_second_annotator、test_report_passed_thresholds、test_report_render_says_unknown_when_missing ｜ 依赖：json、pathlib、learningdiagnoser.eval.metrics |
| `tests/test_p14_tools.py` | 工作单与分数写回的测试：独立性的红线是工作单里绝不出现任何已有分数。 | 函数：test_worksheet_shows_structure_but_never_scores、test_collect_scores_rejects_na_on_relation_case、test_collect_scores_accepts_na_only_on_d3、test_fill_labels_roundtrip、test_annotation_status_counts_by_column、test_fill_labels_column_a_roundtrip ｜ 依赖：json、pathlib、typing、pytest、scripts.fill_labels、scripts.make_worksheet |
| `tests/test_sample_m0.py` | sample_m0.summarize 的诚实性测试：分母只算测过的，失败要能归因到 R 规则。 | 函数：never_legal、all_legal、rec、test_rate_counts_only_measured、test_failures_carry_rule_evidence、test_rejected_never_enters_denominator、test_no_measured_sample_says_so ｜ 依赖：typing、learningdiagnoser.schema.issue、scripts.sample_m0 |
| `tests/test_secrets.py` | 凭据不许出现在源码里：这条测试就是防下一次手滑把 key 写进仓库。 教训：config.py 曾被直接写入明文 DeepSeek key，并且随 git add -A 进了历史。 从此把「源码里不许 | 函数：test_no_credential_in_source、test_api_key_requires_env、test_api_key_reads_env、test_api_key_env_is_a_variable_name_not_the_key、test_settings_keeps_no_credential_attribute ｜ 依赖：re、pathlib、pytest、learningdiagnoser.core |
| `tests/test_target_graph.py` | 三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。 | 函数：load、codes、test_gold_passes_all_rules、test_r0_missing_knowledge_class、test_r0_unknown_knowledge_class、test_r1_concept_only_rejects_relation、test_r1_entry_mismatch、test_r1_concept_only_entry_exit_must_cover_all、test_r2_empty_negative、test_r2_synonym_is_not_detected_by_rule_layer、test_r3_missing_relation_type、test_r4_mediators_key_missing ｜ 依赖：copy、json、pathlib、pytest、learningdiagnoser.validators.target_graph_rules |


## 四、源码与文件内容


### 目录 `scripts`——脚本：部署、初始化、运维脚本


#### `scripts/_diag_labels.py`

> 类型 `py` ｜ 大小 0.8KB ｜ 行数 17

```python
"""临时诊断：核对 labels_a 与 labels_b 的逐条分数与分布（看完删除）。"""
import json

rs = [r for r in json.load(open("tests/fixtures/eval_runs.json", encoding="utf-8"))
      if r.get("expected_class") != "rejected"]
print("case     D1 a/b  D2 a/b  D3 a/b    D4 a/b")
for r in rs:
    a, b = r["labels_a"], r["labels_b"]
    row = lambda k: f"{a[k]}/{b[k]}"
    print(f"{r['case_id']:<8} {row('D1'):<7} {row('D2'):<7} {row('D3'):<9} {row('D4'):<7}")
print()
for k in ("D1", "D3"):
    av = [r["labels_a"][k] for r in rs]
    bv = [r["labels_b"][k] for r in rs]
    same = sum(1 for x, y in zip(av, bv) if x == y)
    diff = sum(1 for x, y in zip(av, bv) if abs(x - y) <= 1 and x != y)
    print(f"{k}: a 分布={sorted(set(av))}  b 分布={sorted(set(bv))}  完全相同 {same}/8  差1分 {diff}/8")
```


#### `scripts/_diag_sample_labels.py`

> 类型 `py` ｜ 大小 0.6KB ｜ 行数 13

```python
"""临时诊断：逐条打印抽样集 20 条记录的原始字段（转录对照用，看完删除）。"""
import json

records = json.load(open("tests/fixtures/sample_runs.json", encoding="utf-8"))
print(f"总记录数: {len(records)}")
for i, r in enumerate(records):
    cid = repr(r.get("case_id"))
    cls = repr(r.get("expected_class"))
    graph = "有" if r.get("architect_graph") else "无"
    legal = r.get("legal")
    la = "有值" if r.get("labels_a") else "null"
    lb = "有值" if r.get("labels_b") else "null"
    print(f"[{i:>2}] case_id={cid:<14} class={cls:<24} graph={graph} legal={legal!s:<5} a={la} b={lb}")
```


#### `scripts/_diag_worksheet.py`

> 类型 `py` ｜ 大小 0.6KB ｜ 行数 14

```python
"""临时诊断：确认金标工作单的用户评语完好、分数行确实为空（看完删除）。"""
import re

text = open("docs/annotation_worksheet.md", encoding="utf-8").read()
print("文件编码: 合法 UTF-8，长度", len(text))

score_lines = [l for l in text.splitlines() if "D1" in l and "D2" in l]
blank = sum(1 for l in score_lines if "____" in l)
print(f"打分行 {len(score_lines)} 条，其中含未填空格 ____ 的: {blank}")

comments = [l for l in text.splitlines() if l.startswith("- 评语") and len(l) > 15]
print(f"已填评语条数: {len(comments)}")
for c in comments:
    print("  ", c[:52] + ("…" if len(c) > 52 else ""))
```


#### `scripts/_transcribe_labels.py`

> 类型 `py` ｜ 大小 3.3KB ｜ 行数 87

```python
"""临时转录：把用户亲报的两遍分数写入 sample_runs.json（一次性，闭环后删除）。

数据完整性红线：
- SCORES 里只允许出现用户消息中逐条给出的分数；缺一条就拒绝写盘（exit 2）。
- 校验：1–5 范围；na 只允许 concept_only 的 D3（对应标签格式 n/a）。
- 写盘后打印 18 条全表供用户逐条核对。
"""
import json
import sys
from pathlib import Path

PATH = Path("tests/fixtures/sample_runs.json")

# 用户 2026-12-15 消息中实际给出的分数（case_id: (a: D1/D2/D3/D4, b: D1/D2/D3/D4)）。
SCORES: dict[str, tuple[str, str]] = {
    "gold_01": ("5/5/na/5", "5/4/na/5"),
    "gold_02": ("4/4/4/4", "4/4/4/4"),
    "sample_01": ("4/4/na/4", "4/4/na/4"),
}

DIMS = ("D1", "D2", "D3", "D4")


def parse(cell: str, case_id: str, col: str, is_concept: bool) -> dict | None:
    parts = [p.strip().lower() for p in cell.split("/")]
    if len(parts) != 4:
        print(f"✗ {case_id} {col}: 应为 4 个值（D1/D2/D3/D4），收到 {len(parts)} 个")
        return None
    out: dict = {}
    for dim, p in zip(DIMS, parts):
        if p == "na":
            if dim != "D3" or not is_concept:
                print(f"✗ {case_id} {col}: {dim}=na 不合法（na 只允许 concept_only 的 D3）")
                return None
            out[dim] = "n/a"
        elif p.isdigit() and 1 <= int(p) <= 5:
            out[dim] = int(p)
        else:
            print(f"✗ {case_id} {col}: {dim}={p!r} 非法（1–5 或 na）")
            return None
    return out


def main() -> int:
    records = json.loads(PATH.read_text(encoding="utf-8"))
    by_id = {r["case_id"]: r for r in records}
    measurable = [r["case_id"] for r in records if r.get("expected_class") != "rejected"]

    missing = [cid for cid in measurable if cid not in SCORES]
    extra = [cid for cid in SCORES if cid not in measurable]
    if missing or extra:
        if missing:
            print(f"分数缺 {len(missing)}/18 条，拒绝写盘。缺：")
            for cid in missing:
                r = by_id[cid]
                print(f"  {cid:<10} ({r['expected_class']})")
        if extra:
            print(f"分数多出 {len(extra)} 条（不在可测集里，疑似 case_id 笔误）：{', '.join(extra)}")
        return 2

    parsed: dict[str, tuple[dict, dict]] = {}
    for case_id, (a_cell, b_cell) in SCORES.items():
        is_concept = by_id[case_id]["expected_class"] == "concept_only"
        a = parse(a_cell, case_id, "a", is_concept)
        b = parse(b_cell, case_id, "b", is_concept)
        if a is None or b is None:
            print("校验失败，拒绝写盘。")
            return 2
        parsed[case_id] = (a, b)

    # 全部通过才写盘
    for case_id, (a, b) in parsed.items():
        by_id[case_id]["labels_a"] = a
        by_id[case_id]["labels_b"] = b
    PATH.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"已写入 {len(parsed)}/18 条。全表核对：")
    print(f"{'case_id':<10} {'class':<22} {'labels_a':<26} labels_b")
    for cid in measurable:
        r = by_id[cid]
        print(f"{cid:<10} {r['expected_class']:<22} "
              f"{json.dumps(r['labels_a'], ensure_ascii=False):<26} "
              f"{json.dumps(r['labels_b'], ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


#### `scripts/backfill_eval.py`

> 类型 `py` ｜ 大小 1.9KB ｜ 行数 53

```python
"""把 runs/<case_id>/graph.json 回填进评测数据，legal 由 validate_target_graph 实算。

用法：
    python scripts/backfill_eval.py [--runs runs] [--in 模板] [--out tests/fixtures/eval_runs.real.json]

退出码：0 至少回填了一条；1 一个 run 都没有；2 输入文件读不了。
"""
import argparse
import json
import sys
from pathlib import Path

from learningdiagnoser.eval.backfill import backfill
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

ROOT = Path(__file__).parent.parent
TEMPLATE = ROOT / "tests" / "fixtures" / "eval_runs.template.json"
OUTPUT = ROOT / "tests" / "fixtures" / "eval_runs.real.json"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="backfill_eval", description="回填真实跑结果到 eval_runs")
    parser.add_argument("--runs", default=str(ROOT / "runs"), help="run 目录根")
    parser.add_argument("--in", dest="source", default=str(TEMPLATE), help="源 eval_runs（默认模板）")
    parser.add_argument("--out", default=str(OUTPUT), help="输出路径")
    return parser


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    source = Path(args.source)
    if not source.is_file():
        print(f"找不到 {source}", file=sys.stderr)
        return 2

    raw = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        print("eval_runs 的顶层必须是数组", file=sys.stderr)
        return 2
    records = [r for r in raw if isinstance(r, dict)]

    # 校验器由脚本注入：eval 层不能直接依赖 validators
    result = backfill(records, args.runs, validate=validate_target_graph)
    Path(args.out).write_text(
        json.dumps(result.records, ensure_ascii=False, indent=2), encoding="utf-8")

    print(result.render())
    print(f"已写出 {args.out}")
    return 0 if result.filled else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```


#### `scripts/build_sample_runs.py`

> 类型 `py` ｜ 大小 3.1KB ｜ 行数 67

```python
"""组装抽样标注集（候选 A 的数据底座）：m0_samples 清单 + runs/ 里已落盘的 Architect 靶图。

κ(D1) 在金标集上因入选门槛（D1 ≥ 4）零方差、无解释力，必须在未筛选的抽样集上测。
labels_a / labels_b 初始为 null，等两遍独立标注（打第二遍前不要回看第一遍）。

用法：python scripts/build_sample_runs.py [--samples tests/fixtures/m0_samples.json] [--out runs]
输出：tests/fixtures/sample_runs.json；legal 由 validate_target_graph 实算。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from learningdiagnoser.eval.backfill import GRAPH_FILE, load_graph
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

ROOT = Path(__file__).parent.parent
OUTPUT = ROOT / "tests" / "fixtures" / "sample_runs.json"
REJECTED = "rejected"


def build(samples: list[dict[str, Any]], runs_dir: str | Path) -> list[dict[str, Any]]:
    """组装抽样记录：expected_class 取靶图实际 knowledge_class（Architect 产出的事实），
    legal 实算；缺 run 直接报错——抽样集必须是完整测量，不许空转。"""
    records: list[dict[str, Any]] = []
    for sample in samples:
        item = dict(sample)
        case_id = str(sample["case_id"])
        graph = load_graph(runs_dir, case_id)
        if graph is None:
            raise SystemExit(f"{case_id} 没有 {runs_dir}/{case_id}/{GRAPH_FILE}，先跑 sample_m0.py")
        if item.get("expected_class") != REJECTED:
            # D3 能否记 n/a 取决于靶图真实的 knowledge_class，不是清单的预期分类
            item["expected_class"] = str(graph.get("knowledge_class") or item["expected_class"])
        issues = validate_target_graph(graph)
        item["architect_graph"] = graph
        item["rule_issues"] = [
            {"rule": i.rule, "code": i.code, "path": i.path, "message": i.message} for i in issues]
        item["legal"] = not issues
        item["labels_a"] = None
        item["labels_b"] = None
        records.append(item)
    return records


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="build_sample_runs", description="组装抽样标注集")
    parser.add_argument("--samples", default=str(ROOT / "tests" / "fixtures" / "m0_samples.json"))
    parser.add_argument("--runs", default="runs", help="run 目录根（含各 case 的 graph.json）")
    parser.add_argument("--out", default=str(OUTPUT))
    args = parser.parse_args(argv)

    raw = json.loads(Path(args.samples).read_text(encoding="utf-8"))
    records = build([r for r in raw if isinstance(r, dict)], args.runs)
    Path(args.out).write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    measured = [r for r in records if r["expected_class"] != REJECTED]
    legal = sum(1 for r in measured if r["legal"])
    print(f"已写出 {args.out}（{len(records)} 条，可测 {len(measured)}，实算合法 {legal}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```


#### `scripts/check_labels.py`

> 类型 `py` ｜ 大小 1.2KB ｜ 行数 38

```python
"""检查第二标注者填得对不对，填齐了就能直接算 κ。

用法：
    python scripts/check_labels.py [eval_runs.json]
    默认读 tests/fixtures/eval_runs.json；不存在时提示从模板复制一份。

退出码：0 可以算 κ；1 还有缺/非法；2 文件读不了。
"""
import json
import sys
from pathlib import Path

from learningdiagnoser.eval.labels import annotation_status

ROOT = Path(__file__).parent.parent
DEFAULT = ROOT / "tests" / "fixtures" / "eval_runs.json"
TEMPLATE = ROOT / "tests" / "fixtures" / "eval_runs.template.json"


def main(argv: list[str]) -> int:
    path = Path(argv[0]) if argv else DEFAULT
    if not path.is_file():
        print(f"找不到 {path}\n先把模板复制过去：copy \"{TEMPLATE}\" \"{path}\"",
              file=sys.stderr)
        return 2

    records = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        print("eval_runs 的顶层必须是数组", file=sys.stderr)
        return 2

    status = annotation_status([r for r in records if isinstance(r, dict)])
    print(status.render())
    return 0 if status.ready else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```


#### `scripts/demo_critic.py`

> 类型 `py` ｜ 大小 1.7KB ｜ 行数 46

```python
"""最小演示：全过案例下的 CriticReport。

用法：python scripts/demo_critic.py
"""
import asyncio
import json

from learningdiagnoser.agents.critic import DIMENSION_KEYS, Critic
from learningdiagnoser.core.llm import FakeLlm
from learningdiagnoser.schema.material import Material

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
    ],
}

CAUSAL = {"cause": "两路合并后统一排序", "effect": "归入 Hybrid 召回"}
MATERIALS = [
    Material("mat_sm1_upper_1", "sm1", "upper", "判据",
             "若并行两路召回且合并后统一排序，属 Hybrid 召回"),
    Material("mat_sm1_positive_1", "sm1", "positive", "正例",
             "现象 a 是 Hybrid 召回", causal=CAUSAL),
    Material("mat_sm1_contrast_1", "sm1", "contrast", "对比例组",
             "长尾查询下的两路对比", causal=CAUSAL,
             align={"lower_refs": ["mat_sm1_positive_1", "mat_sm1_negative_1"]}),
    Material("mat_sm1_verify_1", "sm1", "verify", "未见场景",
             "新场景：已有三路召回，再增加一路会怎样"),
]


async def main() -> int:
    payload = json.dumps({"scores": {key: 4.0 for key in DIMENSION_KEYS}}, ensure_ascii=False)
    report = await Critic(FakeLlm([payload])).review(GRAPH, MATERIALS)

    print("scores =", report.scores)
    print("passed =", report.passed)
    print("--- render ---")
    print(report.render())
    return 0 if report.passed else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
```


#### `scripts/demo_fully_valid.py`

> 类型 `py` ｜ 大小 1.1KB ｜ 行数 31

```python
"""最小验证脚本：gold_03 靶图 + FakeLlm，检查整套槽位是否全部拿到 generated 材料。

用法：python scripts/demo_fully_valid.py
"""
import asyncio
import json
from pathlib import Path

from learningdiagnoser.agents.material_smith import MaterialSmith
from learningdiagnoser.core.llm import FakeLlm

GOLD = (Path(__file__).parent.parent / "tests" / "fixtures" / "gold"
        / "gold_03_recall_strategy.json")


async def main() -> int:
    graph = json.loads(GOLD.read_text(encoding="utf-8"))
    result = await MaterialSmith(FakeLlm()).build(graph, {})

    generated = sum(1 for m in result.materials if m.source == "generated")
    print(f"必填槽位 {len(result.expected_slots)} 个，generated 材料 {generated} 条")
    print(f"缺槽位 {result.missing_slots}")
    print(f"整组 Issue {[f'{i.rule}:{i.code}' for i in result.issues]}")
    critic = result.critic
    print(f"Critic passed={critic.passed if critic else None}")
    print(f"fully_valid={result.fully_valid}")
    return 0 if result.fully_valid else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
```


#### `scripts/fill_labels.py`

> 类型 `py` ｜ 大小 3.6KB ｜ 行数 86

```python
"""把标注分数写进 eval_runs / sample_runs 的 labels_a 或 labels_b。

用法（每条一条命令，打分依据见 docs/annotation_worksheet*.md）：
    python scripts/fill_labels.py gold_01 --D1 5 --D2 4 --D3 n/a --D4 5            # 第二遍（默认 b）
    python scripts/fill_labels.py sample_01 --column a --D1 5 --D2 4 --D3 n/a --D4 5  # 第一遍

规则：分数只能是 1–5；n/a 只允许给 D3（且仅限 concept_only）；
rejected 样本不参与标注，写它会报错。写完自动打印该列的完成度。
κ 需要两列都填满：抽样集第一遍 --column a，第二遍 --column b。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from learningdiagnoser.eval.labels import DIMENSIONS, NOT_APPLICABLE, annotation_status, label_problems

ROOT = Path(__file__).parent.parent
DEFAULT_PATH = ROOT / "tests" / "fixtures" / "eval_runs.json"
REJECTED = "rejected"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="fill_labels", description="写入一条标注分数")
    parser.add_argument("case_id")
    parser.add_argument("--in", dest="source", default=str(DEFAULT_PATH))
    parser.add_argument("--column", choices=("a", "b"), default="b",
                        help="写第一遍 labels_a 还是第二遍 labels_b（默认 b）")
    for dim in DIMENSIONS:
        parser.add_argument(f"--{dim.lower()}", dest=dim, required=True, help="1–5，D3 可 n/a")
    return parser


def collect_scores(args: argparse.Namespace, knowledge_class: str) -> dict[str, Any]:
    scores: dict[str, Any] = {}
    problems: list[str] = []
    for dim in DIMENSIONS:
        raw = str(getattr(args, dim))
        if raw == NOT_APPLICABLE:
            if dim != "D3":
                problems.append(f"{dim} 不允许 n/a（只有 D3 可以）")
                continue
            if knowledge_class != "concept_only":
                problems.append("该样本不是 concept_only，D3 必须打 1–5 分")
                continue
            scores[dim] = NOT_APPLICABLE
            continue
        if not raw.isdigit() or int(raw) not in (1, 2, 3, 4, 5):
            problems.append(f"{dim}={raw!r} 非法（应为 1–5 或 n/a）")
            continue
        scores[dim] = int(raw)
    if problems:
        raise SystemExit("分数非法：" + "；".join(problems))
    return scores


def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    source = Path(args.source)
    if not source.is_file():
        raise SystemExit(f"找不到 {source}")
    records: list[dict[str, Any]] = [
        r for r in json.loads(source.read_text(encoding="utf-8")) if isinstance(r, dict)]

    target = next((r for r in records if r.get("case_id") == args.case_id), None)
    if target is None:
        raise SystemExit(f"{args.case_id} 不在 {source.name} 里")
    if target.get("expected_class") == REJECTED:
        raise SystemExit("rejected 样本不参与第二标注，拒绝写入")

    target["labels_" + args.column] = collect_scores(args, str(target.get("expected_class")))
    source.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    status = annotation_status(records, column="labels_" + args.column)
    print(f"已写入 {args.case_id} → labels_{args.column}: {target['labels_' + args.column]}")
    print(status.render())
    written = target["labels_" + args.column]
    problems = label_problems(written)
    return 1 if problems or not status.ready else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```


#### `scripts/make_worksheet.py`

> 类型 `py` ｜ 大小 3.9KB ｜ 行数 105

```python
"""生成第二标注者的打分工作单。

κ 的有效性取决于独立性：工作单只放靶图结构材料（打分要看的一切），
绝不放 labels_a 的分数，也不放任何机器建议分——否则第二标注就不独立了。

用法：python scripts/make_worksheet.py [--in tests/fixtures/eval_runs.json]
输出：docs/annotation_worksheet.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent.parent
WORKSHEET = ROOT / "docs" / "annotation_worksheet.md"
REJECTED = "rejected"


def fmt_list(values: object) -> str:
    if not isinstance(values, list) or not values:
        return "—"
    return "、".join(str(v) for v in values)


def submodel_row(sub: dict[str, Any]) -> str:
    output = sub.get("output_space") or {}
    cells = [
        str(sub.get("id") or "?"),
        str(sub.get("role") or "?"),
        str(sub.get("name") or "?"),
        str(sub.get("model_type") or "?"),
        fmt_list(output.get("negative")),
        fmt_list(sub.get("contrast_set")),
        str(sub.get("relation_type") or "—"),
        fmt_list(sub.get("mediators")),
    ]
    return "| " + " | ".join(cells) + " |"


def render_case(record: dict[str, Any]) -> str:
    graph = record.get("architect_graph") or {}
    knowledge_class = str(record.get("expected_class") or "?")
    d3_hint = "记 n/a" if knowledge_class == "concept_only" else "1–5"
    lines = [
        f"## {record.get('case_id')} · {record.get('knowledge')}（{knowledge_class}）",
        "",
        "| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |",
        "| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |",
    ]
    submodels = graph.get("submodels") if isinstance(graph, dict) else None
    if isinstance(submodels, list) and submodels:
        lines.extend(submodel_row(s) for s in submodels if isinstance(s, dict))
    else:
        lines.append("| （无靶图结构） | | | | | | | |")
    deps = graph.get("deps") if isinstance(graph, dict) else None
    if isinstance(deps, list) and deps:
        arrows = "；".join(
            f"{d.get('from')} → {d.get('to')}（{d.get('kind')}）"
            for d in deps if isinstance(d, dict))
        lines += ["", f"依赖：{arrows}"]
    lines += [
        "",
        f"### 打分（D3 {d3_hint}）",
        "",
        f"- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____",
        "- 评语（可选）：",
        "",
    ]
    return "\n".join(lines)


def render_worksheet(records: list[dict[str, Any]]) -> str:
    parts = [
        "# 第二标注者工作单",
        "",
        "打分口径见主文档「评分维度与量表」：D1 模型拆全 / D2 概念边界 / D3 关系正确性 / D4 可教学性，各 1–5 分。",
        "打分前不要看 labels_a 的分数；rejected 样本不参与标注。",
        "",
    ]
    parts.extend(render_case(r) for r in records if r.get("expected_class") != REJECTED)
    return "\n".join(parts)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="make_worksheet", description="生成第二标注工作单")
    parser.add_argument("--in", dest="source", default=str(ROOT / "tests" / "fixtures" / "eval_runs.json"))
    parser.add_argument("--out", default=str(WORKSHEET), help="输出路径（默认金标集工作单）")
    args = parser.parse_args(argv)
    source = Path(args.source)
    if not source.is_file():
        print(f"找不到 {source}", file=sys.stderr)
        return 2
    records = [r for r in json.loads(source.read_text(encoding="utf-8")) if isinstance(r, dict)]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_worksheet(records), encoding="utf-8")
    print(f"已生成 {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
```


#### `scripts/run_architect_live.py`

> 类型 `py` ｜ 大小 2.4KB ｜ 行数 68

```python
"""用真实 DeepSeek 跑一次 Architect，打印靶图与校验结果。

用法：
    python scripts/run_architect_live.py ["知识点描述"]

凭据来源（任选其一，源码里一律不写 key）：
    1) 项目根建 .env，写一行 DEEPSEEK_API_KEY=sk-...（.env 已被 .gitignore 忽略）
    2) PowerShell: setx DEEPSEEK_API_KEY "sk-..." 后重开终端
    3) PyCharm 运行配置 → Environment variables

退出码：0 靶图通过 R0–R7；1 生成但未通过（draft/degraded）；2 缺凭据或连接失败。
"""
import asyncio
import json
import sys
from pathlib import Path

from learningdiagnoser.agents.architect import Architect, Request
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm

ROOT = Path(__file__).parent.parent


def explain_missing_key(detail: str) -> None:
    print(f"无法启动：{detail}", file=sys.stderr)
    print(
        "请配置凭据（三选一，源码里不要写 key）：\n"
        f"  1) {ROOT / '.env'} 里写一行 DEEPSEEK_API_KEY=sk-...（行首不能有 #）\n"
        '  2) PowerShell: setx DEEPSEEK_API_KEY "sk-..." 然后重开终端\n'
        "  3) PyCharm 运行配置 → Environment variables 里填 DEEPSEEK_API_KEY",
        file=sys.stderr,
    )


async def main(argv: list[str]) -> int:
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")

    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        explain_missing_key(str(exc))
        return 2

    knowledge = argv[0] if argv else "Hybrid 召回与单路向量召回的区别"
    try:
        result = await Architect(llm).build(
            Request(knowledge=knowledge, learner_profile={"level": "初学"})
        )
    except LlmError as exc:
        print(f"调用失败：{exc}", file=sys.stderr)
        return 2

    print(f"status={result.status}  semantic_attempts={result.semantic_attempts}"
          f"  transport_attempts={result.transport_attempts}")
    for issue in result.issues:
        print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")
    for warning in result.warnings:
        print(f"  ! {warning}")
    print(json.dumps(result.graph, ensure_ascii=False, indent=2)[:4000])
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
```


#### `scripts/run_pipeline_live.py`

> 类型 `py` ｜ 大小 4.7KB ｜ 行数 113

```python
"""用真实 DeepSeek 跑完整材料链路：Architect → MaterialSmith → Critic。

用法：
    python scripts/run_pipeline_live.py ["知识点描述"]

会消耗真实配额：一张靶图通常展开 20+ 个槽位，每个槽位至少一次请求。
退出码：0 fully_valid（材料规则全过 + 语义评审通过）；1 有缺口；2 凭据或连接失败。
"""
import argparse
import asyncio
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

from learningdiagnoser.agents.architect import Architect, ArchitectResult, Request
from learningdiagnoser.agents.material_smith import MaterialResult, MaterialSmith
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm

ROOT = Path(__file__).parent.parent
DEFAULT_KNOWLEDGE = "Hybrid 召回与单路向量召回的区别"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="run_pipeline_live", description="真实模型跑 Architect→MaterialSmith→Critic")
    parser.add_argument("knowledge", nargs="?", default=DEFAULT_KNOWLEDGE, help="知识点描述")
    parser.add_argument("--case-id", help="落盘目录名，需与 eval_runs 的 case_id 一致（如 gold_01）")
    parser.add_argument("--out", default="runs", help="run 目录根，默认 runs/")
    return parser


def write_run(out_root: str, case_id: str, arch: ArchitectResult,
              result: MaterialResult) -> Path:
    """把一次真实跑落盘：靶图、材料全集、Critic 报告。评测回填只读 graph.json。"""
    target = Path(out_root) / case_id
    target.mkdir(parents=True, exist_ok=True)
    (target / "graph.json").write_text(
        json.dumps(arch.graph, ensure_ascii=False, indent=2), encoding="utf-8")
    (target / "materials.json").write_text(
        json.dumps([asdict(item) for item in result.materials], ensure_ascii=False, indent=2),
        encoding="utf-8")
    critic = result.critic
    (target / "critic.json").write_text(
        json.dumps({
            "passed": bool(critic and critic.passed),
            "scores": dict(critic.scores) if critic else {},
            "issues": [asdict(issue) for issue in (critic.issues if critic else [])],
            "fully_valid": result.fully_valid,
            "degraded": result.degraded,
            "missing_slots": result.missing_slots,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8")
    return target


async def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")

    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        print(f"无法启动：{exc}（.env 里那一行不能带 #）", file=sys.stderr)
        return 2

    knowledge = args.knowledge
    started = time.monotonic()

    try:
        arch = await Architect(llm).build(
            Request(knowledge=knowledge, learner_profile={"level": "初学"})
        )
        print(f"[Architect] status={arch.status} semantic={arch.semantic_attempts}"
              f" transport={arch.transport_attempts} submodels={len(arch.graph.get('submodels') or [])}")
        for issue in arch.issues:
            print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")

        result = await MaterialSmith(llm).build(arch.graph, {"knowledge": knowledge})
    except LlmError as exc:
        print(f"调用失败：{exc}", file=sys.stderr)
        return 2

    print(f"[MaterialSmith] 槽位={len(result.expected_slots)} 材料={len(result.materials)}"
          f" degraded={len(result.degraded)} missing={len(result.missing_slots)}")
    for slot in result.missing_slots:
        print(f"  缺槽位 {slot}")
    for detail in result.degraded[:8]:
        print(f"  降级 {detail}")
    for issue in result.issues:
        print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")

    critic = result.critic
    if critic is not None:
        scores = " ".join(f"{name}={score:.1f}" for name, score in critic.scores.items())
        print(f"[Critic] passed={critic.passed} {scores}")
        for issue in critic.issues:
            print(f"  {issue.rule}:{issue.code} {issue.path} {issue.message}")

    print(f"[结果] fully_valid={result.fully_valid}"
          f" 耗时={time.monotonic() - started:.1f}s")
    if args.case_id:
        target = write_run(args.out, args.case_id, arch, result)
        print(f"[落盘] {target}（graph.json / materials.json / critic.json）")
    return 0 if result.fully_valid else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
```


#### `scripts/sample_m0.py`

> 类型 `py` ｜ 大小 5.4KB ｜ 行数 143

```python
"""M0 验收第 1 条：20 条抽样，靶图结构合法率 ≥ 95%。

清单 = 金标 10 条 + 新增 10 条（tests/fixtures/m0_samples.json）。
金标里已落盘的 run 直接复用（runs/<case_id>/graph.json），没落盘的与新增的一起
只跑 Architect——抽样测的是「靶图合法率」，不需要展开材料，省配额。

用法：
    python scripts/sample_m0.py [--samples tests/fixtures/m0_samples.json] [--out runs]

退出码：0 至少测了 1 条且无生成失败；1 有 case 生成失败；2 凭据或连接失败。
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path
from typing import Any, Callable

from learningdiagnoser.agents.architect import Architect, Request
from learningdiagnoser.core.env import load_dotenv
from learningdiagnoser.core.exceptions import LlmError
from learningdiagnoser.core.live import DeepSeekLlm
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

ROOT = Path(__file__).parent.parent
GRAPH_FILE = "graph.json"
REJECTED = "rejected"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="sample_m0", description="M0 20 条抽样合法率")
    parser.add_argument("--samples", default=str(ROOT / "tests" / "fixtures" / "m0_samples.json"))
    parser.add_argument("--out", default="runs", help="run 目录根，默认 runs/")
    return parser


def summarize(
    records: list[dict[str, Any]],
    graphs: dict[str, dict[str, Any] | None],
    *,
    validate: Callable[[dict[str, Any]], list[Any]],
) -> str:
    """合法率只数真正测过的（rejected 与没跑成的不进分母），失败逐条归因到 R 规则。"""
    measured = 0
    legal = 0
    unmeasured: list[str] = []
    rejected: list[str] = []
    failures: list[str] = []
    for record in records:
        case_id = str(record.get("case_id") or "?")
        if record.get("expected_class") == REJECTED:
            rejected.append(case_id)
            continue
        graph = graphs.get(case_id)
        if graph is None:
            unmeasured.append(case_id)
            continue
        issues = validate(graph)
        measured += 1
        if issues:
            failures.append(f"  {case_id}: " + "；".join(f"{i.rule}:{i.code}" for i in issues))
        else:
            legal += 1
    lines = [f"样本 {len(records)} 条（rejected {len(rejected)}）",
             f"结构合法率 {legal}/{measured}"
             + (f" = {legal / measured:.2%}" if measured else "（无可统计样本）")]
    if failures:
        lines.append("非法：")
        lines.extend(failures)
    if unmeasured:
        lines.append("未测：" + "、".join(unmeasured))
    return "\n".join(lines)


async def run_missing(todo: list[dict[str, Any]], out_root: str) -> tuple[dict[str, dict[str, Any] | None], list[str]]:
    """只对没有 run 的 case 调 Architect，成功就落盘 graph.json。"""
    graphs: dict[str, dict[str, Any] | None] = {}
    failed: list[str] = []
    added = load_dotenv(ROOT / ".env")
    if added:
        print(f"已从 .env 读取：{', '.join(sorted(added))}")
    try:
        llm = DeepSeekLlm()
    except RuntimeError as exc:
        print(f"无法启动：{exc}（.env 里那一行不能带 #，当前值必须是真实 key）", file=sys.stderr)
        raise SystemExit(2) from exc

    for sample in todo:
        case_id = str(sample["case_id"])
        print(f"=== {case_id} ===", flush=True)
        try:
            result = await Architect(llm).build(
                Request(knowledge=str(sample["knowledge"]), learner_profile={"level": "初学"}))
        except LlmError as exc:
            print(f"  生成失败：{exc}", file=sys.stderr)
            failed.append(case_id)
            graphs[case_id] = None
            continue
        if result.ok and result.graph is not None:
            target = Path(out_root) / case_id
            target.mkdir(parents=True, exist_ok=True)
            (target / GRAPH_FILE).write_text(
                json.dumps(result.graph, ensure_ascii=False, indent=2), encoding="utf-8")
            graphs[case_id] = result.graph
            print(f"  status=ok 落盘 {target / GRAPH_FILE}", flush=True)
        else:
            detail = "；".join(f"{i.rule}:{i.code}" for i in result.issues) or result.status
            print(f"  生成未过校验：{detail}")
            failed.append(case_id)
            graphs[case_id] = None
    return graphs, failed


async def main(argv: list[str]) -> int:
    args = build_parser().parse_args(argv)
    raw = json.loads(Path(args.samples).read_text(encoding="utf-8"))
    records = [r for r in raw if isinstance(r, dict)]
    root = Path(args.out)

    graphs: dict[str, dict[str, Any] | None] = {}
    todo: list[dict[str, Any]] = []
    for record in records:
        path = root / str(record.get("case_id")) / GRAPH_FILE
        if path.is_file():
            graphs[str(record["case_id"])] = json.loads(path.read_text(encoding="utf-8"))
        else:
            todo.append(record)

    failed: list[str] = []
    if todo:
        print(f"已有 run {len(graphs)} 条，待生成 {len(todo)} 条")
        graphs_new, failed = await run_missing(todo, args.out)
        graphs.update(graphs_new)
    else:
        print(f"全部 {len(graphs)} 条都有落盘的 run，直接复用")

    print()
    print(summarize(records, graphs, validate=validate_target_graph))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main(sys.argv[1:])))
```


### 目录 `src/learningdiagnoser`


#### `src/learningdiagnoser/cli.py`

> 类型 `py` ｜ 大小 1.8KB ｜ 行数 61

```python
"""命令行入口：读一份靶图 JSON，跑 R0–R7，逐条打印 Issue。

它是唯一允许 `if __name__ == "__main__"` 的模块（见 tests/test_architecture.py）。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence

from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

EXIT_OK = 0
EXIT_ISSUES = 1
EXIT_UNREADABLE = 2


def format_issue(issue: Issue) -> str:
    """一行一条："R2:negative_empty /path 说明"。"""
    return f"{issue.rule}:{issue.code} {issue.path} {issue.message}"


def load_graph(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("靶图 JSON 的顶层必须是对象")
    return data


def check(path: Path) -> list[Issue]:
    return validate_target_graph(load_graph(path))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="learningdiagnoser", description="学诊 M0 命令行")
    sub = parser.add_subparsers(dest="command", required=True)

    check_cmd = sub.add_parser("check", help="按 R0–R7 校验一份靶图 JSON")
    check_cmd.add_argument("graph", type=Path, help="靶图 JSON 路径")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        issues = check(args.graph)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"无法读取靶图：{exc}", file=sys.stderr)
        return EXIT_UNREADABLE

    for issue in issues:
        print(format_issue(issue))
    return EXIT_ISSUES if issues else EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
```


### 目录 `src/learningdiagnoser/agents`——Agent 模块：智能体定义与协作


#### `src/learningdiagnoser/agents/architect.py`

> 类型 `py` ｜ 大小 10.2KB ｜ 行数 223

```python
"""Architect 三段式：生成 → 校验 → 修复/降级。"""
from __future__ import annotations

import asyncio
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable, cast

from learningdiagnoser.core.config import (
    BACKOFF_BASE_SECONDS,
    MAX_ERRORS_IN_PROMPT,
    settings,
)
from learningdiagnoser.core.exceptions import LlmError, RetryableLlmError
from learningdiagnoser.core.llm import LlmClient
from learningdiagnoser.core.retry import call_with_backoff
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.validators.target_graph_rules import validate_target_graph

MAX_ERROR_MESSAGE_CHARS = 120

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。只输出一个 JSON 对象，不写解释、不包 Markdown 代码块。

必须同时满足以下硬约束（任一条不满足都会被打回重写）：
1. knowledge_class 只能是 concept_only 或 relation_with_context。
2. 子模型数量 1–7，id 唯一。
3. role 只能是 input_concept / output_concept / relation；model_type 只能是 discriminative / associative。
4. concept_only 靶图里不得出现 associative 或 relation 子模型。
5. 每个 discriminative 子模型必须在 output_space 给 concept 与至少一个 negative；负概念不得与 concept 同名。
6. 每个 associative 子模型必须给 relation_type（constant/positive/negative/linear/nonlinear/proportional/inverse）与非空 mediators。
7. role 是子模型在靶图中的位置，不是内容的标签。当 knowledge_class 为 relation_with_context 时，
   必须恰好有一个 role=relation 的子模型，并同时存在 role=input_concept 与 role=output_concept 的子模型；
   deps 必须同时包含 {"from": "<input_concept 的 id>", "to": "<relation 的 id>", "kind": "required"}
   与 {"from": "<output_concept 的 id>", "to": "<relation 的 id>", "kind": "required"} 两条。
8. deps 里 kind 只能是 required 或 soft；deps 不得成环。
9. 每个子模型的 materials_required 必须是数组且必含 verify：
   discriminative 用 ["upper", "lower", "positive", "negative", "contrast", "verify"]；
   associative 用 ["upper", "lower", "factor", "relation", "verify"]。
10. entry 为入度为 0 的子模型 id 列表，exit 为出度为 0 的子模型 id 列表，两者都不能为空。"""

SCHEMA_HINT = """{
 "knowledge_class": "concept_only | relation_with_context",
 "submodels": [{"id": "sm1", "role": "...", "name": "...", "model_type": "...",
   "input_space": {"signal": ["..."], "notes": "..."},
   "output_space": {"concept": "...", "negative": ["..."]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": [],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
   "mastery": {"level": 0, "evidence": []}}],
 "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
 "entry": ["sm1"], "exit": ["sm3"],
 "four_dim": {"origin": "generated", "direction": "bottom_up", "agent": "architect", "reuse": null},
 "status": "draft"
}

完整示例（知识点：召回策略 与 召回率 的关系）：
{"knowledge_class": "relation_with_context",
 "submodels": [
  {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
   "input_space": {"signal": ["是否并行两路召回", "两路结果是否合并后统一排序"], "notes": "两路都要有"},
   "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["单路向量召回"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
   "mastery": {"level": 0, "evidence": []}},
  {"id": "sm2", "role": "output_concept", "name": "召回率", "model_type": "discriminative",
   "input_space": {"signal": ["被召回的文档数 / 库中全部相关文档数"], "notes": "分母是应召回全集"},
   "output_space": {"concept": "召回率", "negative": ["准确率"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["准确率"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"],
   "mastery": {"level": 0, "evidence": []}},
  {"id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
   "input_space": {"signal": ["召回通路数", "topK", "过滤条件严格度"], "notes": "三者可独立变化"},
   "output_space": {"concept": "召回率", "negative": []},
   "mediators": ["topK", "过滤条件严格度", "查询改写质量"], "relation_type": "nonlinear",
   "properties": [], "contrast_set": [],
   "materials_required": ["upper", "lower", "factor", "relation", "verify"],
   "mastery": {"level": 0, "evidence": []}}],
 "deps": [{"from": "sm1", "to": "sm3", "kind": "required"},
          {"from": "sm2", "to": "sm3", "kind": "required"}],
 "entry": ["sm1", "sm2"], "exit": ["sm3"],
 "four_dim": {"origin": "generated", "direction": "bottom_up", "agent": "architect", "reuse": null},
 "status": "draft"}"""


@dataclass
class Request:
    knowledge: str
    learner_profile: dict[str, Any]
    knowledge_class: str = "auto"


@dataclass
class ArchitectResult:
    graph: dict[str, Any]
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
    def __init__(self, llm: LlmClient,
                 *, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep) -> None:
        self._llm = llm
        self._sleep = sleep

    async def build(self, req: Request) -> ArchitectResult:
        transport_total = 0
        issues: list[Issue] = []
        graph: dict[str, Any] | None = None

        for semantic_attempt in range(1, settings.semantic_retries + 2):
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
            semantic_attempts=settings.semantic_retries + 1,
            transport_attempts=transport_total,
            needs_human=need_human,
        )

    async def _call_with_transport_retry(self, user: str) -> tuple[dict[str, Any], int]:
        used = {"n": 0}

        async def once() -> dict[str, Any]:
            used["n"] += 1
            raw = await self._llm.complete_json(
                system=SYSTEM_PROMPT, user=user, schema_hint=SCHEMA_HINT
            )
            return cast(dict[str, Any], json.loads(raw))

        try:
            graph = await call_with_backoff(
                once,
                attempts=settings.transport_attempts,
                base=BACKOFF_BASE_SECONDS,
                retry_on=(TimeoutError, json.JSONDecodeError, RetryableLlmError),
                sleep=self._sleep,
            )
        except (TimeoutError, json.JSONDecodeError, RetryableLlmError) as exc:
            raise LlmError(f"传输层重试耗尽：{exc!r}") from exc
        return graph, used["n"]

    def _user_prompt(self, req: Request, issues: list[Issue]) -> str:
        base: dict[str, Any] = {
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


def degrade(graph: dict[str, Any], issues: list[Issue]) -> tuple[dict[str, Any], list[str], bool]:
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


#### `src/learningdiagnoser/agents/critic.py`

> 类型 `py` ｜ 大小 5.3KB ｜ 行数 115

```python
"""Critic：材料语义评审骨架（六维打分）。

只做「打分 → 判阈值 → 出 C1–C6」这三件事，评审结果由注入的 LlmClient 提供：
M0 阶段用 core.llm.FakeLlm 注入，不调真实模型；六维只认固定键，不接受模型自造维度。
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any

from learningdiagnoser.core.llm import LlmClient
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.schema.material import Material

DEFAULT_THRESHOLD = 3.0

# 维度 → 规则号固定映射；顺序即 C1..C6，改顺序等于改契约
DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("alignment", "C1"),       # 下上对齐
    ("causal", "C2"),          # 因果交代
    ("contrast", "C3"),        # 对比例组是否两个特定例子
    ("abstraction", "C4"),     # 抽象层级匹配
    ("anti_rote", "C5"),       # 是否诱导记言
    ("verify_unseen", "C6"),   # 验证是否测未见
)
DIMENSION_KEYS: tuple[str, ...] = tuple(name for name, _ in DIMENSIONS)

SYSTEM_PROMPT = """你是学习材料质检员。只输出 JSON，不写解释文字。
对六个维度各打 1–5 分，低于 3 分的维度必须说明材料哪里不满足要求。
维度含义：alignment 下上对齐；causal 因果交代；contrast 对比例组是否两个特定例子；
abstraction 抽象层级匹配；anti_rote 是否诱导记言；verify_unseen 验证是否测未见。"""

SCHEMA_HINT = """{"scores": {"alignment": 1-5, "causal": 1-5, "contrast": 1-5,
"abstraction": 1-5, "anti_rote": 1-5, "verify_unseen": 1-5},
"issues": [{"dimension": "维度名", "message": "不给分的理由"}]}"""


@dataclass(frozen=True)
class CriticReport:
    scores: dict[str, float] = field(default_factory=dict)
    issues: list[Issue] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        """任一一维低于阈值就会产生 Issue；没有 Issue 即视为通过。"""
        return not self.issues

    def render(self) -> str:
        lines = [" ".join(f"{name}={score:.1f}" for name, score in self.scores.items())]
        lines.extend(f"{i.rule}:{i.code} {i.path} {i.message}" for i in self.issues)
        lines.append("结论：" + ("通过" if self.passed else "打回"))
        return "\n".join(lines)


class Critic:
    """材料语义评审：拿 LLM 的六维分数，按阈值判通过/打回。"""

    def __init__(self, llm: LlmClient, *, threshold: float = DEFAULT_THRESHOLD) -> None:
        self._llm = llm
        self._threshold = threshold

    async def review(self, graph: dict[str, Any], materials: list[Material]) -> CriticReport:
        """graph 与 materials 只读：payload 里放的是 asdict 副本，原对象不被触碰。"""
        raw = await self._llm.complete_json(
            system=SYSTEM_PROMPT,
            user=self._user_prompt(graph, materials),
            schema_hint=SCHEMA_HINT,
        )
        return self._to_report(json.loads(raw))

    def _user_prompt(self, graph: dict[str, Any], materials: list[Material]) -> str:
        payload = {
            "knowledge_class": graph.get("knowledge_class"),
            # 显式给出待评维度：模型只许在这六个键上打分，注入的替身也靠它回显
            "dimensions": list(DIMENSION_KEYS),
            "submodels": [
                {"id": sub.get("id"), "role": sub.get("role"), "model_type": sub.get("model_type"),
                 "materials_required": sub.get("materials_required")}
                for sub in graph.get("submodels") or []
                if isinstance(sub, dict)
            ],
            # asdict 生成副本：评审不该改动生成侧的 Material 实例
            "materials": [asdict(material) for material in materials],
        }
        return json.dumps(payload, ensure_ascii=False)

    def _to_report(self, payload: Any) -> CriticReport:
        if not isinstance(payload, dict):
            raise ValueError("Critic 输出必须是一个 JSON 对象")
        raw_scores = payload.get("scores")
        given: dict[str, Any] = raw_scores if isinstance(raw_scores, dict) else {}
        comments = {
            str(item.get("dimension")): str(item.get("message", ""))
            for item in (payload.get("issues") or [])
            if isinstance(item, dict) and item.get("dimension")
        }

        scores: dict[str, float] = {}
        issues: list[Issue] = []
        for name, rule in DIMENSIONS:
            raw = given.get(name)
            # bool 是 int 的子类，必须先排除，否则 True 会被当成 1 分
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                scores[name] = 0.0
                issues.append(Issue(rule, "score_missing", f"/scores/{name}",
                                    f"{name} 未给出可用分数，按 0 分计（阈 {self._threshold:.1f}）"))
                continue
            score = float(raw)
            scores[name] = score
            if score < self._threshold:
                detail = f"：{comments[name]}" if comments.get(name) else ""
                issues.append(Issue(rule, "below_threshold", f"/scores/{name}",
                                    f"{name} 得分 {score:.1f} 低于阈值 {self._threshold:.1f}{detail}"))
        return CriticReport(scores=scores, issues=issues)
```


#### `src/learningdiagnoser/agents/material_smith.py`

> 类型 `py` ｜ 大小 12.4KB ｜ 行数 277

```python
"""MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass, field, fields
from typing import Any

from learningdiagnoser.agents.critic import Critic, CriticReport
from learningdiagnoser.core.config import (
    BACKOFF_BASE_SECONDS,
    MAX_ERRORS_IN_PROMPT,
    settings,
)
from learningdiagnoser.core.exceptions import RetryableLlmError
from learningdiagnoser.core.llm import LlmClient
from learningdiagnoser.core.retry import call_with_backoff
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.schema.material import Material
from learningdiagnoser.validators.material_rules import validate_material, validate_materials
from learningdiagnoser.validators.target_graph_rules import check_factor_binding

VERIFY = "verify"

# 每类材料的最少条数：不足这个数，M2 无论如何过不了
MIN_COUNT = {"positive": 3, "negative": 2}
DEFAULT_MIN_COUNT = 1


def min_count(material_type: str) -> int:
    return MIN_COUNT.get(material_type, DEFAULT_MIN_COUNT)


@dataclass(frozen=True)
class Shard:
    """一个槽位 = 一条材料。同一子模型的同类材料按 slot 展开成多片，
    否则「一片只产一条」永远凑不满 M2 的正例 3 / 负例 2。"""

    submodel_id: str
    type: str
    slot: int = 0

    @property
    def material_id(self) -> str:
        return f"mat_{self.submodel_id}_{self.type}_{self.slot + 1}"


@dataclass
class MaterialResult:
    materials: list[Material] = field(default_factory=list)
    degraded: list[str] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)
    expected_slots: list[str] = field(default_factory=list)
    critic: CriticReport | None = None

    @property
    def ok(self) -> bool:
        """逐片层面：没有兜底材料、没有分片异常。"""
        return not self.degraded

    @property
    def missing_slots(self) -> list[str]:
        """必填槽位里没能拿到 generated 材料的那些（模板兜底、分片异常都算缺）。"""
        generated = {m.material_id for m in self.materials if m.source == "generated"}
        return [slot for slot in self.expected_slots if slot not in generated]

    @property
    def fully_valid(self) -> bool:
        """整套层面：无 Issue、必填槽位全拿到 generated 材料，且语义评审通过。

        `ok` 只反映逐片结果，不反映整套齐全；`issues` 只放 M 规则，C 规则在 `critic` 里，
        两者分开存，避免「规则全过但语义没眼看」被静默放行。
        """
        return (bool(self.expected_slots) and not self.issues and not self.missing_slots
                and self.critic is not None and self.critic.passed)


def plan_explain_shards(graph: dict[str, Any]) -> list[Shard]:
    """阶段一：除 verify 外的全部材料，按 MIN_COUNT 展开成多槽位。"""
    shards: list[Shard] = []
    for sub in graph.get("submodels") or []:
        for t in sub.get("materials_required") or []:
            if t == VERIFY:
                continue
            for slot in range(min_count(t)):
                shards.append(Shard(sub["id"], t, slot))
    return shards


def plan_verify_shards(graph: dict[str, Any]) -> list[Shard]:
    """阶段二：只出 verify，输入依赖阶段一的产物标题。"""
    shards: list[Shard] = []
    for sub in graph.get("submodels") or []:
        if VERIFY not in (sub.get("materials_required") or []):
            continue
        for slot in range(min_count(VERIFY)):
            shards.append(Shard(sub["id"], VERIFY, slot))
    return shards


def summarize_for_verify(materials: list[Material]) -> dict[str, list[str]]:
    """只传标题与类型，不传正文。"""
    out: dict[str, list[str]] = {}
    for m in materials:
        out.setdefault(m.submodel_id, []).append(f"{m.type}:{m.title}")
    return out


_MATERIAL_FIELDS = {f.name for f in fields(Material)}


def parse_material(raw: str) -> Material:
    """只取 schema 内的字段：模型多给一个键不该把整片打成异常。"""
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("单个材料必须是 JSON 对象")
    return Material(**{k: v for k, v in data.items() if k in _MATERIAL_FIELDS})


class MaterialSmith:
    def __init__(self, llm: LlmClient, *, critic: Critic | None = None) -> None:
        self._llm = llm
        # 默认用同一个客户端做语义评审；需要单独打分器时直接注入
        self._critic = critic if critic is not None else Critic(llm)

    async def build(self, graph: dict[str, Any], diagnosis: dict[str, Any]) -> MaterialResult:
        result = MaterialResult()
        sem = asyncio.Semaphore(settings.max_concurrency)

        stage1_shards = plan_explain_shards(graph)
        stage1 = await asyncio.gather(
            *[self._make(graph, diagnosis, s, sem) for s in stage1_shards],
            return_exceptions=True,
        )
        explain = self._collect(result, stage1_shards, stage1)

        stage2_shards = plan_verify_shards(graph)
        hints = summarize_for_verify(explain)
        stage2 = await asyncio.gather(
            *[self._make(graph, diagnosis, s, sem, hints) for s in stage2_shards],
            return_exceptions=True,
        )
        self._collect(result, stage2_shards, stage2)

        result.expected_slots = [s.material_id for s in stage1_shards + stage2_shards]
        # M1 / M2 / M8 只有拿到整组材料才判得了，必须在这里补一次
        result.issues = validate_materials(graph, result.materials)
        # 四道闸门的第三道：规则只能证伪结构，语义得由 Critic 打分
        result.critic = await self._critic.review(graph, result.materials)
        return result

    def _collect(self, result: MaterialResult, shards: list[Shard],
                 outcomes: list[Any]) -> list[Material]:
        kept: list[Material] = []
        for shard, outcome in zip(shards, outcomes):
            if isinstance(outcome, Exception):
                result.degraded.append(
                    f"{shard.submodel_id}/{shard.type}/{shard.slot + 1}: {outcome!r}"
                )
                continue
            if outcome.source == "template":
                result.degraded.append(f"{shard.submodel_id}/{shard.type}/{shard.slot + 1}: 模板兜底")
            result.materials.append(outcome)
            if outcome.type != VERIFY:
                kept.append(outcome)
        return kept

    async def _make(
        self, graph: dict[str, Any], diagnosis: dict[str, Any], shard: Shard,
        sem: asyncio.Semaphore, hints: dict[str, list[str]] | None = None,
    ) -> Material:
        issues: list[Issue] = []
        for _attempt in range(1, settings.semantic_retries + 2):
            user = self._user_prompt(graph, diagnosis, shard, issues, hints)

            async def once() -> str:
                return await self._llm.complete_json(
                    system=SYSTEM_PROMPT, user=user, schema_hint=MATERIAL_SCHEMA_HINT
                )

            async with sem:
                # 限流/网关错误在分片层重发；语义重试只管「材料不合法」，两者不混用
                raw = await asyncio.wait_for(
                    call_with_backoff(
                        once,
                        attempts=settings.transport_attempts,
                        base=BACKOFF_BASE_SECONDS,
                        retry_on=(TimeoutError, RetryableLlmError),
                    ),
                    timeout=settings.shard_timeout_s,
                )
            material = parse_material(raw)
            # 槽位由编排决定，不让模型自己编号（否则多槽位很容易撞车）
            material.material_id = shard.material_id
            issues = validate_material(graph, material)
            if material.type == "factor":
                issues += check_factor_binding(graph, material.__dict__)
            if not issues:
                return material
        return template_fallback(shard, issues)

    def _user_prompt(self, graph: dict[str, Any], diagnosis: dict[str, Any], shard: Shard,
                     issues: list[Issue], hints: dict[str, list[str]] | None) -> str:
        sub = next(s for s in graph["submodels"] if s["id"] == shard.submodel_id)
        payload: dict[str, Any] = {
            "submodel": sub,
            "diagnosis": diagnosis,
            "material_type": shard.type,
            "slot": shard.slot,
            "material_id": shard.material_id,
        }
        if hints:
            payload["existing_examples"] = hints.get(shard.submodel_id, [])
            payload["instruction"] = "生成未见情境的验证材料，不得复用已有例子的场景"
        if issues:
            payload["previous_errors"] = [
                {"rule": i.rule, "code": i.code, "path": i.path, "message": i.message}
                for i in issues[:MAX_ERRORS_IN_PROMPT]
            ]
        return json.dumps(payload, ensure_ascii=False)


SYSTEM_PROMPT = """你是学习材料生成器。只输出一个材料对象的 JSON，不写解释、不包代码块。

硬约束（任一条不满足都会被重写）：
1. type 只能是请求里的 material_type；material_id 与 submodel_id 照请求原样填。
2. positive：content 必须逐字包含子模型 output_space.concept，并给具体现象，不得只写概念名。
3. negative：content 必须写成「现象 b 不是 <靶图负概念>」，且必须逐字引用请求里 negatives 中的至少一个。
4. contrast：align.lower_refs 必须恰含 2 个已有例子的 material_id（一个 positive、一个 negative）。
5. causal：positive/negative/contrast/lower/relation 必须给 {"cause": "...", "effect": "..."} 且两者非空；
   cause 写「因何满足判据」，effect 写「因此归入或推出什么」，不能只陈述相关性。
6. relation：relation_type 必须与请求里的 relation_type 原文一致（不得自创），content 要写出方向关键词：
   constant=不变/恒定；positive=正相关/上升/增加；negative=负相关/下降/减少；
   linear=线性；nonlinear=非线性/边际递减/饱和；proportional=正比；inverse=反比。
7. factor：variables 取请求里 mediators 的子集且至少 1 个，content 写出「输入→中介→输出」。
8. verify：给一个未见场景并要求推测输出；不得复用已有例子的措辞，与任一例子高度相似即打回。
9. upper：写可作为判别依据的条件（满足什么就能归类）。
10. lower：给一个具体现象，并说明它因何归入该概念。"""

MATERIAL_SCHEMA_HINT = """{
 "material_id": "mat_sm1_positive_1",
 "submodel_id": "sm1",
 "type": "positive",
 "title": "正例 1：两路召回合并排序",
 "content": "某电商搜索同时跑向量与关键词两路召回，再把两路结果合并统一排序，这属于 Hybrid 召回。",
 "align": {},
 "causal": {"cause": "两路召回并存且结果融合排序", "effect": "归入 Hybrid 召回"},
 "variables": [],
 "relation_type": null
}
factor 才填 variables；relation 才填 relation_type；contrast 用 align.lower_refs 给两个已有 material_id。"""


def template_fallback(shard: Shard, issues: list[Issue]) -> Material:
    """兜底材料：可用但显式标注未通过校验，绝不冒充 generated。"""
    return Material(
        material_id=f"tpl_{shard.submodel_id}_{shard.type}_{shard.slot + 1}",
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


### 目录 `src/learningdiagnoser/core`——核心层：主流程、编排、公共逻辑


#### `src/learningdiagnoser/core/config.py`

> 类型 `py` ｜ 大小 2.0KB ｜ 行数 53

```python
"""运行配置：默认值只写一处，代码里不再出现散落的魔法数。"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Mapping

ENV_PREFIX = "LD_"

# 两个 agent 回灌上一轮 Issue 时的展示上限：同一条契约只能写一处
MAX_ERRORS_IN_PROMPT = 20

# 传输重试的退避基数（秒）：第 n 次等待 base * 2**(n-1)
BACKOFF_BASE_SECONDS = 0.5


@dataclass(frozen=True)
class Settings:
    model: str = "deepseek-v3"
    max_concurrency: int = 6
    shard_timeout_s: float = 30.0
    semantic_retries: int = 2
    transport_attempts: int = 3

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        """从环境变量覆盖默认值；键名统一带 LD_ 前缀。"""
        source = os.environ if env is None else env
        return cls(
            model=source.get(f"{ENV_PREFIX}MODEL", cls.model),
            max_concurrency=int(source.get(f"{ENV_PREFIX}MAX_CONCURRENCY", cls.max_concurrency)),
            shard_timeout_s=float(source.get(f"{ENV_PREFIX}SHARD_TIMEOUT_S", cls.shard_timeout_s)),
            semantic_retries=int(source.get(f"{ENV_PREFIX}SEMANTIC_RETRIES", cls.semantic_retries)),
            transport_attempts=int(source.get(f"{ENV_PREFIX}TRANSPORT_ATTEMPTS", cls.transport_attempts)),
        )


settings = Settings.from_env()

# ===== 大模型 API =====
# 凭据只从环境变量读：仓库里不留密钥，缺了直接报错，绝不回退到写死的默认值
API_KEY_ENV = "DEEPSEEK_API_KEY"
DEEPSEEK_BASE_URL = os.environ.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
DEEPSEEK_MODEL_CHAT = os.environ.get("DEEPSEEK_MODEL_CHAT", "deepseek-chat")
DEEPSEEK_MODEL_CODER = os.environ.get("DEEPSEEK_MODEL_CODER", "deepseek-coder")


def api_key() -> str:
    """取 DeepSeek API Key；未配置就抛错——宁可启动失败，也不用仓库里的默认值。"""
    key = os.environ.get(API_KEY_ENV, "").strip()
    if not key:
        raise RuntimeError(f"未设置环境变量 {API_KEY_ENV}")
    return key
```


#### `src/learningdiagnoser/core/env.py`

> 类型 `py` ｜ 大小 1.4KB ｜ 行数 40

```python
"""极简 .env 读取：本地开发放凭据用，不引第三方依赖。

为什么不自动加载：测试要断言「没有凭据就必须报错」，若 config 一导入就读 .env，
本机存在 .env 时这条断言会失真。由入口（scripts / cli）显式调用 load_dotenv()。
"""
from __future__ import annotations

import os
from pathlib import Path

DEFAULT_PATH = Path(".env")


def parse_dotenv(text: str) -> dict[str, str]:
    """解析 KEY=VALUE；忽略空行、# 注释与不含 = 的行，去掉成对引号。"""
    pairs: dict[str, str] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip()
        if not name:
            continue
        pairs[name] = value.strip().strip('"').strip("'")
    return pairs


def load_dotenv(path: str | Path = DEFAULT_PATH) -> dict[str, str]:
    """把 .env 灌进 os.environ；已存在的键不覆盖，返回本次真正新增的键值。"""
    target = Path(path)
    if not target.is_file():
        return {}
    added: dict[str, str] = {}
    for name, value in parse_dotenv(target.read_text(encoding="utf-8")).items():
        if name in os.environ:
            continue
        os.environ[name] = value
        added[name] = value
    return added
```


#### `src/learningdiagnoser/core/exceptions.py`

> 类型 `py` ｜ 大小 1.0KB ｜ 行数 31

```python
"""核心异常：全系统共用的错误类型，不依赖任何上层模块。"""
from __future__ import annotations

from typing import Sequence


class EduError(Exception):
    """本系统所有业务异常的基类。"""


class LlmError(EduError):
    """LLM 调用失败：传输重试耗尽、输出无法解析等。"""


class RetryableLlmError(LlmError):
    """可重试的传输层错误：限流、网关错误、连接被重置。

    单独成类是为了让 call_with_backoff 的 retry_on 能只重试「重发有意义」的失败：
    401/403 这类认证错误重试一万次也是错的，不该被吞进去。
    """


class ValidationFailed(EduError):
    """结构化校验未通过，携带 Issue 列表供上层回灌修复或打回重生成。

    issues 的元素由上层（schema.Issue）提供；core 不导入 schema，避免反向依赖。
    """

    def __init__(self, issues: Sequence[object]) -> None:
        self.issues = list(issues)
        super().__init__(f"校验未通过：{len(self.issues)} 条问题")
```


#### `src/learningdiagnoser/core/live.py`

> 类型 `py` ｜ 大小 4.6KB ｜ 行数 109

```python
"""真实 LLM 客户端：DeepSeek 的 OpenAI 兼容 chat/completions。

只用标准库（urllib + asyncio.to_thread），不引第三方依赖；
凭据从环境变量读（core.config.api_key），源码与仓库里不留 key。
transport 可注入，因此测试能在不联网的前提下验证请求形状与错误映射。
"""
from __future__ import annotations

import asyncio
import json
import socket
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping
from typing import Any

from learningdiagnoser.core.config import (
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL_CHAT,
    api_key,
)
from learningdiagnoser.core.exceptions import LlmError, RetryableLlmError

# 这些状态码重发有意义（限流/网关/容量），其余 4xx 重发只会白烧配额
RETRYABLE_STATUS = frozenset({408, 409, 425, 429, 500, 502, 503, 504})

# (url, headers, body, timeout) -> (status, text)
Transport = Callable[[str, Mapping[str, str], bytes, float], tuple[int, str]]


def urllib_post(url: str, headers: Mapping[str, str], body: bytes, timeout: float) -> tuple[int, str]:
    """默认传输层：HTTP 错误码也当正常返回（交给上层判），超时/连接失败才抛。"""
    request = urllib.request.Request(url, data=body, headers=dict(headers), method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return int(response.status), response.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:      # 401/429/500 也带响应体，别丢掉诊断信息
        return int(exc.code), exc.read().decode("utf-8", "replace")


class DeepSeekLlm:
    """把 (system, user, schema_hint) 变成一次 JSON 模式对话，返回 content 字符串。"""

    def __init__(
        self,
        *,
        model: str | None = None,
        base_url: str | None = None,
        timeout_s: float = 60.0,
        transport: Transport | None = None,
        key: str | None = None,
    ) -> None:
        # 缺 key 就在构造时报错：宁可启动失败，也不要跑到一半才发现
        self._key = key if key is not None else api_key()
        self._model = model or DEEPSEEK_MODEL_CHAT
        self._base_url = (base_url or DEEPSEEK_BASE_URL).rstrip("/")
        self._timeout_s = timeout_s
        self._transport = transport or urllib_post

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        payload: dict[str, Any] = {
            "model": self._model,
            "messages": [
                {"role": "system", "content": f"{system}\n\n只输出 JSON，形状：{schema_hint}"},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2,
        }
        headers = {
            "Authorization": f"Bearer {self._key}",
            "Content-Type": "application/json",
        }
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        try:
            status, text = await asyncio.to_thread(
                self._transport, f"{self._base_url}/chat/completions", headers, body, self._timeout_s
            )
        except (TimeoutError, socket.timeout) as exc:
            # 交给 Architect 的传输重试：TimeoutError 是它显式重试的异常
            raise TimeoutError(f"DeepSeek 超时（{self._timeout_s}s）") from exc
        except urllib.error.URLError as exc:
            # 连接被重置、DNS 抖动：属于可重试范畴，交给退避重试
            raise RetryableLlmError(f"DeepSeek 连接失败：{exc.reason}") from exc

        if status in RETRYABLE_STATUS:
            raise RetryableLlmError(f"DeepSeek 返回 HTTP {status}（可重试）：{text[:200]}")
        if status != 200:
            # 认证/参数错误：重试无意义，直接失败
            raise LlmError(f"DeepSeek 返回 HTTP {status}：{text[:200]}")
        return extract_content(text)


def extract_content(raw: str) -> str:
    """从 chat/completions 响应里取 message.content；形状不对就报错，不猜。"""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise LlmError(f"DeepSeek 响应不是 JSON：{exc}") from exc
    choices = data.get("choices") if isinstance(data, dict) else None
    if not isinstance(choices, list) or not choices:
        raise LlmError("DeepSeek 响应缺少 choices")
    first = choices[0]
    message = first.get("message") if isinstance(first, dict) else None
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str):
        raise LlmError("DeepSeek 响应缺少 message.content")
    return content
```


#### `src/learningdiagnoser/core/llm.py`

> 类型 `py` ｜ 大小 6.7KB ｜ 行数 169

```python
"""LLM 客户端协议与测试替身：所有 Agent 共用这一份定义。"""
from __future__ import annotations

import asyncio
import json
from typing import Any, Iterable, Protocol, Sequence


class LlmClient(Protocol):
    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        ...


# 关系材料的措辞必须含 M7 认的方向关键词，否则夹具自己就过不了规则
_RELATION_TEXT = {
    "constant": "恒定不变，不随输入变化",
    "positive": "正相关，随输入上升而上升",
    "negative": "负相关，随输入上升而下降",
    "linear": "线性关系，等幅变化",
    "nonlinear": "非线性关系，边际递减并趋于饱和",
    "proportional": "成正比",
    "inverse": "成反比",
}


def _material_payload(body: dict[str, Any]) -> str:
    """按请求里的子模型 + 槽位造一份能过 M1–M8 的最小材料，供 fan-out 编排测试使用。"""
    sub = body["submodel"]
    sid = str(sub.get("id"))
    mtype = str(body["material_type"])
    slot = int(body.get("slot", 0))
    n = slot + 1
    space = sub.get("output_space") or {}
    concept = (space.get("concept") or "").strip() or sid
    negatives = [x for x in (space.get("negative") or []) if isinstance(x, str)]
    rival = negatives[0] if negatives else "其他概念"
    signals = [x for x in ((sub.get("input_space") or {}).get("signal") or [])
               if isinstance(x, str)]
    mediators = [x for x in (sub.get("mediators") or []) if isinstance(x, str)]
    causal = {"cause": f"现象满足第 {n} 条判据", "effect": f"归入 {concept}"}

    content = f"{mtype} 第 {n} 条：关于 {concept} 的材料。"
    align: dict[str, Any] = {}
    variables: list[str] = []
    relation_type: str | None = None
    causal_out: dict[str, Any] | None = None

    if mtype == "positive":
        content, causal_out = f"现象 {n} 是 {concept}", causal
    elif mtype == "negative":
        content, causal_out = f"现象 {n} 不是 {rival}", causal
    elif mtype == "lower":
        content = f"现象 {n}：{concept} 与 {rival} 在同一情境下的差异维度是通路数。"
        causal_out = causal
    elif mtype == "contrast":
        content = f"对比例组：{concept} 与 {rival} 在同一查询下不同，差异维度是通路数。"
        align = {"lower_refs": [f"mat_{sid}_positive_1", f"mat_{sid}_negative_1"]}
        causal_out = causal
    elif mtype == "factor":
        variables = list(mediators)
        content = (f"输入：{'、'.join(signals) or '输入变量'}；"
                   f"输出：{concept}；中介：{'、'.join(variables) or '无'}")
    elif mtype == "relation":
        relation_type = sub.get("relation_type")
        content = (f"{_RELATION_TEXT.get(str(relation_type), '关系类型明确')}："
                   f"输入变化时 {concept} 随之变化。")
        causal_out = causal
    elif mtype == "verify":
        content = f"未见场景 {n}：换一个全新业务场景，{concept} 会怎么变？"
    elif mtype == "property":
        content = f"{concept} 必然具有该性质：只作用于候选集。"
    elif mtype == "upper":
        content = f"判据 {n}：满足「{concept}」的成立条件时，即可据此归类。"

    return json.dumps(
        {
            "material_id": str(body.get("material_id") or f"mat_{sid}_{mtype}_{n}"),
            "submodel_id": sid,
            "type": mtype,
            "title": f"{mtype} {n}:{sid}",
            "content": content,
            "align": align,
            "causal": causal_out,
            "variables": variables,
            "relation_type": relation_type,
        },
        ensure_ascii=False,
    )


DEFAULT_REVIEW_SCORE = 4.0


def _review_payload(body: dict[str, Any], overrides: dict[str, float]) -> str:
    """评审请求的回显：维度名由调用方在 prompt 里给出，core 因此不必认识 agents.critic。"""
    dims = [str(name) for name in (body.get("dimensions") or [])] or list(overrides)
    return json.dumps(
        {"scores": {name: overrides.get(name, DEFAULT_REVIEW_SCORE) for name in dims}},
        ensure_ascii=False,
    )


class FakeLlm:
    """测试替身，三种取数模式：

    - 队列模式：传了 payloads 就按顺序返回；队列见底后再被调用即 AssertionError，
      用来抓「调用次数超出预期」。
    - 评审回显：请求里带 materials 时，按请求给出的维度名回显分数（默认 4.0，
      可用 review_scores 逐维压低），供 Critic 与材料流水线联调。
    - 材料回显：按请求里的 submodel / material_type 造一份材料，
      供 MaterialSmith 这类 fan-out 编排测试使用。

    无论哪种模式都记录 calls（原始 user 串 + 解析后的字段）、统计 inflight / peak，
    并支持 delay、fail_on（按 "submodel_id/type" 注入失败）。
    """

    def __init__(
        self,
        payloads: Sequence[str] | None = None,
        *,
        delay: float = 0.01,
        fail_on: Iterable[str] = (),
        review_scores: dict[str, float] | None = None,
    ) -> None:
        self.payloads = list(payloads or [])
        self.delay = delay
        self.fail_on = set(fail_on)
        self.review_scores = dict(review_scores or {})
        self.calls: list[dict[str, Any]] = []
        self.inflight = 0
        self.peak = 0

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        body = _parse_body(user)
        record: dict[str, Any] = {"system": system, "schema_hint": schema_hint, "user": user}
        record.update(body)
        self.calls.append(record)
        self.inflight += 1
        self.peak = max(self.peak, self.inflight)
        try:
            if self.delay:
                await asyncio.sleep(self.delay)
            shard = _shard_key(body)
            if shard is not None and shard in self.fail_on:
                raise RuntimeError("模型超时")
            if self.payloads:
                return self.payloads.pop(0)
            if "materials" in body:          # 评审请求：按维度回显分数
                return _review_payload(body, self.review_scores)
            if shard is not None:
                return _material_payload(body)
            raise AssertionError("FakeLlm 调用次数超出预期")
        finally:
            self.inflight -= 1


def _parse_body(user: str) -> dict[str, Any]:
    try:
        body = json.loads(user)
    except json.JSONDecodeError:
        return {}
    return body if isinstance(body, dict) else {}


def _shard_key(body: dict[str, Any]) -> str | None:
    sub, mtype = body.get("submodel"), body.get("material_type")
    if isinstance(sub, dict) and isinstance(mtype, str):
        return f"{sub.get('id')}/{mtype}"
    return None
```


#### `src/learningdiagnoser/core/logging.py`

> 类型 `py` ｜ 大小 1.5KB ｜ 行数 44

```python
"""JSON 结构化日志：每条日志固定 level / logger / msg / extra_fields 四个字段。"""
from __future__ import annotations

import json
import logging
import sys

LOGGER_NAMESPACE = "learningdiagnoser"
_HANDLER_MARK = "_learningdiagnoser_json_handler"


class JsonFormatter(logging.Formatter):
    """把 LogRecord 压成单行 JSON，便于后续直接入库或喂给 trace。"""

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "extra_fields": getattr(record, "extra_fields", {}),
        }
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False, default=str)


def _ensure_handler(logger: logging.Logger) -> None:
    for handler in logger.handlers:
        if getattr(handler, _HANDLER_MARK, False):
            return
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(JsonFormatter())
    setattr(handler, _HANDLER_MARK, True)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def get_logger(name: str) -> logging.Logger:
    """取带 JSON handler 的 logger；name 自动挂在 learningdiagnoser 命名空间下。"""
    full_name = name if name.startswith(LOGGER_NAMESPACE) else f"{LOGGER_NAMESPACE}.{name}"
    logger = logging.getLogger(full_name)
    _ensure_handler(logger)
    return logger
```


#### `src/learningdiagnoser/core/retry.py`

> 类型 `py` ｜ 大小 1.2KB ｜ 行数 35

```python
"""指数退避重试：只管「重试几次、间隔多久」，不做任何业务判断。"""
from __future__ import annotations

import asyncio
from typing import Awaitable, Callable, TypeVar, Union

T = TypeVar("T")
ExceptionTypes = Union[type[BaseException], tuple[type[BaseException], ...]]


async def call_with_backoff(
    fn: Callable[[], Awaitable[T]],
    *,
    attempts: int,
    base: float = 0.5,
    retry_on: ExceptionTypes = Exception,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> T:
    """最多调 attempts 次；命中 retry_on 就等待 base * 2**(n-1) 后重试。

    重试耗尽时抛出最后一个异常，由调用方决定包成哪种业务错误。
    """
    retryable = retry_on if isinstance(retry_on, tuple) else (retry_on,)
    last: BaseException | None = None
    for attempt in range(1, attempts + 1):
        try:
            return await fn()
        except BaseException as exc:  # noqa: BLE001 — 是否重试由 retry_on 决定
            if not isinstance(exc, retryable):
                raise
            last = exc
            if attempt < attempts:
                await sleep(base * 2 ** (attempt - 1))
    assert last is not None, "attempts 必须为正整数"
    raise last
```


### 目录 `src/learningdiagnoser/eval`——评测：基准与效果评估


#### `src/learningdiagnoser/eval/backfill.py`

> 类型 `py` ｜ 大小 4.0KB ｜ 行数 108

```python
"""把真实跑出来的靶图回填进 eval_runs，并把 legal 从手填常量变成实算值。

纯函数：不读配置、不联网、不改输入 records。校验器由调用方注入——
eval 层只允许依赖 core/schema，不能直接 import validators。
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from learningdiagnoser.schema.issue import Issue

# (graph) -> Issue 列表；实际调用时传 validators.target_graph_rules.validate_target_graph
Validator = Callable[[dict[str, Any]], list[Issue]]

GRAPH_FILE = "graph.json"
REJECTED = "rejected"
UNMEASURED = None


@dataclass
class BackfillResult:
    records: list[dict[str, Any]] = field(default_factory=list)
    filled: list[str] = field(default_factory=list)          # 回填并实算了 legal
    unmeasured: list[str] = field(default_factory=list)      # 没跑过，legal 置 null
    skipped_rejected: list[str] = field(default_factory=list)
    unmatched_runs: list[str] = field(default_factory=list)  # 有 runs 目录但记录里没有
    n_legal: int = 0

    @property
    def legal_rate(self) -> float | None:
        return self.n_legal / len(self.filled) if self.filled else None

    def render(self) -> str:
        lines = [
            f"回填 {len(self.filled)} 条，未测量 {len(self.unmeasured)} 条，"
            f"rejected 跳过 {len(self.skipped_rejected)} 条",
        ]
        if self.legal_rate is not None:
            lines.append(f"实测结构合法率 {self.legal_rate:.2%}（{self.n_legal}/{len(self.filled)}）")
        else:
            lines.append("实测结构合法率 无法计算（没有任何 run 目录）")
        if self.unmeasured:
            lines.append("未测量：" + "、".join(self.unmeasured))
        if self.unmatched_runs:
            lines.append("无对应记录的 run：" + "、".join(self.unmatched_runs))
        return "\n".join(lines)


def load_graph(runs_dir: str | Path, case_id: str) -> dict[str, Any] | None:
    path = Path(runs_dir) / case_id / GRAPH_FILE
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} 的顶层必须是对象")
    return data


def _issue_payload(issue: Issue) -> dict[str, str]:
    return {"rule": issue.rule, "code": issue.code, "path": issue.path, "message": issue.message}


def backfill(
    records: list[dict[str, Any]],
    runs_dir: str | Path,
    *,
    validate: Validator,
) -> BackfillResult:
    """按 case_id 回填 architect_graph / rule_issues / legal。

    没跑过的 case：architect_graph 与 legal 都置 null——「没测」和「不合法」必须能区分开，
    否则 legal_rate 会把没跑过的样本当成失败样本压低。
    """
    result = BackfillResult()
    root = Path(runs_dir)
    present = {p.name for p in root.iterdir() if (p / GRAPH_FILE).is_file()} if root.is_dir() else set()
    seen: set[str] = set()

    for record in records:
        item = dict(record)          # 只替换顶层字段，嵌套的 labels_a/labels_b 共享引用且不被修改
        result.records.append(item)
        case_id = str(item.get("case_id") or "")
        seen.add(case_id)

        if item.get("expected_class") == REJECTED:
            result.skipped_rejected.append(case_id)
            continue

        graph = load_graph(root, case_id)
        if graph is None:
            item["architect_graph"] = None
            item["rule_issues"] = None
            item["legal"] = UNMEASURED
            result.unmeasured.append(case_id)
            continue

        issues = validate(graph)
        item["architect_graph"] = graph
        item["rule_issues"] = [_issue_payload(issue) for issue in issues]
        item["legal"] = not issues
        result.filled.append(case_id)
        result.n_legal += 1 if not issues else 0

    result.unmatched_runs = sorted(present - seen)
    return result
```


#### `src/learningdiagnoser/eval/labels.py`

> 类型 `py` ｜ 大小 3.2KB ｜ 行数 79

```python
"""第二标注者的格式校验：真人填完之后，先确认「能算」再谈「算得对」。

不产生任何分数，只回答三个问题：谁还没填、谁填了但格式非法、还差几条才能算 κ。
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

DIMENSIONS = ("D1", "D2", "D3", "D4")
VALID_SCORES = frozenset({1, 2, 3, 4, 5})
NOT_APPLICABLE = "n/a"
REJECTED = "rejected"


def label_problems(labels: object) -> list[str]:
    """校验一份标注：四个维度齐全，取值只能是 1–5 或 n/a。"""
    if not isinstance(labels, dict):
        return ["标注必须是对象"]
    problems = [f"缺 {dim}" for dim in DIMENSIONS if dim not in labels]
    for dim in DIMENSIONS:
        if dim not in labels:
            continue
        value: object = labels[dim]
        if value == NOT_APPLICABLE:
            continue
        # bool 是 int 子类，True 会被当成 1 分，必须排除
        if isinstance(value, bool) or not isinstance(value, int) or value not in VALID_SCORES:
            problems.append(f"{dim}={value!r} 非法（应为 1–5 或 n/a）")
    return problems


@dataclass
class AnnotationStatus:
    expected: list[str] = field(default_factory=list)          # 需要第二标注的样本
    annotated: list[str] = field(default_factory=list)         # 已填且格式合法
    missing: list[str] = field(default_factory=list)           # 还没填 labels_b
    invalid: dict[str, list[str]] = field(default_factory=dict)  # edge: case_id -> 问题

    @property
    def ready(self) -> bool:
        """只有「该填的全填了、且全合法」才算能算 κ。"""
        return bool(self.expected) and not self.missing and not self.invalid

    def render(self) -> str:
        done = len(self.annotated)
        total = len(self.expected)
        lines = [f"第二标注者完成度 {done}/{total}"
                 f"（缺 {len(self.missing)}，非法 {len(self.invalid)}）"]
        if self.missing:
            lines.append("待填：" + "、".join(self.missing))
        for case_id, problems in self.invalid.items():
            lines.append(f"非法：{case_id} -> " + "；".join(problems))
        lines.append("结论：" + ("可以计算 κ" if self.ready else "还不能计算 κ，先把上面的补齐"))
        return "\n".join(lines)


def annotation_status(records: list[dict[str, Any]], *, column: str = "labels_b") -> AnnotationStatus:
    """rejected 样本没有靶图，不参与一致性统计，也不要求标注。

    column 用于分别统计两遍标注的完成度：第一遍 labels_a、第二遍 labels_b——
    两列都填满且合法，metrics 才能算 κ。
    """
    status = AnnotationStatus()
    for record in records:
        case_id = str(record.get("case_id") or "?")
        if record.get("expected_class") == REJECTED:
            continue
        status.expected.append(case_id)
        labels = record.get(column)
        if not labels:
            status.missing.append(case_id)
            continue
        problems = label_problems(labels)
        if problems:
            status.invalid[case_id] = problems
            continue
        status.annotated.append(case_id)
    return status
```


#### `src/learningdiagnoser/eval/metrics.py`

> 类型 `py` ｜ 大小 6.7KB ｜ 行数 164

```python
"""M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。"""
from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Sequence

DIMS = ("D1", "D2", "D3", "D4")
LEGAL_RATE_TARGET = 0.95
KAPPA_TARGET = 0.60
D1D3_AGREEMENT_TARGET = 0.80


def to_level(score: int | str | None) -> str:
    """分数折成三档再算 κ：避免 1–5 分被当成连续量虚抬一致性。"""
    if score is None or score == "n/a":
        return "na"
    s = int(score)
    return "low" if s <= 2 else ("mid" if s == 3 else "high")


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    n = len(a)
    if n == 0 or n != len(b):
        return None
    if len(set(a)) == 1 or len(set(b)) == 1:
        return None          # 单列零方差：p_e ≡ p_o 恒成立，κ 恒为 0 且无解释力，不能报 0 误导
    labels = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    if pe == 1.0:
        return None          # 全部落在同一档，κ 无定义，不能报 1.0
    return (po - pe) / (1 - pe)


def scored_records(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """剔除 rejected：它们没有靶图，不进合法率分母，也不参与一致性统计。"""
    return [r for r in records if r.get("expected_class") != "rejected"]


def unannotated_cases(records: list[dict[str, Any]]) -> list[str]:
    """scored 里缺 labels_b 的样本：κ 与一致率算不出的直接原因，得点名才能补。"""
    return [str(r.get("case_id") or "?") for r in scored_records(records) if not r.get("labels_b")]


def legal_rate(records: list[dict[str, Any]]) -> float | None:
    """只统计真正测过的样本：legal 为 None 表示没跑过，既不算合法也不算非法。"""
    scored = [r for r in scored_records(records) if r.get("legal") is not None]
    if not scored:
        return None
    return sum(1 for r in scored if r.get("legal")) / len(scored)


def agreement_rate(records: list[dict[str, Any]], dims: tuple[str, ...] = ("D1", "D3"),
                   tol: int = 1) -> float | None:
    scored = scored_records(records)
    if not scored:
        return None
    if not all(r.get("labels_a") and r.get("labels_b") for r in scored):
        return None      # 缺第二标注者就整体不给数，绝不拿子集凑一个好看的百分比
    pairs = []
    for r in scored:
        a, b = r["labels_a"], r["labels_b"]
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
    unannotated: list[str] = field(default_factory=list)
    n_unmeasured: int = 0
    zero_variance: set[str] = field(default_factory=set)   # κ 无法计算的单列零方差维度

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
        if self.unannotated:
            shown = "、".join(self.unannotated[:5])
            more = " 等" if len(self.unannotated) > 5 else ""
            lines.append(f"待补第二标注者：{len(self.unannotated)} 条（{shown}{more}）")
        if self.n_unmeasured:
            lines.append(f"未测量 {self.n_unmeasured} 条（legal 为 null，不计入合法率分母）")
        for dim, v in self.kappa.items():
            if v is None:
                reason = "零方差列，无解释力" if dim in self.zero_variance else "缺第二标注者"
                lines.append(f"κ({dim}) 无法计算（{reason}）")
            else:
                lines.append(f"κ({dim}) {v:.3f}")
        if self.zero_variance:
            dims = "、".join(sorted(self.zero_variance))
            lines.append(f"注：κ({dims}) 需在未筛选样本集上另行测量（本集的入选门槛已使该维度零方差）")
        lines.append("结论：" + ("通过" if self.passed() else "未通过或数据不足"))
        return "\n".join(lines)


def evaluate(path: str | Path) -> Report:
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("eval_runs 的顶层必须是数组")
    items: list[dict[str, Any]] = [r for r in records if isinstance(r, dict)]
    scored = scored_records(items)
    kappa: dict[str, float | None] = {}
    zero_variance: set[str] = set()
    has_second_annotator = bool(scored) and all(
        r.get("labels_a") and r.get("labels_b") for r in scored
    )
    for d in ("D1", "D3"):
        if not has_second_annotator:
            kappa[d] = None      # 缺第二标注者：κ 无定义，不得回退成 1.0 / 0
            continue
        ka = [to_level(r["labels_a"].get(d)) for r in scored]
        kb = [to_level(r["labels_b"].get(d)) for r in scored]
        if len(set(ka)) == 1 or len(set(kb)) == 1:
            zero_variance.add(d)
        kappa[d] = cohen_kappa(ka, kb)   # 零方差时内部也返回 None，两条路都不得报 0
    return Report(
        n_records=len(items),
        n_rejected=len(items) - len(scored),
        legal=legal_rate(items),
        agreement=agreement_rate(items),
        kappa=kappa,
        unannotated=unannotated_cases(items),
        n_unmeasured=sum(1 for r in scored if r.get("legal") is None),
        zero_variance=zero_variance,
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("用法：python -m learningdiagnoser.eval.metrics <eval_runs.json>", file=sys.stderr)
        return 2
    print(evaluate(args[0]).render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```


### 目录 `src/learningdiagnoser/schema`——数据模型：ORM / Pydantic 结构与表定义


#### `src/learningdiagnoser/schema/issue.py`

> 类型 `py` ｜ 大小 0.4KB ｜ 行数 16

```python
"""Issue：校验问题的统一数据结构，靶图侧（R0–R7）与材料侧（M1–M8）共用。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Issue:
    rule: str
    code: str
    path: str
    message: str


def issue(rule: str, code: str, path: str, message: str) -> Issue:
    return Issue(rule=rule, code=code, path=path, message=message)
```


#### `src/learningdiagnoser/schema/material.py`

> 类型 `py` ｜ 大小 0.7KB ｜ 行数 21

```python
"""Material：材料的结构化载体，生成侧与校验侧共用同一份定义。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Material:
    material_id: str
    submodel_id: str
    type: str
    title: str
    content: str
    align: dict[str, Any] = field(default_factory=dict)
    causal: dict[str, Any] | None = None
    source: str = "generated"          # generated | template
    warnings: list[str] = field(default_factory=list)
    # 只有 factor / relation 材料会用到；缺了它们，M6 与 M7 拿不到材料侧声明
    variables: list[str] = field(default_factory=list)
    relation_type: str | None = None
```


### 目录 `src/learningdiagnoser/validators`


#### `src/learningdiagnoser/validators/material_rules.py`

> 类型 `py` ｜ 大小 6.1KB ｜ 行数 146

```python
"""材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。"""
from __future__ import annotations

from typing import Any

from learningdiagnoser.schema.issue import Issue, issue as _issue
from learningdiagnoser.validators.target_graph_rules import check_factor_binding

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


def _submodel(graph: dict[str, Any], submodel_id: str) -> dict[str, Any] | None:
    for s in graph.get("submodels") or []:
        if isinstance(s, dict) and s.get("id") == submodel_id:
            return s
    return None


# ---------------- 单条材料 ----------------
def validate_material(graph: dict[str, Any], material: Any) -> list[Issue]:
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
def validate_materials(graph: dict[str, Any], materials: list[Any]) -> list[Issue]:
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


def is_clean(graph: dict[str, Any], materials: list[Any]) -> bool:
    return not validate_materials(graph, materials)
```


#### `src/learningdiagnoser/validators/target_graph_rules.py`

> 类型 `py` ｜ 大小 11.6KB ｜ 行数 274

```python
"""M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。"""
from __future__ import annotations

from typing import Any, Callable

# Issue / issue 定义在 schema 层，此处 re-export，从本模块导入 Issue 的旧用法保持不变
from learningdiagnoser.schema.issue import Issue, issue as _issue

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


def _submodels(g: dict[str, Any]) -> list[dict[str, Any]]:
    subs = g.get("submodels")
    return [s for s in subs if isinstance(s, dict)] if isinstance(subs, list) else []


def _deps(g: dict[str, Any]) -> list[dict[str, Any]]:
    deps = g.get("deps")
    return [d for d in deps if isinstance(d, dict)] if isinstance(deps, list) else []


def _by_id(g: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {s["id"]: s for s in _submodels(g) if isinstance(s.get("id"), str)}


def r0_knowledge_class(g: dict[str, Any]) -> list[Issue]:
    kc = g.get("knowledge_class")
    if kc not in KNOWLEDGE_CLASSES:
        return [_issue("R0", "knowledge_class_invalid", "/knowledge_class",
                      f"knowledge_class 必须是 {sorted(KNOWLEDGE_CLASSES)} 之一，当前为 {kc!r}")]
    return []


def r1_topology(g: dict[str, Any]) -> list[Issue]:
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
        if isinstance(a, str) and isinstance(b, str) and a in ids and b in ids:
            edges.append((a, b))
        else:
            out.append(_issue("R1", "dep_endpoint_missing", f"/deps/{i}",
                             f"依赖端点不存在：{a!r} -> {b!r}"))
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


def r2_negative(g: dict[str, Any]) -> list[Issue]:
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


def r3_relation_type(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    for i, s in enumerate(_submodels(g)):
        if s.get("model_type") != "associative":
            continue
        rt = s.get("relation_type")
        if rt not in RELATION_TYPES:
            out.append(_issue("R3", "relation_type_invalid", f"/submodels/{i}/relation_type",
                             f"relation_type 必须取自 {sorted(RELATION_TYPES)}，当前为 {rt!r}"))
    return out


def r4_mediators(g: dict[str, Any]) -> list[Issue]:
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


def r5_contrast(g: dict[str, Any]) -> list[Issue]:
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


def r6_acyclic_and_size(g: dict[str, Any]) -> list[Issue]:
    out: list[Issue] = []
    subs = _submodels(g)
    if len(subs) > MAX_SUBMODELS:
        out.append(_issue("R6", "too_many_submodels", "/submodels",
                         f"子模型数 {len(subs)} 超过上限 {MAX_SUBMODELS}，需先做层次拆分"))
    ids = {s["id"] for s in subs if isinstance(s.get("id"), str)}
    graph: dict[str, list[str]] = {sid: [] for sid in ids}
    for d in _deps(g):
        a, b = d.get("from"), d.get("to")
        if isinstance(a, str) and isinstance(b, str) and a in ids and b in ids:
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


def r7_materials(g: dict[str, Any]) -> list[Issue]:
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
        mt = s.get("model_type")
        missing = REQUIRED_BY_MODEL.get(mt if isinstance(mt, str) else "", set()) - set(mats)
        if missing:
            out.append(_issue("R7", "material_required_missing", p,
                             f"{s.get('model_type')} 缺少必备材料：{sorted(missing)}"))
    return out


RULES: tuple[Callable[[dict[str, Any]], list[Issue]], ...] = (
    r0_knowledge_class, r1_topology, r2_negative, r3_relation_type,
    r4_mediators, r5_contrast, r6_acyclic_and_size, r7_materials,
)


def validate_target_graph(g: dict[str, Any]) -> list[Issue]:
    issues: list[Issue] = []
    for rule in RULES:
        issues.extend(rule(g))
    return issues


def is_valid(g: dict[str, Any]) -> bool:
    return not validate_target_graph(g)


def rules_hit(g: dict[str, Any]) -> list[str]:
    return sorted({i.rule for i in validate_target_graph(g)})


def check_factor_binding(g: dict[str, Any], material: dict[str, Any]) -> list[Issue]:
    """R4 跨材料部分：factor 材料的变量必须落在对应 relation 的 mediators 内。"""
    if material.get("type") != "factor":
        return []
    sid = material.get("submodel_id")
    sub = _by_id(g).get(sid) if isinstance(sid, str) else None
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


### 目录 `tests`——测试：单元测试与集成测试


#### `tests/conftest.py`

> 类型 `py` ｜ 大小 0.9KB ｜ 行数 36

```python
"""共享夹具：金标数据的定位与加载。"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

DATA = Path(__file__).parent / "fixtures" / "gold"

GOLD_FILES = {
    "gold_01": "gold_01_hybrid_recall.json",
    "gold_02": "gold_02_recall_vs_precision.json",
    "gold_03": "gold_03_recall_strategy.json",
    "gold_04": "gold_04_reranker.json",
    "gold_05": "gold_05_function.json",
    "gold_06": "gold_06_even_number.json",
    "gold_07": "gold_07_cephalosporin_alcohol.json",
    "gold_08": "gold_08_tcp_handshake.json",
    "gold_09": "gold_09_learning_rate.json",
    "gold_10": "gold_10_routing_design.json",
}


def load_graph(key: str) -> dict:
    return json.loads((DATA / GOLD_FILES[key]).read_text(encoding="utf-8"))


@pytest.fixture
def gold_01() -> dict:
    return load_graph("gold_01")


@pytest.fixture
def gold_03() -> dict:
    return load_graph("gold_03")
```


#### `tests/test_architect.py`

> 类型 `py` ｜ 大小 6.8KB ｜ 行数 178

```python
"""用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。"""
import json
from pathlib import Path

import pytest

from learningdiagnoser.agents.architect import Architect, LlmError, Request, degrade, request_hash
from learningdiagnoser.core.exceptions import RetryableLlmError
from learningdiagnoser.core.llm import FakeLlm
from learningdiagnoser.schema.issue import Issue

DATA = Path(__file__).parent / "fixtures" / "gold"


class FlakyLlm:
    """前 failures 次丢可重试错误（429/5xx），之后交回正常载荷。"""

    def __init__(self, failures: int, payload: str) -> None:
        self.failures = failures
        self.payload = payload
        self.calls = 0

    async def complete_json(self, *, system: str, user: str, schema_hint: str) -> str:
        self.calls += 1
        if self.calls <= self.failures:
            raise RetryableLlmError("DeepSeek 返回 HTTP 429（可重试）")
        return self.payload


def gold(name: str) -> str:
    return (DATA / name).read_text(encoding="utf-8")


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
async def test_semantic_errors_are_capped():
    """errors 回灌要截断到 20 条，避免一次挂 80 条时 token 爆炸。"""
    bad = json.loads(gold("gold_01_hybrid_recall.json"))
    bad["submodels"][0]["materials_required"] = ["upper"]
    bad["deps"] = [{"from": f"sm_ghost_{i}", "to": "sm1", "kind": "bad"} for i in range(40)]
    arch, fake = make_architect([json.dumps(bad), gold("gold_01_hybrid_recall.json")])

    result = await arch.build(Request(knowledge="Hybrid 召回", learner_profile={}))

    assert result.ok
    errors = json.loads(fake.calls[1]["user"])["previous_errors"]
    assert len(errors) == 20


def test_error_message_is_truncated():
    arch = Architect(FakeLlm([]))
    prompt = json.loads(arch._user_prompt(
        Request(knowledge="k", learner_profile={}),
        [Issue("R0", "knowledge_class_invalid", "/knowledge_class", "字" * 500)],
    ))
    assert len(prompt["previous_errors"][0]["message"]) == 120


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
async def test_rate_limit_is_retried_not_semantic_retried():
    """429 应该走传输重试（同一个 prompt 重发），而不是走语义重试（换 prompt 重写）。"""
    fake = FlakyLlm(failures=2, payload=gold("gold_01_hybrid_recall.json"))

    result = await Architect(fake, sleep=no_sleep).build(
        Request(knowledge="Hybrid 召回", learner_profile={})
    )

    assert result.ok
    assert result.transport_attempts == 3      # 2 次 429 + 1 次成功
    assert result.semantic_attempts == 1       # 靶图一次就合法，没触发语义重试


@pytest.mark.asyncio
async def test_rate_limit_exhausted_becomes_llm_error():
    fake = FlakyLlm(failures=99, payload=gold("gold_01_hybrid_recall.json"))

    with pytest.raises(LlmError, match="传输层重试耗尽"):
        await Architect(fake, sleep=no_sleep).build(
            Request(knowledge="Hybrid 召回", learner_profile={})
        )
    assert fake.calls == 3                     # 受 settings.transport_attempts 控制，不无限重试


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


@pytest.mark.asyncio
async def test_degraded_graph_is_draft_never_confirmed():
    """降级图没经过人确认，status 只能是 draft，否则「人工确认率」统计会失真。"""
    bad = json.loads(gold("gold_02_recall_vs_precision.json"))
    bad["submodels"][0]["contrast_set"] = []
    arch, _ = make_architect([json.dumps(bad)] * 3)

    result = await arch.build(Request(knowledge="召回率", learner_profile={}))

    assert result.status == "degraded"
    assert result.graph["status"] == "draft"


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


#### `tests/test_architecture.py`

> 类型 `py` ｜ 大小 4.1KB ｜ 行数 116

```python
"""架构约束：分层依赖只能单向，且可执行入口限定在白名单内。

依赖方向（P0 约定）：agents → validators → schema → core；eval → schema；cli 可依赖全部。
"""
from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).parent.parent / "src" / "learningdiagnoser"
TESTS = Path(__file__).parent
ROOT_PACKAGE = "learningdiagnoser"

ALLOWED = {
    "core": set(),
    "schema": {"core"},
    "validators": {"core", "schema"},
    "agents": {"core", "schema", "validators"},
    "eval": {"core", "schema"},
    "cli": {"core", "schema", "validators", "agents", "eval"},
}

# 允许带 `__main__` 守卫的模块（相对 src/learningdiagnoser 与 tests/）：
# cli.py 是产品入口，eval/metrics.py 是需要独立跑评测的命令行契约；其余模块一律不许自带入口
EXECUTABLE = {"cli.py", "eval/metrics.py"}


def _python_files(directory: Path) -> list[Path]:
    return sorted(p for p in directory.rglob("*.py") if "__pycache__" not in p.parts)


def _layer_files(layer: str) -> list[Path]:
    package = SRC / layer
    if package.is_dir():
        return _python_files(package)
    module_file = SRC / f"{layer}.py"
    return [module_file] if module_file.is_file() else []


def _imported_modules(tree: ast.AST) -> list[str]:
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if base == ROOT_PACKAGE:
                modules.extend(f"{base}.{alias.name}" for alias in node.names)
            elif base:
                modules.append(base)
    return modules


def _layer_of(module: str) -> str | None:
    if not module.startswith(f"{ROOT_PACKAGE}."):
        return None
    parts = module.split(".")
    return parts[1] if len(parts) > 1 else None


def find_violations() -> list[str]:
    """返回 "文件名 -> 目标层" 形式的反向依赖清单。"""
    problems: list[str] = []
    for layer, allowed in ALLOWED.items():
        for path in _layer_files(layer):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for module in _imported_modules(tree):
                target = _layer_of(module)
                if target is None or target == layer or target in allowed:
                    continue
                problems.append(f"{path.relative_to(SRC)} -> {target}")
    return problems


def _qualified(path: Path) -> str:
    """把 src/ 与 tests/ 下的路径统一成斜杠相对路径，便于写白名单。"""
    for root, prefix in ((SRC, ""), (TESTS, "tests/")):
        try:
            return prefix + path.relative_to(root).as_posix()
        except ValueError:
            continue
    return path.as_posix()


def has_main_guard(tree: ast.AST) -> bool:
    """只认 `__name__ == "__main__"` 这个比较节点，不误伤文档里提到的同名字符串。"""
    for node in ast.walk(tree):
        if not isinstance(node, ast.Compare):
            continue
        left = node.left
        if not (isinstance(left, ast.Name) and left.id == "__name__"):
            continue
        for comparator in node.comparators:
            if isinstance(comparator, ast.Constant) and comparator.value == "__main__":
                return True
    return False


def test_layer_dependencies_are_one_way():
    problems = find_violations()
    assert problems == [], "出现反向依赖：\n" + "\n".join(problems)


def test_every_layer_is_declared():
    dirs = {p.name for p in SRC.iterdir() if p.is_dir() and not p.name.startswith("__")}
    assert dirs == set(ALLOWED) - {"cli"}, "新增或删除分层目录后必须同步更新 ALLOWED"
    assert (SRC / "cli.py").is_file()


def test_only_declared_modules_are_executable():
    executables = sorted(
        _qualified(path)
        for path in _python_files(SRC) + _python_files(TESTS)
        if has_main_guard(ast.parse(path.read_text(encoding="utf-8")))
    )
    assert executables == sorted(EXECUTABLE), f"可执行模块超出白名单，实际：{executables}"
```


#### `tests/test_backfill.py`

> 类型 `py` ｜ 大小 4.5KB ｜ 行数 129

```python
"""回填的诚实性测试：没跑过 ≠ 不合法，跑过就必须按规则实算。"""
import copy
import json
from pathlib import Path
from typing import Any

from learningdiagnoser.eval.backfill import backfill, load_graph
from learningdiagnoser.schema.issue import Issue

GRAPH = {"knowledge_class": "concept_only", "submodels": [
    {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
     "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
]}


def all_legal(_graph: dict[str, Any]) -> list[Issue]:
    return []


def never_legal(_graph: dict[str, Any]) -> list[Issue]:
    return [Issue("R2", "negative_empty", "/submodels/0/output_space/negative", "判别模型必须有负概念")]


def make_runs(tmp_path: Path, case_id: str, graph: dict[str, Any] | None = None) -> Path:
    target = tmp_path / "runs" / case_id
    target.mkdir(parents=True)
    (target / "graph.json").write_text(json.dumps(graph or GRAPH, ensure_ascii=False), encoding="utf-8")
    return tmp_path / "runs"


def record(case_id: str, **extra: Any) -> dict[str, Any]:
    base = {"case_id": case_id, "expected_class": "concept_only", "architect_graph": None,
            "rule_issues": [], "legal": True, "labels_a": {"D1": 5}, "labels_b": None}
    base.update(extra)
    return base


def test_fills_graph_and_computes_legal(tmp_path):
    runs = make_runs(tmp_path, "gold_01")

    result = backfill([record("gold_01")], runs, validate=all_legal)

    assert result.filled == ["gold_01"]
    assert result.n_legal == 1
    assert result.legal_rate == 1.0
    filled = result.records[0]
    assert filled["architect_graph"] == GRAPH
    assert filled["rule_issues"] == []
    assert filled["legal"] is True


def test_illegal_run_records_issue_evidence(tmp_path):
    """legal 必须是校验器算出来的，并且把四条证据一起落下，方便归因到具体 R 规则。"""
    runs = make_runs(tmp_path, "gold_02")

    result = backfill([record("gold_02")], runs, validate=never_legal)

    assert result.legal_rate == 0.0
    filled = result.records[0]
    assert filled["legal"] is False
    assert filled["rule_issues"] == [{
        "rule": "R2", "code": "negative_empty",
        "path": "/submodels/0/output_space/negative", "message": "判别模型必须有负概念",
    }]


def test_unmeasured_case_stays_null_not_false(tmp_path):
    """没跑过的样本如果把 legal 写成 False，合法率会被凭空拉低。"""
    runs = make_runs(tmp_path, "gold_01")

    result = backfill([record("gold_01"), record("gold_03")], runs, validate=all_legal)

    assert result.unmeasured == ["gold_03"]
    unmeasured = result.records[1]
    assert unmeasured["architect_graph"] is None
    assert unmeasured["legal"] is None
    assert result.legal_rate == 1.0        # 分母只算测过的 1 条


def test_rejected_cases_are_skipped(tmp_path):
    runs = make_runs(tmp_path, "gold_08")

    result = backfill([record("gold_08", expected_class="rejected", legal=False)],
                      runs, validate=all_legal)

    assert result.skipped_rejected == ["gold_08"]
    assert result.filled == []
    assert result.records[0]["legal"] is False      # rejected 的 legal 语义由人工定义，不回填


def test_backfill_does_not_mutate_input(tmp_path):
    runs = make_runs(tmp_path, "gold_01")
    records = [record("gold_01"), record("gold_03")]
    snapshot = copy.deepcopy(records)

    backfill(records, runs, validate=all_legal)

    assert records == snapshot


def test_unmatched_run_directory_is_reported(tmp_path):
    runs = make_runs(tmp_path, "gold_01")
    make_runs(tmp_path, "leftover_case")

    result = backfill([record("gold_01")], runs, validate=all_legal)

    assert result.unmatched_runs == ["leftover_case"]
    assert "无对应记录的 run：leftover_case" in result.render()


def test_missing_runs_dir_measures_nothing(tmp_path):
    result = backfill([record("gold_01")], tmp_path / "nope", validate=all_legal)

    assert result.filled == []
    assert result.legal_rate is None
    assert "无法计算" in result.render()


def test_load_graph_rejects_non_object(tmp_path):
    runs = make_runs(tmp_path, "gold_01")
    (runs / "gold_01" / "graph.json").write_text("[1, 2]", encoding="utf-8")

    try:
        load_graph(runs, "gold_01")
    except ValueError as exc:
        assert "顶层必须是对象" in str(exc)
    else:
        raise AssertionError("非对象顶层必须抛 ValueError")
```


#### `tests/test_build_sample_runs.py`

> 类型 `py` ｜ 大小 3.6KB ｜ 行数 76

```python
"""抽样集组装的测试：expected_class 以靶图事实为准，legal 实算，缺 run 不许空转。"""
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.build_sample_runs import build

GRAPH_CONCEPT = {"knowledge_class": "concept_only", "submodels": [
    {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
     "output_space": {"concept": "Top-k 检索", "negative": ["全量扫描"]},
     "contrast_set": ["全量扫描"],
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
], "entry": ["sm1"], "exit": ["sm1"]}
GRAPH_RELATION = {"knowledge_class": "relation_with_context", "submodels": [
    {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
     "output_space": {"concept": "知识蒸馏", "negative": ["模型压缩"]},
     "contrast_set": ["模型压缩"],
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
    {"id": "sm2", "role": "output_concept", "model_type": "discriminative",
     "output_space": {"concept": "学生模型", "negative": ["教师模型"]},
     "contrast_set": ["教师模型"],
     "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
    {"id": "sm3", "role": "relation", "model_type": "associative",
     "output_space": {"concept": "蒸馏 使 学生模型 逼近 教师模型", "negative": []},
     "contrast_set": [], "relation_type": "nonlinear", "mediators": ["软标签"],
     "materials_required": ["upper", "relation", "factor", "verify"]},
], "deps": [
    {"from": "sm1", "to": "sm3", "kind": "required"},
    {"from": "sm2", "to": "sm3", "kind": "required"},
], "entry": ["sm1", "sm2"], "exit": ["sm3"]}


def make_run(runs: Path, case_id: str, graph: dict[str, Any]) -> None:
    target = runs / case_id
    target.mkdir(parents=True)
    (target / "graph.json").write_text(json.dumps(graph, ensure_ascii=False), encoding="utf-8")


def test_build_uses_graph_knowledge_class_and_computes_legal(tmp_path: Path):
    runs = tmp_path / "runs"
    make_run(runs, "sample_01", GRAPH_CONCEPT)
    make_run(runs, "sample_02", GRAPH_RELATION)
    samples = [
        {"case_id": "sample_01", "expected_class": "concept_only", "knowledge": "Top-k 检索"},
        {"case_id": "sample_02", "expected_class": "concept_only", "knowledge": "知识蒸馏"},
    ]

    records = build(samples, runs)

    # sample_02 清单里预期 concept_only，但 Architect 产出的是 relation 靶图：以事实为准
    assert records[0]["expected_class"] == "concept_only"
    assert records[1]["expected_class"] == "relation_with_context"
    assert records[0]["legal"] is True and records[0]["labels_a"] is None
    assert records[1]["legal"] is True and records[1]["labels_b"] is None


def test_build_rejects_missing_run(tmp_path: Path):
    make_run(tmp_path / "runs", "sample_01", GRAPH_CONCEPT)

    with pytest.raises(SystemExit, match="sample_02"):
        build([{"case_id": "sample_01", "expected_class": "concept_only"},
               {"case_id": "sample_02", "expected_class": "concept_only"}],
              tmp_path / "runs")


def test_build_keeps_rejected_classification(tmp_path: Path):
    """清单判 rejected 的样本维持 rejected：它不参与 κ 与合法率统计。"""
    runs = tmp_path / "runs"
    make_run(runs, "gold_08", GRAPH_CONCEPT)

    records = build([{"case_id": "gold_08", "expected_class": "rejected"}], runs)

    assert records[0]["expected_class"] == "rejected"
    assert records[0]["legal"] is True       # Architect 确实生成了合法靶图，如实记录
```


#### `tests/test_core.py`

> 类型 `py` ｜ 大小 5.5KB ｜ 行数 165

```python
"""core 四件套 + schema 的契约测试：默认值只此一处、日志字段固定、退避与替身行为可断言。"""
import asyncio
import json
from dataclasses import FrozenInstanceError

import pytest

from learningdiagnoser.core.config import Settings, settings
from learningdiagnoser.core.exceptions import EduError, LlmError, ValidationFailed
from learningdiagnoser.core.llm import FakeLlm, LlmClient
from learningdiagnoser.core.logging import get_logger
from learningdiagnoser.core.retry import call_with_backoff
from learningdiagnoser.schema.issue import Issue
from learningdiagnoser.schema.material import Material


# ---------------- config ----------------
def test_settings_defaults():
    s = Settings()
    assert s.model == "deepseek-v3"
    assert s.max_concurrency == 6
    assert s.shard_timeout_s == 30.0
    assert s.semantic_retries == 2
    assert s.transport_attempts == 3


def test_settings_is_frozen():
    with pytest.raises(FrozenInstanceError):
        setattr(settings, "model", "别的模型")


def test_settings_from_env_overrides():
    s = Settings.from_env({
        "LD_MODEL": "m2",
        "LD_MAX_CONCURRENCY": "2",
        "LD_SHARD_TIMEOUT_S": "1.5",
        "LD_SEMANTIC_RETRIES": "0",
        "LD_TRANSPORT_ATTEMPTS": "5",
    })
    assert s == Settings(model="m2", max_concurrency=2, shard_timeout_s=1.5,
                         semantic_retries=0, transport_attempts=5)


# ---------------- exceptions ----------------
def test_exception_hierarchy_and_issues():
    issue = Issue("R2", "negative_empty", "/submodels/0/output_space/negative", "判别模型必须有负概念")
    err = ValidationFailed([issue])
    assert isinstance(err, EduError)
    assert err.issues == [issue]
    assert issubclass(LlmError, EduError)
    assert "1 条问题" in str(err)


# ---------------- logging ----------------
def test_json_logger_emits_fixed_fields(capsys):
    logger = get_logger("core.unit")
    logger.info("材料已生成", extra={"extra_fields": {"submodel_id": "sm1"}})

    line = capsys.readouterr().err.strip().splitlines()[-1]
    payload = json.loads(line)

    assert payload["level"] == "INFO"
    assert payload["logger"] == "learningdiagnoser.core.unit"
    assert payload["msg"] == "材料已生成"
    assert payload["extra_fields"] == {"submodel_id": "sm1"}


# ---------------- retry ----------------
@pytest.mark.asyncio
async def test_call_with_backoff_retries_then_succeeds():
    calls = {"n": 0}
    waits: list[float] = []

    async def fn():
        calls["n"] += 1
        if calls["n"] < 3:
            raise TimeoutError("慢")
        return "ok"

    async def fake_sleep(seconds: float) -> None:
        waits.append(seconds)

    assert await call_with_backoff(fn, attempts=4, base=0.5, sleep=fake_sleep) == "ok"
    assert calls["n"] == 3
    assert waits == [0.5, 1.0]


@pytest.mark.asyncio
async def test_call_with_backoff_exhausts_and_raises_last():
    async def fn():
        raise TimeoutError("还是慢")

    async def fake_sleep(_seconds: float) -> None:
        return None

    with pytest.raises(TimeoutError):
        await call_with_backoff(fn, attempts=3, base=0.5, sleep=fake_sleep)


@pytest.mark.asyncio
async def test_call_with_backoff_does_not_swallow_other_errors():
    async def fn():
        raise ValueError("配置错")

    with pytest.raises(ValueError):
        await call_with_backoff(fn, attempts=3, retry_on=(TimeoutError,))


# ---------------- llm ----------------
@pytest.mark.asyncio
async def test_fake_llm_queue_mode_and_exhaustion():
    fake = FakeLlm(["a", "b"], delay=0)
    assert await fake.complete_json(system="s", user='{"knowledge": "k"}', schema_hint="h") == "a"
    assert await fake.complete_json(system="s", user="{}", schema_hint="h") == "b"
    with pytest.raises(AssertionError):
        await fake.complete_json(system="s", user="{}", schema_hint="h")

    assert len(fake.calls) == 3
    assert fake.calls[0]["user"] == '{"knowledge": "k"}'
    assert fake.calls[0]["knowledge"] == "k"
    assert fake.inflight == 0


@pytest.mark.asyncio
async def test_fake_llm_echo_mode_builds_material():
    fake = FakeLlm(delay=0)
    user = json.dumps({"submodel": {"id": "sm1"}, "material_type": "positive"})

    body = json.loads(await fake.complete_json(system="s", user=user, schema_hint="h"))

    assert body["submodel_id"] == "sm1"
    assert body["type"] == "positive"
    assert fake.calls[0]["material_type"] == "positive"


@pytest.mark.asyncio
async def test_fake_llm_tracks_peak_and_injects_failures():
    fake = FakeLlm(delay=0.01, fail_on={"sm3/factor"})
    ok_user = json.dumps({"submodel": {"id": "sm1"}, "material_type": "upper"})
    bad_user = json.dumps({"submodel": {"id": "sm3"}, "material_type": "factor"})

    await asyncio.gather(*[fake.complete_json(system="s", user=ok_user, schema_hint="h") for _ in range(4)])
    assert fake.peak == 4

    with pytest.raises(RuntimeError):
        await fake.complete_json(system="s", user=bad_user, schema_hint="h")
    assert fake.inflight == 0


# ---------------- schema ----------------
def test_material_defaults_live_in_schema():
    m = Material("m1", "sm1", "factor", "t", "c")
    assert m.source == "generated"
    assert m.warnings == []
    assert m.variables == []
    assert m.relation_type is None


def test_agents_reuse_core_and_schema_definitions():
    from learningdiagnoser.agents import architect, material_smith

    assert material_smith.Material is Material          # 不再各写一份
    assert architect.LlmClient is LlmClient
    assert material_smith.LlmClient is LlmClient
    assert architect.LlmError is LlmError
```


#### `tests/test_critic.py`

> 类型 `py` ｜ 大小 3.0KB ｜ 行数 85

```python
"""Critic 六维评审骨架：六维各一条反例 + 一条全过 + 一条「不改输入」。"""
import copy
import json

import pytest

from learningdiagnoser.agents.critic import DIMENSION_KEYS, Critic, CriticReport
from learningdiagnoser.core.llm import FakeLlm
from learningdiagnoser.schema.material import Material

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
    ],
}

CAUSAL = {"cause": "两路合并后统一排序", "effect": "归入 Hybrid 召回"}


def materials() -> list[Material]:
    return [
        Material("mat_sm1_upper_1", "sm1", "upper", "判据",
                 "若并行两路召回且合并后统一排序，属 Hybrid 召回"),
        Material("mat_sm1_positive_1", "sm1", "positive", "正例",
                 "现象 a 是 Hybrid 召回", causal=CAUSAL),
        Material("mat_sm1_contrast_1", "sm1", "contrast", "对比例组",
                 "长尾查询下的两路对比", causal=CAUSAL,
                 align={"lower_refs": ["mat_sm1_positive_1", "mat_sm1_negative_1"]}),
        Material("mat_sm1_verify_1", "sm1", "verify", "未见场景",
                 "新场景：已有三路召回，再增加一路会怎样"),
    ]


def scores(**overrides: float) -> str:
    """把 FakeLlm 的评审结果做成 payload：默认六维全部 4 分。"""
    base: dict[str, float] = {key: 4.0 for key in DIMENSION_KEYS}
    base.update(overrides)
    return json.dumps({"scores": base}, ensure_ascii=False)


async def review(payload: str) -> CriticReport:
    return await Critic(FakeLlm([payload])).review(GRAPH, materials())


@pytest.mark.parametrize(("dimension", "rule"), [
    ("alignment", "C1"),
    ("causal", "C2"),
    ("contrast", "C3"),
    ("abstraction", "C4"),
    ("anti_rote", "C5"),
    ("verify_unseen", "C6"),
])
@pytest.mark.asyncio
async def test_each_dimension_failure_hits_its_rule(dimension: str, rule: str):
    report = await review(scores(**{dimension: 2.0}))

    assert [i.rule for i in report.issues] == [rule]
    assert report.issues[0].code == "below_threshold"
    assert report.issues[0].path == f"/scores/{dimension}"
    assert report.passed is False


@pytest.mark.asyncio
async def test_all_dimensions_above_threshold_passes():
    report = await review(scores())

    assert report.issues == []
    assert report.passed is True
    assert set(report.scores) == set(DIMENSION_KEYS)
    assert all(score >= 3.0 for score in report.scores.values())


@pytest.mark.asyncio
async def test_review_does_not_mutate_inputs():
    graph = copy.deepcopy(GRAPH)
    given = materials()
    graph_snapshot = copy.deepcopy(graph)
    materials_snapshot = copy.deepcopy(given)

    await Critic(FakeLlm([scores()])).review(graph, given)

    assert given == materials_snapshot          # 深比较：材料一字未改
    assert graph == graph_snapshot
```


#### `tests/test_gold_drafts.py`

> 类型 `py` ｜ 大小 1.9KB ｜ 行数 50

```python
"""草案 4–10 的结构体检：先把「草案本身没有结构错误」这件事固化成回归。"""
import json
from pathlib import Path

import pytest

from learningdiagnoser.validators.target_graph_rules import validate_target_graph

DATA = Path(__file__).parent / "fixtures" / "gold"

STRUCTURED_DRAFTS = {
    "gold_04": "gold_04_reranker.json",
    "gold_05": "gold_05_function.json",
    "gold_06": "gold_06_even_number.json",
    "gold_07": "gold_07_cephalosporin_alcohol.json",
    "gold_09": "gold_09_learning_rate.json",
    "gold_10": "gold_10_routing_design.json",
}


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


@pytest.mark.parametrize("key", list(STRUCTURED_DRAFTS))
def test_draft_is_structurally_legal(key):
    issues = validate_target_graph(load(STRUCTURED_DRAFTS[key]))
    assert issues == [], [f"{i.rule}:{i.code}:{i.path}" for i in issues]


def test_gold_08_is_rejected_not_scored():
    """否决样例不能喂给校验器：它没有 submodels，结构合法率的分母必须把它剔掉。"""
    rejected = load("gold_08_tcp_handshake.json")
    assert rejected["status"] == "rejected"
    assert "submodels" not in rejected
    assert {i.rule for i in validate_target_graph(rejected)} >= {"R0", "R1"}


def test_gold_05_wrong_negative_slips_through_rule_layer():
    """草案 5 故意把「多对一关系」写进负概念，规则层抓不到——这是 D2 的活。"""
    g = load("gold_05_function.json")
    assert "多对一关系" in g["submodels"][0]["output_space"]["negative"]
    assert validate_target_graph(g) == []


def test_gold_10_create_origin_has_no_book_materials():
    """创验学习分支：结构合法，但 origin=create 意味着材料没有可检索的下层例子。"""
    g = load("gold_10_routing_design.json")
    assert g["four_dim"]["origin"] == "create"
    assert validate_target_graph(g) == []
```


#### `tests/test_labels.py`

> 类型 `py` ｜ 大小 2.4KB ｜ 行数 71

```python
"""第二标注者的格式校验：「填完就能算」这件事本身要有测试。"""
import json
from pathlib import Path

from learningdiagnoser.eval.labels import annotation_status, label_problems

TEMPLATE = Path(__file__).parent / "fixtures" / "eval_runs.template.json"


def test_valid_labels_have_no_problems():
    assert label_problems({"D1": 5, "D2": 3, "D3": "n/a", "D4": 1}) == []


def test_missing_dimension_is_reported():
    problems = label_problems({"D1": 5, "D2": 3, "D4": 1})

    assert problems == ["缺 D3"]


def test_out_of_range_and_wrong_type_are_reported():
    problems = label_problems({"D1": 9, "D2": "5", "D3": True, "D4": "n/a"})

    assert any("D1=9" in p for p in problems)
    assert any("D2='5'" in p for p in problems)
    assert any("D3=True" in p for p in problems)      # bool 不能当 1 分
    assert not any("D4" in p for p in problems)       # n/a 合法


def test_non_dict_labels_are_rejected():
    assert label_problems([]) == ["标注必须是对象"]


def test_template_status_waits_for_all_eight():
    records = json.loads(TEMPLATE.read_text(encoding="utf-8"))

    status = annotation_status(records)

    assert len(status.expected) == 8                  # rejected 的 2 条不要求标注
    assert status.missing == status.expected
    assert status.ready is False
    assert "第二标注者完成度 0/8（缺 8，非法 0）" in status.render()
    assert "还不能计算 κ" in status.render()


def test_ready_once_every_case_is_valid():
    records = [
        {"case_id": "s01", "expected_class": "concept_only",
         "labels_b": {"D1": 5, "D2": 4, "D3": "n/a", "D4": 3}},
        {"case_id": "s02", "expected_class": "rejected", "labels_b": None},
    ]

    status = annotation_status(records)

    assert status.expected == ["s01"]                 # rejected 不进分母
    assert status.ready is True
    assert "可以计算 κ" in status.render()


def test_invalid_labels_block_readiness_with_reason():
    records = [
        {"case_id": "s01", "expected_class": "concept_only",
         "labels_b": {"D1": 5, "D2": 4, "D3": "n/a"}},          # 缺 D4
        {"case_id": "s02", "expected_class": "concept_only", "labels_b": None},
    ]

    status = annotation_status(records)

    assert status.ready is False
    assert status.invalid == {"s01": ["缺 D4"]}
    assert status.missing == ["s02"]
    assert "非法：s01 -> 缺 D4" in status.render()
```


#### `tests/test_live.py`

> 类型 `py` ｜ 大小 5.7KB ｜ 行数 149

```python
"""真实客户端的离线测试：只验请求形状与错误映射，测试里绝不联网。

真实调用放在 scripts/run_architect_live.py，那里才需要真凭据。
"""
import json
import os
import urllib.error
from collections.abc import Callable, Mapping
from typing import Any

import pytest

from learningdiagnoser.core.env import load_dotenv, parse_dotenv
from learningdiagnoser.core.exceptions import LlmError, RetryableLlmError
from learningdiagnoser.core.live import RETRYABLE_STATUS, DeepSeekLlm, extract_content

Call = dict[str, Any]


def recording_transport(
    calls: list[Call],
    *,
    status: int = 200,
    body: str | None = None,
    raises: BaseException | None = None,
) -> Callable[[str, Mapping[str, str], bytes, float], tuple[int, str]]:
    """假传输层：记录请求，按设定返回或抛异常。"""
    def transport(url: str, headers: Mapping[str, str], payload: bytes, timeout: float) -> tuple[int, str]:
        calls.append({"url": url, "headers": dict(headers),
                      "body": json.loads(payload.decode("utf-8")), "timeout": timeout})
        if raises is not None:
            raise raises
        if body is not None:
            return status, body
        return status, json.dumps({"choices": [{"message": {"content": '{"ok": 1}'}}]})
    return transport


# ---------------- 请求形状 ----------------
async def test_request_shape_is_openai_compatible():
    calls: list[Call] = []
    llm = DeepSeekLlm(key="placeholder", base_url="https://example.test/v1/",
                      transport=recording_transport(calls), timeout_s=7.5)

    raw = await llm.complete_json(system="S", user="U", schema_hint='{"a": 1}')

    assert raw == '{"ok": 1}'
    call = calls[0]
    assert call["url"] == "https://example.test/v1/chat/completions"   # 结尾斜杠被规整
    assert call["headers"]["Authorization"] == "Bearer placeholder"
    assert call["body"]["response_format"] == {"type": "json_object"}
    assert [m["role"] for m in call["body"]["messages"]] == ["system", "user"]
    assert '{"a": 1}' in call["body"]["messages"][0]["content"]
    assert call["timeout"] == 7.5


async def test_http_error_becomes_llm_error_and_hides_key():
    calls: list[Call] = []
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        calls, status=401, body='{"error":"invalid api key"}'))

    with pytest.raises(LlmError) as exc:
        await llm.complete_json(system="S", user="U", schema_hint="{}")

    text = str(exc.value)
    assert "401" in text and "invalid api key" in text
    assert "placeholder" not in text          # headers 里的 key 绝不能进异常文本


async def test_rate_limit_is_retryable_but_auth_is_not():
    """429/5xx 要能被退避重试捕获；401 重发一万次也是错的，必须是不可重试的 LlmError。"""
    throttled = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], status=429, body='{"error":"rate limited"}'))
    with pytest.raises(RetryableLlmError):
        await throttled.complete_json(system="S", user="U", schema_hint="{}")

    unauthorized = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], status=401, body='{"error":"invalid api key"}'))
    with pytest.raises(LlmError) as exc:
        await unauthorized.complete_json(system="S", user="U", schema_hint="{}")
    assert not isinstance(exc.value, RetryableLlmError)


@pytest.mark.parametrize("status", sorted(RETRYABLE_STATUS))
async def test_every_declared_status_is_retryable(status: int):
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], status=status, body="{}"))

    with pytest.raises(RetryableLlmError):
        await llm.complete_json(system="S", user="U", schema_hint="{}")


async def test_connection_error_is_retryable():
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        [], raises=urllib.error.URLError("connection reset")))

    with pytest.raises(RetryableLlmError):
        await llm.complete_json(system="S", user="U", schema_hint="{}")


async def test_timeout_is_reraised_for_transport_retry():
    """Architect 的传输重试只认 TimeoutError / 可重试错误，超时不能包成最终失败。"""
    calls: list[Call] = []
    llm = DeepSeekLlm(key="placeholder", transport=recording_transport(
        calls, raises=TimeoutError("read timed out")))

    with pytest.raises(TimeoutError):
        await llm.complete_json(system="S", user="U", schema_hint="{}")


def test_missing_key_fails_at_construction(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="DEEPSEEK_API_KEY"):
        DeepSeekLlm()


# ---------------- 响应解析 ----------------
@pytest.mark.parametrize(("raw", "hint"), [
    ("not json", "不是 JSON"),
    ('{"choices": []}', "缺少 choices"),
    ('{"choices": [{}]}', "message.content"),
    ('{"choices": [{"message": {"content": 42}}]}', "message.content"),
])
def test_extract_content_rejects_bad_shapes(raw: str, hint: str):
    with pytest.raises(LlmError, match=hint):
        extract_content(raw)


# ---------------- .env 解析 ----------------
def test_parse_dotenv_skips_comments_and_strips_quotes():
    text = '# 注释\n\nA=1\nB="two words"\n非法行\nC= x \n'
    assert parse_dotenv(text) == {"A": "1", "B": "two words", "C": "x"}


def test_load_dotenv_does_not_override_existing(tmp_path, monkeypatch):
    monkeypatch.setenv("A", "from-env")
    monkeypatch.delenv("B", raising=False)
    path = tmp_path / ".env"
    path.write_text("A=from-file\nB=from-file\n", encoding="utf-8")

    added = load_dotenv(path)

    assert added == {"B": "from-file"}
    assert os.environ["A"] == "from-env"


def test_load_dotenv_is_noop_without_file(tmp_path):
    assert load_dotenv(tmp_path / "missing.env") == {}
```


#### `tests/test_material.py`

> 类型 `py` ｜ 大小 5.1KB ｜ 行数 133

```python
"""每条规则配一个反例；先建一份干净材料集，再逐项破坏。"""
from learningdiagnoser.validators.material_rules import (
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
    """干净集：负例必须逐字引用靶图负概念，否则 M3 会先把「干净集」拦下。"""
    return [
        mat(type="upper", content="若并行两路召回且合并后统一排序，属 Hybrid 召回"),
        mat(type="positive", content="A 系统跑 BM25 加向量并合并，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="B 系统关键词与语义双路，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="positive", content="C 系统两路结果混排后再截断，这是 Hybrid 召回", causal=CAUSAL),
        mat(type="negative", content="D 系统只跑一路向量直接取 topK，属单路向量召回，不是 Hybrid 召回",
            causal=CAUSAL),
        mat(type="negative", content="E 系统关键词与向量串行只用一路，仍属单路向量召回，不是 Hybrid 召回",
            causal=CAUSAL),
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
                 if not (m["type"] == "positive" and m["submodel_id"] == "sm1")]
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


#### `tests/test_material_smith.py`

> 类型 `py` ｜ 大小 9.6KB ｜ 行数 244

```python
"""只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。"""
import json

import pytest

from learningdiagnoser.agents import material_smith as ms
from learningdiagnoser.agents.critic import DIMENSION_KEYS, Critic
from learningdiagnoser.agents.material_smith import (
    Material,
    MaterialSmith,
    plan_explain_shards,
    plan_verify_shards,
)
from learningdiagnoser.core.config import settings
from learningdiagnoser.core.exceptions import RetryableLlmError
from learningdiagnoser.core.llm import FakeLlm

GRAPH = {
    "knowledge_class": "relation_with_context",
    "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "materials_required": ["upper", "positive", "negative", "contrast", "verify"]},
        {"id": "sm3", "role": "relation", "model_type": "associative", "mediators": ["topK"],
         "materials_required": ["upper", "factor", "relation", "verify"]},
    ],
}


def silence_rules(monkeypatch) -> None:
    """编排测试不受语义规则影响：单条与整组规则一起置空。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])


def test_explain_shards_exclude_verify():
    shards = plan_explain_shards(GRAPH)
    assert all(s.type != "verify" for s in shards)
    assert len(shards) == 10      # sm1: 1+3+2+1 ; sm3: 1+1+1


def test_verify_shards_are_second_stage_only():
    assert {s.submodel_id for s in plan_verify_shards(GRAPH)} == {"sm1", "sm3"}


@pytest.mark.asyncio
async def test_concurrency_is_capped(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    smith = MaterialSmith(fake)
    result = await smith.build(GRAPH, {})
    assert fake.peak <= settings.max_concurrency
    assert result.ok and result.fully_valid


@pytest.mark.asyncio
async def test_rewrite_injects_previous_errors(monkeypatch):
    """重写时必须把上一轮 Issue 回灌，否则重写只是一次重掷骰子。"""
    calls = {"n": 0}

    def flaky(graph, material):
        calls["n"] += 1
        return [] if calls["n"] > 1 else [ms.Issue("M5", "causal_missing", "/causal", "缺因果")]

    monkeypatch.setattr(ms, "validate_material", flaky)
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])
    fake = FakeLlm()

    result = await MaterialSmith(fake).build(GRAPH, {})

    assert result.ok
    retried = [c for c in fake.calls if "previous_errors" in c]
    assert len(retried) == 1
    assert retried[0]["previous_errors"][0]["rule"] == "M5"
    assert set(retried[0]["previous_errors"][0]) == {"rule", "code", "path", "message"}


@pytest.mark.asyncio
async def test_template_fallback_after_two_rewrites(monkeypatch):
    monkeypatch.setattr(
        ms, "validate_material",
        lambda g, m: [ms.Issue("M5", "causal_missing", "/causal", "缺因果")],
    )
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])
    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert not result.ok
    assert all(m.source == "template" for m in result.materials)
    assert len(result.degraded) == len(result.materials)


@pytest.mark.asyncio
async def test_verify_prompt_carries_existing_titles(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm()
    await MaterialSmith(fake).build(GRAPH, {})
    verify_calls = [c for c in fake.calls if c.get("material_type") == "verify"]
    assert verify_calls
    assert all("existing_examples" in c for c in verify_calls)
    assert all("instruction" in c for c in verify_calls)


@pytest.mark.asyncio
async def test_one_shard_failure_does_not_kill_batch(monkeypatch):
    silence_rules(monkeypatch)
    fake = FakeLlm(fail_on={"sm3/factor"})
    result = await MaterialSmith(fake).build(GRAPH, {})
    assert len(result.materials) == 11     # 12 槽位 - 1 失败
    assert any("sm3/factor" in d for d in result.degraded)


@pytest.mark.asyncio
async def test_set_level_gaps_are_reported_not_silently_passed(monkeypatch):
    """只跑单片规则时，整组缺口会被静默放行；整组规则必须在 build 里补一次。"""
    monkeypatch.setattr(ms, "validate_material", lambda g, m: [])
    graph = {"knowledge_class": "concept_only", "submodels": [
        {"id": "sm1", "role": "input_concept", "model_type": "discriminative",
         "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
         "materials_required": ["positive", "verify"]},
    ]}
    result = await MaterialSmith(FakeLlm()).build(graph, {})

    assert result.ok                          # 每片都合法
    assert not result.fully_valid             # 但整套缺负例（M2 要求 ≥ 2）
    assert "negative_too_few" in {i.code for i in result.issues}


def test_summarize_only_titles():
    materials = [
        Material("m1", "sm1", "positive", "正例A", "很长的正文" * 50),
        Material("m2", "sm1", "negative", "负例B", "很长的正文" * 50),
    ]
    hints = ms.summarize_for_verify(materials)
    assert hints == {"sm1": ["positive:正例A", "negative:负例B"]}


def test_unknown_payload_keys_are_dropped():
    """模型多给一个键不该让整片崩成异常：schema 外的字段直接丢弃。"""
    raw = json.dumps({
        "material_id": "m", "submodel_id": "sm1", "type": "factor",
        "title": "t", "content": "c", "variables": ["topK"], "extra_note": "多余",
    })
    material = ms.parse_material(raw)
    assert material.variables == ["topK"]
    assert not hasattr(material, "extra_note")


# ---------- 槽位拆分：凑满 M2 的正例 3 / 负例 2 ----------
def test_discriminative_model_expands_into_m2_slots():
    shards = plan_explain_shards(GRAPH)

    positives = [s for s in shards if s.submodel_id == "sm1" and s.type == "positive"]
    negatives = [s for s in shards if s.submodel_id == "sm1" and s.type == "negative"]

    assert len(positives) == 3 and len(negatives) == 2
    assert [s.slot for s in positives] == [0, 1, 2]
    assert [s.material_id for s in positives] == [
        "mat_sm1_positive_1", "mat_sm1_positive_2", "mat_sm1_positive_3",
    ]
    # 不在 MIN_COUNT 里的类型默认 1 槽（两个子模型各一条 upper）
    assert len([s for s in shards if s.type == "upper"]) == 2


@pytest.mark.asyncio
async def test_fully_valid_when_every_slot_is_generated(monkeypatch):
    silence_rules(monkeypatch)

    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert len(result.expected_slots) == 12          # 10 explain + 2 verify
    assert result.missing_slots == []
    assert all(m.source == "generated" for m in result.materials)
    assert result.fully_valid is True


@pytest.mark.asyncio
async def test_bad_slot_falls_back_to_template_without_touching_others(monkeypatch):
    """单槽位连续重写仍不合法 → 只该槽位落 template，其余槽位照常产出。"""
    def only_second_positive_is_bad(graph, material):
        if material.material_id == "mat_sm1_positive_2":
            return [ms.Issue("M5", "causal_missing", "/causal", "缺因果")]
        return []

    monkeypatch.setattr(ms, "validate_material", only_second_positive_is_bad)
    monkeypatch.setattr(ms, "validate_materials", lambda g, mats: [])

    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    templates = [m for m in result.materials if m.source == "template"]
    assert [m.material_id for m in templates] == ["tpl_sm1_positive_2"]
    assert result.missing_slots == ["mat_sm1_positive_2"]
    assert result.fully_valid is False
    assert len([m for m in result.materials if m.source == "generated"]) == 11


# ---------- Critic 接入：结构全过不等于可以交付 ----------
@pytest.mark.asyncio
async def test_critic_is_wired_and_blocks_fully_valid(monkeypatch):
    """单维低分的评审必须能把整套从「fully_valid」拉下来，而 M 规则依旧全过。"""
    silence_rules(monkeypatch)
    failing = Critic(FakeLlm(review_scores={"alignment": 2.0}))

    result = await MaterialSmith(FakeLlm(), critic=failing).build(GRAPH, {})

    assert result.issues == []                                    # M1–M8 全过
    assert result.missing_slots == []
    assert result.critic is not None and result.critic.passed is False
    assert [i.rule for i in result.critic.issues] == ["C1"]
    assert result.fully_valid is False


@pytest.mark.asyncio
async def test_critic_scores_are_part_of_the_result(monkeypatch):
    """默认评审走同一个 client：六维全过时 fully_valid 仍为 True，且分数六键齐备。"""
    silence_rules(monkeypatch)

    result = await MaterialSmith(FakeLlm()).build(GRAPH, {})

    assert result.critic is not None
    assert set(result.critic.scores) == set(DIMENSION_KEYS)
    assert result.critic.passed is True
    assert result.fully_valid is True


@pytest.mark.asyncio
async def test_transient_rate_limit_is_retried_at_shard_level(monkeypatch):
    """分片撞到 429 应该原地重发，而不是直接把该槽位降级成模板。"""
    silence_rules(monkeypatch)
    fake = FakeLlm()
    real = fake.complete_json
    failures = {"left": 1}

    async def flaky(*, system: str, user: str, schema_hint: str) -> str:
        if failures["left"] > 0:
            failures["left"] -= 1
            raise RetryableLlmError("DeepSeek 返回 HTTP 429（可重试）")
        return await real(system=system, user=user, schema_hint=schema_hint)

    monkeypatch.setattr(fake, "complete_json", flaky)

    result = await MaterialSmith(fake).build(GRAPH, {})

    assert result.degraded == []                    # 没有槽位落模板
    assert result.missing_slots == []
    assert failures["left"] == 0                    # 重发确实发生了一次
```


#### `tests/test_metrics.py`

> 类型 `py` ｜ 大小 7.7KB ｜ 行数 199

```python
"""评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。"""
import json
from pathlib import Path

from learningdiagnoser.eval.metrics import (
    Report,
    agreement_rate,
    cohen_kappa,
    evaluate,
    legal_rate,
    to_level,
)

TEMPLATE = Path(__file__).parent / "fixtures" / "eval_runs.template.json"


def test_to_level_buckets():
    assert to_level(None) == "na"
    assert to_level("n/a") == "na"
    assert to_level(1) == "low"
    assert to_level(3) == "mid"
    assert to_level(5) == "high"


def test_kappa_perfect_agreement():
    a = ["high", "low", "mid", "high"]
    assert cohen_kappa(a, list(a)) == 1.0


def test_kappa_is_none_when_everything_in_one_bucket():
    """全部同一档时 κ 数学上无定义，报 1.0 就是造假。"""
    assert cohen_kappa(["high"] * 5, ["high"] * 5) is None


def test_kappa_none_when_one_column_zero_variance():
    """P14 的结构性问题：单列零方差时 p_e ≡ p_o，κ 恒为 0——0 是合法值但无解释力，
    必须报无法计算，否则会被读成「机遇级一致」。"""
    assert cohen_kappa(["high"] * 5, ["high"] * 4 + ["mid"]) is None
    assert cohen_kappa(["high"] * 4 + ["mid"], ["high"] * 5) is None


def test_kappa_rejects_length_mismatch():
    assert cohen_kappa(["high"], ["high", "low"]) is None


def test_legal_rate_excludes_rejected():
    records = [
        {"expected_class": "concept_only", "legal": True},
        {"expected_class": "concept_only", "legal": False},
        {"expected_class": "rejected", "legal": False},
    ]
    assert legal_rate(records) == 0.5


def test_legal_rate_none_when_only_rejected():
    assert legal_rate([{"expected_class": "rejected"}]) is None


def test_legal_rate_ignores_unmeasured():
    """legal 为 None 表示没跑过：既不算合法也不算非法，不能拉低分母。"""
    records = [
        {"expected_class": "concept_only", "legal": True},
        {"expected_class": "concept_only", "legal": False},
        {"expected_class": "concept_only", "legal": None},
    ]

    assert legal_rate(records) == 0.5
    assert legal_rate([{"expected_class": "concept_only", "legal": None}]) is None


def test_agreement_counts_paired_na_as_agreement():
    records = [{
        "labels_a": {"D1": 5, "D3": "n/a"},
        "labels_b": {"D1": 4, "D3": "n/a"},
    }]
    assert agreement_rate(records) == 1.0


def test_agreement_needs_second_annotator():
    assert agreement_rate([{"labels_a": {"D1": 5}}]) is None


def test_report_passed_thresholds():
    ok = Report(20, 2, legal=0.95, agreement=0.8, kappa={"D1": 0.6, "D3": 0.7})
    assert ok.passed()
    weak = Report(20, 2, legal=0.94, agreement=0.9, kappa={"D1": 0.9, "D3": 0.9})
    assert not weak.passed()


def test_report_render_says_unknown_when_missing(tmp_path):
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps([
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D2": 5, "D3": "n/a", "D4": 5}},
        {"case_id": "s02", "expected_class": "rejected", "legal": False},
    ], ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)
    text = report.render()

    assert report.n_records == 2 and report.n_rejected == 1
    assert report.legal == 1.0
    assert report.agreement is None and report.kappa["D1"] is None
    assert "无法计算（缺第二标注者）" in text
    assert "未通过或数据不足" in text


# ---------- 模板与「算不出」的程序行为 ----------
def test_template_without_second_annotator_reports_unknown():
    """labels_b 全为 null：κ 与 D1/D3 一致率都必须是 None，文案要说「缺第二标注者」。"""
    report = evaluate(TEMPLATE)

    assert report.kappa == {"D1": None, "D3": None}
    assert report.agreement is None

    text = report.render()
    assert "D1/D3 一致率 无法计算（缺第二标注者）" in text
    assert "κ(D1) 无法计算" in text
    assert "κ(D3) 无法计算" in text
    assert "未通过或数据不足" in text


def test_single_annotator_still_gets_legal_rate():
    """只有一位标注者时，合法率照样可算（rejected 不计入分母）。"""
    report = evaluate(TEMPLATE)

    assert report.n_records == 10
    assert report.n_rejected == 2
    assert report.legal == 1.0          # 8 条非 rejected 全部结构合法
    assert report.agreement is None


def test_same_bucket_everywhere_kappa_is_none_not_one(tmp_path):
    """两位标注者都在同一档时 pe == 1.0，κ 无定义——必须 None，不能报 1.0。"""
    records = [
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 5, "D3": "n/a"}},
        {"case_id": "s02", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 4, "D3": "n/a"}, "labels_b": {"D1": 4, "D3": "n/a"}},
    ]
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)

    assert report.kappa["D1"] is None
    assert report.kappa["D1"] != 1.0
    assert report.agreement == 1.0      # 一致率可算（两份标注都在），κ 不可算


def test_zero_variance_column_rendered_distinctly(tmp_path):
    """P14 真实场景：a 列全 high（金标入选门槛 D1≥4 所致），κ 必须报零方差而不是 0.000。"""
    records = [
        {"case_id": f"s0{i}", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 4, "D3": "n/a"}}
        for i in range(1, 5)
    ] + [{"case_id": "s05", "expected_class": "concept_only", "legal": True,
          "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 3, "D3": "n/a"}}]
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)
    text = report.render()

    assert report.kappa["D1"] is None
    assert report.zero_variance == {"D1", "D3"}   # 夹具里 D3 两列也全是 n/a → 同样零方差
    assert "κ(D1) 无法计算（零方差列，无解释力）" in text
    # 防误导：κ 行不得出现 0.000（合法值但无解释力，与「无法计算」含义不同）
    kappa_lines = [line for line in text.splitlines() if line.startswith("κ")]
    assert kappa_lines == ["κ(D1) 无法计算（零方差列，无解释力）", "κ(D3) 无法计算（零方差列，无解释力）"]
    assert "需在未筛选样本集上另行测量" in text


# ---------- 「算不出」要能指出缺哪几条 ----------
def test_partial_second_annotator_never_yields_metrics(tmp_path):
    """只有一半记录有第二标注者：不得拿子集凑 κ / 一致率，且要点名缺的那条。"""
    records = [
        {"case_id": "s01", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 5, "D3": "n/a"}, "labels_b": {"D1": 4, "D3": "n/a"}},
        {"case_id": "s02", "expected_class": "concept_only", "legal": True,
         "labels_a": {"D1": 3, "D3": "n/a"}, "labels_b": None},
    ]
    path = tmp_path / "eval_runs.json"
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    report = evaluate(path)

    assert report.agreement is None
    assert report.kappa == {"D1": None, "D3": None}
    assert report.unannotated == ["s02"]
    assert "待补第二标注者：1 条（s02）" in report.render()


def test_template_names_every_missing_annotator():
    """模板里 8 条非 rejected 全缺第二标注者：报告得把数量和样例名字都摆出来。"""
    report = evaluate(TEMPLATE)

    assert len(report.unannotated) == 8
    assert "待补第二标注者：8 条（gold_01、gold_02、gold_03、gold_04、gold_06 等）" in report.render()
```


#### `tests/test_p14_tools.py`

> 类型 `py` ｜ 大小 5.1KB ｜ 行数 109

```python
"""工作单与分数写回的测试：独立性的红线是工作单里绝不出现任何已有分数。"""
import json
from pathlib import Path
from typing import Any

import pytest

from scripts.fill_labels import collect_scores
from scripts.make_worksheet import render_worksheet

RECORD_A = {
    "case_id": "gold_01", "expected_class": "concept_only",
    "knowledge": "Hybrid 召回 与 单路向量召回", "labels_a": {"D1": 5, "D2": 5, "D3": "n/a", "D4": 5},
    "labels_b": None,
    "architect_graph": {"submodels": [
        {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
         "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
         "contrast_set": ["单路向量召回"], "relation_type": None, "mediators": []}],
        "deps": []},
}
RECORD_REL = {
    "case_id": "gold_03", "expected_class": "relation_with_context",
    "knowledge": "召回策略 与 召回率 的关系", "labels_a": {"D1": 4, "D2": 4, "D3": 4, "D4": 4},
    "architect_graph": {"submodels": [], "deps": [
        {"from": "sm1", "to": "sm3", "kind": "required"}]},
}


def test_worksheet_shows_structure_but_never_scores():
    """独立性红线：工作单必须包含打分要看的结构，也绝不能泄露 labels_a。"""
    text = render_worksheet([RECORD_A, RECORD_REL])

    assert "gold_01" in text and "Hybrid 召回" in text
    assert "| sm1 |" in text and "单路向量召回" in text       # 负概念可见
    assert "sm1 → sm3（required）" in text                    # 依赖可见
    # 独立性红线：labels_a 的分数值绝不能出现在工作单里（提示语里提到这个词没关系）
    assert '"D1": 5' not in text and '"D2": 5' not in text and '"D3": "n/a"' not in text
    assert "D3 记 n/a" in text and "D3 1–5" in text           # 两种口径都提示


def test_collect_scores_rejects_na_on_relation_case():
    args = type("Args", (), {"D1": "4", "D2": "4", "D3": "n/a", "D4": "4"})()
    with pytest.raises(SystemExit, match="concept_only"):
        collect_scores(args, "relation_with_context")


def test_collect_scores_accepts_na_only_on_d3():
    args = type("Args", (), {"D1": "5", "D2": "4", "D3": "n/a", "D4": "5"})()
    assert collect_scores(args, "concept_only") == {"D1": 5, "D2": 4, "D3": "n/a", "D4": 5}

    bad = type("Args", (), {"D1": "n/a", "D2": "4", "D3": "4", "D4": "5"})()
    with pytest.raises(SystemExit, match="D1 不允许"):
        collect_scores(bad, "concept_only")

    six = type("Args", (), {"D1": "6", "D2": "4", "D3": "4", "D4": "5"})()
    with pytest.raises(SystemExit, match="D1='6'"):
        collect_scores(six, "concept_only")


def test_fill_labels_roundtrip(tmp_path: Path):
    """写回后 labels_b 落盘、其它字段不动、rejected 拒绝写入。"""
    import scripts.fill_labels as fill

    path = tmp_path / "eval_runs.json"
    records = [dict(RECORD_A), dict(RECORD_REL),
               {"case_id": "gold_08", "expected_class": "rejected", "labels_b": None}]
    path.write_text(json.dumps(records, ensure_ascii=False), encoding="utf-8")

    code = fill.main(["gold_03", "--in", str(path), "--d1", "4", "--d2", "4", "--d3", "5", "--d4", "4"])
    assert code == 1        # 还有 1 条未填（gold_01），ready=False → 退出码 1

    saved: list[dict[str, Any]] = json.loads(path.read_text(encoding="utf-8"))
    assert saved[1]["labels_b"] == {"D1": 4, "D2": 4, "D3": 5, "D4": 4}
    assert saved[0]["labels_b"] == RECORD_A["labels_b"]      # 没动的记录原样
    assert saved[0]["labels_a"] == RECORD_A["labels_a"]

    with pytest.raises(SystemExit, match="rejected"):
        fill.main(["gold_08", "--in", str(path), "--d1", "3", "--d2", "3", "--d3", "3", "--d4", "3"])


def test_annotation_status_counts_by_column():
    """两遍标注分别统计：labels_a 填满而 labels_b 未动时，两列的 ready 必须各自独立。"""
    from learningdiagnoser.eval.labels import annotation_status

    records = [dict(RECORD_A), dict(RECORD_REL)]
    a_status = annotation_status(records, column="labels_a")
    b_status = annotation_status(records, column="labels_b")

    assert a_status.ready and a_status.annotated == ["gold_01", "gold_03"]
    assert not b_status.ready and len(b_status.missing) == 2


def test_fill_labels_column_a_roundtrip(tmp_path: Path):
    """抽样集第一遍：--column a 写 labels_a，labels_b 原样不动，完成度按 a 列报。"""
    import scripts.fill_labels as fill

    path = tmp_path / "sample_runs.json"
    record = dict(RECORD_REL)
    record["labels_a"] = None
    record["labels_b"] = None     # 真实 sample_runs.json 里两列都存在且初始为 null
    path.write_text(json.dumps([record], ensure_ascii=False), encoding="utf-8")

    code = fill.main(["gold_03", "--in", str(path), "--column", "a",
                      "--d1", "5", "--d2", "4", "--d3", "5", "--d4", "4"])
    assert code == 0        # a 列全满 → ready

    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved[0]["labels_a"] == {"D1": 5, "D2": 4, "D3": 5, "D4": 4}
    assert saved[0]["labels_b"] is None     # 第二遍还没打，不得被动过
```


#### `tests/test_sample_m0.py`

> 类型 `py` ｜ 大小 1.7KB ｜ 行数 49

```python
"""sample_m0.summarize 的诚实性测试：分母只算测过的，失败要能归因到 R 规则。"""
from typing import Any

from learningdiagnoser.schema.issue import Issue
from scripts.sample_m0 import summarize


def never_legal(_graph: dict[str, Any]) -> list[Issue]:
    return [Issue("R2", "negative_empty", "/submodels/0/output_space/negative", "判别模型必须有负概念")]


def all_legal(_graph: dict[str, Any]) -> list[Issue]:
    return []


def rec(case_id: str, expected: str = "concept_only") -> dict[str, Any]:
    return {"case_id": case_id, "expected_class": expected}


def test_rate_counts_only_measured():
    graphs = {"gold_01": {"submodels": []}, "gold_02": None}
    text = summarize([rec("gold_01"), rec("gold_02"), rec("gold_03")], graphs, validate=all_legal)

    assert "结构合法率 1/1 = 100.00%" in text
    assert "未测：gold_02、gold_03" in text


def test_failures_carry_rule_evidence():
    graphs = {"gold_01": {"submodels": []}, "gold_02": {"submodels": []}}
    text = summarize([rec("gold_01"), rec("gold_02")], graphs, validate=never_legal)

    assert "结构合法率 0/2 = 0.00%" in text
    assert "gold_01: R2:negative_empty" in text


def test_rejected_never_enters_denominator():
    graphs = {"gold_08": None, "gold_01": {"submodels": []}}
    text = summarize(
        [rec("gold_01"), rec("gold_08", "rejected"), rec("extra_memory_options", "rejected")],
        graphs, validate=never_legal)

    assert "样本 3 条（rejected 2）" in text
    assert "结构合法率 0/1 = 0.00%" in text


def test_no_measured_sample_says_so():
    text = summarize([rec("gold_01")], {"gold_01": None}, validate=all_legal)

    assert "结构合法率 0/0（无可统计样本）" in text
```


#### `tests/test_secrets.py`

> 类型 `py` ｜ 大小 2.0KB ｜ 行数 53

```python
"""凭据不许出现在源码里：这条测试就是防下一次手滑把 key 写进仓库。

教训：config.py 曾被直接写入明文 DeepSeek key，并且随 git add -A 进了历史。
从此把「源码里不许有密钥」变成可执行断言，而不是靠提交前肉眼过一遍。
"""
import re
from pathlib import Path

import pytest

from learningdiagnoser.core import config

SRC = Path(__file__).parent.parent / "src"
# 只认形如 sk-xxxx 的长串，避免把文档里的 "sk-***" 占位符误判；测试自身不写任何真实 key
KEY_PATTERN = re.compile(r"sk-[A-Za-z0-9_\-]{16,}")


def test_no_credential_in_source():
    offenders = [
        f"{path.relative_to(SRC)}:{lineno}"
        for path in sorted(SRC.rglob("*.py"))
        if "__pycache__" not in path.parts
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if KEY_PATTERN.search(line)
    ]
    assert offenders == [], "源码里出现疑似密钥：" + ", ".join(offenders)


def test_api_key_requires_env(monkeypatch):
    """没有环境变量就必须报错，不能回退到一个写死在仓库里的默认值。"""
    monkeypatch.delenv(config.API_KEY_ENV, raising=False)

    with pytest.raises(RuntimeError, match=config.API_KEY_ENV):
        config.api_key()


def test_api_key_reads_env(monkeypatch):
    monkeypatch.setenv(config.API_KEY_ENV, "placeholder-for-test")

    assert config.api_key() == "placeholder-for-test"


def test_api_key_env_is_a_variable_name_not_the_key():
    """API_KEY_ENV 存的是环境变量的名字。把 key 填这里，程序会去找一个叫 sk-... 的变量，永远取不到。"""
    assert config.API_KEY_ENV == "DEEPSEEK_API_KEY"
    assert not config.API_KEY_ENV.startswith("sk-")


def test_settings_keeps_no_credential_attribute():
    """凭据不挂在 Settings 上：配置对象只放可公开的运行参数。"""
    names = {name for name in dir(config.Settings) if not name.startswith("_")}

    assert not {name for name in names if "KEY" in name.upper() or "SECRET" in name.upper()}
```


#### `tests/test_target_graph.py`

> 类型 `py` ｜ 大小 5.0KB ｜ 行数 180

```python
"""三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。"""
import copy
import json
from pathlib import Path

import pytest

from learningdiagnoser.validators.target_graph_rules import (
    check_factor_binding,
    is_valid,
    rules_hit,
    validate_target_graph,
)

DATA = Path(__file__).parent / "fixtures" / "gold"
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
