<template>
  <div>
    <h2>学习会话</h2>
    <p class="desc">
      按《学习观》第 34 章五步循环：描述知识（全链路）→ 评估学况（Intake + Diagnostician）→
      制定材料 → 继承模型（Coach 五阶段）→ 验证模型（Examiner）→ 复诊（Replanner）。
    </p>

    <!-- ① 目标与靶图 -->
    <el-card class="block">
      <template #header>① 待学知识点 → 靶图 / 材料（复用全链路）</template>
      <el-form inline @submit.prevent>
        <el-form-item label="知识点">
          <el-input v-model="knowledge" placeholder="如：求导法则" style="width: 240px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="pipelineLoading" @click="onRunPipeline">生成靶图与材料</el-button>
        </el-form-item>
        <el-form-item>
          <el-button @click="onLoadSample">载入示例靶图</el-button>
        </el-form-item>
      </el-form>
      <p class="muted">
        当前靶图：{{ graph ? `${graph.knowledge || graph.target || '已载入'}（子模型 ${submodels.length} 个）` : '未载入' }}；
        材料 {{ materials.length }} 条
      </p>
    </el-card>

    <!-- ② 学情采集 -->
    <el-card class="block">
      <template #header>② Intake 学情采集（LearnerProfile）</template>
      <el-input
        v-model="intakeText"
        type="textarea"
        :rows="2"
        placeholder="描述你的学习情况，如：我是零基础，想学求导法则，以前背过公式但不会用"
      />
      <div class="row">
        <el-input v-model="goalHint" placeholder="学习目标（可选）" style="width: 260px" />
        <el-button :loading="intakeLoading" @click="onIntake">采集画像</el-button>
      </div>
      <pre v-if="profile" class="json">{{ pretty(profile) }}</pre>
    </el-card>

    <!-- ③ 学况诊断 -->
    <el-card class="block">
      <template #header>③ Diagnostician 七项诊断</template>
      <div class="row">
        <el-button type="primary" :disabled="!graph" :loading="diagLoading" @click="onDiagnose">
          诊断学况
        </el-button>
        <span class="muted">依据：图谱 + 画像 + 验证反馈（如有）</span>
      </div>
      <template v-if="diagnosis">
        <p class="muted">
          建议方向：<el-tag size="small">{{ diagnosis.recommended_direction }}</el-tag>
          　摘要：{{ diagnosis.summary }}
        </p>
        <el-table :data="diagnosis.items || []" size="small" border>
          <el-table-column prop="key" label="维度" width="130" />
          <el-table-column prop="name" label="名称" width="100" />
          <el-table-column prop="verdict" label="判断" min-width="220" />
          <el-table-column prop="evidence" label="依据" min-width="200" show-overflow-tooltip />
          <el-table-column prop="severity" label="严重度" width="90" />
        </el-table>
        <div v-if="diagnosis.material_hints?.length" class="hints">
          <el-tag v-for="(h, hi) in diagnosis.material_hints" :key="hi" type="warning" class="hint-tag">
            {{ h }}
          </el-tag>
        </div>
      </template>
    </el-card>

    <!-- ④ Coach 学习执行 -->
    <el-card class="block">
      <template #header>④ Coach 五阶段学习会话（定向 → 示范 → 练习 → 变式 → 反馈，SSE）</template>
      <div class="row">
        <el-select v-model="direction" placeholder="编排方向（默认取诊断建议）" clearable style="width: 240px">
          <el-option label="bottom_up（例规编排）" value="bottom_up" />
          <el-option label="top_down（规例编排）" value="top_down" />
        </el-select>
        <el-button type="primary" :disabled="!graph" :loading="coachLoading" @click="onCoach">
          开始阶段化会话
        </el-button>
        <el-button :disabled="!stages.length || cursor <= 0" @click="cursor--">上一步</el-button>
        <el-button :disabled="!stages.length || cursor >= stages.length - 1" @click="cursor++">下一步</el-button>
        <span v-if="stages.length" class="muted">
          进度 {{ cursor + 1 }} / {{ stages.length }}
        </span>
      </div>
      <div v-if="currentStage" class="stage">
        <div class="stage-head">
          <el-tag>{{ currentStage.phase_label }}（{{ currentStage.phase }}）</el-tag>
          <b>{{ currentStage.title }}</b>
          <span class="muted">子模型：{{ currentStage.submodel_name || currentStage.submodel_id }}</span>
        </div>
        <p class="instruction">{{ currentStage.instruction }}</p>
        <div v-if="currentStage.materials?.length">
          <el-card
            v-for="(mat, mi) in currentStage.materials"
            :key="mi"
            shadow="never"
            class="mat"
          >
            <template #header>
              <el-tag size="small" type="info">{{ mat.material_type || mat.type || 'material' }}</el-tag>
              <span class="mat-title">{{ mat.title || mat.content || '' }}</span>
            </template>
            <div class="mat-body">{{ mat.content || mat.body || pretty(mat) }}</div>
          </el-card>
        </div>
        <p v-else class="muted">该阶段为引导提示（无材料），请按 instruction 执行。</p>
      </div>
    </el-card>

    <!-- ⑤ Examiner 验证 -->
    <el-card class="block">
      <template #header>⑤ Examiner 验证模型（未见情境题 + 泛化度）</template>
      <div class="row">
        <el-button type="primary" :disabled="!graph" :loading="verifyLoading" @click="onVerify">
          生成验证题
        </el-button>
        <el-button :disabled="!verification?.items?.length" :loading="verifyLoading" @click="onGrade">
          提交答案并判分
        </el-button>
      </div>
      <template v-if="verification">
        <div v-for="(item, ii) in verification.items || []" :key="item.submodel_id || ii" class="verify-item">
          <p>
            <el-tag size="small" :type="item.kind === 'learn' ? 'success' : 'warning'">{{ item.kind }}</el-tag>
            <b>{{ item.submodel_name || item.submodel_id }}</b>：{{ item.question }}
          </p>
          <el-input
            v-model="answers[item.submodel_id]"
            type="textarea"
            :rows="2"
            placeholder="你的答案（学习验证看泛化未见，不要复述定义）"
          />
          <p v-if="item.score !== null && item.score !== undefined" class="muted">
            得分：{{ item.score }}｜反馈：{{ item.feedback }}
          </p>
        </div>
        <el-descriptions :column="3" border size="small" class="block">
          <el-descriptions-item label="泛化度">{{ verification.generalization_level }}</el-descriptions-item>
          <el-descriptions-item label="均分">{{ verification.average_score ?? '-' }}</el-descriptions-item>
          <el-descriptions-item label="通过子模型">{{ (verification.passed_submodels || []).join('、') || '-' }}</el-descriptions-item>
        </el-descriptions>
      </template>
    </el-card>

    <!-- ⑥ Replanner 复诊 -->
    <el-card class="block">
      <template #header>⑥ Replanner 复诊（失败分类 → 改材料 or 重拆靶图）</template>
      <div class="row">
        <el-button type="primary" :disabled="!verification" :loading="replanLoading" @click="onReplan">
          生成复诊决策
        </el-button>
      </div>
      <pre v-if="replanResult" class="json">{{ pretty(replanResult) }}</pre>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { runPipeline } from '../../api/pipeline'
import {
  coachSession,
  diagnose,
  intake,
  replan,
  streamCoachSession,
  verify,
} from '../../api/learning'

const knowledge = ref('')
const pipelineLoading = ref(false)
const graph = ref<any>(null)
const materials = ref<any[]>([])

const intakeText = ref('')
const goalHint = ref('')
const intakeLoading = ref(false)
const profile = ref<any>(null)

const diagLoading = ref(false)
const diagnosis = ref<any>(null)

const direction = ref<string | null>(null)
const coachLoading = ref(false)
const stages = ref<any[]>([])
const cursor = ref(0)

const verifyLoading = ref(false)
const verification = ref<any>(null)
const answers = reactive<Record<string, string>>({})

const replanLoading = ref(false)
const replanResult = ref<any>(null)

const submodels = computed(() => {
  const g = graph.value
  if (!g) return []
  return g.submodels || g.sub_models || []
})

const currentStage = computed(() => stages.value[cursor.value] || null)

function pretty(v: any) {
  return JSON.stringify(v ?? null, null, 2)
}

async function onRunPipeline() {
  const k = knowledge.value.trim()
  if (!k) {
    ElMessage.warning('请输入待学知识点')
    return
  }
  pipelineLoading.value = true
  try {
    const res = await runPipeline(k)
    graph.value = res.target_graph ?? res.graph ?? null
    materials.value = res.materials || []
    if (!graph.value) {
      ElMessage.warning('靶图未生成，请查看全链路详情')
    } else {
      ElMessage.success(`靶图就绪（${submodels.value.length} 个子模型），材料 ${materials.value.length} 条`)
    }
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '全链路失败')
  } finally {
    pipelineLoading.value = false
  }
}

function onLoadSample() {
  graph.value = {
    knowledge: '求导法则',
    submodels: [
      {
        id: 'sm_1',
        name: '和差求导法则',
        type: 'relation',
        deps: [],
        upper: '求导运算可对和差逐项进行',
        lower: 'f(x)=x²+3x 的导数逐项求导',
      },
    ],
  }
  materials.value = []
  diagnosis.value = null
  verification.value = null
  replanResult.value = null
  stages.value = []
  cursor.value = 0
}

async function onIntake() {
  const text = intakeText.value.trim()
  if (!text) {
    ElMessage.warning('请输入学习情况描述')
    return
  }
  intakeLoading.value = true
  try {
    const res = await intake(text, goalHint.value, profile.value)
    profile.value = res.profile
    ElMessage.success(`画像采集完成（${res.status}）`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '采集失败')
  } finally {
    intakeLoading.value = false
  }
}

async function onDiagnose() {
  diagLoading.value = true
  try {
    diagnosis.value = await diagnose(graph.value, profile.value, verification.value)
    ElMessage.success(`诊断完成（${diagnosis.value.status}）`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '诊断失败')
  } finally {
    diagLoading.value = false
  }
}

async function onCoach() {
  coachLoading.value = true
  stages.value = []
  cursor.value = 0
  try {
    await streamCoachSession(
      graph.value,
      materials.value,
      direction.value || null,
      diagnosis.value,
      (ev) => {
        if (ev.type === 'stage' && ev.stage) {
          stages.value.push(ev.stage)
        }
      },
    )
    if (!stages.value.length) {
      // SSE 失败时退回 JSON 接口
      const res = await coachSession(graph.value, materials.value, direction.value, diagnosis.value)
      stages.value = res.stages || []
    }
    ElMessage.success(`会话计划就绪：${stages.value.length} 步`)
  } catch (e: any) {
    ElMessage.error(e?.message || '会话生成失败')
  } finally {
    coachLoading.value = false
  }
}

async function onVerify() {
  verifyLoading.value = true
  try {
    verification.value = await verify(graph.value, materials.value)
    ElMessage.success('验证题已生成')
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '出题失败')
  } finally {
    verifyLoading.value = false
  }
}

async function onGrade() {
  verifyLoading.value = true
  try {
    const payload: Record<string, string> = {}
    for (const it of verification.value?.items || []) {
      if (answers[it.submodel_id]) payload[it.submodel_id] = answers[it.submodel_id]
    }
    verification.value = await verify(graph.value, materials.value, payload)
    ElMessage.success(`判分完成：泛化度 ${verification.value.generalization_level}`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '判分失败')
  } finally {
    verifyLoading.value = false
  }
}

async function onReplan() {
  replanLoading.value = true
  try {
    replanResult.value = await replan(verification.value, diagnosis.value)
    ElMessage.success(`复诊建议：${replanResult.value.action}`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '复诊失败')
  } finally {
    replanLoading.value = false
  }
}
</script>

<style scoped>
.desc {
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.6;
}
.block {
  margin-bottom: 16px;
}
.row {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-top: 10px;
  flex-wrap: wrap;
}
.muted {
  color: #909399;
  font-size: 13px;
}
.json {
  margin: 10px 0 0;
  white-space: pre-wrap;
  font-size: 12px;
  max-height: 260px;
  overflow: auto;
  background: #fafafa;
  padding: 8px;
  border-radius: 4px;
}
.hints {
  margin-top: 10px;
}
.hint-tag {
  margin: 4px 6px 0 0;
  white-space: normal;
  height: auto;
}
.stage {
  margin-top: 14px;
  border: 1px solid #e4e7ed;
  border-radius: 6px;
  padding: 12px;
  background: #fafcff;
}
.stage-head {
  display: flex;
  gap: 10px;
  align-items: center;
}
.instruction {
  color: #606266;
  font-size: 13px;
  line-height: 1.6;
}
.mat {
  margin-bottom: 8px;
}
.mat-title {
  margin-left: 8px;
}
.mat-body {
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.6;
}
.verify-item {
  margin-top: 12px;
}
</style>
