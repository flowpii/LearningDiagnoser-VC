---
title: 扩展：Langfuse 监控与评估完整指南 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 扩展-Langfuse监控与评估完整指南.html
---

# 扩展：Langfuse 监控与评估完整指南[¶](#langfuse "Permanent link")

> 📌 **这是一份独立的 Langfuse 使用指南**，不依赖任何特定项目。所有示例代码可直接复制运行，读者根据自己的项目结构选择接入方式。Langfuse 是目前最成熟的开源 LLM 可观测性平台，解决三个核心问题：**Token 成本不透明、线上问题难定位、质量迭代无基准**。

---

## 一、为什么需要 Langfuse[¶](#langfuse_1 "Permanent link")

上线一个 LLM 应用之后，最常遇到的三类困境：

**困境一：Token 账单来了，但不知道钱花在哪**
月底看到 DeepSeek / OpenAI 账单，不知道是哪个功能最费、是 Prompt 太长还是输出太多、哪个用户用得最重。

**困境二：用户说"答错了"，但不知道哪一步出的问题**
RAG 系统答错，是检索没召回正确文档？精排把相关文档排到后面了？还是生成时产生了幻觉？没有 trace 只能靠猜。

**困境三：改了 Prompt，不知道是变好了还是变差了**
凭感觉调 Prompt，没有量化对比，上线后才发现某类问题退化了。

Langfuse 用\*\*三个能力\*\*解决这三个困境：

| 困境 | Langfuse 能力 | 解决方式 |
| --- | --- | --- |
| 账单不透明 | **Cost Tracking** | 按模型/功能/用户分组统计 Token 和成本，实时可视化 |
| 问题难定位 | **Trace** | 每次请求的完整调用链（每步的输入/输出/耗时/Token） |
| 迭代无基准 | **Dataset + Evaluation** | 评测集批量运行 + 指标对比，Prompt 改动前后一目了然 |

---

## 二、部署与配置[¶](#_1 "Permanent link")

### 2.1 方案选择[¶](#21 "Permanent link")

| 方案 | 适合场景 | 成本 |
| --- | --- | --- |
| **Langfuse Cloud（云端）** | 快速试用、小团队 | 免费额度够用，付费扩量 |
| **自托管（Docker Compose）** | 数据不出内网、生产环境 | 免费，自己维护 |

### 2.2 云端快速开始[¶](#22 "Permanent link")

```
# 1. 注册账号
# 访问 https://cloud.langfuse.com，注册并创建 Project

# 2. 获取密钥
# Project Settings → API Keys → 复制 Public Key 和 Secret Key

# 3. 安装 SDK
pip install langfuse
```

### 2.3 自托管（推荐生产使用）[¶](#23 "Permanent link")

```
# docker-compose.langfuse.yml
version: "3.8"
services:
  langfuse-server:
    image: langfuse/langfuse:latest
    ports:
      - "3000:3000"
    environment:
      DATABASE_URL: postgresql://langfuse:langfuse@db:5432/langfuse
      NEXTAUTH_SECRET: your-secret-key-min-32-chars
      NEXTAUTH_URL: http://localhost:3000
      SALT: your-salt-string
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      POSTGRES_USER: langfuse
      POSTGRES_PASSWORD: langfuse
      POSTGRES_DB: langfuse
    volumes:
      - langfuse_postgres:/var/lib/postgresql/data

volumes:
  langfuse_postgres:
```

```
# 启动
docker-compose -f docker-compose.langfuse.yml up -d

# 访问 http://localhost:3000，注册管理员账号，创建 Project，获取 API Keys
```

### 2.4 环境变量配置[¶](#24 "Permanent link")

```
# .env.local（加在你的项目环境变量里）
LANGFUSE_SECRET_KEY=sk-lf-xxxxxxxxxxxxxxxx
LANGFUSE_PUBLIC_KEY=pk-lf-xxxxxxxxxxxxxxxx
LANGFUSE_HOST=https://cloud.langfuse.com    # 自托管改为 http://localhost:3000
```

```
# 验证连接是否正常
from langfuse import Langfuse

lf = Langfuse()          # 自动读取环境变量
lf.auth_check()          # 打印 "Auth check successful" 则连接正常
```

---

## 三、接入方式一：LangChain 回调（最快，改动最少）[¶](#langchain "Permanent link")

适合场景：已有 LangChain 代码，想最快接上 Langfuse，**一行代码接入**。

### 3.1 基本用法[¶](#31 "Permanent link")

```
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langfuse.callback import CallbackHandler

# 创建 Langfuse 回调（每个请求创建一个，带上 session/user 信息）
handler = CallbackHandler(
    session_id="session-abc123",   # 标识会话，同一会话的 trace 归在一起
    user_id="user-liming",         # 标识用户，用于按用户统计成本
    metadata={"env": "prod"},      # 自定义元数据（任意 dict）
)

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# 把 handler 传入 config 即可，其余代码一字不改
response = await llm.ainvoke(
    [HumanMessage(content="什么是 Transformer？")],
    config={"callbacks": [handler]},
)

print(response.content)
# Langfuse 后台可以看到这次调用的完整 trace
```

### 3.2 Chain 和 Agent 的接入[¶](#32-chain-agent "Permanent link")

```
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langfuse.callback import CallbackHandler

# 构建一个简单的 Chain
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是一个专业的技术老师，回答要简洁准确。"),
    ("human", "{question}"),
])
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
chain = prompt | llm

# 接入 Langfuse：只需在 invoke 时传 callbacks
handler = CallbackHandler(
    session_id="session-001",
    user_id="student-001",
    tags=["qa", "technical"],      # 标签，方便在后台过滤
)

result = await chain.ainvoke(
    {"question": "解释一下 Attention 机制"},
    config={"callbacks": [handler]},
)
```

### 3.3 在 Langfuse 后台看到什么[¶](#33-langfuse "Permanent link")

接入后，每次调用在后台会生成一条 **Trace**，点开可以看到：

```
Trace: session-001 | user: student-001 | 耗时: 1.2s | Token: 143

└── LLMChain
    ├── 输入: {"question": "解释一下 Attention 机制"}
    ├── Prompt (格式化后): "你是一个专业的技术老师...\nHuman: 解释一下..."
    ├── LLM 调用: gpt-4o-mini
    │   ├── Prompt Tokens: 52
    │   ├── Completion Tokens: 91
    │   ├── 总 Token: 143
    │   ├── 成本: $0.000043
    │   └── 耗时: 1.18s
    └── 输出: "Attention 机制让模型在生成每个词时..."
```

---

## 四、接入方式二：手动 SDK（最灵活，精确控制）[¶](#sdk "Permanent link")

适合场景：多步骤流程（检索→精排→生成）、想把每一步单独记录、或者不用 LangChain 的场景。

### 4.1 核心概念[¶](#41 "Permanent link")

Langfuse 的 trace 结构：

```
Trace（一次完整请求）
  └── Span（一个处理步骤，可嵌套）
        ├── Generation（一次 LLM 调用，Span 的特化）
        └── Span（子步骤）
              └── Generation（子步骤里的 LLM 调用）
```

### 4.2 手动记录多步骤流程[¶](#42 "Permanent link")

```
from langfuse import Langfuse
from langfuse.model import CreateSpanBody, CreateGenerationBody
import time

lf = Langfuse()

async def rag_pipeline(question: str, user_id: str) -> str:
    # 创建 Trace（代表这次完整的问答请求）
    trace = lf.trace(
        name="rag-qa",               # trace 名称（在后台分类显示）
        user_id=user_id,
        input={"question": question},
        tags=["rag", "production"],
    )

    # Step 1：检索（记录为 Span）
    t0 = time.time()
    retrieved_docs = await retrieve(question)    # 你的检索函数
    retrieval_span = trace.span(
        name="retrieval",
        input={"query": question},
        output={"docs_count": len(retrieved_docs), "docs": [d["title"] for d in retrieved_docs]},
        metadata={"retriever": "milvus", "top_k": 5},
    )
    retrieval_span.end(end_time=time.time())

    # Step 2：精排（记录为 Span）
    t1 = time.time()
    reranked = await rerank(question, retrieved_docs)    # 你的精排函数
    rerank_span = trace.span(
        name="rerank",
        input={"query": question, "candidates": len(retrieved_docs)},
        output={"top_doc": reranked[0]["title"] if reranked else None},
        metadata={"reranker": "bge-reranker-large"},
    )
    rerank_span.end(end_time=time.time())

    # Step 3：生成（记录为 Generation，Langfuse 会自动统计 Token）
    context = "\n".join([d["content"] for d in reranked[:3]])
    prompt_text = f"基于以下内容回答问题：\n{context}\n\n问题：{question}"

    t2 = time.time()
    llm_response = await call_llm(prompt_text)   # 你的 LLM 调用函数
    generation = trace.generation(
        name="answer-generation",
        model="deepseek-chat",
        input=prompt_text,
        output=llm_response.content,
        usage={
            "input": llm_response.usage.prompt_tokens,        # Prompt Token 数
            "output": llm_response.usage.completion_tokens,   # Completion Token 数
        },
    )
    generation.end()

    # 更新 Trace 的最终输出
    trace.update(
        output={"answer": llm_response.content, "sources": [d["title"] for d in reranked[:3]]},
        metadata={"total_docs_retrieved": len(retrieved_docs)},
    )

    return llm_response.content
```

在 Langfuse 后台看到的 trace 结构：

```
Trace: rag-qa | 耗时: 2.3s

├── Span: retrieval         耗时: 0.45s   召回 5 篇文档
├── Span: rerank            耗时: 0.38s   精排完成
└── Generation: answer-generation
        Model: deepseek-chat
        Prompt Tokens: 892
        Completion Tokens: 214
        总 Token: 1106
        成本: ¥0.0028
```

这样看一眼就知道：检索耗了 0.45s、精排 0.38s、生成 1.47s，Token 大头在 Prompt（因为 context 太长）。

### 4.3 嵌套 Span（多层流程）[¶](#43-span "Permanent link")

```
# 如果流程有多层嵌套（比如 Pipeline 里每个 Agent 又有子步骤）
trace = lf.trace(name="job-preparation-pipeline", user_id="liming")

# 第一个 Agent：简历审查
resume_span = trace.span(name="resume-review-agent")
    # 简历审查内部的并行维度评审
for dim in ["education", "experience", "skills", "projects", "expression", "potential"]:
    dim_span = resume_span.span(name=f"dim-{dim}")
    score = await evaluate_dimension(dim)
    dim_span.end(output={"score": score, "dimension": dim})
resume_span.end(output={"overall_score": 78})

# 第二个 Agent：模拟面试（上下文来自简历审查）
interview_span = trace.span(
    name="interview-agent",
    input={"resume_result": {"overall_score": 78}},  # 前序输出作为输入
)
interview_result = await run_interview()
interview_span.end(output={"overall_score": 76})

trace.update(output={"pipeline": "job_preparation", "steps_completed": 2})
```

---

## 五、接入方式三：LangGraph 集成（节点级可见）[¶](#langgraph "Permanent link")

适合场景：用 LangGraph 构建图，想看到每个节点的执行情况。

### 5.1 通过回调透传[¶](#51 "Permanent link")

```
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage, AIMessage
from langfuse.callback import CallbackHandler
from typing import TypedDict

class SimpleState(TypedDict):
    messages: list
    result: str

# 定义节点
async def node_retrieve(state: SimpleState) -> dict:
    # 检索逻辑
    query = state["messages"][-1].content
    docs = await retrieve(query)
    return {"result": str(docs)}

async def node_generate(state: SimpleState) -> dict:
    # 生成逻辑（LLM 调用）
    from langchain_openai import ChatOpenAI
    llm = ChatOpenAI(model="gpt-4o-mini")
    # 注意：这里的 LLM 调用会自动被回调捕获
    resp = await llm.ainvoke(state["messages"])
    return {"messages": state["messages"] + [AIMessage(content=resp.content)]}

# 构建图
builder = StateGraph(SimpleState)
builder.add_node("retrieve", node_retrieve)
builder.add_node("generate", node_generate)
builder.add_edge(START, "retrieve")
builder.add_edge("retrieve", "generate")
builder.add_edge("generate", END)
graph = builder.compile()

# 运行时传入 Langfuse 回调
handler = CallbackHandler(
    session_id="session-rag-001",
    user_id="student-001",
    trace_name="langgraph-rag",   # 给这次 trace 命名
)

result = await graph.ainvoke(
    {"messages": [HumanMessage(content="什么是 RAG？")], "result": ""},
    config={"callbacks": [handler]},   # 透传给所有节点
)
```

后台看到的 trace 会按节点展示：

```
Trace: langgraph-rag | 总耗时: 1.8s

├── node: retrieve    耗时: 0.42s
│   输入: {"query": "什么是 RAG？"}
│   输出: {"result": "[{title: 'rag_basics.md', ...}]"}
│
└── node: generate    耗时: 1.38s
    ├── 输入 messages: ["什么是 RAG？"]
    └── LLM: gpt-4o-mini
        Prompt Tokens: 342  Completion Tokens: 187  成本: $0.000088
```

### 5.2 手动 + 回调混合（最精细）[¶](#52 "Permanent link")

对复杂图，用手动 SDK 创建 Trace，再把 handler 绑到这个 Trace 上：

```
from langfuse import Langfuse
from langfuse.callback import CallbackHandler

lf = Langfuse()

async def run_agent(user_input: str, user_id: str):
    # 手动创建 Trace，控制 trace 级别的元数据
    trace = lf.trace(
        name="interview-agent",
        user_id=user_id,
        input={"message": user_input},
        session_id="interview-session-001",
    )

    # 把这个 Trace 的 handler 传给图，节点级 LLM 调用自动挂到这个 Trace 下
    handler = trace.get_langchain_handler()

    result = await interview_graph.ainvoke(
        {"messages": [HumanMessage(content=user_input)]},
        config={"callbacks": [handler]},
    )

    # 更新 Trace 最终输出
    trace.update(output={"reply": result["messages"][-1].content})
    lf.flush()    # 确保数据发出（异步场景下重要）

    return result
```

---

## 六、Token 成本监控[¶](#token "Permanent link")

### 6.1 自动成本计算[¶](#61 "Permanent link")

只要在 Generation 里填了 `model` 和 `usage`，Langfuse 会自动按内置价格表（支持 OpenAI / Anthropic / 国内主流）换算成本。自定义模型（如 DeepSeek）需要先配价格：

```
# 在 Langfuse 后台：Settings → Models → Add Model
# 填写：
#   Model name pattern: deepseek-chat
#   Input price per 1K tokens: 0.0014 (¥/1K，按当前价格填)
#   Output price per 1K tokens: 0.0028

# 或者通过 API 注册：
from langfuse import Langfuse
lf = Langfuse()

lf.create_model(
    model_name="deepseek-chat",
    match_pattern="deepseek-chat",
    unit="TOKENS",
    input_price=0.0014,    # 每 1K input token 的价格（你的计费单位）
    output_price=0.0028,
    tokenizer_id="cl100k_base",
)
```

### 6.2 手动传入 usage（最准确）[¶](#62-usage "Permanent link")

```
# 从模型响应里取 usage，手动传给 Langfuse，避免估算误差
response = await llm.ainvoke(messages)

generation = trace.generation(
    name="qa-generation",
    model="deepseek-chat",
    input=str(messages),
    output=response.content,
    usage={
        "input": response.response_metadata["token_usage"]["prompt_tokens"],
        "output": response.response_metadata["token_usage"]["completion_tokens"],
        "total": response.response_metadata["token_usage"]["total_tokens"],
        "unit": "TOKENS",
    },
)
generation.end()
```

### 6.3 在后台看成本[¶](#63 "Permanent link")

Langfuse Dashboard 提供的成本视图：

```
成本分析（本月）：
  按模型分组：
    deepseek-chat     ¥ 128.40   (87%)
    deepseek-coder    ¥  19.20   (13%)

  按功能分组（用 tags 区分）：
    [qa]              ¥  89.30   (61%)
    [interview]       ¥  32.10   (22%)
    [resume]          ¥  16.80   (11%)
    [exam]            ¥   9.40   (6%)

  按用户分组（Top 5）：
    user-liming       ¥  12.40
    user-xiaoming     ¥   8.30
    ...
```

实现按功能/用户分组，只需在 trace 里带上正确的 `tags` 和 `user_id`：

```
# QA 请求
handler = CallbackHandler(
    user_id=current_user["user_id"],
    tags=["qa", "rag"],         # 加 tags 后就能在后台按功能过滤
    session_id=session_id,
)

# 面试请求
handler = CallbackHandler(
    user_id=current_user["user_id"],
    tags=["interview", "state-machine"],
    session_id=session_id,
)
```

### 6.4 成本告警[¶](#64 "Permanent link")

Langfuse Cloud 支持设置告警规则（Settings → Alerts）：

```
规则示例：
  - 单次请求 Token > 5000    → 告警（Prompt 可能过长）
  - 每小时成本 > ¥50         → 告警（异常流量）
  - 某用户单日成本 > ¥20     → 告警（疑似滥用）
```

自托管可通过 Langfuse API 拉取指标，自己接监控系统：

```
# 定时拉取成本数据，接入 Grafana / 企业监控
from langfuse import Langfuse

lf = Langfuse()
metrics = lf.get_daily_metrics(
    trace_name="rag-qa",
    from_timestamp="2024-01-01",
    to_timestamp="2024-01-31",
)
# metrics 包含每日的 cost / token / 调用次数
```

---

## 七、问题定位实战[¶](#_2 "Permanent link")

### 7.1 定位 RAG 答错的根因[¶](#71-rag "Permanent link")

用户反馈：问了"LoRA 微调的原理"，答案答非所问。进 Langfuse 定位：

```
步骤1：在 Langfuse 搜索这条 trace
  Traces → 搜索 "LoRA 微调" → 找到对应记录

步骤2：看 retrieval span
  输入: "LoRA 微调的原理"
  输出: ["bert_finetune.md", "transformer_basics.md", "lora_intro.md"]
  → lora_intro.md 召回了，排在第 3

步骤3：看 rerank span
  输入: 5 篇文档
  输出: 排序后 Top3 = ["transformer_basics.md", "bert_finetune.md", "lora_intro.md"]
  → ❗ 精排把 lora_intro.md 排到第 3，截断 top2 时被丢掉了

步骤4：看 generation span
  Context 里没有 lora_intro.md 的内容
  → LLM 只能基于 transformer 基础知识泛泛回答

根因：精排模型对"LoRA"这类术语的相关性判断偏差，导致最相关文档被排到截断线外。
改进：① 增大 top_k；② 换精排模型；③ LoRA 类术语加权。
```

### 7.2 定位路由失败[¶](#72 "Permanent link")

```
步骤1：在 Traces 里过滤 tag=routing_decision，找到 label 为错误类型的记录

步骤2：看 LLM routing 的 Generation
  输入 Prompt: "判断...用户输入：帮我复习一下简历写法"
  输出: {"label": "qa", "reason": "技术知识问答"}
  → 应该路由到 resume，却路由到了 qa

根因：Prompt 里对 resume 的描述是"需上传 PDF 简历"，
     用户说"复习简历写法"不含上传意图，LLM 判断为技术知识问答。
改进：在路由 Prompt 里补充"询问简历怎么写/简历技巧"也属于 resume 范畴。
```

### 7.3 定位高延迟请求[¶](#73 "Permanent link")

```
# 通过 API 拉取 P95 延迟高的 trace，批量分析
from langfuse import Langfuse

lf = Langfuse()
slow_traces = lf.get_traces(
    tags=["interview"],
    order_by="latency",
    order="DESC",
    limit=20,
)

for trace in slow_traces.data:
    print(f"Trace {trace.id}: {trace.latency:.2f}s | session: {trace.session_id}")
    # 进后台点开这些 trace，逐步看是哪个 Span 最慢
```

---

## 八、Score 回写（质量信号收集）[¶](#score "Permanent link")

### 8.1 用户反馈（👍/👎）[¶](#81 "Permanent link")

```
from langfuse import Langfuse

lf = Langfuse()

# 用户点了 👍
async def user_feedback(trace_id: str, is_positive: bool, comment: str = ""):
    lf.score(
        trace_id=trace_id,           # 从响应里透传给前端，前端反馈时带回来
        name="user-feedback",        # score 名称（可以有多个）
        value=1.0 if is_positive else 0.0,
        comment=comment,
    )
```

实现方式：SSE 的 `done` 事件里带上 `trace_id`，前端用户点击 👍/👎 时把 `trace_id` 回传到后端。

### 8.2 LLM 评委打分回写[¶](#82-llm "Permanent link")

```
# 自动评估后把分数写回对应 trace
async def auto_evaluate(trace_id: str, question: str, answer: str, reference: str):
    # 调用 LLM 评委（见扩展-评估方案 第四节）
    score = await judge(question=question, reference=reference, answer=answer)

    lf.score(
        trace_id=trace_id,
        name="llm-judge-score",
        value=score["score"] / 5.0,   # 归一化到 0-1
        comment=score["reason"],
    )
```

### 8.3 在后台看 Score 分布[¶](#83-score "Permanent link")

接入 score 后，Langfuse 后台会显示：

```
Score 分析（user-feedback）：
  平均分: 0.82
  分布: 👍 82%  👎 18%

  按 tag 分组：
    [qa]       均分 0.87
    [interview] 均分 0.79
    [resume]   均分 0.83

  低分 Trace（value < 0.3）：共 47 条，点击进入定位
```

---

## 九、Dataset 与离线评估[¶](#dataset "Permanent link")

### 9.1 创建评测集[¶](#91 "Permanent link")

```
from langfuse import Langfuse

lf = Langfuse()

# 创建一个评测集
dataset = lf.create_dataset(
    name="qa-eval-v1",
    description="QA Agent 评测集，覆盖 RAG/直答/边界用例",
)

# 添加样本
samples = [
    {
        "input": {"question": "什么是 RAG 的核心原理？"},
        "expected_output": {"answer_mode": "rag", "must_contain": ["检索", "增强", "生成"]},
    },
    {
        "input": {"question": "你好"},
        "expected_output": {"route": "pre_filter"},
    },
    {
        "input": {"question": "帮我批改试卷"},
        "expected_output": {"route": "exam"},
    },
]

for s in samples:
    lf.create_dataset_item(
        dataset_name="qa-eval-v1",
        input=s["input"],
        expected_output=s["expected_output"],
    )
```

### 9.2 批量运行评测[¶](#92 "Permanent link")

```
from langfuse import Langfuse

lf = Langfuse()

async def run_evaluation(dataset_name: str, run_name: str):
    """对评测集的每条样本跑系统，把结果关联到 Langfuse。"""
    dataset = lf.get_dataset(dataset_name)

    for item in dataset.items:
        # 创建 trace，绑定到 dataset item
        with item.observe(run_name=run_name) as trace:
            question = item.input["question"]

            # 调你的系统（这里用 mock 示意）
            answer = await your_qa_system(question)

            # 写回这条样本的分数（客观指标）
            expected = item.expected_output
            if "must_contain" in expected:
                hits = sum(1 for kw in expected["must_contain"] if kw in answer)
                score = hits / len(expected["must_contain"])
                lf.score(
                    trace_id=trace.id,
                    name="keyword-coverage",
                    value=score,
                )

    print(f"评测运行 [{run_name}] 完成，去 Langfuse 后台看结果对比")
```

```
# 运行评测（用不同 run_name 对比不同版本）
await run_evaluation("qa-eval-v1", run_name="prompt-v1")
# 改了 Prompt 后再跑
await run_evaluation("qa-eval-v1", run_name="prompt-v2")
```

### 9.3 在后台对比版本[¶](#93 "Permanent link")

```
Dataset: qa-eval-v1

               prompt-v1    prompt-v2    变化
keyword-coverage  0.71        0.84       +0.13 ✅
user-feedback     0.78        0.81       +0.03 ✅
llm-judge         3.2/5       3.8/5      +0.6  ✅

点击任意指标 → 看哪些样本分数变化最大 → 定位改进点
```

---

## 十、生产监控仪表板[¶](#_3 "Permanent link")

建议钉到 Langfuse Dashboard 的指标（新建 Dashboard → Add Charts）：

| 指标 | 图表类型 | 告警阈值 |
| --- | --- | --- |
| 每日调用次数（按 tag） | 折线图 | - |
| 平均 / P95 延迟 | 折线图 | P95 > 5s 告警 |
| 每日 Token 成本 | 柱状图 | 日成本 > 预算 × 110% |
| 用户满意度（score 均值） | 折线图 | 低于 0.75 告警 |
| 错误率（trace 中含 error） | 折线图 | > 5% 告警 |
| 降级率（fallback\_used=True） | 折线图 | > 5% 告警 |

配置降级率监控（需在 trace metadata 里带上信号）：

```
# 在发生降级时，更新 trace 的 metadata
trace.update(
    metadata={
        "fallback_used": True,
        "fallback_reason": "llm_api_timeout",
    },
    level="WARNING",   # trace 级别：DEFAULT / DEBUG / WARNING / ERROR
)
```

后台过滤 `level=WARNING` + `metadata.fallback_used=true`，就能统计降级率、批量看降级 trace。

---

## 十一、常见问题[¶](#_4 "Permanent link")

**Q：数据有延迟，trace 不是实时的？**
Langfuse SDK 默认异步批量上报（攒一批再发），正常延迟 1-5 秒。需要立即看到时调 `lf.flush()`。

**Q：在测试环境不想产生真实数据？**
配置 `LANGFUSE_ENABLED=false`，或用 `langfuse.enabled = False` 关掉，SDK 会静默跳过所有上报。

**Q：trace 太多，后台很卡？**
在 `langfuse.trace()` 时设置 `sample_rate`（如只上报 10% 的 trace），或按环境区分（开发环境不上报）。

**Q：多个服务（异步队列/Worker）怎么串成一条 trace？**
把 `trace_id` 和 `observation_id` 通过消息队列传递，Worker 里用 `lf.trace(id=trace_id)` 恢复 trace 继续写入。

---

## 总结[¶](#_5 "Permanent link")

| 目标 | 用 Langfuse 的哪个功能 |
| --- | --- |
| Token 成本透明 | Cost Tracking（注册模型价格 + usage 传入） |
| 问题根因定位 | Trace（多步 Span + LLM Generation） |
| 质量信号收集 | Score（用户反馈 + LLM 评委） |
| 版本对比防退化 | Dataset + Runs 对比 |
| 生产持续监控 | Dashboard（延迟/成本/满意度/降级率） |

**三种接入方式的选择**：
- 最快上手 → **LangChain 回调**（一行代码，适合已有 LangChain 代码）
- 多步骤精细 → **手动 SDK**（每步 Span 都可见，适合 RAG / Pipeline）
- LangGraph → **回调透传 + 手动混合**（节点级可见 + Trace 级元数据控制）

一个 LLM 系统接上 Langfuse 之后，\*\*Token 成本、问题定位、质量迭代\*\*就都有了量化依据——这是从"能跑"到"可运营"的关键一步。
