<template>
  <div class="event-stream">
    <div class="panel-head">
      <span>会话事件流（逐事件增量渲染）</span>
      <span class="muted">step 事件到达即插入 · 共 {{ events.length }} 条</span>
    </div>
    <div ref="streamBox" class="stream-box">
      <div v-if="!events.length" class="muted">
        执行当前步骤后，step 事件会立即追加到这里，不做批量缓冲。
      </div>
      <div v-for="(ev, idx) in events" :key="idx" class="stream-item" :class="ev.kind">
        <div class="stream-meta">
          <el-tag size="small" :type="ev.tagType">{{ ev.title }}</el-tag>
          <span class="muted">{{ ev.at }}</span>
        </div>
        <div class="stream-body">
          <JianggouParagraph
            v-for="(p, li) in plainParagraphs(ev.lines)"
            :key="li"
            :paragraph="p"
          />
          <div v-if="ev.failures?.length" class="failure-list">
            <el-tag
              v-for="(f, fi) in ev.failures"
              :key="fi"
              size="small"
              type="danger"
              class="failure-tag"
            >
              {{ f.submodel_id }} · {{ f.label }}<template v-if="f.reason">：{{ f.reason }}</template>
            </el-tag>
          </div>
          <div v-if="ev.transition" class="transition-line">
            <span class="transition-mark">转场</span>
            <b>{{ ev.transition }}</b>
            <span v-if="ev.transitionDetail" class="muted">（{{ ev.transitionDetail }}）</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { nextTick, ref, watch } from 'vue'
import JianggouParagraph from '../JianggouParagraph.vue'
import { plainParagraphs } from '../../utils/jianggou'
import type { StreamItem } from '../../utils/learningEvents'

const props = defineProps<{ events: StreamItem[] }>()
const streamBox = ref<HTMLElement | null>(null)

watch(
  () => props.events.length,
  () => {
    nextTick(() => {
      if (streamBox.value) streamBox.value.scrollTop = streamBox.value.scrollHeight
    })
  },
)
</script>

<style scoped>
.event-stream {
  margin-top: 12px;
  border-top: 1px dashed #e4e7ed;
  padding-top: 10px;
}
.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  font-size: 13px;
  font-weight: 600;
}
.stream-box {
  max-height: 300px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.stream-item {
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 7px 9px;
  background: #fafafa;
}
.stream-item.replan {
  border-color: #f3d19e;
  background: #fffaf0;
}
.stream-item.restore {
  background: #f4f9ff;
  border-color: #d9ecff;
}
.stream-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}
.stream-body :deep(.jg-paragraph.plain) {
  margin-bottom: 2px;
}
.stream-body :deep(.jg-content) {
  font-size: 12px;
  line-height: 1.6;
  color: #303133;
}
.failure-list {
  margin-top: 4px;
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}
.failure-tag {
  height: auto;
  white-space: normal;
}
.transition-line {
  margin-top: 5px;
  padding-top: 4px;
  border-top: 1px dashed #e4e7ed;
  font-size: 12px;
}
.transition-mark {
  display: inline-block;
  background: #409eff;
  color: #fff;
  border-radius: 3px;
  padding: 0 4px;
  margin-right: 4px;
  font-size: 11px;
}
.muted {
  color: #909399;
  font-size: 12px;
}
</style>
