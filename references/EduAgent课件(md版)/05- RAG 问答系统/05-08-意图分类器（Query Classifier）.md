---
title: 5.8 意图分类器（Query Classifier） - EduAgent — 教育场景的AI多智能体辅助平台-V7.7
source: 05-08-意图分类器（Query Classifier）.html
---

# 5.8 意图分类器（Query Classifier）[¶](#58-query-classifier "Permanent link")

## 学习目标[¶](#_1 "Permanent link")

- 理解为什么 RAG 系统需要对 Query 做意图分类，以及三层分类策略的分工
- 掌握 MiniLM 本地推理的优势，理解为什么不直接用 LLM 做分类
- 实现 `QueryClassifier`：训练与推理合一，`train()` 微调保存，`classify()` 直接预测
- 理解 `GENERAL_CONFIDENCE_THRESHOLD=0.85` 偏高设定背后的业务逻辑

> 💡 **本节只写一个文件：`backend/core/query_classifier.py`。** 分类结果决定 Query 走不走 RAG 流程——通用问题直接交 LLM，专业问题进入 5.7 实现的 `retrieve()` Pipeline。

---

## 📁 本节要创建 / 修改的文件[¶](#_2 "Permanent link")

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `backend/core/query_classifier.py` | 🆕 新建 | `QueryClassifier`：训练 + 推理统一封装 |

---

## 5.8.1 为什么要做意图分类[¶](#581 "Permanent link")

不是所有问题都需要检索知识库。两类问题性质完全不同：

```
通用问题（general）：
  "什么是多态？"
  "Java 中 == 和 equals 的区别是什么？"
  "HTTP 和 HTTPS 的区别？"
  → 公开知识，LLM 自身训练数据已覆盖，直接回答更快更准

专业问题（specialized）：
  "EduAgent 项目里 Reranker 的置信度阈值是多少？"
  "第3章的 Spring 实战项目怎么配置数据源？"
  "我们用的 BGE-M3 是哪个版本？"
  → 涉及私有课程内容，LLM 没有这些数据，必须检索知识库
```

如果不做分类，所有问题都走 RAG，通用问题反而因为知识库没有相关内容而产生干扰，回答质量下降。意图分类让两类问题走不同路径，各取所长。

---

## 5.8.2 三层分类策略[¶](#582 "Permanent link")

RAG Agent 对 Query 的完整分类分三层，本节只实现第一层（Layer 1），另外两层在 5.12 节的 `classify_node` 里实现：

```
Layer 0  关键词快速通道（classify_node 实现）
  检测到明显的课程/项目信号词 → 直接走 RAG，跳过分类器
  例："EduAgent"、"第X章"、"我们项目" 等

Layer 1  本节：MiniLM 二分类（query_classifier.py）
  P(general) ≥ 0.85 → GENERAL，LLM 直接回答
  其余（含低置信度）→ SPECIALIZED，进入 retrieve() Pipeline

Layer 2  LLM 细分检索策略（classify_node 实现）
  仅在 SPECIALIZED 路径上工作，判断：
    PRECISE → 有精确关键词，用精确匹配
    VAGUE   → 语义模糊，标准 retrieve()
    BROAD   → 宽泛主题，Multi-Query 扩展召回
```

---

## 5.8.3 为什么用 MiniLM 本地模型，而不是 LLM 分类[¶](#583-minilm-llm "Permanent link")

每条 Query 进来都要做分类，是高频路径：

| 维度 | MiniLM 本地 | LLM 分类 |
| --- | --- | --- |
| 延迟 | < 10ms（进程内推理） | 1-3s（API 调用） |
| 成本 | 无（本地运行） | 每次消耗 Token |
| 可定制 | 用领域数据微调，精度更高 | Prompt 调整有限 |
| 离线 | 完全离线 | 依赖网络 |

MiniLM-L6-v2 参数量只有 22M，推理极快，适合做这种高频、轻量的二分类。

---

## 5.8.4 实现 `QueryClassifier`[¶](#584-queryclassifier "Permanent link")

### 设计思路[¶](#_3 "Permanent link")

`QueryClassifier` 把训练和推理统一在一个类里，生命周期分两个阶段：

```
阶段一（首次使用）：
  QueryClassifier()          → 加载基座 MiniLM
  .train("training_data.jsonl", output_dir="./models/classifier")
                              → 微调 + 保存到 output_dir

阶段二（日常使用）：
  QueryClassifier("./models/classifier")   → 加载微调后模型
  .classify("EduAgent 的 Reranker 怎么用") → ("specialized", 0.91)
```

训练库（`datasets`、`sklearn`、`Trainer`）仅在调用 `train()` 时才 import，推理路径完全不加载这些重型依赖。

---

```
# backend/core/query_classifier.py

import json
import os
import random
from pathlib import Path
from typing import Any, Optional

import torch

from backend.config import get_settings
from backend.core.logger import get_logger
backend_path = os.path.dirname(os.path.dirname(__file__))

logger = get_logger(__name__)

LABEL2ID = {"general": 0, "specialized": 1}
ID2LABEL  = {0: "general",  1: "specialized"}

# general 侧置信度阈值设为 0.85（偏高）：
# 专业问题被误判为通用问题的代价更高——LLM 会用自身知识回答，
# 可能与课程内容矛盾。宁可多走一次 RAG，不要漏掉课程相关问题。
GENERAL_CONFIDENCE_THRESHOLD = 0.85

class QueryClassifier:
    """
    QA Query 二分类器：general / specialized。

    训练阶段：
        qc = QueryClassifier()
        qc.train("backend/training_data.jsonl", output_dir="models/classifier")

    推理阶段：
        qc = QueryClassifier("models/classifier")
        label, conf = qc.classify("什么是 Spring IOC？")
    """

    _instance: Optional["QueryClassifier"] = None
    def __init__(self, model_path: Optional[str] = None):
        """
        Args:
            model_path:
                - 传入路径 → 加载该路径的模型（可用于加载基座或任意微调模型）
                - None（默认）→ 加载训练好的微调模型（FINETUNED_CLASSIFIER_PATH）
        """
        settings = get_settings()

        if model_path:
            # 显式传入：用于训练时加载基座，或临时切换其他模型
            model_id = model_path
            self._is_finetuned = False if model_path == os.path.join(backend_path, settings.classifier_model_path) else True
        else:
            # 默认：加载微调模型（假设已训练完成）
            model_id = os.path.join(backend_path, settings.finetuned_classifier_path)
            self._is_finetuned = True
        device = 0 if torch.cuda.is_available() else -1
        from transformers import pipeline as hf_pipeline
        self._pipeline = hf_pipeline(task="text-classification",
                                     model=model_id,
                                     device=device,
                                     top_k=None,
                                     truncation=True,
                                     max_length=128,)
        logger.info("query_classifier.loaded", model_id=model_id, finetuned=self._is_finetuned)

    @classmethod
    def get_instance(cls) -> "QueryClassifier":
        """获取单例（首次调用时懒加载）"""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    # ── 训练 ─────────────────────────────────────────────────

    def train(
        self,
        data_path: str,
        output_dir: str,
        epochs: int = 8,
        batch_size: int = 64,
        lr: float = 2e-5,
        max_length: int = 128,
        val_ratio: float = 0.1,
        test_ratio: float = 0.1,
        seed: int = 42,
    ) -> None:
        """
        微调当前加载的基座模型，训练完自动保存到 output_dir。

        Args:
            data_path:  训练数据路径（JSONL，每行 {"text": ..., "label": "general/specialized"}）
            output_dir: 微调模型保存目录（训练完可直接用此路径初始化新实例）
            epochs:     训练轮数（默认 8）
            batch_size: 训练批大小（默认 64）
            lr:         学习率（默认 2e-5）
            max_length: Token 最大长度（默认 128，Query 分类用不到长文本）
            val_ratio:  验证集比例（默认 0.1）
            test_ratio: 测试集比例（默认 0.1）
            seed:       随机种子（默认 42）
        """
        # 训练库仅在此方法内 import，推理路径不加载这些依赖
        import numpy as np
        from datasets import Dataset
        from sklearn.metrics import accuracy_score, precision_recall_fscore_support
        from transformers import (
            AutoModelForSequenceClassification,
            AutoTokenizer,
            DataCollatorWithPadding,
            EarlyStoppingCallback,
            Trainer,
            TrainingArguments,
            set_seed,
        )

        set_seed(seed)

        # ── 加载数据 ──────────────────────────────────────────
        rows = self._load_jsonl(data_path)
        train_rows, val_rows, test_rows = self._stratified_split(
            rows, val_ratio=val_ratio, test_ratio=test_ratio, seed=seed
        )
        logger.info("query_classifier.split",
                    train=len(train_rows), val=len(val_rows), test=len(test_rows))

        # ── Tokenizer + Model ─────────────────────────────────
        # 从当前 pipeline 取 model_id，保持一致
        model_id = self._pipeline.model.config._name_or_path
        tokenizer = AutoTokenizer.from_pretrained(model_id, use_fast=True)
        model = AutoModelForSequenceClassification.from_pretrained(
            model_id,
            num_labels=2,
            label2id=LABEL2ID,
            id2label=ID2LABEL,
            ignore_mismatched_sizes=True,   # 分类头从2类随机初始化
        )

        # ── 数据集 ────────────────────────────────────────────
        def to_dataset(rows_: list[dict]) -> Dataset:
            return Dataset.from_dict({
                "text":  [r["text"]              for r in rows_],
                "label": [LABEL2ID[r["label"]]   for r in rows_],
            })

        def tokenize(batch):
            return tokenizer(batch["text"], truncation=True, max_length=max_length)

        train_ds = to_dataset(train_rows).map(tokenize, batched=True, remove_columns=["text"])
        val_ds   = to_dataset(val_rows).map(tokenize,   batched=True, remove_columns=["text"])
        test_ds  = to_dataset(test_rows).map(tokenize,  batched=True, remove_columns=["text"])

        # ── 评估指标 ──────────────────────────────────────────
        def compute_metrics(eval_pred):
            logits, labels = eval_pred
            preds = np.argmax(logits, axis=-1)
            acc = accuracy_score(labels, preds)
            _, _, f1, _ = precision_recall_fscore_support(
                labels, preds, average="macro", zero_division=0
            )
            return {"accuracy": float(acc), "f1_macro": float(f1)}

        # ── TrainingArguments ─────────────────────────────────
        use_cuda = torch.cuda.is_available()
        checkpoint_dir = str(Path(output_dir) / "_checkpoints")

        train_args = TrainingArguments(
            output_dir=checkpoint_dir,
            eval_strategy="epoch",
            save_strategy="epoch",
            load_best_model_at_end=True,     # 训练结束自动加载最优 checkpoint
            metric_for_best_model="f1_macro",
            greater_is_better=True,
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size * 2,
            learning_rate=lr,
            warmup_ratio=0.1,
            weight_decay=0.01,
            save_total_limit=1,
            logging_steps=20,
            fp16=use_cuda,
            report_to="none",
            seed=seed,
        )

        trainer = Trainer(
            model=model,
            args=train_args,
            train_dataset=train_ds,
            eval_dataset=val_ds,
            data_collator=DataCollatorWithPadding(tokenizer),
            compute_metrics=compute_metrics,
            callbacks=[EarlyStoppingCallback(early_stopping_patience=2)],
        )

        # ── 训练 + 测试集评估 ──────────────────────────────────
        trainer.train()
        test_metrics = trainer.evaluate(test_ds)
        logger.info("query_classifier.test_metrics", **{
            k: round(v, 4) for k, v in test_metrics.items() if k.startswith("eval_")
        })

        # ── 保存 ──────────────────────────────────────────────
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        trainer.save_model(output_dir)
        tokenizer.save_pretrained(output_dir)
        logger.info("query_classifier.saved", output_dir=output_dir)
        print(f"\n✅ 微调完成，模型保存到：{output_dir}")
        print(f"   下次使用：QueryClassifier('{output_dir}')")

    # ── 推理 ─────────────────────────────────────────────────

    def classify(self, text: str) -> tuple[str, float]:
        """
        对 query 做 general / specialized 二分类。

        Returns:
            (label, confidence)
            label:      "general" 或 "specialized"
            confidence: 对应标签的置信度 [0, 1]

        分类规则：
            P(general) >= 0.85 → ("general",      P(general))
            其余               → ("specialized",  1 - P(general))

        兜底：标签名不匹配时保守返回 ("specialized", 0.5)。
        """
        raw_outputs: list[dict] = self._pipeline(text)[0]

        # 查找 general 标签的分数（兼容大小写和 LABEL_0 格式）
        general_score: Optional[float] = None
        for item in raw_outputs:
            lbl = item["label"].lower()
            if lbl in ("general", "label_0"):
                general_score = item["score"]
                break

        if general_score is None:
            logger.warning("query_classifier.unexpected_labels",
                           labels=[x["label"] for x in raw_outputs])
            return "specialized", 0.5

        if general_score >= GENERAL_CONFIDENCE_THRESHOLD:
            label, confidence = "general", general_score
        else:
            label, confidence = "specialized", 1.0 - general_score

        logger.info("query_classifier.result",
                    text_preview=text[:50],
                    label=label,
                    confidence=round(confidence, 4))
        return label, confidence

    # ── 私有工具方法 ─────────────────────────────────────────

    @staticmethod
    def _load_jsonl(path: str) -> list[dict]:
        rows: list[dict] = []
        with open(path, "r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                text  = (obj.get("text") or "").strip()
                label = obj.get("label")
                if not text:
                    raise ValueError(f"第 {line_no} 行 text 为空")
                if label not in LABEL2ID:
                    raise ValueError(f"第 {line_no} 行 label 非法: {label!r}")
                rows.append({"text": text, "label": label})
        if not rows:
            raise ValueError(f"训练数据为空：{path}")
        return rows

    @staticmethod
    def _stratified_split(
            rows: list[dict],  # 原始数据列表，每个元素是 {"text": ..., "label": "general"/"specialized"}
            val_ratio: float,  # 验证集比例（如 0.1）
            test_ratio: float,  # 测试集比例（如 0.1）
            seed: int,  # 随机种子，保证可复现
    ) -> tuple[list[dict], list[dict], list[dict]]:  # 返回 (训练集, 验证集, 测试集)
        """按标签做分层切分，保证训练/验证/测试集的类别比例一致。"""
        # 设置随机数种子，使得每次运行切分结果相同（便于复现实验）
        random.seed(seed)
        # 创建一个空字典，用于按标签（label）分组存放数据
        # key 为标签名（如 "general"），value 为该标签对应的所有数据列表
        buckets: dict[str, list[dict]] = {}
        # 遍历每一条数据，将其放入对应标签的桶中
        for row in rows:
            # setdefault：如果桶中已有该标签，则返回已有的列表；否则新建一个空列表并返回
            # 然后 .append(row) 把当前数据追加到该列表中
            buckets.setdefault(row["label"], []).append(row)
        # 调试打印
        # print(f'buckets-->{len(buckets)}')
        # print(f'buckets-->{buckets}')
        # 初始化三个列表，分别存放训练集、验证集、测试集的数据
        train_rows, val_rows, test_rows = [], [], []
        # 遍历每个标签组（每个桶），对每个类别单独进行切分，保证各类别在三个集合中比例一致
        for label, group in buckets.items():
            # 随机打乱当前组内的数据顺序，防止原始顺序带来的偏差
            random.shuffle(group)
            # 获取当前组的总样本数
            n = len(group)
            # 计算测试集应取的数量：至少取 1 条（max(1, ...) 防止小样本时取到 0）
            n_test = max(1, int(n * test_ratio))
            # 计算验证集应取的数量：至少取 1 条
            n_val = max(1, int(n * val_ratio))
            # 从打乱后的组中取前 n_test 条作为测试集
            test_rows.extend(group[:n_test])
            # 接着取接下来的 n_val 条作为验证集
            val_rows.extend(group[n_test:n_test + n_val])
            # 剩余的全部作为训练集
            train_rows.extend(group[n_test + n_val:])
        # 最后将训练集整体再打乱一次，避免训练时类别或样本顺序过于集中
        random.shuffle(train_rows)

        # 返回三个集合
        return train_rows, val_rows, test_rows


# ── 模块级单例（供 nodes.py import 调用）───────────────────────

_classifier: Optional[QueryClassifier] = None


# ── 模块级单例（供 nodes.py import 调用）───────────────────────

def get_query_classifier() -> QueryClassifier:
    """获取 QueryClassifier 单例"""
    global _classifier
    if _classifier is None:
        _classifier = QueryClassifier.get_instance()
    return _classifier
```

---

## 5.8.5 训练数据格式[¶](#585 "Permanent link")

`backend/training_data.jsonl`，每行一条：

```
{"text": "什么是面向对象编程？", "label": "general"}
{"text": "Java 中 final 关键字有什么作用？", "label": "general"}
{"text": "EduAgent 项目的 BGE-M3 用的是哪个版本？", "label": "specialized"}
{"text": "第3章 Spring 实战项目的数据源怎么配置？", "label": "specialized"}
```

当前数据集：**2200 条**（1000 general + 1200 specialized，含 RAG 项目、Agent 项目、电商项目等专业主题）。

> **两个标签含义**
> - `general`：公开可查的 IT 概念、原理、语法，LLM 直接回答
> - `specialized`：涉及具体课程/实战项目内容，必须检索知识库

---

## ✅ 测试[¶](#_4 "Permanent link")

在 `backend/core/query_classifier.py` 末尾追加 `if __name__ == "__main__":` 块，步骤一微调、步骤二推理在同一文件中完成：

```
# backend/core/query_classifier.py（末尾追加）

if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(__file__).split("/backend/")[0])
    from dotenv import load_dotenv
    load_dotenv(".env.local")

    # ── 步骤一：微调模型（首次运行，后续跳过）──────────────────
    # 无参初始化 → 加载基座 MiniLM（settings.classifier_model_path）
    qc_base = QueryClassifier(
        model_path=os.path.join(backend_path, get_settings().classifier_model_path)
    )
    qc_base.train(
        data_path="backend/training_data.jsonl",
        output_dir=os.path.join(backend_path, get_settings().finetuned_classifier_path),
        epochs=8,
        batch_size=64,
    )
    # 输出：✅ 微调完成，模型保存到：models/classifier/...

    # ── 步骤二：加载微调模型，测试推理 ─────────────────────────
    qc = QueryClassifier()   # 无参 → 加载微调后模型

    test_cases = [
        # 通用问题：LLM 自身知识已覆盖，预期 general
        ("什么是面向对象编程？",                          "general"),
        ("Python 中 list 和 tuple 有什么区别？",          "general"),
        # 专业问题：涉及本课程专属内容，预期 specialized
        ("商品聚合大模型中双塔召回怎么实现？",              "specialized"),
        ("LlamaFactory 怎么做 Qwen VL 微调？",           "specialized"),
        ("Hard Negative Sampling 在大模型微调中的作用是什么？", "specialized"),
    ]

    print(f"\n{'Query':<44} {'预期':<12} {'预测':<12} {'置信度'}")
    print("-" * 78)
    for text, expected in test_cases:
        label, conf = qc.classify(text)
        mark = "✓" if label == expected else "✗"
        print(f"{text:<44} {expected:<12} {label:<12} {conf:.4f}  {mark}")
```

**预期输出**（微调模型 accuracy ≥ 90%）：

```
Query                                        预期         预测         置信度
------------------------------------------------------------------------------
什么是面向对象编程？                            general      general      0.9312  ✓
Python 中 list 和 tuple 有什么区别？           general      general      0.9187  ✓
商品聚合大模型中双塔召回怎么实现？               specialized  specialized  0.9421  ✓
LlamaFactory 怎么做 Qwen VL 微调？            specialized  specialized  0.9055  ✓
Hard Negative Sampling 在大模型微调中的作用是什么？ specialized  specialized  0.8876  ✓
```

---

## 章节总结[¶](#_5 "Permanent link")

- **意图分类的价值**：通用问题走 LLM 直答，专业问题走 RAG，两条路径互不干扰
- **三层策略**：Layer 0 关键词快速通道（nodes.py）→ Layer 1 MiniLM 二分类（本节）→ Layer 2 LLM 细分检索策略（nodes.py）
- **训练与推理统一**：`QueryClassifier()` 无参加载基座，`.train()` 微调保存；`QueryClassifier(path)` 加载微调模型，`.classify()` 直接推理
- **延迟 import**：训练库（`Trainer`、`datasets`、`sklearn`）仅在 `train()` 内 import，推理路径不加载，生产部署无额外开销
- **阈值 0.85**：宁可多走一次 RAG，不能漏掉课程相关问题，保守偏向 specialized

**下一节 `5.9 记忆管理（Memory）`** 实现 `memory.py`：基于 LangGraph `MemorySaver` 管理对话历史，支持多轮上下文感知问答。
