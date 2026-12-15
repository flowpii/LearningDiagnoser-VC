<template>
  <div
    class="jg-paragraph"
    :class="{ plain: !paragraph.marker }"
    :style="containerStyle"
  >
    <div v-if="paragraph.marker && paragraph.style" class="jg-head">
      <span class="jg-code" :style="{ color: paragraph.style.color }">{{ paragraph.code }}</span>
      <span class="jg-type" :style="{ color: paragraph.style.color }">
        {{ paragraph.style.label }}<template v-if="paragraph.customType"> · {{ paragraph.customType }}</template>
      </span>
      <span v-if="paragraph.title" class="jg-title">{{ paragraph.title }}</span>
    </div>
    <div class="jg-content md" v-html="contentHtml"></div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { JgParagraph } from '../utils/jianggou'
import { renderMarkdown } from '../utils/markdown'

const props = defineProps<{ paragraph: JgParagraph }>()

const containerStyle = computed(() => {
  const s = props.paragraph.style
  if (!s) return undefined
  return { background: s.bg, borderLeftColor: s.border }
})

const contentHtml = computed(() => renderMarkdown(props.paragraph.content || '（无内容）'))
</script>

<style scoped>
.jg-paragraph {
  border-left: 4px solid #dcdfe6;
  border-radius: 4px;
  padding: 8px 12px;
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
  gap: 8px;
  margin-bottom: 4px;
  font-size: 13px;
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
.jg-content {
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.7;
  color: #303133;
  word-break: break-word;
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
