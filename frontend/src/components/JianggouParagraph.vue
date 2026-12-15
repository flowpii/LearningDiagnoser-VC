<template>
  <div
    class="jg-paragraph"
    :class="[paragraph.marker ? '' : 'plain', { collapsed: isLong && !expanded }]"
    :style="containerStyle"
  >
    <!-- 段落首行：颜色 + 字母（#d蓝/#e红/#t黄/#v紫/#c灰）+ 段落名（≤4 字，作为折叠标题） -->
    <div
      v-if="paragraph.marker && paragraph.style"
      class="jg-head"
      :class="{ clickable: isLong }"
      @click="toggle"
    >
      <span v-if="isLong" class="jg-arrow">{{ expanded ? '▾' : '▸' }}</span>
      <span class="jg-code" :style="{ color: paragraph.style.color }">{{ paragraph.code }}</span>
      <span class="jg-type" :style="{ color: paragraph.style.color }">
        {{ paragraph.style.label }}<template v-if="paragraph.customType"> · {{ paragraph.customType }}</template>
      </span>
      <span class="jg-title" :title="paragraph.title">{{ titleText }}</span>
      <span v-if="isLong" class="jg-fold-hint">
        {{ expanded ? '收起' : `展开（${charCount} 字）` }}
      </span>
    </div>

    <!-- 展开态：完整内容（Markdown 行内渲染） -->
    <div v-if="!isLong || expanded" class="jg-content md" v-html="contentHtml"></div>

    <!-- 折叠态：长例默认折叠，只显示首行预览，点击展开 -->
    <div v-else class="jg-content jg-preview md" @click="expanded = true" v-html="previewHtml"></div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import type { JgParagraph } from '../utils/jianggou'
import { renderMarkdown } from '../utils/markdown'

// 长例判定阈值：超过该字数（或超过 2 行）默认折叠；短段落直接展开
const LONG_CHAR_THRESHOLD = 24
const PREVIEW_CHARS = 28

const props = defineProps<{ paragraph: JgParagraph }>()

const charCount = computed(() => (props.paragraph.content || '').length)
const isLong = computed(() => {
  const content = props.paragraph.content || ''
  const lines = content.split('\n').filter((l) => l.trim()).length
  return Boolean(props.paragraph.marker) && (charCount.value > LONG_CHAR_THRESHOLD || lines > 2)
})
// 长例默认折叠，短段落展开
const expanded = ref(!isLong.value)

watch(
  () => [props.paragraph.content, props.paragraph.marker, props.paragraph.title],
  () => {
    expanded.value = !isLong.value
  },
)

function toggle() {
  if (isLong.value) expanded.value = !expanded.value
}

const containerStyle = computed(() => {
  const s = props.paragraph.style
  if (!s) return undefined
  return { background: s.bg, borderLeftColor: s.border }
})

const titleText = computed(() => props.paragraph.title || '（未命名段落）')

const contentHtml = computed(() => renderMarkdown(props.paragraph.content || '（无内容）'))

const previewHtml = computed(() => {
  const raw = (props.paragraph.content || '').split('\n')[0] || ''
  const cut = raw.length > PREVIEW_CHARS ? `${raw.slice(0, PREVIEW_CHARS)}…` : raw
  return renderMarkdown(cut)
})
</script>

<style scoped>
.jg-paragraph {
  border-left: 4px solid #dcdfe6;
  border-radius: 4px;
  padding: 8px 10px;
  margin-bottom: 10px;
}
.jg-paragraph.plain {
  background: #fafafa;
  border-left-style: dashed;
}
.jg-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 6px;
  margin-bottom: 4px;
  font-size: 13px;
}
.jg-head.clickable {
  cursor: pointer;
  user-select: none;
}
.jg-arrow {
  font-size: 12px;
  color: #606266;
  width: 12px;
}
.jg-code {
  font-weight: 700;
  font-family: 'Consolas', 'Menlo', monospace;
}
.jg-type {
  font-size: 12px;
  opacity: 0.95;
}
.jg-title {
  font-weight: 600;
  color: #303133;
}
.jg-fold-hint {
  margin-left: auto;
  font-size: 11px;
  color: #909399;
}
.jg-content {
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.7;
  color: #303133;
  word-break: break-word;
}
.jg-preview {
  cursor: pointer;
  opacity: 0.85;
}
.jg-content :deep(strong) {
  font-weight: 700;
}
.jg-content :deep(code) {
  background: rgba(0, 0, 0, 0.06);
  padding: 1px 4px;
  border-radius: 3px;
  font-family: 'Consolas', 'Menlo', monospace;
}
</style>
