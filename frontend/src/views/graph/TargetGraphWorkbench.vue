<template>
  <div class="workbench">
    <h2>靶图工作台</h2>
    <p class="desc">
      渐构靶图的核心目标是渐构三个模型：输入概念的判别模型、输出概念的判别模型、输入到输出的联结模型。
      「输入内涵 / 输出内涵 / 映射规律」的表述由学习者自己总结，Architect 产物只是<strong>系统初稿脚手架</strong>，
      掌握情况要靠验证材料评估。
    </p>

    <!-- 图例：渐构段落符号语言（#d/#e/#t/#v/#c） -->
    <div class="legend">
      <span
        v-for="s in legendStyles"
        :key="s.letter"
        class="legend-item"
        :style="{ background: s.bg, borderColor: s.border, color: s.color }"
      >
        <b>{{ s.code }}</b> {{ s.label }}
      </span>
    </div>

    <el-card class="block">
      <el-form inline @submit.prevent>
        <el-form-item label="待学知识点">
          <el-select
            v-model="selectedKnowledge"
            filterable
            allow-create
            default-first-option
            placeholder="选择或输入知识点"
            style="width: 260px"
            @change="onSelectKnowledge"
          >
            <el-option v-for="g in groups" :key="g.knowledge" :label="g.knowledge" :value="g.knowledge" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="generating" :disabled="!selectedKnowledge" @click="onGenerate">
            生成 / 重算初稿靶图
          </el-button>
        </el-form-item>
        <el-form-item>
          <el-radio-group v-model="viewMode">
            <el-radio-button value="graph">图形视图</el-radio-button>
            <el-radio-button value="paragraph">渐构段落视图</el-radio-button>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <p v-if="activeSession" class="loop-status">
        <el-tag size="small" type="warning">当前循环状态</el-tag>
        {{ stageLabel(activeSession.stage) }}（第 {{ activeSession.round || 1 }} 轮）
        <span v-if="activeSession.current_submodel_id" class="muted">
          · 当前子模型 {{ activeSession.current_submodel_id }}
        </span>
        <el-button link type="primary" @click="$router.push(`/learning?session=${activeSession.session_id}`)">
          继续学习会话
        </el-button>
      </p>
      <el-alert
        v-if="lastReplanText"
        :title="`复诊建议：${lastReplanText}`"
        type="warning"
        :closable="false"
        show-icon
        class="replan-alert"
      />
    </el-card>

    <el-empty v-if="!graph" description="尚未选择知识点或尚未生成靶图初稿" />

    <!-- 图形视图 -->
    <div v-else-if="viewMode === 'graph'">
      <el-card class="block" shadow="never">
        <template #header>
          <span>靶图：{{ knowledgeName }}</span>
          <el-tag size="small" class="tag" type="info">{{ graph.knowledge_class || '-' }}</el-tag>
          <el-tag size="small" class="tag">子模型 {{ submodels.length }}</el-tag>
          <el-tag v-if="graph.fully_valid" size="small" class="tag" type="success">fully_valid</el-tag>
        </template>
        <p class="muted">
          入口 {{ (graph.entry || []).join('、') || '-' }}；出口 {{ (graph.exit || []).join('、') || '-' }}；
          依赖边 {{ (graph.deps || []).length }} 条
        </p>
      </el-card>

      <el-card v-for="sub in submodels" :key="sub.id" class="block sub-card" shadow="never">
        <template #header>
          <div class="sub-head">
            <div>
              <el-tag size="small">{{ roleLabel(sub.role) }}</el-tag>
              <b class="sub-name">{{ sub.id }} · {{ sub.name || '未命名' }}</b>
              <el-tag size="small" type="info" class="tag-sm">{{ sub.model_type }}</el-tag>
              <el-tag
                v-if="activeSession && activeSession.current_submodel_id === sub.id"
                size="small"
                type="warning"
                class="tag-sm"
              >
                当前子模型
              </el-tag>
            </div>
            <div class="mastery-box">
              <el-tag size="small" :type="masteryTagType(masteryOf(sub.id))">{{ masteryLabel(masteryOf(sub.id)) }}</el-tag>
              <el-progress
                :percentage="Math.round(masteryOf(sub.id) * 100)"
                :stroke-width="10"
                :status="masteryOf(sub.id) >= 0.6 ? 'success' : undefined"
                class="mastery-bar"
              />
            </div>
          </div>
        </template>

        <div class="draft-layer">
          <div class="layer-title">系统初稿（脚手架，仅作提示）</div>
          <el-descriptions :column="1" size="small" border>
            <el-descriptions-item label="输入内涵">{{ draftOf(sub).input_intro || '（初稿未给出）' }}</el-descriptions-item>
            <el-descriptions-item label="输出内涵">{{ draftOf(sub).output_intro || '（初稿未给出）' }}</el-descriptions-item>
            <el-descriptions-item label="映射规律">{{ draftOf(sub).mapping_rule || '（初稿未给出）' }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="learner-layer">
          <div class="layer-title">学习者表述（由你自己总结，不必精准，自己能懂即可；随渐构进行不断更新）</div>
          <el-form label-position="top" size="small">
            <el-form-item label="输入内涵的表述">
              <el-input
                v-model="formMap[sub.id].input_intro"
                type="textarea"
                :rows="2"
                placeholder="用自己的话总结：满足什么条件才属于该输入概念？"
              />
            </el-form-item>
            <el-form-item label="输出内涵的表述">
              <el-input
                v-model="formMap[sub.id].output_intro"
                type="textarea"
                :rows="2"
                placeholder="用自己的话总结：输出概念是什么？与哪些负概念区分？"
              />
            </el-form-item>
            <el-form-item label="映射规律的表述">
              <el-input
                v-model="formMap[sub.id].mapping_rule"
                type="textarea"
                :rows="2"
                placeholder="用自己的话总结：输入如何推断输出？"
              />
            </el-form-item>
            <el-button
              type="primary"
              size="small"
              :loading="savingId === sub.id"
              @click="onSaveFormulation(sub)"
            >
              保存我的表述
            </el-button>
            <span v-if="learnerUpdatedAt(sub.id)" class="muted saved-at">
              上次更新：{{ learnerUpdatedAt(sub.id) }}
            </span>
          </el-form>
        </div>
      </el-card>
    </div>

    <!-- 渐构段落视图 -->
    <el-card v-else class="block" shadow="never">
      <template #header>
        <span>渐构段落：{{ knowledgeName }}</span>
        <span class="muted tag">本质在要素与关系，载体不重要；一个段落是一个学习材料</span>
      </template>
      <p class="muted">
        系统初稿 + 你的学习者表述（已填写时优先按你的表述）+ 当前材料的渐构段落呈现。
      </p>
      <JianggouList :items="paragraphItems" empty-text="暂无段落，请先生成初稿靶图" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import JianggouList from '../../components/JianggouList.vue'
import { runPipeline } from '../../api/pipeline'
import { getKnowledgeStructure, getSession, saveFormulation } from '../../api/learning'
import {
  JG_STYLES,
  graphToJianggou,
  systemDraftFromSubmodel,
  type JgParagraph,
  type SystemDraft,
} from '../../utils/jianggou'

const route = useRoute()
const groups = ref<any[]>([])
const selectedKnowledge = ref('')
const viewMode = ref<'graph' | 'paragraph'>('graph')
const generating = ref(false)
const savingId = ref('')
const localGraph = ref<any>(null)
const localMaterials = ref<any[]>([])
const activeSession = ref<any>(null)

interface FormState {
  input_intro: string
  output_intro: string
  mapping_rule: string
}
const formMap = reactive<Record<string, FormState>>({})

const legendStyles = Object.values(JG_STYLES)

const currentGroup = computed(() => groups.value.find((g) => g.knowledge === selectedKnowledge.value) || null)
const knowledgeName = computed(() => selectedKnowledge.value || '')

const graph = computed<any>(() => {
  if (localGraph.value) return localGraph.value
  const g = currentGroup.value?.source_graph
  return g && Array.isArray(g.submodels) ? g : null
})

const materials = computed<any[]>(() => {
  if (localMaterials.value.length) return localMaterials.value
  if (activeSession.value?.knowledge === knowledgeName.value) {
    return activeSession.value?.materials || []
  }
  return []
})

const submodels = computed<any[]>(() => {
  const g = graph.value
  if (!g || !Array.isArray(g.submodels)) return []
  return g.submodels
})

const paragraphItems = computed<JgParagraph[]>(() => {
  if (!graph.value) return []
  const learner: Record<string, Partial<SystemDraft>> = {}
  for (const sub of submodels.value) {
    const f = formMap[sub.id]
    if (f && (f.input_intro.trim() || f.output_intro.trim() || f.mapping_rule.trim())) {
      learner[sub.id] = { ...f }
    }
  }
  return graphToJianggou(graph.value, materials.value, learner)
})

const lastReplanText = computed(() => {
  const s = activeSession.value
  if (!s || s.knowledge !== knowledgeName.value) return ''
  const tl = s.timeline || []
  if (!tl.length) return ''
  const last = tl[tl.length - 1]
  return `第 ${last.round} 轮 · 失败类型「${last.dominant_failure || '-'}」→ ${last.action || '-'}（${last.reason || ''}）`
})

function roleLabel(role: string) {
  if (role === 'input_concept') return '输入概念'
  if (role === 'output_concept') return '输出概念'
  if (role === 'relation') return '联结模型'
  return role || '子模型'
}

function stageLabel(stage: string) {
  const map: Record<string, string> = {
    describe: '描述知识',
    evaluate: '评估学况中',
    materials: '制定材料',
    inherit: '继承模型',
    verify: '待验证',
    replan: '复诊建议',
    done: '已完成',
  }
  return map[stage] || stage || '-'
}

function rowOf(sid: string) {
  return (currentGroup.value?.submodels || []).find((r: any) => r.submodel_id === sid) || null
}

function masteryOf(sid: string) {
  const row = rowOf(sid)
  if (!row) return 0
  return Number(row.mastery_level || 0)
}

function masteryLabel(v: number) {
  if (v >= 0.6) return `已验证达标 ${(v * 100).toFixed(0)}%`
  if (v > 0) return `部分掌握 ${(v * 100).toFixed(0)}%`
  return '未验证 / 待验证'
}

function masteryTagType(v: number): 'success' | 'warning' | 'info' {
  if (v >= 0.6) return 'success'
  if (v > 0) return 'warning'
  return 'info'
}

function draftOf(sub: any): SystemDraft {
  const row = rowOf(sub.id)
  const sys = row?.formulations?.system_draft
  if (sys && (sys.input_intro || sys.output_intro || sys.mapping_rule)) return sys
  return systemDraftFromSubmodel(sub)
}

function learnerUpdatedAt(sid: string) {
  return rowOf(sid)?.formulations?.learner?.updated_at || ''
}

function initForms() {
  for (const sub of submodels.value) {
    const row = rowOf(sub.id)
    const learner = row?.formulations?.learner || {}
    formMap[sub.id] = {
      input_intro: learner.input_intro || '',
      output_intro: learner.output_intro || '',
      mapping_rule: learner.mapping_rule || '',
    }
  }
}

async function loadActiveSession() {
  const sid = localStorage.getItem('ld_active_session')
  if (!sid) {
    activeSession.value = null
    return
  }
  try {
    const data = await getSession(sid)
    activeSession.value = data.session || null
  } catch {
    activeSession.value = null
  }
}

async function loadStructure(keepSelection = false) {
  try {
    const data = await getKnowledgeStructure()
    groups.value = data.items || []
    if (!keepSelection || !selectedKnowledge.value) {
      const q = String(route.query.knowledge || '').trim()
      if (q && groups.value.some((g) => g.knowledge === q)) selectedKnowledge.value = q
      else if (!selectedKnowledge.value && groups.value.length) selectedKnowledge.value = groups.value[0].knowledge
    }
    initForms()
    await loadActiveSession()
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载知识结构失败')
  }
}

function onSelectKnowledge() {
  localGraph.value = null
  localMaterials.value = []
  initForms()
}

async function onGenerate() {
  const k = selectedKnowledge.value.trim()
  if (!k) {
    ElMessage.warning('请先选择或输入待学知识点')
    return
  }
  generating.value = true
  try {
    const res = await runPipeline(k)
    localGraph.value = res.target_graph ?? res.graph ?? null
    localMaterials.value = res.materials || []
    await loadStructure(true)
    ElMessage.success(`初稿靶图已生成（${submodels.value.length} 个子模型）`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '生成初稿靶图失败')
  } finally {
    generating.value = false
  }
}

async function onSaveFormulation(sub: any) {
  const k = knowledgeName.value
  if (!k) return
  const f = formMap[sub.id]
  if (!f) return
  savingId.value = sub.id
  try {
    await saveFormulation({
      knowledge: k,
      submodel_id: sub.id,
      input_intro: f.input_intro,
      output_intro: f.output_intro,
      mapping_rule: f.mapping_rule,
      submodel_name: sub.name,
      model_type: sub.model_type,
    })
    await loadStructure(true)
    ElMessage.success(`已保存「${sub.name || sub.id}」的学习者表述`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '保存失败')
  } finally {
    savingId.value = ''
  }
}

onMounted(() => loadStructure(false))
</script>

<style scoped>
.desc {
  color: #606266;
  line-height: 1.7;
  margin-bottom: 12px;
}
.legend {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
}
.legend-item {
  border: 1px solid;
  border-left-width: 4px;
  border-radius: 4px;
  padding: 3px 8px;
  font-size: 12px;
}
.block {
  margin-bottom: 14px;
}
.tag {
  margin-left: 8px;
}
.tag-sm {
  margin-left: 6px;
}
.loop-status {
  margin: 6px 0 0;
  font-size: 13px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.replan-alert {
  margin-top: 8px;
}
.muted {
  color: #909399;
  font-size: 13px;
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
  gap: 8px;
  align-items: center;
}
.mastery-bar {
  width: 130px;
}
.draft-layer,
.learner-layer {
  margin-top: 10px;
}
.layer-title {
  font-size: 12px;
  color: #606266;
  margin-bottom: 6px;
}
.learner-layer {
  border-top: 1px dashed #dcdfe6;
  padding-top: 10px;
}
.saved-at {
  margin-left: 10px;
}
</style>
