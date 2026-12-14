# 第二标注者工作单

打分口径见主文档「评分维度与量表」：D1 模型拆全 / D2 概念边界 / D3 关系正确性 / D4 可教学性，各 1–5 分。
打分前不要看 labels_a 的分数；rejected 样本不参与标注。

## gold_01 · Hybrid 召回 与 单路向量召回（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | Hybrid 召回 | discriminative | 单路向量召回 | 单路向量召回 | — | — |
| sm2 | output_concept | 单路向量召回 | discriminative | Hybrid 召回 | Hybrid 召回 | — | — |

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_02 · 召回率 与 准确率（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 召回率 | discriminative | 准确率 | 准确率 | — | — |
| sm2 | output_concept | 准确率 | discriminative | 召回率 | 召回率 | — | — |
| sm3 | relation | 召回率 与 准确率 的权衡关系 | associative | — | — | negative | 判定阈值、过滤条件严格度、topK 大小 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_03 · 召回策略 与 召回率 的关系（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 召回策略 | discriminative | 排序策略 | 排序策略 | — | — |
| sm2 | output_concept | 召回率 | discriminative | 准确率 | 准确率 | — | — |
| sm3 | relation | 召回策略 → 召回率 | associative | — | — | nonlinear | topK、过滤条件严格度、查询改写质量 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_04 · Reranker 在检索链路中的作用（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 召回阶段 | discriminative | 精排阶段 | 精排阶段 | — | — |
| sm2 | output_concept | 最终排序结果 | discriminative | 召回候选列表 | 召回候选列表 | — | — |
| sm3 | relation | Reranker 对检索链路的精排作用 | associative | — | — | nonlinear | 候选集规模、交叉编码交互计算、延迟预算、TopK 截断 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_06 · 偶数（能被 2 整除的整数）（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 整数 | discriminative | 小数、分数 | 小数、分数 | — | — |
| sm2 | input_concept | 被 2 整除 | discriminative | 被 2 除余 1、被 2 除余 3 | 被 2 除余 1、被 2 除余 3 | — | — |
| sm3 | output_concept | 偶数 | discriminative | 奇数、非整数 | 奇数、非整数 | — | — |

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_07 · 头孢配酒有毒（表述转换为「行为→后果」的推测关系）（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 服用头孢类抗生素 | discriminative | 服用维生素C、服用普通感冒药 | 服用维生素C、服用普通感冒药 | — | — |
| sm2 | output_concept | 双硫仑样中毒反应 | discriminative | 普通醉酒、皮肤过敏 | 普通醉酒、皮肤过敏 | — | — |
| sm3 | relation | 头孢 + 酒精 → 中毒反应 | associative | — | — | positive | 乙醛脱氢酶抑制、乙醛蓄积、饮酒量、服药与饮酒间隔 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_09 · 学习率对训练的影响（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 学习率 | discriminative | 正则化系数、动量系数 | 正则化系数、动量系数 | — | — |
| sm2 | output_concept | 训练效果 | discriminative | 模型容量 | 模型容量 | — | — |
| sm3 | relation | 学习率 → 训练效果 | associative | — | — | nonlinear | 损失曲面曲率、batch size、迭代步数、学习率调度策略 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## gold_10 · 为新业务场景设计 Agent 路由策略（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | Agent 路由策略 | discriminative | 单 Agent 固定流程、事后重试兜底 | 单 Agent 固定流程、事后重试兜底 | — | — |
| sm2 | output_concept | 新业务场景适配度 | discriminative | 旧场景历史准确率 | 旧场景历史准确率 | — | — |
| sm3 | relation | 路由策略设计 → 新场景适配度 | associative | — | — | nonlinear | 路由特征维度、路由规则复杂度、冷启动样本量、兜底策略覆盖度 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：
