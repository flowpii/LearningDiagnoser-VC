<template>
  <div class="materials-panel">
    <div class="panel-head">
      <span>当前材料（按子模型分组 · 渐构段落色标）</span>
      <span class="muted">共 {{ materials.length }} 条</span>
    </div>
    <el-empty
      v-if="!materials.length"
      description="尚未制定材料（完成「制定材料」后显示）"
      :image-size="60"
    />
    <el-collapse v-else v-model="openKeys">
      <el-collapse-item
        v-for="(list, sid) in groupedMaterials"
        :key="sid"
        :title="`子模型 ${sid}（${list.length} 条）`"
        :name="String(sid)"
      >
        <JianggouList :items="materialsToJianggou(list)" />
      </el-collapse-item>
    </el-collapse>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import JianggouList from '../JianggouList.vue'
import { materialsBySubmodel, materialsToJianggou } from '../../utils/jianggou'

const props = defineProps<{ materials: any[] }>()

const groupedMaterials = computed(() => materialsBySubmodel(props.materials || []))
const openKeys = ref<string[]>([])
watch(
  groupedMaterials,
  (groups) => {
    openKeys.value = Object.keys(groups)
  },
  { immediate: true },
)
</script>

<style scoped>
.panel-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.muted {
  color: #909399;
  font-size: 12px;
}
</style>
