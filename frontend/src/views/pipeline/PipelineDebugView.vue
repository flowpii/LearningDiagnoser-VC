<template>
  <div>
    <div class="head">
      <div>
        <h2>调试视图 <el-tag size="small" type="info">教师 / 调试</el-tag></h2>
        <p class="desc">
          学习者主线在「学诊工作台 → 知识渐构（右侧渐构靶图画布）→ 知识档案」；
          AI 诊学助手负责知识/信息判别与产料。本页用于调试 Architect → MaterialSmith → Critic 原始产物：
          SSE 推送进度，可随时取消。
        </p>
      </div>
      <el-button link type="primary" @click="$router.push('/dashboard')">回到学诊工作台</el-button>
    </div>

    <el-card class="block">
      <el-form inline @submit.prevent>
        <el-form-item label="待学知识点">
          <el-input v-model="knowledge" placeholder="如：求导法则" style="width: 260px" />
        </el-form-item>
        <el-form-item label="知识类型">
          <el-select v-model="knowledgeClass" style="width: 190px">
            <el-option label="auto" value="auto" />
            <el-option label="concept_only" value="concept_only" />
            <el-option label="relation_with_context" value="relation_with_context" />
          </el-select>
        </el-form-item>
        <el-form-item label="修复轮数">
          <el-input-number v-model="maxRepair" :min="0" :max="3" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="running" @click="onRun">运行全链路（SSE）</el-button>
          <el-button v-if="running" type="danger" @click="onCancel">取消</el-button>
          <el-button @click="onRefresh">刷新历史</el-button>
        </el-form-item>
      </el-form>

      <div v-if="progress.length || running" class="progress-box">
        <el-tag
          v-for="(p, pi) in progress"
          :key="pi"
          size="small"
          :type="p.stage === currentStage ? 'warning' : 'success'"
          class="prog"
        >
          {{ p.label }}
        </el-tag>
        <span v-if="running && !progress.length" class="muted">正在连接全链路...</span>
        <span v-if="cancelled" class="muted">已取消本次运行</span>
      </div>
      <el-alert v-if="runError" :title="`运行异常：${runError}`" type="error" :closable="false" show-icon class="mt" />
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
        <el-collapse-item title="靶图 TargetGraph（JSON）" name="graph">
          <pre class="json">{{ pretty(result.target_graph ?? result.graph) }}</pre>
        </el-collapse-item>
        <el-collapse-item title="材料集 Materials（渐构段落色标预览）" name="materials_jg">
          <JianggouList :items="materialParagraphs" empty-text="无材料" />
        </el-collapse-item>
        <el-collapse-item title="材料集 Materials（JSON）" name="materials">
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
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import JianggouList from '../../components/JianggouList.vue'
import { listRuns, streamPipeline } from '../../api/pipeline'
import type { SseEvent } from '../../api/sse'
import { materialsToJianggou } from '../../utils/jianggou'

const knowledge = ref('')
const knowledgeClass = ref('auto')
const maxRepair = ref(2)
const running = ref(false)
const cancelled = ref(false)
const runError = ref('')
const result = ref<any>(null)
const runs = ref<any[]>([])
const progress = ref<{ stage: string; label: string }[]>([])
const currentStage = ref('')
let controller: AbortController | null = null

const materialParagraphs = computed(() => materialsToJianggou(result.value?.materials || []))

function pretty(v: any) {
  return JSON.stringify(v ?? null, null, 2)
}

async function onRun() {
  const k = knowledge.value.trim()
  if (!k) {
    ElMessage.warning('请输入待学知识点')
    return
  }
  if (running.value) return
  running.value = true
  cancelled.value = false
  runError.value = ''
  result.value = null
  progress.value = []
  currentStage.value = ''
  controller = new AbortController()
  try {
    await streamPipeline(
      k,
      knowledgeClass.value,
      maxRepair.value,
      (ev: SseEvent) => {
        if (ev.type === 'progress') {
          currentStage.value = ev.stage
          progress.value.push({ stage: ev.stage, label: ev.label || ev.stage })
        } else if (ev.type === 'result') {
          result.value = ev.result
          ElMessage.success('全链路运行完成')
        } else if (ev.type === 'error') {
          runError.value = ev.message || '未知错误'
        } else if (ev.type === 'done') {
          currentStage.value = ''
        }
      },
      controller.signal,
    )
    await onRefresh()
  } catch (e: any) {
    if (e?.name === 'AbortError') {
      cancelled.value = true
      ElMessage.info('已取消全链路运行')
    } else {
      runError.value = e?.message || '全链路运行失败'
      ElMessage.error(runError.value)
    }
  } finally {
    running.value = false
    controller = null
  }
}

function onCancel() {
  if (controller) controller.abort()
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
.head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
}
.desc {
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.6;
}
.block {
  margin-bottom: 16px;
}
.tag {
  margin-left: 10px;
}
.progress-box {
  margin-top: 10px;
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
}
.prog {
  margin-right: 2px;
}
.mt {
  margin-top: 10px;
}
.muted {
  color: #909399;
  font-size: 13px;
}
.json {
  margin: 0;
  white-space: pre-wrap;
  font-size: 12px;
  max-height: 360px;
  overflow: auto;
}
</style>
