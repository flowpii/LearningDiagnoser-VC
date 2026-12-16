---
title: 5.5 Milvus 初始化与知识库写入 - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-05-Milvus初始化与知识库写入.html
---

# 5.5 Milvus 初始化与知识库写入[¶](#55-milvus "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解知识库的集合设计：单 Collection + `tenant_id` 字段过滤实现多租户隔离
- 掌握 `MilvusClient` API：`create_schema` / `prepare_index_params` / `upsert` / `delete`
- 理解 **Contextual RAG** 的价值：嵌入前用 LLM 为每个 chunk 补充一句位置上下文，提升检索准确性
- 实现 `generate_chunk_context()` 和 `add_context()` 的异步并发调用
- 完成 `build_knowledge_base.py` 完整版（五步流水线：读取 → 分块 → 上下文增强 → 嵌入 → 写入）

> 💡 **本节完成后，离线建库全流程跑通。** 5.2–5.4 做了读取、分块、嵌入，本节做最后两步：Contextual 上下文增强 + 写入 Milvus，知识库就可以接受检索了。

---

## 📁 本节要创建 / 修改的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `scripts/init_milvus.py` | 🔨 创建 | 用 `MilvusClient` 建 Schema + 双索引，初始化 `knowledge_domain` |
| `backend/core/knowledge_base.py` | 🔨 补全（写入部分） | 追加 `KnowledgeBaseClient`（写入方法），5.6 再补检索方法 |
| `scripts/build_knowledge_base.py` | 🔨 完整版 | 追加 Step 2.5 Contextual RAG + `write_to_milvus` + CLI 入口 |

---

## 5.5.1 知识库集合设计[¶](#551 "Permanent link")

本项目只创建一个 Milvus Collection：`knowledge_domain`。

**多租户隔离靠 `tenant_id` 字段过滤实现：**

```
写入时：每个 chunk 携带 tenant_id（如 "tenant_A"）和 course_id
查询时：filter = 'tenant_id == "tenant_A"'          （只看本租户）
       filter = 'tenant_id == "tenant_A" and course_id == "xxx"'  （限定课程）
```

**为什么不需要额外的"通用知识"集合：**

本项目有意图分类器（5.8 节），会在检索之前把问题分为两类：
- **GENERAL**（"什么是面向对象"这类通用 IT 问题）→ 直接走 LLM 回答，不触发检索
- **SPECIALIZED**（课程专业问题）→ 进入检索流程，查 `knowledge_domain`

通用问题在上游就被拦截，知识库只需存放各租户的课程专属内容即可。一个 Collection + `tenant_id` 过滤就能完成全部隔离需求，设计简单，维护成本低。

---

## 5.5.2 MilvusClient API 要点[¶](#552-milvusclient-api "Permanent link")

pymilvus 2.4 引入 `MilvusClient`，主要 API 如下：

| 操作 | API |
| --- | --- |
| 连接 | `MilvusClient(uri="http://host:port")` |
| 建 Schema | `client.create_schema()` + `schema.add_field(...)` |
| 建索引参数 | `client.prepare_index_params()` + `index_params.add_index(...)` |
| 建 Collection | `client.create_collection(name, schema, index_params)` 自动建索引+加载 |
| 检查存在 | `client.has_collection(name)` |
| 删除 Collection | `client.drop_collection(name)` |
| 写入（Upsert） | `client.upsert(name, data=[{dict}, ...])` 行格式 |
| 删除数据 | `client.delete(name, filter='...')` |
| 混合检索 | `client.hybrid_search(name, reqs, ranker=..., ...)` |

**行格式写入的优势**：每行是一个 `dict`，key 是字段名，字段顺序无关；Schema 新增字段时不会导致列错位。

本节及 5.6 节的 `knowledge_base.py` 统一使用以下 import：

```
from pymilvus import MilvusClient, AnnSearchRequest, WeightedRanker
```

---

## 5.5.3 scripts/init\_milvus.py[¶](#553-scriptsinit_milvuspy "Permanent link")

初始化脚本在部署时或需要重置 Schema 时\*\*手动运行一次\*\*，建立 `knowledge_domain` Collection 及 Dense + Sparse 双索引。

> ⚠️ 此脚本会删除并重建 Collection，已有知识库数据会清空，运行前请确认。

```
# scripts/init_milvus.py
# 执行：python scripts/init_milvus.py
import os
from pymilvus import MilvusClient, DataType
from backend.config import get_settings


MILVUS_URI = f"http://{get_settings().milvus_host}:{get_settings().milvus_port}"
VECTOR_DIM = 1024                  # BGE-M3 稠密向量维度
COLLECTION_NAME = "knowledge_domain"  # 单集合，靠 tenant_id 区分租户


def build_schema(client: MilvusClient):
    """构建集合 schema：稠密 + 稀疏双向量 + 标量字段（含 tenant_id）。"""
    schema = client.create_schema(auto_id=False, enable_dynamic_field=True)
    schema.add_field("id",               DataType.VARCHAR, is_primary=True, max_length=64)
    schema.add_field("embedding",        DataType.FLOAT_VECTOR, dim=VECTOR_DIM)      # 稠密
    schema.add_field("sparse_embedding", DataType.SPARSE_FLOAT_VECTOR)              # 稀疏
    schema.add_field("content",          DataType.VARCHAR, max_length=4096)
    schema.add_field("tenant_id",        DataType.VARCHAR, max_length=64)           # 多租户隔离
    schema.add_field("chunk_index",      DataType.INT64)
    schema.add_field("document_id",      DataType.VARCHAR, max_length=64)
    schema.add_field("course_id",        DataType.VARCHAR, max_length=64)
    schema.add_field("source_name",      DataType.VARCHAR, max_length=256)
    schema.add_field("chunk_type",       DataType.VARCHAR, max_length=32)
    schema.add_field("version",          DataType.VARCHAR, max_length=32)
    schema.add_field("updated_at",       DataType.INT64)
    return schema


def build_index_params(client: MilvusClient):
    """构建索引：稠密 HNSW、稀疏 SPARSE_INVERTED、标量 INVERTED。"""
    ip = client.prepare_index_params()
    # 稠密向量：HNSW + COSINE（语义相似度）
    ip.add_index(field_name="embedding", index_type="HNSW", metric_type="COSINE",
                 params={"M": 16, "efConstruction": 256})
    # 稀疏向量：SPARSE_INVERTED_INDEX + IP（内积）；drop_ratio_build 丢弃最低权重 token 省存储
    ip.add_index(field_name="sparse_embedding", index_type="SPARSE_INVERTED_INDEX",
                 metric_type="IP", params={"drop_ratio_build": 0.2})
    # 标量字段：INVERTED 索引，加速 filter 过滤
    ip.add_index(field_name="tenant_id", index_type="INVERTED")
    ip.add_index(field_name="course_id", index_type="INVERTED")
    return ip


def main():
    print(f"连接 Milvus：{MILVUS_URI}")
    client = MilvusClient(uri=MILVUS_URI)

    if client.has_collection(COLLECTION_NAME):
        print(f"🗑️  删除旧集合 '{COLLECTION_NAME}'...")
        client.drop_collection(COLLECTION_NAME)

    # create_collection 传 index_params 会一并建索引并加载
    client.create_collection(
        collection_name=COLLECTION_NAME,
        schema=build_schema(client),
        index_params=build_index_params(client),
    )
    print(f"✅ 集合 '{COLLECTION_NAME}' 创建完成（含索引，已加载）")
    print("当前集合：", client.list_collections())
    print("⚠️  集合已重建，原有数据已清空，请重新运行 build_knowledge_base.py 导入。")


if __name__ == "__main__":
    main()
```

**运行**：

```
conda activate edu_agent
python scripts/init_milvus.py
```

**预期输出**：

```
连接 Milvus：http://localhost:19531
  🗑️  删除已有 Collection 'knowledge_domain'...（如果已存在）
  ✅ 'knowledge_domain' 创建完成（Dense + Sparse 双索引，已加载）

🎉 初始化完成！当前 Collection：['knowledge_domain']
```

---

## 5.5.4 Contextual RAG：为什么要在嵌入前补充上下文[¶](#554-contextual-rag "Permanent link")

这是本节最重要的设计点。

### 问题：孤立 chunk 丢失了"在哪里"的信息[¶](#chunk "Permanent link")

文档切分后，每个 chunk 只有自己这段文字，缺乏上下文定位。例如：

```
chunk 内容：
  "它的主要作用是降低类之间的耦合度，让对象的创建和使用分离。"

问题：
  "它"指什么？嵌入模型不知道这段话在讲 Spring IOC。
  学员问"Spring IOC 有什么作用"，这个 chunk 可能因语义偏差而被漏掉。
```

### 解法：LLM 生成一句定位描述，拼在 chunk 前面再嵌入[¶](#llm-chunk "Permanent link")

```
LLM 生成的上下文描述：
  "本段介绍 Spring IOC 容器降低耦合度的核心作用，位于第三章 Spring 框架基础部分。"

嵌入的实际文本：
  "本段介绍 Spring IOC 容器降低耦合度的核心作用，位于第三章 Spring 框架基础部分。

  它的主要作用是降低类之间的耦合度，让对象的创建和使用分离。"
```

嵌入向量现在同时包含了"什么内容"和"在文档哪个位置"两层信息，检索准确性显著提升。这就是 **Contextual RAG** 的核心思想（来自 Anthropic 2024 年的最佳实践报告）。

### 工程实现要点[¶](#_3 "Permanent link")

- **并发 LLM 调用**：文档有几十到几百个 chunk，串行调用太慢；用 `asyncio.gather` 并发，`asyncio.Semaphore(5)` 限制同时运行的请求数，避免触发 API 限流
- **失败降级**：单个 chunk 的上下文生成失败时，原样保留原始 chunk 文本，不影响整体流程
- **全文截断**：把完整文档文本截断到 8000 字后传给 LLM 作为参考，避免超出 context 长度
- **`--no-context` 开关**：快速调试时跳过 LLM 调用，不消耗 API 配额

由于引入了 `asyncio.gather`，`build_pipeline()` 主函数改为 `async def`，入口用 `asyncio.run()` 调用。

---

## 5.5.5 KnowledgeBaseClient：写入部分[¶](#555-knowledgebaseclient "Permanent link")

```
# backend/core/knowledge_base.py（在 5.4 基础上追加，本节只展示新增内容）
# BGEMEmbedder / DocumentChunk 已在 5.4 定义，保持不变

import hashlib
import time
from dataclasses import dataclass, field
from typing import Optional

from pymilvus import MilvusClient, AnnSearchRequest, WeightedRanker

from backend.config import get_settings
from backend.core.logger import get_logger

logger = get_logger(__name__)

COLLECTION_NAME = "knowledge_domain"


class KnowledgeBaseClient:
    """
    Milvus 知识库客户端（MilvusClient 版）。

    单 Collection 设计（knowledge_domain），按 tenant_id 字段过滤实现多租户隔离。
    本节实现写入方法，5.6 节追加检索方法。

    单例连接：_client 是类变量，整个进程只创建一次 MilvusClient 连接。
    """

    _client: Optional["MilvusClient"] = None
    _loaded: bool = False

    # HNSW 搜索时的候选集大小，精度/速度平衡点（5.6 节 _hybrid_search 使用）
    ANN_EF = 64

    def __init__(self):
        if KnowledgeBaseClient._client is None:
            settings = get_settings()
            uri = f"http://{settings.milvus_host}:{settings.milvus_port}"
            KnowledgeBaseClient._client = MilvusClient(uri=uri)
            logger.info("milvus.connected", uri=uri)

        if not KnowledgeBaseClient._loaded:
            try:
                KnowledgeBaseClient._client.load_collection(COLLECTION_NAME)
            except Exception:
                pass   # init_milvus.py 尚未运行时忽略
            KnowledgeBaseClient._loaded = True

    # ── 写入：批量 Upsert ────────────────────────────────────

    def upsert_chunks(self, chunks: list) -> int:
        """
        批量写入文档块（Upsert：primary key 存在则更新，不存在则插入）。

        MilvusClient 行格式写入：每行一个 dict，key = 字段名，字段顺序无关。
        """
        if not chunks:
            return 0

        data = [
            {
                "id":               c.id,
                "embedding":        c.embedding,
                "sparse_embedding": c.sparse_embedding,
                "content":          c.content[:4096],
                "chunk_index":      c.chunk_index,
                "document_id":      c.document_id,
                "course_id":        c.course_id,
                "tenant_id":        c.tenant_id,
                "source_name":      c.source_name,
                "chunk_type":       c.chunk_type,
                "version":          c.version,
                "updated_at":       c.updated_at,
            }
            for c in chunks
        ]

        self._client.upsert(collection_name=COLLECTION_NAME, data=data)
        logger.info("knowledge_base.chunks_upserted", count=len(chunks))
        return len(chunks)

    # ── 写入：删除指定文档的所有 chunk ──────────────────────

    def delete_document_chunks(self, document_id: str) -> None:
        """
        删除指定文档的所有 chunk（文档更新时先删后插，幂等重建）。
        对 document_id 转义，防止 filter 表达式注入。
        """
        safe_id = document_id.replace('"', '\\"')
        self._client.delete(
            collection_name=COLLECTION_NAME,
            filter=f'document_id == "{safe_id}"',
        )
        logger.info("knowledge_base.document_deleted", document_id=document_id)

    # ── 工具方法 ─────────────────────────────────────────────

    @staticmethod
    def generate_chunk_id(content: str, document_id: str, chunk_index: int) -> str:
        """生成 chunk 唯一 ID（MD5）。内容+位置不变则 ID 不变，支持幂等 upsert。"""
        raw = f"{document_id}_{chunk_index}_{content[:50]}"
        return hashlib.md5(raw.encode()).hexdigest()
```

---

## 5.5.6 build\_knowledge\_base.py 完整版[¶](#556-build_knowledge_basepy "Permanent link")

完整五步流水线，核心是 **Step 2.5 Contextual RAG**。

```
# scripts/build_knowledge_base.py（完整版）

import asyncio
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_core.documents import Document

from backend.core.knowledge_base import BGEMEmbedder, KnowledgeBaseClient, DocumentChunk, generate_chunk_id
from backend.core.llm_factory import get_llm

# ── 常量 ─────────────────────────────────────────────────────

MAX_CONTEXT_CONCURRENCY = 5    # Contextual 上下文生成的最大并发 LLM 请求数

CONTEXTUAL_CHUNK_PROMPT = """\
<document>
{document_text}
</document>

以下是需要在整个文档中定位的 chunk：
<chunk>
{chunk_content}
</chunk>

请用一句简洁的中文，描述这段内容在整个文档中的位置和作用，以便改善检索效果。
只输出这一句描述，不要加任何前缀或标签。"""


# ── Step 1：读取文档（5.2 已实现）──────────────────────────
# load_document(file_path: str) -> list[Document]
# 在此文件内定义，参见 5.2 节完整代码


# ── Step 2：智能分块（5.3 已实现）──────────────────────────
# split_documents(docs: list[Document], file_path: str) -> list[Document]
# 在此文件内定义，参见 5.3 节完整代码


# ── Step 3：BGE-M3 嵌入（5.4 已实现）───────────────────────
# embed_chunks(chunks, course_id, document_id, ...) -> list[DocumentChunk]
# 在此文件内定义，参见 5.4 节完整代码


# ── Step 2.5：Contextual RAG 上下文增强 ─────────────────────

async def generate_chunk_context(
    llm,
    document_text: str,
    chunk_content: str,
    semaphore: asyncio.Semaphore,
) -> str:
    """
    用 LLM 为单个 chunk 生成一句定位描述。

    失败时返回空字符串，调用方保留原始 chunk 文本（降级处理）。

    Args:
        llm:           DeepSeek LLM 实例（via get_llm）
        document_text: 整篇文档全文（截断至 8000 字）
        chunk_content: 当前 chunk 的原始文本
        semaphore:     并发限流（最多 MAX_CONTEXT_CONCURRENCY 个 LLM 请求同时进行）
    """
    async with semaphore:
        try:
            from langchain_core.messages import HumanMessage
            prompt = CONTEXTUAL_CHUNK_PROMPT.format(
                document_text=document_text,
                chunk_content=chunk_content,
            )
            resp = await llm.ainvoke([HumanMessage(content=prompt)])
            ctx = (
                resp.text
                if hasattr(resp, "text") and not callable(resp.text)
                else str(resp.content)
            ).strip()
            return ctx
        except Exception as e:
            print(f"   [warning] 上下文生成失败，保留原始 chunk：{e}")
            return ""


async def add_context(
    chunks: list[Document],
    docs: list[Document],
    concurrency: int = MAX_CONTEXT_CONCURRENCY,
) -> list[Document]:
    """
    Contextual RAG：并发为所有 chunk 生成上下文描述，拼接到 chunk 文本前方。

    拼接后格式：
        "<上下文描述一句话>\\n\\n<原始 chunk 文本>"

    拼接后再做嵌入（embed_chunks），向量同时编码"在哪里"和"说了什么"两层信息。

    Args:
        chunks:      split_documents() 输出的 list[Document]
        docs:        load_document() 输出的原始 list[Document]（用于构建全文参考）
        concurrency: 最大并发 LLM 请求数（默认 5，防止触发 API 限流）

    Returns:
        page_content 已被就地修改（拼接上下文）的 list[Document]
    """
    # 拼接全文供 LLM 参考（截断 8000 字，避免超出模型 context 长度）
    full_doc_text = "\n\n".join(d.page_content for d in docs)[:8000]

    llm       = get_llm("qa", temperature=0)
    semaphore = asyncio.Semaphore(concurrency)

    # 并发调用 LLM，为每个 chunk 生成上下文描述
    contexts = await asyncio.gather(*[
        generate_chunk_context(llm, full_doc_text, c.page_content, semaphore)
        for c in chunks
    ])

    enriched = 0
    for chunk, ctx in zip(chunks, contexts):
        if ctx:
            chunk.page_content = f"{ctx}\n\n{chunk.page_content}"
            enriched += 1

    print(f"  上下文增强完成：{enriched}/{len(chunks)} 个 chunk 已添加描述")
    return chunks


# ── Step 4：写入 Milvus ────────────────────────────────────────

def write_to_milvus(doc_chunks: list[DocumentChunk]) -> None:
    """
    将 embed_chunks() 产出的 DocumentChunk 列表写入 Milvus。

    先按 document_id 删除同文档旧版本 chunk，再批量 upsert，
    保证文档更新时不残留旧数据。
    """
    if not doc_chunks:
        print("  ⚠️  无 chunk 可写入，跳过")
        return

    kb          = KnowledgeBaseClient()
    document_id = doc_chunks[0].document_id

    print(f"  🗑️  删除旧版本 chunk（document_id={document_id[:8]}…）")
    kb.delete_document_chunks(document_id)

    written = kb.upsert_chunks(doc_chunks)
    print(f"  ✅ 写入完成：{written} 个 chunk → knowledge_domain")


# ── 主流水线 ─────────────────────────────────────────────────

async def build_pipeline(
    file_path:   str,
    course_id:   str,
    document_id: str,
    tenant_id:   str = "tenant_default",
    version:     str = "1.0",
    use_context: bool = True,
) -> None:
    """
    知识库建库完整流水线（五步）：

      Step 1   读取文档（PyPDFLoader / TextLoader）
      Step 2   智能分块（MarkdownHeaderTextSplitter / RecursiveCharacterTextSplitter）
      Step 2.5 Contextual RAG 上下文增强（LLM 并发，可跳过）
      Step 3   BGE-M3 嵌入（dense + sparse 双向量）
      Step 4   写入 Milvus（MilvusClient upsert）
    """
    print(f"\n{'='*55}")
    print(f" EduAgent 知识库构建")
    print(f" 文件      ：{file_path}")
    print(f" 课程      ：{course_id}")
    print(f" 文档 ID   ：{document_id}")
    print(f" 租户      ：{tenant_id}")
    print(f" Contextual RAG：{'启用' if use_context else '跳过（--no-context）'}")
    print(f"{'='*55}\n")

    # Step 1：读取
    print("📖 Step 1/4  读取文档…")
    docs = load_document(file_path)

    # Step 2：分块
    print("\n✂️  Step 2/4  智能分块…")
    chunks = split_documents(docs, file_path)

    # Step 2.5：Contextual RAG（可选）
    if use_context and chunks:
        print(f"\n🧠 Step 2.5  Contextual RAG 上下文增强"
              f"（并发={MAX_CONTEXT_CONCURRENCY}）…")
        chunks = await add_context(chunks, docs)

    # Step 3：嵌入
    print("\n🔢 Step 3/4  BGE-M3 嵌入…")
    doc_chunks = embed_chunks(
        chunks,
        course_id=course_id,
        document_id=document_id,
        tenant_id=tenant_id,
        version=version,
    )

    # Step 4：写入
    print("\n💾 Step 4/4  写入 Milvus…")
    write_to_milvus(doc_chunks)

    print(f"\n🎉 完成！共处理 {len(doc_chunks)} 个 chunk")
    print(f"   document_id = {document_id}")
    print(f"   ⚠️  更新此文档时请保留此 document_id")


# ── CLI 入口 ─────────────────────────────────────────────────
# 直接修改下方变量值，然后运行：python scripts/build_knowledge_base.py

if __name__ == "__main__":
    FILE_PATH   = "./samples/sample2.md"
    COURSE_ID   = "3e76aeed-5e01-4aa7-be8d-2055d12b9ea7"   # 替换为实际课程 UUID
    DOCUMENT_ID = None          # None = 自动生成；更新同一文档时填入上次输出的 ID
    TENANT_ID   = "tenant_default"
    VERSION     = "1.0"
    USE_CONTEXT = True          # False = 跳过 Contextual RAG（快速调试，不消耗 API 配额）

    doc_id = DOCUMENT_ID or str(uuid.uuid4())

    asyncio.run(build_pipeline(
        file_path=FILE_PATH,
        course_id=COURSE_ID,
        document_id=doc_id,
        tenant_id=TENANT_ID,
        version=VERSION,
        use_context=USE_CONTEXT,
    ))
```

**运行**：

```
# 修改 build_knowledge_base.py 里的 FILE_PATH / COURSE_ID 后直接运行
conda activate edu_agent
python scripts/build_knowledge_base.py
```

---

## ✅ 运行测试[¶](#_4 "Permanent link")

### 第一步：初始化 Collection[¶](#collection "Permanent link")

```
python scripts/init_milvus.py
```

### 第二步：导入测试文档（跳过 Contextual RAG 快速验证）[¶](#contextual-rag "Permanent link")

将 `build_knowledge_base.py` 里的参数改为 sample2.md，然后运行：

```
conda activate edu_agent
# 先把 USE_CONTEXT = False 改为跳过 LLM（快速调试），然后：
python scripts/build_knowledge_base.py
```

**预期输出**：

```
===================================================
 EduAgent 知识库构建
 文件      ：./samples/sample2.md
 课程      ：3e76aeed-...
 文档 ID   ：a1b2c3d4-...（自动生成）
 租户      ：tenant_default
 Contextual RAG：跳过（USE_CONTEXT=False）
===================================================

📖 Step 1/4  读取文档…
  [MD]  加载完成：若干字符

✂️  Step 2/4  智能分块…
  [MD]  分块完成：1 个文件 → 若干个 chunk

🔢 Step 3/4  BGE-M3 嵌入…
  嵌入进度：12/若干
  嵌入完成：若干个 DocumentChunk

💾 Step 4/4  写入 Milvus…
  🗑️  删除旧版本 chunk（document_id=a1b2c3d4…）
  ✅ 写入完成：若干个 chunk → knowledge_domain

🎉 完成！共处理 若干 个 chunk
   document_id = a1b2c3d4-...
```

### 第三步：验证写入[¶](#_5 "Permanent link")

在 `backend/core/knowledge_base.py` 末尾的 `if __name__ == "__main__":` 块中追加以下验证代码（无需新建脚本）：

```
# backend/core/knowledge_base.py（if __name__ 块中追加）

    from pymilvus import MilvusClient as _MilvusClient
    from backend.config import get_settings as _get_settings

    _s = _get_settings()
    _client = _MilvusClient(uri=f"http://{_s.milvus_host}:{_s.milvus_port}")
    rows = _client.query(
        collection_name="knowledge_domain",
        filter='tenant_id == "tenant_default"',
        output_fields=["id", "source_name", "chunk_index"],
        limit=5,
    )
    print(f"\n验证写入：查到 {len(rows)} 条（展示前5）：")
    for r in rows:
        print(f"  [{r['chunk_index']}] {r['source_name']}")
```

---

## 章节总结[¶](#_6 "Permanent link")

- **单 Collection 设计**：`knowledge_domain` + `tenant_id` 字段过滤完成多租户隔离；意图分类（5.8）在上游拦截通用问题，知识库只需存课程专属内容
- **MilvusClient**：`create_schema()` + `prepare_index_params()` + `create_collection()` 一步完成建 Collection + 建索引 + 加载；写入用行格式 `list[dict]`，字段顺序无关
- **Contextual RAG**：嵌入前用 LLM 为每个 chunk 生成一句定位描述，拼接到文本前方再嵌入，向量同时编码"在哪里"和"说了什么"；`asyncio.Semaphore(5)` 限流并发，单个失败降级保留原始 chunk；`--no-context` 参数支持快速调试
- **完整流水线**：五步（读取 → 分块 → 上下文增强 → 嵌入 → 写入），主函数 `async def`，`asyncio.run()` 入口；`document_id` 是幂等更新的键，更新文档时保持不变

**下一节 `5.6 Hybrid 召回与 WeightedRanker`** 进入在线查询：`AnnSearchRequest` 构造双路检索请求，`WeightedRanker` 加权融合，Reranker 直接输出 [0,1] 概率作为置信度。
