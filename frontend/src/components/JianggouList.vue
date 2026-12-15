<template>
  <div class="jg-list">
    <div v-if="!items.length" class="jg-empty">{{ emptyText || '暂无渐构段落' }}</div>
    <JianggouParagraph v-for="(p, i) in items" :key="i" :paragraph="p" />
  </div>
</template>

<script setup lang="ts">
import JianggouParagraph from './JianggouParagraph.vue'
import type { JgParagraph } from '../utils/jianggou'

withDefaults(defineProps<{ items: JgParagraph[]; emptyText?: string }>(), {
  emptyText: '暂无渐构段落',
})
</script>

<style scoped>
.jg-empty {
  color: #909399;
  font-size: 13px;
  padding: 8px 0;
}
</style>
