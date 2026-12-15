<template>
  <div>
    <h2>全链路</h2>
    <p class="desc">输入待学知识点，直接跑 Architect → MaterialSmith → Critic 并落库（POST /api/v1/pipeline/run）。</p>

    <el-card class="block">
      <el-form inline @submit.prevent>
        <el-form-item label="待学知识点">
          <el-input v-model="knowledge" placeholder="如：求导法则" style="width: 280px" />
        </el-form-item>
        <el-form-item label="知识类型">
          <el-select v-model="knowledgeClass" style="width: 200px">
            <el-option label="auto" value="auto" />
            <el-option label="concept_only" value="concept_only" />
            <el-option label="relation_with_context" value="relation_with_context" />
          </el-select>
        </el-form-item>
        <el-form-item label="修复轮数">
          <el-input-number v-model="maxRepair" :min="0" :max="3" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="running" @click="onRun">运行全链路</el-button>
          <el-button @click="onRefresh">刷新历史</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card v-if="result" class="block" shadow="never">
      <template #header>
        <span>运行结果：{{ result.knowledge }}</span>
        <el-tag :type="result.fully_valid ? 'success' : 'warning'" class="tag">
          fully_valid={{ !!result.fully_valid }}
        </el-tag>
        <el-tag v-if="result.run_id" type="info" class="tag">run_id={{ result.run_id }}</el-tag>
      </template>
      <el-descriptions :column="3" border size="small">
        <el-descriptions-item label="靶图状态">{{ result.target_graph_status ?? result.status ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="材料条数">{{ (result.materials || []).length }}</el-descriptions-item>
        <el-descriptions-item label="槽位 / 降级">{{ result.slot_count ?? '-' }} / {{ result.degraded_count ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="语义评审">{{ result.critic?.passed ? '通过' : '未通过' }}</el-descriptions-item>
        <el-descriptions-item label="评审分数">{{ result.critic?.total_score ?? result.critic?.score ?? '-' }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ result.duration_ms ?? '-' }} ms</el-descriptions-item>
      </el-descriptions>
      <el-collapse class="block">
        <el-collapse-item title="靶图 TargetGraph" name="graph">
          <pre class="json">{{ pretty(result.target_graph ?? result.graph) }}</pre>
        </el-collapse-item>
        <el-collapse-item title="材料集 Materials" name="materials">
          <pre class="json">{{ pretty(result.materials) }}</pre>
        </el-collapse-item>
        <el-collapse-item title="Critic 评审" name="critic">
          <pre class="json">{{ pretty(result.critic) }}</pre>
        </el-collapse-item>
      </el-collapse>
    </el-card>

    <el-card class="block" shadow="never">
      <template #header>历史运行（最新在前）</template>
      <el-table :data="runs" size="small" stripe>
        <el-table-column prop="run_id" label="run_id" min-width="180" show-overflow-tooltip />
        <el-table-column prop="knowledge" label="知识点" min-width="180" />
        <el-table-column prop="status" label="状态" width="120" />
        <el-table-column label="fully_valid" width="110">
          <template #default="{ row }">
            <el-tag size="small" :type="row.fully_valid ? 'success' : 'warning'">{{ !!row.fully_valid }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="duration_ms" label="耗时(ms)" width="110" />
        <el-table-column prop="created_at" label="创建时间" min-width="180" />
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { listRuns, runPipeline } from '../../api/pipeline'

const knowledge = ref('')
const knowledgeClass = ref('auto')
const maxRepair = ref(2)
const running = ref(false)
const result = ref<any>(null)
const runs = ref<any[]>([])

function pretty(v: any) {
  return JSON.stringify(v ?? null, null, 2)
}

async function onRun() {
  const k = knowledge.value.trim()
  if (!k) {
    ElMessage.warning('请输入待学知识点')
    return
  }
  running.value = true
  result.value = null
  try {
    result.value = await runPipeline(k, knowledgeClass.value, maxRepair.value)
    ElMessage.success('全链路运行完成')
    await onRefresh()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '全链路运行失败')
  } finally {
    running.value = false
  }
}

async function onRefresh() {
  try {
    runs.value = await listRuns()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载历史失败')
  }
}

onMounted(onRefresh)
</script>

<style scoped>
.desc {
  color: #606266;
  margin-bottom: 16px;
}
.block {
  margin-bottom: 16px;
}
.tag {
  margin-left: 10px;
}
.json {
  margin: 0;
  white-space: pre-wrap;
  font-size: 12px;
  max-height: 360px;
  overflow: auto;
}
</style>
