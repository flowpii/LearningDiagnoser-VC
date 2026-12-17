<template>
  <div class="cand-card">
    <div class="cand-head">
      <div class="cand-title">
        <span class="step-badge">描述知识</span>
        <b>确认你要构建的待学知识</b>
      </div>
      <span v-if="materialTitle" class="cand-material">{{ materialTitle }} · {{ chars }} 字</span>
    </div>
    <p class="cand-lead">
      《学习观》：学习针对<strong>知识</strong>（可泛化到未见情况的模型），记忆针对<strong>信息</strong>（原样记住即可）。
      勾选你要通过五步循环构建的知识，可多选。
    </p>

    <div v-if="knowledgeItems.length" class="cand-list">
      <label
        v-for="(c, i) in knowledgeItems"
        :key="c.id"
        class="cand-item"
        :class="{ checked: checked.has(c.id) }"
      >
        <input
          type="checkbox"
          :checked="checked.has(c.id)"
          :disabled="disabled"
          @change="toggle(c.id)"
        />
        <span class="cand-index">{{ i + 1 }}</span>
        <div class="cand-body">
          <div class="cand-item-head">
            <b class="cand-name">{{ c.knowledge }}</b>
            <span class="ld-chip knowledge">知识</span>
            <span class="ld-chip" :class="c.model_hint === 'concept_only' ? 'upper' : 'transfer'">
              {{ c.model_hint === 'concept_only' ? '判别模型' : '联结模型' }}
            </span>
            <span v-if="c.source === 'custom'" class="ld-chip custom">对话补充</span>
          </div>
          <p v-if="c.reason" class="cand-reason">{{ c.reason }}</p>
          <blockquote v-if="c.evidence" class="cand-evidence">「{{ c.evidence }}」</blockquote>
        </div>
      </label>
    </div>
    <div v-else class="cand-empty">这份材料中暂无可渐构的知识候选。</div>

    <div v-if="infoItems.length" class="info-zone">
      <div class="info-zone-title">
        <span class="ld-chip info">信息</span>
        以下内容属于信息，走记忆流程（不进入渐构靶图）
      </div>
      <div v-for="c in infoItems" :key="c.id" class="info-item">
        <b>{{ c.knowledge }}</b>
        <span class="cand-reason">{{ c.reason }}</span>
      </div>
    </div>

    <div v-if="warnings?.length" class="cand-warn">{{ warnings[0] }}</div>

    <div class="cand-foot">
      <span class="ld-muted">
        也可以直接在输入框回复：「只学第 1、3 个」「再加上 xxx」或「取消」。
      </span>
      <el-button
        type="primary"
        size="small"
        :disabled="disabled || !checked.size"
        @click="emitConfirm"
      >
        确认并生成学习材料{{ checked.size ? `（${checked.size}）` : '' }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{
    candidates: any[]
    material?: any
    warnings?: string[]
    defaultSelected?: string[]
    disabled?: boolean
  }>(),
  { material: null, warnings: () => [], defaultSelected: () => [], disabled: false },
)

const emit = defineEmits<{ confirm: [selectedIds: string[]] }>()

const checked = ref<Set<string>>(new Set())

const knowledgeItems = computed(() =>
  (props.candidates || []).filter((c) => c && c.kind !== 'information'),
)
const infoItems = computed(() =>
  (props.candidates || []).filter((c) => c && c.kind === 'information'),
)
const materialTitle = computed(() => props.material?.title || '')
const chars = computed(() => props.material?.chars || 0)

function initFromProps() {
  const next = new Set<string>()
  const preferred = props.defaultSelected?.length
    ? new Set(props.defaultSelected)
    : null
  for (const c of knowledgeItems.value) {
    if (preferred ? preferred.has(c.id) : c.selected !== false) next.add(c.id)
  }
  checked.value = next
}

watch(
  () => [props.candidates, props.defaultSelected],
  () => initFromProps(),
  { immediate: true, deep: true },
)

function toggle(id: string) {
  if (props.disabled) return
  const next = new Set(checked.value)
  if (next.has(id)) next.delete(id)
  else next.add(id)
  checked.value = next
}

function emitConfirm() {
  if (props.disabled || !checked.value.size) return
  emit('confirm', Array.from(checked.value))
}
</script>

<style scoped>
.cand-card {
  border: 1px solid #dbe5fb;
  border-radius: 12px;
  background: linear-gradient(180deg, #f8fbff, #ffffff 45%);
  padding: 12px 14px;
  margin-top: 8px;
}
.cand-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.cand-title {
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
  background: var(--ld-primary);
  border-radius: 5px;
  padding: 1px 7px;
}
.cand-material {
  font-size: 12px;
  color: var(--ld-muted);
}
.cand-lead {
  margin: 8px 0 10px;
  font-size: 12px;
  color: var(--ld-muted);
  line-height: 1.65;
}
.cand-lead strong {
  color: #374151;
}
.cand-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.cand-item {
  display: flex;
  gap: 8px;
  align-items: flex-start;
  border: 1px solid var(--ld-line-soft);
  border-radius: 10px;
  padding: 8px 10px;
  background: #fff;
  cursor: pointer;
  transition:
    border-color 0.15s,
    box-shadow 0.15s,
    background 0.15s;
}
.cand-item:hover {
  border-color: #bcd0f7;
}
.cand-item.checked {
  border-color: var(--ld-primary);
  background: #f5f9ff;
  box-shadow: 0 2px 8px rgba(47, 111, 235, 0.1);
}
.cand-item input {
  margin-top: 3px;
  accent-color: var(--ld-primary);
  width: 15px;
  height: 15px;
  flex: none;
}
.cand-index {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #eef2f7;
  color: #6b7280;
  font-size: 11px;
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex: none;
  margin-top: 1px;
}
.cand-item.checked .cand-index {
  background: var(--ld-primary-soft);
  color: var(--ld-primary);
}
.cand-body {
  flex: 1;
  min-width: 0;
}
.cand-item-head {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}
.cand-name {
  font-size: 13px;
  color: var(--ld-ink);
}
.cand-reason {
  margin: 4px 0 0;
  font-size: 12px;
  color: var(--ld-muted);
  line-height: 1.55;
}
.cand-evidence {
  margin: 5px 0 0;
  padding: 3px 8px;
  border-left: 2px solid #d0dcf5;
  font-size: 12px;
  color: #6b7280;
  background: #f8fafc;
  border-radius: 0 5px 5px 0;
  line-height: 1.55;
}
.cand-empty {
  font-size: 12px;
  color: var(--ld-muted);
  padding: 8px 0;
}
.info-zone {
  margin-top: 10px;
  padding: 8px 10px;
  border-radius: 9px;
  background: #fdf9f1;
  border: 1px dashed #f0dcb8;
}
.info-zone-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #9a6b1f;
  margin-bottom: 4px;
}
.info-item {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  font-size: 12px;
  color: #6b5b3e;
  padding: 2px 0;
}
.info-item .cand-reason {
  margin: 0;
}
.cand-warn {
  margin-top: 8px;
  font-size: 11px;
  color: #9a6b1f;
  background: #fdf6ec;
  border-radius: 6px;
  padding: 5px 8px;
}
.cand-foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  flex-wrap: wrap;
}
</style>
