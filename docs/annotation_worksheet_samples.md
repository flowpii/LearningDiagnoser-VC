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

## gold_02 · 召回率 与 准确率（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 召回率 | discriminative | 准确率 | 准确率 | — | — |
| sm2 | output_concept | 准确率 | discriminative | 召回率 | 召回率 | — | — |
| sm3 | relation | 召回率 与 准确率 的权衡关系 | associative | — | — | negative | 判定阈值、过滤条件严格度、topK 大小 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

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

## gold_04 · Reranker 在检索链路中的作用（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 召回阶段 | discriminative | 精排阶段 | 精排阶段 | — | — |
| sm2 | output_concept | 最终排序结果 | discriminative | 召回候选列表 | 召回候选列表 | — | — |
| sm3 | relation | Reranker 对检索链路的精排作用 | associative | — | — | nonlinear | 候选集规模、交叉编码交互计算、延迟预算、TopK 截断 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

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

## sample_01 · Top-k 检索（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 相似度打分 | discriminative | 随机打分、按文档ID排序 | 随机打分、按文档ID排序 | — | — |
| sm2 | input_concept | 候选集排序 | discriminative | 未排序的候选集合 | 未排序的候选集合 | — | — |
| sm3 | output_concept | Top-k 截断 | discriminative | 分数阈值过滤、全量返回 | 分数阈值过滤、全量返回 | — | — |

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_02 · 精确率（Precision）（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 精确率 | discriminative | 召回率、准确率 | 召回率、准确率 | — | — |
| sm2 | output_concept | 精确率与召回率的区分 | discriminative | F1 分数 | F1 分数 | — | — |

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_03 · 知识蒸馏（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 教师模型 | discriminative | 学生模型 | 学生模型 | — | — |
| sm2 | input_concept | 学生模型 | discriminative | 教师模型 | 教师模型 | — | — |
| sm3 | input_concept | 软标签 | discriminative | 硬标签 | 硬标签 | — | — |
| sm4 | output_concept | 蒸馏损失 | discriminative | 普通交叉熵损失 | 普通交叉熵损失 | — | — |

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_04 · 过拟合 与 欠拟合（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 过拟合 | discriminative | 欠拟合 | 欠拟合 | — | — |
| sm2 | output_concept | 欠拟合 | discriminative | 过拟合 | 过拟合 | — | — |
| sm3 | relation | 模型复杂度 → 过拟合/欠拟合 | associative | — | — | nonlinear | 模型复杂度、训练数据量、正则化强度 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_05 · embedding 向量召回 与 关键词倒排召回 的区别（concept_only）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | embedding 向量召回 | discriminative | 关键词倒排召回 | 关键词倒排召回 | — | — |
| sm2 | input_concept | 关键词倒排召回 | discriminative | embedding 向量召回 | embedding 向量召回 | — | — |
| sm3 | output_concept | 两类召回方式的适用边界 | discriminative | 两类召回无差别混用 | 两类召回无差别混用 | — | — |

### 打分（D3 记 n/a）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_06 · 注意力机制 与 全连接层（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 注意力机制 | discriminative | 全连接层、固定池化 | 全连接层、固定池化 | — | — |
| sm2 | output_concept | 全连接层 | discriminative | 注意力机制、卷积层 | 注意力机制、卷积层 | — | — |
| sm3 | relation | 注意力机制与全连接层的组合关系 | associative | — | — | nonlinear | 注意力输出维度、全连接层隐藏单元数、激活函数、残差连接 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_07 · 学习率过大 导致 训练不收敛（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 学习率过大 | discriminative | 学习率过小、学习率适中 | 学习率过小、学习率适中 | — | — |
| sm2 | output_concept | 训练不收敛 | discriminative | 训练收敛、损失平稳下降 | 训练收敛、损失平稳下降 | — | — |
| sm3 | relation | 学习率过大 → 训练不收敛 | associative | — | — | nonlinear | 参数更新步长、损失曲面曲率、梯度大小 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_08 · 数据泄露 导致 离线评估指标虚高（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 数据泄露 | discriminative | 正常特征工程、时序合法的特征构造 | 正常特征工程、时序合法的特征构造 | — | — |
| sm2 | output_concept | 离线评估指标虚高 | discriminative | 指标真实反映泛化能力、离线与线上表现一致 | 指标真实反映泛化能力、离线与线上表现一致 | — | — |
| sm3 | relation | 数据泄露 → 离线评估指标虚高 | associative | — | — | positive | 泄露特征与标签的相关强度、验证集切分方式、特征构造时点 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_09 · 参数化查询 防止 SQL 注入（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 参数化查询 | discriminative | 字符串拼接 SQL | 字符串拼接 SQL | — | — |
| sm2 | output_concept | SQL 注入被阻断 | discriminative | SQL 注入成功 | SQL 注入成功 | — | — |
| sm3 | relation | 参数化查询 → 阻断 SQL 注入 | associative | — | — | positive | 占位符覆盖度、参数绑定方式、动态拼接残留 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：

## sample_10 · 缓存击穿 导致 数据库瞬时压力激增（relation_with_context）

| 子模型 | role | 名称 | 类型 | 负概念 | contrast_set | relation_type | mediators |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| sm1 | input_concept | 缓存击穿 | discriminative | 缓存雪崩、缓存穿透 | 缓存雪崩、缓存穿透 | — | — |
| sm2 | output_concept | 数据库瞬时压力激增 | discriminative | 数据库平稳负载 | 数据库平稳负载 | — | — |
| sm3 | relation | 缓存击穿 → 数据库瞬时压力激增 | associative | — | — | positive | 热点 key 并发量、缓存失效时长、数据库承载能力 |

依赖：sm1 → sm3（required）；sm2 → sm3（required）

### 打分（D3 1–5）

- D1 模型拆全：____　D2 概念边界：____　D3 关系正确性：____　D4 可教学性：____
- 评语（可选）：
