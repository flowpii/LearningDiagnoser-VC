<template>
  <div class="knowledge-page">
    <div class="ks-head">
      <div>
        <div class="ld-eyebrow">KNOWLEDGE ARCHIVE</div>
        <h2>知识档案</h2>
        <p class="desc">
          跨会话记录学习者的知识结构：每条知识拆到子模型，记录 mastery（掌握程度，仅由验证结果写回，
          未验证不当作学会）、系统初稿与学习者表述两层，以及历次验证历史。
        </p>
      </div>
      <div class="ks-legend">
        <span class="ld-chip upper">判别模型 / 联结模型</span>
        <span class="ld-chip knowledge">泛化达标 ≥ 60%</span>
        <span class="ld-chip custom">未验证不写 mastery</span>
      </div>
    </div>

    <div class="toolbar">
      <el-button :loading="loading" @click="load">刷新</el-button>
      <span class="muted">共 {{ groups.length }} 个知识 · {{ totalSubmodels }} 个子模型</span>
    </div>

    <el-empty v-if="!loading && !groups.length" description="还没有知识档案记录，去「学诊工作台」或「AI 诊学助手」开始一次学习吧" />

    <el-card v-for="g in groups" :key="g.knowledge" class="block" shadow="never">
      <template #header>
        <div class="group-head">
          <div>
            <b class="knowledge-name">{{ g.knowledge }}</b>
            <el-tag size="small" class="tag" :type="g.knowledge_kind === 'info' ? 'warning' : 'success'">
              {{ g.knowledge_kind === 'info' ? '信息（记忆流程）' : '知识（学习流程）' }}
            </el-tag>
            <el-tag v-if="unfinishedOf(g.knowledge)" size="small" type="warning" class="tag">
              未完成会话 · 断点续学
            </el-tag>
            <span class="muted tag">子模型 {{ (g.submodels || []).length }} 个</span>
            <span v-if="g.updated_at" class="muted tag">更新于 {{ formatTime(g.updated_at) }}</span>
          </div>
          <div class="group-actions">
            <el-button
              size="small"
              type="primary"
              :loading="continuing === g.knowledge"
              @click="onContinue(g)"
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
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { getKnowledgeStructure, getSession, listSessions, startSession } from '../../api/learning'
import { useLearningStore } from '../../stores/learning'

const router = useRouter()
const store = useLearningStore()
const loading = ref(false)
const groups = ref<any[]>([])
const continuing = ref('')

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
    const [data, sessionsRes] = await Promise.all([
      getKnowledgeStructure(),
      listSessions(50).catch(() => ({ items: [] })),
    ])
    groups.value = data.items || []
    store.setSessions(sessionsRes.items || [])
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载知识档案失败')
  } finally {
    loading.value = false
  }
}

function unfinishedOf(knowledge: string) {
  return store.findUnfinishedFor(knowledge)
}

// 继续学习：有未完成 session → GET /sessions/{id} 恢复游标跳转；否则 POST /sessions/start
async function onContinue(g: any) {
  if (continuing.value) return
  continuing.value = g.knowledge
  try {
    const listRes = await listSessions(50)
    store.setSessions(listRes.items || [])
    const target = store.findUnfinishedFor(g.knowledge)
    let sid = ''
    if (target?.session_id) {
      sid = String(target.session_id)
      const restored = await getSession(sid)
      store.setActiveSession(sid)
      store.mergeFailureHistory(sid, restored.session?.failure_history || [])
      const card = restored.current_stage
      const phase = card?.phase_label || card?.phase
      ElMessage.success(
        `已恢复断点：${g.knowledge} · ${restored.stage_label || restored.stage}${phase ? ' · ' + phase : ''}`,
      )
    } else {
      const started = await startSession({
        knowledge: g.knowledge,
        graph: g.source_graph || undefined,
      })
      sid = String(started.session?.session_id || '')
      store.setActiveSession(sid)
      store.mergeFailureHistory(sid, started.session?.failure_history || [])
      ElMessage.success(`已新建知识渐构：${g.knowledge}`)
    }
    if (sid) await router.push({ path: '/learning', query: { session: sid } })
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '继续学习失败')
  } finally {
    continuing.value = ''
  }
}

onMounted(load)
</script>

<style scoped>
.ks-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.ks-head h2 {
  margin: 2px 0 4px;
  font-size: 22px;
  color: var(--ld-ink);
}
.ks-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.desc {
  color: var(--ld-muted);
  line-height: 1.7;
  margin-bottom: 12px;
  font-size: 13px;
  max-width: 760px;
}
.toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 14px;
}
.block {
  margin-bottom: 16px;
  transition: box-shadow 0.18s ease;
}
.block:hover {
  box-shadow: var(--ld-shadow-hover);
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
