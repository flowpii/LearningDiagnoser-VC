<template>
  <el-card class="right-panel" shadow="never">
    <el-tabs v-model="tab" class="right-tabs">
      <!-- 默认 Tab：靶图画布 -->
      <el-tab-pane label="靶图画布" name="graph">
        <div class="pane-hint muted">上层概念+规律 · 下层常量+推测</div>
        <TargetGraphCanvas
          :graph="session?.graph || null"
          :knowledge="session?.knowledge || ''"
          :session="session"
          :materials="session?.materials || []"
          @saved="$emit('canvas-saved', $event)"
          @select="$emit('canvas-select', $event)"
        />
      </el-tab-pane>

      <!-- Tab：材料包（按子模型分组、渐构段落色标） -->
      <el-tab-pane label="材料包" name="materials" lazy>
        <MaterialsPanel :materials="session?.materials || []" />
      </el-tab-pane>

      <!-- Tab：循环时间线 + 会话事件流 -->
      <el-tab-pane label="循环时间线" name="timeline" lazy>
        <LoopTimeline :timeline="session?.timeline || []" />
        <SessionEventStream :events="events" />
      </el-tab-pane>
    </el-tabs>
  </el-card>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import type { StreamItem } from '../../utils/learningEvents'
import MaterialsPanel from './MaterialsPanel.vue'
import LoopTimeline from './LoopTimeline.vue'
import SessionEventStream from './SessionEventStream.vue'
import TargetGraphCanvas from '../TargetGraphCanvas.vue'

const props = defineProps<{
  session: any
  events: StreamItem[]
}>()

defineEmits<{
  'canvas-saved': [payload: { submodelId: string; item: any }]
  'canvas-select': [submodelId: string]
}>()

const tab = ref('graph')
watch(
  () => props.session?.session_id,
  () => {
    tab.value = 'graph'
  },
)
</script>

<style scoped>
.right-panel :deep(.el-card__body) {
  padding-top: 4px;
}
.pane-hint {
  margin-bottom: 8px;
}
.muted {
  color: #909399;
  font-size: 12px;
}
</style>
