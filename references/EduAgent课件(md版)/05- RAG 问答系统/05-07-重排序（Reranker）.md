---
title: 5.7 重排序（Reranker） - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-07-重排序（Reranker）.html
---

# 5.7 重排序（Reranker）[¶](#57-reranker "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解 Hybrid 召回分数与问题回答质量的差距，明确精排的必要性
- 掌握 CrossEncoder 的推理方式，理解为什么精排只对 Top-K 候选做
- 实现 `BGEReranker` 单例精排服务，理解 CrossEncoder 直接输出 [0,1] 置信度
- 实现模块级 `retrieve()` Pipeline 函数：Hybrid 召回 → 精排 → 置信度，一步到位

> 💡 **本节只写一个文件：`reranker.py`。** `knowledge_base.py` 在 5.6 已完成，`retrieve()` Pipeline 直接放在 `reranker.py` 里，比分散在两个文件更直观。精排后 `retrieve_node` 拿到 Top-3 文档 + 置信度，置信度决定下一步走高置信度生成还是 Web 兜底。

---

## 📁 本节要创建 / 修改的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/core/reranker.py` | 🆕 新建 | `RankedDocument` + `BGEReranker` + `retrieve()` Pipeline |
|  |  |  |

---

## 5.7.1 召回分数不等于回答质量[¶](#571 "Permanent link")

5.6 的 `_hybrid_search()` 返回 10 条候选，分数来自 WeightedRanker 对 Dense 余弦相似度和 Sparse 内积的加权融合。这个分数衡量的是"向量空间距离"，并不等于"这篇文档能回答这个问题"。

```
Query：NullPointerException 怎么处理

Hybrid 召回 Top-4（score 是向量距离加权分）：
  #1 score=0.91  Java 空指针异常详解 + 解决方案   ← 最相关
  #2 score=0.88  NPE 常见场景与排查步骤           ← 次相关
  #3 score=0.87  Java 异常体系总览                ← 与解决方法关系不大
  #4 score=0.86  Spring IOC 容器详解              ← 与 Query 无关
```

位置 #3 和 #4 的向量距离与 #2 相差不到 0.02，但对"怎么处理"这个问题几乎没有帮助。

**Reranker 的职责**：对 Query 和每篇候选文档做\*\*交叉注意力计算\*\*，输出一个直接反映"这篇文档能回答这个问题"的相关性概率，重新排序后取 Top-3 送 LLM。

---

## 5.7.2 CrossEncoder 精排原理[¶](#572-crossencoder "Permanent link")

BGE-Reranker 是一个 CrossEncoder 模型，与 Bi-Encoder（BGE-M3）的核心区别：

|  | Bi-Encoder（BGE-M3） | CrossEncoder（BGE-Reranker） |
| --- | --- | --- |
| 输入方式 | Query 和 Document \*\*分别\*\*编码 | Query + Document \*\*拼接\*\*后一起编码 |
| 计算方式 | 向量内积 / 余弦相似度 | Transformer 全序列交叉注意力 |
| 速度 | 快，Document 向量可离线预计算 | 慢，每次推理都要 Query+Document 完整过模型 |
| 精度 | 较好，适合大规模粗排 | 更高，充分建模 Query 与 Document 的语义关系 |
| 输出 | 向量相似度分数（需后处理） | sigmoid 激活后的概率 [0, 1]，直接可用 |

CrossEncoder 最后一层接 sigmoid 激活，`predict()` 直接输出 [0, 1] 的概率值，含义是"这篇文档能回答这个问题"的概率，不需要额外归一化，可以直接与阈值（0.75）比较。

这也是为什么精排只对 Hybrid 召回的 Top-10 候选做：CrossEncoder 太慢，每次推理要完整跑一遍模型，只能用在候选数量少的阶段。

---

## 5.7.3 实现 `BGEReranker`[¶](#573-bgereranker "Permanent link")

```
# backend/core/reranker.py

import os
from dataclasses import dataclass
from typing import Optional

import torch
from sentence_transformers import CrossEncoder

from backend.config import get_settings
from backend.core.logger import get_logger

logger = get_logger(__name__)
backend_path = os.path.dirname(os.path.dirname(__file__))
RERANK_MAX_INPUT_CHARS = 1200   # 截断过长文档，防止超出 CrossEncoder max_length=512


@dataclass
class RankedDocument:
    """精排后的单个文档结果"""
    content:        str    # 文档文本
    score:          float  # BGE-Reranker 输出的相关性概率 [0, 1]
    original_index: int    # 在原始召回列表中的位置（0 起）
    metadata:       dict   # 来源元数据（source_name / chunk_type / course_id 等）


class BGEReranker:
    """
    BGE-Reranker-v2-m3 精排服务（单例）。

    对 Hybrid 召回的候选文档做 CrossEncoder 精排，
    直接返回 [0, 1] 置信度，无需额外归一化。

    用法：
        reranker = BGEReranker.get_instance()
        docs, confidence = reranker.rerank_with_confidence(
            query="什么是 Spring IOC？",
            documents=candidates,
            top_k=3,
        )
    """

    _instance: Optional["BGEReranker"] = None

    def __init__(self):
        os.environ["ACCELERATE_USE_META_DEVICE"] = "0"
        settings = get_settings()
        model_path = os.path.join(backend_path, settings.reranker_model_path)

        use_local = (
            os.path.exists(model_path)
            and os.path.isdir(model_path)
            and any(f.endswith((".bin", ".safetensors", ".json")) for f in os.listdir(model_path))
        )
        model_id = model_path if use_local else "BAAI/bge-reranker-v2-m3"
        device = "cuda" if torch.cuda.is_available() else "cpu"

        logger.info("reranker.loading", model_id=model_id, device=device)
        self._model = CrossEncoder(model_id, device=device, max_length=512)
        logger.info("reranker.loaded", model_id=model_id)

    @classmethod
    def get_instance(cls) -> "BGEReranker":
        """获取单例，首次调用时加载模型"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def rerank_with_confidence(
        self,
        query: str,
        documents: list[dict],
        top_k: int = 3,
    ) -> tuple[list[RankedDocument], float]:
        """
        精排并返回置信度。

        Args:
            query:     用户 Query
            documents: 候选文档列表，每项含 "content" 字段
            top_k:     返回文档数量

        Returns:
            (ranked_docs, confidence)
            ranked_docs:  按相关性降序排列的 RankedDocument，长度 <= top_k
            confidence:   Top-1 文档的 BGE 相关性概率 [0, 1]，
                          ≥ 0.75 → 高置信度，直接走 LLM 生成；
                          < 0.75 → 低置信度，触发 Web 兜底
        """
        if not documents:
            return [], 0.0

        # CrossEncoder 输入：(query, document) 对，截断过长文档
        pairs = [
            (query, (doc.get("content") or "")[:RERANK_MAX_INPUT_CHARS])
            for doc in documents
        ]

        # CrossEncoder 默认 sigmoid 激活，predict() 直接输出 [0, 1] 概率
        scores: list[float] = self._model.predict(pairs).tolist()

        ranked = sorted(
            [
                RankedDocument(
                    content=documents[i].get("content", ""),
                    score=scores[i],
                    original_index=i,
                    metadata=documents[i].get("metadata", {}),
                )
                for i in range(len(documents))
            ],
            key=lambda x: x.score,
            reverse=True,
        )

        top_results = ranked[:top_k]
        confidence = top_results[0].score if top_results else 0.0

        logger.info(
            "reranker.done",
            candidates=len(documents),
            top_k=top_k,
            confidence=round(confidence, 4),
        )

        return top_results, confidence
```

---

## 5.7.4 实现 `retrieve()` Pipeline[¶](#574-retrieve-pipeline "Permanent link")

`retrieve()` 是一个\*\*模块级函数\*\*，放在 `reranker.py` 末尾，把 Hybrid 召回和精排串成一个完整的检索 Pipeline：

```
# backend/core/reranker.py（续，追加到文件末尾）

def retrieve(
    query: str,
    tenant_id: str,
    course_id: Optional[str] = None,
    recall_top_k: int = 10,
    rerank_top_k: int = 3,
) -> tuple[list[RankedDocument], float]:
    """
    Hybrid 召回 → BGE 精排一体化 Pipeline。

    调用方只需传 Query 文本和租户/课程参数，向量化在内部完成。

    Args:
        query:        用户 Query 文本
        tenant_id:    租户 ID（Milvus 过滤条件）
        course_id:    课程 ID（可选，进一步缩小检索范围）
        recall_top_k: Hybrid 召回数量（默认 10，送给精排）
        rerank_top_k: 精排后返回数量（默认 3，送给 LLM）

    Returns:
        (ranked_docs, confidence)
        ranked_docs:  精排后 Top-rerank_top_k 文档
        confidence:   Top-1 文档的 BGE 置信度 [0, 1]
    """
    from backend.core.knowledge_base import BGEMEmbedder, KnowledgeBaseClient  # 延迟导入，避免循环依赖

    # ── 第一步：向量化（在 Pipeline 内部完成，调用方无需感知）──────
    embedder = BGEMEmbedder.get_instance()
    dense_vec, sparse_vec = embedder.encode_query(query)

    # ── 第二步：Hybrid 召回 ─────────────────────────────────────────
    kb = KnowledgeBaseClient()
    filters = kb._build_filter(tenant_id, course_id)
    candidates = kb._hybrid_search(
        query_embedding=dense_vec,
        query_sparse=sparse_vec,
        top_k=recall_top_k,
        filters=filters,
    )

    if not candidates:
        logger.info("retrieve.empty", query_preview=query[:50])
        return [], 0.0

    # ── 第三步：精排 ────────────────────────────────────────────────
    reranker = BGEReranker.get_instance()
    return reranker.rerank_with_confidence(query, candidates, top_k=rerank_top_k)
```

---

## 5.7.6 数据流[¶](#576 "Permanent link")

```
retrieve_node（LangGraph 节点，5.13 实现）
  │
  └─ retrieve(query, tenant_id, course_id)   ← reranker.py 模块级函数
         │
         ├─ ① BGEMEmbedder.encode_query(query)
         │       └─ dense_vec（1024维）, sparse_vec（{token: weight}）
         │
         ├─ ② KnowledgeBaseClient._hybrid_search(dense_vec, sparse_vec, top_k=10)
         │       └─ Milvus hybrid_search → WeightedRanker(0.7, 0.3)
         │               └─ 10 条候选 list[dict]
         │
         └─ ③ BGEReranker.rerank_with_confidence(query, candidates, top_k=3)
                 │
                 ├─ CrossEncoder.predict(pairs)   ← 默认 sigmoid，直接 [0, 1]
                 ├─ sorted(desc) → Top-3 RankedDocument
                 └─ confidence = top_results[0].score ∈ [0, 1]
                          │
                          ├─ ≥ 0.75 → 高置信度，直接走 LLM 生成
                          └─ < 0.75 → 低置信度，触发 Web 兜底
```

---

## ✅ 测试[¶](#_3 "Permanent link")

在 `backend/core/reranker.py` 末尾追加 `if __name__ == "__main__":` 块，直接运行文件即可测试：

```
# backend/core/reranker.py（末尾追加）

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(__file__).split("/backend/")[0])
    from dotenv import load_dotenv
    load_dotenv(".env.local")

    # ── 测试一：BGEReranker 精排（静态候选，不依赖 Milvus）──────────────
    query = "商品聚合大模型中 Hard Negative Sampling 怎么实现？"
    candidates = [
        {
            "content": "Hard Negative Sampling 是一种负样本挖掘策略，选取与正样本相似但标签不同的样本作为难负例，强迫模型学习细粒度区分能力。在商品召回场景中，通常从 Top-K 召回结果中排除正样本后取前几条作为难负例。",
            "metadata": {"source_name": "sample2 > Hard Negative Sampling"},
        },
        {
            "content": "双塔召回模型（Bi-Encoder）将用户和商品分别编码为向量，通过内积计算相关性。模型训练阶段使用 In-Batch Negative 策略，将同批次的其他商品作为随机负样本。",
            "metadata": {"source_name": "sample2 > 双塔召回"},
        },
        {
            "content": "Qwen VL 是阿里巴巴开源的视觉语言大模型，支持图文混合输入。微调时需要准备图文对数据，使用 LlamaFactory 或 MS-SWIFT 框架进行 LoRA 微调。",
            "metadata": {"source_name": "sample2 > Qwen VL 微调"},
        },
        {
            "content": "PEFT（Parameter-Efficient Fine-Tuning）是一类只更新少量参数的微调方法，LoRA 是其中最常用的变体，通过低秩矩阵分解减少可训练参数数量。",
            "metadata": {"source_name": "sample2 > PEFT/LoRA"},
        },
    ]

    reranker = BGEReranker.get_instance()
    ranked_docs, confidence = reranker.rerank_with_confidence(
        query=query,
        documents=candidates,
        top_k=3,
    )

    print(f"置信度：{confidence:.4f}（{'高置信度' if confidence >= 0.75 else '低置信度'}）\n")
    for i, doc in enumerate(ranked_docs):
        print(f"[{i+1}] score={doc.score:.4f}  来源：{doc.metadata.get('source_name', '')}")
        print(f"     {doc.content[:80]}\n")

    # ── 测试二：完整 retrieve() Pipeline（需要 Milvus 已有知识库数据）──
    print("\n--- retrieve() Pipeline 测试 ---")
    ranked_docs2, confidence2 = retrieve(
        query="LlamaFactory 怎么做 Qwen VL 微调？",
        tenant_id="tenant_default",
        course_id=None,   # 不限课程
    )
    print(f"置信度：{confidence2:.4f}（{'高置信度' if confidence2 >= 0.75 else '低置信度'}）\n")
    for i, doc in enumerate(ranked_docs2):
        print(f"[{i+1}] score={doc.score:.4f}  来源：{doc.metadata.get('source_name', '')}")
        print(f"     {doc.content[:80]}\n")
```

**测试一预期输出**（静态候选，不依赖 Milvus，可直接运行）：

```
置信度：0.9XXX（高置信度）

[1] score=0.9XXX  来源：sample2 > Hard Negative Sampling
     Hard Negative Sampling 是一种负样本挖掘策略……

[2] score=0.8XXX  来源：sample2 > 双塔召回
     双塔召回模型……

[3] score=0.2XXX  来源：sample2 > Qwen VL 微调
     Qwen VL 是阿里巴巴开源的视觉语言大模型……
```

Qwen VL 和 PEFT/LoRA 内容与 Hard Negative 无关，精排后被淘汰或排末位。

\*\*测试二\*\*需要先运行 `python scripts/build_knowledge_base.py --file samples/sample2.md --course_id <uuid>` 导入知识库数据。

---

## 章节总结[¶](#_4 "Permanent link")

- **精排的必要性**：Hybrid 召回的 WeightedRanker 分数是向量距离信号，不等于回答质量；CrossEncoder 对 Query+Document 做全序列交叉注意力，精度更高
- **CrossEncoder 直接 [0, 1]**：`predict()` 默认 sigmoid 激活，输出即为概率，直接与 0.75 阈值比较，无需额外归一化
- **`rerank_with_confidence()`**：精排 + 取 Top-1 置信度，是 `retrieve()` Pipeline 的最后一步
- **`retrieve()` 放在 `reranker.py`**：模块级函数，把 `_hybrid_search()` + `BGEReranker` 串成完整 Pipeline，`retrieve_node` 直接调用，调用方无需关心两步细节

**下一节 `5.8 意图分类器（Query Classifier）`** 实现 `query_classifier.py`：MiniLM 本地模型判断 Query 是通用问题还是专业问题，决定是否进入 RAG 流程。
