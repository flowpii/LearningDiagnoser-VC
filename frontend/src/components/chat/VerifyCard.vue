<template>
  <div class="verify-card">
    <div class="verify-head">
      <div class="verify-title">
        <span class="step-badge">验证模型</span>
        <b>未见情况验证题 · {{ data.knowledge }}</b>
      </div>
      <span class="ld-chip transfer">第 {{ data.round || 1 }} 轮</span>
    </div>
    <p class="verify-lead">
      《学习观》：记忆验证的是<strong>重现已见情况</strong>的能力，学习验证的是<strong>泛化未见情况</strong>的能力。
      请对新情境写下你的推测过程，而不是复述定义或原例子。
    </p>

    <div v-if="items.length" class="q-list">
      <div v-for="it in items" :key="it.submodel_id" class="q-item">
        <div class="q-head">
          <span class="q-submodel">{{ it.submodel_name || it.submodel_id }}</span>
          <span class="ld-chip" :class="it.kind === 'memory' ? 'info' : 'verify'">
            {{ it.kind === 'memory' ? '记忆题 · 重现已见' : '学习题 · 泛化未见' }}
          </span>
        </div>
        <div class="q-text">{{ it.question }}</div>
        <el-input
          v-model="answers[it.submodel_id]"
          type="textarea"
          :rows="3"
          :disabled="disabled"
          placeholder="写下你的推测过程（如：这个情境满足什么输入内涵 → 依据映射规律 → 得到什么输出）"
        />
      </div>
    </div>
    <div v-else class="verify-empty">暂无验证题。</div>

    <div class="verify-foot">
      <span class="ld-muted">验证材料必须是你学习材料之外的未见情况；判分后进入复诊。</span>
      <el-button type="primary" size="small" :disabled="disabled || !filledCount" @click="submit">
        提交答案并判分{{ filledCount ? `（${filledCount}）` : '' }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    data: { knowledge?: string; items?: any[]; round?: number }
    disabled?: boolean
  }>(),
  { disabled: false },
)

const emit = defineEmits<{ submit: [answers: Record<string, string>] }>()

const answers = reactive<Record<string, string>>({})

const items = computed<any[]>(() => (Array.isArray(props.data?.items) ? props.data.items : []))
const filledCount = computed(
  () =>
    items.value.filter((it) => String(answers[String(it.submodel_id)] || '').trim().length > 0)
      .length,
)

watch(
  () => props.data,
  () => {
    for (const k of Object.keys(answers)) delete answers[k]
  },
)

function submit() {
  if (props.disabled) return
  const payload: Record<string, string> = {}
  for (const it of items.value) {
    const sid = String(it.submodel_id)
    const v = String(answers[sid] || '').trim()
    if (v) payload[sid] = v
  }
  if (Object.keys(payload).length) emit('submit', payload)
}
</script>

<style scoped>
.verify-card {
  border: 1px solid #e4d8f5;
  border-radius: 12px;
  background: #fff;
  padding: 12px 14px;
  margin-top: 8px;
}
.verify-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.verify-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--ld-ink);
}
.step-badge {
  font-size: 11px;
  font-weight: 700;
  color: #fff;
  background: var(--ld-verify);
  border-radius: 5px;
  padding: 1px 7px;
}
.verify-lead {
  margin: 8px 0 10px;
  font-size: 12px;
  color: var(--ld-muted);
  line-height: 1.65;
}
.q-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.q-item {
  border: 1px solid var(--ld-line-soft);
  border-radius: 10px;
  padding: 9px 10px;
  background: #fcfbfe;
}
.q-head {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 5px;
}
.q-submodel {
  font-size: 12px;
  font-weight: 700;
  color: #4b3d73;
}
.q-text {
  font-size: 13px;
  color: #303133;
  line-height: 1.65;
  margin-bottom: 7px;
}
.verify-empty {
  font-size: 12px;
  color: var(--ld-muted);
}
.verify-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  flex-wrap: wrap;
}
</style>
