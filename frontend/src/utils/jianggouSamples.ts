// 《学习观》第 34 章 表 34-2 偶数示例（渐构段落写法）
// 同一份示例同时用于聊天流（Ev en 示例按钮 / SSE 消息内容）与材料浏览（渐构段落组件）

export const EVEN_SAMPLE_TEXT = `#d 偶数定义
偶数是能被2整除的整数

#e 4是偶数
4是整数，因为4能被2整除；4是偶数，因为4能被2整除

#c 作用 偶数作用
用于判断数量是否可以平均分成两份

#t 男女
奇偶的划分就好比男女的划分

#v 7是
7是偶数吗？`

// 与上面同一份偶数示例对应的 MaterialSet 形态（材料页按子模型分组浏览用）
export const EVEN_SAMPLE_MATERIALS = [
  {
    material_id: 'even_upper_1',
    submodel_id: 'even_sm1',
    type: 'upper',
    title: '偶数定义',
    content: '偶数是能被2整除的整数',
  },
  {
    material_id: 'even_lower_1',
    submodel_id: 'even_sm1',
    type: 'lower',
    title: '4是偶数',
    content: '4是整数，因为4能被2整除；4是偶数，因为4能被2整除',
  },
  {
    material_id: 'even_relation_1',
    submodel_id: 'even_sm1',
    type: 'contrast',
    title: '男女',
    content: '奇偶的划分就好比男女的划分',
  },
  {
    material_id: 'even_custom_1',
    submodel_id: 'even_sm1',
    type: 'custom',
    custom_type: '作用',
    title: '偶数作用',
    content: '用于判断数量是否可以平均分成两份',
  },
  {
    material_id: 'even_verify_1',
    submodel_id: 'even_sm1',
    type: 'verify',
    title: '7是',
    content: '7是偶数吗？',
  },
]

// 偶数示例的靶图（供示例会话/材料浏览使用）
export const EVEN_SAMPLE_GRAPH = {
  knowledge_class: 'concept_only',
  knowledge: '偶数',
  submodels: [
    {
      id: 'even_sm1',
      role: 'input_concept',
      name: '偶数',
      model_type: 'discriminative',
      input_space: { signal: ['能被2整除'], notes: '整数中能被2整除的数' },
      output_space: { concept: '偶数', negative: ['奇数'] },
      contrast_set: ['奇数'],
      mastery: { level: 0, evidence: [] },
    },
  ],
  deps: [],
  entry: ['even_sm1'],
  exit: ['even_sm1'],
}
