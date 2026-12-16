# pythonProject


## 一、项目概览

- 根目录：`I:/Inbox/LearningDiagnoser/pythonProject`
- 目录数：92
- 文件数：395
- 文件类型分布：.py 174，.md 102，.json 67，.ts 18，.vue 11，(无扩展名) 9，.txt 6，.example 2，.local 1，.yml 1


## 二、目录骨架

```text
pythonProject/
├── backend/
│   ├── agents/
│   │   # Agent 模块：智能体定义与协作
│   │   ├── architect/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   ├── chat_memory/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   └── state.py
│   │   ├── coach/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   ├── session.py
│   │   │   └── state.py
│   │   ├── critic/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   ├── diagnostician/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   ├── examiner/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   ├── intake/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   ├── material_smith/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   ├── replanner/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── graph.py
│   │   │   ├── nodes.py
│   │   │   ├── prompts.py
│   │   │   └── state.py
│   │   └── __init__.py
│   ├── api/
│   │   # 接口层：HTTP / REST / SSE 路由与请求处理
│   │   ├── v1/
│   │   │
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── learning.py
│   │   │   ├── pipeline.py
│   │   │   └── unified_chat.py
│   │   ├── __init__.py
│   │   └── router.py
│   ├── core/
│   │   # 核心层：主流程、编排、公共逻辑
│   │   ├── __init__.py
│   │   ├── exceptions.py
│   │   ├── knowledge.py
│   │   ├── learning_loop.py
│   │   ├── llm_factory.py
│   │   ├── logger.py
│   │   ├── memory.py
│   │   ├── observability.py
│   │   ├── orchestrator.py
│   │   ├── retry.py
│   │   └── security.py
│   ├── db/
│   │   # 数据访问：数据库连接、会话、CRUD 封装
│   │   ├── __init__.py
│   │   ├── chat_store.py
│   │   ├── learning_store.py
│   │   ├── migrations.py
│   │   ├── pipeline_store.py
│   │   └── seed.py
│   ├── mcp/
│   │
│   │   ├── __init__.py
│   │   ├── client.py
│   │   ├── graph_search_server.py
│   │   └── rule_check_server.py
│   ├── rules/
│   │
│   │   ├── __init__.py
│   │   ├── issue.py
│   │   ├── material.py
│   │   ├── material_rules.py
│   │   └── target_graph_rules.py
│   ├── __init__.py
│   ├── config.py
│   ├── dependencies.py
│   └── main.py
├── docs/
│   # 文档：说明与设计文档
│   ├── AI学诊助手设计方案.md
│   ├── annotation_worksheet.md
│   ├── annotation_worksheet_samples.md
│   └── 页面接口对照表.md
├── frontend/
│   # 前端：页面与交互
│   ├── e2e/
│   │
│   │   └── flows.spec.ts
│   ├── src/
│   │
│   │   ├── api/
│   │   │   # 接口层：HTTP / REST / SSE 路由与请求处理
│   │   │   ├── auth.ts
│   │   │   ├── chat.ts
│   │   │   ├── client.ts
│   │   │   ├── learning.ts
│   │   │   ├── pipeline.ts
│   │   │   └── sse.ts
│   │   ├── components/
│   │   │
│   │   │   ├── layout/
│   │   │   │
│   │   │   │   └── AppLayout.vue
│   │   │   ├── JianggouList.vue
│   │   │   ├── JianggouParagraph.vue
│   │   │   └── TargetGraphCanvas.vue
│   │   ├── router/
│   │   │   # 接口层：HTTP / REST / SSE 路由与请求处理
│   │   │   └── index.ts
│   │   ├── stores/
│   │   │
│   │   │   ├── auth.ts
│   │   │   └── learning.ts
│   │   ├── utils/
│   │   │   # 工具库：通用函数与辅助类
│   │   │   ├── jianggou.ts
│   │   │   ├── jianggouSamples.ts
│   │   │   ├── markdown.ts
│   │   │   └── terms.ts
│   │   ├── views/
│   │   │   # 接口层：HTTP / REST / SSE 路由与请求处理
│   │   │   ├── chat/
│   │   │   │
│   │   │   │   └── UnifiedChatView.vue
│   │   │   ├── graph/
│   │   │   │
│   │   │   ├── knowledge/
│   │   │   │
│   │   │   │   └── KnowledgeStructureView.vue
│   │   │   ├── learning/
│   │   │   │
│   │   │   │   └── LearningSessionView.vue
│   │   │   ├── pipeline/
│   │   │   │
│   │   │   │   └── PipelineDebugView.vue
│   │   │   ├── DashboardView.vue
│   │   │   └── LoginView.vue
│   │   ├── App.vue
│   │   ├── env.d.ts
│   │   └── main.ts
│   ├── test-results/
│   │
│   │   └── .last-run.json
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   ├── playwright.config.ts
│   ├── tsconfig.json
│   └── vite.config.ts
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
│       ├── LearningDiagnoser-v3.md
│       ├── LearningDiagnoser-v4.md
│       ├── LearningDiagnoser-v5.md
│       ├── LearningDiagnoser-v6.md
│       ├── 历史对话01-系统设计.md
│       ├── 历史对话02-Pycharm-Qoder.md
│       └── 学诊 LearningDiagnoser：基于《学习观》的多智能体学习诊断系统.md
├── legacy/
│   ├── scripts/
│   │   # 脚本：部署、初始化、运维脚本
│   │   ├── _diag_runs.py
│   │   ├── _diag_smoke.py
│   │   ├── backfill_eval.py
│   │   ├── build_sample_runs.py
│   │   ├── check_labels.py
│   │   ├── demo_critic.py
│   │   ├── demo_fully_valid.py
│   │   ├── fill_labels.py
│   │   ├── make_worksheet.py
│   │   ├── run_architect_live.py
│   │   ├── run_pipeline_live.py
│   │   └── sample_m0.py
│   ├── src/
│   │
│   │   ├── learningdiagnoser/
│   │   │
│   │   │   ├── agents/
│   │   │   │   # Agent 模块：智能体定义与协作
│   │   │   │   ├── __init__.py
│   │   │   │   ├── architect.py
│   │   │   │   ├── critic.py
│   │   │   │   └── material_smith.py
│   │   │   ├── core/
│   │   │   │   # 核心层：主流程、编排、公共逻辑
│   │   │   │   ├── __init__.py
│   │   │   │   ├── config.py
│   │   │   │   ├── env.py
│   │   │   │   ├── exceptions.py
│   │   │   │   ├── live.py
│   │   │   │   ├── llm.py
│   │   │   │   ├── logging.py
│   │   │   │   └── retry.py
│   │   │   ├── eval/
│   │   │   │   # 评测：基准与效果评估
│   │   │   │   ├── __init__.py
│   │   │   │   ├── backfill.py
│   │   │   │   ├── labels.py
│   │   │   │   └── metrics.py
│   │   │   ├── schema/
│   │   │   │   # 数据模型：ORM / Pydantic 结构与表定义
│   │   │   │   ├── __init__.py
│   │   │   │   ├── issue.py
│   │   │   │   └── material.py
│   │   │   ├── validators/
│   │   │   │
│   │   │   │   ├── __init__.py
│   │   │   │   ├── material_rules.py
│   │   │   │   └── target_graph_rules.py
│   │   │   ├── __init__.py
│   │   │   └── cli.py
│   │   └── learningdiagnoser.egg-info/
│   │
│   │       ├── dependency_links.txt
│   │       ├── entry_points.txt
│   │       ├── PKG-INFO
│   │       ├── requires.txt
│   │       ├── SOURCES.txt
│   │       └── top_level.txt
│   ├── tests/
│   │   # 测试：单元测试与集成测试
│   │   ├── fixtures/
│   │   │
│   │   │   ├── gold/
│   │   │   │
│   │   │   │   ├── gold_01_hybrid_recall.json
│   │   │   │   ├── gold_02_recall_vs_precision.json
│   │   │   │   ├── gold_03_recall_strategy.json
│   │   │   │   ├── gold_04_reranker.json
│   │   │   │   ├── gold_05_function.json
│   │   │   │   ├── gold_06_even_number.json
│   │   │   │   ├── gold_07_cephalosporin_alcohol.json
│   │   │   │   ├── gold_08_tcp_handshake.json
│   │   │   │   ├── gold_09_learning_rate.json
│   │   │   │   └── gold_10_routing_design.json
│   │   │   ├── eval_runs.json
│   │   │   ├── eval_runs.real.json
│   │   │   ├── eval_runs.template.json
│   │   │   ├── m0_samples.json
│   │   │   └── sample_runs.json
│   │   ├── conftest.py
│   │   ├── test_architect.py
│   │   ├── test_architecture.py
│   │   ├── test_backfill.py
│   │   ├── test_build_sample_runs.py
│   │   ├── test_core.py
│   │   ├── test_critic.py
│   │   ├── test_gold_drafts.py
│   │   ├── test_labels.py
│   │   ├── test_live.py
│   │   ├── test_material.py
│   │   ├── test_material_smith.py
│   │   ├── test_metrics.py
│   │   ├── test_p14_tools.py
│   │   ├── test_sample_m0.py
│   │   ├── test_secrets.py
│   │   └── test_target_graph.py
│   ├── Makefile
│   └── pyproject.toml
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
│   ├── sample_10/
│   │
│   │   └── graph.json
│   └── smoke_01/
│       ├── critic.json
│       ├── graph.json
│       └── materials.json
├── scripts/
│   # 脚本：部署、初始化、运维脚本
│   ├── init_db.sql
│   ├── seed_data.py
│   ├── verify_env.py
│   └── verify_frontend.py
├── tests/
│   # 测试：单元测试与集成测试
│   ├── fixtures/
│   │
│   │   └── gold/
│   │
│   │       ├── gold_01_hybrid_recall.json
│   │       ├── gold_02_recall_vs_precision.json
│   │       ├── gold_03_recall_strategy.json
│   │       ├── gold_04_reranker.json
│   │       ├── gold_05_function.json
│   │       ├── gold_06_even_number.json
│   │       ├── gold_07_cephalosporin_alcohol.json
│   │       ├── gold_08_tcp_handshake.json
│   │       ├── gold_09_learning_rate.json
│   │       └── gold_10_routing_design.json
│   ├── conftest.py
│   ├── test_api.py
│   ├── test_architect.py
│   ├── test_auth.py
│   ├── test_chat_memory.py
│   ├── test_chat_store.py
│   ├── test_coach.py
│   ├── test_config.py
│   ├── test_critic.py
│   ├── test_db.py
│   ├── test_diagnostician.py
│   ├── test_examiner.py
│   ├── test_exceptions.py
│   ├── test_h1_knowledge_info.py
│   ├── test_h2_verify_materials.py
│   ├── test_h3_knowledge_structure.py
│   ├── test_h4_learning_loop.py
│   ├── test_h5_pipeline_stream.py
│   ├── test_intake.py
│   ├── test_integration_chat.py
│   ├── test_knowledge.py
│   ├── test_llm_factory.py
│   ├── test_logger.py
│   ├── test_material_smith.py
│   ├── test_mcp_integration.py
│   ├── test_mcp_tools.py
│   ├── test_memory.py
│   ├── test_observability.py
│   ├── test_orchestrator.py
│   ├── test_replanner.py
│   ├── test_retry.py
│   ├── test_rules.py
│   ├── test_unified_chat_history.py
│   ├── test_unified_chat_route.py
│   └── test_unified_chat_stream.py
├── .env
├── .env.example
├── .env.local
├── .gitignore
├── AI学诊助手设计方案.md
├── docker-compose.yml
├── pytest.ini
├── Readme.md
└── requirements.txt
```


### 2.1 各目录职责与内容

| 目录 | 子项数 | 内容摘要 | 职责推断 |
| --- | --- | --- | --- |
| `pythonProject（根）` | 9 | (无)×2、.md×2、.example×1、.local×1、.yml×1 | — |
| `Instruction/M0` | 5 | (无)×5 | — |
| `Instruction/references` | 10 | .md×10 | — |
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
| `backend` | 4 | .py×4 | — |
| `backend/agents` | 1 | .py×1 | Agent 模块：智能体定义与协作 |
| `backend/agents/architect` | 5 | .py×5 | — |
| `backend/agents/chat_memory` | 4 | .py×4 | — |
| `backend/agents/coach` | 6 | .py×6 | — |
| `backend/agents/critic` | 5 | .py×5 | — |
| `backend/agents/diagnostician` | 5 | .py×5 | — |
| `backend/agents/examiner` | 5 | .py×5 | — |
| `backend/agents/intake` | 5 | .py×5 | — |
| `backend/agents/material_smith` | 5 | .py×5 | — |
| `backend/agents/replanner` | 5 | .py×5 | — |
| `backend/api` | 2 | .py×2 | 接口层：HTTP / REST / SSE 路由与请求处理 |
| `backend/api/v1` | 5 | .py×5 | — |
| `backend/core` | 11 | .py×11 | 核心层：主流程、编排、公共逻辑 |
| `backend/db` | 6 | .py×6 | 数据访问：数据库连接、会话、CRUD 封装 |
| `backend/mcp` | 4 | .py×4 | — |
| `backend/rules` | 5 | .py×5 | — |
| `docs` | 4 | .md×4 | 文档：说明与设计文档 |
| `frontend` | 6 | .json×2、.ts×2、.example×1、.html×1 | 前端：页面与交互 |
| `frontend/e2e` | 1 | .ts×1 | — |
| `frontend/src` | 3 | .ts×2、.vue×1 | — |
| `frontend/src/api` | 6 | .ts×6 | 接口层：HTTP / REST / SSE 路由与请求处理 |
| `frontend/src/components` | 3 | .vue×3 | — |
| `frontend/src/components/layout` | 1 | .vue×1 | — |
| `frontend/src/router` | 1 | .ts×1 | 接口层：HTTP / REST / SSE 路由与请求处理 |
| `frontend/src/stores` | 2 | .ts×2 | — |
| `frontend/src/utils` | 4 | .ts×4 | 工具库：通用函数与辅助类 |
| `frontend/src/views` | 2 | .vue×2 | 接口层：HTTP / REST / SSE 路由与请求处理 |
| `frontend/src/views/chat` | 1 | .vue×1 | — |
| `frontend/src/views/knowledge` | 1 | .vue×1 | — |
| `frontend/src/views/learning` | 1 | .vue×1 | — |
| `frontend/src/views/pipeline` | 1 | .vue×1 | — |
| `frontend/test-results` | 1 | .json×1 | — |
| `legacy` | 2 | (无)×1、.toml×1 | — |
| `legacy/scripts` | 12 | .py×12 | 脚本：部署、初始化、运维脚本 |
| `legacy/src/learningdiagnoser` | 2 | .py×2 | — |
| `legacy/src/learningdiagnoser.egg-info` | 6 | .txt×5、(无)×1 | — |
| `legacy/src/learningdiagnoser/agents` | 4 | .py×4 | Agent 模块：智能体定义与协作 |
| `legacy/src/learningdiagnoser/core` | 8 | .py×8 | 核心层：主流程、编排、公共逻辑 |
| `legacy/src/learningdiagnoser/eval` | 4 | .py×4 | 评测：基准与效果评估 |
| `legacy/src/learningdiagnoser/schema` | 3 | .py×3 | 数据模型：ORM / Pydantic 结构与表定义 |
| `legacy/src/learningdiagnoser/validators` | 3 | .py×3 | — |
| `legacy/tests` | 17 | .py×17 | 测试：单元测试与集成测试 |
| `legacy/tests/fixtures` | 5 | .json×5 | — |
| `legacy/tests/fixtures/gold` | 10 | .json×10 | — |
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
| `runs/smoke_01` | 3 | .json×3 | — |
| `scripts` | 4 | .py×3、.sql×1 | 脚本：部署、初始化、运维脚本 |
| `tests` | 35 | .py×35 | 测试：单元测试与集成测试 |
| `tests/fixtures/gold` | 10 | .json×10 | — |


## 三、文件清单

| 路径 | 类型 | 大小 | 行数 |
| --- | --- | --- | --- |
| `.env` | — | 0.4KB | — |
| `.env.example` | example | 1.0KB | — |
| `.env.local` | local | 0.7KB | — |
| `.gitignore` | — | 0.4KB | — |
| `AI学诊助手设计方案.md` | md | 62.4KB | — |
| `Readme.md` | md | 108.5KB | — |
| `docker-compose.yml` | yml | 3.2KB | — |
| `pytest.ini` | ini | 0.1KB | — |
| `requirements.txt` | txt | 0.7KB | — |
| `Instruction/M0/P0 项目上下文（每次新会话必贴）` | — | 1.6KB | — |
| `Instruction/M0/P1 · 目录迁移` | — | 1.4KB | — |
| `Instruction/M0/P2 · 地基层与契约层` | — | 1.2KB | — |
| `Instruction/M0/P3 · 统一入口与架构约束` | — | 1.0KB | — |
| `Instruction/M0/P4 · 修分片缺口（让 fully_valid 能真为 True）` | — | 0.9KB | — |
| `Instruction/references/LearningDiagnoser-v0.md` | md | 75.2KB | — |
| `Instruction/references/LearningDiagnoser-v1.md` | md | 126.6KB | — |
| `Instruction/references/LearningDiagnoser-v2.md` | md | 209.5KB | — |
| `Instruction/references/LearningDiagnoser-v3.md` | md | 253.7KB | — |
| `Instruction/references/LearningDiagnoser-v4.md` | md | 246.8KB | — |
| `Instruction/references/LearningDiagnoser-v5.md` | md | 737.7KB | — |
| `Instruction/references/LearningDiagnoser-v6.md` | md | 851.8KB | — |
| `Instruction/references/历史对话01-系统设计.md` | md | 45.0KB | — |
| `Instruction/references/历史对话02-Pycharm-Qoder.md` | md | 140.9KB | — |
| `Instruction/references/学诊 LearningDiagnoser：基于《学习观》的多智能体学习诊断系统.md` | md | 163.4KB | — |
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
| `backend/__init__.py` | py | 0.0KB | — |
| `backend/config.py` | py | 2.4KB | 68 |
| `backend/dependencies.py` | py | 2.3KB | 73 |
| `backend/main.py` | py | 3.5KB | 103 |
| `backend/agents/__init__.py` | py | 0.0KB | — |
| `backend/agents/architect/__init__.py` | py | 0.0KB | — |
| `backend/agents/architect/graph.py` | py | 2.5KB | 81 |
| `backend/agents/architect/nodes.py` | py | 7.6KB | 220 |
| `backend/agents/architect/prompts.py` | py | 4.9KB | 77 |
| `backend/agents/architect/state.py` | py | 1.0KB | 21 |
| `backend/agents/chat_memory/__init__.py` | py | 0.1KB | 2 |
| `backend/agents/chat_memory/graph.py` | py | 5.1KB | 136 |
| `backend/agents/chat_memory/nodes.py` | py | 2.8KB | 72 |
| `backend/agents/chat_memory/state.py` | py | 0.9KB | 20 |
| `backend/agents/coach/__init__.py` | py | 0.2KB | 2 |
| `backend/agents/coach/graph.py` | py | 2.9KB | 90 |
| `backend/agents/coach/nodes.py` | py | 6.9KB | 203 |
| `backend/agents/coach/prompts.py` | py | 2.1KB | 48 |
| `backend/agents/coach/session.py` | py | 1.4KB | 47 |
| `backend/agents/coach/state.py` | py | 1.1KB | 24 |
| `backend/agents/critic/__init__.py` | py | 0.0KB | — |
| `backend/agents/critic/graph.py` | py | 2.4KB | 75 |
| `backend/agents/critic/nodes.py` | py | 3.7KB | 113 |
| `backend/agents/critic/prompts.py` | py | 2.0KB | 49 |
| `backend/agents/critic/state.py` | py | 1.0KB | 21 |
| `backend/agents/diagnostician/__init__.py` | py | 0.1KB | 2 |
| `backend/agents/diagnostician/graph.py` | py | 3.9KB | 100 |
| `backend/agents/diagnostician/nodes.py` | py | 9.6KB | 242 |
| `backend/agents/diagnostician/prompts.py` | py | 3.0KB | 52 |
| `backend/agents/diagnostician/state.py` | py | 1.2KB | 24 |
| `backend/agents/examiner/__init__.py` | py | 0.2KB | 2 |
| `backend/agents/examiner/graph.py` | py | 3.8KB | 107 |
| `backend/agents/examiner/nodes.py` | py | 11.0KB | 297 |
| `backend/agents/examiner/prompts.py` | py | 3.1KB | 52 |
| `backend/agents/examiner/state.py` | py | 1.2KB | 27 |
| `backend/agents/intake/__init__.py` | py | 0.2KB | 2 |
| `backend/agents/intake/graph.py` | py | 3.6KB | 97 |
| `backend/agents/intake/nodes.py` | py | 4.5KB | 131 |
| `backend/agents/intake/prompts.py` | py | 1.9KB | 35 |
| `backend/agents/intake/state.py` | py | 0.8KB | 19 |
| `backend/agents/material_smith/__init__.py` | py | 0.0KB | — |
| `backend/agents/material_smith/graph.py` | py | 2.6KB | 80 |
| `backend/agents/material_smith/nodes.py` | py | 11.5KB | 310 |
| `backend/agents/material_smith/prompts.py` | py | 2.9KB | 57 |
| `backend/agents/material_smith/state.py` | py | 1.1KB | 21 |
| `backend/agents/replanner/__init__.py` | py | 0.2KB | 2 |
| `backend/agents/replanner/graph.py` | py | 3.8KB | 101 |
| `backend/agents/replanner/nodes.py` | py | 8.2KB | 217 |
| `backend/agents/replanner/prompts.py` | py | 2.3KB | 44 |
| `backend/agents/replanner/state.py` | py | 1.3KB | 24 |
| `backend/api/__init__.py` | py | 0.0KB | — |
| `backend/api/router.py` | py | 0.6KB | 13 |
| `backend/api/v1/__init__.py` | py | 0.0KB | — |
| `backend/api/v1/auth.py` | py | 4.4KB | 146 |
| `backend/api/v1/learning.py` | py | 21.1KB | 554 |
| `backend/api/v1/pipeline.py` | py | 6.9KB | 178 |
| `backend/api/v1/unified_chat.py` | py | 27.7KB | 677 |
| `backend/core/__init__.py` | py | 0.0KB | — |
| `backend/core/exceptions.py` | py | 2.1KB | 63 |
| `backend/core/knowledge.py` | py | 2.5KB | 64 |
| `backend/core/learning_loop.py` | py | 16.0KB | 415 |
| `backend/core/llm_factory.py` | py | 5.3KB | 137 |
| `backend/core/logger.py` | py | 2.3KB | 65 |
| `backend/core/memory.py` | py | 5.4KB | 153 |
| `backend/core/observability.py` | py | 6.8KB | 195 |
| `backend/core/orchestrator.py` | py | 7.8KB | 224 |
| `backend/core/retry.py` | py | 8.9KB | 233 |
| `backend/core/security.py` | py | 1.5KB | 43 |
| `backend/db/__init__.py` | py | 0.0KB | — |
| `backend/db/chat_store.py` | py | 5.8KB | 172 |
| `backend/db/learning_store.py` | py | 15.3KB | 414 |
| `backend/db/migrations.py` | py | 5.2KB | 132 |
| `backend/db/pipeline_store.py` | py | 4.6KB | 118 |
| `backend/db/seed.py` | py | 1.6KB | 43 |
| `backend/mcp/__init__.py` | py | 0.1KB | 2 |
| `backend/mcp/client.py` | py | 3.6KB | 109 |
| `backend/mcp/graph_search_server.py` | py | 3.2KB | 98 |
| `backend/mcp/rule_check_server.py` | py | 2.6KB | 75 |
| `backend/rules/__init__.py` | py | 0.0KB | — |
| `backend/rules/issue.py` | py | 0.4KB | 16 |
| `backend/rules/material.py` | py | 0.9KB | 25 |
| `backend/rules/material_rules.py` | py | 6.2KB | 146 |
| `backend/rules/target_graph_rules.py` | py | 11.9KB | 274 |
| `docs/AI学诊助手设计方案.md` | md | 135.3KB | — |
| `docs/annotation_worksheet.md` | md | 8.2KB | — |
| `docs/annotation_worksheet_samples.md` | md | 14.7KB | — |
| `docs/页面接口对照表.md` | md | 8.8KB | — |
| `frontend/.env.example` | example | 0.2KB | — |
| `frontend/index.html` | html | 0.6KB | — |
| `frontend/package.json` | json | 0.6KB | — |
| `frontend/playwright.config.ts` | ts | 0.6KB | — |
| `frontend/tsconfig.json` | json | 0.5KB | — |
| `frontend/vite.config.ts` | ts | 0.9KB | — |
| `frontend/e2e/flows.spec.ts` | ts | 19.9KB | — |
| `frontend/src/App.vue` | vue | 0.2KB | — |
| `frontend/src/env.d.ts` | ts | 0.2KB | — |
| `frontend/src/main.ts` | ts | 0.3KB | — |
| `frontend/src/api/auth.ts` | ts | 0.8KB | — |
| `frontend/src/api/chat.ts` | ts | 0.6KB | — |
| `frontend/src/api/client.ts` | ts | 0.8KB | — |
| `frontend/src/api/learning.ts` | ts | 3.9KB | — |
| `frontend/src/api/pipeline.ts` | ts | 0.9KB | — |
| `frontend/src/api/sse.ts` | ts | 2.1KB | — |
| `frontend/src/components/JianggouList.vue` | vue | 0.6KB | — |
| `frontend/src/components/JianggouParagraph.vue` | vue | 4.0KB | — |
| `frontend/src/components/TargetGraphCanvas.vue` | vue | 22.3KB | — |
| `frontend/src/components/layout/AppLayout.vue` | vue | 1.9KB | — |
| `frontend/src/router/index.ts` | ts | 2.1KB | — |
| `frontend/src/stores/auth.ts` | ts | 1.1KB | — |
| `frontend/src/stores/learning.ts` | ts | 4.0KB | — |
| `frontend/src/utils/jianggou.ts` | ts | 8.7KB | — |
| `frontend/src/utils/jianggouSamples.ts` | ts | 2.1KB | — |
| `frontend/src/utils/markdown.ts` | ts | 1.0KB | — |
| `frontend/src/utils/terms.ts` | ts | 1.9KB | — |
| `frontend/src/views/DashboardView.vue` | vue | 5.5KB | — |
| `frontend/src/views/LoginView.vue` | vue | 2.3KB | — |
| `frontend/src/views/chat/UnifiedChatView.vue` | vue | 11.0KB | — |
| `frontend/src/views/knowledge/KnowledgeStructureView.vue` | vue | 8.7KB | — |
| `frontend/src/views/learning/LearningSessionView.vue` | vue | 38.6KB | — |
| `frontend/src/views/pipeline/PipelineDebugView.vue` | vue | 8.0KB | — |
| `frontend/test-results/.last-run.json` | json | 0.0KB | — |
| `legacy/Makefile` | — | 0.2KB | — |
| `legacy/pyproject.toml` | toml | 0.7KB | — |
| `legacy/scripts/_diag_runs.py` | py | 0.7KB | 13 |
| `legacy/scripts/_diag_smoke.py` | py | 1.0KB | 23 |
| `legacy/scripts/backfill_eval.py` | py | 1.9KB | 53 |
| `legacy/scripts/build_sample_runs.py` | py | 3.1KB | 67 |
| `legacy/scripts/check_labels.py` | py | 1.2KB | 38 |
| `legacy/scripts/demo_critic.py` | py | 1.7KB | 46 |
| `legacy/scripts/demo_fully_valid.py` | py | 1.1KB | 31 |
| `legacy/scripts/fill_labels.py` | py | 3.6KB | 86 |
| `legacy/scripts/make_worksheet.py` | py | 3.9KB | 105 |
| `legacy/scripts/run_architect_live.py` | py | 2.4KB | 68 |
| `legacy/scripts/run_pipeline_live.py` | py | 4.7KB | 113 |
| `legacy/scripts/sample_m0.py` | py | 5.4KB | 143 |
| `legacy/src/learningdiagnoser/__init__.py` | py | 0.0KB | — |
| `legacy/src/learningdiagnoser/cli.py` | py | 1.8KB | 61 |
| `legacy/src/learningdiagnoser.egg-info/PKG-INFO` | — | 0.3KB | — |
| `legacy/src/learningdiagnoser.egg-info/SOURCES.txt` | txt | 1.2KB | — |
| `legacy/src/learningdiagnoser.egg-info/dependency_links.txt` | txt | 0.0KB | — |
| `legacy/src/learningdiagnoser.egg-info/entry_points.txt` | txt | 0.1KB | — |
| `legacy/src/learningdiagnoser.egg-info/requires.txt` | txt | 0.0KB | — |
| `legacy/src/learningdiagnoser.egg-info/top_level.txt` | txt | 0.0KB | — |
| `legacy/src/learningdiagnoser/agents/__init__.py` | py | 0.0KB | — |
| `legacy/src/learningdiagnoser/agents/architect.py` | py | 10.2KB | 223 |
| `legacy/src/learningdiagnoser/agents/critic.py` | py | 5.3KB | 115 |
| `legacy/src/learningdiagnoser/agents/material_smith.py` | py | 12.4KB | 277 |
| `legacy/src/learningdiagnoser/core/__init__.py` | py | 0.0KB | — |
| `legacy/src/learningdiagnoser/core/config.py` | py | 2.0KB | 53 |
| `legacy/src/learningdiagnoser/core/env.py` | py | 1.4KB | 40 |
| `legacy/src/learningdiagnoser/core/exceptions.py` | py | 1.0KB | 31 |
| `legacy/src/learningdiagnoser/core/live.py` | py | 4.6KB | 109 |
| `legacy/src/learningdiagnoser/core/llm.py` | py | 6.7KB | 169 |
| `legacy/src/learningdiagnoser/core/logging.py` | py | 1.5KB | 44 |
| `legacy/src/learningdiagnoser/core/retry.py` | py | 1.2KB | 35 |
| `legacy/src/learningdiagnoser/eval/__init__.py` | py | 0.0KB | — |
| `legacy/src/learningdiagnoser/eval/backfill.py` | py | 4.0KB | 108 |
| `legacy/src/learningdiagnoser/eval/labels.py` | py | 3.2KB | 79 |
| `legacy/src/learningdiagnoser/eval/metrics.py` | py | 6.7KB | 164 |
| `legacy/src/learningdiagnoser/schema/__init__.py` | py | 0.0KB | — |
| `legacy/src/learningdiagnoser/schema/issue.py` | py | 0.4KB | 16 |
| `legacy/src/learningdiagnoser/schema/material.py` | py | 0.7KB | 21 |
| `legacy/src/learningdiagnoser/validators/__init__.py` | py | 0.0KB | — |
| `legacy/src/learningdiagnoser/validators/material_rules.py` | py | 6.1KB | 146 |
| `legacy/src/learningdiagnoser/validators/target_graph_rules.py` | py | 11.6KB | 274 |
| `legacy/tests/conftest.py` | py | 0.9KB | 36 |
| `legacy/tests/test_architect.py` | py | 6.8KB | 178 |
| `legacy/tests/test_architecture.py` | py | 4.1KB | 116 |
| `legacy/tests/test_backfill.py` | py | 4.5KB | 129 |
| `legacy/tests/test_build_sample_runs.py` | py | 3.6KB | 76 |
| `legacy/tests/test_core.py` | py | 5.5KB | 165 |
| `legacy/tests/test_critic.py` | py | 3.0KB | 85 |
| `legacy/tests/test_gold_drafts.py` | py | 1.9KB | 50 |
| `legacy/tests/test_labels.py` | py | 2.4KB | 71 |
| `legacy/tests/test_live.py` | py | 5.7KB | 149 |
| `legacy/tests/test_material.py` | py | 5.1KB | 133 |
| `legacy/tests/test_material_smith.py` | py | 9.6KB | 244 |
| `legacy/tests/test_metrics.py` | py | 7.7KB | 199 |
| `legacy/tests/test_p14_tools.py` | py | 5.1KB | 109 |
| `legacy/tests/test_sample_m0.py` | py | 1.7KB | 49 |
| `legacy/tests/test_secrets.py` | py | 2.0KB | 53 |
| `legacy/tests/test_target_graph.py` | py | 5.0KB | 180 |
| `legacy/tests/fixtures/eval_runs.json` | json | 33.8KB | — |
| `legacy/tests/fixtures/eval_runs.real.json` | json | 32.4KB | — |
| `legacy/tests/fixtures/eval_runs.template.json` | json | 3.9KB | — |
| `legacy/tests/fixtures/m0_samples.json` | json | 2.3KB | — |
| `legacy/tests/fixtures/sample_runs.json` | json | 80.1KB | — |
| `legacy/tests/fixtures/gold/gold_01_hybrid_recall.json` | json | 1.1KB | — |
| `legacy/tests/fixtures/gold/gold_02_recall_vs_precision.json` | json | 1.7KB | — |
| `legacy/tests/fixtures/gold/gold_03_recall_strategy.json` | json | 2.4KB | — |
| `legacy/tests/fixtures/gold/gold_04_reranker.json` | json | 1.1KB | — |
| `legacy/tests/fixtures/gold/gold_05_function.json` | json | 1.1KB | — |
| `legacy/tests/fixtures/gold/gold_06_even_number.json` | json | 1.0KB | — |
| `legacy/tests/fixtures/gold/gold_07_cephalosporin_alcohol.json` | json | 2.4KB | — |
| `legacy/tests/fixtures/gold/gold_08_tcp_handshake.json` | json | 0.9KB | — |
| `legacy/tests/fixtures/gold/gold_09_learning_rate.json` | json | 3.3KB | — |
| `legacy/tests/fixtures/gold/gold_10_routing_design.json` | json | 2.1KB | — |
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
| `runs/smoke_01/critic.json` | json | 0.3KB | — |
| `runs/smoke_01/graph.json` | json | 3.1KB | — |
| `runs/smoke_01/materials.json` | json | 17.9KB | — |
| `scripts/init_db.sql` | sql | 9.9KB | — |
| `scripts/seed_data.py` | py | 0.8KB | 29 |
| `scripts/verify_env.py` | py | 2.1KB | 66 |
| `scripts/verify_frontend.py` | py | 7.4KB | 195 |
| `tests/conftest.py` | py | 0.2KB | 8 |
| `tests/test_api.py` | py | 3.5KB | 116 |
| `tests/test_architect.py` | py | 9.8KB | 279 |
| `tests/test_auth.py` | py | 3.0KB | 95 |
| `tests/test_chat_memory.py` | py | 5.1KB | 150 |
| `tests/test_chat_store.py` | py | 5.0KB | 162 |
| `tests/test_coach.py` | py | 7.6KB | 213 |
| `tests/test_config.py` | py | 0.7KB | 27 |
| `tests/test_critic.py` | py | 4.0KB | 128 |
| `tests/test_db.py` | py | 1.5KB | 48 |
| `tests/test_diagnostician.py` | py | 8.1KB | 212 |
| `tests/test_examiner.py` | py | 7.7KB | 202 |
| `tests/test_exceptions.py` | py | 1.6KB | 49 |
| `tests/test_h1_knowledge_info.py` | py | 1.5KB | 51 |
| `tests/test_h2_verify_materials.py` | py | 5.2KB | 138 |
| `tests/test_h3_knowledge_structure.py` | py | 14.9KB | 417 |
| `tests/test_h4_learning_loop.py` | py | 23.0KB | 557 |
| `tests/test_h5_pipeline_stream.py` | py | 4.8KB | 144 |
| `tests/test_intake.py` | py | 5.4KB | 156 |
| `tests/test_integration_chat.py` | py | 3.2KB | 95 |
| `tests/test_knowledge.py` | py | 3.2KB | 89 |
| `tests/test_llm_factory.py` | py | 1.0KB | 42 |
| `tests/test_logger.py` | py | 1.0KB | 30 |
| `tests/test_material_smith.py` | py | 6.8KB | 186 |
| `tests/test_mcp_integration.py` | py | 3.9KB | 110 |
| `tests/test_mcp_tools.py` | py | 7.0KB | 210 |
| `tests/test_memory.py` | py | 2.8KB | 87 |
| `tests/test_observability.py` | py | 9.4KB | 306 |
| `tests/test_orchestrator.py` | py | 5.9KB | 200 |
| `tests/test_replanner.py` | py | 7.6KB | 214 |
| `tests/test_retry.py` | py | 2.5KB | 99 |
| `tests/test_rules.py` | py | 2.6KB | 89 |
| `tests/test_unified_chat_history.py` | py | 5.8KB | 180 |
| `tests/test_unified_chat_route.py` | py | 4.2KB | 136 |
| `tests/test_unified_chat_stream.py` | py | 8.4KB | 251 |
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
| `backend/config.py` | 配置模型：每个类属性对应 .env.local 里的一项配置（大小写不敏感）。 | 类：Settings ｜ 函数：database_url、get_settings ｜ 依赖：functools、pydantic_settings |
| `backend/dependencies.py` | FastAPI 依赖：获取异步数据库会话，自动提交 / 回滚 / 关闭。 | 函数：get_db、get_current_user ｜ 依赖：collections.abc、fastapi、fastapi.security、jose、sqlalchemy.ext.asyncio、backend.config |
| `backend/main.py` | backend/main.py | 路由：GET /health ｜ 函数：lifespan、health ｜ 依赖：os、sys、contextlib、fastapi、fastapi.middleware.cors、backend.api.router、backend.config、backend.core.llm_factory |
| `backend/agents/architect/graph.py` | 装配靶图拆解图： START → generate → validate ─(ok)→ END ├─(repair)→ repair → validate └─(degrade)→ degrade → | 函数：build_architect_graph、run_architect、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.architect.nodes、backend.agents.architect.state、backend.core.exceptions、backend.core.retry |
| `backend/agents/architect/nodes.py` | 结构化输出对象 / dict 统一转成靶图 dict。 | 类：SubModelOutput、DepOutput、TargetGraphOutput ｜ 函数：_to_graph_dict、_issue_to_dict、normalize_concept_only_graph、_call_llm、generate_node、repair_node、validate_node、route_after_validate、degrade_node、_revalidate ｜ 依赖：typing、pydantic、backend.agents.architect.prompts、backend.agents.architect.state、backend.core.exceptions、backend.core.llm_factory、backend.rules.target_graph_rules |
| `backend/agents/architect/prompts.py` | 你是学习诊断系统的靶图拆解器。输出必须是一个合法 JSON 对象（由结构化输出绑定），不写解释。 必须同时满足以下硬约束（任一条不满足都会被打回重写）： 1. knowledge_class 只能是  | 函数：build_user_prompt ｜ 依赖：json |
| `backend/agents/architect/state.py` | backend/agents/architect/state.py | 类：ArchitectState ｜ 依赖：typing |
| `backend/agents/chat_memory/__init__.py` | backend/agents/chat_memory/__init__.py | — |
| `backend/agents/chat_memory/graph.py` | 装配会话记忆图并绑定 chat 专属 MemorySaver。 | 函数：build_chat_memory_graph、record_chat_turn、load_chat_history ｜ 依赖：typing、langchain_core.messages、langgraph.graph、backend.agents.chat_memory.nodes、backend.agents.chat_memory.state、backend.core.logger、backend.core.memory |
| `backend/agents/chat_memory/nodes.py` | 每轮第一个节点：裁剪滑动窗口、重算轮数、判定本轮是否到达摘要压缩点。 | 函数：load_memory_node、save_memory_node ｜ 依赖：typing、langchain_core.messages、backend.agents.chat_memory.state、backend.core.logger、backend.core.memory、backend.db.chat_store、backend.dependencies |
| `backend/agents/chat_memory/state.py` | backend/agents/chat_memory/state.py | 类：ChatMemoryState ｜ 依赖：typing、langchain_core.messages、langgraph.graph.message |
| `backend/agents/coach/__init__.py` | backend/agents/coach/__init__.py | — |
| `backend/agents/coach/graph.py` | 装配学习执行状态机。 | 函数：build_coach_graph、run_coach ｜ 依赖：typing、langgraph.graph、backend.agents.coach.nodes、backend.agents.coach.state、backend.core.exceptions |
| `backend/agents/coach/nodes.py` | 按 deps 做拓扑排序（Kahn 算法；同层保持子模型声明顺序；有环兜底按原序补尾）。 | 函数：order_submodels、organize_node、_split、_stage、schedule_node、step_node、advance_node、route_after_step ｜ 依赖：collections、typing、backend.agents.coach.prompts、backend.agents.coach.state |
| `backend/agents/coach/prompts.py` | 定向阶段提示：bottom_up 先看例子，top_down 先看规则。 | 函数：orient_instruction、practice_instruction、variant_instruction、feedback_instruction |
| `backend/agents/coach/session.py` | 把阶段化会话计划包装成可逐步推进的游标会话。 | 类：CoachSession ｜ 函数：__init__、stages、total_steps、finished、current、advance、progress、to_dict、from_dict ｜ 依赖：typing |
| `backend/agents/coach/state.py` | backend/agents/coach/state.py | 类：CoachState ｜ 依赖：typing |
| `backend/agents/critic/graph.py` | 装配语义评审图： START → score（六维打分）→ judge（阈值判定 C1–C6）→ END | 函数：build_critic_graph、run_critic、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.critic.nodes、backend.agents.critic.prompts、backend.agents.critic.state、backend.core.exceptions、backend.core.retry |
| `backend/agents/critic/nodes.py` | LLM 结构化输出：六维固定键 + 低分理由。 | 类：CriticDimensionIssue、CriticScoresOutput ｜ 函数：_to_dict、score_node、judge_node ｜ 依赖：typing、pydantic、backend.agents.critic.prompts、backend.agents.critic.state、backend.core.exceptions、backend.core.llm_factory |
| `backend/agents/critic/prompts.py` | 你是学习材料质检员。对六个维度各打 1–5 分（整数或一位小数），低于 3 分的维度必须在 issues 里说明材料哪里不满足要求。 维度含义： - alignment 下上对齐：材料与靶图的学习路径 | 函数：build_critic_prompt ｜ 依赖：json、typing |
| `backend/agents/critic/state.py` | backend/agents/critic/state.py | 类：CriticState ｜ 依赖：typing |
| `backend/agents/diagnostician/__init__.py` | backend/agents/diagnostician/__init__.py | — |
| `backend/agents/diagnostician/graph.py` | 装配学况诊断图：START → diagnose → advise → END | 函数：build_diagnostician_graph、run_diagnostician、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.diagnostician.nodes、backend.agents.diagnostician.prompts、backend.agents.diagnostician.state、backend.agents.intake.nodes、backend.core.exceptions、backend.core.retry |
| `backend/agents/diagnostician/nodes.py` | 某一维度的一般新手先验条目（LLM 漏项或三层兜底时使用）。 第 34 章：没有知识结构（历史信息）时，以一般人在学习该知识时的普遍状态作先验。 | 类：DiagnosisItemOutput、DiagnosticianOutput ｜ 函数：_to_dict、_dedup、prior_item、diagnose_node、advise_node、_text ｜ 依赖：typing、pydantic、backend.agents.diagnostician.prompts、backend.agents.diagnostician.state、backend.core.exceptions、backend.core.llm_factory |
| `backend/agents/diagnostician/prompts.py` | 你是学诊 LearningDiagnoser 的「学况诊断」Agent（Diagnostician）。 任务：根据【渐构靶图】【学习者画像】【可选验证反馈】，按《学习观》第 34 章「评估学况」给出七 | 函数：build_user_prompt ｜ 依赖：json、typing |
| `backend/agents/diagnostician/state.py` | backend/agents/diagnostician/state.py | 类：DiagnosticianState ｜ 依赖：typing |
| `backend/agents/examiner/__init__.py` | backend/agents/examiner/__init__.py | — |
| `backend/agents/examiner/graph.py` | 装配验证图：START → generate → grade → summarize → END | 函数：build_examiner_graph、_fallback_report、run_examiner、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.examiner.nodes、backend.agents.examiner.state、backend.core.exceptions、backend.core.retry |
| `backend/agents/examiner/nodes.py` | 规则判分：规范化后 完全一致/互相包含 → 1.0；否则按期望答案 bigram 召回率给分。 | 类：VerificationItemOutput、VerificationGenerateOutput、JudgeOutput ｜ 函数：_to_dict、_norm、_bigrams、rule_grade、template_item、_verify_materials_by_sid、_item_from_verify_material、generate_node、grade_node、summarize_node ｜ 依赖：re、typing、pydantic、backend.agents.examiner.prompts、backend.agents.examiner.state、backend.core.exceptions、backend.core.llm_factory、backend.core.logger |
| `backend/agents/examiner/prompts.py` | 你是学诊 LearningDiagnoser 的「验证」Agent（Examiner）。 任务：根据【渐构靶图】（与【已有学习材料】），为每个子模型设计一道「学习验证」题，用来检验学习者能否泛化到未见 | 函数：build_user_prompt ｜ 依赖：json、typing |
| `backend/agents/examiner/state.py` | backend/agents/examiner/state.py | 类：ExaminerState ｜ 依赖：typing |
| `backend/agents/intake/__init__.py` | backend/agents/intake/__init__.py | — |
| `backend/agents/intake/graph.py` | 装配学情采集图：START → extract → merge → END | 函数：build_intake_graph、_normalize_conversation、run_intake、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.intake.nodes、backend.agents.intake.state、backend.core.exceptions、backend.core.retry |
| `backend/agents/intake/nodes.py` | 规整字符串数组：去空白、去空串、保序去重。 | 类：IntakeOutput ｜ 函数：_to_dict、_clean_list、_dedup、default_profile、extract_node、merge_node ｜ 依赖：typing、pydantic、backend.agents.intake.prompts、backend.agents.intake.state、backend.core.exceptions、backend.core.llm_factory |
| `backend/agents/intake/prompts.py` | 你是学诊 LearningDiagnoser 的「学情采集」助手（Intake）。 任务：从学习者对话中抽取其学习画像（LearnerProfile），供后续「学况诊断」使用。 第 34 章要求评估学 | 函数：build_user_prompt |
| `backend/agents/intake/state.py` | backend/agents/intake/state.py | 类：IntakeState ｜ 依赖：typing |
| `backend/agents/material_smith/graph.py` | 装配材料生成图（两阶段 fan-out）： START → plan → generate_explain → generate_verify → validate → END | 函数：build_material_smith_graph、run_material_smith、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.material_smith.nodes、backend.agents.material_smith.state、backend.core.exceptions、backend.core.retry |
| `backend/agents/material_smith/nodes.py` | LLM 结构化输出：只描述材料内容，元数据由代码补齐。 verify 验证材料在「制定材料」阶段就要有针对性地设计，除 question 正文外 还需给出 expected_answer（参考答案要点 | 类：MaterialOutput ｜ 函数：min_count、plan_slots、_material_dict、_generate_slot、_run_slots、one、template_fallback、plan_node、generate_explain_node、generate_verify_node、validate_node ｜ 依赖：asyncio、typing、pydantic、backend.agents.material_smith.prompts、backend.agents.material_smith.state、backend.core.exceptions、backend.core.llm_factory、backend.rules.material_rules |
| `backend/agents/material_smith/prompts.py` | 你是学习诊断系统的学习材料生成器。按给定「槽位」（材料类型 + 所属子模型）生成一条学习材料，输出结构化对象。 硬约束（任一条不满足都会被打回重写）： 1. positive 正例：content 必 | 函数：build_material_prompt ｜ 依赖：json、typing |
| `backend/agents/material_smith/state.py` | backend/agents/material_smith/state.py | 类：MaterialSmithState ｜ 依赖：typing |
| `backend/agents/replanner/__init__.py` | backend/agents/replanner/__init__.py | — |
| `backend/agents/replanner/graph.py` | 装配复诊图：START → classify → decide → END | 函数：build_replanner_graph、run_replanner、_invoke ｜ 依赖：typing、langgraph.graph、backend.agents.replanner.nodes、backend.agents.replanner.state、backend.core.exceptions、backend.core.retry |
| `backend/agents/replanner/nodes.py` | 规则兜底分类（LLM 不可用 / LLM 漏项时）：失败题按记言待学处理。 | 类：FailureItemOutput、ReplannerOutput ｜ 函数：_to_dict、_failure_item、rule_classify、classify_node、decide_node ｜ 依赖：typing、pydantic、backend.agents.replanner.prompts、backend.agents.replanner.state、backend.core.exceptions、backend.core.llm_factory |
| `backend/agents/replanner/prompts.py` | 你是学诊 LearningDiagnoser 的「复诊」Agent（Replanner）。 任务：根据【验证报告】（可选【诊断】），判断每个「验证未通过的子模型」属于哪种失败类型，作为改方依据。 失败 | 函数：build_user_prompt ｜ 依赖：json、typing |
| `backend/agents/replanner/state.py` | backend/agents/replanner/state.py | 类：ReplannerState ｜ 依赖：typing |
| `backend/api/router.py` | backend/api/router.py | 依赖：fastapi、backend.api.v1 |
| `backend/api/v1/auth.py` | 登录请求体。 | 路由：POST /register、POST /login、GET /me ｜ 类：LoginRequest、RegisterRequest、TokenResponse ｜ 函数：register、login、get_me ｜ 依赖：asyncio、fastapi、pydantic、sqlalchemy、sqlalchemy.ext.asyncio、backend.config、backend.core.logger、backend.core.security |
| `backend/api/v1/learning.py` | F1 Intake：从对话采集 LearnerProfile（带一般新手先验兜底）。 | 路由：POST /intake、POST /diagnose、POST /coach/session、POST /coach/session/stream、POST /verify、POST /replan、GET /knowledge-structure、POST /knowledge-structure/sync ｜ 类：IntakeRequest、DiagnoseRequest、CoachRequest、VerifyRequest、ReplanRequest、FormulationRequest、KnowledgeSyncRequest、SessionStartRequest ｜ 函数：intake_endpoint、diagnose_endpoint、_sse_payload、coach_session_endpoint、coach_session_stream、event_generator、verify_endpoint、replan_endpoint、_group_knowledge_rows、get_knowledge_structure、sync_knowledge_structure、put_knowledge_formulation ｜ 依赖：typing、json、uuid、fastapi、pydantic、sqlalchemy.ext.asyncio、sse_starlette.sse、backend.agents.coach.graph |
| `backend/api/v1/pipeline.py` | 跑一次全链路并把结果写入 target_graphs / material_sets / pipeline_runs。 | 路由：POST /run、POST /stream、GET /runs ｜ 类：PipelineRunRequest ｜ 函数：_sse_payload、run_pipeline_endpoint、stream_pipeline_endpoint、event_generator、list_runs ｜ 依赖：asyncio、json、fastapi、pydantic、sqlalchemy、sqlalchemy.ext.asyncio、sse_starlette.sse、backend.core.logger |
| `backend/api/v1/unified_chat.py` | 规则前置拦截：命中五类社交/元场景返回模板回复，否则 None（继续 LLM 路由）。 精确匹配 = 整句相等（不是包含）：'谢谢' 命中，'谢谢你' 放行。 | 路由：POST /stream、GET /history/{session_id} ｜ 类：_RouteResult、UnifiedChatRequest ｜ 函数：_pre_filter、_extract_json、_build_route_prompt、_llm_route、_sse、_pipeline_summary、_graph_summary、_load_history、_record_turn、_stream_pipeline、_stream_build_graph、unified_chat_stream ｜ 依赖：json、re、dataclasses、typing、fastapi、langchain_core.messages、pydantic、sse_starlette.sse |
| `backend/core/exceptions.py` | 所有学诊自定义异常的基类：带 agent_type（哪个 Agent）与 details（细节字典）。 | 类：LearningDiagnoserError、LLMAPIError、RetryableLlmError、AgentExecutionError、PipelineError、IntentRouteError、RuleValidationError、DatabaseError ｜ 函数：__init__、__init__ |
| `backend/core/knowledge.py` | 去掉整句外层成对引号（只剥一层）。 | 函数：_strip_quotes、extract_knowledge ｜ 依赖：re |
| `backend/core/learning_loop.py` | 构造一份学习会话状态（初始或断点恢复）。 | 函数：_now、new_session_state、normalize_state、current_coach_stage、_submodels、_sync_cursor_fields、_set_stage、execute_step ｜ 依赖：__future__、datetime、typing、backend.core.knowledge |
| `backend/core/llm_factory.py` | 大模型工厂：全项目获取模型的唯一入口。 用法： llm = LLMFactory.get_llm("architect") # 普通模型 structured = LLMFactory.get_str | 类：LLMFactory ｜ 函数：_get_settings、_build_model_kwargs、get_llm、get_structured_llm、clear_cache、get_llm、get_structured_llm ｜ 依赖：typing、httpx、langchain.chat_models、langchain_core.language_models、langchain_core.runnables、pydantic、backend.config、backend.core.logger |
| `backend/core/logger.py` | 日志包装类：logger.info("事件名", key=value) 结构化写法，内部委托标准库 logging。 | 类：_Logger ｜ 函数：__init__、_fmt、debug、info、warning、error、critical、configure_logging、get_logger ｜ 依赖：logging、sys、typing、backend.config |
| `backend/core/memory.py` | 获取指定 Agent 类型的 MemorySaver 单例（进程内内存，重启后历史清空）。 生产阶段可替换为 AsyncPostgresSaver 持久化，业务代码无需修改。 | 函数：get_memory_saver、build_thread_id、build_config、msg_text、trim_messages_to_window、should_trigger_summary、compress_to_summary ｜ 依赖：typing、langchain_core.messages、langgraph.checkpoint.memory、backend.core.llm_factory、backend.core.logger |
| `backend/core/observability.py` | 是否启用 Langfuse 可观测性（配置开关 + 双密钥齐全）。 | 类：TurnTrace ｜ 函数：is_observability_enabled、get_langfuse_client、reset_observability、__init__、enabled、__enter__、__exit__、span、update、score、flush、turn_trace ｜ 依赖：__future__、contextlib、typing、backend.config、backend.core.logger |
| `backend/core/orchestrator.py` | 你是学习诊断系统的意图路由器。判断用户请求属于哪一类： - full_pipeline：用户给出一个待学知识点，希望系统完成「拆靶图 → 配材料 → 语义评审」全链路； - build_graph：用 | 类：IntentOutput ｜ 函数：recognize_intent、_invoke、_pipeline_events、iter_pipeline、run_pipeline ｜ 依赖：time、typing、pydantic、backend.agents.architect.graph、backend.agents.critic.graph、backend.agents.material_smith.graph、backend.core.exceptions、backend.core.knowledge |
| `backend/core/retry.py` | 三层兜底装饰器工厂。给异步函数套上「重试 → 降级 → 系统兜底」三层保护。 用法： @with_retry(agent_type="architect") async def _invoke():  | 类：AgentFallbackHandler ｜ 函数：with_retry、decorator、handle、_architect_fallback、_material_smith_fallback、_critic_fallback、_intent_fallback、_intake_fallback、_diagnostician_fallback、_examiner_fallback、_replanner_fallback、_system_fallback_response ｜ 依赖：asyncio、functools、typing、backend.core.exceptions、backend.core.logger |
| `backend/core/security.py` | bcrypt 哈希（绝不存明文密码）。 | 函数：hash_password、verify_password、create_access_token ｜ 依赖：datetime、bcrypt、types、jose、passlib.context、backend.config |
| `backend/db/chat_store.py` | 写入一轮对话（user + assistant 两条消息）并 UPSERT chat_sessions，返回最新 turn_count。 用 clock_timestamp() 作为 created_ | 函数：save_chat_turn、save_chat_summary、_iso、list_chat_messages、get_chat_session ｜ 依赖：json、typing、sqlalchemy、sqlalchemy.ext.asyncio、backend.core.logger |
| `backend/db/learning_store.py` | 由 Architect 靶图子模型派生「系统初稿」三表述（仅脚手架，学习者表述由学习者自己写）。 | 函数：_now、_valid_uuid、_json、_system_draft、_knowledge_row、sync_knowledge_from_graph、record_verification_mastery、save_learner_formulation、list_knowledge_structure、upsert_learning_session、_session_row、fetch_learning_session ｜ 依赖：__future__、json、uuid、datetime、typing、sqlalchemy、sqlalchemy.ext.asyncio |
| `backend/db/migrations.py` | 应用启动时执行所有 Schema 补丁；单条失败只警告，不阻断启动。 | 函数：run_migrations ｜ 依赖：sqlalchemy、backend.core.logger、backend.dependencies |
| `backend/db/pipeline_store.py` | 写入一条全链路结果，返回 {run_id, target_graph_id, material_set_id}。 | 函数：save_pipeline_result ｜ 依赖：json、typing、sqlalchemy、sqlalchemy.ext.asyncio |
| `backend/db/seed.py` | 插入测试账号（已存在则跳过），返回新增条数。 | 函数：seed_users ｜ 依赖：sqlalchemy、backend.core.logger、backend.core.security、backend.dependencies |
| `backend/mcp/__init__.py` | backend/mcp/__init__.py | — |
| `backend/mcp/client.py` | 调用 stateless MCP Server 的单个工具。 Args: server_url: MCP Server 基础 URL，如 "http://localhost:8000/mcp/rule | 函数：call_mcp_tool、list_mcp_tools ｜ 依赖：json、typing、httpx、backend.core.logger |
| `backend/mcp/graph_search_server.py` | JSONB 列在 asyncpg 下可能以 str 或 dict 返回，统一成 Python 对象。 | 函数：_maybe_json、search_target_graphs ｜ 依赖：json、typing、mcp.server.fastmcp、backend.core.logger |
| `backend/mcp/rule_check_server.py` | 校验渐构靶图是否通过 R0–R7 规则闸（零 Token 纯函数，不调 LLM）。 Args: graph: 渐构靶图 JSON（含 knowledge_class / submodels / dep | 函数：_issues_payload、validate_target_graph、validate_materials ｜ 依赖：dataclasses、typing、mcp.server.fastmcp、backend.core.logger、backend.rules.issue、backend.rules.material_rules、backend.rules.target_graph_rules |
| `backend/rules/issue.py` | Issue：校验问题的统一数据结构，靶图侧（R0–R7）与材料侧（M1–M8）共用。 | 类：Issue ｜ 函数：issue ｜ 依赖：__future__、dataclasses |
| `backend/rules/material.py` | Material：材料的结构化载体，生成侧与校验侧共用同一份定义。 | 类：Material ｜ 依赖：__future__、dataclasses、typing |
| `backend/rules/material_rules.py` | 材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。 | 函数：_norm、_bigrams、_jaccard、_submodel、validate_material、validate_materials、is_clean ｜ 依赖：__future__、typing、backend.rules.issue、backend.rules.target_graph_rules |
| `backend/rules/target_graph_rules.py` | M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。 | 函数：_submodels、_deps、_by_id、r0_knowledge_class、r1_topology、r2_negative、r3_relation_type、r4_mediators、r5_contrast、r6_acyclic_and_size、dfs、r7_materials ｜ 依赖：__future__、typing、backend.rules.issue |
| `legacy/scripts/_diag_runs.py` | 临时：汇总 runs/ 里 8 条金标全链路落盘的 Critic 状态（看完删除）。 | 依赖：json、pathlib |
| `legacy/scripts/_diag_smoke.py` | 临时：冒烟产物材料侧检查——真实字段结构 + 分布 + 样例（看完删除）。 | 依赖：json、collections、pathlib |
| `legacy/scripts/backfill_eval.py` | 把 runs/<case_id>/graph.json 回填进评测数据，legal 由 validate_target_graph 实算。 用法： python scripts/backfill_ev | 函数：build_parser、main ｜ 依赖：argparse、json、sys、pathlib、learningdiagnoser.eval.backfill、learningdiagnoser.validators.target_graph_rules |
| `legacy/scripts/build_sample_runs.py` | 组装抽样标注集（候选 A 的数据底座）：m0_samples 清单 + runs/ 里已落盘的 Architect 靶图。 κ(D1) 在金标集上因入选门槛（D1 ≥ 4）零方差、无解释力，必须在未筛 | 函数：build、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing、learningdiagnoser.eval.backfill、learningdiagnoser.validators.target_graph_rules |
| `legacy/scripts/check_labels.py` | 检查第二标注者填得对不对，填齐了就能直接算 κ。 用法： python scripts/check_labels.py [eval_runs.json] 默认读 tests/fixtures/eval | 函数：main ｜ 依赖：json、sys、pathlib、learningdiagnoser.eval.labels |
| `legacy/scripts/demo_critic.py` | 最小演示：全过案例下的 CriticReport。 用法：python scripts/demo_critic.py | 函数：main ｜ 依赖：asyncio、json、learningdiagnoser.agents.critic、learningdiagnoser.core.llm、learningdiagnoser.schema.material |
| `legacy/scripts/demo_fully_valid.py` | 最小验证脚本：gold_03 靶图 + FakeLlm，检查整套槽位是否全部拿到 generated 材料。 用法：python scripts/demo_fully_valid.py | 函数：main ｜ 依赖：asyncio、json、pathlib、learningdiagnoser.agents.material_smith、learningdiagnoser.core.llm |
| `legacy/scripts/fill_labels.py` | 把标注分数写进 eval_runs / sample_runs 的 labels_a 或 labels_b。 用法（每条一条命令，打分依据见 docs/annotation_worksheet*.md | 函数：build_parser、collect_scores、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing、learningdiagnoser.eval.labels |
| `legacy/scripts/make_worksheet.py` | 生成第二标注者的打分工作单。 κ 的有效性取决于独立性：工作单只放靶图结构材料（打分要看的一切）， 绝不放 labels_a 的分数，也不放任何机器建议分——否则第二标注就不独立了。 用法：pytho | 函数：fmt_list、submodel_row、render_case、render_worksheet、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing |
| `legacy/scripts/run_architect_live.py` | 用真实 DeepSeek 跑一次 Architect，打印靶图与校验结果。 用法： python scripts/run_architect_live.py ["知识点描述"] 凭据来源（任选其一，源 | 函数：explain_missing_key、main ｜ 依赖：asyncio、json、sys、pathlib、learningdiagnoser.agents.architect、learningdiagnoser.core.env、learningdiagnoser.core.exceptions、learningdiagnoser.core.live |
| `legacy/scripts/run_pipeline_live.py` | 用真实 DeepSeek 跑完整材料链路：Architect → MaterialSmith → Critic。 用法： python scripts/run_pipeline_live.py ["知 | 函数：build_parser、write_run、main ｜ 依赖：argparse、asyncio、json、sys、time、dataclasses、pathlib、learningdiagnoser.agents.architect |
| `legacy/scripts/sample_m0.py` | M0 验收第 1 条：20 条抽样，靶图结构合法率 ≥ 95%。 清单 = 金标 10 条 + 新增 10 条（tests/fixtures/m0_samples.json）。 金标里已落盘的 run | 函数：build_parser、summarize、run_missing、main ｜ 依赖：argparse、asyncio、json、sys、pathlib、typing、learningdiagnoser.agents.architect、learningdiagnoser.core.env |
| `legacy/src/learningdiagnoser/cli.py` | 命令行入口：读一份靶图 JSON，跑 R0–R7，逐条打印 Issue。 它是唯一允许 `if __name__ == "__main__"` 的模块（见 tests/test_architectur | 函数：format_issue、load_graph、check、build_parser、main ｜ 依赖：__future__、argparse、json、sys、pathlib、typing、learningdiagnoser.schema.issue、learningdiagnoser.validators.target_graph_rules |
| `legacy/src/learningdiagnoser/agents/architect.py` | Architect 三段式：生成 → 校验 → 修复/降级。 | 类：Request、ArchitectResult、Architect ｜ 函数：ok、__init__、build、_call_with_transport_retry、_user_prompt、degrade、request_hash ｜ 依赖：__future__、asyncio、hashlib、json、dataclasses、typing、learningdiagnoser.core.config、learningdiagnoser.core.exceptions |
| `legacy/src/learningdiagnoser/agents/critic.py` | Critic：材料语义评审骨架（六维打分）。 只做「打分 → 判阈值 → 出 C1–C6」这三件事，评审结果由注入的 LlmClient 提供： M0 阶段用 core.llm.FakeLlm 注入， | 类：CriticReport、Critic ｜ 函数：passed、render、__init__、review、_user_prompt、_to_report ｜ 依赖：__future__、json、dataclasses、typing、learningdiagnoser.core.llm、learningdiagnoser.schema.issue、learningdiagnoser.schema.material |
| `legacy/src/learningdiagnoser/agents/material_smith.py` | MaterialSmith：两阶段 fan-out，逐片校验、逐片重写、逐片兜底。 | 类：Shard、MaterialResult、MaterialSmith ｜ 函数：min_count、material_id、ok、missing_slots、fully_valid、plan_explain_shards、plan_verify_shards、summarize_for_verify、parse_material、__init__、build、_collect ｜ 依赖：__future__、asyncio、json、dataclasses、typing、learningdiagnoser.agents.critic、learningdiagnoser.core.config、learningdiagnoser.core.exceptions |
| `legacy/src/learningdiagnoser/core/config.py` | 运行配置：默认值只写一处，代码里不再出现散落的魔法数。 | 类：Settings ｜ 函数：from_env、api_key ｜ 依赖：__future__、os、dataclasses、typing |
| `legacy/src/learningdiagnoser/core/env.py` | 极简 .env 读取：本地开发放凭据用，不引第三方依赖。 为什么不自动加载：测试要断言「没有凭据就必须报错」，若 config 一导入就读 .env， 本机存在 .env 时这条断言会失真。由入口（s | 函数：parse_dotenv、load_dotenv ｜ 依赖：__future__、os、pathlib |
| `legacy/src/learningdiagnoser/core/exceptions.py` | 核心异常：全系统共用的错误类型，不依赖任何上层模块。 | 类：EduError、LlmError、RetryableLlmError、ValidationFailed ｜ 函数：__init__ ｜ 依赖：__future__、typing |
| `legacy/src/learningdiagnoser/core/live.py` | 真实 LLM 客户端：DeepSeek 的 OpenAI 兼容 chat/completions。 只用标准库（urllib + asyncio.to_thread），不引第三方依赖； 凭据从环境变量 | 类：DeepSeekLlm ｜ 函数：urllib_post、__init__、complete_json、extract_content ｜ 依赖：__future__、asyncio、json、socket、urllib.error、urllib.request、collections.abc、typing |
| `legacy/src/learningdiagnoser/core/llm.py` | LLM 客户端协议与测试替身：所有 Agent 共用这一份定义。 | 类：LlmClient、FakeLlm ｜ 函数：complete_json、_material_payload、_review_payload、__init__、complete_json、_parse_body、_shard_key ｜ 依赖：__future__、asyncio、json、typing |
| `legacy/src/learningdiagnoser/core/logging.py` | JSON 结构化日志：每条日志固定 level / logger / msg / extra_fields 四个字段。 | 类：JsonFormatter ｜ 函数：format、_ensure_handler、get_logger ｜ 依赖：__future__、json、logging、sys |
| `legacy/src/learningdiagnoser/core/retry.py` | 指数退避重试：只管「重试几次、间隔多久」，不做任何业务判断。 | 函数：call_with_backoff ｜ 依赖：__future__、asyncio、typing |
| `legacy/src/learningdiagnoser/eval/backfill.py` | 把真实跑出来的靶图回填进 eval_runs，并把 legal 从手填常量变成实算值。 纯函数：不读配置、不联网、不改输入 records。校验器由调用方注入—— eval 层只允许依赖 core/s | 类：BackfillResult ｜ 函数：legal_rate、render、load_graph、_issue_payload、backfill ｜ 依赖：__future__、json、dataclasses、pathlib、typing、learningdiagnoser.schema.issue |
| `legacy/src/learningdiagnoser/eval/labels.py` | 第二标注者的格式校验：真人填完之后，先确认「能算」再谈「算得对」。 不产生任何分数，只回答三个问题：谁还没填、谁填了但格式非法、还差几条才能算 κ。 | 类：AnnotationStatus ｜ 函数：label_problems、ready、render、annotation_status ｜ 依赖：__future__、dataclasses、typing |
| `legacy/src/learningdiagnoser/eval/metrics.py` | M0 评测：结构合法率、D1/D3 一致率、Cohen's κ。 | 类：Report ｜ 函数：to_level、cohen_kappa、scored_records、unannotated_cases、legal_rate、agreement_rate、passed、render、evaluate、main ｜ 依赖：__future__、json、sys、collections、dataclasses、pathlib、typing |
| `legacy/src/learningdiagnoser/schema/issue.py` | Issue：校验问题的统一数据结构，靶图侧（R0–R7）与材料侧（M1–M8）共用。 | 类：Issue ｜ 函数：issue ｜ 依赖：__future__、dataclasses |
| `legacy/src/learningdiagnoser/schema/material.py` | Material：材料的结构化载体，生成侧与校验侧共用同一份定义。 | 类：Material ｜ 依赖：__future__、dataclasses、typing |
| `legacy/src/learningdiagnoser/validators/material_rules.py` | 材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。 | 函数：_norm、_bigrams、_jaccard、_submodel、validate_material、validate_materials、is_clean ｜ 依赖：__future__、typing、learningdiagnoser.schema.issue、learningdiagnoser.validators.target_graph_rules |
| `legacy/src/learningdiagnoser/validators/target_graph_rules.py` | M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。 | 函数：_submodels、_deps、_by_id、r0_knowledge_class、r1_topology、r2_negative、r3_relation_type、r4_mediators、r5_contrast、r6_acyclic_and_size、dfs、r7_materials ｜ 依赖：__future__、typing、learningdiagnoser.schema.issue |
| `legacy/tests/conftest.py` | 共享夹具：金标数据的定位与加载。 | 函数：load_graph、gold_01、gold_03 ｜ 依赖：__future__、json、pathlib、pytest |
| `legacy/tests/test_architect.py` | 用假 LLM 覆盖四条分支：一次过、语义重试、传输重试、降级。 | 类：FlakyLlm ｜ 函数：__init__、complete_json、gold、no_sleep、make_architect、test_first_attempt_ok、test_semantic_retry_injects_errors_only、test_semantic_errors_are_capped、test_error_message_is_truncated、test_transport_retry_on_broken_json、test_transport_exhausted_raises、test_rate_limit_is_retried_not_semantic_retried ｜ 依赖：json、pathlib、pytest、learningdiagnoser.agents.architect、learningdiagnoser.core.exceptions、learningdiagnoser.core.llm、learningdiagnoser.schema.issue |
| `legacy/tests/test_architecture.py` | 架构约束：分层依赖只能单向，且可执行入口限定在白名单内。 依赖方向（P0 约定）：agents → validators → schema → core；eval → schema；cli 可依赖全部 | 函数：_python_files、_layer_files、_imported_modules、_layer_of、find_violations、_qualified、has_main_guard、test_layer_dependencies_are_one_way、test_every_layer_is_declared、test_only_declared_modules_are_executable ｜ 依赖：__future__、ast、pathlib |
| `legacy/tests/test_backfill.py` | 回填的诚实性测试：没跑过 ≠ 不合法，跑过就必须按规则实算。 | 函数：all_legal、never_legal、make_runs、record、test_fills_graph_and_computes_legal、test_illegal_run_records_issue_evidence、test_unmeasured_case_stays_null_not_false、test_rejected_cases_are_skipped、test_backfill_does_not_mutate_input、test_unmatched_run_directory_is_reported、test_missing_runs_dir_measures_nothing、test_load_graph_rejects_non_object ｜ 依赖：copy、json、pathlib、typing、learningdiagnoser.eval.backfill、learningdiagnoser.schema.issue |
| `legacy/tests/test_build_sample_runs.py` | 抽样集组装的测试：expected_class 以靶图事实为准，legal 实算，缺 run 不许空转。 | 函数：make_run、test_build_uses_graph_knowledge_class_and_computes_legal、test_build_rejects_missing_run、test_build_keeps_rejected_classification ｜ 依赖：json、pathlib、typing、pytest、scripts.build_sample_runs |
| `legacy/tests/test_core.py` | core 四件套 + schema 的契约测试：默认值只此一处、日志字段固定、退避与替身行为可断言。 | 函数：test_settings_defaults、test_settings_is_frozen、test_settings_from_env_overrides、test_exception_hierarchy_and_issues、test_json_logger_emits_fixed_fields、test_call_with_backoff_retries_then_succeeds、fn、fake_sleep、test_call_with_backoff_exhausts_and_raises_last、fn、fake_sleep、test_call_with_backoff_does_not_swallow_other_errors ｜ 依赖：asyncio、json、dataclasses、pytest、learningdiagnoser.core.config、learningdiagnoser.core.exceptions、learningdiagnoser.core.llm、learningdiagnoser.core.logging |
| `legacy/tests/test_critic.py` | Critic 六维评审骨架：六维各一条反例 + 一条全过 + 一条「不改输入」。 | 函数：materials、scores、review、test_each_dimension_failure_hits_its_rule、test_all_dimensions_above_threshold_passes、test_review_does_not_mutate_inputs ｜ 依赖：copy、json、pytest、learningdiagnoser.agents.critic、learningdiagnoser.core.llm、learningdiagnoser.schema.material |
| `legacy/tests/test_gold_drafts.py` | 草案 4–10 的结构体检：先把「草案本身没有结构错误」这件事固化成回归。 | 函数：load、test_draft_is_structurally_legal、test_gold_08_is_rejected_not_scored、test_gold_05_wrong_negative_slips_through_rule_layer、test_gold_10_create_origin_has_no_book_materials ｜ 依赖：json、pathlib、pytest、learningdiagnoser.validators.target_graph_rules |
| `legacy/tests/test_labels.py` | 第二标注者的格式校验：「填完就能算」这件事本身要有测试。 | 函数：test_valid_labels_have_no_problems、test_missing_dimension_is_reported、test_out_of_range_and_wrong_type_are_reported、test_non_dict_labels_are_rejected、test_template_status_waits_for_all_eight、test_ready_once_every_case_is_valid、test_invalid_labels_block_readiness_with_reason ｜ 依赖：json、pathlib、learningdiagnoser.eval.labels |
| `legacy/tests/test_live.py` | 真实客户端的离线测试：只验请求形状与错误映射，测试里绝不联网。 真实调用放在 scripts/run_architect_live.py，那里才需要真凭据。 | 函数：recording_transport、transport、test_request_shape_is_openai_compatible、test_http_error_becomes_llm_error_and_hides_key、test_rate_limit_is_retryable_but_auth_is_not、test_every_declared_status_is_retryable、test_connection_error_is_retryable、test_timeout_is_reraised_for_transport_retry、test_missing_key_fails_at_construction、test_extract_content_rejects_bad_shapes、test_parse_dotenv_skips_comments_and_strips_quotes、test_load_dotenv_does_not_override_existing ｜ 依赖：json、os、urllib.error、collections.abc、typing、pytest、learningdiagnoser.core.env、learningdiagnoser.core.exceptions |
| `legacy/tests/test_material.py` | 每条规则配一个反例；先建一份干净材料集，再逐项破坏。 | 函数：graph、mat、clean_materials、codes、test_clean_set_passes、test_m1_missing_type、test_m2_positive_too_few、test_m2b_positive_missing_concept、test_m2b_negative_missing_negation、test_m3_negative_not_from_graph、test_m4_contrast_needs_exactly_two、test_m5_causal_missing ｜ 依赖：learningdiagnoser.validators.material_rules |
| `legacy/tests/test_material_smith.py` | 只测编排逻辑：切分、并发上限、重写次数、兜底、阶段二依赖。 | 函数：silence_rules、test_explain_shards_exclude_verify、test_verify_shards_are_second_stage_only、test_concurrency_is_capped、test_rewrite_injects_previous_errors、flaky、test_template_fallback_after_two_rewrites、test_verify_prompt_carries_existing_titles、test_one_shard_failure_does_not_kill_batch、test_set_level_gaps_are_reported_not_silently_passed、test_summarize_only_titles、test_unknown_payload_keys_are_dropped ｜ 依赖：json、pytest、learningdiagnoser.agents、learningdiagnoser.agents.critic、learningdiagnoser.agents.material_smith、learningdiagnoser.core.config、learningdiagnoser.core.exceptions、learningdiagnoser.core.llm |
| `legacy/tests/test_metrics.py` | 评测脚本的诚实性测试：宁可报「无法计算」，也不报一个好看的假指标。 | 函数：test_to_level_buckets、test_kappa_perfect_agreement、test_kappa_is_none_when_everything_in_one_bucket、test_kappa_none_when_one_column_zero_variance、test_kappa_rejects_length_mismatch、test_legal_rate_excludes_rejected、test_legal_rate_none_when_only_rejected、test_legal_rate_ignores_unmeasured、test_agreement_counts_paired_na_as_agreement、test_agreement_needs_second_annotator、test_report_passed_thresholds、test_report_render_says_unknown_when_missing ｜ 依赖：json、pathlib、learningdiagnoser.eval.metrics |
| `legacy/tests/test_p14_tools.py` | 工作单与分数写回的测试：独立性的红线是工作单里绝不出现任何已有分数。 | 函数：test_worksheet_shows_structure_but_never_scores、test_collect_scores_rejects_na_on_relation_case、test_collect_scores_accepts_na_only_on_d3、test_fill_labels_roundtrip、test_annotation_status_counts_by_column、test_fill_labels_column_a_roundtrip ｜ 依赖：json、pathlib、typing、pytest、scripts.fill_labels、scripts.make_worksheet |
| `legacy/tests/test_sample_m0.py` | sample_m0.summarize 的诚实性测试：分母只算测过的，失败要能归因到 R 规则。 | 函数：never_legal、all_legal、rec、test_rate_counts_only_measured、test_failures_carry_rule_evidence、test_rejected_never_enters_denominator、test_no_measured_sample_says_so ｜ 依赖：typing、learningdiagnoser.schema.issue、scripts.sample_m0 |
| `legacy/tests/test_secrets.py` | 凭据不许出现在源码里：这条测试就是防下一次手滑把 key 写进仓库。 教训：config.py 曾被直接写入明文 DeepSeek key，并且随 git add -A 进了历史。 从此把「源码里不许 | 函数：test_no_credential_in_source、test_api_key_requires_env、test_api_key_reads_env、test_api_key_env_is_a_variable_name_not_the_key、test_settings_keeps_no_credential_attribute ｜ 依赖：re、pathlib、pytest、learningdiagnoser.core |
| `legacy/tests/test_target_graph.py` | 三条金标当正向用例，每个 R 规则配一条变异测试当反向用例。 | 函数：load、codes、test_gold_passes_all_rules、test_r0_missing_knowledge_class、test_r0_unknown_knowledge_class、test_r1_concept_only_rejects_relation、test_r1_entry_mismatch、test_r1_concept_only_entry_exit_must_cover_all、test_r2_empty_negative、test_r2_synonym_is_not_detected_by_rule_layer、test_r3_missing_relation_type、test_r4_mediators_key_missing ｜ 依赖：copy、json、pathlib、pytest、learningdiagnoser.validators.target_graph_rules |
| `scripts/seed_data.py` | scripts/seed_data.py — 灌入测试账号（学诊版） | 函数：main ｜ 依赖：asyncio、sys、pathlib、dotenv、backend.db.seed、backend.dependencies |
| `scripts/verify_env.py` | scripts/verify_env.py — 环境连通性自检（学诊版） | 函数：check_postgres、check_milvus、main ｜ 依赖：asyncio、os、sys、pathlib、dotenv、pymilvus、sqlalchemy、sqlalchemy.ext.asyncio |
| `scripts/verify_frontend.py` | 把 SSE 响应体里的 data: 行解析成事件列表。 | 函数：parse_sse、main、check ｜ 依赖：argparse、json、sys、uuid、httpx |
| `tests/conftest.py` | tests/conftest.py | 依赖：sys、pathlib |
| `tests/test_api.py` | tests/test_api.py | 函数：_dispose_engine、_fake_result、_fake_run_pipeline、_client、_login、test_health、test_run_requires_auth、test_pipeline_run_persists_and_lists ｜ 依赖：httpx、backend.api.v1、backend.db.seed、backend.dependencies、backend.main、pytest |
| `tests/test_architect.py` | 按顺序吐出预设输出的结构化 LLM 替身；输出可以是 dict / Pydantic / 异常。 | 类：FakeStructuredLLM ｜ 函数：__init__、ainvoke、_valid_graph、_invalid_graph、test_graph_has_expected_nodes、test_first_try_valid、test_repair_then_valid、test_degrade_after_repairs_exhausted、test_empty_knowledge_raises、test_llm_failure_falls_to_fallback、test_to_graph_dict_preserves_from_alias、_disc ｜ 依赖：pytest、backend.core.retry、backend.agents.architect.graph、backend.agents.architect.nodes、backend.core.exceptions |
| `tests/test_auth.py` | tests/test_auth.py | 函数：_dispose_engine、_app、test_password_hash_and_verify、test_create_access_token_decode、test_seed_users_idempotent、test_login_and_me、test_login_wrong_password_401、test_me_without_token_rejected、test_me_with_invalid_token_rejected ｜ 依赖：pytest、fastapi、httpx、jose、backend.api.v1、backend.config、backend.core.security、backend.db.seed |
| `tests/test_chat_memory.py` | tests/test_chat_memory.py | 函数：_dispose_engine、_ensure_tables、_uid、_sid、test_graph_nodes_compiled、test_record_and_load_two_turns、test_thread_isolation、test_window_trimmed_on_load、test_summary_trigger_at_tenth_turn、fake_compress、test_load_falls_back_to_db_when_checkpointer_empty ｜ 依赖：uuid、pytest、langchain_core.messages、backend.agents.chat_memory、backend.agents.chat_memory.graph、backend.core.memory、backend.db.chat_store、backend.db.migrations |
| `tests/test_chat_store.py` | tests/test_chat_store.py | 函数：_dispose_engine、_ensure_tables、_tid、test_save_turn_and_list_messages、test_get_chat_session_after_turns、test_save_chat_summary_upsert、test_save_chat_summary_creates_session_when_missing、test_list_messages_limit_returns_most_recent ｜ 依赖：uuid、pytest、backend.db.chat_store、backend.db.migrations、backend.dependencies |
| `tests/test_coach.py` | tests/test_coach.py | 函数：_graph、_materials、m、test_graph_has_expected_nodes、test_run_coach_topological_order_and_five_phases、test_coach_bottom_up_demo_lower_before_upper、test_coach_top_down_demo_upper_before_lower、test_coach_direction_from_diagnosis、test_coach_session_advance、test_coach_rejects_invalid_input、_reset_sse_app_status、_app ｜ 依赖：json、httpx、pytest、fastapi、backend.agents.coach.graph、backend.agents.coach.prompts、backend.agents.coach.session、backend.core.exceptions |
| `tests/test_config.py` | tests/test_config.py | 函数：test_settings_reads_env_local、test_settings_singleton、test_database_url_format ｜ 依赖：backend.config |
| `tests/test_critic.py` | tests/test_critic.py | 类：FakeCriticLLM ｜ 函数：__init__、ainvoke、_all_good、_graph_and_materials、test_graph_has_expected_nodes、test_all_pass、test_below_threshold_produces_c_rule、test_missing_dimension_scores_zero、test_bool_score_not_accepted、test_inputs_not_mutated、test_llm_failure_falls_to_fallback ｜ 依赖：copy、pytest、backend.core.retry、backend.agents.critic.graph、backend.core.exceptions |
| `tests/test_db.py` | 每个测试结束释放连接池（pytest-asyncio 每测试独立事件循环）。 | 函数：_dispose_engine、test_get_db_connects_and_tables_exist、test_run_migrations_idempotent、test_pipeline_runs_columns_after_migration ｜ 依赖：pytest、sqlalchemy、backend.db.migrations、backend.dependencies |
| `tests/test_diagnostician.py` | tests/test_diagnostician.py | 类：FakeDiagLLM ｜ 函数：__init__、ainvoke、_graph、test_graph_has_expected_nodes、test_diagnose_normalizes_seven_items、test_diagnose_uses_verification_feedback_in_prompt、test_diagnose_default_prior_profile、test_diagnose_profile_direction_preferred、test_diagnose_llm_failure_falls_to_prior、test_diagnose_rejects_invalid_graph、test_diagnose_api、_fake_run ｜ 依赖：httpx、pytest、fastapi、backend.core.retry、backend.agents.diagnostician.graph、backend.agents.diagnostician.prompts、backend.core.exceptions、backend.dependencies |
| `tests/test_examiner.py` | tests/test_examiner.py | 类：FakeExaminerLLM ｜ 函数：__init__、ainvoke、_graph、_gen_items、test_graph_has_expected_nodes、test_rule_grade、test_examiner_generates_one_item_per_submodel_and_fills_template、test_examiner_rule_grades_answers、test_examiner_llm_judge_overrides_rule_and_falls_back、test_examiner_only_memory_items_is_never_learned、test_examiner_llm_failure_falls_to_fallback_report、test_examiner_rejects_invalid_input ｜ 依赖：httpx、pytest、fastapi、backend.core.retry、backend.agents.examiner.graph、backend.agents.examiner.nodes、backend.core.exceptions、backend.dependencies |
| `tests/test_exceptions.py` | tests/test_exceptions.py | 函数：test_hierarchy、test_context_attributes、test_retryable_llm_error_carries_status_code、test_catch_all_with_base、test_auth_error_is_non_retryable_marker_only ｜ 依赖：pytest、backend.core.exceptions |
| `tests/test_h1_knowledge_info.py` | tests/test_h1_knowledge_info.py | 类：_Resp、_FakeRouteLLM ｜ 函数：__init__、__init__、ainvoke、test_route_prompt_defines_knowledge_vs_info、test_llm_route_accepts_info_label、test_info_label_mapping_and_display、test_info_guidance_message ｜ 依赖：backend.api.v1.unified_chat |
| `tests/test_h2_verify_materials.py` | tests/test_h2_verify_materials.py | 类：FakeExaminerLLM ｜ 函数：_graph_two、__init__、ainvoke、test_material_dict_keeps_verify_fields、test_template_fallback_verify_has_validation_fields、test_examiner_reuses_verify_material_without_llm、test_examiner_llm_only_fills_missing_submodels ｜ 依赖：backend.agents.examiner.graph、backend.agents.material_smith.nodes |
| `tests/test_h3_knowledge_structure.py` | 记录 execute SQL/参数的假会话（不发真实 SQL）。 | 类：_FakeResult、FakeDB ｜ 函数：__init__、fetchone、fetchall、__init__、execute、_graph、test_system_draft_discriminative_and_learner_separation、test_system_draft_uses_signals_when_no_notes、test_system_draft_associative、test_sync_knowledge_from_graph_upserts_each_submodel、test_sync_knowledge_from_graph_ignores_invalid_user、test_record_verification_mastery_skips_unscored_items ｜ 依赖：json、uuid、types、httpx、pytest、fastapi、backend.api.v1.learning、backend.db |
| `tests/test_h4_learning_loop.py` | 记录调用参数的一套假 Agent 函数。 | 类：Fakes、_FakeDB ｜ 函数：_graph、__init__、architect、diagnose、smith、critic、coach、examiner、replanner、_kwargs、test_new_session_state_cleans_knowledge_and_defaults、test_new_session_state_starts_from_evaluate_when_graph_given ｜ 依赖：httpx、pytest、fastapi、backend.api.v1.learning、backend.core.learning_loop、backend.dependencies |
| `tests/test_h5_pipeline_stream.py` | tests/test_h5_pipeline_stream.py | 类：_NullCtx、FakeSession ｜ 函数：__aenter__、__aexit__、__init__、__aenter__、__aexit__、begin_nested、commit、_app、_fake_user、_fake_result、test_pipeline_stream_emits_progress_result_done、fake_iter ｜ 依赖：json、httpx、fastapi、backend.api.v1.pipeline、backend.dependencies |
| `tests/test_intake.py` | tests/test_intake.py | 类：FakeIntakeLLM ｜ 函数：__init__、ainvoke、test_graph_has_expected_nodes、test_run_intake_extracts_profile、test_run_intake_merges_existing_profile、test_run_intake_invalid_direction_falls_back_bottom_up、test_run_intake_accepts_message_list、test_run_intake_rejects_empty_input、test_run_intake_llm_failure_falls_to_prior、test_intake_api、_fake_run、_fake_user ｜ 依赖：httpx、pytest、fastapi、backend.core.retry、backend.agents.intake.graph、backend.core.exceptions、backend.dependencies |
| `tests/test_integration_chat.py` | 多轮记忆调用 fake 化：本文件聚焦路由挂载/CORS/JWT，不写真实对话历史。 | 函数：_fake_chat_memory、_fake_load、_fake_record、_fake_save、_reset_sse_app_status、_dispose_engine、test_chat_route_is_mounted、test_cors_middleware_installed、test_chat_stream_requires_auth、test_chat_stream_end_to_end_with_real_token ｜ 依赖：json、pytest、httpx、sse_starlette.sse、backend.db.seed、backend.dependencies、backend.main |
| `tests/test_knowledge.py` | tests/test_knowledge.py | 函数：test_extract_knowledge、test_run_pipeline_cleans_knowledge、_architect、_smith、_critic、test_unified_chat_build_graph_passes_cleaned_knowledge、_fake_architect、test_unified_chat_pipeline_passes_cleaned_knowledge、_fake_iter ｜ 依赖：pytest、backend.api.v1、backend.api.v1.unified_chat、backend.core.knowledge、backend.core.orchestrator |
| `tests/test_llm_factory.py` | tests/test_llm_factory.py | 类：Demo ｜ 函数：test_get_llm_returns_chat_model、test_get_llm_same_params_cached、test_unknown_agent_type_raises、test_structured_llm_is_runnable、test_clear_cache_empties_instances ｜ 依赖：pytest、langchain_core.language_models、langchain_core.runnables、pydantic、backend.core.llm_factory |
| `tests/test_logger.py` | tests/test_logger.py | 函数：test_fmt_event_only、test_fmt_with_kwargs、test_info_writes_structured_message、test_error_with_exc_info_does_not_drop_context ｜ 依赖：logging、backend.core.logger |
| `tests/test_material_smith.py` | 按 prompt 中的槽位类型造合法材料；bad_types 里的类型一律给坏输出。 | 类：FakeMaterialLLM、FailLLM ｜ 函数：_simple_graph、__init__、ainvoke、test_plan_slots_min_count、test_graph_has_expected_nodes、test_all_generated_ok、test_bad_slot_falls_to_template、test_verify_stage_sees_existing_materials、test_llm_failure_falls_to_fallback、test_invalid_graph_raises ｜ 依赖：json、pytest、backend.core.retry、backend.agents.material_smith.graph、backend.agents.material_smith.nodes、backend.core.exceptions、backend.rules.material_rules |
| `tests/test_mcp_integration.py` | tests/test_mcp_integration.py | 函数：_dispose_engine、_simple_graph、test_rules_mcp_mounted_end_to_end、test_graphs_mcp_mounted_end_to_end ｜ 依赖：json、httpx、pytest、backend.dependencies、backend.main、backend.mcp.client、backend.mcp.graph_search_server、backend.mcp.rule_check_server |
| `tests/test_mcp_tools.py` | tests/test_mcp_tools.py | 函数：_dispose_engine、_ensure_tables、_simple_graph、test_validate_target_graph_tool_valid、test_validate_target_graph_tool_invalid、test_validate_materials_tool_reports_missing、test_search_target_graphs_hits_inserted_row、test_search_target_graphs_no_hit、_jsonrpc_response、test_call_mcp_tool_single_dict、handler、test_call_mcp_tool_json_list_text ｜ 依赖：json、uuid、httpx、pytest、sqlalchemy、backend.db.migrations、backend.dependencies、backend.mcp.client |
| `tests/test_memory.py` | tests/test_memory.py | 类：_Resp、FakeSummaryLLM ｜ 函数：__init__、__init__、ainvoke、_dialogue、test_thread_id_and_config、test_memory_saver_singleton_and_isolation、test_trim_window_keeps_recent_rounds_and_system、test_trim_window_noop_when_within_window、test_should_trigger_summary_threshold、test_compress_to_summary_uses_llm_and_prev、test_msg_text_handles_list_content ｜ 依赖：langchain_core.messages、backend.core.memory |
| `tests/test_observability.py` | tests/test_observability.py | 类：FakeSpanCM、FakeLangfuseClient、BoomClient、BadEnterClient、FakeTrace ｜ 函数：__init__、__enter__、__exit__、__init__、start_as_current_observation、get_current_trace_id、update_current_span、score_current_trace、flush、test_disabled_by_default、test_enabled_turn_trace_calls_client_sequence、test_observability_error_never_breaks_call ｜ 依赖：json、contextlib、httpx、pytest、backend.core、backend.core.observability |
| `tests/test_orchestrator.py` | tests/test_orchestrator.py | 类：FakeIntentLLM、WeirdLLM ｜ 函数：_graph、_materials、_ok_architect、_ok_smith、_ok_critic、test_pipeline_fully_valid、test_pipeline_critic_fail_blocks_fully_valid、bad_critic、test_pipeline_degraded_material_blocks_fully_valid、degraded_smith、test_pipeline_architect_failed_short_circuits、failed_architect ｜ 依赖：pytest、backend.agents.critic.prompts、backend.core.exceptions、backend.core.orchestrator |
| `tests/test_replanner.py` | tests/test_replanner.py | 类：FakeReplannerLLM ｜ 函数：__init__、ainvoke、_report、test_graph_has_expected_nodes、test_high_level_continues_without_calling_llm、test_pending_level_asks_for_verification、test_rote_memory_rematerialize、test_mismatch_rebuilds_graph、test_repeat_same_failure_triggers_rebuild、test_invalid_failure_type_normalized_and_missing_filled、test_llm_failure_falls_back_to_rule_classify、test_replanner_rejects_invalid_input ｜ 依赖：httpx、pytest、fastapi、backend.core.retry、backend.agents.replanner.graph、backend.core.exceptions、backend.dependencies |
| `tests/test_retry.py` | tests/test_retry.py | 函数：_fast_retry、test_success_returns_immediately、ok、test_retryable_error_retries_then_succeeds、flaky、test_non_retryable_error_raises_without_retry、bad、test_exhausted_retries_fall_into_agent_fallback、always_fail、test_unknown_agent_type_falls_to_system_fallback、always_fail、test_timeout_triggers_retry_then_fallback ｜ 依赖：asyncio、pytest、backend.core.retry、backend.core.exceptions、backend.core.retry |
| `tests/test_rules.py` | tests/test_rules.py | 函数：_load_gold、_simple_graph、test_gold_01_is_valid、test_simple_graph_valid、test_r0_missing_knowledge_class、test_r2_negative_empty、test_m2b_positive_missing_concept、test_validate_materials_min_counts ｜ 依赖：json、pathlib、backend.rules.material_rules、backend.rules.target_graph_rules |
| `tests/test_unified_chat_history.py` | tests/test_unified_chat_history.py | 类：_Ctx ｜ 函数：_reset_sse_app_status、_dispose_engine、_ensure_tables、__init__、ctx、app、_fake_user、_real_db、_collect、_fake_route、_route、test_multi_turn_history_flow ｜ 依赖：json、uuid、httpx、pytest、fastapi、sse_starlette.sse、backend.api.v1、backend.api.v1.unified_chat |
| `tests/test_unified_chat_route.py` | tests/test_unified_chat_route.py | 类：_Resp、FakeRouteLLM ｜ 函数：__init__、__init__、ainvoke、test_pre_filter_greeting、test_pre_filter_thanks、test_pre_filter_bye、test_pre_filter_identity_regex、test_pre_filter_capability_regex、test_exact_match_not_contains、test_real_question_passes_through、test_llm_route_valid_label、test_llm_route_invalid_label_falls_back ｜ 依赖：backend.api.v1.unified_chat |
| `tests/test_unified_chat_stream.py` | 多轮记忆调用 fake 化：本文件保持离线/无 DB 写入（多轮真实链路见 test_unified_chat_history.py）。 | 函数：_fake_chat_memory、_fake_load、_fake_record、_fake_save、_reset_sse_app_status、app、_fake_user、_fake_db、_collect、_route、_fake_route、test_pre_filter_branch_zero_llm ｜ 依赖：json、httpx、pytest、fastapi、backend.api.v1、backend.dependencies |


## 四、源码与文件内容


### 目录 `backend`


#### `backend/config.py`

> 类型 `py` ｜ 大小 2.4KB ｜ 行数 68

```python
# backend/config.py
# 全项目唯一的「配置中心」：从 .env.local 读取所有配置项，供任何模块取用。
# 任何地方要用配置都从这里取，绝不在代码里硬编码。

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """配置模型：每个类属性对应 .env.local 里的一项配置（大小写不敏感）。"""

    # ── 数据库（PostgreSQL）──
    db_host: str = "localhost"
    db_port: int = 5433          # 宿主 5432 已占用，隔离到 5433
    db_name: str = "learningdiagnoser"
    db_user: str                 # 必填
    db_password: str             # 必填

    # ── Milvus 向量库 ──
    milvus_host: str = "localhost"
    milvus_port: int = 19531     # 宿主 19530 已占用，隔离到 19531

    # ── 大模型（DeepSeek）──
    deepseek_api_key: str        # 必填
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model_chat: str = "deepseek-chat"
    deepseek_model_coder: str = "deepseek-coder"

    # ── JWT 认证 ──
    jwt_secret_key: str          # 必填
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 10080

    # ── 可观测性（Langfuse）──
    langfuse_enabled: bool = False                     # 开关：默认关闭，未启用时观测层全部 Noop
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"  # 自托管改为 http://localhost:3000

    # ── 应用基础配置 ──
    app_env: str = "local"
    app_debug: bool = False
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"
    default_tenant_id: str = "tenant_default"

    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def database_url(self) -> str:
        """把数据库散件拼成 SQLAlchemy 异步连接串。"""
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache()
def get_settings() -> Settings:
    """获取全局唯一的配置对象（@lru_cache 保证只创建一次、只读一次文件）。"""
    return Settings()
```


#### `backend/dependencies.py`

> 类型 `py` ｜ 大小 2.3KB ｜ 行数 73

```python
# backend/dependencies.py
# FastAPI 依赖注入：① 数据库会话 get_db  ② 当前用户鉴权 get_current_user

from collections.abc import AsyncGenerator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from backend.config import get_settings

settings = get_settings()

# 异步引擎（连接池）
engine = create_async_engine(
    settings.database_url,
    pool_size=10,
    max_overflow=20,
    echo=False,
)

# 会话工厂：Agent 节点、迁移脚本、测试都可复用
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI 依赖：获取异步数据库会话，自动提交 / 回滚 / 关闭。"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


# ── JWT 鉴权 ───────────────────────────────────────────────────
bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> dict:
    """FastAPI 依赖：验证 JWT Token，返回当前用户信息。

    返回 {"user_id": str, "role": str, "tenant_id": str}；Token 无效则抛 401。
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无效的认证凭证",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
        user_id: str = payload.get("sub")
        role: str = payload.get("role", "learner")
        tenant_id: str = payload.get("tenant_id", settings.default_tenant_id)

        if not user_id:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    return {"user_id": user_id, "role": role, "tenant_id": tenant_id}
```


#### `backend/main.py`

> 类型 `py` ｜ 大小 3.5KB ｜ 行数 103

```python
# backend/main.py
# 学诊后端应用入口（FastAPI）：
#   启动时配置日志 + 执行幂等迁移 + 驱动 MCP session manager；关闭时清 LLM 缓存；
#   CORS；挂载 /api/v1 路由与 /mcp/* 两个 MCP 子应用；/health 健康检查。

import os
import sys

# Windows conda 专用：把 base 的 Library/bin 加入 DLL 搜索路径，
# 让 _lzma.pyd 能找到 liblzma.dll（非 Windows 跳过，不影响 Linux/Mac）
if sys.platform == "win32":
    _conda_base_lib_bin = os.path.normpath(
        os.path.join(os.path.dirname(sys.executable), "../Instruction", "..", "Library", "bin")
    )
    if os.path.isdir(_conda_base_lib_bin):
        os.add_dll_directory(_conda_base_lib_bin)

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.router import api_router
from backend.config import get_settings
from backend.core.llm_factory import LLMFactory
from backend.core.logger import configure_logging, get_logger
from backend.db.migrations import run_migrations
from backend.mcp.graph_search_server import mcp as graph_search_mcp
from backend.mcp.rule_check_server import mcp as rule_check_mcp

logger = get_logger(__name__)

# MCP 子应用提前创建：streamable_http_app() 会懒创建 session_manager，
# 模块级先调一次，让下面的 lifespan（session_manager.run）与 mount 共享同一实例
_GRAPH_SEARCH_MCP_APP = graph_search_mcp.streamable_http_app()
_RULE_CHECK_MCP_APP = rule_check_mcp.streamable_http_app()


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    logger.info("app.starting")
    try:
        await run_migrations()
    except Exception as e:  # noqa: BLE001 - 数据库未起时不阻断应用启动
        logger.warning("app.migrations_skipped", error=str(e))
    # app.mount() 不会传播子应用 lifespan，必须手动驱动 MCP 的 session manager
    # （否则首个 MCP 请求会抛 RuntimeError: Task group is not initialized）
    async with graph_search_mcp.session_manager.run():
        async with rule_check_mcp.session_manager.run():
            try:
                yield
            finally:
                LLMFactory.clear_cache()  # 关闭时清掉模型实例缓存
                logger.info("app.stopped")


app = FastAPI(
    title="学诊 LearningDiagnoser",
    description="基于《学习观》的多智能体学习诊断系统（LangGraph + FastAPI + SSE + MCP）",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS：允许本地前端开发端口跨域访问（课件 8.6：3000 / 5173 / 8080）
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")

# MCP 子应用挂载（FastMCP 自动追加 /mcp）：
#   靶图检索 → /mcp/graphs/mcp    规则校验 → /mcp/rules/mcp
app.mount("/mcp/graphs", _GRAPH_SEARCH_MCP_APP)
app.mount("/mcp/rules", _RULE_CHECK_MCP_APP)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "learningdiagnoser"}


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "backend.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False,
    )
```


### 目录 `backend/agents/architect`


#### `backend/agents/architect/graph.py`

> 类型 `py` ｜ 大小 2.5KB ｜ 行数 81

```python
# backend/agents/architect/graph.py
# Architect Agent 的 LangGraph 装配：生成 → 校验 → 修复/降级，外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.architect.nodes import (
    degrade_node,
    generate_node,
    repair_node,
    route_after_validate,
    validate_node,
)
from backend.agents.architect.state import ArchitectState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_architect_graph():
    """装配靶图拆解图：
    START → generate → validate ─(ok)→ END
                          ├─(repair)→ repair → validate
                          └─(degrade)→ degrade → END
    """
    builder = StateGraph(ArchitectState)
    builder.add_node("generate", generate_node)
    builder.add_node("validate", validate_node)
    builder.add_node("repair", repair_node)
    builder.add_node("degrade", degrade_node)

    builder.add_edge(START, "generate")
    builder.add_edge("generate", "validate")
    builder.add_conditional_edges(
        "validate",
        route_after_validate,
        {"ok": END, "repair": "repair", "degrade": "degrade"},
    )
    builder.add_edge("repair", "validate")
    builder.add_edge("degrade", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
ARCHITECT_GRAPH = build_architect_graph()


async def run_architect(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    llm: Any = None,
) -> dict[str, Any]:
    """执行靶图拆解（带三层兜底）。

    返回统一结构：
      {"graph", "status"(ok|degraded|failed), "issues", "warnings", "attempt"}
      极端情况下（重试耗尽且降级失败）为 fallback 字典：{"fallback_used": True, ...}
    """
    if not isinstance(knowledge, str) or not knowledge.strip():
        raise InvalidInputError("knowledge 不能为空", agent_type="architect")

    @with_retry(agent_type="architect")
    async def _invoke() -> dict[str, Any]:
        initial: ArchitectState = {
            "knowledge": knowledge.strip(),
            "knowledge_class": knowledge_class,
            "max_repair": max_repair,
            "attempt": 0,
            "graph": None,
            "issues": [],
            "status": "",
            "warnings": [],
        }
        if llm is not None:
            initial["llm"] = llm
        return await ARCHITECT_GRAPH.ainvoke(initial)

    result = await _invoke()
    return dict(result)
```


#### `backend/agents/architect/nodes.py`

> 类型 `py` ｜ 大小 7.6KB ｜ 行数 220

```python
# backend/agents/architect/nodes.py
# Architect 图的节点：generate（生成）→ validate（规则校验 R0–R7）→ repair（带 Issue 修复）/ degrade（降级）

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from backend.agents.architect.prompts import SYSTEM_PROMPT, build_user_prompt
from backend.agents.architect.state import ArchitectState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm
from backend.rules.target_graph_rules import validate_target_graph


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class SubModelOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    role: str
    name: str | None = None
    model_type: str
    input_space: dict[str, Any] | None = None
    output_space: dict[str, Any] | None = None
    mediators: list[str] | None = None
    relation_type: str | None = None
    properties: list[str] | None = None
    contrast_set: list[str] | None = None
    materials_required: list[str]
    notes: str | None = None
    mastery: dict[str, Any] | None = None


class DepOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    from_: str = Field(alias="from")
    to: str
    kind: str = "required"


class TargetGraphOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    knowledge_class: str
    submodels: list[SubModelOutput]
    deps: list[DepOutput] = []
    entry: list[str] = []
    exit: list[str] = []
    four_dim: dict[str, Any] | None = None
    status: str = "draft"


def _to_graph_dict(result: Any) -> dict[str, Any]:
    """结构化输出对象 / dict 统一转成靶图 dict。"""
    if isinstance(result, dict):
        return result
    if hasattr(result, "model_dump"):
        data = result.model_dump(by_alias=True, exclude_none=True)
        return dict(data)
    raise AgentExecutionError(
        f"模型输出无法解析为靶图：{type(result).__name__}", agent_type="architect"
    )


def _issue_to_dict(issue: Any) -> dict[str, str]:
    return {
        "rule": issue.rule,
        "code": issue.code,
        "path": issue.path,
        "message": issue.message[:200],
    }


def normalize_concept_only_graph(graph: dict[str, Any]) -> dict[str, Any]:
    """concept_only 一致性确定性规范化（在规则校验前纠偏）。

    concept_only 语义要求（R1）：不得含 associative/relation 子模型、deps 为空、
    entry/exit 等于全部判别模型 id。LLM 输出若被判 concept_only 却仍带依赖边或
    错误 entry/exit，在此直接修正；没有可保留的判别模型时原样返回交给规则闸报错。
    """
    if not isinstance(graph, dict) or graph.get("knowledge_class") != "concept_only":
        return graph
    subs = graph.get("submodels")
    if not isinstance(subs, list):
        return graph
    kept = [
        s
        for s in subs
        if isinstance(s, dict)
        and s.get("model_type") == "discriminative"
        and s.get("role") != "relation"
    ]
    if not kept:
        return graph
    ids = [s["id"] for s in kept if isinstance(s.get("id"), str) and s.get("id")]
    return {
        **graph,
        "submodels": kept,
        "deps": [],
        "entry": list(ids),
        "exit": list(ids),
    }


async def _call_llm(state: ArchitectState) -> dict[str, Any]:
    """调用结构化 LLM 生成（或带 Issue 修复）一张靶图。"""
    llm = state.get("llm") or get_structured_llm("architect", TargetGraphOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(
                state["knowledge"],
                state.get("knowledge_class", "auto"),
                state.get("issues") or None,
            ),
        },
    ]
    result = await llm.ainvoke(messages)
    graph = _to_graph_dict(result)
    graph = normalize_concept_only_graph(graph)
    graph.setdefault("status", "draft")
    return graph


async def generate_node(state: ArchitectState) -> dict[str, Any]:
    """节点一：首次生成靶图。"""
    graph = await _call_llm(state)
    return {"graph": graph, "attempt": state.get("attempt", 0) + 1}


async def repair_node(state: ArchitectState) -> dict[str, Any]:
    """节点三：带着校验 Issue 重写靶图（修复轮）。"""
    graph = await _call_llm(state)
    return {"graph": graph, "attempt": state.get("attempt", 0) + 1}


def validate_node(state: ArchitectState) -> dict[str, Any]:
    """节点二：规则闸校验（R0–R7 纯函数，零 Token）。"""
    issues = validate_target_graph(state.get("graph") or {})
    if not issues:
        return {"issues": [], "status": "ok"}
    return {"issues": [_issue_to_dict(i) for i in issues]}


def route_after_validate(state: ArchitectState) -> str:
    """条件边路由：无 Issue → ok；还有修复额度 → repair；额度耗尽 → degrade。"""
    if not state.get("issues"):
        return "ok"
    if state.get("attempt", 0) <= state.get("max_repair", 2):
        return "repair"
    return "degrade"


def degrade_node(state: ArchitectState) -> dict[str, Any]:
    """节点四：降级——按 knowledge_class 降到最小可用靶图，产物 status 必须是 draft。

    降级后对新靶图重跑 R0–R7 校验并覆盖 issues（不再保留降级前的过期 Issue）；
    降级前的 Issue 摘要保留在 warnings 里供排查。
    """
    graph = state.get("graph") or {}
    issues = state.get("issues") or []
    warnings = [f"本次拆分未通过完整性校验：{i.get('rule')}:{i.get('code')}" for i in issues[:5]]
    subs = [s for s in graph.get("submodels") or [] if isinstance(s, dict)]
    kc = graph.get("knowledge_class")

    def _revalidate(g: dict[str, Any]) -> list[dict[str, str]]:
        return [_issue_to_dict(i) for i in validate_target_graph(g)]

    if kc == "concept_only":
        keep = [s for s in subs if s.get("model_type") == "discriminative"][:1]
        if not keep or not isinstance(keep[0].get("id"), str):
            return {
                "graph": graph or None,
                "status": "failed",
                "warnings": warnings + ["无可降级的判别模型，需人工介入"],
            }
        sid = keep[0]["id"]
        degraded = {
            **graph,
            "submodels": keep,
            "deps": [],
            "entry": [sid],
            "exit": [sid],
            "status": "draft",
        }
        return {
            "graph": degraded,
            "status": "degraded",
            "issues": _revalidate(degraded),
            "warnings": warnings + ["已降级为单判别模型靶图"],
        }

    rel = next((s for s in subs if s.get("role") == "relation"), None)
    ins = [s for s in subs if s.get("role") == "input_concept"][:1]
    outs = [s for s in subs if s.get("role") == "output_concept"][:1]
    if rel is None or not ins or not outs:
        return {
            "graph": graph or None,
            "status": "failed",
            "warnings": warnings + ["两端判别模型或联结模型缺失，无法降级"],
        }
    deps = [
        {"from": s["id"], "to": rel["id"], "kind": "required"} for s in ins + outs
    ]
    degraded = {
        **graph,
        "submodels": ins + outs + [rel],
        "deps": deps,
        "entry": [s["id"] for s in ins + outs],
        "exit": [rel["id"]],
        "status": "draft",
    }
    return {
        "graph": degraded,
        "status": "degraded",
        "issues": _revalidate(degraded),
        "warnings": warnings + ["已降级为单联结模型靶图（含两端判别模型）"],
    }
```


#### `backend/agents/architect/prompts.py`

> 类型 `py` ｜ 大小 4.9KB ｜ 行数 77

```python
# backend/agents/architect/prompts.py
# Architect 的提示词：硬约束（来自《学习观》靶图契约 R0–R7）+ 用户提示构造函数。

import json

MAX_ERROR_MESSAGE_CHARS = 120
MAX_ERRORS_IN_PROMPT = 8

SYSTEM_PROMPT = """你是学习诊断系统的靶图拆解器。输出必须是一个合法 JSON 对象（由结构化输出绑定），不写解释。

必须同时满足以下硬约束（任一条不满足都会被打回重写）：
1. knowledge_class 只能是 concept_only 或 relation_with_context。
2. 子模型数量 1–7，id 唯一。
3. role 只能是 input_concept / output_concept / relation；model_type 只能是 discriminative / associative。
4. 若 knowledge_class 为 concept_only：不得出现 associative 或 relation 子模型；deps 必须为空数组 []；
   entry 与 exit 必须都等于全部子模型 id 的集合（多个判别模型时每个 id 都要列出）。
   若知识点包含多个带依赖/映射的规则（如「求导法则」含和差、积、商、链式），必须判为
   relation_with_context，并含 input_concept / output_concept / relation 子模型。
5. 每个 discriminative 子模型必须在 output_space 给 concept 与至少一个 negative；负概念不得与 concept 同名。
6. 每个 associative 子模型必须给 relation_type（constant/positive/negative/linear/nonlinear/proportional/inverse）与 mediators（可以是空数组，但键必须存在）。
7. role 是子模型在靶图中的位置，不是内容的标签。当 knowledge_class 为 relation_with_context 时，
   必须恰好有一个 role=relation 的子模型，并同时存在 role=input_concept 与 role=output_concept 的子模型；
   deps 必须同时包含 from=input_concept 的 id → to=relation 的 id（kind=required）
   与 from=output_concept 的 id → to=relation 的 id（kind=required）两条。
8. deps 里 kind 只能是 required 或 soft；deps 不得成环。
9. 每个子模型的 materials_required 必须是数组且必含 verify：
   discriminative 用 ["upper", "lower", "positive", "negative", "contrast", "verify"]；
   associative 用 ["upper", "lower", "factor", "relation", "verify"]。
10. entry 为入度为 0 的子模型 id 列表，exit 为出度为 0 的子模型 id 列表，两者都不能为空。

完整示例（知识点：召回策略 与 召回率 的关系）：
{"knowledge_class": "relation_with_context",
 "submodels": [
  {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative",
   "input_space": {"signal": ["是否并行两路召回", "两路结果是否合并后统一排序"], "notes": "两路都要有"},
   "output_space": {"concept": "Hybrid 召回", "negative": ["单路向量召回"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["单路向量召回"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
  {"id": "sm2", "role": "output_concept", "name": "召回率", "model_type": "discriminative",
   "input_space": {"signal": ["被召回的文档数 / 库中全部相关文档数"], "notes": "分母是应召回全集"},
   "output_space": {"concept": "召回率", "negative": ["准确率"]},
   "mediators": [], "relation_type": null, "properties": [], "contrast_set": ["准确率"],
   "materials_required": ["upper", "lower", "positive", "negative", "contrast", "verify"]},
  {"id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
   "input_space": {"signal": ["召回通路数", "topK", "过滤条件严格度"], "notes": "三者可独立变化"},
   "output_space": {"concept": "召回率", "negative": []},
   "mediators": ["topK", "过滤条件严格度", "查询改写质量"], "relation_type": "nonlinear",
   "properties": [], "contrast_set": [],
   "materials_required": ["upper", "lower", "factor", "relation", "verify"]}],
 "deps": [{"from": "sm1", "to": "sm3", "kind": "required"},
          {"from": "sm2", "to": "sm3", "kind": "required"}],
 "entry": ["sm1", "sm2"], "exit": ["sm3"],
 "status": "draft"}"""


def build_user_prompt(
    knowledge: str,
    knowledge_class: str = "auto",
    issues: list[dict] | None = None,
) -> str:
    """用户提示：知识点 + 类别要求；修复轮附带上一次失败的 Issue 清单。"""
    base: dict = {
        "knowledge": knowledge,
        "knowledge_class": knowledge_class,
    }
    if issues:
        base["previous_errors"] = [
            {
                "rule": i.get("rule", ""),
                "code": i.get("code", ""),
                "path": i.get("path", ""),
                "message": str(i.get("message", ""))[:MAX_ERROR_MESSAGE_CHARS],
            }
            for i in issues[:MAX_ERRORS_IN_PROMPT]
        ]
        base["instruction"] = "上一次输出未通过校验，请按 previous_errors 逐条修正，重新输出完整靶图。"
    return json.dumps(base, ensure_ascii=False)
```


#### `backend/agents/architect/state.py`

> 类型 `py` ｜ 大小 1.0KB ｜ 行数 21

```python
# backend/agents/architect/state.py
# Architect（靶图拆解器）的 LangGraph State：所有节点共享的一份数据。

from typing import Any, TypedDict


class ArchitectState(TypedDict, total=False):
    # ── 输入 ──
    knowledge: str                                            # 待学知识点
    knowledge_class: str                                      # "auto" 或指定类别
    max_repair: int                                           # 最大修复次数（默认 2）
    llm: Any                                                  # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    attempt: int                                              # 已生成次数
    graph: dict[str, Any] | None                              # 当前靶图
    issues: list[dict[str, Any]]                              # R0–R7 校验 Issue 列表

    # ── 输出 ──
    status: str                                               # ok | degraded | failed
    warnings: list[str]
```


### 目录 `backend/agents/chat_memory`


#### `backend/agents/chat_memory/__init__.py`

> 类型 `py` ｜ 大小 0.1KB ｜ 行数 2

```python
# backend/agents/chat_memory/__init__.py
# 会话记忆图包：Checkpointer（MemorySaver）驱动的多轮对话记忆 + 摘要压缩落库。
```


#### `backend/agents/chat_memory/graph.py`

> 类型 `py` ｜ 大小 5.1KB ｜ 行数 136

```python
# backend/agents/chat_memory/graph.py
# 会话记忆图（LangGraph + MemorySaver）：
#   START → load_memory → save_memory → END
# compile(checkpointer=get_memory_saver("chat")) 后，同一 thread_id 的 messages 由
# Checkpointer 自动恢复 + add_messages 累加（多轮记忆）；进程重启后回退 DB 持久化历史。

from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph import END, START, StateGraph

from backend.agents.chat_memory.nodes import load_memory_node, save_memory_node
from backend.agents.chat_memory.state import ChatMemoryState
from backend.core.logger import get_logger
from backend.core.memory import (
    DEFAULT_WINDOW_SIZE,
    build_config,
    build_thread_id,
    get_memory_saver,
    trim_messages_to_window,
)

logger = get_logger(__name__)


def build_chat_memory_graph():
    """装配会话记忆图并绑定 chat 专属 MemorySaver。"""
    builder = StateGraph(ChatMemoryState)
    builder.add_node("load_memory", load_memory_node)
    builder.add_node("save_memory", save_memory_node)
    builder.add_edge(START, "load_memory")
    builder.add_edge("load_memory", "save_memory")
    builder.add_edge("save_memory", END)
    return builder.compile(checkpointer=get_memory_saver("chat"))


# 模块级编译一次，所有会话共用同一图实例（thread_id 隔离）
CHAT_MEMORY_GRAPH = build_chat_memory_graph()


async def record_chat_turn(
    user_id: str,
    session_id: str,
    user_message: str,
    assistant_message: str,
    *,
    label: str | None = None,
    tenant_id: str = "tenant_default",
) -> dict[str, Any]:
    """记录一轮对话进会话记忆图（同 thread_id 的 messages 由 Checkpointer 自动续接）。"""
    if not user_id or not session_id:
        return {"turn_count": 0, "summary": "", "should_summarize": False}
    state: ChatMemoryState = {
        "messages": [
            HumanMessage(content=user_message),
            AIMessage(content=assistant_message),
        ],
        "user_id": user_id,
        "session_id": session_id,
        "tenant_id": tenant_id,
        "last_label": label or "",
    }
    result = await CHAT_MEMORY_GRAPH.ainvoke(state, config=build_config(user_id, session_id))
    turn_count = int(result.get("turn_count") or 0)
    logger.info(
        "chat_memory.turn_recorded",
        thread_id=build_thread_id(user_id, session_id),
        turn_count=turn_count,
        should_summarize=bool(result.get("should_summarize")),
        summarized=bool(result.get("summarized")),
    )
    return {
        "turn_count": turn_count,
        "summary": str(result.get("summary") or ""),
        "should_summarize": bool(result.get("should_summarize")),
    }


async def load_chat_history(
    user_id: str,
    session_id: str,
    *,
    window_size: int = DEFAULT_WINDOW_SIZE,
    db: Any = None,
) -> dict[str, Any]:
    """读取会话记忆：优先 Checkpointer（进程内热状态），缺失时回退 DB 持久化历史。"""
    if not user_id or not session_id:
        return {"messages": [], "summary": "", "turn_count": 0}

    messages: list[BaseMessage] = []
    summary = ""
    turn_count = 0
    try:
        snapshot = await CHAT_MEMORY_GRAPH.aget_state(build_config(user_id, session_id))
        values = getattr(snapshot, "values", None) or {}
        messages = list(values.get("messages") or [])
        summary = str(values.get("summary") or "")
        turn_count = int(values.get("turn_count") or 0)
    except Exception as e:  # noqa: BLE001 - Checkpointer 不可用则回退 DB
        logger.warning("chat_memory.load_checkpoint_failed", error=str(e))

    if messages:
        return {
            "messages": trim_messages_to_window(messages, window_size=window_size),
            "summary": summary,
            "turn_count": turn_count,
        }

    # ── 进程重启后 MemorySaver 为空 → 回退 DB 持久化历史 ──
    thread_id = build_thread_id(user_id, session_id)
    try:
        from backend.db.chat_store import get_chat_session, list_chat_messages

        if db is not None:
            rows = await list_chat_messages(db, thread_id, limit=window_size * 2)
            sess = await get_chat_session(db, thread_id)
        else:
            from backend.dependencies import AsyncSessionLocal

            async with AsyncSessionLocal() as s:
                rows = await list_chat_messages(s, thread_id, limit=window_size * 2)
                sess = await get_chat_session(s, thread_id)
        hist: list[BaseMessage] = [
            HumanMessage(content=r["content"])
            if r["role"] == "user"
            else AIMessage(content=r["content"])
            for r in rows
        ]
        return {
            "messages": hist,
            "summary": str((sess or {}).get("summary") or summary),
            "turn_count": int((sess or {}).get("turn_count") or (len(hist) // 2)),
        }
    except Exception as e:  # noqa: BLE001 - DB 也失败则返回空历史
        logger.warning("chat_memory.load_db_failed", error=str(e))
        return {"messages": [], "summary": summary, "turn_count": turn_count}
```


#### `backend/agents/chat_memory/nodes.py`

> 类型 `py` ｜ 大小 2.8KB ｜ 行数 72

```python
# backend/agents/chat_memory/nodes.py
# 会话记忆图的两个节点：
#   load_memory_node → 裁剪滑动窗口、算轮数、判定是否触发摘要压缩
#   save_memory_node → 到压缩点时调 LLM 生成新摘要并 UPSERT 到 chat_sessions

from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from backend.agents.chat_memory.state import ChatMemoryState
from backend.core.logger import get_logger
from backend.core.memory import (
    DEFAULT_WINDOW_SIZE,
    build_thread_id,
    compress_to_summary,
    should_trigger_summary,
    trim_messages_to_window,
)
from backend.db.chat_store import save_chat_summary
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

SUMMARY_TRIGGER_EVERY = DEFAULT_WINDOW_SIZE  # 每 10 轮触发一次摘要压缩


async def load_memory_node(state: ChatMemoryState) -> dict[str, Any]:
    """每轮第一个节点：裁剪滑动窗口、重算轮数、判定本轮是否到达摘要压缩点。"""
    messages: list[BaseMessage] = list(state.get("messages") or [])
    window = trim_messages_to_window(messages, window_size=DEFAULT_WINDOW_SIZE)
    dialogue_count = sum(
        1 for m in messages if isinstance(m, (HumanMessage, AIMessage))
    )
    return {
        "window_messages": window,
        "turn_count": dialogue_count // 2,
        "should_summarize": should_trigger_summary(
            messages, threshold=SUMMARY_TRIGGER_EVERY
        ),
    }


async def save_memory_node(state: ChatMemoryState) -> dict[str, Any]:
    """最后一个节点：到压缩点时压缩摘要并 UPSERT 到 chat_sessions（失败不阻断）。"""
    if not state.get("should_summarize"):
        return {"summarized": False}

    messages: list[BaseMessage] = list(state.get("messages") or [])
    existing = state.get("summary") or ""
    try:
        new_summary = await compress_to_summary(messages, existing_summary=existing)
    except Exception as e:  # noqa: BLE001 - 摘要失败不影响本轮对话
        logger.warning("chat_memory.summary_compress_failed", error=str(e))
        return {"summarized": False}

    user_id = state.get("user_id") or ""
    session_id = state.get("session_id") or ""
    try:
        async with AsyncSessionLocal() as db:
            await save_chat_summary(
                db,
                thread_id=build_thread_id(user_id, session_id),
                session_id=session_id,
                summary=new_summary,
                tenant_id=state.get("tenant_id") or "tenant_default",
                user_id=user_id or None,
            )
            await db.commit()
    except Exception as e:  # noqa: BLE001 - 落库失败不阻断
        logger.warning("chat_memory.summary_persist_failed", error=str(e))

    return {"summary": new_summary, "summarized": True}
```


#### `backend/agents/chat_memory/state.py`

> 类型 `py` ｜ 大小 0.9KB ｜ 行数 20

```python
# backend/agents/chat_memory/state.py
# 会话记忆图 State：messages 用 add_messages reducer，同 thread_id 跨轮自动累加。

from typing import Annotated, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class ChatMemoryState(TypedDict, total=False):
    messages: Annotated[list[BaseMessage], add_messages]  # 会话全量消息（reducer 累加）
    window_messages: list[BaseMessage]  # 滑动窗口裁剪后的最近 N 轮（展示/上下文用）
    summary: str                        # 学习画像摘要（每 10 轮压缩一次）
    turn_count: int                     # 累计对话轮数
    should_summarize: bool              # 本轮是否触发摘要压缩
    summarized: bool                    # 本轮是否真的产出了新摘要
    user_id: str
    session_id: str
    tenant_id: str
    last_label: str
```


### 目录 `backend/agents/coach`


#### `backend/agents/coach/__init__.py`

> 类型 `py` ｜ 大小 0.2KB ｜ 行数 2

```python
# backend/agents/coach/__init__.py
# Coach（学习执行）Agent 包：材料集 → 阶段化会话（定向→示范→练习→变式→反馈），例规/规例编排。
```


#### `backend/agents/coach/graph.py`

> 类型 `py` ｜ 大小 2.9KB ｜ 行数 90

```python
# backend/agents/coach/graph.py
# Coach Agent 的 LangGraph 装配（状态机）：
#   START → organize（分组+拓扑序）→ schedule（五阶段展开）→ step ─(done)→ END
#                                                              └─(advance)→ advance → step

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.coach.nodes import (
    advance_node,
    organize_node,
    route_after_step,
    schedule_node,
    step_node,
)
from backend.agents.coach.state import CoachState
from backend.core.exceptions import InvalidInputError


def build_coach_graph():
    """装配学习执行状态机。"""
    builder = StateGraph(CoachState)
    builder.add_node("organize", organize_node)
    builder.add_node("schedule", schedule_node)
    builder.add_node("step", step_node)
    builder.add_node("advance", advance_node)

    builder.add_edge(START, "organize")
    builder.add_edge("organize", "schedule")
    builder.add_edge("schedule", "step")
    builder.add_conditional_edges(
        "step",
        route_after_step,
        {"advance": "advance", "done": END},
    )
    builder.add_edge("advance", "step")
    return builder.compile()


# 模块级编译一次，后续调用复用
COACH_GRAPH = build_coach_graph()


async def run_coach(
    graph: dict[str, Any],
    materials: list[dict[str, Any]],
    *,
    direction: str | None = None,
    diagnosis: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """执行学习执行编排（状态机推演完一遍）：材料集 → 阶段化会话计划。

    direction 优先级：显式传入（bottom_up / top_down）> diagnosis.recommended_direction > bottom_up。
    返回统一结构：
      {"direction", "submodels_order", "stages", "total_steps", "finished": True, "status": "ok"}
    """
    if not isinstance(graph, dict) or not graph:
        raise InvalidInputError("graph 必须是非空 dict", agent_type="coach")
    if not isinstance(materials, list):
        raise InvalidInputError("materials 必须是 list", agent_type="coach")

    dir_ = direction
    if dir_ not in ("bottom_up", "top_down"):
        rec = (diagnosis or {}).get("recommended_direction")
        dir_ = rec if rec in ("bottom_up", "top_down") else "bottom_up"

    initial: CoachState = {
        "graph": graph,
        "materials": materials,
        "direction": dir_,
        "diagnosis": diagnosis,
        "submodels_order": [],
        "grouped": {},
        "stages": [],
        "total_steps": 0,
        "cursor": 0,
        "current_stage": None,
        "finished": False,
        "status": "",
    }
    result = await COACH_GRAPH.ainvoke(initial)
    return {
        "direction": dir_,
        "submodels_order": result.get("submodels_order") or [],
        "stages": result.get("stages") or [],
        "total_steps": int(result.get("total_steps") or 0),
        "finished": bool(result.get("finished")),
        "status": "ok",
    }
```


#### `backend/agents/coach/nodes.py`

> 类型 `py` ｜ 大小 6.9KB ｜ 行数 203

```python
# backend/agents/coach/nodes.py
# Coach 图的节点：
#   organize（拓扑排序 + 按模型分组材料）→ schedule（逐子模型展开五阶段）
#   → step / advance（游标逐阶段推进，条件路由直到走完）

from collections import deque
from typing import Any

from backend.agents.coach.prompts import (
    LOWER_TYPES,
    PHASE_LABELS,
    UPPER_TYPES,
    VERIFY_TYPES,
    feedback_instruction,
    orient_instruction,
    practice_instruction,
    variant_instruction,
)
from backend.agents.coach.state import CoachState


def order_submodels(graph: dict[str, Any]) -> list[str]:
    """按 deps 做拓扑排序（Kahn 算法；同层保持子模型声明顺序；有环兜底按原序补尾）。"""
    subs = [
        s
        for s in (graph.get("submodels") or [])
        if isinstance(s, dict) and s.get("id")
    ]
    order_ids = [str(s["id"]) for s in subs]
    idx = {sid: i for i, sid in enumerate(order_ids)}
    indeg = {sid: 0 for sid in order_ids}
    adj: dict[str, list[str]] = {sid: [] for sid in order_ids}
    for d in graph.get("deps") or []:
        if not isinstance(d, dict):
            continue
        a, b = str(d.get("from") or ""), str(d.get("to") or "")
        if a in indeg and b in indeg and a != b:
            adj[a].append(b)
            indeg[b] += 1

    ready = deque(sorted((sid for sid in order_ids if indeg[sid] == 0), key=lambda x: idx[x]))
    out: list[str] = []
    while ready:
        cur = ready.popleft()
        out.append(cur)
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                ready.append(nxt)
        if len(ready) > 1:
            ready = deque(sorted(ready, key=lambda x: idx[x]))
    for sid in order_ids:  # 有环兜底：剩余节点按原序追加，不丢子模型
        if sid not in out:
            out.append(sid)
    return out


def organize_node(state: CoachState) -> dict[str, Any]:
    """节点一：拓扑排序子模型 + 按 submodel_id 分组材料。

    第 34 章「组织材料」：若一份材料中有 A、B、C 三个模型，要把它们的材料分开，
    避免 A 的例子和 B 的例子混在一起导致建模偏差。未知子模型的材料直接忽略。
    """
    graph = state["graph"]
    materials = state.get("materials") or []
    order = order_submodels(graph)
    grouped: dict[str, list[dict[str, Any]]] = {sid: [] for sid in order}
    for m in materials:
        if not isinstance(m, dict):
            continue
        sid = str(m.get("submodel_id") or "")
        if sid in grouped:
            grouped[sid].append(m)
    return {"submodels_order": order, "grouped": grouped}


def _split(
    mats: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    upper = [m for m in mats if m.get("type") in UPPER_TYPES]
    lower = [m for m in mats if m.get("type") in LOWER_TYPES]
    verify = [m for m in mats if m.get("type") in VERIFY_TYPES]
    return upper, lower, verify


def _stage(
    submodel_id: str,
    submodel_name: str,
    phase: str,
    title: str,
    instruction: str,
    mats: list[dict[str, Any]],
) -> dict[str, Any]:
    return {
        "phase": phase,
        "phase_label": PHASE_LABELS[phase],
        "submodel_id": submodel_id,
        "submodel_name": submodel_name,
        "title": title,
        "instruction": instruction,
        "kind": "material" if mats else "prompt",
        "materials": mats,
        "material_ids": [
            str(m.get("material_id")) for m in mats if m.get("material_id")
        ],
    }


def schedule_node(state: CoachState) -> dict[str, Any]:
    """节点二：每个子模型展开五阶段；direction 决定示范阶段「例/规」先后顺序。

    阶段与材料映射：
      orient      无材料（定向提示；bottom_up 先例后规 / top_down 先规后例）
      demonstrate 例+规（bottom_up：lower 在前；top_down：upper 在前）
      practice    verify 材料（独立练习）
      variant     contrast 对比例组优先，无则用 lower
      feedback    upper 材料（回看三个表述）
    """
    graph = state["graph"]
    direction = state.get("direction") or "bottom_up"
    if direction not in ("bottom_up", "top_down"):
        direction = "bottom_up"

    subs = {
        str(s["id"]): s
        for s in (graph.get("submodels") or [])
        if isinstance(s, dict) and s.get("id")
    }
    order = state.get("submodels_order") or []
    grouped = state.get("grouped") or {}

    stages: list[dict[str, Any]] = []
    for sid in order:
        sub = subs.get(sid, {})
        name = str(sub.get("name") or sid)
        upper, lower, verify = _split(grouped.get(sid) or [])
        demo = (lower + upper) if direction == "bottom_up" else (upper + lower)
        contrast = [m for m in lower if m.get("type") == "contrast"]
        variant_mats = contrast or lower
        stages.extend(
            [
                _stage(
                    sid,
                    name,
                    "orient",
                    f"定向 · {name}",
                    orient_instruction(sub, direction),
                    [],
                ),
                _stage(
                    sid,
                    name,
                    "demonstrate",
                    f"示范 · {name}",
                    "对照材料逐条看，关注「这个例子在证明什么」，不要抄写句子。",
                    demo,
                ),
                _stage(
                    sid,
                    name,
                    "practice",
                    f"练习 · {name}",
                    practice_instruction(),
                    verify,
                ),
                _stage(
                    sid,
                    name,
                    "variant",
                    f"变式 · {name}",
                    variant_instruction(),
                    variant_mats,
                ),
                _stage(
                    sid,
                    name,
                    "feedback",
                    f"反馈 · {name}",
                    feedback_instruction(sub),
                    upper,
                ),
            ]
        )
    return {"stages": stages, "total_steps": len(stages)}


def step_node(state: CoachState) -> dict[str, Any]:
    """节点三：按游标取当前阶段；游标越界即状态机完成。"""
    stages = state.get("stages") or []
    cursor = int(state.get("cursor") or 0)
    if cursor >= len(stages):
        return {"current_stage": None, "finished": True}
    return {"current_stage": stages[cursor], "finished": False}


def advance_node(state: CoachState) -> dict[str, Any]:
    """节点四：游标 +1（条件路由回到 step 取下一阶段）。"""
    return {"cursor": int(state.get("cursor") or 0) + 1}


def route_after_step(state: CoachState) -> str:
    """条件边：还没走完 → advance 继续；走完 → done。"""
    return "done" if state.get("finished") else "advance"
```


#### `backend/agents/coach/prompts.py`

> 类型 `py` ｜ 大小 2.1KB ｜ 行数 48

```python
# backend/agents/coach/prompts.py
# Coach（学习执行）的阶段定义与引导文案（纯模板，不调用 LLM）。
# 《学习观》第 34 章「继承模型」：正确使用学习材料在脑中重建知识；
# 下上维度决定编排顺序——bottom_up 例规编排（先看例子再归纳规则），top_down 规例编排（先看规则再配例子）。

# 五阶段固定顺序：定向 → 示范 → 练习 → 变式 → 反馈
PHASES: tuple[tuple[str, str], ...] = (
    ("orient", "定向"),
    ("demonstrate", "示范"),
    ("practice", "练习"),
    ("variant", "变式"),
    ("feedback", "反馈"),
)
PHASE_LABELS = dict(PHASES)

# 材料类型分层：「规」类（上层/因素/关系/性质）与「例」类（下料/正例/负例/对比例组）
UPPER_TYPES = frozenset({"upper", "factor", "relation", "property"})
LOWER_TYPES = frozenset({"lower", "positive", "negative", "contrast"})
VERIFY_TYPES = frozenset({"verify"})


def orient_instruction(submodel: dict, direction: str) -> str:
    """定向阶段提示：bottom_up 先看例子，top_down 先看规则。"""
    name = submodel.get("name") or submodel.get("id")
    if direction == "top_down":
        return (
            f"先看「{name}」的上层规则 / 判据，明确要建立什么模型；"
            "再用例子去核对这条规则，避免只背结论句。"
        )
    return (
        f"先看「{name}」的具体例子，从例子里归纳规律；"
        "这一步只感知现象，不急着背规则，注意每个例子的因果。"
    )


def practice_instruction() -> str:
    return "独立做一次练习：先写出你的推测过程（依据什么判断），再对照材料核对。"


def variant_instruction() -> str:
    return "换一个情境或参数再看一次：判断是否会误用、是否只是记住了原例子的表述。"


def feedback_instruction(submodel: dict) -> str:  # noqa: ANN001
    return (
        "合上材料，用自己的话口述「输入内涵 / 输出内涵 / 映射规律」三个表述"
        "（判别模型用固定格式）；说不清的地方标记出来，回到对应阶段重看。"
    )
```


#### `backend/agents/coach/session.py`

> 类型 `py` ｜ 大小 1.4KB ｜ 行数 47

```python
# backend/agents/coach/session.py
# CoachSession：基于 run_coach 计划的分步推演器（给 SSE / 前端逐步驱动用）。

from typing import Any


class CoachSession:
    """把阶段化会话计划包装成可逐步推进的游标会话。"""

    def __init__(self, plan: dict[str, Any], cursor: int = 0):
        self.plan = plan
        self.cursor = max(0, int(cursor))

    @property
    def stages(self) -> list[dict[str, Any]]:
        return list(self.plan.get("stages") or [])

    @property
    def total_steps(self) -> int:
        return len(self.stages)

    @property
    def finished(self) -> bool:
        return self.cursor >= self.total_steps

    def current(self) -> dict[str, Any] | None:
        return None if self.finished else self.stages[self.cursor]

    def advance(self) -> dict[str, Any] | None:
        if not self.finished:
            self.cursor += 1
        return self.current()

    def progress(self) -> dict[str, int]:
        return {"step": self.cursor, "total": self.total_steps}

    def to_dict(self) -> dict[str, Any]:
        return {
            "plan": self.plan,
            "cursor": self.cursor,
            "progress": self.progress(),
            "finished": self.finished,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CoachSession":
        return cls(data.get("plan") or {}, cursor=int(data.get("cursor") or 0))
```


#### `backend/agents/coach/state.py`

> 类型 `py` ｜ 大小 1.1KB ｜ 行数 24

```python
# backend/agents/coach/state.py
# Coach（学习执行）的 LangGraph State（状态机 + 游标推进）。

from typing import Any, TypedDict


class CoachState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                      # 渐构靶图
    materials: list[dict[str, Any]]            # 学习材料集
    direction: str                             # bottom_up（例规）| top_down（规例）
    diagnosis: dict[str, Any] | None           # 可选：Diagnosis（未显式给方向时取其推荐）

    # ── 中间结果 ──
    submodels_order: list[str]                 # 依赖拓扑序
    grouped: dict[str, list[dict[str, Any]]]   # submodel_id → 该模型的材料（按模型分开）
    stages: list[dict[str, Any]]               # 全部阶段（子模型 × 五阶段）
    total_steps: int                           # 总步数
    cursor: int                                # 状态机游标
    current_stage: dict[str, Any] | None       # 游标当前阶段（走完为 None）

    # ── 输出 ──
    finished: bool                             # 状态机是否推演完毕
    status: str
```


### 目录 `backend/agents/critic`


#### `backend/agents/critic/graph.py`

> 类型 `py` ｜ 大小 2.4KB ｜ 行数 75

```python
# backend/agents/critic/graph.py
# Critic Agent 的 LangGraph 装配：score → judge，外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.critic.nodes import judge_node, score_node
from backend.agents.critic.prompts import DEFAULT_THRESHOLD
from backend.agents.critic.state import CriticState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_critic_graph():
    """装配语义评审图：
    START → score（六维打分）→ judge（阈值判定 C1–C6）→ END
    """
    builder = StateGraph(CriticState)
    builder.add_node("score", score_node)
    builder.add_node("judge", judge_node)
    builder.add_edge(START, "score")
    builder.add_edge("score", "judge")
    builder.add_edge("judge", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
CRITIC_GRAPH = build_critic_graph()


async def run_critic(
    graph: dict[str, Any],
    materials: list[dict[str, Any]],
    *,
    llm: Any = None,
    threshold: float = DEFAULT_THRESHOLD,
) -> dict[str, Any]:
    """执行六维语义评审（带三层兜底）。

    返回统一结构：
      {"scores": {...}, "issues": [C1–C6...], "passed": bool}
      极端情况下（评审服务不可用）返回 passed=False + fallback_used=True。
    """
    if not isinstance(graph, dict) or not isinstance(materials, list):
        raise InvalidInputError(
            "graph 必须是 dict、materials 必须是 list", agent_type="critic"
        )

    @with_retry(agent_type="critic")
    async def _invoke() -> dict[str, Any]:
        initial: CriticState = {
            "graph": graph,
            "materials": materials,
            "threshold": threshold,
            "scores": {},
            "comments": {},
            "missing": [],
            "issues": [],
            "passed": False,
        }
        if llm is not None:
            initial["llm"] = llm
        return await CRITIC_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") and "critic_report" in result:
        report = dict(result["critic_report"])
        report["fallback_used"] = True
        return report
    return {
        "scores": result.get("scores") or {},
        "issues": result.get("issues") or [],
        "passed": bool(result.get("passed")),
    }
```


#### `backend/agents/critic/nodes.py`

> 类型 `py` ｜ 大小 3.7KB ｜ 行数 113

```python
# backend/agents/critic/nodes.py
# Critic 图的节点：score（六维打分，固定键，缺失按 0 分）→ judge（阈值判定，出 C1–C6 Issue）

from typing import Any

from pydantic import BaseModel

from backend.agents.critic.prompts import (
    DEFAULT_THRESHOLD,
    DIMENSIONS,
    DIMENSION_KEYS,
    SYSTEM_PROMPT,
    build_critic_prompt,
)
from backend.agents.critic.state import CriticState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm


class CriticDimensionIssue(BaseModel):
    dimension: str
    message: str = ""


class CriticScoresOutput(BaseModel):
    """LLM 结构化输出：六维固定键 + 低分理由。"""

    alignment: float
    causal: float
    contrast: float
    abstraction: float
    anti_rote: float
    verify_unseen: float
    issues: list[CriticDimensionIssue] = []


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为评审分数：{type(out).__name__}", agent_type="critic"
    )


async def score_node(state: CriticState) -> dict[str, Any]:
    """节点一：调用结构化 LLM 拿到六维分数；只认固定键，bool/缺省按缺失处理。"""
    llm = state.get("llm") or get_structured_llm("critic", CriticScoresOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_critic_prompt(
                state["graph"], state.get("materials") or []
            ),
        },
    ]
    out = await llm.ainvoke(messages)
    data = _to_dict(out)

    raw_scores: dict[str, Any] = (
        data["scores"] if isinstance(data.get("scores"), dict) else data
    )
    comments: dict[str, str] = {}
    for item in data.get("issues") or []:
        if isinstance(item, dict) and item.get("dimension"):
            comments[str(item["dimension"])] = str(item.get("message", ""))

    scores: dict[str, float] = {}
    missing: list[str] = []
    for name in DIMENSION_KEYS:
        raw = raw_scores.get(name)
        # bool 是 int 的子类，必须先排除，否则 True 会被当成 1 分
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            scores[name] = 0.0
            missing.append(name)
            continue
        scores[name] = float(raw)
    return {"scores": scores, "comments": comments, "missing": missing}


def judge_node(state: CriticState) -> dict[str, Any]:
    """节点二：按阈值判定六维，低于阈值或缺失的维度产出 C1–C6 Issue。"""
    threshold = float(state.get("threshold", DEFAULT_THRESHOLD))
    scores = state.get("scores") or {}
    comments = state.get("comments") or {}
    missing = set(state.get("missing") or [])
    issues: list[dict[str, str]] = []

    for name, rule in DIMENSIONS:
        if name in missing:
            issues.append(
                {
                    "rule": rule,
                    "code": "score_missing",
                    "path": f"/scores/{name}",
                    "message": f"{name} 未给出可用分数，按 0 分计（阈 {threshold:.1f}）",
                }
            )
            continue
        score = float(scores.get(name, 0.0))
        if score < threshold:
            detail = f"：{comments[name]}" if comments.get(name) else ""
            issues.append(
                {
                    "rule": rule,
                    "code": "below_threshold",
                    "path": f"/scores/{name}",
                    "message": f"{name} 得分 {score:.1f} 低于阈值 {threshold:.1f}{detail}",
                }
            )
    return {"issues": issues, "passed": not issues}
```


#### `backend/agents/critic/prompts.py`

> 类型 `py` ｜ 大小 2.0KB ｜ 行数 49

```python
# backend/agents/critic/prompts.py
# Critic 的提示词与维度契约：六维固定键 → C1..C6，改顺序等于改契约。

import json
from typing import Any

DEFAULT_THRESHOLD = 3.0

# 维度 → 规则号固定映射；顺序即 C1..C6
DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("alignment", "C1"),       # 下上对齐
    ("causal", "C2"),          # 因果交代
    ("contrast", "C3"),        # 对比例组是否两个特定例子
    ("abstraction", "C4"),     # 抽象层级匹配
    ("anti_rote", "C5"),       # 是否诱导记言
    ("verify_unseen", "C6"),   # 验证是否测未见
)
DIMENSION_KEYS: tuple[str, ...] = tuple(name for name, _ in DIMENSIONS)

SYSTEM_PROMPT = """你是学习材料质检员。对六个维度各打 1–5 分（整数或一位小数），低于 3 分的维度必须在 issues 里说明材料哪里不满足要求。
维度含义：
- alignment 下上对齐：材料与靶图的学习路径方向一致
- causal 因果交代：材料是否交代了 cause 与 effect
- contrast 对比例组是否两个特定例子
- abstraction 抽象层级匹配：不过度抽象也不过度贴地
- anti_rote 是否诱导记言：材料是否促使死记硬背而不是判别
- verify_unseen 验证是否测未见：验证材料是否面向未见情况"""


def build_critic_prompt(
    graph: dict[str, Any], materials: list[dict[str, Any]]
) -> str:
    """用户提示：靶图摘要 + 维度清单 + 材料副本（只读，不改输入对象）。"""
    payload = {
        "knowledge_class": graph.get("knowledge_class"),
        "dimensions": list(DIMENSION_KEYS),
        "submodels": [
            {
                "id": sub.get("id"),
                "role": sub.get("role"),
                "model_type": sub.get("model_type"),
                "materials_required": sub.get("materials_required"),
            }
            for sub in graph.get("submodels") or []
            if isinstance(sub, dict)
        ],
        "materials": materials,
    }
    return json.dumps(payload, ensure_ascii=False)
```


#### `backend/agents/critic/state.py`

> 类型 `py` ｜ 大小 1.0KB ｜ 行数 21

```python
# backend/agents/critic/state.py
# Critic（六维语义评审员）的 LangGraph State。

from typing import Any, TypedDict


class CriticState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                                      # 靶图（只读）
    materials: list[dict[str, Any]]                            # 材料列表（只读）
    threshold: float                                           # 通过阈值（默认 3.0）
    llm: Any                                                   # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    scores: dict[str, float]                                   # 六维分数
    comments: dict[str, str]                                   # 各维度评语（低于阈值的理由）
    missing: list[str]                                         # 缺失/非法分数的维度

    # ── 输出 ──
    issues: list[dict[str, str]]                               # C1–C6 Issue 列表
    passed: bool
```


### 目录 `backend/agents/diagnostician`


#### `backend/agents/diagnostician/__init__.py`

> 类型 `py` ｜ 大小 0.1KB ｜ 行数 2

```python
# backend/agents/diagnostician/__init__.py
# Diagnostician（学况诊断）Agent 包：画像 + 靶图 → 第 34 章七项诊断（Diagnosis）。
```


#### `backend/agents/diagnostician/graph.py`

> 类型 `py` ｜ 大小 3.9KB ｜ 行数 100

```python
# backend/agents/diagnostician/graph.py
# Diagnostician Agent 的 LangGraph 装配：diagnose（七项诊断）→ advise（方向 + 材料提示），外层套三层兜底。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.diagnostician.nodes import advise_node, diagnose_node, prior_item
from backend.agents.diagnostician.prompts import DIAGNOSIS_DIMENSIONS
from backend.agents.diagnostician.state import DiagnosticianState
from backend.agents.intake.nodes import default_profile
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_diagnostician_graph():
    """装配学况诊断图：START → diagnose → advise → END"""
    builder = StateGraph(DiagnosticianState)
    builder.add_node("diagnose", diagnose_node)
    builder.add_node("advise", advise_node)
    builder.add_edge(START, "diagnose")
    builder.add_edge("diagnose", "advise")
    builder.add_edge("advise", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
DIAGNOSTICIAN_GRAPH = build_diagnostician_graph()


async def run_diagnostician(
    graph: dict[str, Any],
    *,
    profile: dict[str, Any] | None = None,
    verification: dict[str, Any] | None = None,
    llm: Any = None,
) -> dict[str, Any]:
    """执行学况诊断（第 34 章七项；带三层兜底）。

    返回统一结构：
      {"items": [7 项诊断], "missing_dimensions": [...], "recommended_direction": "bottom_up|top_down",
       "material_hints": [...], "summary": str, "status": "ok"|"fallback", "fallback_used": bool}
    每项 item：{dimension, name, verdict, severity(low|medium|high), evidence, suggestion, missing}
    """
    if not isinstance(graph, dict) or not graph:
        raise InvalidInputError("graph 必须是非空 dict", agent_type="diagnostician")

    # 无历史画像：按「一般新手」先验画像（零基础、偏好自下学习）
    prof = profile if isinstance(profile, dict) and profile else default_profile()

    @with_retry(agent_type="diagnostician")
    async def _invoke() -> dict[str, Any]:
        initial: DiagnosticianState = {
            "graph": graph,
            "profile": prof,
            "verification": verification,
            "items": [],
            "missing_dimensions": [],
            "llm_direction": "",
            "llm_summary": "",
            "recommended_direction": "",
            "material_hints": [],
            "summary": "",
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await DIAGNOSTICIAN_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or not result.get("items"):
        # 三层兜底：七项诊断全部回落「一般新手先验」，再走同一套 advise 规则出一致结构
        items = [prior_item(key, graph, prof) for key, _name in DIAGNOSIS_DIMENSIONS]
        advice = advise_node(
            {
                "items": items,
                "profile": prof,
                "llm_direction": "",
                "llm_summary": "三层兜底：七项诊断全部回落一般新手先验",
            }
        )
        return {
            "items": items,
            "missing_dimensions": [key for key, _name in DIAGNOSIS_DIMENSIONS],
            "recommended_direction": advice["recommended_direction"],
            "material_hints": advice["material_hints"],
            "summary": advice["summary"],
            "status": "fallback",
            "fallback_used": True,
        }

    return {
        "items": result["items"],
        "missing_dimensions": result.get("missing_dimensions") or [],
        "recommended_direction": result.get("recommended_direction") or "bottom_up",
        "material_hints": result.get("material_hints") or [],
        "summary": result.get("summary") or "",
        "status": "ok",
        "fallback_used": False,
    }
```


#### `backend/agents/diagnostician/nodes.py`

> 类型 `py` ｜ 大小 9.6KB ｜ 行数 242

```python
# backend/agents/diagnostician/nodes.py
# Diagnostician 图的节点：
#   diagnose（七项诊断：LLM 结构化输出 → 按固定七项规范化，缺项用先验补齐）
#   → advise（纯函数：学习方向建议 + 第 34 章「制定材料」针对性材料提示）

from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.diagnostician.prompts import (
    DIAGNOSIS_DIMENSIONS,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from backend.agents.diagnostician.state import DiagnosticianState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm

ALLOWED_SEVERITIES = ("low", "medium", "high")
ALLOWED_DIRECTIONS = ("bottom_up", "top_down")
_DIM_NAMES = dict(DIAGNOSIS_DIMENSIONS)


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class DiagnosisItemOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    dimension: str
    verdict: str = ""
    severity: str = "low"
    evidence: str = ""
    suggestion: str = ""


class DiagnosticianOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[DiagnosisItemOutput] = []
    recommended_direction: str = ""
    summary: str = ""


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为诊断结果：{type(out).__name__}", agent_type="diagnostician"
    )


def _dedup(items: list[str]) -> list[str]:
    out: list[str] = []
    for s in items:
        if s and s not in out:
            out.append(s)
    return out


def prior_item(
    key: str,
    graph: dict[str, Any],
    profile: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """某一维度的一般新手先验条目（LLM 漏项或三层兜底时使用）。

    第 34 章：没有知识结构（历史信息）时，以一般人在学习该知识时的普遍状态作先验。
    """
    p = profile or {}
    has_history = bool(p)
    direction = str(p.get("preferred_direction") or "bottom_up")
    transfer = p.get("transfer") if isinstance(p.get("transfer"), dict) else {}
    known = list(p.get("known") or [])
    pos = list(transfer.get("positive") or [])
    neg = list(transfer.get("negative") or [])

    if key == "learning_misconception":
        verdict = (
            "按一般学习者先验：暂未见明显记言待学迹象（待验证反馈复核）"
            if has_history
            else "无历史画像，按一般新手先验：暂未见记言待学迹象"
        )
        suggestion = "用验证材料测未见情况，避免停留在复述讲解"
    elif key == "learning_preference":
        label = (
            "自上学习（先看规则再配例子）"
            if direction == "top_down"
            else "自下学习（先看例子再归纳）"
        )
        verdict = (
            f"按学习者偏好：{label}"
            if has_history
            else f"无历史画像，按一般新手先验：{label}"
        )
        suggestion = "按偏好决定 Coach 的例规 / 规例编排顺序"
    elif key == "collapse":
        verdict = "按一般新手先验：暂未见下层丢失 / 上层丢失 / 下上错配（待验证反馈确认）"
        suggestion = "验证后若发现坍缩，按其类型补对应材料"
    elif key == "apt_explanation":
        verdict = "按一般新手先验：用待学知识最贴近的具体实例作解释"
        suggestion = "解释口径随学习者背景调整"
    elif key == "prior_knowledge":
        if known or pos or neg:
            verdict = f"既有知识 {known}；潜在正迁移 {pos}；潜在负迁移 {neg}"
        else:
            verdict = "无历史画像，按一般新手先验：假定无相关既有知识（零基础）"
        suggestion = "负迁移项配对比例组划清边界；正迁移项可复用来加速"
    elif key == "apt_split":
        subs = [
            str(s.get("id"))
            for s in (graph.get("submodels") or [])
            if isinstance(s, dict) and s.get("id")
        ]
        verdict = f"按靶图给定拆分 {subs} 分别渐构（一次只学一个子模型）"
        suggestion = "若学习者基础薄弱，可按依赖顺序拆成更小单元"
    else:  # mastery
        verdict = "尚未验证，按一般新手先验：掌握情况（泛化程度）未知"
        suggestion = "学习后必须经验证材料评估掌握情况，不能凭三个表述判断"

    return {
        "dimension": key,
        "name": _DIM_NAMES.get(key, key),
        "verdict": verdict,
        "severity": "low",
        "evidence": "一般新手先验",
        "suggestion": suggestion,
        "missing": True,
    }


async def diagnose_node(state: DiagnosticianState) -> dict[str, Any]:
    """节点一：调用结构化 LLM 做七项诊断，并按固定七项规范化（乱序重排、未知丢弃、缺项先验补齐）。"""
    llm = state.get("llm") or get_structured_llm("diagnostician", DiagnosticianOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(
                state["graph"], state.get("profile") or {}, state.get("verification")
            ),
        },
    ]
    out = await llm.ainvoke(messages)
    data = _to_dict(out)

    got: dict[str, dict[str, Any]] = {}
    raw_items = data.get("items") if isinstance(data.get("items"), list) else []
    for raw in raw_items:
        if hasattr(raw, "model_dump") and not isinstance(raw, dict):
            raw = raw.model_dump()
        if not isinstance(raw, dict):
            continue
        key = str(raw.get("dimension") or "").strip()
        if key not in _DIM_NAMES or key in got:
            continue  # 未知维度丢弃；重复维度取首个
        sev = str(raw.get("severity") or "low").strip().lower()
        if sev not in ALLOWED_SEVERITIES:
            sev = "low"
        fallback = prior_item(key, state["graph"], state.get("profile"))
        got[key] = {
            "dimension": key,
            "name": _DIM_NAMES[key],
            "verdict": str(raw.get("verdict") or "").strip() or fallback["verdict"],
            "severity": sev,
            "evidence": str(raw.get("evidence") or "").strip(),
            "suggestion": str(raw.get("suggestion") or "").strip(),
            "missing": False,
        }

    items: list[dict[str, Any]] = []
    missing: list[str] = []
    for key, _name in DIAGNOSIS_DIMENSIONS:
        if key in got:
            items.append(got[key])
        else:
            items.append(prior_item(key, state["graph"], state.get("profile")))
            missing.append(key)

    direction = str(data.get("recommended_direction") or "").strip()
    if direction not in ALLOWED_DIRECTIONS:
        direction = ""
    return {
        "items": items,
        "missing_dimensions": missing,
        "llm_direction": direction,
        "llm_summary": str(data.get("summary") or "").strip(),
    }


def advise_node(state: DiagnosticianState) -> dict[str, Any]:
    """节点二（纯函数）：依据七项诊断产出推荐学习方向 + 第 34 章「制定材料」针对性提示。"""
    items = state.get("items") or []
    profile = state.get("profile") or {}
    by_key = {i["dimension"]: i for i in items if isinstance(i, dict)}

    # 学习方向：LLM 建议 > 画像偏好 > bottom_up
    direction = state.get("llm_direction") or ""
    if direction not in ALLOWED_DIRECTIONS:
        pref = str(profile.get("preferred_direction") or "bottom_up")
        direction = "top_down" if pref == "top_down" else "bottom_up"

    def _text(key: str) -> str:
        item = by_key.get(key) or {}
        if item.get("missing"):
            # 先验补齐的条目（LLM 未给出该维度）不触发材料提示，避免「未见下层丢失」被关键词误命中
            return ""
        return " ".join(
            str(item.get(k) or "") for k in ("verdict", "evidence", "suggestion")
        )

    hints: list[str] = []
    collapse_text = _text("collapse")
    if "下层丢失" in collapse_text:
        hints.append("下层丢失 → 补充下层例子与对比例组，降低例子抽象层级")
    if "上层丢失" in collapse_text:
        hints.append(
            "上层丢失 → 提供验证材料让学习者意识到目标不是记住例子，并引导接触上层材料"
        )
    if "下上错配" in collapse_text:
        hints.append("下上错配 → 重新核对上料判据与其下层例子的对应关系")
    if "混淆" in collapse_text:
        hints.append("概念混淆 → 增加对比例组、外延对比、特征对比")

    misconception_text = _text("learning_misconception")
    if any(k in misconception_text for k in ("记言", "记忆", "复述", "背诵")):
        hints.append("记言待学 → 用验证材料测未见情况，明确目标不是记住讲解")

    prior_text = _text("prior_knowledge")
    if "负迁移" in prior_text and not any("对比例组" in h for h in hints):
        hints.append("负迁移 → 为易混旧知识配对比例组划清边界")

    if str((by_key.get("mastery") or {}).get("severity") or "") in ("medium", "high"):
        hints.append("掌握度不足 → 优先补验证材料，并在验证后回流复诊")

    return {
        "recommended_direction": direction,
        "material_hints": _dedup(hints),
        "summary": state.get("llm_summary")
        or "七项诊断完成（缺项按一般新手先验补齐）",
        "status": "ok",
    }
```


#### `backend/agents/diagnostician/prompts.py`

> 类型 `py` ｜ 大小 3.0KB ｜ 行数 52

```python
# backend/agents/diagnostician/prompts.py
# Diagnostician（学况诊断）的提示词与七项诊断维度定义（《学习观》第 34 章「评估学况」）。

import json
from typing import Any

# 第 34 章「评估学况」的七项诊断（固定顺序，LLM 缺项按一般新手先验补齐）
DIAGNOSIS_DIMENSIONS: tuple[tuple[str, str], ...] = (
    ("learning_misconception", "学习误区"),
    ("learning_preference", "学习偏好"),
    ("collapse", "坍缩误区"),
    ("apt_explanation", "适配解释"),
    ("prior_knowledge", "既有知识"),
    ("apt_split", "适配拆分"),
    ("mastery", "掌握情况"),
)

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「学况诊断」Agent（Diagnostician）。
任务：根据【渐构靶图】【学习者画像】【可选验证反馈】，按《学习观》第 34 章「评估学况」给出七项诊断。

七项诊断（items 中每项一条，dimension 必须逐字取下列英文 key）：
1. learning_misconception 学习误区：是否出现「记言待学」——混淆记忆目标（记住讲解）与学习目标（泛化未见）。
2. learning_preference 学习偏好：偏好自下学习（先例子后规则）还是自上学习（先规则后例子）。
3. collapse 坍缩误区：是否出现「下层丢失」（无例子）/「上层丢失」（只记例子不知上面的推测关系）/「下上错配」。
4. apt_explanation 适配解释：用什么概念向该学习者解释待学知识最合适。
5. prior_knowledge 既有知识：学习者的认知结构对待学知识会产生怎样的正迁移与负迁移。
6. apt_split 适配拆分：如何把待学知识拆分成对学习者更友好的子知识（结合靶图子模型）。
7. mastery 掌握情况：学习者对待学知识所建模型的泛化程度。

纪律：
- 每项都必须给 verdict（你的判断）、severity（low / medium / high，表示该问题的严重程度）、evidence（依据）、suggestion（针对性建议）；
- 没有历史画像时，按「一般新手」的普遍状态作先验推测，并在 evidence 里写明这是先验；
- 若提供了验证反馈，必须结合验证反馈重新推测「掌握情况」与坍缩维度（第 34 章：有了验证反馈后要结合反馈再次推测）；
- recommended_direction 取 bottom_up 或 top_down（依据学习者偏好与知识类别）；
- summary 用一两句话概述本次诊断结论。"""


def build_user_prompt(
    graph: dict[str, Any],
    profile: dict[str, Any] | None,
    verification: dict[str, Any] | None = None,
) -> str:
    """拼给 LLM 的诊断 user prompt（靶图 + 画像 + 可选验证反馈）。"""
    parts = [
        "【渐构靶图】\n" + json.dumps(graph, ensure_ascii=False)[:4000],
        "【学习者画像】\n" + json.dumps(profile or {}, ensure_ascii=False)[:1500],
    ]
    if verification:
        parts.append(
            "【验证反馈】\n" + json.dumps(verification, ensure_ascii=False)[:2500]
        )
    return "\n\n".join(parts)
```


#### `backend/agents/diagnostician/state.py`

> 类型 `py` ｜ 大小 1.2KB ｜ 行数 24

```python
# backend/agents/diagnostician/state.py
# Diagnostician（学况诊断器）的 LangGraph State。

from typing import Any, TypedDict


class DiagnosticianState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                        # 渐构靶图（TargetGraph）
    profile: dict[str, Any]                      # LearnerProfile（无历史时由一般新手先验填入）
    verification: dict[str, Any] | None          # 可选：验证报告（有反馈时结合反馈再推测）
    llm: Any                                     # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    items: list[dict[str, Any]]                  # 七项诊断条目（固定顺序）
    missing_dimensions: list[str]                # LLM 未给出、按先验补齐的维度 key
    llm_direction: str                           # LLM 建议的学习方向（bottom_up / top_down / ""）
    llm_summary: str

    # ── 输出 ──
    recommended_direction: str                   # bottom_up | top_down
    material_hints: list[str]                    # 给材料侧的针对性提示（第 34 章「制定材料」）
    summary: str
    status: str                                  # ok | fallback
```


### 目录 `backend/agents/examiner`


#### `backend/agents/examiner/__init__.py`

> 类型 `py` ｜ 大小 0.2KB ｜ 行数 2

```python
# backend/agents/examiner/__init__.py
# Examiner（验证）Agent 包：生成未见情境题 → 规则判分 + LLM 评分 → 泛化度分级（VerificationReport）。
```


#### `backend/agents/examiner/graph.py`

> 类型 `py` ｜ 大小 3.8KB ｜ 行数 107

```python
# backend/agents/examiner/graph.py
# Examiner Agent 的 LangGraph 装配：generate（出题）→ grade（判分）→ summarize（泛化度分级），
# 外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.examiner.nodes import generate_node, grade_node, summarize_node
from backend.agents.examiner.state import ExaminerState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_examiner_graph():
    """装配验证图：START → generate → grade → summarize → END"""
    builder = StateGraph(ExaminerState)
    builder.add_node("generate", generate_node)
    builder.add_node("grade", grade_node)
    builder.add_node("summarize", summarize_node)
    builder.add_edge(START, "generate")
    builder.add_edge("generate", "grade")
    builder.add_edge("grade", "summarize")
    builder.add_edge("summarize", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
EXAMINER_GRAPH = build_examiner_graph()


def _fallback_report() -> dict[str, Any]:
    return {
        "items": [],
        "memory_items": 0,
        "learn_items": 0,
        "passed_submodels": [],
        "failed_submodels": [],
        "failure_tags": [],
        "average_score": None,
        "generalization_level": "pending",
        "status": "fallback",
        "fallback_used": True,
    }


async def run_examiner(
    graph: dict[str, Any],
    *,
    materials: list[dict[str, Any]] | None = None,
    answers: dict[str, str] | None = None,
    llm: Any = None,
    judge_llm: Any = None,
) -> dict[str, Any]:
    """执行验证（带三层兜底）。

    - answers 为空：只出题，不判分，generalization_level="pending"；
    - answers 给出：规则判分（+ learn 题可选 LLM 评分）→ 泛化度分级。

    返回统一结构（VerificationReport）：
      {"items", "memory_items", "learn_items", "passed_submodels", "failed_submodels",
       "failure_tags", "average_score", "generalization_level", "status", "fallback_used"}
    """
    if not isinstance(graph, dict) or not graph:
        raise InvalidInputError("graph 必须是非空 dict", agent_type="examiner")
    if answers is not None and not isinstance(answers, dict):
        raise InvalidInputError("answers 必须是 dict（submodel_id → 答案）", agent_type="examiner")

    @with_retry(agent_type="examiner")
    async def _invoke() -> dict[str, Any]:
        initial: ExaminerState = {
            "graph": graph,
            "materials": materials if isinstance(materials, list) else [],
            "answers": answers,
            "items": [],
            "graded_items": [],
            "passed_submodels": [],
            "failed_submodels": [],
            "failure_tags": [],
            "average_score": None,
            "generalization_level": "",
            "memory_items": 0,
            "learn_items": 0,
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        if judge_llm is not None:
            initial["judge_llm"] = judge_llm
        return await EXAMINER_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or result.get("status") != "ok":
        return _fallback_report()

    return {
        "items": result.get("graded_items") or [],
        "memory_items": int(result.get("memory_items") or 0),
        "learn_items": int(result.get("learn_items") or 0),
        "passed_submodels": result.get("passed_submodels") or [],
        "failed_submodels": result.get("failed_submodels") or [],
        "failure_tags": result.get("failure_tags") or [],
        "average_score": result.get("average_score"),
        "generalization_level": result.get("generalization_level") or "pending",
        "status": "ok",
        "fallback_used": False,
    }
```


#### `backend/agents/examiner/nodes.py`

> 类型 `py` ｜ 大小 11.0KB ｜ 行数 297

```python
# backend/agents/examiner/nodes.py
# Examiner 图的节点：
#   generate（为每个子模型出一道未见情境题，漏项用模板题补齐）
#   → grade（规则判分 + 可选 LLM 评分）→ summarize（泛化度分级 + 失败标签）

import re
from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.examiner.prompts import (
    JUDGE_SYSTEM_PROMPT,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from backend.agents.examiner.state import ExaminerState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm
from backend.core.logger import get_logger

logger = get_logger(__name__)

PASS_THRESHOLD = 0.6
ALLOWED_KINDS = ("learn", "memory")


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class VerificationItemOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    submodel_id: str
    question: str
    expected_answer: str = ""
    reasoning: str = ""
    kind: str = "learn"


class VerificationGenerateOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[VerificationItemOutput] = []


class JudgeOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    score: float = 0.0
    feedback: str = ""


def _to_dict(out: Any, agent_type: str = "examiner") -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析：{type(out).__name__}", agent_type=agent_type
    )


# ── 规则判分（纯函数，零 Token）───────────────────────────────
def _norm(text: str) -> str:
    return "".join(
        ch.lower() for ch in (text or "") if ch.isalnum() or "\u4e00" <= ch <= "\u9fff"
    )


def _bigrams(text: str) -> set[str]:
    if len(text) >= 2:
        return {text[i : i + 2] for i in range(len(text) - 1)}
    return {text} if text else set()


def rule_grade(answer: str, expected: str) -> float:
    """规则判分：规范化后 完全一致/互相包含 → 1.0；否则按期望答案 bigram 召回率给分。"""
    a, e = _norm(answer), _norm(expected)
    if not a or not e:
        return 0.0
    if a == e or e in a or a in e:
        return 1.0
    be, ba = _bigrams(e), _bigrams(a)
    if not be:
        return 0.0
    return round(len(be & ba) / len(be), 4)


def template_item(sid: str, name: str) -> dict[str, Any]:
    """兜底模板题：LLM 漏掉某子模型时使用（仍是未见情境题）。"""
    return {
        "submodel_id": sid,
        "submodel_name": name,
        "question": (
            f"请举一个学习材料中没有出现过的新情境，说明「{name}」在这个新情境下如何表现，"
            "并写出你的推测过程。"
        ),
        "expected_answer": f"给出未见新情境，并按「{name}」的判据或映射规律完成推测。",
        "reasoning": "模板题（LLM 未覆盖该子模型）",
        "kind": "learn",
    }


def _verify_materials_by_sid(materials: Any) -> dict[str, dict[str, Any]]:
    """从已有材料中取「制定材料」阶段设计好的 verify 材料（每个子模型取第一条）。"""
    out: dict[str, dict[str, Any]] = {}
    if not isinstance(materials, list):
        return out
    for m in materials:
        if not isinstance(m, dict) or m.get("type") != "verify":
            continue
        sid = str(m.get("submodel_id") or "").strip()
        content = str(m.get("content") or "").strip()
        if sid and content and sid not in out:
            out[sid] = m
    return out


def _item_from_verify_material(sid: str, name: str, material: dict[str, Any]) -> dict[str, Any]:
    kind = str(material.get("kind") or "learn").strip().lower()
    if kind not in ALLOWED_KINDS:
        kind = "learn"
    return {
        "submodel_id": sid,
        "submodel_name": name,
        "question": str(material.get("content") or material.get("title") or "").strip(),
        "expected_answer": str(material.get("expected_answer") or "").strip(),
        "reasoning": str(material.get("reasoning") or "").strip(),
        "kind": kind,
        "source": "material_smith",
    }


async def generate_node(state: ExaminerState) -> dict[str, Any]:
    """节点一：为每个子模型出验证题。

    验证材料在「制定材料」阶段已由 MaterialSmith 的 verify 槽位针对性设计好，
    Examiner 优先直接承接这些 verify 材料（不重复出题）；只为缺失 verify 材料的
    子模型调用 LLM 补题，漏项用模板题补齐。
    """
    graph = state["graph"]
    verify_by_sid = _verify_materials_by_sid(state.get("materials") or [])
    subs = [
        s
        for s in graph.get("submodels") or []
        if isinstance(s, dict) and s.get("id")
    ]
    missing = [s for s in subs if str(s["id"]) not in verify_by_sid]

    by_sid: dict[str, dict[str, Any]] = {}
    if missing:
        llm = state.get("llm") or get_structured_llm("examiner", VerificationGenerateOutput)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_user_prompt(graph, state.get("materials") or []),
            },
        ]
        out = await llm.ainvoke(messages)
        data = _to_dict(out)

        raw_items = data.get("items") if isinstance(data.get("items"), list) else []
        for raw in raw_items:
            if hasattr(raw, "model_dump") and not isinstance(raw, dict):
                raw = raw.model_dump()
            if not isinstance(raw, dict):
                continue
            sid = str(raw.get("submodel_id") or "").strip()
            if not sid or sid in by_sid:
                continue  # 每个子模型取第一题
            kind = str(raw.get("kind") or "learn").strip().lower()
            if kind not in ALLOWED_KINDS:
                kind = "learn"
            question = str(raw.get("question") or "").strip()
            if not question:
                continue
            by_sid[sid] = {
                "submodel_id": sid,
                "question": question,
                "expected_answer": str(raw.get("expected_answer") or "").strip(),
                "reasoning": str(raw.get("reasoning") or "").strip(),
                "kind": kind,
            }

    items: list[dict[str, Any]] = []
    for sub in subs:
        sid = str(sub["id"])
        name = str(sub.get("name") or sid)
        if sid in verify_by_sid:
            items.append(_item_from_verify_material(sid, name, verify_by_sid[sid]))
        elif sid in by_sid:
            items.append({**by_sid[sid], "submodel_name": name})
        else:
            items.append(template_item(sid, name))
    return {"items": items}


async def grade_node(state: ExaminerState) -> dict[str, Any]:
    """节点二：判分——有答案时先规则判分；learn 题若提供 judge_llm 则用 LLM 评分（失败退回规则分）。"""
    answers = state.get("answers") or {}
    judge_llm = state.get("judge_llm")
    graded: list[dict[str, Any]] = []

    for item in state.get("items") or []:
        sid = str(item.get("submodel_id") or "")
        raw_ans = answers.get(sid) if isinstance(answers, dict) else None
        answer = raw_ans.strip() if isinstance(raw_ans, str) and raw_ans.strip() else None
        score: float | None = None
        feedback = ""

        if answer:
            score = rule_grade(answer, str(item.get("expected_answer") or ""))
            feedback = f"规则判分：覆盖期望答案要点 {score:.2f}"
            if judge_llm is not None and item.get("kind") == "learn":
                try:
                    out = await judge_llm.ainvoke(
                        [
                            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                            {
                                "role": "user",
                                "content": (
                                    f"题目：{item.get('question')}\n"
                                    f"参考答案要点：{item.get('expected_answer')}\n"
                                    f"学习者答案：{answer}"
                                ),
                            },
                        ]
                    )
                    data = _to_dict(out, agent_type="examiner")
                    js = data.get("score")
                    # bool 是 int 的子类，必须先排除
                    if isinstance(js, bool) or not isinstance(js, (int, float)):
                        raise ValueError("judge score invalid")
                    score = max(0.0, min(1.0, float(js)))
                    feedback = str(data.get("feedback") or feedback)
                except Exception as e:  # noqa: BLE001 - LLM 评分失败退回规则分
                    logger.warning("examiner.judge_failed", submodel_id=sid, error=str(e))
                    feedback = f"{feedback}（LLM 评分失败，保留规则分）"

        graded.append({**item, "answer": answer, "score": score, "feedback": feedback})
    return {"graded_items": graded}


def summarize_node(state: ExaminerState) -> dict[str, Any]:
    """节点三（纯函数）：汇总通过/失败子模型、均分、泛化度分级、失败标签。"""
    items = state.get("graded_items") or []
    memory_items = sum(1 for i in items if i.get("kind") == "memory")
    learn_items = sum(1 for i in items if i.get("kind") == "learn")

    scored = [i for i in items if isinstance(i.get("score"), (int, float))]
    average_score: float | None = None
    if scored:
        average_score = round(sum(float(i["score"]) for i in scored) / len(scored), 4)

    passed = sorted(
        {
            str(i["submodel_id"])
            for i in items
            if i.get("score") is not None and float(i["score"]) >= PASS_THRESHOLD
        }
    )
    failed = sorted(
        {
            str(i["submodel_id"])
            for i in items
            if i.get("score") is not None and float(i["score"]) < PASS_THRESHOLD
        }
    )

    # 泛化度分级：没有作答 → pending；只有记忆题 → none（重现 ≠ 学会，第 34 章）；
    # 其余按均分：≥0.85 high / ≥0.6 medium / ≥0.3 low / 否则 none
    if not scored:
        level = "pending"
    elif learn_items == 0:
        level = "none"
    elif average_score is not None and average_score >= 0.85:
        level = "high"
    elif average_score is not None and average_score >= 0.6:
        level = "medium"
    elif average_score is not None and average_score >= 0.3:
        level = "low"
    else:
        level = "none"

    failure_tags = [f"{sid}:failed" for sid in failed]
    if items and learn_items == 0:
        failure_tags.append("no_learn_item")

    return {
        "passed_submodels": passed,
        "failed_submodels": failed,
        "failure_tags": failure_tags,
        "average_score": average_score,
        "generalization_level": level,
        "memory_items": memory_items,
        "learn_items": learn_items,
        "status": "ok",
    }
```


#### `backend/agents/examiner/prompts.py`

> 类型 `py` ｜ 大小 3.1KB ｜ 行数 52

```python
# backend/agents/examiner/prompts.py
# Examiner（验证）的提示词：《学习观》第 34 章「验证模型」——
# 学习所验证的是泛化未见情况的能力；记忆所验证的只是重现已见情况的能力。

import json
from typing import Any

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「验证」Agent（Examiner）。
任务：根据【渐构靶图】（与【已有学习材料】），为每个子模型设计一道「学习验证」题，用来检验学习者能否泛化到未见情况。

《学习观》第 34 章「验证模型」硬性要求：
- 记忆所验证的是重现已见情况的能力；学习所验证的是泛化未见情况的能力；
- 学习的验证材料必须是学习材料之外的「未见情况」，题目不得与材料中的正例 / 负例 / 对比例 / 验证题同文复述；
- 验证必须能暴露学习者是否出现「知识坍缩」（只会背例子、或丢了上层推测关系）；
- 掌握情况要靠验证材料评估，不能靠复述三个表述。

出题纪律：
- 每个子模型出一道题，submodel_id 必须来自靶图；
- learn 题：给一个材料中没有的新情境 / 新输入，要求推测输出（判别题要求判断属什么概念与为什么；联结题要求推测方向或量级并写出推测过程）；
- 禁止出「请复述定义」「关系类型叫什么」这类记忆题；若确属只能重现已见内容的题，kind 才写 memory（应尽量避免）；
- 每道题给出 question、expected_answer（参考答案要点）、reasoning（推测过程要点）、kind（learn / memory）。
- 若【已有学习材料】里已包含 verify 类型的验证材料（制定材料阶段设计），该子模型的题已确定，无需重复出题；只为没有 verify 材料的子模型补题，并按 verify 材料里给出的要点保留 expected_answer / reasoning / kind。

items 为数组，每项 {submodel_id, question, expected_answer, reasoning, kind}。"""


def build_user_prompt(
    graph: dict[str, Any],
    materials: list[dict[str, Any]] | None = None,
) -> str:
    """拼给 LLM 的出题 user prompt（靶图 + 已有材料摘录，防止照抄原题）。"""
    parts = ["【渐构靶图】\n" + json.dumps(graph, ensure_ascii=False)[:4000]]
    cols = [
        {
            "submodel_id": m.get("submodel_id"),
            "type": m.get("type"),
            "title": m.get("title"),
            "content": str(m.get("content") or "")[:300],
        }
        for m in (materials or [])
        if isinstance(m, dict)
    ]
    if cols:
        parts.append(
            "【已有学习材料（出题不得与之重复）】\n" + json.dumps(cols, ensure_ascii=False)[:4000]
        )
    return "\n\n".join(parts)


JUDGE_SYSTEM_PROMPT = """你是学诊的验证评分员。根据题目、参考答案要点与学习者答案，给出 0 到 1 的分数与一句反馈。
评分标准：是否抓住推测方向 / 判别依据、是否给出推测过程、是否把未见情况归到正确概念或关系上（不是看字面是否一样）。
输出 score（0~1 的小数）与 feedback（一句话）。"""
```


#### `backend/agents/examiner/state.py`

> 类型 `py` ｜ 大小 1.2KB ｜ 行数 27

```python
# backend/agents/examiner/state.py
# Examiner（验证器）的 LangGraph State。

from typing import Any, TypedDict


class ExaminerState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                        # 渐构靶图
    materials: list[dict[str, Any]]              # 已有学习材料（避免出成原题）
    answers: dict[str, str] | None               # 学习者答案（submodel_id → 答案，可为空=只出题）
    llm: Any                                     # 可选：出题用结构化 LLM（测试用）
    judge_llm: Any                               # 可选：开放题 LLM 评分器（测试用）

    # ── 中间结果 ──
    items: list[dict[str, Any]]                  # 生成的验证题
    graded_items: list[dict[str, Any]]           # 判分后的题（含 answer/score/feedback）

    # ── 输出 ──
    passed_submodels: list[str]
    failed_submodels: list[str]
    failure_tags: list[str]
    average_score: float | None
    generalization_level: str                    # pending | none | low | medium | high
    memory_items: int
    learn_items: int
    status: str                                  # ok | fallback
```


### 目录 `backend/agents/intake`


#### `backend/agents/intake/__init__.py`

> 类型 `py` ｜ 大小 0.2KB ｜ 行数 2

```python
# backend/agents/intake/__init__.py
# Intake（学情采集）Agent 包：多轮对话 → LearnerProfile（已学知识 / 学习偏好 / 既有正负迁移 / 目标）。
```


#### `backend/agents/intake/graph.py`

> 类型 `py` ｜ 大小 3.6KB ｜ 行数 97

```python
# backend/agents/intake/graph.py
# Intake Agent 的 LangGraph 装配：extract（抽取）→ merge（合并画像），外层套三层兜底 with_retry。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.intake.nodes import default_profile, extract_node, merge_node
from backend.agents.intake.state import IntakeState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_intake_graph():
    """装配学情采集图：START → extract → merge → END"""
    builder = StateGraph(IntakeState)
    builder.add_node("extract", extract_node)
    builder.add_node("merge", merge_node)
    builder.add_edge(START, "extract")
    builder.add_edge("extract", "merge")
    builder.add_edge("merge", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
INTAKE_GRAPH = build_intake_graph()


def _normalize_conversation(conversation: Any) -> list[dict[str, str]]:
    """接受字符串（单条用户消息）或消息列表，统一成 [{"role","content"}]。"""
    if isinstance(conversation, str) and conversation.strip():
        return [{"role": "user", "content": conversation.strip()}]
    if isinstance(conversation, list):
        msgs: list[dict[str, str]] = []
        for m in conversation:
            if isinstance(m, dict) and str(m.get("content") or "").strip():
                msgs.append(
                    {
                        "role": str(m.get("role") or "user"),
                        "content": str(m["content"]).strip(),
                    }
                )
        if msgs:
            return msgs
    raise InvalidInputError(
        "conversation 必须是非空字符串或非空消息列表", agent_type="intake"
    )


async def run_intake(
    conversation: str | list[dict[str, str]],
    *,
    existing_profile: dict[str, Any] | None = None,
    goal_hint: str = "",
    llm: Any = None,
) -> dict[str, Any]:
    """执行学情采集（带三层兜底）。

    返回统一结构：
      {"profile": LearnerProfile, "status": "ok"(正常) | "fallback"(三层兜底), "fallback_used": bool}
    LearnerProfile 字段：goal / known / preferred_direction / transfer{positive,negative} / notes / source
    """
    messages = _normalize_conversation(conversation)

    @with_retry(agent_type="intake")
    async def _invoke() -> dict[str, Any]:
        initial: IntakeState = {
            "conversation": messages,
            "existing_profile": existing_profile,
            "goal_hint": goal_hint,
            "extracted": None,
            "profile": None,
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await INTAKE_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or not result.get("profile"):
        # 三层兜底触发：回落「一般新手」先验画像，保留既有画像中已有的历史事实
        profile = default_profile(goal_hint or messages[-1]["content"])
        if existing_profile:
            profile["goal"] = existing_profile.get("goal") or profile["goal"]
            profile["known"] = list(existing_profile.get("known") or [])
            profile["preferred_direction"] = (
                existing_profile.get("preferred_direction") or "bottom_up"
            )
            profile["transfer"] = dict(
                existing_profile.get("transfer") or {"positive": [], "negative": []}
            )
        return {"profile": profile, "status": "fallback", "fallback_used": True}
    return {
        "profile": result["profile"],
        "status": "ok",
        "fallback_used": False,
    }
```


#### `backend/agents/intake/nodes.py`

> 类型 `py` ｜ 大小 4.5KB ｜ 行数 131

```python
# backend/agents/intake/nodes.py
# Intake 图的节点：extract（LLM 结构化抽取）→ merge（合并既有画像 + 一般新手先验）。

from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.intake.prompts import SYSTEM_PROMPT, build_user_prompt
from backend.agents.intake.state import IntakeState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm

ALLOWED_DIRECTIONS = ("bottom_up", "top_down", "mixed")


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class IntakeOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    goal: str = ""
    known: list[str] = []
    preferred_direction: str = "bottom_up"
    positive_transfer: list[str] = []
    negative_transfer: list[str] = []
    notes: str = ""


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为学习画像：{type(out).__name__}", agent_type="intake"
    )


def _clean_list(value: Any) -> list[str]:
    """规整字符串数组：去空白、去空串、保序去重。"""
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        s = str(item).strip() if item is not None else ""
        if s and s not in out:
            out.append(s)
    return out


def _dedup(items: list[str]) -> list[str]:
    out: list[str] = []
    for s in items:
        if s not in out:
            out.append(s)
    return out


def default_profile(goal: str = "") -> dict[str, Any]:
    """无任何历史信息时的一般新手先验画像。

    第 34 章：连学习者的知识结构（历史信息）也没有，就只能把一般人学习该知识时的
    普遍状态作为先验信息来实施推测。
    """
    return {
        "goal": goal,
        "known": [],
        "preferred_direction": "bottom_up",
        "transfer": {"positive": [], "negative": []},
        "notes": "无历史画像，采用一般新手先验（零基础、偏好自下学习）",
        "source": "default_prior",
    }


async def extract_node(state: IntakeState) -> dict[str, Any]:
    """节点一：调用结构化 LLM 从对话中抽取画像原始字段（失败由外层三层兜底接管）。"""
    llm = state.get("llm") or get_structured_llm("intake", IntakeOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(
                state.get("conversation") or [], state.get("goal_hint") or ""
            ),
        },
    ]
    out = await llm.ainvoke(messages)
    return {"extracted": _to_dict(out)}


def merge_node(state: IntakeState) -> dict[str, Any]:
    """节点二：把抽取结果与既有画像合并；方向非法回退 bottom_up，缺省字段用先验补齐。

    合并规则：
      - goal：抽取的新目标 > 既有目标 > goal_hint
      - known / transfer：既有 + 抽取 合并保序去重（不丢旧历史）
      - preferred_direction：抽取 > 既有 > bottom_up；非枚举值回退 bottom_up
    """
    extracted = state.get("extracted") or {}
    existing = state.get("existing_profile") or {}
    goal_hint = (state.get("goal_hint") or "").strip()

    existing_transfer = (
        existing.get("transfer") if isinstance(existing.get("transfer"), dict) else {}
    )
    direction = str(
        extracted.get("preferred_direction")
        or existing.get("preferred_direction")
        or "bottom_up"
    )
    if direction not in ALLOWED_DIRECTIONS:
        direction = "bottom_up"

    goal = str(extracted.get("goal") or existing.get("goal") or goal_hint).strip()
    profile = {
        "goal": goal,
        "known": _dedup(_clean_list(existing.get("known")) + _clean_list(extracted.get("known"))),
        "preferred_direction": direction,
        "transfer": {
            "positive": _dedup(
                _clean_list(existing_transfer.get("positive"))
                + _clean_list(extracted.get("positive_transfer"))
            ),
            "negative": _dedup(
                _clean_list(existing_transfer.get("negative"))
                + _clean_list(extracted.get("negative_transfer"))
            ),
        },
        "notes": str(extracted.get("notes") or existing.get("notes") or ""),
        "source": "conversation",
    }
    return {"profile": profile, "status": "ok"}
```


#### `backend/agents/intake/prompts.py`

> 类型 `py` ｜ 大小 1.9KB ｜ 行数 35

```python
# backend/agents/intake/prompts.py
# Intake（学情采集）的提示词：从对话中抽取 LearnerProfile（第 34 章「评估学况」的历史信息输入）。

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「学情采集」助手（Intake）。
任务：从学习者对话中抽取其学习画像（LearnerProfile），供后续「学况诊断」使用。
第 34 章要求评估学况必须依据「学习者的知识结构（历史信息）」，你采集的就是这些历史信息。

需要抽取的字段：
- goal：学习者当前想学的待学知识（一句话，尽量具体；对话没提到就空字符串）
- known：已学过的相关知识（数组，可为空）
- preferred_direction：学习偏好方向，三选一：
    bottom_up = 偏好自下学习（先看例子再归纳规律）
    top_down  = 偏好自上学习（先看规则再配例子）
    mixed     = 两者都可
- positive_transfer：可能形成正迁移的既有知识（与待学知识同构、可复用旧模型）
- negative_transfer：可能形成负迁移的既有知识（容易相似但实则相混）
- notes：其他值得记录的画像事实（没有就空字符串）

纪律：
- 只依据对话中明确出现或合理可推断的事实，不编造学习者没说过的经历；
- 对话里没提到的字段留空（数组留空、方向用 bottom_up 默认）；
- 不要评价学习者水平，也不要在这一步给出诊断结论。"""


def build_user_prompt(conversation: list[dict[str, str]], goal_hint: str = "") -> str:
    """把对话消息拼成给 LLM 的 user prompt。"""
    lines = [
        f"{m.get('role', 'user')}：{m.get('content', '')}"
        for m in conversation
        if isinstance(m, dict)
    ]
    text = "以下是学习者与助手的对话：\n" + "\n".join(lines)
    if goal_hint and goal_hint.strip():
        text += f"\n\n学习者自述目标（参考）：{goal_hint.strip()}"
    return text
```


#### `backend/agents/intake/state.py`

> 类型 `py` ｜ 大小 0.8KB ｜ 行数 19

```python
# backend/agents/intake/state.py
# Intake（学情采集器）的 LangGraph State。

from typing import Any, TypedDict


class IntakeState(TypedDict, total=False):
    # ── 输入 ──
    conversation: list[dict[str, str]]              # 学习对话消息 [{"role","content"}]
    existing_profile: dict[str, Any] | None         # 既有画像（跨会话带回，用于合并）
    goal_hint: str                                  # 目标提示（用户自述目标）
    llm: Any                                        # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    extracted: dict[str, Any] | None                # LLM 抽取的原始字段

    # ── 输出 ──
    profile: dict[str, Any] | None                  # 合并后的 LearnerProfile
    status: str                                     # ok | fallback
```


### 目录 `backend/agents/material_smith`


#### `backend/agents/material_smith/graph.py`

> 类型 `py` ｜ 大小 2.6KB ｜ 行数 80

```python
# backend/agents/material_smith/graph.py
# MaterialSmith Agent 的 LangGraph 装配：两阶段 fan-out（verify 必须在第二阶段）+ 三层兜底。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.material_smith.nodes import (
    DEFAULT_CONCURRENCY,
    generate_explain_node,
    generate_verify_node,
    plan_node,
    validate_node,
)
from backend.agents.material_smith.state import MaterialSmithState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_material_smith_graph():
    """装配材料生成图（两阶段 fan-out）：
    START → plan → generate_explain → generate_verify → validate → END
    """
    builder = StateGraph(MaterialSmithState)
    builder.add_node("plan", plan_node)
    builder.add_node("generate_explain", generate_explain_node)
    builder.add_node("generate_verify", generate_verify_node)
    builder.add_node("validate", validate_node)

    builder.add_edge(START, "plan")
    builder.add_edge("plan", "generate_explain")
    builder.add_edge("generate_explain", "generate_verify")
    builder.add_edge("generate_verify", "validate")
    builder.add_edge("validate", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
MATERIAL_SMITH_GRAPH = build_material_smith_graph()


async def run_material_smith(
    graph: dict[str, Any],
    *,
    llm: Any = None,
    concurrency: int = DEFAULT_CONCURRENCY,
) -> dict[str, Any]:
    """执行材料生成（带三层兜底）。

    返回统一结构：
      {"materials", "issues", "degraded_count", "slot_count", "status"(ok|degraded)}
      极端情况下（重试耗尽且降级失败）为 fallback 字典：{"fallback_used": True, "materials": [], ...}
    """
    if (
        not isinstance(graph, dict)
        or not isinstance(graph.get("submodels"), list)
        or not graph["submodels"]
    ):
        raise InvalidInputError(
            "graph 必须包含非空 submodels", agent_type="material_smith"
        )

    @with_retry(agent_type="material_smith")
    async def _invoke() -> dict[str, Any]:
        initial: MaterialSmithState = {
            "graph": graph,
            "concurrency": concurrency,
            "slots": [],
            "materials": [],
            "issues": [],
            "degraded_count": 0,
            "slot_count": 0,
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await MATERIAL_SMITH_GRAPH.ainvoke(initial)

    result = await _invoke()
    return dict(result)
```


#### `backend/agents/material_smith/nodes.py`

> 类型 `py` ｜ 大小 11.5KB ｜ 行数 310

```python
# backend/agents/material_smith/nodes.py
# MaterialSmith 图的节点：
#   plan（槽位规划）→ generate_explain（非 verify 并行生成）→ generate_verify（verify 第二阶段）
#   → validate（M1–M8 整组校验）
# 单槽位生成内部：重写 ≤2 次，仍不合法落模板兜底（source=template）。

import asyncio
from typing import Any

from pydantic import BaseModel

from backend.agents.material_smith.prompts import (
    SYSTEM_PROMPT,
    build_material_prompt,
)
from backend.agents.material_smith.state import MaterialSmithState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm
from backend.rules.material_rules import (
    RELATION_KEYWORDS,
    validate_material,
    validate_materials,
)

VERIFY = "verify"
MIN_COUNT = {"positive": 3, "negative": 2}
DEFAULT_MIN_COUNT = 1
DEFAULT_CONCURRENCY = 6
MAX_REWRITES = 2


class MaterialOutput(BaseModel):
    """LLM 结构化输出：只描述材料内容，元数据由代码补齐。

    verify 验证材料在「制定材料」阶段就要有针对性地设计，除 question 正文外
    还需给出 expected_answer（参考答案要点）、reasoning（推测过程要点）、
    kind（learn / memory，默认 learn；禁止只能复述定义的记忆题）。
    """

    title: str
    content: str
    align: dict[str, Any] = {}
    causal: dict[str, str] | None = None
    variables: list[str] = []
    relation_type: str | None = None
    expected_answer: str = ""
    reasoning: str = ""
    kind: str | None = None


def min_count(material_type: str) -> int:
    return MIN_COUNT.get(material_type, DEFAULT_MIN_COUNT)


def plan_slots(graph: dict[str, Any]) -> list[dict[str, Any]]:
    """按「子模型 × materials_required × MIN_COUNT」展开必填槽位。"""
    slots: list[dict[str, Any]] = []
    for sub in graph.get("submodels") or []:
        if not isinstance(sub, dict):
            continue
        sid = sub.get("id")
        if not isinstance(sid, str) or not sid:
            continue
        required = sub.get("materials_required")
        if not isinstance(required, list):
            continue
        for mtype in required:
            if not isinstance(mtype, str):
                continue
            n = min_count(mtype)
            for idx in range(1, n + 1):
                slots.append(
                    {
                        "submodel_id": sid,
                        "type": mtype,
                        "index": idx,
                        "material_id": f"mat_{sid}_{mtype}_{idx}",
                    }
                )
    return slots


def _material_dict(
    out: Any, slot: dict[str, Any], graph: dict[str, Any]
) -> dict[str, Any]:
    """把 LLM 输出（Pydantic / dict）规整成完整 Material dict，元数据由代码强制写入。"""
    if isinstance(out, dict):
        data = out
    elif hasattr(out, "model_dump"):
        data = out.model_dump()
    else:
        raise AgentExecutionError(
            f"模型输出无法解析为材料：{type(out).__name__}", agent_type="material_smith"
        )
    kind = str(data.get("kind") or "learn").strip().lower()
    if kind not in ("learn", "memory"):
        kind = "learn"
    return {
        "material_id": slot["material_id"],
        "submodel_id": slot["submodel_id"],
        "type": slot["type"],
        "title": str(data.get("title") or f"{slot['type']} 材料"),
        "content": str(data.get("content") or ""),
        "align": data.get("align") or {},
        "causal": data.get("causal"),
        "variables": data.get("variables") or [],
        "relation_type": data.get("relation_type"),
        # 仅 verify 材料携带验证要素（与 Examiner 共用，保证验证材料在制定材料阶段就设计好）
        "expected_answer": str(data.get("expected_answer") or ""),
        "reasoning": str(data.get("reasoning") or ""),
        "kind": kind if slot["type"] == VERIFY else None,
        "source": "generated",
        "warnings": [],
    }


async def _generate_slot(
    llm: Any,
    graph: dict[str, Any],
    slot: dict[str, Any],
    existing_materials: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """单槽位生成：重写 ≤MAX_REWRITES 次，仍不合法落模板兜底。"""
    errors: list[str] = []
    for attempt in range(MAX_REWRITES + 1):
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_material_prompt(
                    graph,
                    slot,
                    issues=errors or None,
                    existing_materials=existing_materials,
                ),
            },
        ]
        out = await llm.ainvoke(messages)
        material = _material_dict(out, slot, graph)
        check = validate_material(graph, material)
        if not check:
            if attempt > 0:
                material["warnings"].append("重写后通过校验")
            return material
        errors = [f"{i.rule}:{i.code} {i.message}" for i in check]

    fallback = template_fallback(graph, slot)
    fallback["warnings"].append("连续生成不合法，已使用模板兜底")
    return fallback


async def _run_slots(
    llm: Any,
    graph: dict[str, Any],
    slots: list[dict[str, Any]],
    *,
    existing_materials: list[dict[str, Any]] | None = None,
    concurrency: int = DEFAULT_CONCURRENCY,
) -> list[dict[str, Any]]:
    """槽位并行生成（Semaphore 控制并发）。"""
    if not slots:
        return []
    sem = asyncio.Semaphore(max(1, concurrency))

    async def one(slot: dict[str, Any]) -> dict[str, Any]:
        async with sem:
            return await _generate_slot(
                llm, graph, slot, existing_materials=existing_materials
            )

    return list(await asyncio.gather(*(one(s) for s in slots)))


def template_fallback(graph: dict[str, Any], slot: dict[str, Any]) -> dict[str, Any]:
    """模板兜底：构造一条结构上满足全部 M 规则的材料，source 标记为 template。"""
    sid = slot["submodel_id"]
    mtype = slot["type"]
    sub = next(
        (
            s
            for s in graph.get("submodels") or []
            if isinstance(s, dict) and s.get("id") == sid
        ),
        None,
    ) or {}
    space = sub.get("output_space") or {}
    concept = str(space.get("concept") or sub.get("name") or sid)
    negatives = [n for n in (space.get("negative") or []) if isinstance(n, str) and n]
    first_neg = negatives[0] if negatives else f"{concept}的近似概念"
    rt = str(sub.get("relation_type") or "positive")
    keywords = RELATION_KEYWORDS.get(rt, ("正相关",))
    causal = {
        "cause": f"前提条件与因素变化（围绕 {concept}）",
        "effect": f"{concept} 呈现可判别变化",
    }
    align: dict[str, Any] = {}
    variables: list[str] = []

    if mtype == "positive":
        content = f"例：某个具体场景中，观测现象符合 {concept} 的判别条件，因此它属于 {concept}。"
    elif mtype == "negative":
        content = f"现象：{first_neg} 不是 {concept}——它的关键特征与 {concept} 的判别条件不符。"
    elif mtype == "contrast":
        contrast = [c for c in (sub.get("contrast_set") or []) if isinstance(c, str)]
        c1 = contrast[0] if contrast else first_neg
        c2 = contrast[1] if len(contrast) > 1 else f"{concept}的另一个近邻"
        align = {"lower_refs": [c1, c2]}
        content = f"对比例组：例子 A（{c1}）与例子 B（{c2}）在 {concept} 判别边界上形成对照。"
    elif mtype == "upper":
        content = f"上料：{concept} 的整体背景、用途与它在知识体系中的位置。"
    elif mtype == "lower":
        content = f"下料：{concept} 的一个具体场景示例，交代输入信号与输出结果。"
    elif mtype == "factor":
        variables = [v for v in (sub.get("mediators") or []) if isinstance(v, str)]
        shown = variables if variables else "（无显式中介变量）"
        content = f"因素材料：影响 {concept} 的相关变量包括 {shown}。"
    elif mtype == "relation":
        kw_str = "/".join(keywords)
        content = f"关系材料：{concept} 呈现 {rt} 关系（关键词：{kw_str}），输入变化会按该方向改变输出。"
    elif mtype == "property":
        content = f"性质材料：{concept} 的典型性质与边界特征。"
    elif mtype == "verify":
        content = (
            f"验证材料（泛化检验）：请在一个未见过的场景中判断某现象是否属于 {concept}，"
            "并说明判别依据。"
        )
    else:
        content = f"{mtype} 材料：围绕 {concept} 的补充说明。"

    return {
        "material_id": slot["material_id"],
        "submodel_id": sid,
        "type": mtype,
        "title": f"{mtype}·{concept}",
        "content": content,
        "align": align,
        "causal": causal,
        "variables": variables,
        "relation_type": rt if mtype == "relation" else None,
        "expected_answer": f"能在未见情境中按 {concept} 的判据完成判别并写出推测过程" if mtype == "verify" else "",
        "reasoning": "按输入内涵 / 输出内涵 / 映射规律写出具体推测过程" if mtype == "verify" else "",
        "kind": "learn" if mtype == "verify" else None,
        "source": "template",
        "warnings": [],
    }


# ── 图节点 ──────────────────────────────────────────────────────

def plan_node(state: MaterialSmithState) -> dict[str, Any]:
    slots = plan_slots(state["graph"])
    return {
        "slots": slots,
        "materials": [],
        "issues": [],
        "degraded_count": 0,
        "status": "",
    }


async def generate_explain_node(state: MaterialSmithState) -> dict[str, Any]:
    """第一阶段：非 verify 槽位并行生成（explain 材料）。"""
    llm = state.get("llm") or get_structured_llm("material_smith", MaterialOutput)
    graph = state["graph"]
    slots = [s for s in state.get("slots") or [] if s["type"] != VERIFY]
    mats = await _run_slots(
        llm,
        graph,
        slots,
        concurrency=state.get("concurrency", DEFAULT_CONCURRENCY),
    )
    return {"materials": mats}


async def generate_verify_node(state: MaterialSmithState) -> dict[str, Any]:
    """第二阶段：verify 槽位在已有材料（explain）之后生成。"""
    llm = state.get("llm") or get_structured_llm("material_smith", MaterialOutput)
    graph = state["graph"]
    slots = [s for s in state.get("slots") or [] if s["type"] == VERIFY]
    existing = list(state.get("materials") or [])
    mats = await _run_slots(
        llm,
        graph,
        slots,
        existing_materials=existing,
        concurrency=state.get("concurrency", DEFAULT_CONCURRENCY),
    )
    return {"materials": existing + mats}


def validate_node(state: MaterialSmithState) -> dict[str, Any]:
    """整组校验 M1–M8（纯函数，零 Token），统计降级槽位数。"""
    graph = state["graph"]
    materials = state.get("materials") or []
    issues = validate_materials(graph, materials)
    degraded = sum(1 for m in materials if m.get("source") == "template")
    return {
        "issues": [
            {
                "rule": i.rule,
                "code": i.code,
                "path": i.path,
                "message": i.message[:200],
            }
            for i in issues
        ],
        "degraded_count": degraded,
        "slot_count": len(state.get("slots") or []),
        "status": "ok" if not issues else "degraded",
    }
```


#### `backend/agents/material_smith/prompts.py`

> 类型 `py` ｜ 大小 2.9KB ｜ 行数 57

```python
# backend/agents/material_smith/prompts.py
# MaterialSmith 的提示词：材料硬约束（M1–M8 的结构要求）+ 用户提示构造函数。

import json
from typing import Any

SYSTEM_PROMPT = """你是学习诊断系统的学习材料生成器。按给定「槽位」（材料类型 + 所属子模型）生成一条学习材料，输出结构化对象。

硬约束（任一条不满足都会被打回重写）：
1. positive 正例：content 必须原词点出它属于子模型的 output_space.concept；必须给 causal.cause 与 causal.effect。
2. negative 负例：content 必须写成「现象 b 不是概念 A」的句式（含「不是」或「不属于」），并引用子模型 output_space.negative 中的至少一个负概念；必须给 causal.cause 与 causal.effect。
3. contrast 对比例组：align.lower_refs 必须恰好两个特定例子的引用；必须给 causal.cause 与 causal.effect。
4. lower 与 relation 材料必须给 causal.cause 与 causal.effect。
5. factor 因素材料：variables 必须是子模型 mediators 的子集。
6. relation 关系材料：relation_type 必须与子模型的 relation_type 一致；content 必须写出该关系的方向/类型关键词
   （恒定/正相关/负相关/线性/非线性/正比/反比 之一）。
7. verify 验证材料：在「制定材料」阶段就针对该子模型设计学习验证（未见情况）——
   content 为未见情境题（不要与已有材料句子重复）；必须给 expected_answer（参考答案要点）、
   reasoning（推测过程要点）、kind（learn/memory，默认 learn；禁止只能复述定义的记忆题）。
8. title 简短；content 具体可读，不要写空话。"""


def build_material_prompt(
    graph: dict[str, Any],
    slot: dict[str, Any],
    issues: list[str] | None = None,
    existing_materials: list[dict[str, Any]] | None = None,
) -> str:
    """用户提示：子模型信息 + 槽位 + 修复 Issue +（verify 阶段）已有材料摘要。"""
    sub = None
    for s in graph.get("submodels") or []:
        if isinstance(s, dict) and s.get("id") == slot.get("submodel_id"):
            sub = s
            break

    payload: dict[str, Any] = {
        "knowledge_class": graph.get("knowledge_class"),
        "submodel": sub,
        "slot": {
            "submodel_id": slot.get("submodel_id"),
            "type": slot.get("type"),
            "index": slot.get("index"),
        },
    }
    if issues:
        payload["previous_errors"] = issues[:8]
        payload["instruction"] = "上一次生成未通过校验，请按 previous_errors 修正后重新生成该材料。"
    if existing_materials:
        payload["existing_materials_summary"] = [
            {
                "type": m.get("type"),
                "title": m.get("title"),
                "content": str(m.get("content", ""))[:120],
            }
            for m in existing_materials[:8]
        ]
    return json.dumps(payload, ensure_ascii=False)
```


#### `backend/agents/material_smith/state.py`

> 类型 `py` ｜ 大小 1.1KB ｜ 行数 21

```python
# backend/agents/material_smith/state.py
# MaterialSmith（材料生成器）的 LangGraph State。

from typing import Any, TypedDict


class MaterialSmithState(TypedDict, total=False):
    # ── 输入 ──
    graph: dict[str, Any]                                        # 靶图
    concurrency: int                                             # 并行度（默认 6）
    llm: Any                                                     # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    slots: list[dict[str, Any]]                                  # 必填槽位（子模型 × 类型 × 数量）
    materials: list[dict[str, Any]]                              # 已生成材料（generated + template）

    # ── 输出 ──
    issues: list[dict[str, Any]]                                 # M1–M8 整组校验 Issue 列表
    degraded_count: int                                          # 模板兜底槽位数
    slot_count: int                                              # 必填槽位总数
    status: str                                                  # ok | degraded
```


### 目录 `backend/agents/replanner`


#### `backend/agents/replanner/__init__.py`

> 类型 `py` ｜ 大小 0.2KB ｜ 行数 2

```python
# backend/agents/replanner/__init__.py
# Replanner（复诊）Agent 包：验证报告 → 失败类型归类 → 改材料 or 重拆靶图（ReplanAction，条件回环）。
```


#### `backend/agents/replanner/graph.py`

> 类型 `py` ｜ 大小 3.8KB ｜ 行数 101

```python
# backend/agents/replanner/graph.py
# Replanner Agent 的 LangGraph 装配：classify（失败归类）→ decide（条件回环决策），外层套三层兜底。

from typing import Any

from langgraph.graph import END, START, StateGraph

from backend.agents.replanner.nodes import classify_node, decide_node, rule_classify
from backend.agents.replanner.state import ReplannerState
from backend.core.exceptions import InvalidInputError
from backend.core.retry import with_retry


def build_replanner_graph():
    """装配复诊图：START → classify → decide → END"""
    builder = StateGraph(ReplannerState)
    builder.add_node("classify", classify_node)
    builder.add_node("decide", decide_node)
    builder.add_edge(START, "classify")
    builder.add_edge("classify", "decide")
    builder.add_edge("decide", END)
    return builder.compile()


# 模块级编译一次，后续调用复用
REPLANNER_GRAPH = build_replanner_graph()


async def run_replanner(
    verification: dict[str, Any],
    *,
    diagnosis: dict[str, Any] | None = None,
    failure_history: list[str] | None = None,
    llm: Any = None,
) -> dict[str, Any]:
    """执行复诊（带三层兜底）。

    返回统一结构（ReplanAction）：
      {"action": "continue|rematerialize|rebuild_graph", "strategy": "保持|先完成验证|改材料|重拆靶图",
       "next_step": "done|examiner|material_smith|architect", "failure_items": [...],
       "dominant_failure": str, "material_hints": [...], "reason": str,
       "status": "ok|fallback", "fallback_used": bool}
    """
    if not isinstance(verification, dict) or not verification:
        raise InvalidInputError("verification 必须是非空 dict", agent_type="replanner")
    if failure_history is not None and not isinstance(failure_history, list):
        raise InvalidInputError("failure_history 必须是 list", agent_type="replanner")

    @with_retry(agent_type="replanner")
    async def _invoke() -> dict[str, Any]:
        initial: ReplannerState = {
            "verification": verification,
            "diagnosis": diagnosis,
            "failure_history": failure_history or [],
            "failure_items": [],
            "dominant_failure": "",
            "action": "",
            "strategy": "",
            "next_step": "",
            "material_hints": [],
            "reason": "",
            "status": "",
        }
        if llm is not None:
            initial["llm"] = llm
        return await REPLANNER_GRAPH.ainvoke(initial)

    result = await _invoke()
    if result.get("fallback_used") or result.get("status") == "fallback" or not result.get("action"):
        # 三层兜底：LLM 归类不可用 → 规则兜底分类（默认记言待学）后走同一 decide 规则
        items = rule_classify(verification)
        decision = decide_node(
            {
                "verification": verification,
                "failure_items": items,
                "failure_history": failure_history or [],
            }
        )
        return {
            "action": decision["action"],
            "strategy": decision["strategy"],
            "next_step": decision["next_step"],
            "failure_items": items,
            "dominant_failure": decision["dominant_failure"],
            "material_hints": decision["material_hints"],
            "reason": decision["reason"],
            "status": "fallback",
            "fallback_used": True,
        }

    return {
        "action": result.get("action") or "continue",
        "strategy": result.get("strategy") or "保持",
        "next_step": result.get("next_step") or "done",
        "failure_items": result.get("failure_items") or [],
        "dominant_failure": result.get("dominant_failure") or "",
        "material_hints": result.get("material_hints") or [],
        "reason": result.get("reason") or "",
        "status": "ok",
        "fallback_used": False,
    }
```


#### `backend/agents/replanner/nodes.py`

> 类型 `py` ｜ 大小 8.2KB ｜ 行数 217

```python
# backend/agents/replanner/nodes.py
# Replanner 图的节点：
#   classify（LLM 给失败子模型归类失败类型；无失败不调 LLM；未知类型/漏项用规则兜底）
#   → decide（纯函数条件回环：continue / rematerialize（改材料）/ rebuild_graph（重拆靶图））

from typing import Any

from pydantic import BaseModel, ConfigDict

from backend.agents.replanner.prompts import (
    FAILURE_LABELS,
    SYSTEM_PROMPT,
    build_user_prompt,
)
from backend.agents.replanner.state import ReplannerState
from backend.core.exceptions import AgentExecutionError
from backend.core.llm_factory import get_structured_llm

# 属于「靶图拆分层面」的失败类型 → 直接重拆靶图
REBUILD_TYPES = frozenset(
    {"mismatch_lower_upper", "mismatch_judge_relation", "encoding_burden"}
)

# 改材料时的针对性提示（第 34 章「制定材料」）
MATERIAL_HINTS: dict[str, str] = {
    "rote_memory": "用验证材料测未见情况，明确目标不是记住讲解；删减诱导背诵的表述",
    "lower_lost": "补充下层例子与对比例组，降低例子抽象层级",
    "upper_lost": "补上层材料（判据 / 映射规律）并用验证材料引导从例子回到上层",
    "mismatch_lower_upper": "重新核对上料判据与其下层例子的对应关系（需重拆靶图）",
    "mismatch_judge_relation": "重新核对联结模型与两端判别模型的对应关系（需重拆靶图）",
    "encoding_burden": "拆分过细导致编码繁重：合并或简化子模型，并换更直观的例子",
}


# ── 结构化输出 Schema（LLM 直接返回该结构的对象）────────────────
class FailureItemOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    submodel_id: str
    failure_type: str
    reason: str = ""


class ReplannerOutput(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[FailureItemOutput] = []


def _to_dict(out: Any) -> dict[str, Any]:
    if isinstance(out, dict):
        return out
    if hasattr(out, "model_dump"):
        return dict(out.model_dump())
    raise AgentExecutionError(
        f"模型输出无法解析为复诊结果：{type(out).__name__}", agent_type="replanner"
    )


def _failure_item(sid: str, ftype: str, reason: str) -> dict[str, Any]:
    if ftype not in FAILURE_LABELS:
        ftype = "rote_memory"
    return {
        "submodel_id": sid,
        "failure_type": ftype,
        "failure_label": FAILURE_LABELS[ftype],
        "reason": reason,
    }


def rule_classify(verification: dict[str, Any]) -> list[dict[str, Any]]:
    """规则兜底分类（LLM 不可用 / LLM 漏项时）：失败题按记言待学处理。"""
    failed = [str(s) for s in (verification.get("failed_submodels") or [])]
    items = {
        str(i.get("submodel_id")): i
        for i in verification.get("items") or []
        if isinstance(i, dict)
    }
    out: list[dict[str, Any]] = []
    for sid in failed:
        item = items.get(sid) or {}
        if item.get("kind") == "memory":
            reason = "失败题为记忆复述题：按记言待学处理"
        else:
            reason = "规则兜底：无法判断具体失败类型，默认按记言待学处理"
        out.append(_failure_item(sid, "rote_memory", reason))
    return out


async def classify_node(state: ReplannerState) -> dict[str, Any]:
    """节点一：为失败子模型归类失败类型；没有失败子模型则不调用 LLM。"""
    report = state["verification"]
    failed = [str(s) for s in (report.get("failed_submodels") or [])]
    if not failed:
        return {"failure_items": []}

    llm = state.get("llm") or get_structured_llm("replanner", ReplannerOutput)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": build_user_prompt(report, state.get("diagnosis")),
        },
    ]
    out = await llm.ainvoke(messages)
    data = _to_dict(out)

    got: dict[str, dict[str, Any]] = {}
    raw_items = data.get("items") if isinstance(data.get("items"), list) else []
    for raw in raw_items:
        if hasattr(raw, "model_dump") and not isinstance(raw, dict):
            raw = raw.model_dump()
        if not isinstance(raw, dict):
            continue
        sid = str(raw.get("submodel_id") or "").strip()
        if not sid or sid not in failed or sid in got:
            continue
        got[sid] = _failure_item(
            sid,
            str(raw.get("failure_type") or "").strip(),
            str(raw.get("reason") or "").strip(),
        )

    items: list[dict[str, Any]] = []
    for sid in failed:
        items.append(
            got.get(sid)
            or _failure_item(sid, "rote_memory", "LLM 未分类该子模型，按记言待学兜底")
        )
    return {"failure_items": items}


def decide_node(state: ReplannerState) -> dict[str, Any]:
    """节点二（纯函数）：条件回环决策。

    规则：
      1. 无失败子模型：pending → 先完成验证（next_step=examiner）；否则达标保持（next_step=done）。
      2. 主导失败类型 ∈ {下上错配, 判联错配, 编码繁重} → 重拆靶图（next_step=architect）。
      3. 同一失败类型历史连续出现（本次 + 历史 ≥2 次）→ 重拆靶图（材料反复不过说明拆错了）。
      4. 其余 → 改材料（next_step=material_smith），附针对性 material_hints。
    """
    report = state.get("verification") or {}
    items = state.get("failure_items") or []
    history = [str(h) for h in (state.get("failure_history") or [])]
    level = str(report.get("generalization_level") or "pending")
    failed = list(report.get("failed_submodels") or [])

    if not failed:
        if level == "pending":
            return {
                "action": "continue",
                "strategy": "先完成验证",
                "next_step": "examiner",
                "dominant_failure": "",
                "material_hints": [],
                "reason": "验证尚未判分（pending），需先完成验证再复诊",
            }
        return {
            "action": "continue",
            "strategy": "保持",
            "next_step": "done",
            "dominant_failure": "",
            "material_hints": [],
            "reason": f"验证通过（泛化度 {level}），保持当前材料与靶图",
        }

    counts: dict[str, int] = {}
    order: list[str] = []
    for it in items:
        t = str(it.get("failure_type") or "rote_memory")
        if t not in counts:
            counts[t] = 0
            order.append(t)
        counts[t] += 1

    # 靶图错配类一旦出现就重拆（哪怕不是多数：说明拆分本身错了）；否则取出现最多的
    rebuild_hits = [t for t in order if t in REBUILD_TYPES]
    dominant = (
        rebuild_hits[0]
        if rebuild_hits
        else (max(order, key=lambda t: counts[t]) if order else "")
    )

    # 历史连续出现次数（最近在末尾）
    streak = 0
    for h in reversed(history):
        if h == dominant:
            streak += 1
        else:
            break
    repeat_trigger = bool(dominant) and streak >= 1  # 本次 + 历史 ≥ 2 次

    hints: list[str] = []
    for t in order:
        h = MATERIAL_HINTS.get(t)
        if h and h not in hints:
            hints.append(h)

    label = FAILURE_LABELS.get(dominant, dominant)
    if rebuild_hits:
        action, strategy, next_step = "rebuild_graph", "重拆靶图", "architect"
        reason = f"主导失败类型为「{label}」，属靶图层面的错配 / 过细，需重拆靶图"
    elif repeat_trigger:
        action, strategy, next_step = "rebuild_graph", "重拆靶图", "architect"
        reason = f"同一失败类型「{label}」连续出现 ≥2 次：材料反复不过说明拆错了，触发重拆靶图"
    else:
        action, strategy, next_step = "rematerialize", "改材料", "material_smith"
        reason = f"主导失败类型为「{label}」，属材料可对治问题，改材料后重走 Coach → Examiner"

    return {
        "action": action,
        "strategy": strategy,
        "next_step": next_step,
        "dominant_failure": dominant,
        "material_hints": hints,
        "reason": reason,
    }
```


#### `backend/agents/replanner/prompts.py`

> 类型 `py` ｜ 大小 2.3KB ｜ 行数 44

```python
# backend/agents/replanner/prompts.py
# Replanner（复诊）的提示词与失败类型枚举。
# 《学习观》第 34 章：获得验证反馈后，流程回到「评估学况」重新进入循环，直至泛化能力达标。

import json
from typing import Any

# 名册规定的六种失败类型
FAILURE_TYPES: tuple[tuple[str, str], ...] = (
    ("rote_memory", "记言待学"),
    ("lower_lost", "下层丢失"),
    ("upper_lost", "上层丢失"),
    ("mismatch_lower_upper", "下上错配"),
    ("mismatch_judge_relation", "判联错配"),
    ("encoding_burden", "编码繁重"),
)
FAILURE_LABELS = dict(FAILURE_TYPES)

SYSTEM_PROMPT = """你是学诊 LearningDiagnoser 的「复诊」Agent（Replanner）。
任务：根据【验证报告】（可选【诊断】），判断每个「验证未通过的子模型」属于哪种失败类型，作为改方依据。

失败类型枚举（failure_type 必须逐字取下列英文 key）：
- rote_memory              记言待学：把学习目标当成记忆目标，只会复述讲解或背例子
- lower_lost               下层丢失：缺具体例子 / 下层材料，遇到具体现象辨认不出
- upper_lost               上层丢失：只记住例子，不知道例子要说明的上层判据 / 映射规律
- mismatch_lower_upper     下上错配：上料判据与其下层例子不对应（例子证明的不是判据说的）
- mismatch_judge_relation  判联错配：联结模型的关系类型 / 方向与两端判别模型或材料对不上
- encoding_burden          编码繁重：要记的符号 / 术语 / 步骤负担压过了理解（拆分过细或表述难记）

纪律：
- 只为验证报告 failed_submodels 里的子模型分类；
- 每个失败子模型给出 {submodel_id, failure_type, reason}，reason 一句话说明依据；
- 不要在这里提出改材料或重拆的决定（由系统规则决定）。"""


def build_user_prompt(
    verification: dict[str, Any],
    diagnosis: dict[str, Any] | None = None,
) -> str:
    """拼给 LLM 的复诊 user prompt（验证报告 + 可选诊断）。"""
    parts = ["【验证报告】\n" + json.dumps(verification, ensure_ascii=False)[:4000]]
    if diagnosis:
        parts.append("【学况诊断】\n" + json.dumps(diagnosis, ensure_ascii=False)[:2000])
    return "\n\n".join(parts)
```


#### `backend/agents/replanner/state.py`

> 类型 `py` ｜ 大小 1.3KB ｜ 行数 24

```python
# backend/agents/replanner/state.py
# Replanner（复诊器）的 LangGraph State。

from typing import Any, TypedDict


class ReplannerState(TypedDict, total=False):
    # ── 输入 ──
    verification: dict[str, Any]                # VerificationReport
    diagnosis: dict[str, Any] | None            # 可选：Diagnosis
    failure_history: list[str] | None           # 历史失败类型序列（最近在末尾，用于「连续 2 次」判定）
    llm: Any                                    # 可选注入的结构化 LLM（测试用）

    # ── 中间结果 ──
    failure_items: list[dict[str, Any]]         # [{submodel_id, failure_type, failure_label, reason}]

    # ── 输出（ReplanAction）──
    dominant_failure: str                       # 主导失败类型 key（无失败为空串）
    action: str                                 # continue | rematerialize | rebuild_graph
    strategy: str                               # 保持 | 先完成验证 | 改材料 | 重拆靶图
    next_step: str                              # done | examiner | material_smith | architect
    material_hints: list[str]                   # 改材料时的针对性提示
    reason: str
    status: str                                 # ok | fallback
```


### 目录 `backend/api`——接口层：HTTP / REST / SSE 路由与请求处理


#### `backend/api/router.py`

> 类型 `py` ｜ 大小 0.6KB ｜ 行数 13

```python
# backend/api/router.py
# 路由汇总：所有业务路由统一挂到 /api/v1 前缀下。
# 顺序：统一入口 /chat 放最前（主入口「总机」），其余 /auth、/pipeline 为分机。

from fastapi import APIRouter

from backend.api.v1 import auth, learning, pipeline, unified_chat

api_router = APIRouter()
api_router.include_router(unified_chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(pipeline.router, prefix="/pipeline", tags=["pipeline"])
api_router.include_router(learning.router, prefix="/learning", tags=["learning"])
```


### 目录 `backend/api/v1`


#### `backend/api/v1/auth.py`

> 类型 `py` ｜ 大小 4.4KB ｜ 行数 146

```python
# backend/api/v1/auth.py
# 登录认证接口：/register（注册）、/login（签发 Token）与 /me（验证鉴权）

import asyncio

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.config import get_settings
from backend.core.logger import get_logger
from backend.core.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from backend.dependencies import get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)


class LoginRequest(BaseModel):
    """登录请求体。"""

    username: str = Field(..., description="用户名或邮箱")
    password: str = Field(..., description="密码")


class RegisterRequest(BaseModel):
    """注册请求体（注册角色固定 learner）。"""

    username: str = Field(..., min_length=2, max_length=64)
    email: str = Field(..., min_length=5, max_length=128)
    password: str = Field(..., min_length=8, max_length=128)


class TokenResponse(BaseModel):
    """登录成功的响应体。"""

    access_token: str
    token_type: str = "bearer"
    expires_in: int
    role: str
    user_id: str


@router.post("/register")
async def register(
    req: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """注册新学习者账号（用户名或邮箱已存在则 409）。"""
    settings = get_settings()
    exists = await db.execute(
        text(
            "SELECT id FROM users WHERE tenant_id = :tid "
            "AND (email = :email OR username = :username) LIMIT 1"
        ),
        {
            "tid": settings.default_tenant_id,
            "email": req.email,
            "username": req.username,
        },
    )
    if exists.fetchone() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="用户名或邮箱已存在"
        )

    result = await db.execute(
        text(
            "INSERT INTO users (tenant_id, username, email, password_hash, role) "
            "VALUES (:tid, :username, :email, :password_hash, 'learner') RETURNING id"
        ),
        {
            "tid": settings.default_tenant_id,
            "username": req.username,
            "email": req.email,
            "password_hash": hash_password(req.password),
        },
    )
    row = result.fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="注册失败"
        )
    logger.info("auth.register_success", user_id=str(row.id))
    return {"user_id": str(row.id), "message": "注册成功"}


@router.post("/login", response_model=TokenResponse)
async def login(
    req: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """用户登录，返回 JWT Access Token（支持用户名或邮箱登录）。"""
    settings = get_settings()

    result = await db.execute(
        text(
            "SELECT id, password_hash, role, tenant_id, is_active "
            "FROM users WHERE username = :val OR email = :val LIMIT 1"
        ),
        {"val": req.username},
    )
    row = result.fetchone()

    if not row:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误"
        )
    if not row.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="账号已被禁用，请联系管理员"
        )

    # 密码校验是 CPU 密集型，放线程池避免阻塞事件循环
    loop = asyncio.get_running_loop()
    password_ok = await loop.run_in_executor(
        None, verify_password, req.password, row.password_hash
    )
    if not password_ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误"
        )

    token = create_access_token(
        data={"sub": str(row.id), "role": row.role, "tenant_id": row.tenant_id},
        expires_minutes=settings.jwt_access_token_expire_minutes,
    )
    logger.info("auth.login_success", user_id=str(row.id), role=row.role)

    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_access_token_expire_minutes * 60,
        role=row.role,
        user_id=str(row.id),
    )


@router.get("/me")
async def get_me(current_user: dict = Depends(get_current_user)):
    """获取当前登录用户信息（用于验证 Token 是否有效）。"""
    return current_user
```


#### `backend/api/v1/learning.py`

> 类型 `py` ｜ 大小 21.1KB ｜ 行数 554

```python
# backend/api/v1/learning.py
# 学习闭环接口（学诊 Agent 名册逐个接入）：
#   F1 Intake（学情采集）→ F2 Diagnostician（学况诊断）→ F3 Coach（学习执行）
#   → F4 Examiner（验证）→ F5 Replanner（复诊）

from typing import Any

import json
import uuid

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from backend.agents.coach.graph import run_coach
from backend.agents.coach.session import CoachSession
from backend.agents.diagnostician.graph import run_diagnostician
from backend.agents.examiner.graph import run_examiner
from backend.agents.intake.graph import run_intake
from backend.agents.replanner.graph import run_replanner
from backend.core.learning_loop import (
    STAGE_LABELS,
    current_coach_stage,
    execute_step,
    new_session_state,
)
from backend.core.logger import get_logger
from backend.db.learning_store import (
    fetch_learning_session,
    list_knowledge_structure,
    list_learning_sessions,
    record_verification_mastery,
    save_learner_formulation,
    sync_knowledge_from_graph,
    upsert_learning_session,
)
from backend.dependencies import get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)


# ── F1 Intake 学情采集 ────────────────────────────────────────
class IntakeRequest(BaseModel):
    conversation: str | list[dict[str, str]] = Field(
        ..., description="学习对话：单条消息字符串，或消息列表 [{'role','content'}]"
    )
    existing_profile: dict[str, Any] | None = Field(
        None, description="既有 LearnerProfile（跨会话合并用，可不传）"
    )
    goal_hint: str = Field("", description="学习者自述目标（可选）")


@router.post("/intake")
async def intake_endpoint(
    req: IntakeRequest,
    current_user: dict = Depends(get_current_user),
):
    """F1 Intake：从对话采集 LearnerProfile（带一般新手先验兜底）。"""
    result = await run_intake(
        req.conversation,
        existing_profile=req.existing_profile,
        goal_hint=req.goal_hint,
    )
    logger.info(
        "learning.intake",
        status=result.get("status"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}


# ── F2 Diagnostician 学况诊断 ───────────────────────────────
class DiagnoseRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图 TargetGraph")
    profile: dict[str, Any] | None = Field(
        None, description="LearnerProfile（可不传，按一般新手先验）"
    )
    verification: dict[str, Any] | None = Field(
        None, description="验证反馈（有则结合反馈再推测）"
    )


@router.post("/diagnose")
async def diagnose_endpoint(
    req: DiagnoseRequest,
    current_user: dict = Depends(get_current_user),
):
    """F2 Diagnostician：按第 34 章七项诊断给出学况诊断 + 方向建议 + 材料提示。"""
    result = await run_diagnostician(
        req.graph, profile=req.profile, verification=req.verification
    )
    logger.info(
        "learning.diagnose",
        status=result.get("status"),
        direction=result.get("recommended_direction"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}


# ── F3 Coach 学习执行 ───────────────────────────────────────
class CoachRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图 TargetGraph")
    materials: list[dict[str, Any]] = Field(
        default_factory=list, description="学习材料集（按 submodel_id 分组编排）"
    )
    direction: str | None = Field(
        None, description="bottom_up（例规）/ top_down（规例）；不传则取 diagnosis 建议或 bottom_up"
    )
    diagnosis: dict[str, Any] | None = Field(
        None, description="Diagnosis（未显式指定方向时取其 recommended_direction）"
    )


def _sse_payload(data: dict[str, Any]) -> dict[str, str]:
    return {"data": json.dumps(data, ensure_ascii=False)}


@router.post("/coach/session")
async def coach_session_endpoint(
    req: CoachRequest,
    current_user: dict = Depends(get_current_user),
):
    """F3 Coach：材料集 → 五阶段阶段化会话计划（定向→示范→练习→变式→反馈）。"""
    plan = await run_coach(
        req.graph, req.materials, direction=req.direction, diagnosis=req.diagnosis
    )
    session = CoachSession(plan)
    logger.info(
        "learning.coach_session",
        direction=plan["direction"],
        total_steps=plan["total_steps"],
        user_id=current_user.get("user_id"),
    )
    return {
        **plan,
        "session": session.to_dict(),
        "current_stage": session.current(),
    }


@router.post("/coach/session/stream")
async def coach_session_stream(
    req: CoachRequest,
    current_user: dict = Depends(get_current_user),
):
    """F3 Coach SSE：先推会话头（session），再逐阶段推 stage 事件，最后 done。"""
    plan = await run_coach(
        req.graph, req.materials, direction=req.direction, diagnosis=req.diagnosis
    )
    session = CoachSession(plan)

    async def event_generator():
        yield _sse_payload(
            {
                "type": "session",
                "direction": plan["direction"],
                "submodels_order": plan["submodels_order"],
                "total_steps": plan["total_steps"],
            }
        )
        index = 0
        while True:
            stage = session.current()
            if stage is None:
                break
            yield _sse_payload({"type": "stage", "index": index, "stage": stage})
            index += 1
            session.advance()
        yield _sse_payload({"type": "done", "total_steps": plan["total_steps"]})

    return EventSourceResponse(event_generator())


# ── F4 Examiner 验证 ─────────────────────────────────────────
class VerifyRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图 TargetGraph")
    materials: list[dict[str, Any]] | None = Field(
        None, description="已有学习材料（避免出成原题，可不传）"
    )
    answers: dict[str, str] | None = Field(
        None, description="学习者答案（submodel_id → 答案）；不传则只出题不判分"
    )


@router.post("/verify")
async def verify_endpoint(
    req: VerifyRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """F4 Examiner：生成未见情境题 + 规则判分/LLM 评分 + 泛化度分级。"""
    result = await run_examiner(
        req.graph, materials=req.materials, answers=req.answers
    )
    knowledge = str(req.graph.get("knowledge") or "").strip()
    if knowledge and result.get("items"):
        try:
            await record_verification_mastery(
                db,
                user_id=str(current_user.get("user_id") or ""),
                tenant_id=current_user.get("tenant_id") or "tenant_default",
                knowledge=knowledge,
                graph=req.graph,
                verification=result,
            )
        except Exception as e:  # noqa: BLE001 - 知识结构写入失败不阻断验证响应
            logger.warning("learning.verify_mastery_sync_failed", error=str(e))
    logger.info(
        "learning.verify",
        status=result.get("status"),
        level=result.get("generalization_level"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}


# ── F5 Replanner 复诊 ────────────────────────────────────────
class ReplanRequest(BaseModel):
    verification: dict[str, Any] = Field(..., description="VerificationReport（Examiner 产物）")
    diagnosis: dict[str, Any] | None = Field(None, description="Diagnosis（可选）")
    failure_history: list[str] | None = Field(
        None, description="历史失败类型序列（最近在末尾，用于「连续 2 次」触发重拆靶图）"
    )


@router.post("/replan")
async def replan_endpoint(
    req: ReplanRequest,
    current_user: dict = Depends(get_current_user),
):
    """F5 Replanner：失败类型归类 + 条件回环决策（改材料 or 重拆靶图）。"""
    result = await run_replanner(
        req.verification,
        diagnosis=req.diagnosis,
        failure_history=req.failure_history,
    )
    logger.info(
        "learning.replan",
        action=result.get("action"),
        next_step=result.get("next_step"),
        user_id=current_user.get("user_id"),
    )
    return {**result, "learner_id": current_user.get("user_id")}


# ── H3 知识结构库（跨会话持久层）────────────────────────────────
class FormulationRequest(BaseModel):
    knowledge: str = Field(..., min_length=1)
    submodel_id: str = Field(..., min_length=1)
    input_intro: str = Field("", description="学习者总结的输入内涵表述")
    output_intro: str = Field("", description="学习者总结的输出内涵表述")
    mapping_rule: str = Field("", description="学习者总结的映射规律表述（判别模型可写固定格式）")
    submodel_name: str | None = None
    model_type: str | None = None


class KnowledgeSyncRequest(BaseModel):
    graph: dict[str, Any] = Field(..., description="渐构靶图（含子模型）")
    knowledge: str = Field("", description="待学知识（默认取 graph.knowledge）")
    knowledge_kind: str = Field("knowledge", description="knowledge | info")
    verification: dict[str, Any] | None = Field(
        None, description="验证报告（有则同时写回 mastery）"
    )


def _group_knowledge_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = {}
    for row in rows:
        k = row["knowledge"]
        g = groups.setdefault(
            k,
            {
                "knowledge": k,
                "knowledge_kind": row.get("knowledge_kind"),
                "submodels": [],
                "source_graph": row.get("source_graph"),
                "updated_at": row.get("updated_at"),
            },
        )
        if not g.get("source_graph") and row.get("source_graph"):
            g["source_graph"] = row["source_graph"]
        g["submodels"].append(
            {
                key: row.get(key)
                for key in (
                    "submodel_id",
                    "submodel_name",
                    "model_type",
                    "mastery_level",
                    "mastery_evidence",
                    "formulations",
                    "history",
                    "updated_at",
                )
            }
        )
        if row.get("updated_at") and (not g["updated_at"] or row["updated_at"] > g["updated_at"]):
            g["updated_at"] = row["updated_at"]
    return list(groups.values())


@router.get("/knowledge-structure")
async def get_knowledge_structure(
    knowledge: str | None = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """知识结构档案：跨会话返回学习者的各知识 → 子模型 mastery / 三表述 / 历史。"""
    rows = await list_knowledge_structure(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        knowledge=knowledge,
    )
    return {
        "items": _group_knowledge_rows(rows),
        "count": len(rows),
        "learner_id": current_user.get("user_id"),
    }


@router.post("/knowledge-structure/sync")
async def sync_knowledge_structure(
    req: KnowledgeSyncRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """把靶图子模型写入知识结构库（系统初稿脚手架）；带 verification 时写回 mastery。"""
    knowledge = str(req.knowledge or req.graph.get("knowledge") or "").strip()
    if not knowledge:
        raise HTTPException(status_code=422, detail="knowledge 不能为空")
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    synced = await sync_knowledge_from_graph(
        db,
        user_id=uid,
        tenant_id=tid,
        knowledge=knowledge,
        graph=req.graph,
        knowledge_kind=req.knowledge_kind,
    )
    mastery_updated = 0
    if req.verification:
        mastery_updated = await record_verification_mastery(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=knowledge,
            graph=req.graph,
            verification=req.verification,
        )
    return {
        "knowledge": knowledge,
        "synced": synced,
        "mastery_updated": mastery_updated,
        "learner_id": current_user.get("user_id"),
    }


@router.put("/knowledge-structure/formulation")
async def put_knowledge_formulation(
    req: FormulationRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """保存学习者自己总结的靶图三表述（与系统初稿分开存放）。"""
    row = await save_learner_formulation(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        knowledge=req.knowledge,
        submodel_id=req.submodel_id,
        input_intro=req.input_intro,
        output_intro=req.output_intro,
        mapping_rule=req.mapping_rule,
        submodel_name=req.submodel_name,
        model_type=req.model_type,
    )
    if row is None:
        raise HTTPException(status_code=422, detail="knowledge 或 submodel_id 非法")
    return {"item": row, "learner_id": current_user.get("user_id")}


# ── H4 学习会话与五步循环编排（以子模型为单位 + 断点续学）──────
class SessionStartRequest(BaseModel):
    session_id: str | None = Field(None, max_length=128)
    knowledge: str = Field(..., min_length=1, max_length=300)
    graph: dict[str, Any] | None = None
    materials: list[dict[str, Any]] | None = None
    profile: dict[str, Any] | None = None
    knowledge_kind: str = Field("knowledge", description="knowledge | info")
    stage: str | None = Field(None, description="可选：手动指定起始阶段")


class SessionStepRequest(BaseModel):
    answers: dict[str, str] | None = Field(
        None, description="验证阶段提交答案（submodel_id → 答案）；不传则只出题"
    )
    advance: bool = Field(False, description="继承模型阶段：True 推进到下一阶段")
    failure_history: list[str] | None = Field(
        None, description="前端本地 store 累积的失败历史，增量并入会话状态并随请求携带"
    )


def _session_payload(session: dict[str, Any], *, resumed: bool | None = None) -> dict[str, Any]:
    stage_card = current_coach_stage(session)
    submodel_id = session.get("current_submodel_id") or (
        stage_card.get("submodel_id") if isinstance(stage_card, dict) else None
    )
    payload: dict[str, Any] = {
        "session": session,
        "current_stage": stage_card,
        "stage": session.get("stage"),
        "stage_label": STAGE_LABELS.get(str(session.get("stage") or ""), ""),
        "current_submodel_id": submodel_id,
        "round": session.get("round", 1),
    }
    if resumed is not None:
        payload["resumed"] = resumed
    return payload


@router.post("/sessions/start")
async def start_learning_session(
    req: SessionStartRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """开始或恢复学习会话；有 graph 时从评估学况开始，否则从描述知识开始。"""
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    sid = (req.session_id or f"s-{uuid.uuid4().hex[:12]}").strip()
    existing = await fetch_learning_session(db, user_id=uid, tenant_id=tid, session_id=sid)
    if existing is not None:
        return {**_session_payload(existing, resumed=True), "learner_id": current_user.get("user_id")}
    try:
        state = new_session_state(
            req.knowledge,
            graph=req.graph,
            materials=req.materials,
            profile=req.profile,
            knowledge_kind=req.knowledge_kind,
            stage=req.stage,
            session_id=sid,
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    saved = await upsert_learning_session(db, user_id=uid, tenant_id=tid, session_id=sid, state=state)
    if saved.get("graph"):
        await sync_knowledge_from_graph(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=str(saved.get("knowledge") or ""),
            graph=saved["graph"],
            knowledge_kind=str(saved.get("knowledge_kind") or "knowledge"),
        )
    logger.info("learning.session_start", session_id=sid, user_id=current_user.get("user_id"))
    return {**_session_payload(saved, resumed=False), "learner_id": current_user.get("user_id")}


@router.get("/sessions")
async def get_learning_sessions(
    limit: int = 20,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items = await list_learning_sessions(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        limit=limit,
    )
    return {"items": items, "count": len(items)}


@router.get("/sessions/{session_id}")
async def get_learning_session(
    session_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """断点续学：按 session_id 恢复会话（子模型 + Coach 阶段游标 + 轮次）。"""
    session = await fetch_learning_session(
        db,
        user_id=str(current_user.get("user_id") or ""),
        tenant_id=current_user.get("tenant_id") or "tenant_default",
        session_id=session_id,
    )
    if session is None:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    return {**_session_payload(session), "learner_id": current_user.get("user_id")}


@router.post("/sessions/{session_id}/step")
async def step_learning_session(
    session_id: str,
    req: SessionStepRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """服务端编排五步循环：每次执行当前阶段的一步并落库。

    - describe/evaluate/materials/inherit/verify/replan 顺序由 learning_loop 决定；
    - inherit 传 advance=True 推进到下一 Coach 阶段（按子模型推进）；
    - verify 不传 answers 只出题，传 answers 判分并进入 replan；
    - replan 后 rematerialize → 回到 evaluate（诊断步）；rebuild_graph → describe。
    """
    uid = str(current_user.get("user_id") or "")
    tid = current_user.get("tenant_id") or "tenant_default"
    state = await fetch_learning_session(db, user_id=uid, tenant_id=tid, session_id=session_id)
    if state is None:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    if req.failure_history:
        # 断点续学闭环：把前端本地 store 累积的 failure_history 增量并入会话状态
        merged_history = [str(x).strip() for x in (state.get("failure_history") or []) if str(x).strip()]
        for item in req.failure_history:
            val = str(item or "").strip()
            if val and val not in merged_history:
                merged_history.append(val)
        state = {**state, "failure_history": merged_history}
    out = await execute_step(state, answers=req.answers, advance=req.advance)
    new_state: dict[str, Any] = out["session"]
    event: dict[str, Any] = out["event"]
    saved = await upsert_learning_session(
        db, user_id=uid, tenant_id=tid, session_id=session_id, state=new_state
    )
    if event.get("type") == "describe" and saved.get("graph") and event.get("status") != "failed":
        await sync_knowledge_from_graph(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=str(saved.get("knowledge") or ""),
            graph=saved["graph"],
            knowledge_kind=str(saved.get("knowledge_kind") or "knowledge"),
        )
    if event.get("type") == "verify_graded" and saved.get("verification"):
        await record_verification_mastery(
            db,
            user_id=uid,
            tenant_id=tid,
            knowledge=str(saved.get("knowledge") or ""),
            graph=saved.get("graph") or {},
            verification=saved["verification"],
            round_no=int(saved.get("round") or 1),
        )
    payload = _session_payload(saved)
    payload["event"] = event
    payload["next_stage"] = saved.get("stage")
    payload["learner_id"] = current_user.get("user_id")
    return payload
```


#### `backend/api/v1/pipeline.py`

> 类型 `py` ｜ 大小 6.9KB ｜ 行数 178

```python
# backend/api/v1/pipeline.py
# 学诊全链路接口：POST /run 跑 Architect→MaterialSmith→Critic 并落库；
# POST /stream 同链路 SSE（progress → result → done，供教师/调试视图）；GET /runs 查历史。

import asyncio
import json

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from backend.core.logger import get_logger
from backend.core.orchestrator import iter_pipeline, run_pipeline
from backend.db.learning_store import sync_knowledge_from_graph
from backend.db.pipeline_store import save_pipeline_result
from backend.dependencies import AsyncSessionLocal, get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)

_PROGRESS_LABELS = {
    "architect": "正在拆解渐构靶图...",
    "material_smith": "正在生成学习材料...",
    "critic": "正在做六维语义评审...",
}


def _sse_payload(data: dict) -> dict[str, str]:
    return {"data": json.dumps(data, ensure_ascii=False, default=str)}


class PipelineRunRequest(BaseModel):
    knowledge: str = Field(..., min_length=1, max_length=200, description="待学知识点")
    knowledge_class: str = Field(
        "auto", description="auto / concept_only / relation_with_context"
    )
    max_repair: int = Field(2, ge=0, le=3)


@router.post("/run")
async def run_pipeline_endpoint(
    req: PipelineRunRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    """跑一次全链路并把结果写入 target_graphs / material_sets / pipeline_runs。"""
    result = await run_pipeline(
        req.knowledge,
        knowledge_class=req.knowledge_class,
        max_repair=req.max_repair,
    )
    ids = await save_pipeline_result(
        db,
        result,
        created_by=current_user.get("user_id"),
        tenant_id=current_user.get("tenant_id", "tenant_default"),
    )
    # H3：全链路产物顺手写入学习者知识结构库（跨会话持久层，失败不阻断主流程）
    try:
        graph = result.get("target_graph") or result.get("graph")
        if isinstance(graph, dict):
            async with db.begin_nested():
                await sync_knowledge_from_graph(
                    db,
                    user_id=str(current_user.get("user_id") or ""),
                    tenant_id=current_user.get("tenant_id") or "tenant_default",
                    knowledge=str(result.get("knowledge") or req.knowledge),
                    graph=graph,
                )
    except Exception as e:  # noqa: BLE001 - 知识结构写入失败不影响全链路返回
        logger.warning("pipeline.knowledge_sync_failed", error=str(e))
    logger.info(
        "pipeline.api_saved",
        run_id=ids["run_id"],
        fully_valid=result.get("fully_valid"),
    )
    return {**result, **ids}


@router.post("/stream")
async def stream_pipeline_endpoint(
    req: PipelineRunRequest,
    current_user: dict = Depends(get_current_user),
):
    """教师/调试视图：与 /run 同链路，但用 SSE 陆续推 progress → result → done（可取消）。"""

    async def event_generator():
        result = None
        try:
            async for kind, payload in iter_pipeline(
                req.knowledge,
                knowledge_class=req.knowledge_class,
                max_repair=req.max_repair,
            ):
                if kind == "progress":
                    yield _sse_payload(
                        {
                            "type": "progress",
                            "stage": payload,
                            "label": _PROGRESS_LABELS.get(payload, payload),
                        }
                    )
                elif kind == "result":
                    result = payload
            if result is None:
                yield _sse_payload({"type": "error", "message": "全链路异常结束，请稍后重试"})
                return
            try:
                async with AsyncSessionLocal() as s:
                    ids = await save_pipeline_result(
                        s,
                        result,
                        created_by=current_user.get("user_id"),
                        tenant_id=current_user.get("tenant_id") or "tenant_default",
                    )
                    try:
                        graph = result.get("target_graph") or result.get("graph")
                        if isinstance(graph, dict):
                            async with s.begin_nested():
                                await sync_knowledge_from_graph(
                                    s,
                                    user_id=str(current_user.get("user_id") or ""),
                                    tenant_id=current_user.get("tenant_id") or "tenant_default",
                                    knowledge=str(result.get("knowledge") or req.knowledge),
                                    graph=graph,
                                )
                    except Exception as e:  # noqa: BLE001
                        logger.warning("pipeline.stream_knowledge_sync_failed", error=str(e))
                    await s.commit()
                result = {**result, **ids}
            except Exception as e:  # noqa: BLE001 - 落库失败仍返回结果
                logger.warning("pipeline.stream_save_failed", error=str(e))
            yield _sse_payload({"type": "result", "result": result})
            yield _sse_payload({"type": "done"})
        except asyncio.CancelledError:
            # 前端取消/断开：停止后续阶段，不返回错误事件
            logger.info("pipeline.stream_cancelled", knowledge=req.knowledge)
            raise
        except Exception as e:  # noqa: BLE001
            logger.error("pipeline.stream_error", error=str(e), exc_info=True)
            yield _sse_payload({"type": "error", "message": "全链路执行异常，请稍后重试"})

    return EventSourceResponse(event_generator())


@router.get("/runs")
async def list_runs(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user),
    limit: int = 20,
):
    """查询当前租户的全链路运行历史（最新在前）。"""
    rows = (
        await db.execute(
            text(
                "SELECT id, knowledge, status, fully_valid, duration_ms, created_at "
                "FROM pipeline_runs WHERE tenant_id = :tid "
                "ORDER BY created_at DESC LIMIT :limit"
            ),
            {
                "tid": current_user.get("tenant_id", "tenant_default"),
                "limit": max(1, min(limit, 100)),
            },
        )
    ).fetchall()
    return [
        {
            "run_id": str(r.id),
            "knowledge": r.knowledge,
            "status": r.status,
            "fully_valid": r.fully_valid,
            "duration_ms": r.duration_ms,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
```


#### `backend/api/v1/unified_chat.py`

> 类型 `py` ｜ 大小 27.7KB ｜ 行数 677

````python
# backend/api/v1/unified_chat.py
# 学诊统一入口：前置拦截（零 Token 五类模板）→ LLM 意图路由 →（C2）SSE 分发
#
# SSE 事件类型（C2 使用）：
#   routing_decision  路由决策结果（label / display / confidence / reason / execution_mode）
#   pipeline_plan     full_pipeline 的三步执行计划
#   progress          阶段进度提示（拆靶图 / 生成材料 / 语义评审）
#   result            最终结果（graph / materials / critic / fully_valid / run_id）
#   guidance          引导消息（materials / review / clarify）
#   error             异常
#   done              流结束信号

import json
import re
from dataclasses import dataclass
from typing import Any

from fastapi import APIRouter, Depends, Query
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse

from backend.agents.architect.graph import run_architect
from backend.agents.chat_memory.graph import load_chat_history, record_chat_turn
from backend.core.knowledge import extract_knowledge
from backend.core.llm_factory import get_llm
from backend.core.logger import get_logger
from backend.core.memory import build_thread_id, msg_text
from backend.core.observability import turn_trace
from backend.core.orchestrator import iter_pipeline
from backend.db.chat_store import get_chat_session, list_chat_messages, save_chat_turn
from backend.db.learning_store import sync_knowledge_from_graph
from backend.db.pipeline_store import save_pipeline_result
from backend.dependencies import AsyncSessionLocal, get_current_user, get_db

router = APIRouter()
logger = get_logger(__name__)

# ── 意图 label 展示名（路由卡片用）─────────────────────────────
_LABEL_DISPLAY = {
    "full_pipeline": "学诊全链路",
    "build_graph": "拆解靶图",
    "materials": "生成材料",
    "review": "语义评审",
    "info": "信息（记忆流程）",
    "clarify": "意图澄清",
}

# ── 非直达意图的引导消息（materials / review 需要已有靶图或材料）──
_GUIDANCE = {
    "materials": {
        "message": "生成学习材料需要先有渐构靶图。请直接输入一个待学知识点走「学诊全链路」，"
        "或调用 /api/v1/pipeline/run 完成拆靶图→配材料。",
        "action_label": "前往全链路接口",
        "action_url": "/api/v1/pipeline/run",
    },
    "review": {
        "message": "语义评审需要同时提供靶图与材料。请通过全链路接口 /api/v1/pipeline/run "
        "完成「拆靶图 → 配材料 → 语义评审」。",
        "action_label": "前往全链路接口",
        "action_url": "/api/v1/pipeline/run",
    },
    "info": {
        "message": "该内容是「信息」而非「知识」。《学习观》：记忆的对象是信息，学习的对象是知识；"
        "信息适合走记忆流程（记住即可），不需要渐构靶图，也不适用「泛化到未见情况」的学习验证。"
        "如果你其实想学某个可泛化的知识，请换个说法告诉我。",
        "action_label": "",
        "action_url": "",
    },
}

# ── 前置拦截：五类社交/元场景，零 Token 模板回复 ─────────────────
_STRIP_TAIL_RE = re.compile(r"[\s!！?？。~～,.，]+$")

# 类别一：问候（精确匹配整句）
_HELLO_KEYWORDS = frozenset([
    "你好", "您好", "hi", "hello", "hey", "哈喽", "嗨",
    "在吗", "在不在", "在线吗", "有人吗",
])
# 类别二：感谢（精确匹配整句）
_THANKS_KEYWORDS = frozenset([
    "谢谢", "感谢", "多谢", "谢了", "非常感谢", "万分感谢",
    "辛苦了", "辛苦", "麻烦了", "不好意思",
    "太棒了", "太好了", "厉害", "厉害了", "牛", "牛啊", "牛逼",
    "好的好的", "明白了", "懂了", "知道了", "收到",
])
# 类别三：道别（精确匹配整句）
_BYE_KEYWORDS = frozenset([
    "再见", "拜拜", "拜", "88", "886", "bye", "goodbye", "byebye",
    "下次见", "下次再聊", "先走了", "先撤了", "溜了", "闪了",
])
# 类别四：身份询问（正则）
_IDENTITY_RE = re.compile(
    r"(你|您)(是谁|叫什么|的名字|是什么|是.*AI|是.*机器人|是.*助手)"
    r"|介绍.{0,4}(你自己|自己|一下)"
    r"|你是谁"
    r"|你叫(啥|什么名)",
    re.IGNORECASE,
)
# 类别五：功能询问（正则）
_CAPABILITY_RE = re.compile(
    r"(你|您)(能|可以|会).{0,6}(做|帮|干)"
    r"|(你|您).{0,4}(功能|用途|能力|特点)"
    r"|怎么(用|使用)(你|您|这个)?"
    r"|(使用说明|帮助菜单|help|usage)"
    r"|你能帮(我|忙)吗",
    re.IGNORECASE,
)

# ── 五类回复模板（学诊版文案）──────────────────────────────────
_REPLY_HELLO = (
    "您好！我是学诊 LearningDiagnoser 学习诊断助手。\n\n"
    "我可以帮您：\n"
    "- **拆解靶图**：输入一个待学知识点，我会拆出「输入判别 / 输出判别 / 联结」三件套靶图\n"
    "- **配齐材料**：按固定材料类型枚举配齐正负例、对比例组、因素材料与验证材料\n"
    "- **语义评审**：六维打分（对齐 / 因果 / 对比 / 抽象 / 反记言 / 测未见）判断整套材料是否可交付\n\n"
    "直接告诉我您想学的知识点，我会自动完成全链路。\n"
    "请问有什么可以帮到您？"
)
_REPLY_THANKS = (
    "不客气，很高兴能帮到您！\n\n"
    "如果还有其他想学的知识点，随时告诉我，我随时在线。"
)
_REPLY_BYE = (
    "再见！希望今天的学习对您有所帮助，期待下次与您交流。\n\n"
    "祝您学习顺利！"
)
_REPLY_IDENTITY = (
    "我是 **学诊 LearningDiagnoser**，一个基于《学习观》的多智能体学习诊断助手。\n\n"
    "我由三个角色 Agent 协同构成：\n"
    "- **Architect**：把待学知识拆成三件套渐构靶图\n"
    "- **MaterialSmith**：按固定九类材料枚举槽位配齐整套材料\n"
    "- **Critic**：六维语义评审（C1–C6）决定整套是否可交付\n\n"
    "有什么可以帮到您吗？"
)
_REPLY_CAPABILITY = (
    "我能为您提供以下功能：\n\n"
    "- **学诊全链路**（默认）：输入一个待学知识点 → 拆靶图 → 配材料 → 语义评审，一次完成\n"
    "- **只拆靶图**：说「只帮我拆靶图」→ 只跑 Architect 输出渐构靶图\n"
    "- **生成材料 / 语义评审**：需要先有靶图或材料，请走全链路接口 /api/v1/pipeline/run\n\n"
    "直接告诉我您的需求，我会自动路由到最合适的 Agent。"
)


def _pre_filter(text: str) -> str | None:
    """规则前置拦截：命中五类社交/元场景返回模板回复，否则 None（继续 LLM 路由）。

    精确匹配 = 整句相等（不是包含）：'谢谢' 命中，'谢谢你' 放行。
    """
    t = text.strip()
    t_lower = _STRIP_TAIL_RE.sub("", t.lower())

    if t_lower in _HELLO_KEYWORDS:
        return _REPLY_HELLO
    if t_lower in _THANKS_KEYWORDS:
        return _REPLY_THANKS
    if t_lower in _BYE_KEYWORDS:
        return _REPLY_BYE
    if _IDENTITY_RE.search(t):
        return _REPLY_IDENTITY
    if _CAPABILITY_RE.search(t):
        return _REPLY_CAPABILITY
    return None


# ── LLM 意图路由 ───────────────────────────────────────────────
_ROUTE_PROMPT = """判断用户需求应路由到学诊系统的哪个功能。

先判断内容属于「知识」还是「信息」（《学习观》）：学习针对知识（可建构可泛化到未见情况的模型），
记忆针对信息（需要原样记住的事实/数据/已发生的具体事件，不要求举一反三）。

可选功能：
- full_pipeline : 用户给出一个待学知识点，希望完成「拆靶图 → 配材料 → 语义评审」全链路
- build_graph   : 用户明确只要求拆出渐构靶图，不需要材料
- materials     : 用户只要求生成学习材料（需要已有靶图，统一入口不直接执行）
- review        : 用户只要求对材料做语义评审（需要已有材料，统一入口不直接执行）
- info          : 用户输入的是信息（要记忆的事实、新闻、数据、已发生的具体事件），应走记忆流程而非渐构靶图
- clarify       : 意图不明确，无法判断，需要追问

严格按以下 JSON 格式返回，不要有其他内容：
{{"label": "功能名", "reason": "一句话说明判断依据"}}

用户输入：{message}"""

# label → 执行模式
_LABEL_TO_MODE: dict[str, str] = {
    "full_pipeline": "pipeline",
    "build_graph": "single",
    "materials": "guidance",
    "review": "guidance",
    "info": "guidance",
    "clarify": "clarify",
}
_VALID_LABELS = frozenset(_LABEL_TO_MODE.keys())


@dataclass
class _RouteResult:
    """路由结果：对齐前端展示需要的字段。"""

    label: str
    execution_mode: str
    confidence: float       # 固定 0.85，仅供前端路由卡片展示
    reason: str


def _extract_json(raw: str) -> dict[str, Any]:
    """从 LLM 输出里抠 JSON 对象（兼容 ```json 围栏与前后废话）。"""
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z0-9]*\s*", "", s)
        s = re.sub(r"\s*```$", "", s)
    try:
        data = json.loads(s)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", s, re.S)
        if not m:
            return {}
        try:
            data = json.loads(m.group(0))
        except json.JSONDecodeError:
            return {}
    return data if isinstance(data, dict) else {}


def _build_route_prompt(message: str, history: dict[str, Any] | None = None) -> str:
    """拼路由 prompt：有历史会话时附摘要 + 最近对话片段，帮助理解「那它呢」类指代。"""
    base = _ROUTE_PROMPT.format(message=message)
    if not history:
        return base
    parts: list[str] = []
    summary = str(history.get("summary") or "").strip()
    if summary:
        parts.append(f"摘要：{summary}")
    recent = list(history.get("messages") or [])
    if recent:
        parts.append(
            "\n".join(
                f"{'用户' if isinstance(m, HumanMessage) else '助手'}：{msg_text(m)[:120]}"
                for m in recent[-4:]
            )
        )
    if not parts:
        return base
    return base + "\n\n【会话历史（供理解指代，不要照抄）】\n" + "\n".join(parts)


async def _llm_route(
    message: str,
    *,
    llm: Any = None,
    history: dict[str, Any] | None = None,
) -> _RouteResult:
    """LLM 跨 Agent 意图路由：异常或非法 label 一律降级 full_pipeline，不阻断 SSE 流。"""
    label = "full_pipeline"
    reason = "路由判断异常，默认转入学诊全链路"
    try:
        _llm = llm if llm is not None else get_llm("intent", temperature=0)
        resp = await _llm.ainvoke(_build_route_prompt(message, history))
        raw = getattr(resp, "content", None)
        if raw is None:
            raw = getattr(resp, "text", None)
        if raw is None:
            raw = str(resp)
        parsed = _extract_json(str(raw))
        got = str(parsed.get("label", "full_pipeline")).strip().lower()
        got_reason = str(parsed.get("reason", "LLM 路由判断"))
        if got in _VALID_LABELS:
            label = got
            reason = got_reason
        else:
            logger.warning(
                "unified_chat.route_unknown_label",
                label=got,
                fallback="full_pipeline",
            )
            reason = "路由结果不在可选功能内，默认转入学诊全链路"
    except Exception as e:  # noqa: BLE001 - 路由失败不阻断流
        logger.warning("unified_chat.route_failed", error=str(e), fallback="full_pipeline")
        label = "full_pipeline"
        reason = "路由判断异常，默认转入学诊全链路"

    logger.info("unified_chat.route_result", label=label, reason=reason)
    return _RouteResult(
        label=label,
        execution_mode=_LABEL_TO_MODE[label],
        confidence=0.85,
        reason=reason,
    )


# ── SSE 分发（C2）──────────────────────────────────────────────
class UnifiedChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128, description="会话 ID")
    message: str = Field(..., min_length=1, max_length=2000, description="用户输入")


def _sse(data: dict) -> dict:
    """把 dict 包成 sse_starlette 要的格式：{"data": "<JSON字符串>"}。"""
    return {"data": json.dumps(data, ensure_ascii=False)}


# full_pipeline 三步计划（pipeline_plan 事件用）
_PIPELINE_PLAN_STEPS = [
    {
        "step": 1,
        "agent_type": "architect",
        "label": "拆解靶图",
        "desc": "把待学知识点拆成输入判别 / 输出判别 / 联结三件套（R0–R7 规则闸校验）",
    },
    {
        "step": 2,
        "agent_type": "material_smith",
        "label": "生成材料",
        "desc": "按固定九类材料枚举槽位配齐正负例、对比例组、因素材料与验证材料（M1–M8 校验）",
    },
    {
        "step": 3,
        "agent_type": "critic",
        "label": "语义评审",
        "desc": "六维打分（C1–C6）判定整套材料是否可交付",
    },
]

# 学诊阶段 → 进度文案
_PROGRESS_LABELS = {
    "architect": "正在拆解渐构靶图...",
    "material_smith": "正在生成学习材料...",
    "critic": "正在做六维语义评审...",
}


# ── D3：多轮记忆与对话历史辅助 ──────────────────────
def _pipeline_summary(result: dict[str, Any]) -> str:
    """把全链路结果压缩成一句话，作为 chat_messages 的 assistant 内容。"""
    if result.get("status") == "failed":
        return f"学诊链路失败：{result.get('error') or '靶图拆解失败'}"
    critic = result.get("critic") or {}
    return (
        f"已完成学诊全链路「{result.get('knowledge', '')}」："
        f"靶图 {result.get('target_graph_status', '')}；"
        f"材料 {len(result.get('materials') or [])} 条"
        f"（槽位 {result.get('slot_count', 0)}，降级 {result.get('degraded_count', 0)}）；"
        f"语义评审 {'通过' if critic.get('passed') else '未通过'}；"
        f"fully_valid={bool(result.get('fully_valid'))}"
    )


def _graph_summary(result: dict[str, Any]) -> str:
    """build_graph 分支的一句话摘要。"""
    return (
        f"已拆解靶图「{result.get('knowledge', '')}」："
        f"status={result.get('status')}，"
        f"残留问题 {len(result.get('architect_issues') or [])} 条"
    )


async def _load_history(req: UnifiedChatRequest, current_user: dict) -> dict[str, Any]:
    """读会话记忆（失败退化为无历史，不阻断 SSE 流）。

    注意：SSE 流内的 DB 访问不能用 Depends(get_db) 注入的 session——
    FastAPI 的 yield 依赖在 streaming 响应开始前就已 commit/close。
    """
    try:
        return await load_chat_history(
            str(current_user.get("user_id") or ""), req.session_id
        )
    except Exception as e:  # noqa: BLE001
        logger.warning("unified_chat.load_history_failed", error=str(e))
        return {"messages": [], "summary": "", "turn_count": 0}


async def _record_turn(
    current_user: dict,
    req: UnifiedChatRequest,
    *,
    label: str,
    assistant_message: str,
) -> None:
    """记录本轮对话：① DB 持久化（独立短事务 commit）② Checkpointer 会话记忆图。"""
    user_id = str(current_user.get("user_id") or "")
    tenant_id = current_user.get("tenant_id") or "tenant_default"
    try:
        async with AsyncSessionLocal() as s:
            await save_chat_turn(
                s,
                thread_id=build_thread_id(user_id, req.session_id),
                session_id=req.session_id,
                user_message=req.message,
                assistant_message=assistant_message,
                tenant_id=tenant_id,
                user_id=user_id or None,
                label=label,
            )
            await s.commit()
    except Exception as e:  # noqa: BLE001 - 落库失败不阻断 SSE 流
        logger.warning("unified_chat.chat_turn_db_failed", error=str(e))
    try:
        await record_chat_turn(
            user_id,
            req.session_id,
            req.message,
            assistant_message,
            label=label,
            tenant_id=tenant_id,
        )
    except Exception as e:  # noqa: BLE001 - 记忆写入失败不阻断 SSE 流
        logger.warning("unified_chat.chat_turn_memory_failed", error=str(e))


async def _stream_pipeline(
    req: UnifiedChatRequest,
    current_user: dict,
    turn: dict[str, Any] | None = None,
):
    """full_pipeline 分支：先推计划，再流式跑三段链路（progress → result），落库后结束。

    turn 为外层传入的可变 dict，分支把本轮 assistant 摘要写入 turn["summary"]、
    质量信号写入 turn["fully_valid"]（供记历史与观测 score 用）。
    """
    yield _sse(
        {
            "type": "pipeline_plan",
            "title": "学诊全链路",
            "intro": "已为您规划「拆靶图 → 配材料 → 语义评审」全链路，正在执行。",
            "steps": _PIPELINE_PLAN_STEPS,
        }
    )
    result: dict[str, Any] | None = None
    knowledge = extract_knowledge(req.message)
    try:
        async for kind, payload in iter_pipeline(knowledge):
            if kind == "progress":
                yield _sse(
                    {
                        "type": "progress",
                        "stage": payload,
                        "label": _PROGRESS_LABELS.get(payload, payload),
                    }
                )
            elif kind == "result":
                result = payload
        if result is None:
            if turn is not None:
                turn["summary"] = "学诊链路异常结束，请稍后重试"
                turn["fully_valid"] = False
            yield _sse({"type": "error", "message": "学诊链路异常结束，请稍后重试"})
            return
        async with AsyncSessionLocal() as s:
            ids = await save_pipeline_result(
                s,
                result,
                created_by=current_user.get("user_id"),
                tenant_id=current_user.get("tenant_id") or "tenant_default",
            )
            # H3：全链路产物同步进知识结构库（失败不阻断流式返回）
            try:
                graph = result.get("target_graph") or result.get("graph")
                if isinstance(graph, dict):
                    async with s.begin_nested():
                        await sync_knowledge_from_graph(
                            s,
                            user_id=str(current_user.get("user_id") or ""),
                            tenant_id=current_user.get("tenant_id") or "tenant_default",
                            knowledge=str(result.get("knowledge") or knowledge),
                            graph=graph,
                        )
            except Exception as e:  # noqa: BLE001
                logger.warning("unified_chat.knowledge_sync_failed", error=str(e))
            await s.commit()
        result = {**result, **ids}
        if turn is not None:
            turn["summary"] = _pipeline_summary(result)
            turn["fully_valid"] = bool(result.get("fully_valid"))
        yield _sse({"type": "result", "result": result})
    except Exception as e:  # noqa: BLE001 - SSE 流内异常转为 error 事件
        logger.error("unified_chat.pipeline_stream_error", error=str(e), exc_info=True)
        if turn is not None:
            turn["summary"] = "学诊链路执行异常，请稍后重试"
            turn["fully_valid"] = False
        yield _sse({"type": "error", "message": "学诊链路执行异常，请稍后重试"})


async def _stream_build_graph(
    req: UnifiedChatRequest,
    turn: dict[str, Any] | None = None,
):
    """build_graph 分支：只跑 Architect（单 Agent 直达）。"""
    yield _sse(
        {
            "type": "progress",
            "stage": "architect",
            "label": _PROGRESS_LABELS["architect"],
        }
    )
    try:
        knowledge = extract_knowledge(req.message)
        arch = await run_architect(knowledge)
        payload = {
            "knowledge": knowledge,
            "mode": "build_graph",
            "status": arch.get("status"),
            "target_graph": arch.get("graph"),
            "architect_issues": arch.get("issues") or [],
        }
        if turn is not None:
            turn["summary"] = _graph_summary(payload)
        yield _sse({"type": "result", "result": payload})
    except Exception as e:  # noqa: BLE001 - SSE 流内异常转为 error 事件
        logger.error("unified_chat.build_graph_error", error=str(e), exc_info=True)
        if turn is not None:
            turn["summary"] = "靶图拆解异常，请稍后重试"
        yield _sse({"type": "error", "message": "靶图拆解异常，请稍后重试"})


@router.post("/stream")
async def unified_chat_stream(
    req: UnifiedChatRequest,
    current_user: dict = Depends(get_current_user),
):
    """统一 AI 助手流式接口（SSE，学诊版）。

    流程：规则前置拦截（零 Token）→ LLM 路由 → routing_decision 事件 → 按 label 分发：
      - full_pipeline     → pipeline_plan + progress + result（落库）
      - build_graph       → progress + result（只跑 Architect）
      - materials / review → guidance（引导到 /api/v1/pipeline/run）
      - clarify           → guidance 追问
    """

    async def event_generator():
        # 观测（E3）：每轮一条 trace；未启用 Langfuse 时是零开销 Noop
        trace = turn_trace(
            name="chat-stream",
            user_id=str(current_user.get("user_id") or "") or None,
            session_id=req.session_id,
            tags=["chat", "stream"],
            input={"message": req.message},
        )
        with trace:
            # ── Step 0：规则前置拦截（五类社交/元场景，零 Token）──
            pre_reply = _pre_filter(req.message)
            if pre_reply is not None:
                yield _sse({"type": "token", "content": pre_reply})
                await _record_turn(
                    current_user, req, label="pre_filter", assistant_message=pre_reply
                )
                trace.update(
                    output={"label": "pre_filter", "summary": pre_reply[:500]},
                    metadata={"label": "pre_filter"},
                )
                yield _sse({"type": "done"})
                return

            # ── Step 0.5：多轮记忆上下文（同 session 有历史才推 history 事件）──
            history = await _load_history(req, current_user)
            has_history = bool(history.get("messages") or history.get("summary"))
            if has_history:
                yield _sse(
                    {
                        "type": "history",
                        "turn_count": int(history.get("turn_count") or 0),
                        "summary": history.get("summary") or "",
                        "recent": [
                            {
                                "role": "user"
                                if isinstance(m, HumanMessage)
                                else "assistant",
                                "content": msg_text(m),
                            }
                            for m in (history.get("messages") or [])[-4:]
                        ],
                    }
                )

            # ── Step 1：LLM 意图路由（带多轮上下文）──
            with trace.span("routing"):
                decision = await _llm_route(
                    req.message, history=history if has_history else None
                )

            # ── Step 2：推路由决策卡片 ──
            yield _sse(
                {
                    "type": "routing_decision",
                    "label": decision.label,
                    "display": _LABEL_DISPLAY.get(decision.label, ""),
                    "confidence": round(decision.confidence, 4),
                    "reason": decision.reason,
                    "execution_mode": decision.execution_mode,
                }
            )

            # ── Step 3：按 label 分发（turn 收集本轮摘要与质量信号）──
            turn: dict[str, Any] = {"summary": "", "fully_valid": None}
            if decision.label == "full_pipeline":
                with trace.span("pipeline"):
                    async for event in _stream_pipeline(req, current_user, turn):
                        yield event
            elif decision.label == "build_graph":
                with trace.span("build_graph"):
                    async for event in _stream_build_graph(req, turn):
                        yield event
            elif decision.label in _GUIDANCE:
                guidance = _GUIDANCE[decision.label]
                turn["summary"] = guidance["message"]
                yield _sse(
                    {
                        "type": "guidance",
                        "message": guidance["message"],
                        "action_label": guidance["action_label"],
                        "action_url": guidance["action_url"],
                    }
                )
            else:  # clarify
                clarify_msg = (
                    "您的问题我还不太确定应该用哪个功能来帮您，能否描述得更具体一些？"
                    "例如：您想学哪个知识点？或者是否只想拆解靶图？"
                )
                turn["summary"] = clarify_msg
                yield _sse(
                    {
                        "type": "guidance",
                        "message": clarify_msg,
                        "action_label": "",
                        "action_url": "",
                    }
                )

            # ── Step 4：记录本轮对话（DB 历史 + Checkpointer 记忆）──
            await _record_turn(
                current_user,
                req,
                label=decision.label,
                assistant_message=turn["summary"] or f"[{decision.label}] 已处理",
            )

            # ── Step 5：观测收尾（trace 输出 + fully_valid 质量信号）──
            trace.update(
                output={
                    "label": decision.label,
                    "summary": (turn["summary"] or "")[:500],
                },
                metadata={"label": decision.label},
            )
            if turn.get("fully_valid") is not None:
                trace.score(
                    "fully_valid",
                    1.0 if turn["fully_valid"] else 0.0,
                    comment=f"label={decision.label}",
                )

            yield _sse({"type": "done"})

    return EventSourceResponse(event_generator())


@router.get("/history/{session_id}")
async def chat_history(
    session_id: str,
    limit: int = Query(50, ge=1, le=200),
    current_user: dict = Depends(get_current_user),
    db: Any = Depends(get_db),
):
    """查询某会话的对话历史：持久化消息（chat_messages）+ 会话摘要/轮数（chat_sessions）。"""
    user_id = str(current_user.get("user_id") or "")
    thread_id = build_thread_id(user_id, session_id)
    session = await get_chat_session(db, thread_id)
    messages = await list_chat_messages(db, thread_id, limit=limit)
    return {
        "session_id": session_id,
        "thread_id": thread_id,
        "turn_count": int((session or {}).get("turn_count") or 0),
        "summary": (session or {}).get("summary"),
        "last_label": (session or {}).get("last_label"),
        "messages": messages,
    }
````


### 目录 `backend/core`——核心层：主流程、编排、公共逻辑


#### `backend/core/exceptions.py`

> 类型 `py` ｜ 大小 2.1KB ｜ 行数 63

```python
# backend/core/exceptions.py
# 学诊统一异常体系：所有自定义异常继承同一基类，便于统一捕获，
# 并按「可重试 / 不可重试」分类（三层兜底机制据此决定是否重试）。


class LearningDiagnoserError(Exception):
    """所有学诊自定义异常的基类：带 agent_type（哪个 Agent）与 details（细节字典）。"""

    def __init__(
        self, message: str, agent_type: str = "", details: dict | None = None
    ):
        super().__init__(message)
        self.agent_type = agent_type
        self.details = details or {}


class LLMAPIError(LearningDiagnoserError):
    """大模型 API 调用失败（超时 / 限流 / 网络错误）。属于【可重试】异常。"""


class RetryableLlmError(LLMAPIError):
    """可重试口径内的模型错误：408/409/425/429/500/502/503/504 或连接重置。"""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        agent_type: str = "",
        details: dict | None = None,
    ):
        merged = dict(details or {})
        if status_code is not None:
            merged["status_code"] = status_code
        self.status_code = status_code
        super().__init__(message, agent_type=agent_type, details=merged)


class AgentExecutionError(LearningDiagnoserError):
    """Agent 业务逻辑执行失败。"""


class PipelineError(LearningDiagnoserError):
    """多 Agent Pipeline（流水线编排）失败。"""


class IntentRouteError(LearningDiagnoserError):
    """意图识别路由失败（没判断出该交给哪个 Agent）。"""


class RuleValidationError(LearningDiagnoserError):
    """规则闸（R0–R7 / M1–M8）校验未通过。"""


class DatabaseError(LearningDiagnoserError):
    """数据库操作失败。属于【可重试】异常（连接类问题可能自愈）。"""


class InvalidInputError(LearningDiagnoserError):
    """用户输入不合法。属于【不可重试】异常（重试也不会变合法）。"""


class AuthenticationError(LearningDiagnoserError):
    """认证失败。属于【不可重试】异常。"""
```


#### `backend/core/knowledge.py`

> 类型 `py` ｜ 大小 2.5KB ｜ 行数 64

```python
# backend/core/knowledge.py
# 知识点清洗：从用户口语（如「我想学求导法则」）中提取待学知识点本体（纯函数，无 IO）。

import re

# 请求前缀（长前缀在前，避免「我想学习」只去掉「我想学」后残留「习」）
_REQUEST_PREFIXES: tuple[str, ...] = (
    "我想学习一下", "我想了解一下", "我想学习", "我想学一下", "我想学",
    "我要学习一下", "我要学习", "我要学",
    "想学习一下", "想学习", "想学一下", "想学",
    "帮我学习一下", "帮我学习", "帮我学一下", "帮我学",
    "请帮我学习一下", "请帮我学习", "请帮我学一下", "请帮我学",
    "请教我一下", "请教我", "教我",
    "请讲解一下", "请讲解", "讲解一下", "讲解",
    "请介绍一下", "介绍一下",
    "我想知道", "想知道", "请告诉我", "告诉我",
    "请问", "关于",
    "怎么学", "如何学", "怎样学",
)

_TRAILING_PUNCT_RE = re.compile(r"[\s。！？!?~～,，.、;；:：]+$")
_QUOTE_PAIRS: tuple[tuple[str, str], ...] = (
    ("「", "」"),
    ("『", "』"),
    ("“", "”"),
    ('"', '"'),
    ("'", "'"),
    ("《", "》"),
    ("【", "】"),
)


def _strip_quotes(text: str) -> str:
    """去掉整句外层成对引号（只剥一层）。"""
    for left, right in _QUOTE_PAIRS:
        if len(text) >= 2 and text.startswith(left) and text.endswith(right):
            return text[len(left):-len(right)].strip()
    return text


def extract_knowledge(message: str) -> str:
    """从用户消息中提取知识点本体。

    规则：去首尾空白与句尾标点 → 去外层引号 → 去请求前缀（只剥一层，避免误伤
    「学习观」这类本体）→ 去前缀后的「一下」→ 再去句尾标点与引号。
    若清洗后为空（如用户只说了「我想学」），回退为原始 strip 结果，保证非空。
    """
    original = message.strip() if isinstance(message, str) else ""
    if not original:
        return ""

    text = _TRAILING_PUNCT_RE.sub("", original)
    text = _strip_quotes(text)

    for prefix in _REQUEST_PREFIXES:
        if text.startswith(prefix):
            candidate = text[len(prefix):].strip()
            if candidate.startswith("一下") and len(candidate) > 2:
                candidate = candidate[2:].strip()
            text = _strip_quotes(candidate)
            break

    text = _TRAILING_PUNCT_RE.sub("", text).strip()
    return text or original
```


#### `backend/core/learning_loop.py`

> 类型 `py` ｜ 大小 16.0KB ｜ 行数 415

```python
# backend/core/learning_loop.py
# H4：以「模型（子模型）」为单位的学习五步循环状态机（纯逻辑 + 可注入 Agent 函数）。
#
# 第 34 章五步循环：描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型；
# 第二次及更多次从「评估学况」开始（复诊后回到诊断步而非第一屏）；
# 只有涉及知识拆分（Replanner 判 rebuild_graph）才回到「描述知识」。

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from backend.core.knowledge import extract_knowledge

STAGES: tuple[str, ...] = (
    "describe",
    "evaluate",
    "materials",
    "inherit",
    "verify",
    "replan",
    "done",
)

STAGE_LABELS: dict[str, str] = {
    "describe": "描述知识",
    "evaluate": "评估学况",
    "materials": "制定材料",
    "inherit": "继承模型",
    "verify": "验证模型",
    "replan": "复诊",
    "done": "已完成",
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_session_state(
    knowledge: str,
    *,
    graph: dict[str, Any] | None = None,
    materials: list[dict[str, Any]] | None = None,
    profile: dict[str, Any] | None = None,
    diagnosis: dict[str, Any] | None = None,
    verification: dict[str, Any] | None = None,
    knowledge_kind: str = "knowledge",
    stage: str | None = None,
    failure_history: list[str] | None = None,
    session_id: str | None = None,
) -> dict[str, Any]:
    """构造一份学习会话状态（初始或断点恢复）。"""
    cleaned = extract_knowledge(knowledge)
    if not cleaned:
        raise ValueError("knowledge 不能为空")
    if stage is None:
        stage = "evaluate" if graph else "describe"
    if stage not in STAGES:
        stage = "describe"
    return {
        "session_id": session_id,
        "knowledge": cleaned,
        "knowledge_kind": knowledge_kind or "knowledge",
        "profile": profile,
        "graph": graph,
        "materials": list(materials or []),
        "critic": {},
        "diagnosis": diagnosis,
        "coach_plan": None,
        "verification": verification,
        "failure_history": list(failure_history or []),
        "replan": None,
        "timeline": [],
        "round": 1,
        "stage": stage,
        "cursor": 0,
        "phase": None,
        "current_submodel_id": None,
        "updated_at": _now(),
    }


def normalize_state(state: dict[str, Any]) -> dict[str, Any]:
    """给旧会话状态补默认字段，避免历史数据缺键。"""
    s = dict(state or {})
    s.setdefault("knowledge_kind", "knowledge")
    s.setdefault("profile", None)
    s.setdefault("graph", None)
    s.setdefault("materials", [])
    s.setdefault("critic", {})
    s.setdefault("diagnosis", None)
    s.setdefault("coach_plan", None)
    s.setdefault("verification", None)
    s.setdefault("failure_history", [])
    s.setdefault("replan", None)
    s.setdefault("timeline", [])
    s.setdefault("round", 1)
    s.setdefault("stage", "describe")
    s.setdefault("cursor", 0)
    s.setdefault("phase", None)
    s.setdefault("current_submodel_id", None)
    s.setdefault("updated_at", _now())
    return s


def current_coach_stage(state: dict[str, Any]) -> dict[str, Any] | None:
    """当前「继承模型」阶段的阶段卡片（按子模型 + Coach 五阶段游标）。"""
    plan = state.get("coach_plan") or {}
    stages = plan.get("stages") or []
    if not stages:
        return None
    idx = int(state.get("cursor") or 0)
    if idx < 0 or idx >= len(stages):
        return None
    return stages[idx]


def _submodels(graph: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not isinstance(graph, dict):
        return []
    return [s for s in (graph.get("submodels") or []) if isinstance(s, dict)]


def _sync_cursor_fields(state: dict[str, Any], stages: list[dict[str, Any]]) -> None:
    stage = current_coach_stage({**state, "coach_plan": {**(state.get("coach_plan") or {}), "stages": stages}})
    if stage:
        state["phase"] = stage.get("phase")
        state["current_submodel_id"] = stage.get("submodel_id")
    else:
        state["phase"] = None
        state["current_submodel_id"] = None


def _set_stage(state: dict[str, Any], stage: str) -> None:
    state["stage"] = stage
    state["updated_at"] = _now()


async def execute_step(
    raw_state: dict[str, Any],
    *,
    answers: dict[str, str] | None = None,
    advance: bool = False,
    architect_fn: Any = None,
    diagnostician_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
    coach_fn: Any = None,
    examiner_fn: Any = None,
    replanner_fn: Any = None,
) -> dict[str, Any]:
    """执行当前循环阶段的一步，返回 {"session": 新状态, "event": 事件}。

    每个阶段的 Agent 仅在该阶段被调用：
      describe  → run_architect（描述知识，产出初稿靶图）
      evaluate  → run_diagnostician（评估学况七项；带上一轮验证反馈）
      materials → run_material_smith + run_critic（制定材料并六维评审）
      inherit   → run_coach（首次生成阶段化会话；advance=True 推进一阶段）
      verify    → run_examiner（无答案=出题；有答案=判分）
      replan    → run_replanner（失败归类 + 条件回环 → 回到 evaluate / describe）
    """
    state = normalize_state(raw_state)

    if architect_fn is None:
        from backend.agents.architect.graph import run_architect as architect_fn
    if diagnostician_fn is None:
        from backend.agents.diagnostician.graph import run_diagnostician as diagnostician_fn
    if material_smith_fn is None:
        from backend.agents.material_smith.graph import run_material_smith as material_smith_fn
    if critic_fn is None:
        from backend.agents.critic.graph import run_critic as critic_fn
    if coach_fn is None:
        from backend.agents.coach.graph import run_coach as coach_fn
    if examiner_fn is None:
        from backend.agents.examiner.graph import run_examiner as examiner_fn
    if replanner_fn is None:
        from backend.agents.replanner.graph import run_replanner as replanner_fn

    stage = state["stage"]
    event: dict[str, Any] = {"type": stage, "stage": stage}

    if stage == "done":
        return {"session": state, "event": {"type": "done", "stage": "done"}}

    if stage == "describe":
        knowledge = state["knowledge"]
        arch = await architect_fn(knowledge)
        graph = arch.get("graph")
        if not graph or arch.get("status") == "failed":
            state["last_error"] = arch.get("error") or "靶图拆解失败"
            event.update(
                {"type": "describe", "status": arch.get("status", "failed"),
                 "issues": arch.get("issues") or [], "error": state["last_error"]}
            )
            state["updated_at"] = _now()
            return {"session": state, "event": event}
        graph = {**graph, "knowledge": knowledge}
        state["graph"] = graph
        state["materials"] = []
        state["critic"] = {}
        state["diagnosis"] = None
        state["coach_plan"] = None
        state["replan"] = None
        state["cursor"] = 0
        state["phase"] = None
        state["current_submodel_id"] = None
        state["last_error"] = None
        _set_stage(state, "evaluate")
        event.update(
            {"type": "describe", "status": arch.get("status", "ok"),
             "issues": arch.get("issues") or [], "submodel_count": len(_submodels(graph))}
        )
        return {"session": state, "event": event}

    if stage == "evaluate":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "evaluate", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        diag = await diagnostician_fn(
            graph, profile=state.get("profile"), verification=state.get("verification")
        )
        state["diagnosis"] = diag
        _set_stage(state, "materials")
        event.update(
            {"type": "evaluate", "status": diag.get("status"),
             "recommended_direction": diag.get("recommended_direction"),
             "summary": diag.get("summary")}
        )
        return {"session": state, "event": event}

    if stage == "materials":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "materials", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        sm = await material_smith_fn(graph)
        materials = sm.get("materials") or []
        critic = await critic_fn(graph, materials)
        state["materials"] = materials
        state["critic"] = {
            "scores": critic.get("scores") or {},
            "issues": critic.get("issues") or [],
            "passed": bool(critic.get("passed")),
        }
        state["coach_plan"] = None
        state["cursor"] = 0
        state["phase"] = None
        state["current_submodel_id"] = None
        _set_stage(state, "inherit")
        event.update(
            {"type": "materials", "materials_count": len(materials),
             "degraded_count": sm.get("degraded_count", 0),
             "critic_passed": bool(critic.get("passed"))}
        )
        return {"session": state, "event": event}

    if stage == "inherit":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "inherit", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        plan = state.get("coach_plan")
        plan_created = not plan
        if plan and advance:
            stages = plan.get("stages") or []
            idx = int(state.get("cursor") or 0) + 1
            if idx >= len(stages):
                _set_stage(state, "verify")
                state["cursor"] = 0
                state["phase"] = None
                state["current_submodel_id"] = None
                state["updated_at"] = _now()
                event.update({"type": "inherit_done", "stage": "verify"})
                return {"session": state, "event": event}
            state["cursor"] = idx
            _sync_cursor_fields(state, stages)
            state["updated_at"] = _now()
            event.update(
                {"type": "inherit_advance", "stage": "inherit",
                 "current_stage": current_coach_stage(state),
                 "cursor": idx, "total_steps": len(stages)}
            )
            return {"session": state, "event": event}

        if not plan:
            diag = state.get("diagnosis") or {}
            plan = await coach_fn(
                graph,
                state.get("materials") or [],
                direction=diag.get("recommended_direction"),
                diagnosis=state.get("diagnosis"),
            )
            state["coach_plan"] = plan
            state["cursor"] = 0
        stages = (state.get("coach_plan") or {}).get("stages") or []
        if not stages:
            _set_stage(state, "verify")
            state["updated_at"] = _now()
            event.update({"type": "inherit_done", "stage": "verify"})
            return {"session": state, "event": event}
        idx = min(int(state.get("cursor") or 0), len(stages) - 1)
        state["cursor"] = idx
        _sync_cursor_fields(state, stages)
        state["updated_at"] = _now()
        event.update(
            {"type": "inherit_start" if plan_created else "inherit_current",
             "stage": "inherit", "current_stage": current_coach_stage(state),
             "cursor": idx, "total_steps": len(stages)}
        )
        return {"session": state, "event": event}

    if stage == "verify":
        graph = state.get("graph")
        if not graph:
            _set_stage(state, "describe")
            return {"session": state, "event": {"type": "verify", "stage": "describe", "error": "缺少靶图，回到描述知识"}}
        if answers:
            report = await examiner_fn(
                graph, materials=state.get("materials") or [], answers=answers
            )
            state["verification"] = report
            _set_stage(state, "replan")
            event.update(
                {"type": "verify_graded", "stage": "replan",
                 "generalization_level": report.get("generalization_level"),
                 "passed_submodels": report.get("passed_submodels") or [],
                 "failed_submodels": report.get("failed_submodels") or [],
                 "average_score": report.get("average_score")}
            )
            return {"session": state, "event": event}

        existing = state.get("verification")
        pending_items = (
            isinstance(existing, dict)
            and bool(existing.get("items"))
            and all(i.get("score") is None for i in existing.get("items") or [])
        )
        if not pending_items:
            report = await examiner_fn(
                graph, materials=state.get("materials") or [], answers=None
            )
            state["verification"] = report
            state["updated_at"] = _now()
            event.update(
                {"type": "verify_questions", "stage": "verify",
                 "items": report.get("items") or []}
            )
            return {"session": state, "event": event}

        state["updated_at"] = _now()
        event.update(
            {"type": "verify_questions", "stage": "verify", "items": existing.get("items") or []}
        )
        return {"session": state, "event": event}

    if stage == "replan":
        report = state.get("verification") or {}
        decision = await replanner_fn(
            report,
            diagnosis=state.get("diagnosis"),
            failure_history=state.get("failure_history") or [],
        )
        state["replan"] = decision
        dominant = str(decision.get("dominant_failure") or "")
        if dominant:
            state["failure_history"] = [*(state.get("failure_history") or []), dominant]
        timeline = list(state.get("timeline") or [])
        timeline.append(
            {
                "round": int(state.get("round") or 1),
                "generalization_level": report.get("generalization_level"),
                "failed_submodels": report.get("failed_submodels") or [],
                "dominant_failure": dominant,
                "action": decision.get("action"),
                "strategy": decision.get("strategy"),
                "next_step": decision.get("next_step"),
                "reason": decision.get("reason"),
            }
        )
        state["timeline"] = timeline

        action = str(decision.get("action") or "continue")
        next_step = str(decision.get("next_step") or "done")
        if action == "continue" and next_step == "done":
            _set_stage(state, "done")
            event.update({"type": "replan", "stage": "done", "decision": decision})
        elif action == "continue":
            # 仍待验证（pending）→ 回到验证模型
            _set_stage(state, "verify")
            event.update({"type": "replan", "stage": "verify", "decision": decision})
        elif action == "rebuild_graph":
            # 涉及知识拆分 → 从描述知识开始新一轮
            state["round"] = int(state.get("round") or 1) + 1
            state["diagnosis"] = None
            state["coach_plan"] = None
            state["cursor"] = 0
            state["phase"] = None
            state["current_submodel_id"] = None
            _set_stage(state, "describe")
            event.update({"type": "replan", "stage": "describe", "decision": decision})
        else:
            # rematerialize：复诊后回到「评估学况」（诊断步），再重新制定材料
            state["round"] = int(state.get("round") or 1) + 1
            state["coach_plan"] = None
            state["cursor"] = 0
            state["phase"] = None
            state["current_submodel_id"] = None
            _set_stage(state, "evaluate")
            event.update({"type": "replan", "stage": "evaluate", "decision": decision})
        return {"session": state, "event": event}

    _set_stage(state, "done")
    return {"session": state, "event": {"type": "done", "stage": "done"}}
```


#### `backend/core/llm_factory.py`

> 类型 `py` ｜ 大小 5.3KB ｜ 行数 137

```python
# backend/core/llm_factory.py
# LLM Factory：统一封装大模型调用，按 Agent 类型路由。
# 规矩：所有 Agent 必须通过此模块获取模型，禁止直接调用 init_chat_model。

from typing import Any, Type

import httpx
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable
from pydantic import BaseModel

from backend.config import get_settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

# ── 自定义 httpx 客户端：绕过系统代理 ───────────────────────────
# Windows 系统代理或 HTTPS_PROXY 环境变量会导致请求经代理后 TLS 握手失败；
# DeepSeek 国内可直连，trust_env=False 完全忽略系统代理与环境变量。
_HTTP_ASYNC_CLIENT = httpx.AsyncClient(
    trust_env=False,
    timeout=httpx.Timeout(120.0, connect=15.0),
)
_HTTP_SYNC_CLIENT = httpx.Client(
    trust_env=False,
    timeout=httpx.Timeout(120.0, connect=15.0),
)

# ── Agent 类型 → 模型标识符 的路由表（学诊版）──────────────────
_AGENT_MODEL_ROUTING: dict[str, str] = {
    "architect": "deepseek-chat",       # 拆靶图
    "material_smith": "deepseek-chat",  # 产材料
    "critic": "deepseek-chat",          # 六维语义评审
    "intent": "deepseek-chat",          # 意图识别
    "summarize": "deepseek-chat",       # 对话摘要压缩（记忆管理）
    "intake": "deepseek-chat",          # 学情采集（Intake）
    "diagnostician": "deepseek-chat",   # 学况诊断（Diagnostician）
    "examiner": "deepseek-chat",       # 验证出题与评分（Examiner）
    "replanner": "deepseek-chat",      # 复诊失败归类（Replanner）
}

# 模型标识符 → DeepSeek API 实际接受的 model 名称
_MODEL_ID_MAP: dict[str, str] = {
    "deepseek-chat": "deepseek-chat",
}


class LLMFactory:
    """大模型工厂：全项目获取模型的唯一入口。

    用法：
        llm = LLMFactory.get_llm("architect")                     # 普通模型
        structured = LLMFactory.get_structured_llm("critic", 某Schema)  # 结构化输出模型
    """

    _instances: dict[str, BaseChatModel] = {}

    @classmethod
    def _get_settings(cls):
        return get_settings()

    @classmethod
    def _build_model_kwargs(cls, model_key: str) -> dict[str, Any]:
        """组装 init_chat_model 需要的参数（DeepSeek 走 OpenAI 兼容接口）。"""
        settings = cls._get_settings()
        model_id = _MODEL_ID_MAP[model_key]
        return {
            "model": model_id,
            "model_provider": "openai",
            "temperature": 0,
            "api_key": settings.deepseek_api_key,
            "base_url": settings.deepseek_base_url,
            "max_retries": 0,  # 模型层不重试；重试统一由 retry.py 管
            "http_async_client": _HTTP_ASYNC_CLIENT,
            "http_client": _HTTP_SYNC_CLIENT,
        }

    @classmethod
    def get_llm(
        cls,
        agent_type: str,
        temperature: float = 0,
        streaming: bool = False,
    ) -> BaseChatModel:
        """按 Agent 类型获取模型实例（带缓存）。相同 (模型, 温度, 流式) 只创建一次。"""
        if agent_type not in _AGENT_MODEL_ROUTING:
            raise ValueError(
                f"未知 agent_type: '{agent_type}'，"
                f"可用类型：{list(_AGENT_MODEL_ROUTING.keys())}"
            )

        model_key = _AGENT_MODEL_ROUTING[agent_type]
        cache_key = f"{model_key}_{temperature}_{streaming}"
        if cache_key not in cls._instances:
            kwargs = cls._build_model_kwargs(model_key)
            kwargs["temperature"] = temperature
            kwargs["streaming"] = streaming
            llm = init_chat_model(**kwargs)
            cls._instances[cache_key] = llm
            logger.info(
                "llm_factory.model_initialized",
                agent_type=agent_type,
                model_key=model_key,
                temperature=temperature,
                streaming=streaming,
            )
        return cls._instances[cache_key]

    @classmethod
    def get_structured_llm(
        cls,
        agent_type: str,
        output_schema: Type[BaseModel],
        temperature: float = 0,
    ) -> Runnable:
        """获取绑定了结构化输出 Schema 的模型（DeepSeek 必须 method=function_calling）。"""
        llm = cls.get_llm(agent_type, temperature=temperature)
        return llm.with_structured_output(output_schema, method="function_calling")

    @classmethod
    def clear_cache(cls) -> None:
        """清空模型实例缓存（测试时用）。"""
        cls._instances.clear()
        logger.info("llm_factory.cache_cleared")


# ── 模块级便捷函数（Agent 代码里的推荐写法）─────────────────────

def get_llm(agent_type: str, temperature: float = 0, streaming: bool = False) -> BaseChatModel:
    """LLMFactory.get_llm 的便捷入口。"""
    return LLMFactory.get_llm(agent_type, temperature=temperature, streaming=streaming)


def get_structured_llm(agent_type: str, output_schema: Type[BaseModel]) -> Runnable:
    """LLMFactory.get_structured_llm 的便捷入口。"""
    return LLMFactory.get_structured_llm(agent_type, output_schema)
```


#### `backend/core/logger.py`

> 类型 `py` ｜ 大小 2.3KB ｜ 行数 65

```python
# backend/core/logger.py
# 全项目的日志工具：在标准库 logging 之上做一层轻量包装，
# 支持「事件名 + 键值对」的结构化日志写法：logger.info("agent.done", slots=27)

import logging
import sys
from typing import Any

from backend.config import get_settings


class _Logger:
    """日志包装类：logger.info("事件名", key=value) 结构化写法，内部委托标准库 logging。"""

    def __init__(self, name: str):
        self._log = logging.getLogger(name)

    def _fmt(self, event: str, **kw: Any) -> str:
        if kw:
            return event + " | " + " ".join(f"{k}={v!r}" for k, v in kw.items())
        return event

    def debug(self, event: str, **kw: Any) -> None:
        self._log.debug(self._fmt(event, **kw))

    def info(self, event: str, *args: Any, **kw: Any) -> None:
        # 兼容两种写法：① logger.info("事件", key=value)；② logger.info("模板 %s", 值)
        if args:
            self._log.info(event, *args)
        else:
            self._log.info(self._fmt(event, **kw))

    def warning(self, event: str, *args: Any, **kw: Any) -> None:
        if args:
            self._log.warning(event, *args)
        else:
            self._log.warning(self._fmt(event, **kw))

    def error(self, event: str, **kw: Any) -> None:
        exc_info = kw.pop("exc_info", False)
        self._log.error(self._fmt(event, **kw), exc_info=exc_info)

    def critical(self, event: str, **kw: Any) -> None:
        self._log.critical(self._fmt(event, **kw))


def configure_logging() -> None:
    """全局日志配置：应用启动时只调一次，设定格式/级别并压低第三方噪音。"""
    settings = get_settings()
    level = getattr(logging, settings.log_level.upper(), logging.INFO)
    logging.basicConfig(
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
        level=level,
        force=True,
    )
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def get_logger(name: str) -> _Logger:
    """每个模块用 get_logger(__name__) 拿到自己的日志器。"""
    return _Logger(name)
```


#### `backend/core/memory.py`

> 类型 `py` ｜ 大小 5.4KB ｜ 行数 153

```python
# backend/core/memory.py
# 记忆管理（课件 5.9 学诊版）：
#   - Checkpointer 管理：每个 Agent 独立的 MemorySaver 单例，thread_id 隔离多轮会话
#   - 记忆控制两策略：滑动窗口裁剪（确定性，不调 LLM）+ 摘要压缩（LLM 语义保留）

from typing import Any, Optional

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import MemorySaver

from backend.core.llm_factory import get_llm
from backend.core.logger import get_logger

logger = get_logger(__name__)

DEFAULT_WINDOW_SIZE = 10
DEFAULT_SUMMARY_THRESHOLD = 10

# 每个 Agent 独立的 MemorySaver 实例：不同 Agent 的 State schema 不同，
# 共用同一个 MemorySaver 会导致 msgpack 序列化时字段冲突，必须隔离。
_memory_savers: dict[str, MemorySaver] = {}


def get_memory_saver(agent_type: str = "default") -> MemorySaver:
    """获取指定 Agent 类型的 MemorySaver 单例（进程内内存，重启后历史清空）。

    生产阶段可替换为 AsyncPostgresSaver 持久化，业务代码无需修改。
    """
    if agent_type not in _memory_savers:
        _memory_savers[agent_type] = MemorySaver()
        logger.info("memory.saver_initialized", agent=agent_type)
    return _memory_savers[agent_type]


def build_thread_id(user_id: str, session_id: str) -> str:
    """构建 LangGraph Checkpointer 使用的 thread_id。

    格式：user_{user_id}_session_{session_id}（同一用户不同会话互不干扰）。
    """
    return f"user_{user_id}_session_{session_id}"


def build_config(user_id: str, session_id: str) -> dict[str, Any]:
    """构建 LangGraph 调用所需的 config 字典。

    用法：result = await graph.ainvoke(state, config=build_config(user_id, session_id))
    """
    return {
        "configurable": {
            "thread_id": build_thread_id(user_id, session_id),
        }
    }


def msg_text(msg: BaseMessage) -> str:
    """安全提取消息文本，兼容 content 为 str 或多模态片段 list。"""
    content = msg.content
    if isinstance(content, list):
        return "".join(
            p.get("text", "") if isinstance(p, dict) else str(p) for p in content
        )
    return str(content)


# ── 策略一：滑动窗口裁剪（确定性，不调 LLM）──────────────────────
def trim_messages_to_window(
    messages: list[BaseMessage],
    window_size: int = DEFAULT_WINDOW_SIZE,
) -> list[BaseMessage]:
    """滑动窗口裁剪：保留最近 window_size 轮对话（1 轮 = 1 Human + 1 AI）。

    SystemMessage 始终保留在最前，不计入轮数窗口。
    """
    system_messages = [m for m in messages if isinstance(m, SystemMessage)]
    dialogue_messages = [m for m in messages if not isinstance(m, SystemMessage)]

    max_dialogue_messages = window_size * 2
    if len(dialogue_messages) <= max_dialogue_messages:
        return list(messages)

    trimmed = dialogue_messages[-max_dialogue_messages:]
    logger.info(
        "memory.window_trimmed",
        original=len(dialogue_messages),
        kept=len(trimmed),
        window_size=window_size,
    )
    return system_messages + trimmed


# ── 策略二：摘要压缩（语义保留，调 LLM）──────────────────────────
def should_trigger_summary(
    messages: list[BaseMessage],
    threshold: int = DEFAULT_SUMMARY_THRESHOLD,
) -> bool:
    """对话轮数到达阈值整数倍时触发摘要压缩（10 轮 → 20 轮 → 30 轮…）。"""
    dialogue_count = sum(
        1 for m in messages if isinstance(m, (HumanMessage, AIMessage))
    )
    rounds = dialogue_count // 2
    return rounds >= threshold and rounds % threshold == 0


_SUMMARY_PROMPT = """请将以下学诊对话压缩为结构化的学习画像摘要。

【压缩规则】
必须保留：用户明确想学的知识点 / 反复出现的薄弱点 / 已生成的靶图与材料槽位情况
选择性保留：已完成的诊断结论与可交付判定 / 学习进度信息
可以丢弃：已在上次摘要记录的内容 / 闲聊寒暄 / 已解决且理解的问题

【上一次摘要】
{previous_summary}

【本次新增对话】
{new_conversations}

请直接输出摘要文本，不要加任何前缀。"""


async def compress_to_summary(
    messages: list[BaseMessage],
    existing_summary: Optional[str] = None,
    *,
    llm: Any = None,
) -> str:
    """把历史对话压缩为结构化学习画像摘要。

    增量压缩：传入 existing_summary 防止已记录内容被重复写入。
    """
    conversation_text = "\n".join(
        f"{'用户' if isinstance(m, HumanMessage) else '助手'}：{msg_text(m)}"
        for m in messages
        if isinstance(m, (HumanMessage, AIMessage))
    )
    prompt_text = _SUMMARY_PROMPT.format(
        previous_summary=existing_summary or "（无上次摘要）",
        new_conversations=conversation_text,
    )
    _llm = llm if llm is not None else get_llm("summarize")
    response = await _llm.ainvoke([HumanMessage(content=prompt_text)])
    raw = getattr(response, "content", None)
    if raw is None:
        raw = getattr(response, "text", None)
    if raw is None:
        raw = str(response)
    summary = str(raw).strip()

    logger.info(
        "memory.summary_generated",
        input_messages=len(messages),
        summary_length=len(summary),
    )
    return summary
```


#### `backend/core/observability.py`

> 类型 `py` ｜ 大小 6.8KB ｜ 行数 195

```python
# backend/core/observability.py
# 阶段 E3：可观测性（Langfuse）适配层（课件 Langfuse 指南学诊版）
#   - 配置驱动：settings.langfuse_enabled 且 public/secret key 非空才启用
#   - 未启用 / SDK 不可用：全部退化为 Noop（不 import langfuse、不触网、零开销）
#   - 启用：Langfuse v5（OTEL 风格）SDK 手动 trace：
#       with turn_trace(name="chat-stream", user_id=..., session_id=..., tags=[...]) as trace:
#           with trace.span("routing"): ...
#           trace.update(output=...)
#           trace.score("fully_valid", 1.0)
#     每轮 /chat/stream 一条 trace：propagate_attributes 带 user/session/tags，
#     observation(chain) 包住整轮，子 span 记各阶段，score 回写质量信号（fully_valid）。

from __future__ import annotations

from contextlib import ExitStack, nullcontext
from typing import Any

from backend.config import get_settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

# 懒加载的 Langfuse client 单例（未启用或初始化失败时为 None）
_client: Any | None = None
_client_initialized: bool = False


def is_observability_enabled() -> bool:
    """是否启用 Langfuse 可观测性（配置开关 + 双密钥齐全）。"""
    s = get_settings()
    return bool(s.langfuse_enabled and s.langfuse_public_key and s.langfuse_secret_key)


def get_langfuse_client() -> Any | None:
    """获取 Langfuse client 单例；未启用 / SDK 不可用时返回 None。"""
    global _client, _client_initialized
    if _client_initialized:
        return _client
    _client_initialized = True
    if not is_observability_enabled():
        return None
    try:
        from langfuse import Langfuse

        s = get_settings()
        _client = Langfuse(
            public_key=s.langfuse_public_key,
            secret_key=s.langfuse_secret_key,
            host=s.langfuse_host,
        )
        logger.info("observability.langfuse_initialized", host=s.langfuse_host)
    except Exception as e:  # noqa: BLE001 - 可观测性失败不阻断业务
        logger.warning("observability.langfuse_init_failed", error=str(e))
        _client = None
    return _client


def reset_observability() -> None:
    """重置 client 缓存（测试用）。"""
    global _client, _client_initialized
    _client = None
    _client_initialized = False


class TurnTrace:
    """一次请求的 trace 句柄（with 上下文）；未启用时所有方法都是 Noop。"""

    def __init__(
        self,
        *,
        name: str = "chat-turn",
        user_id: str | None = None,
        session_id: str | None = None,
        tags: list[str] | None = None,
        input: Any = None,
        client: Any | None = None,
    ):
        self.name = name
        self.user_id = user_id
        self.session_id = session_id
        self.tags = tags or []
        self.input = input
        self._client = client
        self._stack: ExitStack | None = None
        self.trace_id: str | None = None

    @property
    def enabled(self) -> bool:
        return self._client is not None

    def __enter__(self) -> "TurnTrace":
        if self._client is None:
            return self
        stack = ExitStack()
        # ① 传播 trace 级属性（user/session/tags/trace_name）——独立 try，失败不影响 trace 本体
        try:
            import langfuse as lf

            stack.enter_context(
                lf.propagate_attributes(
                    user_id=self.user_id,
                    session_id=self.session_id,
                    tags=self.tags or None,
                    trace_name=self.name,
                )
            )
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.propagate_attributes_failed", error=str(e))
        # ② 打开根 observation（chain 类型包住整轮请求）
        try:
            stack.enter_context(
                self._client.start_as_current_observation(
                    name=self.name,
                    as_type="chain",
                    input=self.input,
                )
            )
            try:
                self.trace_id = self._client.get_current_trace_id()
            except Exception:  # noqa: BLE001
                self.trace_id = None
            self._stack = stack
        except Exception as e:  # noqa: BLE001 - 观测异常不影响主流程
            logger.warning("observability.trace_enter_failed", error=str(e))
            stack.close()
            self._stack = None
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        if self._stack is not None:
            try:
                self._stack.close()
            except Exception as e:  # noqa: BLE001
                logger.warning("observability.trace_exit_failed", error=str(e))
            self._stack = None
        self.flush()
        return False

    def span(self, name: str, *, input: Any = None) -> Any:
        """子阶段 span 上下文（Noop 时返回 nullcontext）。"""
        if self._client is None:
            return nullcontext()
        return self._client.start_as_current_observation(
            name=name, as_type="span", input=input
        )

    def update(
        self, *, output: Any = None, metadata: Any = None, level: str | None = None
    ) -> None:
        if self._client is None:
            return
        try:
            self._client.update_current_span(
                output=output, metadata=metadata, level=level
            )
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.update_failed", error=str(e))

    def score(self, name: str, value: float, *, comment: str | None = None) -> None:
        """回写 trace 级 score（如 fully_valid → 1.0/0.0）。"""
        if self._client is None:
            return
        try:
            self._client.score_current_trace(name=name, value=value, comment=comment)
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.score_failed", error=str(e))

    def flush(self) -> None:
        if self._client is None:
            return
        try:
            self._client.flush()
        except Exception as e:  # noqa: BLE001
            logger.warning("observability.flush_failed", error=str(e))


def turn_trace(
    *,
    name: str = "chat-turn",
    user_id: str | None = None,
    session_id: str | None = None,
    tags: list[str] | None = None,
    input: Any = None,
    client: Any | None = None,
) -> TurnTrace:
    """创建一次请求的 trace 句柄；client 可注入（测试用），默认懒加载 Langfuse client。"""
    _client = client if client is not None else get_langfuse_client()
    return TurnTrace(
        name=name,
        user_id=user_id,
        session_id=session_id,
        tags=tags,
        input=input,
        client=_client,
    )
```


#### `backend/core/orchestrator.py`

> 类型 `py` ｜ 大小 7.8KB ｜ 行数 224

```python
# backend/core/orchestrator.py
# Orchestrator（编排者）：
#   ① 意图识别 recognize_intent：判断请求走「全链路 pipeline」还是「只拆靶图」
#   ② 多 Agent 串联：Architect → MaterialSmith → Critic，汇总 fully_valid 四条件
#      fully_valid = 靶图 status=ok + 无 M Issue + 必填槽位全 generated(degraded=0) + critic.passed
#   ③ 两种消费形态：run_pipeline（一次性返回结果）/ iter_pipeline（逐阶段 yield 进度+结果，供 SSE）

import time
from typing import Any, AsyncIterator, Literal

from pydantic import BaseModel

from backend.agents.architect.graph import run_architect
from backend.agents.critic.graph import run_critic
from backend.agents.material_smith.graph import run_material_smith
from backend.core.exceptions import InvalidInputError
from backend.core.knowledge import extract_knowledge
from backend.core.llm_factory import get_structured_llm
from backend.core.logger import get_logger
from backend.core.retry import with_retry

logger = get_logger(__name__)

INTENT_FULL_PIPELINE = "full_pipeline"
INTENT_BUILD_GRAPH = "build_graph"
ALLOWED_INTENTS = (INTENT_FULL_PIPELINE, INTENT_BUILD_GRAPH)

INTENT_SYSTEM_PROMPT = """你是学习诊断系统的意图路由器。判断用户请求属于哪一类：
- full_pipeline：用户给出一个待学知识点，希望系统完成「拆靶图 → 配材料 → 语义评审」全链路；
- build_graph：用户明确只要求拆出渐构靶图，不需要生成材料。
只输出 intent 字段。"""


class IntentOutput(BaseModel):
    intent: Literal["full_pipeline", "build_graph"]
    reason: str = ""


async def recognize_intent(message: str, *, llm: Any = None) -> str:
    """意图识别（带三层兜底）：无法识别或失败一律退回 full_pipeline。"""
    if not isinstance(message, str) or not message.strip():
        raise InvalidInputError("message 不能为空", agent_type="intent")

    @with_retry(agent_type="intent")
    async def _invoke() -> dict[str, Any]:
        _llm = llm or get_structured_llm("intent", IntentOutput)
        out = await _llm.ainvoke(
            [
                {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                {"role": "user", "content": f"用户请求：{message.strip()}"},
            ]
        )
        if isinstance(out, dict):
            data = out
        elif hasattr(out, "model_dump"):
            data = out.model_dump()
        else:
            data = {}
        intent = data.get("intent")
        if intent not in ALLOWED_INTENTS:
            intent = INTENT_FULL_PIPELINE
        return {"intent": intent}

    result = await _invoke()
    return str(result.get("intent", INTENT_FULL_PIPELINE))


async def _pipeline_events(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    architect_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """全链路核心实现（async generator）：阶段开始先 yield ("progress", stage)，结束时 yield ("result", 汇总)。"""
    if not isinstance(knowledge, str) or not knowledge.strip():
        raise InvalidInputError("knowledge 不能为空", agent_type="orchestrator")

    started = time.monotonic()
    knowledge = extract_knowledge(knowledge)
    _architect = architect_fn or run_architect
    _smith = material_smith_fn or run_material_smith
    _critic = critic_fn or run_critic

    # ── Agent 1：Architect 拆靶图 ──
    yield ("progress", "architect")
    arch = await _architect(
        knowledge, knowledge_class=knowledge_class, max_repair=max_repair
    )
    graph = arch.get("graph")
    arch_status = arch.get("status") or ("failed" if arch.get("fallback_used") else "ok")
    arch_issues = arch.get("issues") or []
    if not graph or arch_status == "failed":
        duration_ms = int((time.monotonic() - started) * 1000)
        logger.warning(
            "pipeline.architect_failed", knowledge=knowledge, status=arch_status
        )
        yield (
            "result",
            {
                "knowledge": knowledge,
                "status": "failed",
                "fully_valid": False,
                "target_graph": graph,
                "target_graph_status": arch_status,
                "architect_issues": arch_issues,
                "materials": [],
                "material_issues": [],
                "slot_count": 0,
                "degraded_count": 0,
                "critic": {"scores": {}, "issues": [], "passed": False},
                "duration_ms": duration_ms,
                "error": arch.get("error") or "靶图拆解失败",
            },
        )
        return

    # ── Agent 2：MaterialSmith 产材料 ──
    yield ("progress", "material_smith")
    sm = await _smith(graph)
    materials = sm.get("materials") or []
    material_issues = sm.get("issues") or []
    degraded_count = int(sm.get("degraded_count") or 0)
    slot_count = int(sm.get("slot_count") or 0)

    # ── Agent 3：Critic 语义评审 ──
    yield ("progress", "critic")
    critic = await _critic(graph, materials)
    critic_passed = bool(critic.get("passed"))

    fully_valid = (
        arch_status == "ok"
        and not material_issues
        and degraded_count == 0
        and critic_passed
    )
    status = "ok" if fully_valid else "degraded"
    duration_ms = int((time.monotonic() - started) * 1000)
    logger.info(
        "pipeline.finished",
        knowledge=knowledge,
        status=status,
        fully_valid=fully_valid,
        slots=slot_count,
        degraded=degraded_count,
        duration_ms=duration_ms,
    )
    yield (
        "result",
        {
            "knowledge": knowledge,
            "status": status,
            "fully_valid": fully_valid,
            "target_graph": graph,
            "target_graph_status": arch_status,
            "architect_issues": arch_issues,
            "materials": materials,
            "material_issues": material_issues,
            "slot_count": slot_count,
            "degraded_count": degraded_count,
            "critic": {
                "scores": critic.get("scores") or {},
                "issues": critic.get("issues") or [],
                "passed": critic_passed,
            },
            "duration_ms": duration_ms,
            "error": None,
        },
    )


async def iter_pipeline(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    architect_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
) -> AsyncIterator[tuple[str, dict[str, Any]]]:
    """流式版全链路：先 yield ("progress", stage) 再 yield ("result", result)。

    stage ∈ {"architect", "material_smith", "critic"}（与 SSE 进度映射对齐）。
    """
    async for kind, payload in _pipeline_events(
        knowledge,
        knowledge_class=knowledge_class,
        max_repair=max_repair,
        architect_fn=architect_fn,
        material_smith_fn=material_smith_fn,
        critic_fn=critic_fn,
    ):
        yield (kind, payload)


async def run_pipeline(
    knowledge: str,
    *,
    knowledge_class: str = "auto",
    max_repair: int = 2,
    architect_fn: Any = None,
    material_smith_fn: Any = None,
    critic_fn: Any = None,
) -> dict[str, Any]:
    """全链路：Architect → MaterialSmith → Critic，汇总 fully_valid。

    支持 agent 函数注入（测试用 Fake 替换真实 LLM 调用）。
    """
    result: dict[str, Any] | None = None
    async for kind, payload in _pipeline_events(
        knowledge,
        knowledge_class=knowledge_class,
        max_repair=max_repair,
        architect_fn=architect_fn,
        material_smith_fn=material_smith_fn,
        critic_fn=critic_fn,
    ):
        if kind == "result":
            result = payload
    assert result is not None  # _pipeline_events 必定 yield 一次 result
    return result
```


#### `backend/core/retry.py`

> 类型 `py` ｜ 大小 8.9KB ｜ 行数 233

```python
# backend/core/retry.py
# 三层兜底机制：自动重试 → Agent 级降级 → 系统级兜底
# 用法：给任意异步函数套 @with_retry(agent_type="architect") 即获得三层保护。

import asyncio
from functools import wraps
from typing import Any, Callable, Optional

from backend.core.exceptions import (
    AuthenticationError,
    DatabaseError,
    InvalidInputError,
    LLMAPIError,
)
from backend.core.logger import get_logger

logger = get_logger(__name__)

# ── 异常分类 ───────────────────────────────────────────────
# 可重试：多半是短暂故障（网络抖动、超时），重试一下可能就好
RETRYABLE_ERRORS = (
    LLMAPIError,
    DatabaseError,
    TimeoutError,
    ConnectionError,
)
# 不可重试：重试也没用（输入非法、认证失败），应立即抛出
NON_RETRYABLE_ERRORS = (
    InvalidInputError,
    AuthenticationError,
)

MAX_RETRIES = 2                  # 最多重试 2 次（加上首次 = 共 3 次尝试）
RETRY_DELAYS = [1.0, 3.0]        # 第 1 次重试前等 1 秒，第 2 次前等 3 秒
TIMEOUT_PER_ATTEMPT = 30.0       # 单次调用最多等 30 秒，超时算失败


def with_retry(agent_type: str = ""):
    """三层兜底装饰器工厂。给异步函数套上「重试 → 降级 → 系统兜底」三层保护。

    用法：
        @with_retry(agent_type="architect")
        async def _invoke():
            return await graph.ainvoke(initial_state, config=config)
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            # ── 第一层：自动重试 ──────────────────────────
            last_error: Optional[Exception] = None
            for attempt in range(MAX_RETRIES + 1):
                try:
                    result = await asyncio.wait_for(
                        func(*args, **kwargs),
                        timeout=TIMEOUT_PER_ATTEMPT,
                    )
                    if attempt > 0:
                        logger.info(
                            "retry.succeeded",
                            agent_type=agent_type,
                            attempt=attempt + 1,
                        )
                    return result
                except NON_RETRYABLE_ERRORS as e:
                    logger.warning(
                        "retry.non_retryable_error",
                        agent_type=agent_type,
                        error=str(e),
                    )
                    raise
                except Exception as e:  # noqa: BLE001 - 除不可重试外统一进入重试/降级
                    last_error = e
                    if attempt < MAX_RETRIES:
                        delay = RETRY_DELAYS[attempt]
                        logger.warning(
                            "retry.attempt_failed",
                            agent_type=agent_type,
                            attempt=attempt + 1,
                            max_retries=MAX_RETRIES,
                            delay=delay,
                            error=str(e),
                        )
                        await asyncio.sleep(delay)
                    else:
                        logger.error(
                            "retry.all_attempts_failed",
                            agent_type=agent_type,
                            error=str(e),
                        )

            # ── 第二层：Agent 级降级 ──────────────────────
            try:
                fallback_result = await AgentFallbackHandler.handle(
                    agent_type=agent_type,
                    original_error=last_error,
                )
                logger.info("retry.fallback_succeeded", agent_type=agent_type)
                return fallback_result
            except Exception as fallback_error:  # noqa: BLE001
                logger.error(
                    "retry.fallback_failed",
                    agent_type=agent_type,
                    error=str(fallback_error),
                )

            # ── 第三层：系统级兜底 ────────────────────────
            logger.error(
                "retry.system_fallback",
                agent_type=agent_type,
                original_error=str(last_error),
            )
            return _system_fallback_response(agent_type)

        return wrapper

    return decorator


class AgentFallbackHandler:
    """第二层降级：各 Agent 的专项降级策略（尽量保留核心功能，退化为更简单的实现）。"""

    @classmethod
    async def handle(cls, agent_type: str, original_error: Optional[Exception]) -> Any:
        """根据 agent_type 选择对应的降级策略。"""
        fallback_map = {
            "architect": cls._architect_fallback,
            "material_smith": cls._material_smith_fallback,
            "critic": cls._critic_fallback,
            "intent": cls._intent_fallback,
            "intake": cls._intake_fallback,
            "diagnostician": cls._diagnostician_fallback,
            "examiner": cls._examiner_fallback,
            "replanner": cls._replanner_fallback,
        }
        handler = fallback_map.get(agent_type)
        if handler:
            return await handler()
        raise original_error if original_error is not None else RuntimeError("unknown error")

    @classmethod
    async def _architect_fallback(cls) -> dict:
        """拆靶图降级：模型不可用，返回空靶图 + 明确标记（由上层决定是否入库）。"""
        logger.info("fallback.architect_service_unavailable")
        return {
            "fallback_used": True,
            "graph": None,
            "status": "failed",
            "error": "⚠️ 靶图生成服务暂时不可用，请稍后重试。",
        }

    @classmethod
    async def _material_smith_fallback(cls) -> dict:
        """产材料降级：模型不可用，返回空材料列表 + 明确标记。"""
        logger.info("fallback.material_smith_service_unavailable")
        return {
            "fallback_used": True,
            "materials": [],
            "degraded_count": 0,
            "error": "⚠️ 材料生成服务暂时不可用，请稍后重试。",
        }

    @classmethod
    async def _critic_fallback(cls) -> dict:
        """语义评审降级：评审不可用，一律判不通过（宁可不交付，不可误放行）。"""
        logger.info("fallback.critic_service_unavailable")
        return {
            "fallback_used": True,
            "critic_report": {
                "scores": {},
                "issues": [{"rule": "C0", "code": "critic_unavailable", "message": "评审服务不可用"}],
                "passed": False,
            },
        }

    @classmethod
    async def _intent_fallback(cls) -> dict:
        """意图识别降级：无法判断意图时默认走全链路 pipeline。"""
        logger.info("fallback.intent_default_pipeline")
        return {
            "fallback_used": True,
            "intent": "full_pipeline",
        }

    @classmethod
    async def _intake_fallback(cls) -> dict:
        """学情采集降级：抽取不可用，回落一般新手先验画像（由 run_intake 组装 profile）。"""
        logger.info("fallback.intake_default_prior")
        return {
            "fallback_used": True,
            "profile": None,
            "status": "fallback",
        }

    @classmethod
    async def _diagnostician_fallback(cls) -> dict:
        """学况诊断降级：诊断不可用，七项诊断回落一般新手先验（由 run_diagnostician 组装）。"""
        logger.info("fallback.diagnostician_default_prior")
        return {
            "fallback_used": True,
            "items": [],
            "status": "fallback",
        }

    @classmethod
    async def _examiner_fallback(cls) -> dict:
        """验证降级：出题/判分不可用，返回 pending 报告（不能把未验证当学会）。"""
        logger.info("fallback.examiner_pending_report")
        return {
            "fallback_used": True,
            "items": [],
            "status": "fallback",
        }

    @classmethod
    async def _replanner_fallback(cls) -> dict:
        """复诊降级：失败归类不可用，由 run_replanner 走规则兜底分类（默认记言待学）。"""
        logger.info("fallback.replanner_rule_classify")
        return {
            "fallback_used": True,
            "failure_items": [],
            "status": "fallback",
        }


def _system_fallback_response(agent_type: str) -> dict:
    """第三层系统级兜底：友好提示，保证调用方始终收到响应结构。"""
    return {
        "fallback_used": True,
        "system_fallback": True,
        "agent_type": agent_type,
        "error": "系统暂时繁忙，请稍后重试。",
    }
```


#### `backend/core/security.py`

> 类型 `py` ｜ 大小 1.5KB ｜ 行数 43

```python
# backend/core/security.py
# 安全工具：bcrypt 密码哈希 与 JWT 令牌签发（认证与依赖注入共用）。

from datetime import datetime, timedelta, timezone

import bcrypt as _bcrypt_mod
import types as _types
from jose import jwt

# 兼容性补丁：passlib 1.7.4 要读 bcrypt.__about__.__version__，而 bcrypt>=4 删了它
if not hasattr(_bcrypt_mod, "__about__"):
    _bcrypt_mod.__about__ = _types.SimpleNamespace(  # type: ignore[attr-defined]
        __version__=getattr(_bcrypt_mod, "__version__", "4.x")
    )

from passlib.context import CryptContext  # noqa: E402

from backend.config import get_settings  # noqa: E402

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """bcrypt 哈希（绝不存明文密码）。"""
    return str(pwd_context.hash(password))


def verify_password(password: str, password_hash: str) -> bool:
    """校验明文密码与哈希是否匹配。"""
    return bool(pwd_context.verify(password, password_hash))


def create_access_token(data: dict, expires_minutes: int | None = None) -> str:
    """把身份信息 + 过期时间打包，用密钥签名成 JWT 字符串。"""
    settings = get_settings()
    if expires_minutes is None:
        expires_minutes = settings.jwt_access_token_expire_minutes
    payload = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes)
    payload["exp"] = expire
    return str(
        jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    )
```


### 目录 `backend/db`——数据访问：数据库连接、会话、CRUD 封装


#### `backend/db/chat_store.py`

> 类型 `py` ｜ 大小 5.8KB ｜ 行数 172

```python
# backend/db/chat_store.py
# 对话历史落库（D2）：chat_messages 逐条消息 + chat_sessions 会话元数据/摘要 UPSERT。

import json
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.logger import get_logger

logger = get_logger(__name__)


async def save_chat_turn(
    db: AsyncSession,
    *,
    thread_id: str,
    session_id: str,
    user_message: str,
    assistant_message: str,
    tenant_id: str = "tenant_default",
    user_id: str | None = None,
    label: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> int:
    """写入一轮对话（user + assistant 两条消息）并 UPSERT chat_sessions，返回最新 turn_count。

    用 clock_timestamp() 作为 created_at：同一事务内两条消息也有先后之分，排序可靠。
    """
    meta_json = json.dumps(metadata, ensure_ascii=False) if metadata else None
    for role, content in (("user", user_message), ("assistant", assistant_message)):
        await db.execute(
            text(
                "INSERT INTO chat_messages "
                "(tenant_id, thread_id, role, content, label, metadata, created_at) "
                "VALUES (:tenant_id, :thread_id, :role, :content, :label, "
                " CAST(:metadata AS JSONB), clock_timestamp())"
            ),
            {
                "tenant_id": tenant_id,
                "thread_id": thread_id,
                "role": role,
                "content": content,
                "label": label,
                "metadata": meta_json,
            },
        )

    row = (
        await db.execute(
            text(
                "INSERT INTO chat_sessions "
                "(tenant_id, user_id, session_id, thread_id, turn_count, last_label) "
                "VALUES (:tenant_id, CAST(:user_id AS UUID), :session_id, :thread_id, 1, :last_label) "
                "ON CONFLICT (thread_id) DO UPDATE "
                "SET turn_count = chat_sessions.turn_count + 1, "
                "    last_label = EXCLUDED.last_label, "
                "    updated_at = NOW() "
                "RETURNING turn_count"
            ),
            {
                "tenant_id": tenant_id,
                "user_id": user_id,
                "session_id": session_id,
                "thread_id": thread_id,
                "last_label": label,
            },
        )
    ).fetchone()
    turn_count = int(row.turn_count) if row is not None else 0
    logger.info(
        "chat_store.turn_saved", thread_id=thread_id, turn_count=turn_count, label=label
    )
    return turn_count


async def save_chat_summary(
    db: AsyncSession,
    *,
    thread_id: str,
    session_id: str,
    summary: str,
    tenant_id: str = "tenant_default",
    user_id: str | None = None,
) -> None:
    """UPSERT 会话摘要（摘要压缩产生的新摘要，会话不存在时补建一行）。"""
    await db.execute(
        text(
            "INSERT INTO chat_sessions "
            "(tenant_id, user_id, session_id, thread_id, summary) "
            "VALUES (:tenant_id, CAST(:user_id AS UUID), :session_id, :thread_id, :summary) "
            "ON CONFLICT (thread_id) DO UPDATE "
            "SET summary = EXCLUDED.summary, updated_at = NOW()"
        ),
        {
            "tenant_id": tenant_id,
            "user_id": user_id,
            "session_id": session_id,
            "thread_id": thread_id,
            "summary": summary,
        },
    )
    logger.info("chat_store.summary_saved", thread_id=thread_id, length=len(summary))


def _iso(value: Any) -> str:
    return value.isoformat() if hasattr(value, "isoformat") else str(value)


async def list_chat_messages(
    db: AsyncSession, thread_id: str, *, limit: int = 50
) -> list[dict[str, Any]]:
    """按时间正序返回某会话最近 limit 条消息（user 在前、assistant 在后）。"""
    rows = (
        await db.execute(
            text(
                "SELECT role, content, label, metadata, created_at FROM ("
                "  SELECT role, content, label, metadata, created_at,"
                "         CASE WHEN role = 'user' THEN 0 ELSE 1 END AS role_order"
                "  FROM chat_messages WHERE thread_id = :thread_id"
                "  ORDER BY created_at DESC,"
                "           CASE WHEN role = 'user' THEN 1 ELSE 0 END DESC, id DESC"
                "  LIMIT :limit"
                ") AS recent ORDER BY created_at ASC, role_order ASC"
            ),
            {"thread_id": thread_id, "limit": limit},
        )
    ).fetchall()
    items: list[dict[str, Any]] = []
    for row in rows:
        meta = row.metadata
        if isinstance(meta, str):
            try:
                meta = json.loads(meta)
            except json.JSONDecodeError:
                meta = None
        items.append(
            {
                "role": row.role,
                "content": row.content,
                "label": row.label,
                "metadata": meta,
                "created_at": _iso(row.created_at),
            }
        )
    return items


async def get_chat_session(db: AsyncSession, thread_id: str) -> dict[str, Any] | None:
    """按 thread_id 读取会话元数据（摘要 / 轮数 / 最近路由 label）。"""
    row = (
        await db.execute(
            text(
                "SELECT session_id, thread_id, summary, turn_count, last_label, "
                "       created_at, updated_at "
                "FROM chat_sessions WHERE thread_id = :thread_id"
            ),
            {"thread_id": thread_id},
        )
    ).fetchone()
    if row is None:
        return None
    return {
        "session_id": row.session_id,
        "thread_id": row.thread_id,
        "summary": row.summary,
        "turn_count": int(row.turn_count or 0),
        "last_label": row.last_label,
        "created_at": _iso(row.created_at),
        "updated_at": _iso(row.updated_at),
    }
```


#### `backend/db/learning_store.py`

> 类型 `py` ｜ 大小 15.3KB ｜ 行数 414

```python
# backend/db/learning_store.py
# H3/H4 持久层：
#   learner_knowledge —— 跨会话「知识结构库」（子模型 mastery、系统初稿/学习者表述、验证历史）
#   learning_sessions —— 学习会话（断点续学：子模型/阶段游标、五步循环状态、failure_history）

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _valid_uuid(value: Any) -> str | None:
    try:
        return str(uuid.UUID(str(value)))
    except Exception:  # noqa: BLE001
        return None


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


def _system_draft(sub: dict[str, Any]) -> dict[str, str]:
    """由 Architect 靶图子模型派生「系统初稿」三表述（仅脚手架，学习者表述由学习者自己写）。"""
    in_space = sub.get("input_space") or {}
    out_space = sub.get("output_space") or {}
    concept = str(out_space.get("concept") or sub.get("name") or sub.get("id") or "").strip()
    signals = [s for s in (in_space.get("signal") or []) if isinstance(s, str) and s.strip()]
    negatives = [n for n in (out_space.get("negative") or []) if isinstance(n, str) and n.strip()]
    input_intro = str(in_space.get("notes") or "").strip() or "；".join(signals)
    output_intro = concept
    if negatives:
        output_intro = f"{concept}（区别于：{'、'.join(negatives)}）"
    if sub.get("model_type") == "associative":
        mapping_rule = f"关系类型：{sub.get('relation_type') or '未指定'}"
        mediators = [m for m in (sub.get("mediators") or []) if isinstance(m, str) and m.strip()]
        if mediators:
            mapping_rule += f"；中介变量：{'、'.join(mediators)}"
    else:
        mapping_rule = (
            f"判别固定格式：满足共有属性则归为 {concept}，否则归为非 {concept}"
        )
        contrast = [c for c in (sub.get("contrast_set") or []) if isinstance(c, str) and c.strip()]
        if contrast:
            mapping_rule += f"；对比例：{'、'.join(contrast)}"
    return {
        "input_intro": input_intro,
        "output_intro": output_intro,
        "mapping_rule": mapping_rule,
    }


def _knowledge_row(row: Any) -> dict[str, Any]:
    f = row.formulations if isinstance(row.formulations, dict) else {}
    f = dict(f)
    f.setdefault("system_draft", {})
    f.setdefault("learner", {})
    return {
        "id": str(row.id),
        "knowledge": row.knowledge,
        "knowledge_kind": row.knowledge_kind,
        "submodel_id": row.submodel_id,
        "submodel_name": row.submodel_name,
        "model_type": row.model_type,
        "mastery_level": round(float(row.mastery_level or 0.0), 4),
        "mastery_evidence": row.mastery_evidence or [],
        "formulations": f,
        "source_graph": row.source_graph,
        "history": row.history or [],
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


async def sync_knowledge_from_graph(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str,
    graph: dict[str, Any],
    knowledge_kind: str = "knowledge",
) -> int:
    """把 Architect 靶图逐子模型写入知识结构库（系统初稿脚手架；保留已有学习者表述）。"""
    uid = _valid_uuid(user_id)
    knowledge = str(knowledge or "").strip()
    if not uid or not knowledge or not isinstance(graph, dict):
        return 0
    subs = [s for s in (graph.get("submodels") or []) if isinstance(s, dict) and s.get("id")]
    count = 0
    for sub in subs:
        sid = str(sub["id"])
        draft = _system_draft(sub)
        formulations = {"system_draft": draft, "learner": {}}
        await db.execute(
            text(
                "INSERT INTO learner_knowledge "
                "(tenant_id, user_id, knowledge, knowledge_kind, submodel_id, submodel_name, "
                " model_type, formulations, source_graph, updated_at) "
                "VALUES (:tid, CAST(:uid AS UUID), :knowledge, :kind, :sid, :name, :mtype, "
                " CAST(:formulations AS JSONB), CAST(:graph AS JSONB), NOW()) "
                "ON CONFLICT (tenant_id, user_id, knowledge, submodel_id) DO UPDATE SET "
                " knowledge_kind = EXCLUDED.knowledge_kind, "
                " submodel_name = EXCLUDED.submodel_name, "
                " model_type = EXCLUDED.model_type, "
                " formulations = jsonb_set(EXCLUDED.formulations, '{learner}', "
                "   COALESCE(learner_knowledge.formulations->'learner', '{}'::jsonb), true), "
                " source_graph = EXCLUDED.source_graph, "
                " updated_at = NOW()"
            ),
            {
                "tid": tenant_id,
                "uid": uid,
                "knowledge": knowledge,
                "kind": knowledge_kind or "knowledge",
                "sid": sid,
                "name": sub.get("name"),
                "mtype": sub.get("model_type"),
                "formulations": _json(formulations),
                "graph": _json(graph),
            },
        )
        count += 1
    return count


async def record_verification_mastery(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str,
    graph: dict[str, Any],
    verification: dict[str, Any],
    round_no: int | None = None,
) -> int:
    """把验证结果写回知识结构库的 mastery 字段（真正用上 mastery）与历史。"""
    uid = _valid_uuid(user_id)
    knowledge = str(knowledge or "").strip()
    if not uid or not knowledge or not isinstance(graph, dict):
        return 0
    await sync_knowledge_from_graph(
        db,
        user_id=uid,
        tenant_id=tenant_id,
        knowledge=knowledge,
        graph=graph,
        knowledge_kind=str((verification or {}).get("knowledge_kind") or "knowledge"),
    )
    items = {
        str(i.get("submodel_id")): i
        for i in (verification or {}).get("items") or []
        if isinstance(i, dict)
    }
    passed = {str(s) for s in (verification or {}).get("passed_submodels") or []}
    level = (verification or {}).get("generalization_level") or "pending"
    failure_tags = (verification or {}).get("failure_tags") or []
    updated = 0
    for sub in graph.get("submodels") or []:
        if not isinstance(sub, dict) or not sub.get("id"):
            continue
        sid = str(sub["id"])
        item = items.get(sid) or {}
        score = item.get("score")
        if isinstance(score, bool) or not isinstance(score, (int, float)):
            continue  # 未判分不动 mastery（不把未验证当学会）
        mastery = max(0.0, min(1.0, float(score)))
        ev = [
            {
                "type": "verification",
                "round": round_no,
                "score": mastery,
                "passed": sid in passed,
                "kind": item.get("kind"),
                "generalization_level": level,
                "failure_tags": failure_tags,
                "at": _now(),
            }
        ]
        await db.execute(
            text(
                "UPDATE learner_knowledge SET "
                " mastery_level = :mastery, "
                " mastery_evidence = COALESCE(mastery_evidence, '[]'::jsonb) || CAST(:ev AS JSONB), "
                " history = COALESCE(history, '[]'::jsonb) || CAST(:ev AS JSONB), "
                " updated_at = NOW() "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
                " AND knowledge = :knowledge AND submodel_id = :sid"
            ),
            {
                "mastery": mastery,
                "ev": _json(ev),
                "tid": tenant_id,
                "uid": uid,
                "knowledge": knowledge,
                "sid": sid,
            },
        )
        updated += 1
    return updated


async def save_learner_formulation(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str,
    submodel_id: str,
    input_intro: str = "",
    output_intro: str = "",
    mapping_rule: str = "",
    submodel_name: str | None = None,
    model_type: str | None = None,
) -> dict[str, Any] | None:
    """保存学习者自己总结的靶图三表述（与系统初稿分开存放）。"""
    uid = _valid_uuid(user_id)
    knowledge = str(knowledge or "").strip()
    sid = str(submodel_id or "").strip()
    if not uid or not knowledge or not sid:
        return None
    row = (
        await db.execute(
            text(
                "SELECT formulations FROM learner_knowledge "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
                " AND knowledge = :knowledge AND submodel_id = :sid"
            ),
            {"tid": tenant_id, "uid": uid, "knowledge": knowledge, "sid": sid},
        )
    ).fetchone()
    existing = row.formulations if row is not None and isinstance(row.formulations, dict) else {}
    formulations = dict(existing or {})
    formulations.setdefault("system_draft", {})
    formulations["learner"] = {
        "input_intro": str(input_intro or ""),
        "output_intro": str(output_intro or ""),
        "mapping_rule": str(mapping_rule or ""),
        "updated_at": _now(),
    }
    res = (
        await db.execute(
            text(
                "INSERT INTO learner_knowledge "
                "(tenant_id, user_id, knowledge, knowledge_kind, submodel_id, submodel_name, "
                " model_type, formulations, updated_at) "
                "VALUES (:tid, CAST(:uid AS UUID), :knowledge, 'knowledge', :sid, :name, :mtype, "
                " CAST(:formulations AS JSONB), NOW()) "
                "ON CONFLICT (tenant_id, user_id, knowledge, submodel_id) DO UPDATE SET "
                " formulations = EXCLUDED.formulations, "
                " submodel_name = COALESCE(EXCLUDED.submodel_name, learner_knowledge.submodel_name), "
                " model_type = COALESCE(EXCLUDED.model_type, learner_knowledge.model_type), "
                " updated_at = NOW() "
                "RETURNING *"
            ),
            {
                "tid": tenant_id,
                "uid": uid,
                "knowledge": knowledge,
                "sid": sid,
                "name": submodel_name,
                "mtype": model_type,
                "formulations": _json(formulations),
            },
        )
    ).fetchone()
    return _knowledge_row(res) if res is not None else None


async def list_knowledge_structure(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    knowledge: str | None = None,
) -> list[dict[str, Any]]:
    uid = _valid_uuid(user_id)
    if not uid:
        return []
    sql = (
        "SELECT * FROM learner_knowledge "
        "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
    )
    params: dict[str, Any] = {"tid": tenant_id, "uid": uid}
    if knowledge:
        sql += "AND knowledge = :knowledge "
        params["knowledge"] = knowledge
    sql += "ORDER BY knowledge, submodel_id"
    rows = (await db.execute(text(sql), params)).fetchall()
    return [_knowledge_row(r) for r in rows]


async def upsert_learning_session(
    db: AsyncSession,
    *,
    user_id: str,
    tenant_id: str,
    session_id: str,
    state: dict[str, Any],
) -> dict[str, Any]:
    """保存/更新学习会话状态（断点续学）。"""
    uid = _valid_uuid(user_id)
    if not uid:
        return {**state, "session_id": session_id, "updated_at": _now()}
    row = (
        await db.execute(
            text(
                "INSERT INTO learning_sessions "
                "(tenant_id, user_id, session_id, knowledge, knowledge_kind, stage, phase, "
                " current_submodel_id, cursor, round_no, state, updated_at) "
                "VALUES (:tid, CAST(:uid AS UUID), :sid, :knowledge, :kind, :stage, :phase, "
                " :cid, :cursor, :round_no, CAST(:state AS JSONB), NOW()) "
                "ON CONFLICT (tenant_id, user_id, session_id) DO UPDATE SET "
                " knowledge = EXCLUDED.knowledge, knowledge_kind = EXCLUDED.knowledge_kind, "
                " stage = EXCLUDED.stage, phase = EXCLUDED.phase, "
                " current_submodel_id = EXCLUDED.current_submodel_id, cursor = EXCLUDED.cursor, "
                " round_no = EXCLUDED.round_no, state = EXCLUDED.state, updated_at = NOW() "
                "RETURNING created_at, updated_at"
            ),
            {
                "tid": tenant_id,
                "uid": uid,
                "sid": session_id,
                "knowledge": str(state.get("knowledge") or ""),
                "kind": str(state.get("knowledge_kind") or "knowledge"),
                "stage": str(state.get("stage") or "describe"),
                "phase": state.get("phase"),
                "cid": state.get("current_submodel_id"),
                "cursor": int(state.get("cursor") or 0),
                "round_no": int(state.get("round") or 1),
                "state": _json(state),
            },
        )
    ).fetchone()
    if row is None:
        return {**state, "session_id": session_id}
    return {
        **state,
        "session_id": session_id,
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


def _session_row(row: Any) -> dict[str, Any]:
    state = row.state if isinstance(row.state, dict) else {}
    return {
        **state,
        "session_id": row.session_id,
        "knowledge": row.knowledge,
        "knowledge_kind": row.knowledge_kind,
        "stage": row.stage,
        "phase": row.phase,
        "current_submodel_id": row.current_submodel_id,
        "cursor": int(row.cursor or 0),
        "round": int(row.round_no or 1),
        "created_at": row.created_at.isoformat() if row.created_at else None,
        "updated_at": row.updated_at.isoformat() if row.updated_at else None,
    }


async def fetch_learning_session(
    db: AsyncSession, *, user_id: str, tenant_id: str, session_id: str
) -> dict[str, Any] | None:
    uid = _valid_uuid(user_id)
    if not uid:
        return None
    row = (
        await db.execute(
            text(
                "SELECT * FROM learning_sessions "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) AND session_id = :sid"
            ),
            {"tid": tenant_id, "uid": uid, "sid": session_id},
        )
    ).fetchone()
    return _session_row(row) if row is not None else None


async def list_learning_sessions(
    db: AsyncSession, *, user_id: str, tenant_id: str, limit: int = 20
) -> list[dict[str, Any]]:
    uid = _valid_uuid(user_id)
    if not uid:
        return []
    rows = (
        await db.execute(
            text(
                "SELECT session_id, knowledge, stage, round_no, updated_at "
                "FROM learning_sessions "
                "WHERE tenant_id = :tid AND user_id = CAST(:uid AS UUID) "
                "ORDER BY updated_at DESC LIMIT :limit"
            ),
            {"tid": tenant_id, "uid": uid, "limit": max(1, min(int(limit), 100))},
        )
    ).fetchall()
    return [
        {
            "session_id": r.session_id,
            "knowledge": r.knowledge,
            "stage": r.stage,
            "round": int(r.round_no or 1),
            "updated_at": r.updated_at.isoformat() if r.updated_at else None,
        }
        for r in rows
    ]
```


#### `backend/db/migrations.py`

> 类型 `py` ｜ 大小 5.2KB ｜ 行数 132

```python
# backend/db/migrations.py
# 幂等的自动迁移补丁：全新库由 scripts/init_db.sql 一次建全，
# 已存在的库由本模块在应用启动时补齐增量字段/索引。
# 规矩：只增不毁（ADD / CREATE IF NOT EXISTS），严禁 DROP / TRUNCATE。

from sqlalchemy import text

from backend.core.logger import get_logger
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

# 所有补丁，按时间顺序追加。SQL 必须幂等（带 IF NOT EXISTS）
_MIGRATIONS: list[tuple[str, str]] = [
    (
        "pipeline_runs.duration_ms",
        "ALTER TABLE pipeline_runs ADD COLUMN IF NOT EXISTS duration_ms INT",
    ),
    (
        "pipeline_runs.error",
        "ALTER TABLE pipeline_runs ADD COLUMN IF NOT EXISTS error TEXT",
    ),
    (
        "idx_target_graphs_knowledge",
        "CREATE INDEX IF NOT EXISTS idx_target_graphs_knowledge "
        "ON target_graphs (knowledge)",
    ),
    (
        "idx_pipeline_runs_created_at",
        "CREATE INDEX IF NOT EXISTS idx_pipeline_runs_created_at "
        "ON pipeline_runs (created_at DESC)",
    ),
    (
        "chat_sessions.create",
        "CREATE TABLE IF NOT EXISTS chat_sessions ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " user_id UUID,"
        " session_id VARCHAR(128) NOT NULL,"
        " thread_id VARCHAR(256) NOT NULL UNIQUE,"
        " summary TEXT,"
        " turn_count INT NOT NULL DEFAULT 0,"
        " last_label VARCHAR(32),"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW())",
    ),
    (
        "chat_messages.create",
        "CREATE TABLE IF NOT EXISTS chat_messages ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " thread_id VARCHAR(256) NOT NULL,"
        " role VARCHAR(16) NOT NULL CHECK (role IN ('user', 'assistant')),"
        " content TEXT NOT NULL,"
        " label VARCHAR(32),"
        " metadata JSONB,"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW())",
    ),
    (
        "idx_chat_messages_thread",
        "CREATE INDEX IF NOT EXISTS idx_chat_messages_thread "
        "ON chat_messages (thread_id, created_at)",
    ),
    (
        "idx_chat_sessions_tenant_id",
        "CREATE INDEX IF NOT EXISTS idx_chat_sessions_tenant_id "
        "ON chat_sessions (tenant_id)",
    ),
    (
        "learner_knowledge.create",
        "CREATE TABLE IF NOT EXISTS learner_knowledge ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " user_id UUID NOT NULL,"
        " knowledge TEXT NOT NULL,"
        " knowledge_kind VARCHAR(16) NOT NULL DEFAULT 'knowledge',"
        " submodel_id VARCHAR(64) NOT NULL,"
        " submodel_name TEXT,"
        " model_type VARCHAR(32),"
        " mastery_level DOUBLE PRECISION NOT NULL DEFAULT 0,"
        " mastery_evidence JSONB NOT NULL DEFAULT '[]'::jsonb,"
        " formulations JSONB NOT NULL DEFAULT '{}'::jsonb,"
        " source_graph JSONB,"
        " history JSONB NOT NULL DEFAULT '[]'::jsonb,"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " UNIQUE (tenant_id, user_id, knowledge, submodel_id))",
    ),
    (
        "idx_learner_knowledge_user",
        "CREATE INDEX IF NOT EXISTS idx_learner_knowledge_user "
        "ON learner_knowledge (tenant_id, user_id, knowledge)",
    ),
    (
        "learning_sessions.create",
        "CREATE TABLE IF NOT EXISTS learning_sessions ("
        " id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),"
        " tenant_id VARCHAR(64) NOT NULL DEFAULT 'tenant_default',"
        " user_id UUID NOT NULL,"
        " session_id VARCHAR(128) NOT NULL,"
        " knowledge TEXT NOT NULL,"
        " knowledge_kind VARCHAR(16) NOT NULL DEFAULT 'knowledge',"
        " stage VARCHAR(32) NOT NULL DEFAULT 'describe',"
        " phase VARCHAR(32),"
        " current_submodel_id VARCHAR(64),"
        " cursor INT NOT NULL DEFAULT 0,"
        " round_no INT NOT NULL DEFAULT 1,"
        " state JSONB NOT NULL DEFAULT '{}'::jsonb,"
        " created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),"
        " UNIQUE (tenant_id, user_id, session_id))",
    ),
    (
        "idx_learning_sessions_user",
        "CREATE INDEX IF NOT EXISTS idx_learning_sessions_user "
        "ON learning_sessions (tenant_id, user_id, updated_at DESC)",
    ),
]


async def run_migrations() -> None:
    """应用启动时执行所有 Schema 补丁；单条失败只警告，不阻断启动。"""
    async with AsyncSessionLocal() as session:
        for desc, sql in _MIGRATIONS:
            try:
                await session.execute(text(sql))
                await session.commit()
            except Exception as e:  # noqa: BLE001 - 补丁失败不应阻断启动
                await session.rollback()
                if "already exists" not in str(e):
                    logger.warning("db.migration_failed", column=desc, error=str(e))
    logger.info("db.migrations_done", count=len(_MIGRATIONS))
```


#### `backend/db/pipeline_store.py`

> 类型 `py` ｜ 大小 4.6KB ｜ 行数 118

```python
# backend/db/pipeline_store.py
# 把全链路结果落库：target_graphs / material_sets / pipeline_runs 三张表。

import json
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

_RUN_STATUS_MAP = {
    "ok": "succeeded",
    "degraded": "degraded",
    "failed": "failed",
}


async def save_pipeline_result(
    db: AsyncSession,
    result: dict[str, Any],
    *,
    created_by: str | None = None,
    tenant_id: str = "tenant_default",
) -> dict[str, str | None]:
    """写入一条全链路结果，返回 {run_id, target_graph_id, material_set_id}。"""
    target_graph_id: str | None = None
    material_set_id: str | None = None

    graph = result.get("target_graph")
    if graph and result.get("target_graph_status") in ("ok", "degraded"):
        kc = graph.get("knowledge_class")
        if kc not in ("concept_only", "relation_with_context"):
            kc = None
        row = (
            await db.execute(
                text(
                    "INSERT INTO target_graphs "
                    "(tenant_id, knowledge, knowledge_class, status, graph, rule_issues, created_by) "
                    "VALUES (:tenant_id, :knowledge, :knowledge_class, 'draft', "
                    " CAST(:graph AS JSONB), CAST(:rule_issues AS JSONB), CAST(:created_by AS UUID)) "
                    "RETURNING id"
                ),
                {
                    "tenant_id": tenant_id,
                    "knowledge": result.get("knowledge") or "",
                    "knowledge_class": kc,
                    "graph": json.dumps(graph, ensure_ascii=False),
                    "rule_issues": json.dumps(
                        result.get("architect_issues") or [], ensure_ascii=False
                    ),
                    "created_by": created_by,
                },
            )
        ).fetchone()
        if row is not None:
            target_graph_id = str(row.id)

    materials = result.get("materials") or []
    if materials:
        row = (
            await db.execute(
                text(
                    "INSERT INTO material_sets "
                    "(tenant_id, target_graph_id, materials, critic_report, slot_count, "
                    " degraded_count, fully_valid, created_by) "
                    "VALUES (:tenant_id, CAST(:target_graph_id AS UUID), CAST(:materials AS JSONB), "
                    " CAST(:critic_report AS JSONB), :slot_count, :degraded_count, :fully_valid, "
                    " CAST(:created_by AS UUID)) "
                    "RETURNING id"
                ),
                {
                    "tenant_id": tenant_id,
                    "target_graph_id": target_graph_id,
                    "materials": json.dumps(materials, ensure_ascii=False),
                    "critic_report": json.dumps(
                        result.get("critic") or {}, ensure_ascii=False
                    ),
                    "slot_count": int(result.get("slot_count") or 0),
                    "degraded_count": int(result.get("degraded_count") or 0),
                    "fully_valid": bool(result.get("fully_valid")),
                    "created_by": created_by,
                },
            )
        ).fetchone()
        if row is not None:
            material_set_id = str(row.id)

    status = _RUN_STATUS_MAP.get(str(result.get("status")), "failed")
    run_row = (
        await db.execute(
            text(
                "INSERT INTO pipeline_runs "
                "(tenant_id, knowledge, target_graph_id, material_set_id, status, fully_valid, "
                " duration_ms, error, created_by, finished_at) "
                "VALUES (:tenant_id, :knowledge, CAST(:target_graph_id AS UUID), "
                " CAST(:material_set_id AS UUID), :status, :fully_valid, :duration_ms, "
                " :error, CAST(:created_by AS UUID), NOW()) "
                "RETURNING id"
            ),
            {
                "tenant_id": tenant_id,
                "knowledge": result.get("knowledge") or "",
                "target_graph_id": target_graph_id,
                "material_set_id": material_set_id,
                "status": status,
                "fully_valid": bool(result.get("fully_valid")),
                "duration_ms": int(result.get("duration_ms") or 0),
                "error": result.get("error"),
                "created_by": created_by,
            },
        )
    ).fetchone()
    if run_row is None:
        raise RuntimeError("pipeline_runs 写入失败")
    return {
        "run_id": str(run_row.id),
        "target_graph_id": target_graph_id,
        "material_set_id": material_set_id,
    }
```


#### `backend/db/seed.py`

> 类型 `py` ｜ 大小 1.6KB ｜ 行数 43

```python
# backend/db/seed.py
# 灌入测试账号（幂等）：learner / teacher / admin。
# 由 scripts/seed_data.py 入口调用，测试也可直接 import seed_users()。

from sqlalchemy import text

from backend.core.logger import get_logger
from backend.core.security import hash_password
from backend.dependencies import AsyncSessionLocal

logger = get_logger(__name__)

SEED_USERS = [
    ("learner", "learner@example.com", "Learner@123456", "learner"),
    ("teacher", "teacher@example.com", "Teacher@123456", "teacher"),
    ("admin", "admin@example.com", "Admin@123456", "admin"),
]


async def seed_users() -> int:
    """插入测试账号（已存在则跳过），返回新增条数。"""
    inserted = 0
    async with AsyncSessionLocal() as session:
        for username, email, password, role in SEED_USERS:
            result = await session.execute(
                text(
                    "INSERT INTO users (tenant_id, username, email, password_hash, role) "
                    "VALUES (:tenant_id, :username, :email, :password_hash, :role) "
                    "ON CONFLICT (tenant_id, email) DO NOTHING RETURNING id"
                ),
                {
                    "tenant_id": "tenant_default",
                    "username": username,
                    "email": email,
                    "password_hash": hash_password(password),
                    "role": role,
                },
            )
            if result.fetchone() is not None:
                inserted += 1
        await session.commit()
    logger.info("db.seed_users_done", inserted=inserted)
    return inserted
```


### 目录 `backend/mcp`


#### `backend/mcp/__init__.py`

> 类型 `py` ｜ 大小 0.1KB ｜ 行数 2

```python
# backend/mcp/__init__.py
# MCP 工具层包：学诊靶图检索 Server + 规则校验 Server + 通用 JSON-RPC Client。
```


#### `backend/mcp/client.py`

> 类型 `py` ｜ 大小 3.6KB ｜ 行数 109

```python
# backend/mcp/client.py
# 通用 MCP Client：JSON-RPC 2.0 over HTTP（stateless Streamable HTTP）。
# Agent 节点 / 脚本通过 call_mcp_tool 调 MCP Server，无需关心协议细节。

import json
from typing import Any

import httpx

from backend.core.logger import get_logger

logger = get_logger(__name__)

# json_response=True 的 Server 要求客户端声明 Accept: application/json
_MCP_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
}


async def call_mcp_tool(
    server_url: str,
    tool_name: str,
    arguments: dict[str, Any],
    timeout: float = 30.0,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> Any:
    """调用 stateless MCP Server 的单个工具。

    Args:
        server_url: MCP Server 基础 URL，如 "http://localhost:8000/mcp/rules"
        tool_name:  工具名称，与 @mcp.tool() 注册名一致
        arguments:  工具参数字典
        timeout:    请求超时（秒）
        transport:  可选 httpx transport（测试注入 MockTransport 用）

    Returns:
        工具返回值（JSON 反序列化后的 Python 对象）

    Raises:
        httpx.HTTPStatusError:   Server 返回 4xx/5xx
        ValueError:              JSON-RPC 错误（工具内部异常）
        httpx.TimeoutException:  请求超时
    """
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {"name": tool_name, "arguments": arguments},
    }
    # trust_env=False：本地 MCP 调用不走系统代理（与 LLMFactory 的 httpx 客户端约定一致）
    async with httpx.AsyncClient(
        timeout=timeout, trust_env=False, transport=transport
    ) as client:
        resp = await client.post(f"{server_url}/mcp", json=payload, headers=_MCP_HEADERS)
        resp.raise_for_status()

    data = resp.json()
    if "error" in data:  # JSON-RPC 错误信封
        raise ValueError(
            f"MCP tool '{tool_name}' error: "
            f"{data['error'].get('message', str(data['error']))}"
        )

    # FastMCP 对 list[dict] 的序列化行为因版本而异：
    #   ① 每个 dict 单独放进一个 TextContent；② 整个列表序列化成一个 TextContent。
    # 必须遍历所有 content 条目，不能只取 content[0]。
    content = data.get("result", {}).get("content", [])
    if not content:
        return []

    items: list[Any] = []
    for item in content:
        if not isinstance(item, dict):
            continue
        text = item.get("text", "")
        if not text:
            continue
        try:
            parsed = json.loads(text)
        except (json.JSONDecodeError, TypeError):
            parsed = text
        if isinstance(parsed, list):
            return parsed
        items.append(parsed)
    if len(items) == 1:  # 单个 dict / 标量结果解包返回本体
        return items[0]
    return items if items else content


async def list_mcp_tools(
    server_url: str,
    timeout: float = 10.0,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
) -> list[dict]:
    """列出 MCP Server 提供的所有工具（调试 / 验证用）。

    Returns:
        工具列表，每项含 name / description / inputSchema
    """
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    async with httpx.AsyncClient(
        timeout=timeout, trust_env=False, transport=transport
    ) as client:
        resp = await client.post(f"{server_url}/mcp", json=payload, headers=_MCP_HEADERS)
        resp.raise_for_status()
    return resp.json().get("result", {}).get("tools", [])
```


#### `backend/mcp/graph_search_server.py`

> 类型 `py` ｜ 大小 3.2KB ｜ 行数 98

```python
# backend/mcp/graph_search_server.py
# 学诊靶图库 MCP Server（对标课件 5.10 的 knowledge_base_server）：
#   把「已生成的渐构靶图」以标准 MCP 工具暴露给任意 MCP Client（教师端 / 其他 Agent / Claude Desktop）。
#   工具：search_target_graphs —— 按知识点关键词检索 PostgreSQL target_graphs 表。

import json
from typing import Any

from mcp.server.fastmcp import FastMCP

from backend.core.logger import get_logger

logger = get_logger(__name__)

mcp = FastMCP(
    name="LearningDiagnoser-GraphSearch",
    stateless_http=True,
    json_response=True,
)


def _maybe_json(value: Any) -> Any:
    """JSONB 列在 asyncpg 下可能以 str 或 dict 返回，统一成 Python 对象。"""
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


@mcp.tool()
async def search_target_graphs(
    query: str,
    tenant_id: str = "tenant_default",
    top_k: int = 3,
) -> list[dict]:
    """搜索已生成的渐构靶图（按知识点关键词模糊匹配，最新优先）。

    Args:
        query:     待学知识点关键词（中文或英文）
        tenant_id: 租户标识（数据隔离，默认 tenant_default）
        top_k:     返回条数上限（默认 3，最多 20）

    Returns:
        List of target graphs, each with:
        - id:              靶图 UUID
        - knowledge:       待学知识点
        - knowledge_class: concept_only / relation_with_context
        - status:          draft / confirmed / retired
        - graph:           完整 TargetGraph JSON
        - created_at:      生成时间（ISO 字符串）
    """
    from sqlalchemy import text

    from backend.dependencies import AsyncSessionLocal

    top_k = max(1, min(int(top_k or 3), 20))
    kw = f"%{(query or '').strip()}%"
    async with AsyncSessionLocal() as s:
        rows = (
            await s.execute(
                text(
                    "SELECT id, knowledge, knowledge_class, status, graph, created_at "
                    "FROM target_graphs "
                    "WHERE tenant_id = :tenant_id AND knowledge ILIKE :kw "
                    "ORDER BY created_at DESC LIMIT :top_k"
                ),
                {"tenant_id": tenant_id, "kw": kw, "top_k": top_k},
            )
        ).fetchall()

    result = [
        {
            "id": str(r.id),
            "knowledge": r.knowledge,
            "knowledge_class": r.knowledge_class,
            "status": r.status,
            "graph": _maybe_json(r.graph),
            "created_at": r.created_at.isoformat()
            if hasattr(r.created_at, "isoformat")
            else str(r.created_at),
        }
        for r in rows
    ]
    logger.info("graph_search_mcp.search_done", query=query[:50], hits=len(result))
    return result


# ── 独立运行入口（python backend/mcp/graph_search_server.py）────────────────
if __name__ == "__main__":
    import os

    import uvicorn

    port = int(os.getenv("GRAPH_SEARCH_MCP_SERVER_PORT", "8001"))
    print(f"Graph Search MCP Server → http://localhost:{port}/mcp")
    uvicorn.run(mcp.streamable_http_app(), host="0.0.0.0", port=port)
```


#### `backend/mcp/rule_check_server.py`

> 类型 `py` ｜ 大小 2.6KB ｜ 行数 75

```python
# backend/mcp/rule_check_server.py
# 学诊规则校验 MCP Server（对标课件 5.10 的 web_search_server 定位：第二个工具 Server）：
#   把零 Token 的纯函数规则闸（R0–R7 靶图校验 / M1–M8 材料校验）以 MCP 工具暴露，
#   任意 MCP Client 可离线校验任意靶图 / 整组材料 JSON。

from dataclasses import asdict
from typing import Any

from mcp.server.fastmcp import FastMCP

from backend.core.logger import get_logger
from backend.rules.issue import Issue
from backend.rules.material_rules import validate_materials as _validate_materials
from backend.rules.target_graph_rules import validate_target_graph as _validate_target_graph

logger = get_logger(__name__)

mcp = FastMCP(
    name="LearningDiagnoser-RuleCheck",
    stateless_http=True,
    json_response=True,
)


def _issues_payload(issues: list[Issue]) -> dict[str, Any]:
    return {
        "valid": not issues,
        "issue_count": len(issues),
        "issues": [asdict(i) for i in issues],
    }


@mcp.tool()
async def validate_target_graph(graph: dict) -> dict:
    """校验渐构靶图是否通过 R0–R7 规则闸（零 Token 纯函数，不调 LLM）。

    Args:
        graph: 渐构靶图 JSON（含 knowledge_class / submodels / deps / entry / exit）

    Returns:
        {valid: bool, issue_count: int, issues: [{rule, code, path, message}, ...]}
    """
    issues = _validate_target_graph(graph if isinstance(graph, dict) else {})
    logger.info("rule_check_mcp.validate_graph", valid=not issues, issues=len(issues))
    return _issues_payload(issues)


@mcp.tool()
async def validate_materials(graph: dict, materials: list) -> dict:
    """校验整组学习材料是否通过 M1–M8 规则闸（类型齐全 / 数量下限 / 因果 / 对比 / 去重等）。

    Args:
        graph:     渐构靶图 JSON
        materials: 学习材料 JSON 数组

    Returns:
        {valid: bool, issue_count: int, issues: [{rule, code, path, message}, ...]}
    """
    issues = _validate_materials(
        graph if isinstance(graph, dict) else {},
        materials if isinstance(materials, list) else [],
    )
    logger.info("rule_check_mcp.validate_materials", valid=not issues, issues=len(issues))
    return _issues_payload(issues)


# ── 独立运行入口（python backend/mcp/rule_check_server.py）──────────────────
if __name__ == "__main__":
    import os

    import uvicorn

    port = int(os.getenv("RULE_CHECK_MCP_SERVER_PORT", "8002"))
    print(f"Rule Check MCP Server → http://localhost:{port}/mcp")
    uvicorn.run(mcp.streamable_http_app(), host="0.0.0.0", port=port)
```


### 目录 `backend/rules`


#### `backend/rules/issue.py`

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


#### `backend/rules/material.py`

> 类型 `py` ｜ 大小 0.9KB ｜ 行数 25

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
    # 仅 verify 验证材料使用：与 Examiner 共用，在「制定材料」阶段就设计好验证要素
    expected_answer: str = ""
    reasoning: str = ""
    kind: str | None = None
```


#### `backend/rules/material_rules.py`

> 类型 `py` ｜ 大小 6.2KB ｜ 行数 146

```python
"""材料校验器：M1–M8。单条材料用 validate_material，整组用 validate_materials。"""
from __future__ import annotations

from typing import Any

from backend.rules.issue import Issue, issue as _issue
from backend.rules.target_graph_rules import check_factor_binding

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


#### `backend/rules/target_graph_rules.py`

> 类型 `py` ｜ 大小 11.9KB ｜ 行数 274

```python
"""M0 靶图校验器：R0–R7 纯函数，无 IO、无 LLM、无全局状态。"""
from __future__ import annotations

from typing import Any, Callable

# Issue / issue 定义在 schema 层，此处 re-export，从本模块导入 Issue 的旧用法保持不变
from backend.rules.issue import Issue, issue as _issue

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


### 目录 `legacy/scripts`——脚本：部署、初始化、运维脚本


#### `legacy/scripts/_diag_runs.py`

> 类型 `py` ｜ 大小 0.7KB ｜ 行数 13

```python
"""临时：汇总 runs/ 里 8 条金标全链路落盘的 Critic 状态（看完删除）。"""
import json
from pathlib import Path

GOLD = ["gold_01", "gold_02", "gold_03", "gold_04", "gold_06", "gold_07", "gold_09", "gold_10"]
print(f"{'case':<9}{'fully_valid':<14}{'材料条数':<10}critic issues")
for cid in GOLD:
    d = Path("runs") / cid
    critic = json.loads((d / "critic.json").read_text(encoding="utf-8"))
    materials = json.loads((d / "materials.json").read_text(encoding="utf-8"))
    issues = critic.get("issues", [])
    rules = [f"{i.get('rule')}:{i.get('code')}" for i in issues] or "-"
    print(f"{cid:<9}{str(critic.get('fully_valid')):<14}{len(materials):<10}{rules}")
```


#### `legacy/scripts/_diag_smoke.py`

> 类型 `py` ｜ 大小 1.0KB ｜ 行数 23

```python
"""临时：冒烟产物材料侧检查——真实字段结构 + 分布 + 样例（看完删除）。"""
import json
from collections import Counter
from pathlib import Path

materials = json.loads((Path("runs/smoke_01") / "materials.json").read_text(encoding="utf-8"))

print("材料条数:", len(materials))
print("第一条材料的全部字段:", sorted(materials[0].keys()))
print()
print("第一条材料全文:")
print(json.dumps(materials[0], ensure_ascii=False, indent=2)[:600])
print()

# 用真实字段名统计分布
keys = materials[0].keys()
type_key = next((k for k in ("type", "material_type", "kind", "slot") if k in keys), None)
group_key = next((k for k in ("submodel_id", "submodel", "sm_id") if k in keys), None)
print(f"分组字段 = {group_key}，类型字段 = {type_key}")
if type_key and group_key:
    combo = Counter((m.get(group_key), m.get(type_key)) for m in materials)
    for (sid, t), n in sorted(combo.items(), key=str):
        print(f"  {sid} / {t}: {n}")
```


#### `legacy/scripts/backfill_eval.py`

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


#### `legacy/scripts/build_sample_runs.py`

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


#### `legacy/scripts/check_labels.py`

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


#### `legacy/scripts/demo_critic.py`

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


#### `legacy/scripts/demo_fully_valid.py`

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


#### `legacy/scripts/fill_labels.py`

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


#### `legacy/scripts/make_worksheet.py`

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


#### `legacy/scripts/run_architect_live.py`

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


#### `legacy/scripts/run_pipeline_live.py`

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


#### `legacy/scripts/sample_m0.py`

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


### 目录 `legacy/src/learningdiagnoser`


#### `legacy/src/learningdiagnoser/cli.py`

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


### 目录 `legacy/src/learningdiagnoser/agents`——Agent 模块：智能体定义与协作


#### `legacy/src/learningdiagnoser/agents/architect.py`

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


#### `legacy/src/learningdiagnoser/agents/critic.py`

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


#### `legacy/src/learningdiagnoser/agents/material_smith.py`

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


### 目录 `legacy/src/learningdiagnoser/core`——核心层：主流程、编排、公共逻辑


#### `legacy/src/learningdiagnoser/core/config.py`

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


#### `legacy/src/learningdiagnoser/core/env.py`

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


#### `legacy/src/learningdiagnoser/core/exceptions.py`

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


#### `legacy/src/learningdiagnoser/core/live.py`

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


#### `legacy/src/learningdiagnoser/core/llm.py`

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


#### `legacy/src/learningdiagnoser/core/logging.py`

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


#### `legacy/src/learningdiagnoser/core/retry.py`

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


### 目录 `legacy/src/learningdiagnoser/eval`——评测：基准与效果评估


#### `legacy/src/learningdiagnoser/eval/backfill.py`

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


#### `legacy/src/learningdiagnoser/eval/labels.py`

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


#### `legacy/src/learningdiagnoser/eval/metrics.py`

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


### 目录 `legacy/src/learningdiagnoser/schema`——数据模型：ORM / Pydantic 结构与表定义


#### `legacy/src/learningdiagnoser/schema/issue.py`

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


#### `legacy/src/learningdiagnoser/schema/material.py`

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


### 目录 `legacy/src/learningdiagnoser/validators`


#### `legacy/src/learningdiagnoser/validators/material_rules.py`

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


#### `legacy/src/learningdiagnoser/validators/target_graph_rules.py`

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


### 目录 `legacy/tests`——测试：单元测试与集成测试


#### `legacy/tests/conftest.py`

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


#### `legacy/tests/test_architect.py`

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


#### `legacy/tests/test_architecture.py`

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


#### `legacy/tests/test_backfill.py`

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


#### `legacy/tests/test_build_sample_runs.py`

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


#### `legacy/tests/test_core.py`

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


#### `legacy/tests/test_critic.py`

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


#### `legacy/tests/test_gold_drafts.py`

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


#### `legacy/tests/test_labels.py`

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


#### `legacy/tests/test_live.py`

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


#### `legacy/tests/test_material.py`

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


#### `legacy/tests/test_material_smith.py`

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


#### `legacy/tests/test_metrics.py`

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


#### `legacy/tests/test_p14_tools.py`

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


#### `legacy/tests/test_sample_m0.py`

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


#### `legacy/tests/test_secrets.py`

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


#### `legacy/tests/test_target_graph.py`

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


### 目录 `scripts`——脚本：部署、初始化、运维脚本


#### `scripts/seed_data.py`

> 类型 `py` ｜ 大小 0.8KB ｜ 行数 29

```python
# scripts/seed_data.py — 灌入测试账号（学诊版）
# 运行：python scripts/seed_data.py
# 账号：learner / learner@example.com / Learner@123456（下同规律）
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env.local")

from backend.db.seed import SEED_USERS, seed_users  # noqa: E402
from backend.dependencies import engine  # noqa: E402


async def main() -> None:
    inserted = await seed_users()
    print(f"新增 {inserted} 个账号（幂等，已存在则跳过）")
    for username, email, _pw, role in SEED_USERS:
        print(f"  - {role:8s} {email}")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
```


#### `scripts/verify_env.py`

> 类型 `py` ｜ 大小 2.1KB ｜ 行数 66

```python
# scripts/verify_env.py — 环境连通性自检（学诊版）
# 验证 PostgreSQL（端口 5433）与 Milvus（端口 19531）是否连通、业务表是否就绪。
# 运行：python scripts/verify_env.py
import asyncio
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymilvus import connections, utility
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env.local")

DB_URL = (
    f"postgresql+asyncpg://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5433')}/{os.getenv('DB_NAME')}"
)


async def check_postgres() -> bool:
    engine = create_async_engine(DB_URL)
    try:
        async with engine.connect() as conn:
            r = await conn.execute(text("SELECT current_database()"))
            print("PostgreSQL 连通，库:", r.scalar())
            r2 = await conn.execute(
                text(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name"
                )
            )
            tables = [row[0] for row in r2.fetchall()]
            print("public 表:", tables)
            return True
    except Exception as e:  # noqa: BLE001 - 自检脚本需要打印任何失败原因
        print("PostgreSQL 连通失败:", type(e).__name__, str(e)[:200])
        return False
    finally:
        await engine.dispose()


def check_milvus() -> bool:
    try:
        connections.connect(
            alias="default",
            host=os.getenv("MILVUS_HOST", "localhost"),
            port=os.getenv("MILVUS_PORT", "19531"),
        )
        print("Milvus 连通，已有集合:", utility.list_collections())
        return True
    except Exception as e:  # noqa: BLE001
        print("Milvus 连通失败:", type(e).__name__, str(e)[:200])
        return False


async def main() -> int:
    pg_ok = await check_postgres()
    milvus_ok = check_milvus()
    return 0 if (pg_ok and milvus_ok) else 1


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
```


#### `scripts/verify_frontend.py`

> 类型 `py` ｜ 大小 7.4KB ｜ 行数 195

```python
# scripts/verify_frontend.py
# F8 前后端联调验证脚本（需先后启动后端 :8000 与前端 vite dev :3000）：
#   1) 前端 dev 页面可访问（GET / 返回 index.html）
#   2) 真实登录经 vite proxy /api → 后端 /api/v1/auth/login，拿到 JWT
#   3) 带 JWT 经 proxy 访问受保护接口：/auth/me、/pipeline/runs、/learning/coach/session
#   4) SSE 直连后端（绕过代理缓冲）：/api/v1/chat/stream（「你好」零 Token 前置拦截）
#      与 /api/v1/learning/coach/session/stream（五阶段会话）
#
# 用法：<python> scripts/verify_frontend.py [--front http://127.0.0.1:3000]
#                                           [--back http://127.0.0.1:8000]

import argparse
import json
import sys
import uuid

import httpx

SAMPLE_GRAPH = {
    "knowledge": "求导法则",
    "submodels": [
        {
            "id": "sm_1",
            "name": "和差求导法则",
            "type": "relation",
            "deps": [],
            "upper": "求导运算可对和差逐项进行",
            "lower": "f(x)=x^2+3x 逐项求导",
        }
    ],
}

SAMPLE_MATERIALS = [
    {"material_id": "m1", "submodel_id": "sm_1", "material_type": "lower", "title": "低层例", "content": "例子"},
    {"material_id": "m2", "submodel_id": "sm_1", "material_type": "upper", "title": "高层规", "content": "规则"},
    {"material_id": "m3", "submodel_id": "sm_1", "material_type": "verify", "title": "验证", "content": "题"},
    {"material_id": "m4", "submodel_id": "sm_1", "material_type": "contrast", "title": "对比例", "content": "对比"},
]


def parse_sse(text: str) -> list[dict]:
    """把 SSE 响应体里的 data: 行解析成事件列表。"""
    events: list[dict] = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("data:"):
            raw = line[5:].strip()
            if raw:
                try:
                    events.append(json.loads(raw))
                except json.JSONDecodeError:
                    pass
    return events


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--front", default="http://127.0.0.1:3000")
    parser.add_argument("--back", default="http://127.0.0.1:8000")
    args = parser.parse_args()

    errors: list[str] = []

    def check(name: str, cond: bool, detail: str = "") -> None:
        status = "PASS" if cond else "FAIL"
        print(f"[{status}] {name}{(' — ' + detail) if detail else ''}")
        if not cond:
            errors.append(f"{name}: {detail}")

    with httpx.Client(timeout=30.0) as client:
        # 1) 前端 dev 页面
        try:
            r = client.get(f"{args.front}/")
            check(
                "frontend dev page",
                r.status_code == 200 and 'id="app"' in r.text,
                f"status={r.status_code}",
            )
        except Exception as e:  # noqa: BLE001
            check("frontend dev page", False, str(e))

        # 2) 真实登录（经 vite proxy）
        token = ""
        try:
            r = client.post(
                f"{args.front}/api/v1/auth/login",
                json={"username": "learner", "password": "Learner@123456"},
            )
            data = r.json() if r.status_code == 200 else {}
            token = data.get("access_token", "")
            check(
                "proxy login (learner)",
                r.status_code == 200 and bool(token) and data.get("role") == "learner",
                f"status={r.status_code} role={data.get('role')}",
            )
        except Exception as e:  # noqa: BLE001
            check("proxy login (learner)", False, str(e))

        headers = {"Authorization": f"Bearer {token}"} if token else {}

        # 3) 受保护接口经 proxy
        try:
            r = client.get(f"{args.front}/api/v1/auth/me", headers=headers)
            ok = r.status_code == 200 and bool((r.json() or {}).get("user_id"))
            check("proxy /auth/me", ok, f"status={r.status_code}")
        except Exception as e:  # noqa: BLE001
            check("proxy /auth/me", False, str(e))

        try:
            r = client.get(f"{args.front}/api/v1/pipeline/runs", headers=headers)
            check(
                "proxy /pipeline/runs",
                r.status_code == 200 and isinstance(r.json(), list),
                f"status={r.status_code}",
            )
        except Exception as e:  # noqa: BLE001
            check("proxy /pipeline/runs", False, str(e))

        try:
            r = client.post(
                f"{args.front}/api/v1/learning/coach/session",
                headers=headers,
                json={
                    "graph": SAMPLE_GRAPH,
                    "materials": SAMPLE_MATERIALS,
                    "direction": "bottom_up",
                },
            )
            data = r.json() if r.status_code == 200 else {}
            check(
                "proxy /learning/coach/session",
                r.status_code == 200
                and len(data.get("stages") or []) == 5
                and data.get("total_steps") == 5,
                f"status={r.status_code} stages={len(data.get('stages') or [])}",
            )
        except Exception as e:  # noqa: BLE001
            check("proxy /learning/coach/session", False, str(e))

        # 4) SSE 直连后端：chat/stream（「你好」走零 Token 前置拦截）
        try:
            with client.stream(
                "POST",
                f"{args.back}/api/v1/chat/stream",
                headers={**headers, "Accept": "text/event-stream"},
                json={"session_id": f"verify-{uuid.uuid4().hex[:8]}", "message": "你好"},
            ) as resp:
                body = "".join(resp.iter_text())
            events = parse_sse(body)
            types = [e.get("type") for e in events]
            has_token = any(e.get("type") == "token" and e.get("content") for e in events)
            check(
                "SSE /chat/stream (你好)",
                resp.status_code == 200 and has_token and "done" in types,
                f"status={resp.status_code} events={types}",
            )
        except Exception as e:  # noqa: BLE001
            check("SSE /chat/stream (你好)", False, str(e))

        # 5) SSE 直连后端：Coach 五阶段会话流
        try:
            with client.stream(
                "POST",
                f"{args.back}/api/v1/learning/coach/session/stream",
                headers={**headers, "Accept": "text/event-stream"},
                json={
                    "graph": SAMPLE_GRAPH,
                    "materials": SAMPLE_MATERIALS,
                    "direction": "bottom_up",
                },
            ) as resp:
                body = "".join(resp.iter_text())
            events = parse_sse(body)
            types = [e.get("type") for e in events]
            stage_count = types.count("stage")
            check(
                "SSE /learning/coach/session/stream",
                resp.status_code == 200
                and types[:1] == ["session"]
                and stage_count == 5
                and types[-1:] == ["done"],
                f"status={resp.status_code} stages={stage_count} events={len(types)}",
            )
        except Exception as e:  # noqa: BLE001
            check("SSE /learning/coach/session/stream", False, str(e))

    if errors:
        print(f"\nFAILED: {len(errors)} 项未通过")
        return 1
    print("\nALL PASSED: 前后端联调 7 项检查全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```


### 目录 `tests`——测试：单元测试与集成测试


#### `tests/conftest.py`

> 类型 `py` ｜ 大小 0.2KB ｜ 行数 8

```python
# tests/conftest.py
# 确保项目根目录在 sys.path 中（backend 包可直接 import）。
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
```


#### `tests/test_api.py`

> 类型 `py` ｜ 大小 3.5KB ｜ 行数 116

```python
# tests/test_api.py
# FastAPI 接口层端到端验证：health / 鉴权 / pipeline/run 落库 / pipeline/runs 列表。
# 不联网：pipeline 里的 run_pipeline 用 monkeypatch 替换为 Fake 返回。
from httpx import ASGITransport, AsyncClient

from backend.api.v1 import pipeline as pipeline_api
from backend.db.seed import seed_users
from backend.dependencies import engine
from backend.main import app
import pytest


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


def _fake_result(knowledge: str) -> dict:
    return {
        "knowledge": knowledge,
        "status": "ok",
        "fully_valid": True,
        "target_graph": {
            "knowledge_class": "concept_only",
            "submodels": [
                {
                    "id": "sm1",
                    "role": "input_concept",
                    "model_type": "discriminative",
                    "materials_required": ["upper", "positive", "negative", "verify"],
                }
            ],
            "deps": [],
            "entry": ["sm1"],
            "exit": ["sm1"],
        },
        "target_graph_status": "ok",
        "architect_issues": [],
        "materials": [
            {
                "material_id": "mat_sm1_positive_1",
                "submodel_id": "sm1",
                "type": "positive",
                "title": "正例",
                "content": "x",
                "source": "generated",
            }
        ],
        "material_issues": [],
        "slot_count": 1,
        "degraded_count": 0,
        "critic": {
            "scores": {"alignment": 4.0},
            "issues": [],
            "passed": True,
        },
        "duration_ms": 12,
        "error": None,
    }


async def _fake_run_pipeline(knowledge: str, *, knowledge_class="auto", max_repair=2):
    return _fake_result(knowledge)


def _client() -> AsyncClient:
    transport = ASGITransport(app=app)
    return AsyncClient(transport=transport, base_url="http://test")


async def _login(client: AsyncClient) -> str:
    await seed_users()
    r = await client.post(
        "/api/v1/auth/login",
        json={"username": "learner@example.com", "password": "Learner@123456"},
    )
    assert r.status_code == 200
    return str(r.json()["access_token"])


async def test_health():
    async with _client() as client:
        r = await client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"


async def test_run_requires_auth():
    async with _client() as client:
        r = await client.post("/api/v1/pipeline/run", json={"knowledge": "向量召回"})
        assert r.status_code in (401, 403)


async def test_pipeline_run_persists_and_lists(monkeypatch):
    monkeypatch.setattr(pipeline_api, "run_pipeline", _fake_run_pipeline)
    async with _client() as client:
        token = await _login(client)
        headers = {"Authorization": f"Bearer {token}"}

        r = await client.post(
            "/api/v1/pipeline/run",
            json={"knowledge": "向量召回"},
            headers=headers,
        )
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["fully_valid"] is True
        assert body["run_id"]
        assert body["target_graph_id"]
        assert body["material_set_id"]

        listed = await client.get("/api/v1/pipeline/runs", headers=headers)
        assert listed.status_code == 200
        run_ids = [item["run_id"] for item in listed.json()]
        assert body["run_id"] in run_ids
```


#### `tests/test_architect.py`

> 类型 `py` ｜ 大小 9.8KB ｜ 行数 279

```python
# tests/test_architect.py
# Architect Agent（LangGraph 图）验证：生成 → 校验 → 修复/降级，全部用注入的 Fake LLM 离线跑。
import pytest

import backend.core.retry as retry_mod
from backend.agents.architect.graph import ARCHITECT_GRAPH, run_architect
from backend.agents.architect.nodes import (
    DepOutput,
    SubModelOutput,
    TargetGraphOutput,
    _to_graph_dict,
    normalize_concept_only_graph,
)
from backend.core.exceptions import InvalidInputError, LLMAPIError


class FakeStructuredLLM:
    """按顺序吐出预设输出的结构化 LLM 替身；输出可以是 dict / Pydantic / 异常。"""

    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeStructuredLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _valid_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "向量召回",
                "model_type": "discriminative",
                "input_space": {"signal": ["查询与文档的向量相似度"], "notes": ""},
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "mediators": [],
                "relation_type": None,
                "properties": [],
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
                "mastery": {"level": 0, "evidence": []},
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
        "status": "draft",
    }


def _invalid_graph() -> dict:
    """R2 不通过：负概念为空。"""
    g = _valid_graph()
    g["submodels"][0]["output_space"]["negative"] = []
    return g


def test_graph_has_expected_nodes():
    node_names = set(ARCHITECT_GRAPH.get_graph().nodes.keys())
    assert {"generate", "validate", "repair", "degrade"} <= node_names


async def test_first_try_valid():
    fake = FakeStructuredLLM([_valid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "ok"
    assert result["issues"] == []
    assert result["attempt"] == 1
    assert fake.calls == 1


async def test_repair_then_valid():
    fake = FakeStructuredLLM([_invalid_graph(), _valid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "ok"
    assert result["attempt"] == 2
    assert fake.calls == 2


async def test_degrade_after_repairs_exhausted():
    fake = FakeStructuredLLM([_invalid_graph(), _invalid_graph(), _invalid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "degraded"
    assert result["attempt"] == 3  # 1 次生成 + 2 次修复
    assert fake.calls == 3
    assert result["issues"]  # 残留 Issue 保留
    assert result["graph"]["status"] == "draft"
    assert len(result["graph"]["submodels"]) == 1


async def test_empty_knowledge_raises():
    with pytest.raises(InvalidInputError):
        await run_architect("   ")


async def test_llm_failure_falls_to_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeStructuredLLM([LLMAPIError("boom"), LLMAPIError("boom"), LLMAPIError("boom")])
    result = await run_architect("向量召回", llm=fake)
    assert result["fallback_used"] is True
    assert result["status"] == "failed"
    assert result["graph"] is None
    assert fake.calls == 3


def test_to_graph_dict_preserves_from_alias():
    model = TargetGraphOutput(
        knowledge_class="relation_with_context",
        submodels=[
            SubModelOutput(
                id="sm1",
                role="input_concept",
                model_type="discriminative",
                materials_required=["upper", "positive", "negative", "verify"],
            )
        ],
        deps=[DepOutput.model_validate({"from": "sm1", "to": "sm3", "kind": "required"})],
        entry=["sm1"],
        exit=["sm3"],
    )
    d = _to_graph_dict(model)
    assert d["deps"][0]["from"] == "sm1"
    assert d["deps"][0]["to"] == "sm3"


# ── G2：concept_only 一致性约束 ────────────────────────────────
def _disc(sid: str, role: str, concept: str) -> dict:
    return {
        "id": sid,
        "role": role,
        "name": concept,
        "model_type": "discriminative",
        "input_space": {"signal": ["识别信号"], "notes": ""},
        "output_space": {"concept": concept, "negative": [concept + "反例"]},
        "mediators": [],
        "relation_type": None,
        "properties": [],
        "contrast_set": [concept + "反例"],
        "materials_required": ["upper", "positive", "negative", "verify"],
    }


def _rel(sid: str) -> dict:
    return {
        "id": sid,
        "role": "relation",
        "name": "联结关系",
        "model_type": "associative",
        "input_space": {"signal": ["关系信号"], "notes": ""},
        "output_space": {"concept": "联结关系", "negative": []},
        "mediators": [],
        "relation_type": "positive",
        "properties": [],
        "contrast_set": [],
        "materials_required": ["upper", "lower", "factor", "relation", "verify"],
    }


async def test_concept_only_deps_and_entry_exit_normalized():
    raw = {
        "knowledge_class": "concept_only",
        "submodels": [_disc("sm1", "input_concept", "和差法则"), _disc("sm2", "output_concept", "积法则")],
        "deps": [{"from": "sm1", "to": "sm2", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm2"],
        "status": "draft",
    }
    fake = FakeStructuredLLM([raw])
    result = await run_architect("求导法则", llm=fake)
    assert result["status"] == "ok"
    assert result["issues"] == []
    assert result["attempt"] == 1
    assert fake.calls == 1
    graph = result["graph"]
    assert graph["deps"] == []
    assert graph["entry"] == ["sm1", "sm2"]
    assert graph["exit"] == ["sm1", "sm2"]


async def test_concept_only_drops_relation_submodels():
    raw = {
        "knowledge_class": "concept_only",
        "submodels": [
            _disc("sm1", "input_concept", "和差法则"),
            _disc("sm2", "output_concept", "积法则"),
            _rel("sm3"),
        ],
        "deps": [
            {"from": "sm1", "to": "sm3", "kind": "required"},
            {"from": "sm2", "to": "sm3", "kind": "required"},
        ],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
        "status": "draft",
    }
    fake = FakeStructuredLLM([raw])
    result = await run_architect("求导法则", llm=fake)
    assert result["status"] == "ok"
    graph = result["graph"]
    assert [s["id"] for s in graph["submodels"]] == ["sm1", "sm2"]
    assert graph["deps"] == []
    assert graph["entry"] == graph["exit"] == ["sm1", "sm2"]


def test_normalize_relation_with_context_untouched():
    raw = {
        "knowledge_class": "relation_with_context",
        "submodels": [_disc("sm1", "input_concept", "A"), _disc("sm2", "output_concept", "B"), _rel("sm3")],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
        "status": "draft",
    }
    assert normalize_concept_only_graph(raw) == raw


def test_normalize_concept_only_no_discriminative_unchanged():
    raw = {
        "knowledge_class": "concept_only",
        "submodels": [_rel("sm3")],
        "deps": [],
        "entry": ["sm3"],
        "exit": ["sm3"],
    }
    assert normalize_concept_only_graph(raw) == raw


def test_prompt_has_concept_only_constraint():
    from backend.agents.architect.prompts import SYSTEM_PROMPT

    assert "deps 必须为空数组" in SYSTEM_PROMPT
    assert "entry 与 exit 必须都等于全部子模型 id 的集合" in SYSTEM_PROMPT


# ── G3：降级后重跑校验覆盖 rule_issues ───────────────────────────
async def test_degrade_revalidates_clean_issues():
    """R6 子模型过多（8 个）降级为 3 个后图已合法 → issues 应为空，不再保留过期 Issue。"""
    extras = [_disc(f"ex{i}", "input_concept", f"补充{i}") for i in range(1, 6)]
    raw = {
        "knowledge_class": "relation_with_context",
        "submodels": [
            _disc("sm_in", "input_concept", "条件"),
            _disc("sm_out", "output_concept", "结果"),
            _rel("sm_rel"),
            *extras,
        ],
        "deps": [
            {"from": "sm_in", "to": "sm_rel", "kind": "required"},
            {"from": "sm_out", "to": "sm_rel", "kind": "required"},
        ],
        "entry": ["sm_in", "sm_out", *[s["id"] for s in extras]],
        "exit": ["sm_rel", *[s["id"] for s in extras]],
        "status": "draft",
    }
    fake = FakeStructuredLLM([raw, raw, raw])
    result = await run_architect("求导法则", llm=fake)
    assert result["status"] == "degraded"
    assert result["attempt"] == 3
    assert [s["id"] for s in result["graph"]["submodels"]] == ["sm_in", "sm_out", "sm_rel"]
    assert result["issues"] == []
    assert any("R6" in w for w in result["warnings"])


async def test_degrade_revalidation_keeps_real_remaining_issues():
    """降级后图仍不合法（R2 负概念为空）→ issues 保留降级后的真实问题。"""
    fake = FakeStructuredLLM([_invalid_graph(), _invalid_graph(), _invalid_graph()])
    result = await run_architect("向量召回", llm=fake)
    assert result["status"] == "degraded"
    assert result["issues"]
    assert [i["code"] for i in result["issues"]] == ["negative_empty"]
```


#### `tests/test_auth.py`

> 类型 `py` ｜ 大小 3.0KB ｜ 行数 95

```python
# tests/test_auth.py
# 认证链路验证：密码哈希 / JWT 编解码 / 登录与 /me 端到端（走真实 PostgreSQL）。
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from jose import jwt

from backend.api.v1 import auth
from backend.config import get_settings
from backend.core.security import create_access_token, hash_password, verify_password
from backend.db.seed import seed_users
from backend.dependencies import engine


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


def _app() -> FastAPI:
    app = FastAPI()
    app.include_router(auth.router, prefix="/api/v1/auth")
    return app


def test_password_hash_and_verify():
    h = hash_password("Learner@123456")
    assert h != "Learner@123456"
    assert verify_password("Learner@123456", h) is True
    assert verify_password("wrong", h) is False


def test_create_access_token_decode():
    s = get_settings()
    token = create_access_token(
        {"sub": "u-1", "role": "learner", "tenant_id": "tenant_default"}, 10
    )
    decoded = jwt.decode(token, s.jwt_secret_key, algorithms=[s.jwt_algorithm])
    assert decoded["sub"] == "u-1"
    assert decoded["role"] == "learner"


async def test_seed_users_idempotent():
    await seed_users()
    await seed_users()


async def test_login_and_me():
    await seed_users()
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/auth/login",
            json={"username": "learner@example.com", "password": "Learner@123456"},
        )
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["token_type"] == "bearer"
        assert body["role"] == "learner"
        token = body["access_token"]

        r2 = await client.get(
            "/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}
        )
        assert r2.status_code == 200
        assert r2.json()["role"] == "learner"
        assert r2.json()["user_id"] == body["user_id"]


async def test_login_wrong_password_401():
    await seed_users()
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/auth/login",
            json={"username": "learner@example.com", "password": "wrong-password"},
        )
        assert r.status_code == 401


async def test_me_without_token_rejected():
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/auth/me")
        assert r.status_code in (401, 403)


async def test_me_with_invalid_token_rejected():
    transport = ASGITransport(app=_app())
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get(
            "/api/v1/auth/me", headers={"Authorization": "Bearer not-a-token"}
        )
        assert r.status_code == 401
```


#### `tests/test_chat_memory.py`

> 类型 `py` ｜ 大小 5.1KB ｜ 行数 150

```python
# tests/test_chat_memory.py
# 会话记忆图（D3）验证：Checkpointer 累加 / thread 隔离 / 摘要压缩落库 / DB 回退。
import uuid

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from backend.agents.chat_memory import nodes as chat_memory_nodes
from backend.agents.chat_memory.graph import (
    CHAT_MEMORY_GRAPH,
    load_chat_history,
    record_chat_turn,
)
from backend.core.memory import build_thread_id
from backend.db.chat_store import (
    get_chat_session,
    save_chat_summary,
    save_chat_turn,
)
from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


def _uid() -> str:
    return str(uuid.uuid4())


def _sid() -> str:
    return f"s-{uuid.uuid4().hex[:8]}"


def test_graph_nodes_compiled():
    nodes = set(CHAT_MEMORY_GRAPH.nodes.keys())
    assert {"load_memory", "save_memory"} <= nodes


async def test_record_and_load_two_turns():
    uid, sid = _uid(), _sid()
    r1 = await record_chat_turn(
        uid, sid, "什么是向量召回", "已生成靶图", label="full_pipeline"
    )
    assert r1["turn_count"] == 1
    assert r1["should_summarize"] is False

    r2 = await record_chat_turn(
        uid, sid, "那负例材料呢", "已补充负例材料", label="full_pipeline"
    )
    assert r2["turn_count"] == 2

    hist = await load_chat_history(uid, sid)
    assert hist["turn_count"] == 2
    assert len(hist["messages"]) == 4
    assert hist["messages"][0].content == "什么是向量召回"
    assert isinstance(hist["messages"][0], HumanMessage)
    assert isinstance(hist["messages"][1], AIMessage)


async def test_thread_isolation():
    uid, sid = _uid(), _sid()
    await record_chat_turn(uid, sid, "会话A第一轮", "A1", label="full_pipeline")
    await record_chat_turn(uid, sid, "会话A第二轮", "A2", label="full_pipeline")
    # 同一用户不同会话互不影响
    other = await load_chat_history(uid, "another-" + sid)
    assert other["turn_count"] == 0
    assert other["messages"] == []
    # 不同用户同 session_id 互不影响
    await record_chat_turn(_uid(), sid, "别的用户的对话", "B1", label="full_pipeline")
    hist = await load_chat_history(uid, sid)
    assert hist["turn_count"] == 2
    assert all("别的用户" not in m.content for m in hist["messages"])


async def test_window_trimmed_on_load():
    uid, sid = _uid(), _sid()
    for i in range(1, 4):
        await record_chat_turn(uid, sid, f"q{i}", f"a{i}", label="build_graph")
    hist = await load_chat_history(uid, sid, window_size=2)
    assert len(hist["messages"]) == 4
    assert hist["messages"][0].content == "q2"
    assert hist["turn_count"] == 3


async def test_summary_trigger_at_tenth_turn(monkeypatch):
    uid, sid = _uid(), _sid()
    calls: list[tuple[int, str]] = []

    async def fake_compress(messages, existing_summary=None, *, llm=None):
        calls.append((len(messages), existing_summary or ""))
        return "压缩摘要：用户想学向量召回，薄弱点在负例"

    monkeypatch.setattr(chat_memory_nodes, "compress_to_summary", fake_compress)

    for i in range(1, 10):
        r = await record_chat_turn(uid, sid, f"q{i}", f"a{i}", label="full_pipeline")
        assert r["should_summarize"] is False
    assert calls == []

    r10 = await record_chat_turn(uid, sid, "q10", "a10", label="full_pipeline")
    assert r10["should_summarize"] is True
    assert r10["summary"] == "压缩摘要：用户想学向量召回，薄弱点在负例"
    assert len(calls) == 1
    assert calls[0][0] == 20  # 10 轮 = 20 条消息
    assert calls[0][1] == ""  # 首次压缩无旧摘要

    # 摘要已 UPSERT 到 chat_sessions
    thread_id = build_thread_id(uid, sid)
    async with AsyncSessionLocal() as s:
        sess = await get_chat_session(s, thread_id)
    assert sess is not None
    assert sess["summary"] == "压缩摘要：用户想学向量召回，薄弱点在负例"


async def test_load_falls_back_to_db_when_checkpointer_empty():
    # 模拟进程重启：只有 DB 持久化历史、Checkpointer 里没有该 thread
    uid, sid = str(uuid.uuid4()), _sid()
    thread_id = build_thread_id(uid, sid)
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=thread_id,
            session_id=sid,
            user_message="什么是向量召回",
            assistant_message="已生成靶图",
            label="full_pipeline",
        )
        await save_chat_summary(
            s,
            thread_id=thread_id,
            session_id=sid,
            summary="DB 里的学习画像摘要",
        )
        await s.commit()

    hist = await load_chat_history(uid, sid)
    assert hist["turn_count"] == 1
    assert hist["summary"] == "DB 里的学习画像摘要"
    assert len(hist["messages"]) == 2
    assert hist["messages"][0].content == "什么是向量召回"
    assert hist["messages"][1].content == "已生成靶图"
```


#### `tests/test_chat_store.py`

> 类型 `py` ｜ 大小 5.0KB ｜ 行数 162

```python
# tests/test_chat_store.py
# 对话历史落库（D2）验证：写一轮消息 + 会话 UPSERT + 摘要更新 + 查询排序（真实 PostgreSQL）。
import uuid

import pytest

from backend.db.chat_store import (
    get_chat_session,
    list_chat_messages,
    save_chat_summary,
    save_chat_turn,
)
from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


def _tid() -> str:
    return f"test_user_u1_session_{uuid.uuid4().hex[:10]}"


async def test_save_turn_and_list_messages():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        turn1 = await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-1",
            user_message="什么是向量召回",
            assistant_message="已生成靶图与 7 槽位材料，fully_valid=True",
            label="full_pipeline",
        )
        await s.commit()
    assert turn1 == 1

    async with AsyncSessionLocal() as s:
        turn2 = await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-1",
            user_message="那负例材料再多给一个",
            assistant_message="已补充负例材料",
            label="build_graph",
        )
        await s.commit()
    assert turn2 == 2

    async with AsyncSessionLocal() as s:
        messages = await list_chat_messages(s, tid)
    assert [m["role"] for m in messages] == ["user", "assistant", "user", "assistant"]
    assert messages[0]["content"] == "什么是向量召回"
    assert messages[1]["content"].startswith("已生成靶图")
    assert messages[2]["content"] == "那负例材料再多给一个"
    assert messages[0]["label"] == "full_pipeline"
    assert messages[2]["label"] == "build_graph"


async def test_get_chat_session_after_turns():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-2",
            user_message="q1",
            assistant_message="a1",
            label="full_pipeline",
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-2",
            user_message="q2",
            assistant_message="a2",
            label="build_graph",
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None
    assert session["turn_count"] == 2
    assert session["last_label"] == "build_graph"
    assert session["summary"] is None
    assert session["session_id"] == "s-2"


async def test_save_chat_summary_upsert():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        await save_chat_turn(
            s,
            thread_id=tid,
            session_id="s-3",
            user_message="q",
            assistant_message="a",
            label="full_pipeline",
        )
        await s.commit()

    async with AsyncSessionLocal() as s:
        await save_chat_summary(
            s, thread_id=tid, session_id="s-3", summary="摘要A：用户想学向量召回"
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None and session["summary"] == "摘要A：用户想学向量召回"
    assert session["turn_count"] == 1  # 摘要 UPSERT 不改轮数

    async with AsyncSessionLocal() as s:
        await save_chat_summary(
            s, thread_id=tid, session_id="s-3", summary="摘要B：加了负例薄弱点"
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None and session["summary"] == "摘要B：加了负例薄弱点"


async def test_save_chat_summary_creates_session_when_missing():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        await save_chat_summary(
            s, thread_id=tid, session_id="s-4", summary="直接摘要"
        )
        await s.commit()
    async with AsyncSessionLocal() as s:
        session = await get_chat_session(s, tid)
    assert session is not None
    assert session["summary"] == "直接摘要"
    assert session["turn_count"] == 0


async def test_list_messages_limit_returns_most_recent():
    tid = _tid()
    async with AsyncSessionLocal() as s:
        for i in range(1, 4):
            await save_chat_turn(
                s,
                thread_id=tid,
                session_id="s-5",
                user_message=f"q{i}",
                assistant_message=f"a{i}",
                label="full_pipeline",
            )
        await s.commit()
    async with AsyncSessionLocal() as s:
        messages = await list_chat_messages(s, tid, limit=2)
    assert [m["content"] for m in messages] == ["q3", "a3"]
    assert [m["role"] for m in messages] == ["user", "assistant"]
```


#### `tests/test_coach.py`

> 类型 `py` ｜ 大小 7.6KB ｜ 行数 213

```python
# tests/test_coach.py
# F3 Coach 学习执行 Agent 验证：拓扑排序 / 材料分组 / 五阶段展开（例规 vs 规例）/
# 状态机游标推进 / CoachSession 分步 / 输入校验 / JSON + SSE 接口。
import json

import httpx
import pytest
from fastapi import FastAPI

from backend.agents.coach.graph import COACH_GRAPH, run_coach
from backend.agents.coach.prompts import PHASES
from backend.agents.coach.session import CoachSession
from backend.core.exceptions import InvalidInputError
from backend.dependencies import get_current_user


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "Hybrid 召回",
                "model_type": "discriminative",
            },
            {
                "id": "sm2",
                "role": "output_concept",
                "name": "召回率",
                "model_type": "discriminative",
            },
            {
                "id": "sm3",
                "role": "relation",
                "name": "召回策略 → 召回率",
                "model_type": "associative",
                "relation_type": "nonlinear",
                "mediators": ["topK"],
            },
        ],
        "deps": [
            {"from": "sm1", "to": "sm3", "kind": "required"},
            {"from": "sm2", "to": "sm3", "kind": "required"},
        ],
        "entry": ["sm1", "sm2"],
        "exit": ["sm3"],
    }


def _materials() -> list[dict]:
    def m(mid: str, sid: str, typ: str, title: str) -> dict:
        return {
            "material_id": mid,
            "submodel_id": sid,
            "type": typ,
            "title": title,
            "content": f"{title} 内容",
        }

    return [
        m("m_sm1_upper", "sm1", "upper", "Hybrid 召回判据"),
        m("m_sm1_pos", "sm1", "positive", "正例 1"),
        m("m_sm1_neg", "sm1", "negative", "负例 1"),
        m("m_sm1_contrast", "sm1", "contrast", "对比例组"),
        m("m_sm1_verify", "sm1", "verify", "验证题"),
        m("m_sm2_pos", "sm2", "positive", "召回率正例"),
        m("m_sm3_upper", "sm3", "upper", "非线性正相关"),
        m("m_sm3_factor", "sm3", "factor", "因素材料"),
        m("m_sm3_relation", "sm3", "relation", "关系材料"),
        m("m_sm3_lower", "sm3", "lower", "分段例组"),
        m("m_orphan", "smX", "upper", "孤儿材料"),
    ]


def test_graph_has_expected_nodes():
    assert {"organize", "schedule", "step", "advance"} <= set(
        COACH_GRAPH.get_graph().nodes.keys()
    )


async def test_run_coach_topological_order_and_five_phases():
    result = await run_coach(_graph(), _materials())
    assert result["status"] == "ok"
    assert result["finished"] is True
    assert result["submodels_order"] == ["sm1", "sm2", "sm3"]
    assert result["total_steps"] == 15
    assert result["direction"] == "bottom_up"
    stages = result["stages"]
    assert [s["phase"] for s in stages[:5]] == [p for p, _ in PHASES]
    assert [s["phase_label"] for s in stages[:5]] == ["定向", "示范", "练习", "变式", "反馈"]
    assert all(s["submodel_id"] == "sm1" for s in stages[:5])
    assert stages[0]["kind"] == "prompt"  # 定向无材料
    all_ids = [mid for s in stages for mid in s["material_ids"]]
    assert "m_orphan" not in all_ids  # 未知子模型的材料被忽略


async def test_coach_bottom_up_demo_lower_before_upper():
    result = await run_coach(_graph(), _materials())
    demo = result["stages"][1]  # sm1 demonstrate（bottom_up）
    types = [m["type"] for m in demo["materials"]]
    # 例（lower 类）在前，规（upper）在后
    first_upper = types.index("upper")
    assert all(t == "upper" for t in types[first_upper:])
    assert result["stages"][2]["material_ids"] == ["m_sm1_verify"]  # 练习用 verify
    assert result["stages"][3]["material_ids"] == ["m_sm1_contrast"]  # 变式优先对比例组
    assert result["stages"][4]["material_ids"] == ["m_sm1_upper"]  # 反馈回看 upper


async def test_coach_top_down_demo_upper_before_lower():
    result = await run_coach(_graph(), _materials(), direction="top_down")
    demo = result["stages"][1]
    types = [m["type"] for m in demo["materials"]]
    assert types[0] == "upper"
    assert "positive" in types


async def test_coach_direction_from_diagnosis():
    result = await run_coach(
        _graph(), _materials(), diagnosis={"recommended_direction": "top_down"}
    )
    assert result["direction"] == "top_down"


async def test_coach_session_advance():
    plan = await run_coach(_graph(), _materials())
    session = CoachSession(plan)
    assert session.total_steps == 15
    first = session.current()
    assert first is not None
    assert first["phase"] == "orient" and first["submodel_id"] == "sm1"
    session.advance()
    assert session.current()["phase"] == "demonstrate"
    for _ in range(14):  # 1 + 14 = 15 步走完
        session.advance()
    assert session.finished is True
    assert session.current() is None
    assert session.advance() is None
    data = session.to_dict()
    restored = CoachSession.from_dict(data)
    assert restored.finished is True and restored.cursor == 15


async def test_coach_rejects_invalid_input():
    with pytest.raises(InvalidInputError):
        await run_coach({}, [])
    with pytest.raises(InvalidInputError):
        await run_coach(_graph(), "not-a-list")  # type: ignore[arg-type]


# ── API（JSON + SSE）─────────────────────────────────────────
@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


def _app():
    from backend.api.v1 import learning

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-3", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user
    return app


async def test_coach_session_api():
    app = _app()
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/coach/session",
            json={"graph": _graph(), "materials": _materials()},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["total_steps"] == 15
    assert body["current_stage"]["phase"] == "orient"
    assert body["session"]["progress"] == {"step": 0, "total": 15}


async def test_coach_session_stream_sse():
    app = _app()
    transport = httpx.ASGITransport(app=app)
    events: list[dict] = []
    async with httpx.AsyncClient(
        transport=transport, base_url="http://test"
    ) as client:
        async with client.stream(
            "POST",
            "/api/v1/learning/coach/session/stream",
            json={"graph": _graph(), "materials": _materials()},
        ) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    assert events[0]["type"] == "session"
    assert events[0]["total_steps"] == 15
    stages = [e for e in events if e["type"] == "stage"]
    assert len(stages) == 15
    assert stages[0]["stage"]["phase"] == "orient"
    assert stages[0]["index"] == 0
    assert events[-1]["type"] == "done"
```


#### `tests/test_config.py`

> 类型 `py` ｜ 大小 0.7KB ｜ 行数 27

```python
# tests/test_config.py
from backend.config import Settings, get_settings


def test_settings_reads_env_local():
    s = get_settings()
    assert s.db_port == 5433
    assert s.db_name == "learningdiagnoser"
    assert s.milvus_port == 19531
    assert s.deepseek_model_chat == "deepseek-chat"


def test_settings_singleton():
    assert get_settings() is get_settings()


def test_database_url_format():
    s = Settings(
        db_host="h",
        db_port=5433,
        db_name="d",
        db_user="u",
        db_password="p",
        deepseek_api_key="sk-test",
        jwt_secret_key="k",
    )
    assert s.database_url == "postgresql+asyncpg://u:p@h:5433/d"
```


#### `tests/test_critic.py`

> 类型 `py` ｜ 大小 4.0KB ｜ 行数 128

```python
# tests/test_critic.py
# Critic Agent（LangGraph 图）验证：六维打分、阈值判定 C1–C6、缺失/bool 处理、不改输入、三层兜底。
import copy

import pytest

import backend.core.retry as retry_mod
from backend.agents.critic.graph import CRITIC_GRAPH, run_critic
from backend.core.exceptions import LLMAPIError


class FakeCriticLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeCriticLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _all_good():
    return {
        "alignment": 4,
        "causal": 4,
        "contrast": 4,
        "abstraction": 4,
        "anti_rote": 4,
        "verify_unseen": 4,
        "issues": [],
    }


def _graph_and_materials():
    graph = {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
    }
    materials = [
        {
            "material_id": "mat_sm1_positive_1",
            "submodel_id": "sm1",
            "type": "positive",
            "title": "正例",
            "content": "例子内容",
        }
    ]
    return graph, materials


def test_graph_has_expected_nodes():
    names = set(CRITIC_GRAPH.get_graph().nodes.keys())
    assert {"score", "judge"} <= names


async def test_all_pass():
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([_all_good()]))
    assert result["passed"] is True
    assert result["issues"] == []
    assert result["scores"]["alignment"] == 4.0


async def test_below_threshold_produces_c_rule():
    data = _all_good()
    data["anti_rote"] = 2
    data["issues"] = [{"dimension": "anti_rote", "message": "正例诱导死记硬背"}]
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([data]))
    assert result["passed"] is False
    assert any(
        i["rule"] == "C5" and i["code"] == "below_threshold" for i in result["issues"]
    )
    assert any("正例诱导死记硬背" in i["message"] for i in result["issues"])


async def test_missing_dimension_scores_zero():
    data = _all_good()
    del data["verify_unseen"]
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([data]))
    assert result["passed"] is False
    assert result["scores"]["verify_unseen"] == 0.0
    assert any(
        i["rule"] == "C6" and i["code"] == "score_missing" for i in result["issues"]
    )


async def test_bool_score_not_accepted():
    data = _all_good()
    data["anti_rote"] = True  # bool 是 int 子类，必须被排除
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=FakeCriticLLM([data]))
    assert result["scores"]["anti_rote"] == 0.0
    assert any(
        i["rule"] == "C5" and i["code"] == "score_missing" for i in result["issues"]
    )


async def test_inputs_not_mutated():
    graph, materials = _graph_and_materials()
    graph_before = copy.deepcopy(graph)
    materials_before = copy.deepcopy(materials)
    await run_critic(graph, materials, llm=FakeCriticLLM([_all_good()]))
    assert graph == graph_before
    assert materials == materials_before


async def test_llm_failure_falls_to_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeCriticLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    graph, materials = _graph_and_materials()
    result = await run_critic(graph, materials, llm=fake)
    assert result["passed"] is False
    assert result["fallback_used"] is True
    assert fake.calls == 3
```


#### `tests/test_db.py`

> 类型 `py` ｜ 大小 1.5KB ｜ 行数 48

```python
# tests/test_db.py
# 数据库链路验证：get_db 连通、四张业务表就绪、迁移幂等。
import pytest
from sqlalchemy import text

from backend.db.migrations import run_migrations
from backend.dependencies import engine, get_db

EXPECTED_TABLES = {"users", "target_graphs", "material_sets", "pipeline_runs"}


@pytest.fixture(autouse=True)
async def _dispose_engine():
    """每个测试结束释放连接池（pytest-asyncio 每测试独立事件循环）。"""
    yield
    await engine.dispose()


async def test_get_db_connects_and_tables_exist():
    async for db in get_db():
        r = await db.execute(text("SELECT current_database()"))
        assert r.scalar() == "learningdiagnoser"
        r = await db.execute(
            text(
                "SELECT table_name FROM information_schema.tables "
                "WHERE table_schema = 'public'"
            )
        )
        tables = {row[0] for row in r.fetchall()}
        assert EXPECTED_TABLES <= tables


async def test_run_migrations_idempotent():
    await run_migrations()
    await run_migrations()


async def test_pipeline_runs_columns_after_migration():
    await run_migrations()
    async for db in get_db():
        r = await db.execute(
            text(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_name = 'pipeline_runs'"
            )
        )
        cols = {row[0] for row in r.fetchall()}
        assert {"duration_ms", "error", "fully_valid", "status"} <= cols
```


#### `tests/test_diagnostician.py`

> 类型 `py` ｜ 大小 8.1KB ｜ 行数 212

```python
# tests/test_diagnostician.py
# F2 Diagnostician 学况诊断 Agent 验证：七项规范化（乱序重排/缺项先验补齐/非法 severity）/ 材料提示 /
# 验证反馈进 prompt / 三层兜底回落先验 / 默认先验画像 / 非法输入 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.diagnostician.graph import DIAGNOSTICIAN_GRAPH, run_diagnostician
from backend.agents.diagnostician.prompts import DIAGNOSIS_DIMENSIONS
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user

_ALL_KEYS = [k for k, _ in DIAGNOSIS_DIMENSIONS]


class FakeDiagLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0
        self.last_messages = None

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        self.last_messages = messages
        if not self._outputs:
            raise RuntimeError("FakeDiagLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "knowledge": "召回策略 与 召回率 的关系",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "materials_required": ["upper", "positive", "negative", "verify"],
            },
            {
                "id": "sm3",
                "role": "relation",
                "model_type": "associative",
                "materials_required": ["upper", "factor", "relation", "verify"],
            },
        ],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm3"],
    }


def test_graph_has_expected_nodes():
    assert {"diagnose", "advise"} <= set(DIAGNOSTICIAN_GRAPH.get_graph().nodes.keys())


async def test_diagnose_normalizes_seven_items():
    # 乱序 + 缺 mastery + 含一个未知维度 + severity 非法
    raw = {
        "items": [
            {
                "dimension": "collapse",
                "verdict": "下层丢失：只能复述上层规则，辨认不出具体现象",
                "severity": "high",
                "evidence": "对话中无例子",
                "suggestion": "补下层例子",
            },
            {
                "dimension": "learning_misconception",
                "verdict": "记言待学：把例子当背诵材料",
                "severity": "VERY_HIGH",
                "evidence": "要求背定义",
                "suggestion": "改用未见情境验证",
            },
            {
                "dimension": "prior_knowledge",
                "verdict": "存在负迁移：把准确率当召回率",
                "severity": "medium",
                "evidence": "画像 negative_transfer 含准确率",
                "suggestion": "配负例",
            },
            {"dimension": "unknown_dim", "verdict": "应被丢弃"},
            {"dimension": "apt_explanation", "verdict": "用检索系统举例", "severity": "low"},
        ],
        "recommended_direction": "top_down",
        "summary": "存在下层丢失与记言待学",
    }
    fake = FakeDiagLLM([raw])
    result = await run_diagnostician(_graph(), llm=fake)

    assert result["status"] == "ok"
    assert result["fallback_used"] is False
    items = result["items"]
    assert [i["dimension"] for i in items] == _ALL_KEYS  # 固定七项顺序
    by_key = {i["dimension"]: i for i in items}
    assert by_key["learning_misconception"]["severity"] == "low"  # 非法 severity 归 low
    assert [i["dimension"] for i in items if i["missing"]] == [
        "learning_preference",
        "apt_split",
        "mastery",
    ]
    assert "先验" in by_key["mastery"]["verdict"]
    assert result["missing_dimensions"] == [
        "learning_preference",
        "apt_split",
        "mastery",
    ]
    assert result["recommended_direction"] == "top_down"
    assert result["summary"] == "存在下层丢失与记言待学"
    # 材料提示：下层丢失 + 记言 + 负迁移 + 高严重度无关（mastery 是先验 low）
    hints = result["material_hints"]
    assert any("下层丢失" in h for h in hints)
    assert any("记言待学" in h for h in hints)
    # 记言规则已加对比例组相关前，负迁移 hint 不重复的对比例组；下层丢失已含对比例组，
    # 因此负迁移分支因去重不追加（由 collapse 提示覆盖对比例组）— 断言至少含下层提示
    assert len(hints) >= 2


async def test_diagnose_uses_verification_feedback_in_prompt():
    raw = {
        "items": [{"dimension": k, "verdict": "ok", "severity": "low"} for k in _ALL_KEYS],
        "recommended_direction": "bottom_up",
        "summary": "ok",
    }
    fake = FakeDiagLLM([raw])
    verification = {"generalization_level": "low", "failed_submodels": ["sm3"]}
    await run_diagnostician(_graph(), verification=verification, llm=fake)
    user_prompt = fake.last_messages[1]["content"]
    assert "【验证反馈】" in user_prompt
    assert "failed_submodels" in user_prompt


async def test_diagnose_default_prior_profile():
    raw = {
        "items": [{"dimension": k, "verdict": "ok", "severity": "low"} for k in _ALL_KEYS],
        "recommended_direction": "",
        "summary": "s",
    }
    fake = FakeDiagLLM([raw])
    result = await run_diagnostician(_graph(), llm=fake)  # 不传 profile
    assert result["recommended_direction"] == "bottom_up"  # 一般新手先验偏好
    assert result["status"] == "ok"


async def test_diagnose_profile_direction_preferred():
    raw = {
        "items": [{"dimension": k, "verdict": "ok", "severity": "low"} for k in _ALL_KEYS],
        "recommended_direction": "",  # LLM 未给 → 沿用画像偏好
        "summary": "s",
    }
    fake = FakeDiagLLM([raw])
    profile = {"preferred_direction": "top_down", "known": ["线性代数"]}
    result = await run_diagnostician(_graph(), profile=profile, llm=fake)
    assert result["recommended_direction"] == "top_down"


async def test_diagnose_llm_failure_falls_to_prior(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeDiagLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    profile = {"preferred_direction": "top_down"}
    result = await run_diagnostician(_graph(), profile=profile, llm=fake)
    assert fake.calls == 3
    assert result["status"] == "fallback"
    assert result["fallback_used"] is True
    assert len(result["items"]) == 7
    assert all(i["missing"] is True for i in result["items"])
    assert result["recommended_direction"] == "top_down"
    assert result["material_hints"] == []


async def test_diagnose_rejects_invalid_graph():
    with pytest.raises(InvalidInputError):
        await run_diagnostician({})


async def test_diagnose_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(graph, *, profile=None, verification=None, llm=None):
        return {
            "items": [{"dimension": "mastery", "verdict": "先验"}],
            "recommended_direction": "bottom_up",
            "material_hints": [],
            "summary": "ok",
            "missing_dimensions": [],
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_diagnostician", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-2", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/diagnose", json={"graph": _graph()})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["recommended_direction"] == "bottom_up"
    assert body["learner_id"] == "u-2"
```


#### `tests/test_examiner.py`

> 类型 `py` ｜ 大小 7.7KB ｜ 行数 202

```python
# tests/test_examiner.py
# F4 Examiner 验证 Agent 验证：出题（每子模型一题 + 模板补齐）/ 规则判分 / LLM 评分（及回退）/
# 泛化度分级（pending / 只有记忆题 → none / 分档）/ 三层兜底 / 输入校验 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.examiner.graph import EXAMINER_GRAPH, run_examiner
from backend.agents.examiner.nodes import PASS_THRESHOLD, rule_grade
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user


class FakeExaminerLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeExaminerLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "name": "Hybrid 召回", "model_type": "discriminative"},
            {"id": "sm3", "role": "relation", "name": "召回策略 → 召回率", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"]},
        ],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm3"],
    }


def _gen_items() -> dict:
    return {
        "items": [
            {
                "submodel_id": "sm1",
                "question": "某新系统同时做 BM25 + 向量 并合并重排，属于哪类召回？为什么？",
                "expected_answer": "Hybrid 召回",
                "reasoning": "看是否两路并存且合并排序",
                "kind": "learn",
            },
            {
                "submodel_id": "sm3",
                "question": "过滤条件收紧时召回率如何变化？为什么？",
                "expected_answer": "召回率下降",
                "reasoning": "召回率与过滤条件负相关",
                "kind": "learn",
            },
        ]
    }


def test_graph_has_expected_nodes():
    assert {"generate", "grade", "summarize"} <= set(
        EXAMINER_GRAPH.get_graph().nodes.keys()
    )


def test_rule_grade():
    assert rule_grade("", "Hybrid 召回") == 0.0
    assert rule_grade("回答", "") == 0.0
    assert rule_grade("Hybrid 召回", "Hybrid 召回") == 1.0
    assert rule_grade("它属于 Hybrid 召回。", "Hybrid 召回") == 1.0  # 包含
    partial = rule_grade("召回率下降", "召回率上升")
    assert 0 < partial < PASS_THRESHOLD  # 半覆盖不过线


async def test_examiner_generates_one_item_per_submodel_and_fills_template():
    # LLM 只给了 sm1 → sm3 由模板补齐
    fake = FakeExaminerLLM([{"items": [_gen_items()["items"][0]]}])
    report = await run_examiner(_graph(), llm=fake)
    assert report["status"] == "ok"
    assert report["generalization_level"] == "pending"  # 未作答
    items = report["items"]
    assert len(items) == 2
    assert [i["submodel_id"] for i in items] == ["sm1", "sm3"]
    assert all(i["score"] is None for i in items)
    assert "模板题" in items[1]["reasoning"]
    assert items[1]["kind"] == "learn"


async def test_examiner_rule_grades_answers():
    fake = FakeExaminerLLM([_gen_items()])
    answers = {"sm1": "Hybrid 召回", "sm3": "不知道"}
    report = await run_examiner(_graph(), answers=answers, llm=fake)
    items = {i["submodel_id"]: i for i in report["items"]}
    assert items["sm1"]["score"] == 1.0
    assert items["sm3"]["score"] == 0.0
    assert report["passed_submodels"] == ["sm1"]
    assert report["failed_submodels"] == ["sm3"]
    assert report["failure_tags"] == ["sm3:failed"]
    assert report["average_score"] == 0.5
    assert report["generalization_level"] == "low"  # 均分 0.5 → low
    assert report["learn_items"] == 2 and report["memory_items"] == 0


async def test_examiner_llm_judge_overrides_rule_and_falls_back():
    # ① judge 成功 → 用 LLM 分数
    fake = FakeExaminerLLM([_gen_items()])
    judge = FakeExaminerLLM([{"score": 0.9, "feedback": "抓住了判别依据"}, {"score": 0.95, "feedback": "ok"}])
    report = await run_examiner(
        _graph(), answers={"sm1": "Hybrid 召回", "sm3": "召回率下降"}, llm=fake, judge_llm=judge
    )
    assert report["items"][0]["score"] == 0.9
    assert report["items"][0]["feedback"] == "抓住了判别依据"
    assert report["generalization_level"] == "high"  # avg 0.925

    # ② judge 抛错 → 保留规则分
    fake2 = FakeExaminerLLM([_gen_items()])
    bad_judge = FakeExaminerLLM([RuntimeError("judge down"), RuntimeError("judge down")])
    report2 = await run_examiner(
        _graph(), answers={"sm1": "Hybrid 召回", "sm3": "召回率下降"}, llm=fake2, judge_llm=bad_judge
    )
    assert report2["items"][0]["score"] == 1.0  # 规则分兜底
    assert "LLM 评分失败" in report2["items"][0]["feedback"]


async def test_examiner_only_memory_items_is_never_learned():
    memory_only = {
        "items": [
            {
                "submodel_id": "sm1",
                "question": "请复述 Hybrid 召回的定义。",
                "expected_answer": "Hybrid 召回",
                "kind": "memory",
            },
            {
                "submodel_id": "sm3",
                "question": "请复述过滤条件与召回率的关系名。",
                "expected_answer": "负相关",
                "kind": "memory",
            },
        ]
    }
    fake = FakeExaminerLLM([memory_only])
    report = await run_examiner(
        _graph(), answers={"sm1": "Hybrid 召回", "sm3": "负相关"}, llm=fake
    )
    assert report["average_score"] == 1.0
    assert report["memory_items"] == 2 and report["learn_items"] == 0
    assert report["generalization_level"] == "none"  # 只有记忆验证 → 不算学会
    assert "no_learn_item" in report["failure_tags"]


async def test_examiner_llm_failure_falls_to_fallback_report(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeExaminerLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    report = await run_examiner(_graph(), llm=fake)
    assert fake.calls == 3
    assert report["status"] == "fallback"
    assert report["fallback_used"] is True
    assert report["items"] == []
    assert report["generalization_level"] == "pending"


async def test_examiner_rejects_invalid_input():
    with pytest.raises(InvalidInputError):
        await run_examiner({})
    with pytest.raises(InvalidInputError):
        await run_examiner(_graph(), answers=["bad"])  # type: ignore[arg-type]


async def test_examiner_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(graph, *, materials=None, answers=None, llm=None, judge_llm=None):
        return {
            "items": [],
            "generalization_level": "pending",
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_examiner", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-4", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/verify", json={"graph": _graph()})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["learner_id"] == "u-4"
```


#### `tests/test_exceptions.py`

> 类型 `py` ｜ 大小 1.6KB ｜ 行数 49

```python
# tests/test_exceptions.py
import pytest

from backend.core.exceptions import (
    AgentExecutionError,
    AuthenticationError,
    DatabaseError,
    InvalidInputError,
    LearningDiagnoserError,
    LLMAPIError,
    PipelineError,
    RetryableLlmError,
    RuleValidationError,
)


def test_hierarchy():
    assert issubclass(LLMAPIError, LearningDiagnoserError)
    assert issubclass(RetryableLlmError, LLMAPIError)
    assert issubclass(AgentExecutionError, LearningDiagnoserError)
    assert issubclass(PipelineError, LearningDiagnoserError)
    assert issubclass(RuleValidationError, LearningDiagnoserError)
    assert issubclass(DatabaseError, LearningDiagnoserError)
    assert issubclass(InvalidInputError, LearningDiagnoserError)
    assert issubclass(AuthenticationError, LearningDiagnoserError)


def test_context_attributes():
    e = LLMAPIError("超时", agent_type="architect", details={"timeout": 30})
    assert e.agent_type == "architect"
    assert e.details == {"timeout": 30}
    assert str(e) == "超时"


def test_retryable_llm_error_carries_status_code():
    e = RetryableLlmError("429 限流", status_code=429, agent_type="architect")
    assert e.status_code == 429
    assert e.details["status_code"] == 429


def test_catch_all_with_base():
    with pytest.raises(LearningDiagnoserError) as ei:
        raise InvalidInputError("bad input")
    assert ei.value.details == {}


def test_auth_error_is_non_retryable_marker_only():
    # 认证错与可重试的 LLM 错误不属于同一分支（retry.py 里按类型分流）
    assert not issubclass(AuthenticationError, LLMAPIError)
```


#### `tests/test_h1_knowledge_info.py`

> 类型 `py` ｜ 大小 1.5KB ｜ 行数 51

```python
# tests/test_h1_knowledge_info.py
# H1 知识 vs 信息前置判别：路由 prompt 区分知识/信息；label=info 走记忆流程引导。
from backend.api.v1.unified_chat import (
    _LABEL_DISPLAY,
    _LABEL_TO_MODE,
    _ROUTE_PROMPT,
    _RouteResult,
    _llm_route,
)


class _Resp:
    def __init__(self, content: str):
        self.content = content


class _FakeRouteLLM:
    def __init__(self, content: str):
        self._content = content
        self.calls = 0

    async def ainvoke(self, prompt):  # noqa: ANN001
        self.calls += 1
        return _Resp(self._content)


def test_route_prompt_defines_knowledge_vs_info():
    assert "知识" in _ROUTE_PROMPT and "信息" in _ROUTE_PROMPT
    assert "- info" in _ROUTE_PROMPT
    assert "记忆流程" in _ROUTE_PROMPT


async def test_llm_route_accepts_info_label():
    llm = _FakeRouteLLM('{"label": "info", "reason": "这是一条需要记忆的事实信息"}')
    result = await _llm_route("秦始皇死于公元前210年", llm=llm)
    assert result.label == "info"
    assert result.execution_mode == "guidance"


def test_info_label_mapping_and_display():
    assert _LABEL_TO_MODE["info"] == "guidance"
    assert "信息" in _LABEL_DISPLAY["info"]
    assert _RouteResult(label="info", execution_mode="guidance", confidence=0.85, reason="x")


async def test_info_guidance_message():
    from backend.api.v1.unified_chat import _GUIDANCE

    g = _GUIDANCE["info"]
    assert "记忆" in g["message"] and "知识" in g["message"]
    assert g["action_url"] == ""
```


#### `tests/test_h2_verify_materials.py`

> 类型 `py` ｜ 大小 5.2KB ｜ 行数 138

```python
# tests/test_h2_verify_materials.py
# H2 验证材料前置打通：MaterialSmith 在制定材料阶段就生成 verify 验证要素，
# Examiner 优先承接这些 verify 材料，只为缺失子模型补题。
from backend.agents.examiner.graph import run_examiner
from backend.agents.material_smith.nodes import _material_dict, template_fallback


def _graph_two() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "name": "输入概念", "model_type": "discriminative"},
            {"id": "sm3", "role": "relation", "name": "联结模型", "model_type": "associative",
             "relation_type": "nonlinear", "mediators": ["topK"]},
        ],
        "deps": [{"from": "sm1", "to": "sm3", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm3"],
    }


class FakeExaminerLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeExaminerLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def test_material_dict_keeps_verify_fields():
    slot = {"material_id": "mat_sm1_verify_1", "submodel_id": "sm1", "type": "verify", "index": 1}
    out = _material_dict(
        {
            "title": "验证",
            "content": "未见情境题：请判断 X",
            "expected_answer": "按判据判断 X",
            "reasoning": "先归类再推测",
            "kind": "learn",
        },
        slot,
        _graph_two(),
    )
    assert out["expected_answer"] == "按判据判断 X"
    assert out["reasoning"] == "先归类再推测"
    assert out["kind"] == "learn"

    non_verify = _material_dict(
        {"title": "上料", "content": "上层材料", "kind": "learn"},
        {**slot, "material_id": "mat_sm1_upper_1", "type": "upper"},
        _graph_two(),
    )
    assert non_verify["kind"] is None


def test_template_fallback_verify_has_validation_fields():
    graph = _graph_two()
    slot = {"material_id": "mat_sm1_verify_1", "submodel_id": "sm1", "type": "verify", "index": 1}
    fb = template_fallback(graph, slot)
    assert fb["expected_answer"]
    assert fb["reasoning"]
    assert fb["kind"] == "learn"


async def test_examiner_reuses_verify_material_without_llm():
    materials = [
        {
            "material_id": "mat_sm1_verify_1",
            "submodel_id": "sm1",
            "type": "verify",
            "title": "验证·输入概念",
            "content": "未见情境：一个新材料是否属于输入概念？请说明判据。",
            "expected_answer": "按输入内涵的共有属性判别",
            "reasoning": "先抽取输入空间信号再归类",
            "kind": "learn",
        },
        {
            "material_id": "mat_sm3_verify_1",
            "submodel_id": "sm3",
            "type": "verify",
            "title": "验证·联结模型",
            "content": "未见情境：参数翻倍后输出方向如何变化？",
            "expected_answer": "按非线性关系推测变化方向",
            "reasoning": "先归类两个输入概念，再按映射规律推测",
            "kind": "learn",
        },
    ]
    fake = FakeExaminerLLM([RuntimeError("全部子模型已有 verify 材料，不应调用 LLM")])
    report = await run_examiner(_graph_two(), materials=materials, llm=fake)
    assert fake.calls == 0
    by_sid = {i["submodel_id"]: i for i in report["items"]}
    assert by_sid["sm1"]["question"] == materials[0]["content"]
    assert by_sid["sm1"]["expected_answer"] == "按输入内涵的共有属性判别"
    assert by_sid["sm1"]["source"] == "material_smith"
    assert by_sid["sm3"]["question"] == materials[1]["content"]
    assert by_sid["sm3"]["reasoning"] == "先归类两个输入概念，再按映射规律推测"


async def test_examiner_llm_only_fills_missing_submodels():
    materials = [
        {
            "material_id": "mat_sm1_verify_1",
            "submodel_id": "sm1",
            "type": "verify",
            "title": "验证·输入概念",
            "content": "制定材料阶段的验证题",
            "expected_answer": "要点A",
            "reasoning": "过程A",
            "kind": "learn",
        }
    ]
    fake = FakeExaminerLLM(
        [
            {
                "items": [
                    {
                        "submodel_id": "sm3",
                        "question": "新情境下关系方向如何变化？",
                        "expected_answer": "按非线性关系推测",
                        "reasoning": "依映射规律",
                        "kind": "learn",
                    }
                ]
            }
        ]
    )
    report = await run_examiner(_graph_two(), materials=materials, llm=fake)
    assert fake.calls == 1
    by_sid = {i["submodel_id"]: i for i in report["items"]}
    assert by_sid["sm1"]["question"] == "制定材料阶段的验证题"
    assert by_sid["sm3"]["question"] == "新情境下关系方向如何变化？"
    assert by_sid["sm3"]["expected_answer"] == "按非线性关系推测"
```


#### `tests/test_h3_knowledge_structure.py`

> 类型 `py` ｜ 大小 14.9KB ｜ 行数 417

```python
# tests/test_h3_knowledge_structure.py
# H3 知识结构库：跨会话持久层（系统初稿/学习者表述分层、mastery 写回、档案分组、API）。
import json
import uuid
from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI

import backend.api.v1.learning as learning_mod
from backend.db import learning_store
from backend.db.learning_store import (
    _system_draft,
    record_verification_mastery,
    save_learner_formulation,
    sync_knowledge_from_graph,
)
from backend.dependencies import get_current_user, get_db

UID = "59f80507-4782-4d94-8e55-1ba11c53a334"


class _FakeResult:
    def __init__(self, row=None, rows=None):
        self._row = row
        self._rows = rows or []

    def fetchone(self):
        return self._row

    def fetchall(self):
        return self._rows


class FakeDB:
    """记录 execute SQL/参数的假会话（不发真实 SQL）。"""

    def __init__(self, row=None, rows=None):
        self.calls: list[tuple[str, dict]] = []
        self._row = row
        self._rows = rows

    async def execute(self, stmt, params=None):  # noqa: ANN001
        self.calls.append((str(stmt), dict(params or {})))
        return _FakeResult(self._row, self._rows)


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "导数定义",
                "model_type": "discriminative",
                "input_space": {"signal": ["差商极限存在"], "notes": "函数增量与自变量增量之比趋于定值"},
                "output_space": {"concept": "可导", "negative": ["不可导"]},
                "contrast_set": ["不可导（尖点）"],
            },
            {
                "id": "sm2",
                "role": "relation",
                "name": "求导法则",
                "model_type": "associative",
                "relation_type": "linear",
                "mediators": ["线性算子"],
            },
        ],
        "deps": [{"from": "sm1", "to": "sm2", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm2"],
    }


def test_system_draft_discriminative_and_learner_separation():
    draft = _system_draft(_graph()["submodels"][0])
    assert "函数增量与自变量增量之比趋于定值" in draft["input_intro"]
    assert draft["output_intro"].startswith("可导")
    assert "不可导" in draft["output_intro"]
    assert "判别固定格式" in draft["mapping_rule"]
    assert "尖点" in draft["mapping_rule"]


def test_system_draft_uses_signals_when_no_notes():
    sub = {"id": "sm9", "name": "可导", "model_type": "discriminative",
           "input_space": {"signal": ["差商极限存在", "连续"]}, "output_space": {"concept": "可导", "negative": []}}
    draft = _system_draft(sub)
    assert "差商极限存在" in draft["input_intro"] and "连续" in draft["input_intro"]
    assert draft["output_intro"] == "可导"


def test_system_draft_associative():
    draft = _system_draft(_graph()["submodels"][1])
    assert "linear" in draft["mapping_rule"]
    assert "线性算子" in draft["mapping_rule"]


async def test_sync_knowledge_from_graph_upserts_each_submodel():
    db = FakeDB()
    n = await sync_knowledge_from_graph(
        db,
        user_id=UID,
        tenant_id="tenant_default",
        knowledge="求导法则",
        graph=_graph(),
    )
    assert n == 2
    assert len(db.calls) == 2
    sql, params = db.calls[0]
    assert "INSERT INTO learner_knowledge" in sql
    assert "ON CONFLICT (tenant_id, user_id, knowledge, submodel_id)" in sql
    # 更新时只替换系统初稿，保留已有学习者表述（两层分离）
    assert "jsonb_set(EXCLUDED.formulations, '{learner}'" in sql
    assert "learner_knowledge.formulations->'learner'" in sql
    assert params["sid"] == "sm1"
    assert params["knowledge"] == "求导法则"
    formulations = json.loads(params["formulations"])
    assert "system_draft" in formulations and formulations["learner"] == {}


async def test_sync_knowledge_from_graph_ignores_invalid_user():
    db = FakeDB()
    n = await sync_knowledge_from_graph(
        db, user_id="not-a-uuid", tenant_id="t", knowledge="求导法则", graph=_graph()
    )
    assert n == 0 and db.calls == []


async def test_record_verification_mastery_skips_unscored_items():
    db = FakeDB()
    verification = {
        "generalization_level": "low",
        "passed_submodels": ["sm1"],
        "items": [
            {"submodel_id": "sm1", "score": 0.8, "kind": "learn"},
            {"submodel_id": "sm2", "score": None, "kind": "learn"},  # 未判分不动 mastery
        ],
    }
    n = await record_verification_mastery(
        db,
        user_id=UID,
        tenant_id="tenant_default",
        knowledge="求导法则",
        graph=_graph(),
        verification=verification,
        round_no=1,
    )
    assert n == 1
    updates = [(s, p) for s, p in db.calls if "UPDATE learner_knowledge" in s]
    assert len(updates) == 1
    sql, params = updates[0]
    assert params["sid"] == "sm1"
    assert params["mastery"] == pytest.approx(0.8)
    ev = json.loads(params["ev"])
    assert ev[0]["type"] == "verification" and ev[0]["passed"] is True
    assert ev[0]["round"] == 1 and ev[0]["generalization_level"] == "low"
    assert "mastery_evidence" in sql and "history" in sql


async def test_record_verification_mastery_clamps_score():
    db = FakeDB()
    verification = {"items": [{"submodel_id": "sm1", "score": 1.6}]}
    await record_verification_mastery(
        db, user_id=UID, tenant_id="t", knowledge="k", graph=_graph(), verification=verification
    )
    updates = [p for s, p in db.calls if "UPDATE learner_knowledge" in s]
    assert updates and updates[0]["mastery"] == 1.0


async def test_save_learner_formulation_separates_from_system_draft():
    existing_row = SimpleNamespace(
        formulations={
            "system_draft": {"input_intro": "系统初稿", "output_intro": "初稿", "mapping_rule": "初稿"},
            "learner": {},
        }
    )
    returned = SimpleNamespace(
        id=uuid.uuid4(),
        knowledge="求导法则",
        knowledge_kind="knowledge",
        submodel_id="sm1",
        submodel_name="导数定义",
        model_type="discriminative",
        mastery_level=0.0,
        mastery_evidence=[],
        formulations={},
        source_graph=None,
        history=[],
        updated_at=None,
    )
    db = FakeDB(row=returned)
    # 第一次 execute 是 SELECT formulations，第二次是 INSERT ... RETURNING *
    db._row = existing_row
    orig_execute = db.execute

    async def execute(stmt, params=None):  # noqa: ANN001
        db.calls.append((str(stmt), dict(params or {})))
        if "SELECT formulations" in str(stmt):
            return _FakeResult(row=existing_row)
        return _FakeResult(row=returned)

    db.execute = execute  # type: ignore[method-assign]
    out = await save_learner_formulation(
        db,
        user_id=UID,
        tenant_id="tenant_default",
        knowledge="求导法则",
        submodel_id="sm1",
        input_intro="我理解的输入内涵",
        output_intro="我理解的输出内涵",
        mapping_rule="我理解的映射规律",
    )
    assert out is not None
    insert_calls = [(s, p) for s, p in db.calls if "INSERT INTO learner_knowledge" in s]
    assert len(insert_calls) == 1
    formulations = json.loads(insert_calls[0][1]["formulations"])
    assert formulations["system_draft"]["input_intro"] == "系统初稿"
    assert formulations["learner"]["input_intro"] == "我理解的输入内涵"
    assert formulations["learner"]["mapping_rule"] == "我理解的映射规律"
    assert "updated_at" in formulations["learner"]


async def test_save_learner_formulation_rejects_empty_inputs():
    db = FakeDB()
    assert (
        await save_learner_formulation(
            db, user_id=UID, tenant_id="t", knowledge="", submodel_id="sm1"
        )
        is None
    )
    assert db.calls == []


def test_group_knowledge_rows_groups_by_knowledge():
    rows = [
        {
            "knowledge": "求导法则",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm1",
            "submodel_name": "导数定义",
            "model_type": "discriminative",
            "mastery_level": 0.8,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": "2026-01-01T00:00:00",
        },
        {
            "knowledge": "求导法则",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm2",
            "submodel_name": "求导法则",
            "model_type": "associative",
            "mastery_level": 0.0,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": "2026-01-02T00:00:00",
        },
        {
            "knowledge": "极限",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm1",
            "submodel_name": "极限定义",
            "model_type": "discriminative",
            "mastery_level": 0.0,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": "2026-01-01T00:00:00",
        },
    ]
    groups = learning_mod._group_knowledge_rows(rows)
    assert [g["knowledge"] for g in groups] == ["求导法则", "极限"]
    assert [s["submodel_id"] for s in groups[0]["submodels"]] == ["sm1", "sm2"]
    assert groups[0]["updated_at"] == "2026-01-02T00:00:00"


# ── API ──────────────────────────────────────────────────────
def _app(db: FakeDB | None = None):
    app = FastAPI()
    app.include_router(learning_mod.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": UID, "role": "learner", "tenant_id": "tenant_default"}

    async def _fake_db():
        yield db or FakeDB()

    app.dependency_overrides[get_current_user] = _fake_user
    app.dependency_overrides[get_db] = _fake_db
    return app


async def test_knowledge_structure_api_returns_groups(monkeypatch):
    rows = [
        {
            "knowledge": "求导法则",
            "knowledge_kind": "knowledge",
            "submodel_id": "sm1",
            "submodel_name": "导数定义",
            "model_type": "discriminative",
            "mastery_level": 0.5,
            "mastery_evidence": [],
            "formulations": {"system_draft": {}, "learner": {}},
            "history": [],
            "updated_at": None,
        }
    ]

    async def fake_list(db, **kwargs):  # noqa: ANN001
        return rows

    monkeypatch.setattr(learning_mod, "list_knowledge_structure", fake_list)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/knowledge-structure")
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 1
    assert body["items"][0]["knowledge"] == "求导法则"
    assert body["items"][0]["submodels"][0]["mastery_level"] == 0.5


async def test_knowledge_sync_api_writes_mastery(monkeypatch):
    captured: dict[str, int] = {}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["sync"] = 2
        return 2

    async def fake_record(db, **kwargs):  # noqa: ANN001
        captured["mastery"] = 1
        return 1

    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    monkeypatch.setattr(learning_mod, "record_verification_mastery", fake_record)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/knowledge-structure/sync",
            json={
                "graph": _graph(),
                "knowledge": "求导法则",
                "verification": {
                    "items": [{"submodel_id": "sm1", "score": 0.9}],
                    "passed_submodels": ["sm1"],
                },
            },
        )
    assert r.status_code == 200
    body = r.json()
    assert body["synced"] == 2 and body["mastery_updated"] == 1
    assert captured == {"sync": 2, "mastery": 1}


async def test_put_formulation_api(monkeypatch):
    async def fake_save(db, **kwargs):  # noqa: ANN001
        return {"submodel_id": kwargs["submodel_id"], "formulations": {"learner": kwargs["input_intro"]}}

    monkeypatch.setattr(learning_mod, "save_learner_formulation", fake_save)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.put(
            "/api/v1/learning/knowledge-structure/formulation",
            json={"knowledge": "求导法则", "submodel_id": "sm1", "input_intro": "我的表述"},
        )
    assert r.status_code == 200
    assert r.json()["item"]["submodel_id"] == "sm1"


async def test_put_formulation_api_422_when_store_returns_none(monkeypatch):
    async def fake_save(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "save_learner_formulation", fake_save)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.put(
            "/api/v1/learning/knowledge-structure/formulation",
            json={"knowledge": "求导法则", "submodel_id": "sm1"},
        )
    assert r.status_code == 422


async def test_verify_api_writes_mastery_via_store(monkeypatch):
    captured: dict[str, object] = {}

    async def fake_examiner(graph, materials=None, answers=None):  # noqa: ANN001
        return {
            "items": [{"submodel_id": "sm1", "score": 0.7, "kind": "learn"}],
            "passed_submodels": ["sm1"],
            "generalization_level": "medium",
        }

    async def fake_record(db, **kwargs):  # noqa: ANN001
        captured.update(kwargs)
        return 1

    monkeypatch.setattr(learning_mod, "run_examiner", fake_examiner)
    monkeypatch.setattr(learning_mod, "record_verification_mastery", fake_record)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/verify",
            json={"graph": {**_graph(), "knowledge": "求导法则"}, "answers": {"sm1": "答案"}},
        )
    assert r.status_code == 200
    assert captured["knowledge"] == "求导法则"
    assert captured["verification"]["generalization_level"] == "medium"


def test_learning_store_module_exports():
    # 保证测试用的 store 模块与 learning API 引用同一份实现
    assert learning_store.fetch_learning_session is not None
```


#### `tests/test_h4_learning_loop.py`

> 类型 `py` ｜ 大小 23.0KB ｜ 行数 557

```python
# tests/test_h4_learning_loop.py
# H4 学习五步循环状态机（以子模型为单位、复诊回到评估学况）与学习会话接口（断点续学）。
import httpx
import pytest
from fastapi import FastAPI

import backend.api.v1.learning as learning_mod
from backend.core.learning_loop import (
    STAGES,
    current_coach_stage,
    execute_step,
    new_session_state,
    normalize_state,
)
from backend.dependencies import get_current_user, get_db

UID = "59f80507-4782-4d94-8e55-1ba11c53a334"


def _graph() -> dict:
    return {
        "knowledge_class": "relation_with_context",
        "submodels": [
            {"id": "sm1", "role": "input_concept", "name": "导数定义", "model_type": "discriminative"},
            {"id": "sm2", "role": "relation", "name": "求导法则", "model_type": "associative"},
        ],
        "deps": [{"from": "sm1", "to": "sm2", "kind": "required"}],
        "entry": ["sm1"],
        "exit": ["sm2"],
    }


class Fakes:
    """记录调用参数的一套假 Agent 函数。"""

    def __init__(self, *, stages: int = 2, coach_empty: bool = False):
        self.calls: list[tuple[str, dict]] = []
        self.stages = stages
        self.coach_empty = coach_empty

    async def architect(self, knowledge):
        self.calls.append(("architect", {"knowledge": knowledge}))
        return {"status": "ok", "graph": _graph(), "issues": []}

    async def diagnose(self, graph, profile=None, verification=None):
        self.calls.append(
            ("diagnostician", {"profile": profile, "verification": verification})
        )
        return {
            "status": "ok",
            "recommended_direction": "bottom_up",
            "summary": "零基础",
            "items": [],
        }

    async def smith(self, graph):
        self.calls.append(("material_smith", {}))
        return {"materials": [{"material_id": "m1", "submodel_id": "sm1", "type": "upper"}], "degraded_count": 0}

    async def critic(self, graph, materials):
        self.calls.append(("critic", {"materials_count": len(materials)}))
        return {"scores": {"C1": 5}, "issues": [], "passed": True}

    async def coach(self, graph, materials, direction=None, diagnosis=None):
        self.calls.append(("coach", {"direction": direction, "has_diagnosis": diagnosis is not None}))
        if self.coach_empty:
            return {"direction": direction or "bottom_up", "stages": [], "total_steps": 0}
        stages = [
            {
                "phase": "orient" if i == 0 else "demo",
                "phase_label": "定向" if i == 0 else "示范",
                "submodel_id": "sm1",
                "submodel_name": "导数定义",
                "title": f"阶段 {i}",
            }
            for i in range(self.stages)
        ]
        return {"direction": direction or "bottom_up", "stages": stages, "total_steps": len(stages)}

    async def examiner(self, graph, materials=None, answers=None):
        self.calls.append(("examiner", {"answers": answers}))
        if not answers:
            return {
                "items": [
                    {"submodel_id": "sm1", "score": None, "kind": "learn", "question": "未见题"},
                    {"submodel_id": "sm2", "score": None, "kind": "learn", "question": "未见题2"},
                ],
                "generalization_level": "pending",
            }
        return {
            "items": [
                {"submodel_id": "sm1", "score": 0.9, "kind": "learn"},
                {"submodel_id": "sm2", "score": 0.4, "kind": "learn"},
            ],
            "passed_submodels": ["sm1"],
            "failed_submodels": ["sm2"],
            "average_score": 0.65,
            "generalization_level": "low",
        }

    async def replanner(self, report, diagnosis=None, failure_history=None):
        self.calls.append(("replanner", {"failure_history": list(failure_history or [])}))
        if report.get("generalization_level") == "high":
            return {"action": "continue", "next_step": "done", "dominant_failure": "", "reason": "达标"}
        return {
            "action": "rematerialize",
            "next_step": "evaluate",
            "dominant_failure": "下层丢失",
            "reason": "缺少下层例述",
        }


def _kwargs(fakes: Fakes) -> dict:
    return {
        "architect_fn": fakes.architect,
        "diagnostician_fn": fakes.diagnose,
        "material_smith_fn": fakes.smith,
        "critic_fn": fakes.critic,
        "coach_fn": fakes.coach,
        "examiner_fn": fakes.examiner,
        "replanner_fn": fakes.replanner,
    }


# ── 状态构造 ────────────────────────────────────────────────
def test_new_session_state_cleans_knowledge_and_defaults():
    st = new_session_state("我想学求导法则")
    assert st["knowledge"] == "求导法则"
    assert st["stage"] == "describe"
    assert st["round"] == 1 and st["timeline"] == [] and st["materials"] == []


def test_new_session_state_starts_from_evaluate_when_graph_given():
    st = new_session_state("求导法则", graph=_graph())
    assert st["stage"] == "evaluate"
    assert st["graph"]["submodels"][0]["id"] == "sm1"


def test_new_session_state_rejects_empty_and_bad_stage():
    with pytest.raises(ValueError):
        new_session_state("   ")
    assert new_session_state("求导法则", stage="bogus")["stage"] == "describe"
    assert set(STAGES) >= {"describe", "evaluate", "materials", "inherit", "verify", "replan", "done"}


def test_normalize_state_fills_missing_fields():
    st = normalize_state({"knowledge": "求导法则", "stage": "evaluate"})
    assert st["materials"] == [] and st["round"] == 1
    assert st["current_submodel_id"] is None and st["failure_history"] == []


# ── 五步循环单步推进 ────────────────────────────────────────
async def test_describe_step_calls_architect_and_moves_to_evaluate():
    fakes = Fakes()
    st = new_session_state("我想学求导法则")
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert fakes.calls[0] == ("architect", {"knowledge": "求导法则"})
    assert ev["type"] == "describe" and ev["submodel_count"] == 2
    assert s["stage"] == "evaluate"
    assert s["graph"]["knowledge"] == "求导法则"


async def test_describe_failure_stays_on_describe():
    fakes = Fakes()

    async def failing_arch(knowledge):
        return {"status": "failed", "graph": None, "issues": [{"rule": "R1"}], "error": "拆解失败"}

    st = new_session_state("求导法则")
    out = await execute_step(st, **{**_kwargs(fakes), "architect_fn": failing_arch})
    s, ev = out["session"], out["event"]
    assert ev["type"] == "describe" and ev["status"] == "failed"
    assert s["stage"] == "describe" and s["last_error"] == "拆解失败"
    assert s["graph"] is None


async def test_evaluate_step_passes_profile_and_verification_feedback():
    fakes = Fakes()
    st = new_session_state(
        "求导法则", graph=_graph(), profile={"goal": "求导"}, verification={"generalization_level": "low"}
    )
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert fakes.calls[0][0] == "diagnostician"
    assert fakes.calls[0][1]["profile"] == {"goal": "求导"}
    assert fakes.calls[0][1]["verification"] == {"generalization_level": "low"}
    assert ev["type"] == "evaluate" and ev["recommended_direction"] == "bottom_up"
    assert s["stage"] == "materials" and s["diagnosis"]["summary"] == "零基础"


async def test_materials_step_runs_smith_and_critic():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "materials"
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert [c[0] for c in fakes.calls] == ["material_smith", "critic"]
    assert s["materials"] == [{"material_id": "m1", "submodel_id": "sm1", "type": "upper"}]
    assert s["critic"]["passed"] is True
    assert ev["type"] == "materials" and ev["materials_count"] == 1
    assert s["stage"] == "inherit"


async def test_inherit_step_advances_by_submodel_and_finishes_into_verify():
    fakes = Fakes(stages=2)
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "inherit"

    first = await execute_step(st, **_kwargs(fakes))
    s, ev = first["session"], first["event"]
    assert fakes.calls[0][0] == "coach"
    assert fakes.calls[0][1]["direction"] is None
    assert ev["type"] == "inherit_start"
    assert s["stage"] == "inherit" and s["cursor"] == 0
    assert s["phase"] == "orient" and s["current_submodel_id"] == "sm1"
    assert current_coach_stage(s)["phase"] == "orient"

    second = await execute_step(s, advance=True, **_kwargs(fakes))
    s2, ev2 = second["session"], second["event"]
    assert ev2["type"] == "inherit_advance" and ev2["cursor"] == 1
    assert s2["phase"] == "demo" and s2["stage"] == "inherit"

    third = await execute_step(s2, advance=True, **_kwargs(fakes))
    s3, ev3 = third["session"], third["event"]
    assert ev3["type"] == "inherit_done" and ev3["stage"] == "verify"
    assert s3["stage"] == "verify" and s3["cursor"] == 0 and s3["phase"] is None


async def test_inherit_without_stages_goes_to_verify():
    fakes = Fakes(coach_empty=True)
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "inherit"
    out = await execute_step(st, **_kwargs(fakes))
    assert out["session"]["stage"] == "verify"
    assert out["event"]["type"] == "inherit_done"


async def test_verify_step_questions_then_grade_then_replan():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "verify"
    out = await execute_step(st, **_kwargs(fakes))
    s, ev = out["session"], out["event"]
    assert ev["type"] == "verify_questions" and len(ev["items"]) == 2
    assert s["stage"] == "verify" and s["verification"]["generalization_level"] == "pending"

    # 待验证（pending）期间重复进入不重复调用 LLM 出题
    again = await execute_step(s, **_kwargs(fakes))
    assert again["event"]["type"] == "verify_questions"
    assert [c[0] for c in fakes.calls].count("examiner") == 1

    graded = await execute_step(s, answers={"sm1": "答案1", "sm2": "答案2"}, **_kwargs(fakes))
    s2, ev2 = graded["session"], graded["event"]
    assert ev2["type"] == "verify_graded" and ev2["stage"] == "replan"
    assert ev2["passed_submodels"] == ["sm1"] and ev2["failed_submodels"] == ["sm2"]
    assert s2["stage"] == "replan" and s2["verification"]["generalization_level"] == "low"


async def test_replan_rematerialize_returns_to_evaluate_not_first_screen():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "verify"
    graded = await execute_step(st, answers={"sm1": "a", "sm2": "b"}, **_kwargs(fakes))
    s = graded["session"]

    out = await execute_step(s, **_kwargs(fakes))
    s2, ev = out["session"], out["event"]
    assert ev["type"] == "replan" and ev["stage"] == "evaluate"
    assert s2["stage"] == "evaluate"  # 复诊后回到诊断步，而非描述知识第一屏
    assert s2["round"] == 2
    assert s2["failure_history"] == ["下层丢失"]
    assert s2["timeline"][0]["round"] == 1
    assert s2["timeline"][0]["dominant_failure"] == "下层丢失"
    assert s2["timeline"][0]["action"] == "rematerialize"
    assert s2["coach_plan"] is None and s2["cursor"] == 0
    assert fakes.calls[-1] == ("replanner", {"failure_history": []})


async def test_replan_rebuild_graph_returns_to_describe():
    fakes = Fakes()

    async def rebuild(report, diagnosis=None, failure_history=None):
        return {"action": "rebuild_graph", "next_step": "describe", "dominant_failure": "下上错配", "reason": "需重拆"}

    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "replan"
    st["verification"] = {"generalization_level": "none", "failed_submodels": ["sm1"]}
    out = await execute_step(st, **{**_kwargs(fakes), "replanner_fn": rebuild})
    s, ev = out["session"], out["event"]
    assert ev["stage"] == "describe"
    assert s["stage"] == "describe" and s["round"] == 2
    assert s["failure_history"] == ["下上错配"]


async def test_replan_continue_done_and_pending():
    fakes = Fakes()

    async def done_replan(report, diagnosis=None, failure_history=None):
        return {"action": "continue", "next_step": "done", "dominant_failure": "", "reason": "泛化达标"}

    st = new_session_state("求导法则", graph=_graph())
    st["stage"] = "replan"
    st["verification"] = {"generalization_level": "high"}
    out = await execute_step(st, **{**_kwargs(fakes), "replanner_fn": done_replan})
    assert out["session"]["stage"] == "done" and out["event"]["stage"] == "done"

    async def pending_replan(report, diagnosis=None, failure_history=None):
        return {"action": "continue", "next_step": "verify", "dominant_failure": "", "reason": "仍待验证"}

    st2 = new_session_state("求导法则", graph=_graph())
    st2["stage"] = "replan"
    st2["verification"] = {"generalization_level": "pending"}
    out2 = await execute_step(st2, **{**_kwargs(fakes), "replanner_fn": pending_replan})
    assert out2["session"]["stage"] == "verify" and out2["event"]["stage"] == "verify"


@pytest.mark.parametrize("stage", ["evaluate", "materials", "inherit", "verify"])
async def test_missing_graph_redirects_back_to_describe(stage):
    fakes = Fakes()
    st = new_session_state("求导法则")
    st["stage"] = stage
    out = await execute_step(st, **_kwargs(fakes))
    assert out["session"]["stage"] == "describe"
    assert out["event"]["stage"] == "describe" and out["event"]["error"]


async def test_done_stage_is_noop():
    fakes = Fakes()
    st = new_session_state("求导法则", graph=_graph(), stage="done")
    out = await execute_step(st, **_kwargs(fakes))
    assert out["event"] == {"type": "done", "stage": "done"} and fakes.calls == []


# ── 学习会话 API（断点续学 / 五步编排落库）──────────────────
def _app(db=None):
    app = FastAPI()
    app.include_router(learning_mod.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": UID, "role": "learner", "tenant_id": "tenant_default"}

    class _FakeDB:
        pass

    async def _fake_db():
        yield db or _FakeDB()

    app.dependency_overrides[get_current_user] = _fake_user
    app.dependency_overrides[get_db] = _fake_db
    return app


async def test_start_session_cleans_knowledge_and_skips_sync_without_graph(monkeypatch):
    captured: dict = {}

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        captured["state"] = kwargs["state"]
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["synced"] = True
        return 1

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-h4-1", "knowledge": "我想学求导法则"},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["resumed"] is False
    assert body["session"]["knowledge"] == "求导法则"
    assert body["stage"] == "describe" and body["current_stage"] is None
    assert captured["state"]["stage"] == "describe"
    assert "synced" not in captured  # 无 graph 不写知识结构


async def test_start_session_with_graph_starts_at_evaluate_and_syncs(monkeypatch):
    captured: dict = {}

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["sync_kwargs"] = kwargs
        return 2

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-h4-2", "knowledge": "求导法则", "graph": _graph()},
        )
    assert r.status_code == 200
    assert r.json()["stage"] == "evaluate"
    assert captured["sync_kwargs"]["knowledge"] == "求导法则"


async def test_start_session_resumes_existing(monkeypatch):
    existing = new_session_state("求导法则", graph=_graph(), session_id="s-old")
    existing["stage"] = "verify"
    existing["cursor"] = 2

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return existing

    async def forbidden_upsert(db, **kwargs):  # noqa: ANN001
        raise AssertionError("恢复已有会话不应重新 upsert")

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", forbidden_upsert)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-old", "knowledge": "求导法则"},
        )
    assert r.status_code == 200
    body = r.json()
    assert body["resumed"] is True
    assert body["stage"] == "verify" and body["session"]["cursor"] == 2


async def test_get_session_404_and_restore(monkeypatch):
    state = new_session_state("求导法则", graph=_graph(), session_id="s-h4")
    state["stage"] = "inherit"
    state["coach_plan"] = {"stages": [{"phase": "orient", "submodel_id": "sm1", "title": "定向"}]}
    state["cursor"] = 0

    async def none_fetch(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "fetch_learning_session", none_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/sessions/missing")
    assert r.status_code == 404

    async def some_fetch(db, **kwargs):  # noqa: ANN001
        return state

    monkeypatch.setattr(learning_mod, "fetch_learning_session", some_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/sessions/s-h4")
    assert r.status_code == 200
    body = r.json()
    assert body["stage"] == "inherit"
    assert body["current_stage"]["phase"] == "orient"
    assert body["current_submodel_id"] == "sm1"


async def test_step_endpoint_persists_and_hooks_sync_and_mastery(monkeypatch):
    captured: dict = {"sync": 0, "mastery": 0}
    state = new_session_state("求导法则", graph=_graph(), session_id="s-step")
    state["stage"] = "verify"

    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return state

    async def fake_upsert(db, **kwargs):  # noqa: ANN001
        captured["saved"] = kwargs["state"]
        return {**kwargs["state"], "session_id": kwargs["session_id"]}

    async def fake_sync(db, **kwargs):  # noqa: ANN001
        captured["sync"] += 1
        return 1

    async def fake_record(db, **kwargs):  # noqa: ANN001
        captured["mastery"] += 1
        captured["round"] = kwargs.get("round_no")
        return 1

    async def fake_execute(raw, *, answers=None, advance=False):  # noqa: ANN001
        s = dict(raw)
        if answers:
            s["stage"] = "replan"
            s["verification"] = {"items": [{"submodel_id": "sm1", "score": 0.8}], "passed_submodels": ["sm1"]}
            return {"session": s, "event": {"type": "verify_graded", "stage": "replan"}}
        s["stage"] = "describe"
        s["graph"] = {**_graph(), "knowledge": "求导法则"}
        return {"session": s, "event": {"type": "describe", "status": "ok", "stage": "evaluate"}}

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    monkeypatch.setattr(learning_mod, "upsert_learning_session", fake_upsert)
    monkeypatch.setattr(learning_mod, "sync_knowledge_from_graph", fake_sync)
    monkeypatch.setattr(learning_mod, "record_verification_mastery", fake_record)
    monkeypatch.setattr(learning_mod, "execute_step", fake_execute)

    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r1 = await client.post("/api/v1/learning/sessions/s-step/step", json={})
        r2 = await client.post(
            "/api/v1/learning/sessions/s-step/step", json={"answers": {"sm1": "答案"}}
        )
    assert r1.status_code == 200
    b1 = r1.json()
    assert b1["event"]["type"] == "describe" and b1["next_stage"] == "describe"
    assert captured["sync"] == 1
    assert r2.status_code == 200
    b2 = r2.json()
    assert b2["event"]["type"] == "verify_graded" and b2["next_stage"] == "replan"
    assert captured["mastery"] == 1 and captured["round"] == 1


async def test_step_endpoint_404_for_missing_session(monkeypatch):
    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/sessions/nope/step", json={})
    assert r.status_code == 404


async def test_list_sessions_endpoint(monkeypatch):
    async def fake_list(db, **kwargs):  # noqa: ANN001
        return [
            {"session_id": "s-1", "knowledge": "求导法则", "stage": "verify", "round": 2, "updated_at": None}
        ]

    monkeypatch.setattr(learning_mod, "list_learning_sessions", fake_list)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/learning/sessions")
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == 1 and body["items"][0]["session_id"] == "s-1"


async def test_start_session_rejects_blank_knowledge(monkeypatch):
    async def fake_fetch(db, **kwargs):  # noqa: ANN001
        return None

    monkeypatch.setattr(learning_mod, "fetch_learning_session", fake_fetch)
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/learning/sessions/start",
            json={"session_id": "s-blank", "knowledge": "   "},
        )
    assert r.status_code == 422
```


#### `tests/test_h5_pipeline_stream.py`

> 类型 `py` ｜ 大小 4.8KB ｜ 行数 144

```python
# tests/test_h5_pipeline_stream.py
# H5：全链路 SSE（教师/调试视图）progress → result → done，与 /run 同链路并落库。
import json

import httpx
from fastapi import FastAPI

import backend.api.v1.pipeline as pipeline_api
from backend.dependencies import get_current_user

UID = "59f80507-4782-4d94-8e55-1ba11c53a334"


class _NullCtx:
    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class FakeSession:
    def __init__(self):
        self.committed = False

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False

    def begin_nested(self):
        return _NullCtx()

    async def commit(self):
        self.committed = True


def _app():
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    app = FastAPI()
    app.include_router(pipeline_api.router, prefix="/api/v1/pipeline")

    async def _fake_user():
        return {"user_id": UID, "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user
    return app


def _fake_result() -> dict:
    return {
        "knowledge": "求导法则",
        "status": "ok",
        "fully_valid": True,
        "target_graph": {
            "knowledge_class": "concept_only",
            "submodels": [{"id": "sm1", "role": "input_concept", "model_type": "discriminative"}],
            "deps": [],
            "entry": ["sm1"],
            "exit": ["sm1"],
        },
        "materials": [],
    }


async def test_pipeline_stream_emits_progress_result_done(monkeypatch):
    session = FakeSession()
    saved: dict = {}

    async def fake_iter(knowledge, *, knowledge_class="auto", max_repair=2):
        yield ("progress", "architect")
        yield ("progress", "material_smith")
        yield ("progress", "critic")
        yield ("result", _fake_result())

    async def fake_save(s, result, **kwargs):  # noqa: ANN001
        saved["committed_before"] = s.committed
        return {"run_id": "run-1", "target_graph_id": "g-1", "material_set_id": "m-1"}

    async def fake_sync(s, **kwargs):  # noqa: ANN001
        saved["synced"] = kwargs["knowledge"]
        return 1

    monkeypatch.setattr(pipeline_api, "iter_pipeline", fake_iter)
    monkeypatch.setattr(pipeline_api, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(pipeline_api, "save_pipeline_result", fake_save)
    monkeypatch.setattr(pipeline_api, "sync_knowledge_from_graph", fake_sync)

    events: list[dict] = []
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream(
            "POST", "/api/v1/pipeline/stream", json={"knowledge": "求导法则"}
        ) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))

    assert [e["type"] for e in events] == ["progress", "progress", "progress", "result", "done"]
    assert [e["stage"] for e in events[:3]] == ["architect", "material_smith", "critic"]
    assert events[0]["label"] == "正在拆解渐构靶图..."
    result = events[3]["result"]
    assert result["run_id"] == "run-1" and result["fully_valid"] is True
    assert saved["committed_before"] is False
    assert saved["synced"] == "求导法则"
    assert session.committed is True


async def test_pipeline_stream_emits_error_on_exception(monkeypatch):
    session = FakeSession()

    async def failing_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        raise RuntimeError("boom")

    monkeypatch.setattr(pipeline_api, "iter_pipeline", failing_iter)
    monkeypatch.setattr(pipeline_api, "AsyncSessionLocal", lambda: session)

    events: list[dict] = []
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream(
            "POST", "/api/v1/pipeline/stream", json={"knowledge": "求导法则"}
        ) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))

    assert [e["type"] for e in events] == ["progress", "error"]
    assert "异常" in events[1]["message"]


async def test_pipeline_stream_requires_knowledge(monkeypatch):
    events: list[dict] = []
    transport = httpx.ASGITransport(app=_app())
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/api/v1/pipeline/stream", json={"knowledge": ""})
    assert resp.status_code == 422 and events == []
```


#### `tests/test_intake.py`

> 类型 `py` ｜ 大小 5.4KB ｜ 行数 156

```python
# tests/test_intake.py
# F1 Intake 学情采集 Agent 验证：图装配 / 抽取与合并 / 既有画像合并 / 先验回退 / 三层兜底 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.intake.graph import INTAKE_GRAPH, run_intake
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user


class FakeIntakeLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeIntakeLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def test_graph_has_expected_nodes():
    assert {"extract", "merge"} <= set(INTAKE_GRAPH.get_graph().nodes.keys())


async def test_run_intake_extracts_profile():
    fake = FakeIntakeLLM(
        [
            {
                "goal": "RAG 召回率优化",
                "known": ["BM25", "向量检索"],
                "preferred_direction": "top_down",
                "positive_transfer": ["信息检索基础"],
                "negative_transfer": ["准确率"],
                "notes": "做过搜索业务",
            }
        ]
    )
    out = await run_intake("我想学 RAG 召回率优化，我学过 BM25 和向量检索", llm=fake)
    assert out["status"] == "ok"
    assert out["fallback_used"] is False
    p = out["profile"]
    assert p["goal"] == "RAG 召回率优化"
    assert p["known"] == ["BM25", "向量检索"]
    assert p["preferred_direction"] == "top_down"
    assert p["transfer"] == {"positive": ["信息检索基础"], "negative": ["准确率"]}
    assert p["source"] == "conversation"
    assert fake.calls == 1


async def test_run_intake_merges_existing_profile():
    existing = {
        "goal": "旧目标",
        "known": ["线性代数"],
        "preferred_direction": "top_down",
        "transfer": {"positive": ["矩阵"], "negative": []},
        "notes": "旧备注",
        "source": "conversation",
    }
    fake = FakeIntakeLLM(
        [
            {
                "goal": "",
                "known": ["概率论", "线性代数"],
                "preferred_direction": "",
                "positive_transfer": ["统计"],
                "negative_transfer": [],
                "notes": "",
            }
        ]
    )
    out = await run_intake(
        "继续学", existing_profile=existing, goal_hint="新目标", llm=fake
    )
    p = out["profile"]
    assert p["goal"] == "旧目标"  # 抽取 goal 空 → 沿用既有目标（goal_hint 仅当两者都空时兑底）
    assert p["known"] == ["线性代数", "概率论"]  # 合并保序去重
    assert p["preferred_direction"] == "top_down"  # 抽取空 → 沿用既有
    assert p["transfer"]["positive"] == ["矩阵", "统计"]


async def test_run_intake_invalid_direction_falls_back_bottom_up():
    fake = FakeIntakeLLM(
        [{"goal": "x", "known": [], "preferred_direction": "random"}]
    )
    out = await run_intake("随便学点", llm=fake)
    assert out["profile"]["preferred_direction"] == "bottom_up"


async def test_run_intake_accepts_message_list():
    fake = FakeIntakeLLM(
        [{"goal": "函数", "known": [], "preferred_direction": "mixed"}]
    )
    msgs = [
        {"role": "assistant", "content": "你好，想学什么？"},
        {"role": "user", "content": "我想学函数"},
    ]
    out = await run_intake(msgs, llm=fake)
    assert out["status"] == "ok"
    assert out["profile"]["goal"] == "函数"
    assert out["profile"]["preferred_direction"] == "mixed"


async def test_run_intake_rejects_empty_input():
    with pytest.raises(InvalidInputError):
        await run_intake("   ")
    with pytest.raises(InvalidInputError):
        await run_intake([])


async def test_run_intake_llm_failure_falls_to_prior(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeIntakeLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    out = await run_intake("我想学函数", llm=fake)
    assert fake.calls == 3  # 首次 + 2 次重试
    assert out["status"] == "fallback"
    assert out["fallback_used"] is True
    p = out["profile"]
    assert p["source"] == "default_prior"
    assert p["preferred_direction"] == "bottom_up"
    assert p["goal"] == "我想学函数"


async def test_intake_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(conversation, *, existing_profile=None, goal_hint="", llm=None):
        return {
            "profile": {"goal": "函数", "known": []},
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_intake", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-1", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/intake", json={"conversation": "我想学函数"})
    assert r.status_code == 200
    body = r.json()
    assert body["profile"]["goal"] == "函数"
    assert body["learner_id"] == "u-1"
```


#### `tests/test_integration_chat.py`

> 类型 `py` ｜ 大小 3.2KB ｜ 行数 95

```python
# tests/test_integration_chat.py
# C3 集成验证：统一入口挂到 /api/v1/chat/stream、CORS 中间件生效、走真实 JWT 的 SSE 流。
import json

import pytest
from httpx import ASGITransport, AsyncClient
from sse_starlette.sse import AppStatus

from backend.db.seed import seed_users
from backend.dependencies import engine
from backend.main import app


@pytest.fixture(autouse=True)
def _fake_chat_memory(monkeypatch):
    """多轮记忆调用 fake 化：本文件聚焦路由挂载/CORS/JWT，不写真实对话历史。"""
    from backend.api.v1 import unified_chat

    async def _fake_load(user_id, session_id, *, window_size=10, db=None):
        return {"messages": [], "summary": "", "turn_count": 0}

    async def _fake_record(user_id, session_id, user_message, assistant_message, **kwargs):
        return {"turn_count": 1, "summary": "", "should_summarize": False}

    async def _fake_save(db, **kwargs):
        return 1

    monkeypatch.setattr(unified_chat, "load_chat_history", _fake_load)
    monkeypatch.setattr(unified_chat, "record_chat_turn", _fake_record)
    monkeypatch.setattr(unified_chat, "save_chat_turn", _fake_save)


@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


def test_chat_route_is_mounted():
    paths = {getattr(r, "path", "") for r in app.routes}
    assert "/api/v1/chat/stream" in paths
    assert "/api/v1/pipeline/run" in paths
    assert "/api/v1/auth/login" in paths


def test_cors_middleware_installed():
    names = [getattr(m, "cls", type(m)).__name__ for m in app.user_middleware]
    assert "CORSMiddleware" in names


async def test_chat_stream_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post(
            "/api/v1/chat/stream",
            json={"session_id": "s1", "message": "你好"},
        )
        assert r.status_code in (401, 403)


async def test_chat_stream_end_to_end_with_real_token():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        await seed_users()
        r = await client.post(
            "/api/v1/auth/login",
            json={"username": "learner@example.com", "password": "Learner@123456"},
        )
        assert r.status_code == 200
        token = r.json()["access_token"]

        events = []
        async with client.stream(
            "POST",
            "/api/v1/chat/stream",
            json={"session_id": "e2e-1", "message": "你好"},
            headers={"Authorization": f"Bearer {token}"},
        ) as resp:
            assert resp.status_code == 200
            assert resp.headers["content-type"].startswith("text/event-stream")
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))

        assert [e["type"] for e in events] == ["token", "done"]
        assert "学诊" in events[0]["content"]
```


#### `tests/test_knowledge.py`

> 类型 `py` ｜ 大小 3.2KB ｜ 行数 89

```python
# tests/test_knowledge.py
# 知识点清洗（G1）：extract_knowledge 纯函数 + 统一入口 build_graph/full_pipeline 接线。
import pytest

from backend.api.v1 import unified_chat
from backend.api.v1.unified_chat import UnifiedChatRequest
from backend.core.knowledge import extract_knowledge
from backend.core.orchestrator import run_pipeline


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("我想学求导法则", "求导法则"),
        ("我想学求导法则。", "求导法则"),
        ("我想学习一下求导法则！", "求导法则"),
        ("我要学习 导数的定义", "导数的定义"),
        ("帮我学一下「求导法则」", "求导法则"),
        ("怎么学求导法则？", "求导法则"),
        ("请问什么是向量召回", "什么是向量召回"),
        (" 求导法则 ", "求导法则"),
        ("学习观", "学习观"),
        ("求导法则", "求导法则"),
        ("我想学", "我想学"),
        ("", ""),
    ],
)
def test_extract_knowledge(raw, expected):
    assert extract_knowledge(raw) == expected


async def test_run_pipeline_cleans_knowledge():
    received: dict = {}

    async def _architect(knowledge, *, knowledge_class="auto", max_repair=2):
        received["knowledge"] = knowledge
        return {
            "graph": {"knowledge_class": "concept_only", "submodels": []},
            "status": "ok",
            "issues": [],
            "attempt": 1,
        }

    async def _smith(graph):
        return {"materials": [], "issues": [], "degraded_count": 0, "slot_count": 0}

    async def _critic(graph, materials):
        return {"scores": {}, "issues": [], "passed": True}

    result = await run_pipeline(
        "我想学求导法则",
        architect_fn=_architect,
        material_smith_fn=_smith,
        critic_fn=_critic,
    )
    assert received["knowledge"] == "求导法则"
    assert result["knowledge"] == "求导法则"


async def test_unified_chat_build_graph_passes_cleaned_knowledge(monkeypatch):
    captured: dict = {}

    async def _fake_architect(knowledge, **kwargs):
        captured["knowledge"] = knowledge
        return {"graph": {"knowledge": knowledge}, "status": "ok", "issues": [], "attempt": 1}

    monkeypatch.setattr(unified_chat, "run_architect", _fake_architect)
    req = UnifiedChatRequest(session_id="s1", message="我想学求导法则")
    events = [ev async for ev in unified_chat._stream_build_graph(req)]
    assert captured["knowledge"] == "求导法则"
    assert "求导法则" in events[-1]["data"]


async def test_unified_chat_pipeline_passes_cleaned_knowledge(monkeypatch):
    captured: dict = {}

    async def _fake_iter(knowledge, **kwargs):
        captured["knowledge"] = knowledge
        yield ("progress", "architect")
        raise RuntimeError("stop here")

    monkeypatch.setattr(unified_chat, "iter_pipeline", _fake_iter)
    monkeypatch.setattr(
        unified_chat, "AsyncSessionLocal", lambda: None
    )  # 不会走到落库（fake iter 抛错）
    req = UnifiedChatRequest(session_id="s1", message="我想学求导法则")
    events = [ev async for ev in unified_chat._stream_pipeline(req, {"user_id": "u1"})]
    assert captured["knowledge"] == "求导法则"
    assert any("error" in ev["data"] for ev in events)
```


#### `tests/test_llm_factory.py`

> 类型 `py` ｜ 大小 1.0KB ｜ 行数 42

```python
# tests/test_llm_factory.py
import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable
from pydantic import BaseModel

from backend.core.llm_factory import LLMFactory


class Demo(BaseModel):
    name: str


def test_get_llm_returns_chat_model():
    LLMFactory.clear_cache()
    llm = LLMFactory.get_llm("architect")
    assert isinstance(llm, BaseChatModel)


def test_get_llm_same_params_cached():
    LLMFactory.clear_cache()
    llm = LLMFactory.get_llm("critic")
    assert LLMFactory.get_llm("critic") is llm


def test_unknown_agent_type_raises():
    with pytest.raises(ValueError):
        LLMFactory.get_llm("not_exist")


def test_structured_llm_is_runnable():
    LLMFactory.clear_cache()
    r = LLMFactory.get_structured_llm("architect", Demo)
    assert isinstance(r, Runnable)


def test_clear_cache_empties_instances():
    LLMFactory.clear_cache()
    LLMFactory.get_llm("intent")
    assert len(LLMFactory._instances) > 0
    LLMFactory.clear_cache()
    assert len(LLMFactory._instances) == 0
```


#### `tests/test_logger.py`

> 类型 `py` ｜ 大小 1.0KB ｜ 行数 30

```python
# tests/test_logger.py
import logging

from backend.core.logger import get_logger


def test_fmt_event_only():
    log = get_logger("test.fmt")
    assert log._fmt("agent.started") == "agent.started"


def test_fmt_with_kwargs():
    log = get_logger("test.fmt")
    assert log._fmt("agent.started", agent_type="architect", slots=27) == (
        "agent.started | agent_type='architect' slots=27"
    )


def test_info_writes_structured_message(caplog):
    log = get_logger("test.info")
    with caplog.at_level(logging.INFO, logger="test.info"):
        log.info("pipeline.done", fully_valid=True)
    assert any("pipeline.done | fully_valid=True" in r.message for r in caplog.records)


def test_error_with_exc_info_does_not_drop_context(caplog):
    log = get_logger("test.error")
    with caplog.at_level(logging.ERROR, logger="test.error"):
        log.error("agent.failed", agent_type="critic")
    assert any("agent_type='critic'" in r.message for r in caplog.records)
```


#### `tests/test_material_smith.py`

> 类型 `py` ｜ 大小 6.8KB ｜ 行数 186

```python
# tests/test_material_smith.py
# MaterialSmith Agent（LangGraph 图）验证：槽位规划、两阶段 fan-out、模板兜底、三层兜底。
import json

import pytest

import backend.core.retry as retry_mod
from backend.agents.material_smith.graph import MATERIAL_SMITH_GRAPH, run_material_smith
from backend.agents.material_smith.nodes import plan_slots
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.rules.material_rules import RELATION_KEYWORDS


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "name": "向量召回",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


class FakeMaterialLLM:
    """按 prompt 中的槽位类型造合法材料；bad_types 里的类型一律给坏输出。"""

    def __init__(self, *, bad_types: set[str] | None = None, record: list | None = None):
        self.bad_types = bad_types or set()
        self.calls = 0
        self.record = record if record is not None else []

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        payload = json.loads(messages[1]["content"])
        self.record.append(payload)
        slot = payload["slot"]
        sub = payload["submodel"]
        mtype = slot["type"]
        if mtype in self.bad_types:
            return {"title": "bad", "content": "什么都不对", "align": {}, "causal": None}
        space = sub.get("output_space") or {}
        concept = space.get("concept") or "概念"
        negative = (space.get("negative") or ["其他"])[0]
        rt = sub.get("relation_type") or "positive"
        if mtype == "positive":
            return {
                "title": "正例",
                "content": f"场景中出现了 {concept} 的典型表现",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "negative":
            return {
                "title": "负例",
                "content": f"该现象 {negative} 不是 {concept}",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "contrast":
            return {
                "title": "对比",
                "content": f"{concept} 的对比例子",
                "align": {"lower_refs": ["例A", "例B"]},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "lower":
            return {
                "title": "下料",
                "content": f"{concept} 的下料例子",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        if mtype == "relation":
            kw = RELATION_KEYWORDS.get(rt, ("正相关",))[0]
            return {
                "title": "关系",
                "content": f"{concept} 呈{kw}关系",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
                "relation_type": rt,
            }
        if mtype == "factor":
            return {
                "title": "因素",
                "content": f"{concept} 的因素材料",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
                "variables": sub.get("mediators") or [],
            }
        if mtype == "verify":
            return {
                "title": "验证",
                "content": f"请判断未见的场景 X 是否属于 {concept}",
                "align": {},
                "causal": {"cause": "c", "effect": "e"},
            }
        return {
            "title": mtype,
            "content": f"{concept} 的 {mtype} 材料",
            "align": {},
            "causal": {"cause": "c", "effect": "e"},
        }


def test_plan_slots_min_count():
    slots = plan_slots(_simple_graph())
    counts: dict[str, int] = {}
    for s in slots:
        counts[s["type"]] = counts.get(s["type"], 0) + 1
    assert counts == {"upper": 1, "positive": 3, "negative": 2, "verify": 1}
    assert all(s["material_id"].startswith("mat_sm1_") for s in slots)


def test_graph_has_expected_nodes():
    names = set(MATERIAL_SMITH_GRAPH.get_graph().nodes.keys())
    assert {"plan", "generate_explain", "generate_verify", "validate"} <= names


async def test_all_generated_ok():
    fake = FakeMaterialLLM()
    result = await run_material_smith(_simple_graph(), llm=fake)
    assert result["status"] == "ok"
    assert result["issues"] == []
    assert result["degraded_count"] == 0
    assert result["slot_count"] == 7
    assert len(result["materials"]) == 7
    assert all(m["source"] == "generated" for m in result["materials"])
    types = [m["type"] for m in result["materials"]]
    assert types.count("positive") == 3
    assert types.count("negative") == 2
    assert types.count("verify") == 1


async def test_bad_slot_falls_to_template():
    fake = FakeMaterialLLM(bad_types={"positive"})
    result = await run_material_smith(_simple_graph(), llm=fake)
    # 三个 positive 槽位都落模板，其余槽位不受影响
    bad = [m for m in result["materials"] if m["type"] == "positive"]
    assert len(bad) == 3
    assert all(m["source"] == "template" for m in bad)
    others = [m for m in result["materials"] if m["type"] != "positive"]
    assert all(m["source"] == "generated" for m in others)
    assert result["degraded_count"] == 3
    assert result["issues"] == []  # 模板本身结构合法


async def test_verify_stage_sees_existing_materials():
    record: list = []
    fake = FakeMaterialLLM(record=record)
    await run_material_smith(_simple_graph(), llm=fake)
    verify_calls = [p for p in record if p["slot"]["type"] == "verify"]
    assert len(verify_calls) == 1
    assert "existing_materials_summary" in verify_calls[0]
    assert len(verify_calls[0]["existing_materials_summary"]) > 0


async def test_llm_failure_falls_to_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])

    class FailLLM:
        calls = 0

        async def ainvoke(self, messages):  # noqa: ANN001
            FailLLM.calls += 1
            raise LLMAPIError("boom")

    result = await run_material_smith(_simple_graph(), llm=FailLLM())
    assert result["fallback_used"] is True
    assert result["materials"] == []
    # 每次尝试内部按槽位并行调用，至少跑满 3 次尝试
    assert FailLLM.calls >= 3


async def test_invalid_graph_raises():
    with pytest.raises(InvalidInputError):
        await run_material_smith({})
```


#### `tests/test_mcp_integration.py`

> 类型 `py` ｜ 大小 3.9KB ｜ 行数 110

```python
# tests/test_mcp_integration.py
# MCP 主进程集成（E2）：两个 MCP Server 挂载在 FastAPI 主 app，
# 用 ASGI 内存传输直接打 JSON-RPC 端点（/mcp/rules/mcp、/mcp/graphs/mcp）。
# 注意：StreamableHTTPSessionManager.run() 每实例只能调用一次 → 每个 Server 只在一个测试里启动。
import json

import httpx
import pytest

from backend.dependencies import engine
from backend.main import app as main_app
from backend.mcp.client import call_mcp_tool, list_mcp_tools
from backend.mcp.graph_search_server import mcp as graph_mcp
from backend.mcp.rule_check_server import mcp as rules_mcp

# mcp 1.26 的 transport security 默认只放行 localhost / 127.0.0.1 Host
_BASE = "http://localhost:8000"
_RPC_HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


async def test_rules_mcp_mounted_end_to_end():
    async with rules_mcp.session_manager.run():
        transport = httpx.ASGITransport(app=main_app)

        # ① 原生 JSON-RPC：tools/list
        async with httpx.AsyncClient(
            transport=transport, base_url=_BASE
        ) as client:
            r = await client.post(
                "/mcp/rules/mcp",
                json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
                headers=_RPC_HEADERS,
            )
            assert r.status_code == 200, r.text
            names = [t["name"] for t in r.json()["result"]["tools"]]
            assert "validate_target_graph" in names
            assert "validate_materials" in names

            # ② 原生 JSON-RPC：tools/call 合法靶图 → valid=True
            r2 = await client.post(
                "/mcp/rules/mcp",
                json={
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "validate_target_graph",
                        "arguments": {"graph": _simple_graph()},
                    },
                },
                headers=_RPC_HEADERS,
            )
            assert r2.status_code == 200, r2.text
            payload = json.loads(r2.json()["result"]["content"][0]["text"])
            assert payload["valid"] is True
            assert payload["issue_count"] == 0

        # ③ 通用 Client 走同一挂载端点：合法→valid，非法→R0
        tools = await list_mcp_tools(f"{_BASE}/mcp/rules", transport=transport)
        assert "validate_target_graph" in [t["name"] for t in tools]

        out = await call_mcp_tool(
            f"{_BASE}/mcp/rules",
            "validate_target_graph",
            {"graph": {"submodels": []}},
            transport=transport,
        )
        assert out["valid"] is False
        assert any(i["rule"] == "R0" for i in out["issues"])


async def test_graphs_mcp_mounted_end_to_end():
    async with graph_mcp.session_manager.run():
        transport = httpx.ASGITransport(app=main_app)

        tools = await list_mcp_tools(f"{_BASE}/mcp/graphs", transport=transport)
        assert [t["name"] for t in tools] == ["search_target_graphs"]

        out = await call_mcp_tool(
            f"{_BASE}/mcp/graphs",
            "search_target_graphs",
            {"query": "肯定不存在的知识点-xyz-000"},
            transport=transport,
        )
        assert out == []
```


#### `tests/test_mcp_tools.py`

> 类型 `py` ｜ 大小 7.0KB ｜ 行数 210

```python
# tests/test_mcp_tools.py
# MCP 工具层（E1）验证：规则校验工具 / 靶图检索工具 / 通用 Client 的 JSON-RPC 解析。
import json
import uuid

import httpx
import pytest
from sqlalchemy import text

from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine
from backend.mcp.client import call_mcp_tool, list_mcp_tools
from backend.mcp.graph_search_server import search_target_graphs
from backend.mcp.rule_check_server import validate_materials, validate_target_graph


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


# ── 规则校验 MCP 工具 ─────────────────────────────────────────────
async def test_validate_target_graph_tool_valid():
    payload = await validate_target_graph(_simple_graph())
    assert payload["valid"] is True
    assert payload["issue_count"] == 0
    assert payload["issues"] == []


async def test_validate_target_graph_tool_invalid():
    payload = await validate_target_graph({"submodels": []})
    assert payload["valid"] is False
    assert payload["issue_count"] >= 1
    assert any(i["rule"] == "R0" for i in payload["issues"])
    assert set(payload["issues"][0].keys()) == {"rule", "code", "path", "message"}


async def test_validate_materials_tool_reports_missing():
    payload = await validate_materials(_simple_graph(), [])
    assert payload["valid"] is False
    rules = {i["rule"] for i in payload["issues"]}
    assert "M1" in rules


# ── 靶图检索 MCP 工具 ─────────────────────────────────────────────
async def test_search_target_graphs_hits_inserted_row():
    kw = f"向量召回-{uuid.uuid4().hex[:8]}"
    async with AsyncSessionLocal() as s:
        await s.execute(
            text(
                "INSERT INTO target_graphs "
                "(tenant_id, knowledge, knowledge_class, status, graph) "
                "VALUES ('tenant_default', :knowledge, 'concept_only', 'draft', "
                " CAST(:graph AS JSONB))"
            ),
            {"knowledge": kw, "graph": json.dumps(_simple_graph(), ensure_ascii=False)},
        )
        await s.commit()

    rows = await search_target_graphs(kw, tenant_id="tenant_default", top_k=3)
    assert len(rows) == 1
    assert rows[0]["knowledge"] == kw
    assert rows[0]["knowledge_class"] == "concept_only"
    assert rows[0]["status"] == "draft"
    assert isinstance(rows[0]["graph"], dict)
    assert rows[0]["graph"]["knowledge_class"] == "concept_only"


async def test_search_target_graphs_no_hit():
    rows = await search_target_graphs(f"不存在的知识点-{uuid.uuid4().hex}")
    assert rows == []


# ── 通用 MCP Client（httpx.MockTransport 离线验证）────────────────
def _jsonrpc_response(result: dict) -> httpx.Response:
    return httpx.Response(
        200, json={"jsonrpc": "2.0", "id": 1, "result": result}
    )


async def test_call_mcp_tool_single_dict():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/mcp/rules/mcp"
        body = json.loads(request.content)
        assert body["method"] == "tools/call"
        assert body["params"]["name"] == "validate_target_graph"
        assert body["params"]["arguments"] == {"graph": {}}
        return _jsonrpc_response(
            {
                "content": [
                    {"type": "text", "text": json.dumps({"valid": True, "issue_count": 0})}
                ]
            }
        )

    out = await call_mcp_tool(
        "http://test/mcp/rules",
        "validate_target_graph",
        {"graph": {}},
        transport=httpx.MockTransport(handler),
    )
    assert out == {"valid": True, "issue_count": 0}


async def test_call_mcp_tool_json_list_text():
    def handler(request: httpx.Request) -> httpx.Response:
        return _jsonrpc_response(
            {"content": [{"type": "text", "text": json.dumps([{"id": "g1"}, {"id": "g2"}])}]}
        )

    out = await call_mcp_tool(
        "http://test/mcp/graphs",
        "search_target_graphs",
        {"query": "向量召回"},
        transport=httpx.MockTransport(handler),
    )
    assert out == [{"id": "g1"}, {"id": "g2"}]


async def test_call_mcp_tool_multiple_text_items():
    def handler(request: httpx.Request) -> httpx.Response:
        return _jsonrpc_response(
            {
                "content": [
                    {"type": "text", "text": json.dumps({"id": "g1"})},
                    {"type": "text", "text": json.dumps({"id": "g2"})},
                ]
            }
        )

    out = await call_mcp_tool(
        "http://test/mcp/graphs",
        "search_target_graphs",
        {"query": "x"},
        transport=httpx.MockTransport(handler),
    )
    assert out == [{"id": "g1"}, {"id": "g2"}]


async def test_call_mcp_tool_error_envelope_raises():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "error": {"code": -32603, "message": "工具内部异常"}},
        )

    with pytest.raises(ValueError, match="工具内部异常"):
        await call_mcp_tool(
            "http://test/mcp/rules",
            "validate_target_graph",
            {},
            transport=httpx.MockTransport(handler),
        )


async def test_call_mcp_tool_empty_content():
    def handler(request: httpx.Request) -> httpx.Response:
        return _jsonrpc_response({"content": []})

    out = await call_mcp_tool(
        "http://test/mcp/rules",
        "validate_target_graph",
        {},
        transport=httpx.MockTransport(handler),
    )
    assert out == []


async def test_list_mcp_tools():
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["method"] == "tools/list"
        return _jsonrpc_response(
            {
                "tools": [
                    {"name": "validate_target_graph", "description": "d", "inputSchema": {}},
                    {"name": "validate_materials", "description": "d", "inputSchema": {}},
                ]
            }
        )

    tools = await list_mcp_tools(
        "http://test/mcp/rules", transport=httpx.MockTransport(handler)
    )
    assert [t["name"] for t in tools] == ["validate_target_graph", "validate_materials"]
```


#### `tests/test_memory.py`

> 类型 `py` ｜ 大小 2.8KB ｜ 行数 87

```python
# tests/test_memory.py
# 记忆管理底座（D1）离线验证：thread_id / MemorySaver 隔离 / 滑动窗口 / 摘要触发 / 摘要压缩。
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage

from backend.core.memory import (
    build_config,
    build_thread_id,
    compress_to_summary,
    get_memory_saver,
    msg_text,
    should_trigger_summary,
    trim_messages_to_window,
)


class _Resp:
    def __init__(self, content: str):
        self.content = content


class FakeSummaryLLM:
    def __init__(self, reply: str):
        self.reply = reply
        self.prompts: list[str] = []

    async def ainvoke(self, messages):  # noqa: ANN001
        self.prompts.append(messages[0].content)
        return _Resp(self.reply)


def _dialogue(rounds: int) -> list[BaseMessage]:
    msgs: list[BaseMessage] = []
    for i in range(1, rounds + 1):
        msgs.append(HumanMessage(content=f"问题{i}"))
        msgs.append(AIMessage(content=f"回答{i}"))
    return msgs


def test_thread_id_and_config():
    tid = build_thread_id("u-001", "s-abc")
    assert tid == "user_u-001_session_s-abc"
    cfg = build_config("u-001", "s-abc")
    assert cfg == {"configurable": {"thread_id": tid}}


def test_memory_saver_singleton_and_isolation():
    assert get_memory_saver("chat") is get_memory_saver("chat")
    assert get_memory_saver("chat") is not get_memory_saver("other")


def test_trim_window_keeps_recent_rounds_and_system():
    messages = [SystemMessage(content="你是学诊助手")] + _dialogue(6)
    trimmed = trim_messages_to_window(messages, window_size=3)
    dialogue = [m for m in trimmed if not isinstance(m, SystemMessage)]
    assert len(dialogue) == 6
    assert isinstance(trimmed[0], SystemMessage)
    assert trimmed[1].content == "问题4"


def test_trim_window_noop_when_within_window():
    messages = _dialogue(2)
    assert trim_messages_to_window(messages, window_size=3) == messages


def test_should_trigger_summary_threshold():
    assert not should_trigger_summary(_dialogue(9), threshold=10)
    assert should_trigger_summary(_dialogue(10), threshold=10)
    assert should_trigger_summary(_dialogue(20), threshold=10)


async def test_compress_to_summary_uses_llm_and_prev():
    llm = FakeSummaryLLM("  用户想学向量召回；薄弱点：负例混淆  ")
    summary = await compress_to_summary(
        _dialogue(2), existing_summary="旧摘要：学过BM25", llm=llm
    )
    assert summary == "用户想学向量召回；薄弱点：负例混淆"
    prompt = llm.prompts[0]
    assert "旧摘要：学过BM25" in prompt
    assert "用户：问题1" in prompt
    assert "助手：回答1" in prompt


def test_msg_text_handles_list_content():
    m = AIMessage(
        content=[{"type": "text", "text": "你"}, {"type": "text", "text": "好"}]
    )
    assert msg_text(m) == "你好"
```


#### `tests/test_observability.py`

> 类型 `py` ｜ 大小 9.4KB ｜ 行数 306

```python
# tests/test_observability.py
# 可观测性（E3）验证：默认 Noop / 注入 fake client 的 trace 调用序列 /
# 观测异常不阻断业务 / unified_chat SSE 接入 trace（span + fully_valid score）。
import json
from contextlib import nullcontext

import httpx
import pytest

from backend.core import observability
from backend.core.observability import (
    is_observability_enabled,
    reset_observability,
    turn_trace,
)


# ── fake Langfuse client（验证 TurnTrace 对 SDK 的调用序列）─────────
class FakeSpanCM:
    def __init__(self, client, kwargs):
        self.client = client
        self.kwargs = kwargs

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class FakeLangfuseClient:
    def __init__(self):
        self.span_calls: list[dict] = []
        self.updates: list[dict] = []
        self.scores: list[dict] = []
        self.flushed = 0
        self.trace_id = "trace-123"

    def start_as_current_observation(self, **kwargs):
        self.span_calls.append(kwargs)
        return FakeSpanCM(self, kwargs)

    def get_current_trace_id(self):
        return self.trace_id

    def update_current_span(self, **kwargs):
        self.updates.append(kwargs)

    def score_current_trace(self, **kwargs):
        self.scores.append(kwargs)

    def flush(self):
        self.flushed += 1


def test_disabled_by_default():
    reset_observability()
    assert is_observability_enabled() is False
    assert observability.get_langfuse_client() is None

    trace = turn_trace(name="t", user_id="u1", session_id="s1")
    assert trace.enabled is False
    with trace:
        with trace.span("routing"):
            pass
        trace.update(output={"x": 1})
        trace.score("fully_valid", 1.0)
    assert trace.trace_id is None


def test_enabled_turn_trace_calls_client_sequence():
    fake = FakeLangfuseClient()
    trace = turn_trace(
        name="chat-stream",
        user_id="u1",
        session_id="s1",
        tags=["chat", "stream"],
        input={"message": "hi"},
        client=fake,
    )
    assert trace.enabled is True
    with trace:
        assert trace.trace_id == "trace-123"
        with trace.span("routing"):
            pass
        trace.update(output={"label": "build_graph"})
        trace.score("fully_valid", 1.0, comment="ok")

    assert [c["name"] for c in fake.span_calls] == ["chat-stream", "routing"]
    assert fake.span_calls[0]["as_type"] == "chain"
    assert fake.span_calls[0]["input"] == {"message": "hi"}
    assert fake.span_calls[1]["as_type"] == "span"
    assert fake.updates == [
        {"output": {"label": "build_graph"}, "metadata": None, "level": None}
    ]
    assert fake.scores == [{"name": "fully_valid", "value": 1.0, "comment": "ok"}]
    assert fake.flushed == 1


def test_observability_error_never_breaks_call():
    class BoomClient(FakeLangfuseClient):
        def update_current_span(self, **kwargs):
            raise RuntimeError("boom update")

        def score_current_trace(self, **kwargs):
            raise RuntimeError("boom score")

        def flush(self):
            raise RuntimeError("boom flush")

    fake = BoomClient()
    with turn_trace(name="t", client=fake) as trace:
        trace.update(output=1)
        trace.score("x", 1.0)
    # 不抛异常即通过

    class BadEnterClient(FakeLangfuseClient):
        def start_as_current_observation(self, **kwargs):
            raise RuntimeError("boom enter")

    with turn_trace(name="t", client=BadEnterClient()) as trace2:
        trace2.update(output=1)
    assert trace2.trace_id is None


# ── unified_chat SSE 接入 trace（e2e，依赖全 fake 化）────────────
class FakeTrace:
    def __init__(self):
        self.spans: list[str] = []
        self.updates: list[dict] = []
        self.scores: list[tuple] = []
        self.flush_count = 0
        self.trace_id = "trace-test"
        self.entered = False
        self.exited = False

    def __enter__(self):
        self.entered = True
        return self

    def __exit__(self, *exc):
        self.exited = True
        self.flush_count += 1
        return False

    def span(self, name, *, input=None):
        self.spans.append(name)
        return nullcontext()

    def update(self, **kwargs):
        self.updates.append(kwargs)

    def score(self, name, value, **kwargs):
        self.scores.append((name, value))

    def flush(self):
        self.flush_count += 1


@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


def _build_app():
    from fastapi import FastAPI

    from backend.api.v1 import unified_chat
    from backend.dependencies import get_current_user, get_db

    test_app = FastAPI()
    test_app.include_router(unified_chat.router, prefix="/api/v1/chat")

    async def _fake_user():
        return {
            "user_id": "00000000-0000-0000-0000-000000000001",
            "role": "learner",
            "tenant_id": "tenant_default",
        }

    async def _fake_db():
        yield None

    test_app.dependency_overrides[get_current_user] = _fake_user
    test_app.dependency_overrides[get_db] = _fake_db
    return test_app


async def _collect(app, payload):
    transport = httpx.ASGITransport(app=app)
    events = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("POST", "/api/v1/chat/stream", json=payload) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    return events


@pytest.fixture
def _patch_chat(monkeypatch):
    from backend.api.v1 import unified_chat

    async def _fake_load(user_id, session_id, *, window_size=10, db=None):
        return {"messages": [], "summary": "", "turn_count": 0}

    async def _fake_record(*args, **kwargs):
        return {"turn_count": 1, "summary": "", "should_summarize": False}

    async def _fake_save(db, **kwargs):
        return 1

    async def _fake_save_pipeline(db, result, *, created_by=None, tenant_id="tenant_default"):
        return {"run_id": "r1", "target_graph_id": "g1", "material_set_id": "m1"}

    monkeypatch.setattr(unified_chat, "load_chat_history", _fake_load)
    monkeypatch.setattr(unified_chat, "record_chat_turn", _fake_record)
    monkeypatch.setattr(unified_chat, "save_chat_turn", _fake_save)
    monkeypatch.setattr(unified_chat, "save_pipeline_result", _fake_save_pipeline)
    return unified_chat


async def test_chat_stream_wires_trace(_patch_chat, monkeypatch):
    from backend.api.v1.unified_chat import _RouteResult

    unified_chat = _patch_chat

    fake_trace = FakeTrace()
    created: dict = {}

    def _fake_turn_trace(**kwargs):
        created.update(kwargs)
        return fake_trace

    async def _fake_route(message, *, llm=None, history=None):
        return _RouteResult(
            label="full_pipeline",
            execution_mode="pipeline",
            confidence=0.85,
            reason="测试",
        )

    async def _fake_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        yield ("result", {
            "knowledge": knowledge,
            "status": "ok",
            "fully_valid": True,
            "target_graph": {},
            "target_graph_status": "ok",
            "architect_issues": [],
            "materials": [],
            "material_issues": [],
            "slot_count": 7,
            "degraded_count": 0,
            "critic": {"scores": {}, "issues": [], "passed": True},
            "duration_ms": 1,
            "error": None,
        })

    monkeypatch.setattr(unified_chat, "turn_trace", _fake_turn_trace)
    monkeypatch.setattr(unified_chat, "_llm_route", _fake_route)
    monkeypatch.setattr(unified_chat, "iter_pipeline", _fake_iter)

    app = _build_app()
    events = await _collect(app, {"session_id": "s-obs", "message": "什么是向量召回"})
    assert events[-1]["type"] == "done"

    # trace 创建参数
    assert created["name"] == "chat-stream"
    assert created["session_id"] == "s-obs"
    assert created["user_id"] == "00000000-0000-0000-0000-000000000001"
    assert "chat" in created["tags"]
    assert created["input"] == {"message": "什么是向量召回"}
    # span / score / output
    assert fake_trace.entered and fake_trace.exited
    assert fake_trace.spans == ["routing", "pipeline"]
    assert fake_trace.scores == [("fully_valid", 1.0)]
    assert fake_trace.updates[-1]["output"]["label"] == "full_pipeline"
    assert fake_trace.flush_count >= 1


async def test_chat_stream_pre_filter_trace(_patch_chat, monkeypatch):
    unified_chat = _patch_chat
    fake_trace = FakeTrace()
    monkeypatch.setattr(unified_chat, "turn_trace", lambda **kw: fake_trace)

    async def _boom(message, *, llm=None, history=None):
        raise AssertionError("前置拦截不应调路由")

    monkeypatch.setattr(unified_chat, "_llm_route", _boom)

    app = _build_app()
    events = await _collect(app, {"session_id": "s-pre", "message": "你好"})
    assert [e["type"] for e in events] == ["token", "done"]
    assert fake_trace.spans == []
    assert fake_trace.scores == []
    assert fake_trace.updates[-1]["output"]["label"] == "pre_filter"
    assert fake_trace.exited
```


#### `tests/test_orchestrator.py`

> 类型 `py` ｜ 大小 5.9KB ｜ 行数 200

```python
# tests/test_orchestrator.py
# Orchestrator 验证：意图路由 + 全链路串联 + fully_valid 三条件（agent 函数注入 Fake）。
import pytest

from backend.agents.critic.prompts import DIMENSION_KEYS
from backend.core.exceptions import InvalidInputError
from backend.core.orchestrator import iter_pipeline, recognize_intent, run_pipeline


def _graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


def _materials() -> list[dict]:
    return [
        {
            "material_id": "mat_sm1_positive_1",
            "submodel_id": "sm1",
            "type": "positive",
            "title": "正例",
            "content": "x",
            "source": "generated",
        }
    ]


async def _ok_architect(knowledge, *, knowledge_class="auto", max_repair=2):
    return {"graph": _graph(), "status": "ok", "issues": [], "warnings": [], "attempt": 1}


async def _ok_smith(graph):
    return {
        "materials": _materials(),
        "issues": [],
        "degraded_count": 0,
        "slot_count": 1,
        "status": "ok",
    }


async def _ok_critic(graph, materials):
    return {"scores": {k: 4.0 for k in DIMENSION_KEYS}, "issues": [], "passed": True}


async def test_pipeline_fully_valid():
    result = await run_pipeline(
        "向量召回",
        architect_fn=_ok_architect,
        material_smith_fn=_ok_smith,
        critic_fn=_ok_critic,
    )
    assert result["fully_valid"] is True
    assert result["status"] == "ok"
    assert result["slot_count"] == 1
    assert result["critic"]["passed"] is True
    assert result["duration_ms"] >= 0


async def test_pipeline_critic_fail_blocks_fully_valid():
    async def bad_critic(graph, materials):
        return {
            "scores": {},
            "issues": [
                {
                    "rule": "C5",
                    "code": "below_threshold",
                    "path": "/scores/anti_rote",
                    "message": "x",
                }
            ],
            "passed": False,
        }

    result = await run_pipeline(
        "向量召回",
        architect_fn=_ok_architect,
        material_smith_fn=_ok_smith,
        critic_fn=bad_critic,
    )
    assert result["fully_valid"] is False
    assert result["status"] == "degraded"
    assert result["critic"]["passed"] is False


async def test_pipeline_degraded_material_blocks_fully_valid():
    async def degraded_smith(graph):
        return {
            "materials": _materials(),
            "issues": [],
            "degraded_count": 1,
            "slot_count": 1,
            "status": "ok",
        }

    result = await run_pipeline(
        "向量召回",
        architect_fn=_ok_architect,
        material_smith_fn=degraded_smith,
        critic_fn=_ok_critic,
    )
    assert result["fully_valid"] is False
    assert result["status"] == "degraded"


async def test_pipeline_architect_failed_short_circuits():
    async def failed_architect(knowledge, *, knowledge_class="auto", max_repair=2):
        return {"fallback_used": True, "graph": None, "status": "failed", "error": "boom"}

    result = await run_pipeline(
        "向量召回",
        architect_fn=failed_architect,
        material_smith_fn=_ok_smith,
        critic_fn=_ok_critic,
    )
    assert result["status"] == "failed"
    assert result["fully_valid"] is False
    assert result["materials"] == []
    assert result["error"] == "boom"


async def test_recognize_intent_routes_build_graph():
    class FakeIntentLLM:
        async def ainvoke(self, messages):  # noqa: ANN001
            return {"intent": "build_graph", "reason": "只要求靶图"}

    assert await recognize_intent("只帮我拆个靶图", llm=FakeIntentLLM()) == "build_graph"


async def test_recognize_intent_invalid_falls_back_to_pipeline():
    class WeirdLLM:
        async def ainvoke(self, messages):  # noqa: ANN001
            return {"intent": "unknown_intent"}

    assert await recognize_intent("帮我学向量召回", llm=WeirdLLM()) == "full_pipeline"


async def test_recognize_intent_empty_message_raises():
    with pytest.raises(InvalidInputError):
        await recognize_intent("  ")


# ── C2：iter_pipeline 流式版全链路（SSE 进度来源）──
async def test_iter_pipeline_emits_progress_then_result():
    events = [
        (kind, payload)
        async for kind, payload in iter_pipeline(
            "向量召回",
            architect_fn=_ok_architect,
            material_smith_fn=_ok_smith,
            critic_fn=_ok_critic,
        )
    ]
    assert [(k, v) for k, v in events[:-1]] == [
        ("progress", "architect"),
        ("progress", "material_smith"),
        ("progress", "critic"),
    ]
    kind, result = events[-1]
    assert kind == "result"
    assert result["fully_valid"] is True
    assert result["status"] == "ok"


async def test_iter_pipeline_architect_failed_short_circuits():
    async def failed_architect(knowledge, *, knowledge_class="auto", max_repair=2):
        return {"fallback_used": True, "graph": None, "status": "failed", "error": "boom"}

    events = [
        (kind, payload)
        async for kind, payload in iter_pipeline(
            "向量召回",
            architect_fn=failed_architect,
            material_smith_fn=_ok_smith,
            critic_fn=_ok_critic,
        )
    ]
    assert len(events) == 2
    assert events[0] == ("progress", "architect")
    assert events[1][0] == "result"
    assert events[1][1]["status"] == "failed"


async def test_iter_pipeline_empty_knowledge_raises():
    with pytest.raises(InvalidInputError):
        async for _ in iter_pipeline("  "):
            pass
```


#### `tests/test_replanner.py`

> 类型 `py` ｜ 大小 7.6KB ｜ 行数 214

```python
# tests/test_replanner.py
# F5 Replanner 复诊 Agent 验证：失败类型归类与规范化 / 条件回环决策（达标保持、pending 先验证、
# 改材料、错配重拆、连续 2 次触发重拆）/ 规则兜底 / 输入校验 / API。
import httpx
import pytest
from fastapi import FastAPI

import backend.core.retry as retry_mod
from backend.agents.replanner.graph import REPLANNER_GRAPH, run_replanner
from backend.core.exceptions import InvalidInputError, LLMAPIError
from backend.dependencies import get_current_user


class FakeReplannerLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, messages):  # noqa: ANN001
        self.calls += 1
        if not self._outputs:
            raise RuntimeError("FakeReplannerLLM: 输出队列耗尽")
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return out


def _report(failed=None, level="low", items=None) -> dict:
    return {
        "items": items
        or [
            {"submodel_id": "sm1", "kind": "learn", "score": 0.2, "feedback": ""},
            {"submodel_id": "sm3", "kind": "learn", "score": 0.1, "feedback": ""},
        ],
        "failed_submodels": failed if failed is not None else ["sm1", "sm3"],
        "passed_submodels": [],
        "failure_tags": [f"{s}:failed" for s in (failed if failed is not None else ["sm1", "sm3"])],
        "average_score": 0.15,
        "generalization_level": level,
        "memory_items": 0,
        "learn_items": 2,
        "status": "ok",
        "fallback_used": False,
    }


def test_graph_has_expected_nodes():
    assert {"classify", "decide"} <= set(REPLANNER_GRAPH.get_graph().nodes.keys())


async def test_high_level_continues_without_calling_llm():
    fake = FakeReplannerLLM([])  # 若被调用会抛异常
    report = _report(failed=[], level="high", items=[])
    result = await run_replanner(report, llm=fake)
    assert fake.calls == 0
    assert result["action"] == "continue"
    assert result["next_step"] == "done"
    assert result["strategy"] == "保持"
    assert result["dominant_failure"] == ""
    assert result["fallback_used"] is False


async def test_pending_level_asks_for_verification():
    fake = FakeReplannerLLM([])
    report = {
        "items": [],
        "failed_submodels": [],
        "passed_submodels": [],
        "failure_tags": [],
        "average_score": None,
        "generalization_level": "pending",
        "memory_items": 0,
        "learn_items": 0,
        "status": "ok",
    }
    result = await run_replanner(report, llm=fake)
    assert result["action"] == "continue"
    assert result["next_step"] == "examiner"
    assert "验证" in result["reason"]
    assert fake.calls == 0


async def test_rote_memory_rematerialize():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "rote_memory", "reason": "复述定义"},
                    {"submodel_id": "sm3", "failure_type": "rote_memory", "reason": "背关系名"},
                ]
            }
        ]
    )
    result = await run_replanner(_report(), llm=fake)
    assert result["action"] == "rematerialize"
    assert result["strategy"] == "改材料"
    assert result["next_step"] == "material_smith"
    assert result["dominant_failure"] == "rote_memory"
    assert result["failure_items"][0]["failure_label"] == "记言待学"
    assert any("记言" in h or "背诵" in h or "未见" in h for h in result["material_hints"])
    assert result["status"] == "ok"


async def test_mismatch_rebuilds_graph():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "lower_lost", "reason": "无例子"},
                    {"submodel_id": "sm3", "failure_type": "mismatch_judge_relation", "reason": "方向写反"},
                ]
            }
        ]
    )
    result = await run_replanner(_report(), llm=fake)
    assert result["dominant_failure"] == "mismatch_judge_relation"
    assert result["action"] == "rebuild_graph"
    assert result["strategy"] == "重拆靶图"
    assert result["next_step"] == "architect"


async def test_repeat_same_failure_triggers_rebuild():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "rote_memory", "reason": "又背"},
                    {"submodel_id": "sm3", "failure_type": "rote_memory", "reason": "又背"},
                ]
            }
        ]
    )
    # 历史最后一次也是 rote_memory → 本次 + 历史 = 连续 2 次
    result = await run_replanner(
        _report(), failure_history=["rote_memory"], llm=fake
    )
    assert result["action"] == "rebuild_graph"
    assert result["next_step"] == "architect"
    assert "连续" in result["reason"]


async def test_invalid_failure_type_normalized_and_missing_filled():
    fake = FakeReplannerLLM(
        [
            {
                "items": [
                    {"submodel_id": "sm1", "failure_type": "unknown_type", "reason": "?"},
                    # sm3 缺失 → 自动兜底 rote_memory
                ]
            }
        ]
    )
    result = await run_replanner(_report(), llm=fake)
    by_sid = {i["submodel_id"]: i for i in result["failure_items"]}
    assert by_sid["sm1"]["failure_type"] == "rote_memory"
    assert by_sid["sm1"]["failure_label"] == "记言待学"
    assert by_sid["sm3"]["failure_type"] == "rote_memory"
    assert "兜底" in by_sid["sm3"]["reason"]
    assert len(result["failure_items"]) == 2


async def test_llm_failure_falls_back_to_rule_classify(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    fake = FakeReplannerLLM([LLMAPIError("x"), LLMAPIError("x"), LLMAPIError("x")])
    result = await run_replanner(_report(), llm=fake)
    assert fake.calls == 3
    assert result["status"] == "fallback"
    assert result["fallback_used"] is True
    assert result["action"] == "rematerialize"
    assert all(i["failure_type"] == "rote_memory" for i in result["failure_items"])
    assert len(result["failure_items"]) == 2


async def test_replanner_rejects_invalid_input():
    with pytest.raises(InvalidInputError):
        await run_replanner({})
    with pytest.raises(InvalidInputError):
        await run_replanner(_report(), failure_history="rote_memory")  # type: ignore[arg-type]


async def test_replanner_api(monkeypatch):
    from backend.api.v1 import learning

    async def _fake_run(verification, *, diagnosis=None, failure_history=None, llm=None):
        return {
            "action": "rematerialize",
            "strategy": "改材料",
            "next_step": "material_smith",
            "failure_items": [],
            "dominant_failure": "rote_memory",
            "material_hints": [],
            "reason": "r",
            "status": "ok",
            "fallback_used": False,
        }

    monkeypatch.setattr(learning, "run_replanner", _fake_run)

    app = FastAPI()
    app.include_router(learning.router, prefix="/api/v1/learning")

    async def _fake_user():
        return {"user_id": "u-5", "role": "learner", "tenant_id": "tenant_default"}

    app.dependency_overrides[get_current_user] = _fake_user

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.post("/api/v1/learning/replan", json={"verification": _report()})
    assert r.status_code == 200
    body = r.json()
    assert body["action"] == "rematerialize"
    assert body["learner_id"] == "u-5"
```


#### `tests/test_retry.py`

> 类型 `py` ｜ 大小 2.5KB ｜ 行数 99

```python
# tests/test_retry.py
# 三层兜底验证：重试 → Agent 级降级 → 系统级兜底（离线，无网络）。
import asyncio

import pytest

import backend.core.retry as retry_mod
from backend.core.exceptions import (
    InvalidInputError,
    LLMAPIError,
    RetryableLlmError,
)
from backend.core.retry import with_retry


@pytest.fixture(autouse=True)
def _fast_retry(monkeypatch):
    monkeypatch.setattr(retry_mod, "RETRY_DELAYS", [0.0, 0.0])
    monkeypatch.setattr(retry_mod, "TIMEOUT_PER_ATTEMPT", 5.0)


async def test_success_returns_immediately():
    calls = []

    @with_retry(agent_type="architect")
    async def ok():
        calls.append(1)
        return {"graph": {"id": "tg1"}}

    assert await ok() == {"graph": {"id": "tg1"}}
    assert len(calls) == 1


async def test_retryable_error_retries_then_succeeds():
    calls = []

    @with_retry(agent_type="architect")
    async def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise LLMAPIError("429")
        return {"ok": True}

    assert await flaky() == {"ok": True}
    assert len(calls) == 3


async def test_non_retryable_error_raises_without_retry():
    calls = []

    @with_retry(agent_type="architect")
    async def bad():
        calls.append(1)
        raise InvalidInputError("empty knowledge")

    with pytest.raises(InvalidInputError):
        await bad()
    assert len(calls) == 1


async def test_exhausted_retries_fall_into_agent_fallback():
    calls = []

    @with_retry(agent_type="architect")
    async def always_fail():
        calls.append(1)
        raise RetryableLlmError("503", status_code=503)

    result = await always_fail()
    assert len(calls) == 3  # MAX_RETRIES + 1
    assert result["fallback_used"] is True
    assert result["graph"] is None
    assert result["status"] == "failed"


async def test_unknown_agent_type_falls_to_system_fallback():
    @with_retry(agent_type="not_an_agent")
    async def always_fail():
        raise LLMAPIError("boom")

    result = await always_fail()
    assert result["system_fallback"] is True
    assert result["agent_type"] == "not_an_agent"


async def test_timeout_triggers_retry_then_fallback(monkeypatch):
    monkeypatch.setattr(retry_mod, "TIMEOUT_PER_ATTEMPT", 0.01)
    calls = []

    @with_retry(agent_type="critic")
    async def slow():
        calls.append(1)
        await asyncio.sleep(1)
        return {"late": True}

    result = await slow()
    assert len(calls) == 3
    assert result["fallback_used"] is True
    assert result["critic_report"]["passed"] is False
```


#### `tests/test_rules.py`

> 类型 `py` ｜ 大小 2.6KB ｜ 行数 89

```python
# tests/test_rules.py
# 规则层（R0–R7 / M1–M8）纯函数验证：金标回放 + 最小构造用例。
import json
from pathlib import Path

from backend.rules.material_rules import validate_material, validate_materials
from backend.rules.target_graph_rules import (
    is_valid,
    r0_knowledge_class,
    validate_target_graph,
)

GOLD_DIR = Path(__file__).resolve().parent / "fixtures" / "gold"


def _load_gold(name: str) -> dict:
    return json.loads((GOLD_DIR / name).read_text(encoding="utf-8"))


def _simple_graph() -> dict:
    return {
        "knowledge_class": "concept_only",
        "submodels": [
            {
                "id": "sm1",
                "role": "input_concept",
                "model_type": "discriminative",
                "output_space": {"concept": "向量召回", "negative": ["关键词召回"]},
                "contrast_set": ["关键词召回"],
                "materials_required": ["upper", "positive", "negative", "verify"],
            }
        ],
        "deps": [],
        "entry": ["sm1"],
        "exit": ["sm1"],
    }


def test_gold_01_is_valid():
    assert is_valid(_load_gold("gold_01_hybrid_recall.json"))


def test_simple_graph_valid():
    assert validate_target_graph(_simple_graph()) == []


def test_r0_missing_knowledge_class():
    issues = r0_knowledge_class({})
    assert len(issues) == 1 and issues[0].rule == "R0"


def test_r2_negative_empty():
    g = _simple_graph()
    g["submodels"][0]["output_space"]["negative"] = []
    issues = validate_target_graph(g)
    assert any(i.rule == "R2" and i.code == "negative_empty" for i in issues)


def test_m2b_positive_missing_concept():
    g = _simple_graph()
    m = {
        "material_id": "mat_sm1_positive_1",
        "submodel_id": "sm1",
        "type": "positive",
        "title": "正例",
        "content": "一个泛泛的例子",
        "align": {},
        "causal": {"cause": "c", "effect": "e"},
    }
    issues = validate_material(g, m)
    assert any(i.rule == "M2b" for i in issues)


def test_validate_materials_min_counts():
    g = _simple_graph()
    mats = [
        {
            "material_id": "mat_sm1_positive_1",
            "submodel_id": "sm1",
            "type": "positive",
            "title": "正例",
            "content": "向量召回 的一个例子",
            "align": {},
            "causal": {"cause": "c", "effect": "e"},
        }
    ]
    issues = validate_materials(g, mats)
    assert any(i.rule == "M2" and i.code == "positive_too_few" for i in issues)
    assert any(i.rule == "M2" and i.code == "negative_too_few" for i in issues)
```


#### `tests/test_unified_chat_history.py`

> 类型 `py` ｜ 大小 5.8KB ｜ 行数 180

```python
# tests/test_unified_chat_history.py
# D3 统一入口多轮记忆/对话历史 e2e：真实会话记忆图 + 真实 DB，路由与链路用 fake。
import json
import uuid

import httpx
import pytest
from fastapi import FastAPI
from sse_starlette.sse import AppStatus

from backend.api.v1 import unified_chat
from backend.api.v1.unified_chat import _LABEL_TO_MODE, _RouteResult
from backend.db.migrations import run_migrations
from backend.dependencies import AsyncSessionLocal, engine, get_current_user, get_db
from backend.main import app as main_app


@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


@pytest.fixture(autouse=True)
async def _dispose_engine():
    yield
    await engine.dispose()


@pytest.fixture(autouse=True)
async def _ensure_tables():
    await run_migrations()


class _Ctx:
    def __init__(self):
        self.user_id = str(uuid.uuid4())
        self.session_id = f"s-{uuid.uuid4().hex[:8]}"
        self.route_calls: list = []


@pytest.fixture
def ctx():
    return _Ctx()


@pytest.fixture
def app(ctx):
    test_app = FastAPI()
    test_app.include_router(unified_chat.router, prefix="/api/v1/chat")

    async def _fake_user():
        return {
            "user_id": ctx.user_id,
            "role": "learner",
            "tenant_id": "tenant_default",
        }

    async def _real_db():
        async with AsyncSessionLocal() as s:
            try:
                yield s
                await s.commit()
            except Exception:
                await s.rollback()
                raise

    test_app.dependency_overrides[get_current_user] = _fake_user
    test_app.dependency_overrides[get_db] = _real_db
    return test_app


async def _collect(app, payload):
    transport = httpx.ASGITransport(app=app)
    events = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("POST", "/api/v1/chat/stream", json=payload) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    return events


def _fake_route(ctx):
    async def _route(message, *, llm=None, history=None):
        ctx.route_calls.append(history)
        return _RouteResult(
            label="build_graph",
            execution_mode=_LABEL_TO_MODE["build_graph"],
            confidence=0.85,
            reason="测试路由",
        )

    return _route


async def test_multi_turn_history_flow(app, ctx, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _fake_route(ctx))

    async def _fake_architect(knowledge, **kwargs):
        return {"graph": {"knowledge": knowledge}, "status": "ok", "issues": []}

    monkeypatch.setattr(unified_chat, "run_architect", _fake_architect)

    # ── 第 1 轮：新会话无 history 事件，路由无上下文 ──
    ev1 = await _collect(
        app, {"session_id": ctx.session_id, "message": "只帮我拆靶图：向量召回"}
    )
    assert [e["type"] for e in ev1] == ["routing_decision", "progress", "result", "done"]
    assert ctx.route_calls[0] is None

    # ── 第 2 轮：带 history 事件 + 路由收到多轮上下文 ──
    ev2 = await _collect(
        app, {"session_id": ctx.session_id, "message": "那它的负例材料呢"}
    )
    assert [e["type"] for e in ev2] == [
        "history",
        "routing_decision",
        "progress",
        "result",
        "done",
    ]
    history = ev2[0]
    assert history["turn_count"] == 1
    assert len(history["recent"]) == 2
    assert history["recent"][0] == {
        "role": "user",
        "content": "只帮我拆靶图：向量召回",
    }
    assert history["recent"][1]["role"] == "assistant"
    assert "已拆解靶图" in history["recent"][1]["content"]
    assert ctx.route_calls[1] is not None
    assert ctx.route_calls[1]["turn_count"] == 1

    # ── 历史查询接口（真实 DB） ──
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get(f"/api/v1/chat/history/{ctx.session_id}")
        assert r.status_code == 200
        body = r.json()
    assert body["turn_count"] == 2
    assert body["last_label"] == "build_graph"
    assert [m["role"] for m in body["messages"]] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]
    assert body["messages"][0]["content"] == "只帮我拆靶图：向量召回"
    assert body["messages"][1]["content"].startswith("已拆解靶图")
    assert body["messages"][2]["content"] == "那它的负例材料呢"


async def test_pre_filter_turn_recorded(app, ctx):
    ev = await _collect(app, {"session_id": ctx.session_id, "message": "你好"})
    assert [e["type"] for e in ev] == ["token", "done"]

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get(f"/api/v1/chat/history/{ctx.session_id}")
        assert r.status_code == 200
        body = r.json()
    assert body["turn_count"] == 1
    assert body["last_label"] == "pre_filter"
    assert [m["role"] for m in body["messages"]] == ["user", "assistant"]
    assert body["messages"][0]["content"] == "你好"


async def test_history_endpoint_mounted_and_requires_auth():
    paths = {getattr(r, "path", "") for r in main_app.routes}
    assert "/api/v1/chat/history/{session_id}" in paths

    transport = httpx.ASGITransport(app=main_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/api/v1/chat/history/s-1")
        assert r.status_code in (401, 403)
```


#### `tests/test_unified_chat_route.py`

> 类型 `py` ｜ 大小 4.2KB ｜ 行数 136

````python
# tests/test_unified_chat_route.py
# 统一入口路由层（C1）离线验证：前置拦截五类 + 精确匹配不等于包含 + LLM 路由降级。
from backend.api.v1.unified_chat import (
    _LABEL_TO_MODE,
    _build_route_prompt,
    _extract_json,
    _llm_route,
    _pre_filter,
)


class _Resp:
    def __init__(self, content: str):
        self.content = content


class FakeRouteLLM:
    def __init__(self, outputs):
        self._outputs = list(outputs)
        self.calls = 0

    async def ainvoke(self, prompt):  # noqa: ANN001
        self.calls += 1
        out = self._outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return _Resp(out)


def test_pre_filter_greeting():
    assert _pre_filter("你好") is not None
    assert _pre_filter("hello") is not None
    assert _pre_filter("在吗") is not None


def test_pre_filter_thanks():
    assert _pre_filter("谢谢") is not None
    assert _pre_filter("非常感谢") is not None


def test_pre_filter_bye():
    assert _pre_filter("再见") is not None
    assert _pre_filter("拜拜") is not None


def test_pre_filter_identity_regex():
    assert _pre_filter("你是谁") is not None
    assert _pre_filter("介绍一下你自己") is not None


def test_pre_filter_capability_regex():
    assert _pre_filter("你能做什么") is not None
    assert _pre_filter("怎么使用你") is not None


def test_exact_match_not_contains():
    # 精确匹配 = 整句相等：'谢谢你' 带了额外内容应放行给路由
    assert _pre_filter("谢谢") is not None
    assert _pre_filter("谢谢你") is None
    assert _pre_filter("你好啊") is None


def test_real_question_passes_through():
    assert _pre_filter("什么是向量召回") is None
    assert _pre_filter("帮我拆个靶图：向量召回与关键词召回的区别") is None


async def test_llm_route_valid_label():
    llm = FakeRouteLLM(['{"label": "build_graph", "reason": "只要求靶图"}'])
    result = await _llm_route("只帮我拆个靶图", llm=llm)
    assert result.label == "build_graph"
    assert result.execution_mode == "single"
    assert result.confidence == 0.85
    assert "靶图" in result.reason


async def test_llm_route_invalid_label_falls_back():
    llm = FakeRouteLLM(['{"label": "unknown_thing", "reason": "x"}'])
    result = await _llm_route("随便问问", llm=llm)
    assert result.label == "full_pipeline"
    assert result.execution_mode == "pipeline"


async def test_llm_route_exception_falls_back():
    llm = FakeRouteLLM([RuntimeError("network down")])
    result = await _llm_route("什么是向量召回", llm=llm)
    assert result.label == "full_pipeline"
    assert result.execution_mode == "pipeline"


async def test_llm_route_fenced_json():
    llm = FakeRouteLLM(['```json\n{"label": "clarify", "reason": "不明确"}\n```'])
    result = await _llm_route("嗯……", llm=llm)
    assert result.label == "clarify"
    assert result.execution_mode == "clarify"


def test_extract_json_variants():
    assert _extract_json('{"label": "full_pipeline"}') == {"label": "full_pipeline"}
    assert _extract_json('```json\n{"label": "build_graph"}\n```') == {
        "label": "build_graph"
    }
    assert _extract_json('前缀 {"label": "clarify"} 后缀') == {"label": "clarify"}
    assert _extract_json("不是 JSON") == {}


def test_label_to_mode_mapping():
    assert _LABEL_TO_MODE == {
        "full_pipeline": "pipeline",
        "build_graph": "single",
        "materials": "guidance",
        "review": "guidance",
        "info": "guidance",
        "clarify": "clarify",
    }


def test_build_route_prompt_with_history():
    from langchain_core.messages import AIMessage, HumanMessage

    base = _build_route_prompt("只拆靶图")
    assert "用户输入：只拆靶图" in base
    assert "会话历史" not in base

    hist = {
        "summary": "用户想学向量召回",
        "messages": [
            HumanMessage(content="什么是向量召回"),
            AIMessage(content="已拆解靶图"),
        ],
    }
    prompt = _build_route_prompt("那它的负例材料呢", hist)
    assert "会话历史" in prompt
    assert "摘要：用户想学向量召回" in prompt
    assert "用户：什么是向量召回" in prompt
    assert "助手：已拆解靶图" in prompt
````


#### `tests/test_unified_chat_stream.py`

> 类型 `py` ｜ 大小 8.4KB ｜ 行数 251

```python
# tests/test_unified_chat_stream.py
# C2 SSE 分发端点离线验证：前置拦截 / full_pipeline / build_graph / guidance / clarify / 异常。
import json

import httpx
import pytest
from fastapi import FastAPI

from backend.api.v1 import unified_chat
from backend.dependencies import get_current_user, get_db

_FAKE_RESULT = {
    "knowledge": "什么是向量召回",
    "status": "ok",
    "fully_valid": True,
    "target_graph": {"knowledge": "什么是向量召回"},
    "target_graph_status": "ok",
    "architect_issues": [],
    "materials": [{"material_id": "mat_sm1_positive_1"}],
    "material_issues": [],
    "slot_count": 7,
    "degraded_count": 0,
    "critic": {"scores": {"alignment": 4}, "issues": [], "passed": True},
    "duration_ms": 12,
    "error": None,
}


@pytest.fixture(autouse=True)
def _fake_chat_memory(monkeypatch):
    """多轮记忆调用 fake 化：本文件保持离线/无 DB 写入（多轮真实链路见 test_unified_chat_history.py）。"""

    async def _fake_load(user_id, session_id, *, window_size=10, db=None):
        return {"messages": [], "summary": "", "turn_count": 0}

    async def _fake_record(user_id, session_id, user_message, assistant_message, **kwargs):
        return {"turn_count": 1, "summary": "", "should_summarize": False}

    async def _fake_save(db, **kwargs):
        return 1

    monkeypatch.setattr(unified_chat, "load_chat_history", _fake_load)
    monkeypatch.setattr(unified_chat, "record_chat_turn", _fake_record)
    monkeypatch.setattr(unified_chat, "save_chat_turn", _fake_save)


@pytest.fixture(autouse=True)
def _reset_sse_app_status():
    """sse-starlette 的 AppStatus.should_exit_event 是跨测试共用的 anyio.Event，
    会在首个测试的事件循环里创建；pytest-asyncio 每测试一个 loop，必须重置。"""
    from sse_starlette.sse import AppStatus

    AppStatus.should_exit = False
    AppStatus.should_exit_event = None
    yield
    AppStatus.should_exit = False
    AppStatus.should_exit_event = None


@pytest.fixture
def app():
    test_app = FastAPI()
    test_app.include_router(unified_chat.router, prefix="/api/v1/chat")

    async def _fake_user():
        return {
            "user_id": "00000000-0000-0000-0000-000000000001",
            "role": "learner",
            "tenant_id": "tenant_default",
        }

    async def _fake_db():
        yield None

    test_app.dependency_overrides[get_current_user] = _fake_user
    test_app.dependency_overrides[get_db] = _fake_db
    return test_app


async def _collect(app, payload):
    """调 SSE 端点并收集所有 data: 事件的 JSON 列表。"""
    transport = httpx.ASGITransport(app=app)
    events = []
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        async with client.stream("POST", "/api/v1/chat/stream", json=payload) as resp:
            assert resp.status_code == 200
            async for line in resp.aiter_lines():
                if line.startswith("data:"):
                    events.append(json.loads(line[5:].strip()))
    return events


def _route(label: str):
    from backend.api.v1.unified_chat import _LABEL_TO_MODE, _RouteResult

    async def _fake_route(message, *, llm=None, history=None):
        return _RouteResult(
            label=label,
            execution_mode=_LABEL_TO_MODE[label],
            confidence=0.85,
            reason="测试路由",
        )

    return _fake_route


async def test_pre_filter_branch_zero_llm(app, monkeypatch):
    async def _boom(message, *, llm=None, history=None):
        raise AssertionError("前置拦截命中时不应调用 LLM 路由")

    monkeypatch.setattr(unified_chat, "_llm_route", _boom)
    events = await _collect(app, {"session_id": "s1", "message": "你好"})
    assert [e["type"] for e in events] == ["token", "done"]
    assert "学诊" in events[0]["content"]


async def test_full_pipeline_stream(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("full_pipeline"))

    async def _fake_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        yield ("progress", "material_smith")
        yield ("progress", "critic")
        yield ("result", dict(_FAKE_RESULT))

    saved: dict = {}

    async def _fake_save(db, result, *, created_by=None, tenant_id="tenant_default"):
        saved["by"] = created_by
        saved["tenant"] = tenant_id
        return {
            "run_id": "00000000-0000-0000-0000-0000000000aa",
            "target_graph_id": "00000000-0000-0000-0000-0000000000bb",
            "material_set_id": "00000000-0000-0000-0000-0000000000cc",
        }

    monkeypatch.setattr(unified_chat, "iter_pipeline", _fake_iter)
    monkeypatch.setattr(unified_chat, "save_pipeline_result", _fake_save)

    events = await _collect(app, {"session_id": "s2", "message": "什么是向量召回"})
    assert [e["type"] for e in events] == [
        "routing_decision",
        "pipeline_plan",
        "progress",
        "progress",
        "progress",
        "result",
        "done",
    ]

    decision = events[0]
    assert decision["label"] == "full_pipeline"
    assert decision["execution_mode"] == "pipeline"
    assert decision["display"] == "学诊全链路"
    assert decision["confidence"] == 0.85

    plan = events[1]
    assert plan["title"] == "学诊全链路"
    assert [s["agent_type"] for s in plan["steps"]] == [
        "architect",
        "material_smith",
        "critic",
    ]

    assert [e["stage"] for e in events[2:5]] == [
        "architect",
        "material_smith",
        "critic",
    ]
    assert events[2]["label"] == "正在拆解渐构靶图..."

    result = events[5]["result"]
    assert result["fully_valid"] is True
    assert result["run_id"] == "00000000-0000-0000-0000-0000000000aa"
    assert result["target_graph_id"] == "00000000-0000-0000-0000-0000000000bb"
    assert saved == {
        "by": "00000000-0000-0000-0000-000000000001",
        "tenant": "tenant_default",
    }


async def test_build_graph_stream(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("build_graph"))

    async def _fake_architect(knowledge, **kwargs):
        return {
            "graph": {"knowledge": knowledge},
            "status": "ok",
            "issues": [],
            "attempt": 1,
        }

    monkeypatch.setattr(unified_chat, "run_architect", _fake_architect)

    events = await _collect(
        app, {"session_id": "s3", "message": "只帮我拆靶图：什么是向量召回"}
    )
    assert [e["type"] for e in events] == [
        "routing_decision",
        "progress",
        "result",
        "done",
    ]
    assert events[0]["label"] == "build_graph"
    assert events[0]["execution_mode"] == "single"
    result = events[2]["result"]
    assert result["mode"] == "build_graph"
    assert result["status"] == "ok"
    assert result["target_graph"]["knowledge"] == "只帮我拆靶图：什么是向量召回"


async def test_guidance_for_materials(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("materials"))
    events = await _collect(app, {"session_id": "s4", "message": "帮我生成材料"})
    assert [e["type"] for e in events] == ["routing_decision", "guidance", "done"]
    assert events[1]["action_url"] == "/api/v1/pipeline/run"
    assert "靶图" in events[1]["message"]


async def test_clarify_guidance(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("clarify"))
    events = await _collect(app, {"session_id": "s5", "message": "嗯"})
    assert [e["type"] for e in events] == ["routing_decision", "guidance", "done"]
    assert events[1]["action_url"] == ""
    assert "更具体" in events[1]["message"]


async def test_pipeline_error_emits_error_event(app, monkeypatch):
    monkeypatch.setattr(unified_chat, "_llm_route", _route("full_pipeline"))

    async def _boom_iter(knowledge, **kwargs):
        yield ("progress", "architect")
        raise RuntimeError("llm exploded")

    monkeypatch.setattr(unified_chat, "iter_pipeline", _boom_iter)
    monkeypatch.setattr(
        unified_chat, "save_pipeline_result", lambda *a, **k: _fail("不应落库")
    )
    events = await _collect(app, {"session_id": "s6", "message": "什么是向量召回"})
    assert [e["type"] for e in events] == [
        "routing_decision",
        "pipeline_plan",
        "progress",
        "error",
        "done",
    ]
    assert "异常" in events[3]["message"]


async def _fail(msg: str):
    raise AssertionError(msg)
```
