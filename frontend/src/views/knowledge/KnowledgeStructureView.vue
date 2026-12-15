<template>
  <div>
    <h2>知识结构档案</h2>
    <p class="desc">
      跨会话记录学习者的知识结构：每一条知识拆到子模型，记录 mastery（掌握程度，仅由验证结果写回，
      未验证不当作学会）、系统初稿与学习者表述两层，以及历次验证历史。
    </p>

    <div class="toolbar">
      <el-button :loading="loading" @click="load">刷新</el-button>
      <span class="muted">共 {{ groups.length }} 个知识 · {{ totalSubmodels }} 个子模型</span>
    </div>

    <el-empty v-if="!loading && !groups.length" description="还没有知识结构记录，去「我的诊断」或「学习会话」开始一次学习吧" />

    <el-card v-for="g in groups" :key="g.knowledge" class="block" shadow="never">
      <template #header>
        <div class="group-head">
          <div>
            <b class="knowledge-name">{{ g.knowledge }}</b>
            <el-tag size="small" class="tag" :type="g.knowledge_kind === 'info' ? 'warning' : 'success'">
              {{ g.knowledge_kind === 'info' ? '信息（记忆流程）' : '知识（学习流程）' }}
            </el-tag>
            <span class="muted tag">子模型 {{ (g.submodels || []).length }} 个</span>
            <span v-if="g.updated_at" class="muted tag">更新于 {{ formatTime(g.updated_at) }}</span>
          </div>
          <div class="group-actions">
            <el-button size="small" @click="$router.push(`/graph?knowledge=${encodeURIComponent(g.knowledge)}`)">
              打开靶图工作台
            </el-button>
            <el-button
              size="small"
              type="primary"
              @click="$router.push(`/learning?knowledge=${encodeURIComponent(g.knowledge)}`)"
            >
              继续学习
            </el-button>
          </div>
        </div>
      </template>

      <div v-for="sub in g.submodels || []" :key="sub.submodel_id" class="sub-block">
        <div class="sub-head">
          <div>
            <el-tag size="small" type="info">{{ sub.model_type || '-' }}</el-tag>
            <b class="sub-name">{{ sub.submodel_id }} · {{ sub.submodel_name || '未命名' }}</b>
          </div>
          <div class="mastery-box">
            <el-tag size="small" :type="masteryTagType(sub.mastery_level)">{{ masteryLabel(sub.mastery_level) }}</el-tag>
            <el-progress
              :percentage="Math.round((sub.mastery_level || 0) * 100)"
              :stroke-width="10"
              :status="(sub.mastery_level || 0) >= 0.6 ? 'success' : undefined"
              class="mastery-bar"
            />
          </div>
        </div>

        <el-row :gutter="12" class="formulations">
          <el-col :span="12">
            <div class="layer-title">系统初稿（脚手架）</div>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="输入内涵">{{ sub.formulations?.system_draft?.input_intro || '—' }}</el-descriptions-item>
              <el-descriptions-item label="输出内涵">{{ sub.formulations?.system_draft?.output_intro || '—' }}</el-descriptions-item>
              <el-descriptions-item label="映射规律">{{ sub.formulations?.system_draft?.mapping_rule || '—' }}</el-descriptions-item>
            </el-descriptions>
          </el-col>
          <el-col :span="12">
            <div class="layer-title">学习者表述（自己总结）</div>
            <el-descriptions :column="1" size="small" border>
              <el-descriptions-item label="输入内涵">{{ sub.formulations?.learner?.input_intro || '尚未总结' }}</el-descriptions-item>
              <el-descriptions-item label="输出内涵">{{ sub.formulations?.learner?.output_intro || '尚未总结' }}</el-descriptions-item>
              <el-descriptions-item label="映射规律">{{ sub.formulations?.learner?.mapping_rule || '尚未总结' }}</el-descriptions-item>
            </el-descriptions>
          </el-col>
        </el-row>

        <div v-if="sub.history?.length" class="history">
          <div class="layer-title">验证历史</div>
          <el-timeline>
            <el-timeline-item
              v-for="(h, hi) in sub.history"
              :key="hi"
              :timestamp="formatTime(h.at)"
              :type="h.passed ? 'success' : 'warning'"
            >
              第 {{ h.round ?? '-' }} 轮 · 得分 {{ h.score ?? '-' }} ·
              {{ h.passed ? '通过' : '未通过' }} ·
              泛化度 {{ h.generalization_level || '-' }}
              <span v-if="h.failure_tags?.length"> · 失败类型 {{ h.failure_tags.join('、') }}</span>
            </el-timeline-item>
          </el-timeline>
        </div>
        <p v-else class="muted no-history">尚无验证记录（未验证不写入 mastery）。</p>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { getKnowledgeStructure } from '../../api/learning'

const loading = ref(false)
const groups = ref<any[]>([])

const totalSubmodels = computed(() =>
  groups.value.reduce((acc, g) => acc + ((g.submodels || []).length || 0), 0),
)

function formatTime(t: string) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 19)
}

function masteryTagType(v: number | undefined) {
  const level = Number(v || 0)
  if (level >= 0.6) return 'success'
  if (level > 0) return 'warning'
  return 'info'
}

function masteryLabel(v: number | undefined) {
  const level = Number(v || 0)
  if (level >= 0.6) return `已达标 ${(level * 100).toFixed(0)}%`
  if (level > 0) return `部分掌握 ${(level * 100).toFixed(0)}%`
  return '未验证'
}

async function load() {
  loading.value = true
  try {
    const data = await getKnowledgeStructure()
    groups.value = data.items || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载知识结构失败')
  } finally {
    loading.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.desc {
  color: #606266;
  line-height: 1.7;
  margin-bottom: 12px;
}
.toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 14px;
}
.block {
  margin-bottom: 16px;
}
.group-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.knowledge-name {
  font-size: 15px;
}
.tag {
  margin-left: 8px;
}
.sub-block {
  border-top: 1px dashed #e4e7ed;
  padding: 12px 0;
}
.sub-block:first-of-type {
  border-top: none;
  padding-top: 0;
}
.sub-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.sub-name {
  margin-left: 8px;
}
.mastery-box {
  display: flex;
  align-items: center;
  gap: 8px;
}
.mastery-bar {
  width: 140px;
}
.formulations {
  margin-top: 10px;
}
.layer-title {
  font-size: 12px;
  color: #606266;
  margin-bottom: 6px;
}
.history {
  margin-top: 12px;
}
.no-history {
  margin-top: 8px;
}
.muted {
  color: #909399;
  font-size: 13px;
}
</style>
