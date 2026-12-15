<template>
  <div>
    <h2>学诊工作台</h2>
    <p class="desc">
      工作台入口：有进行中的知识渐构则直接列出继续（断点续学，恢复子模型 + 阶段游标）；没有则从新建引导开始。
    </p>

    <el-card class="primary" shadow="hover">
      <template #header>
        <div class="card-head">
          <span>{{ ongoingSessions.length ? '进行中的知识渐构' : '开始新的知识渐构' }}</span>
          <el-tag v-if="ongoingSessions.length" size="small" type="warning">
            {{ ongoingSessions.length }} 个进行中
          </el-tag>
        </div>
      </template>

      <!-- 有进行中会话：列会话（GET /sessions） -->
      <template v-if="ongoingSessions.length">
        <div
          v-for="s in ongoingSessions"
          :key="s.session_id"
          class="session-item"
          @click="resume(s.session_id)"
        >
          <div class="session-main">
            <div class="knowledge">{{ s.knowledge }}</div>
            <div class="muted">
              断点：{{ stageLabel(s.stage) }} · 第 {{ s.round || 1 }} 轮
              <template v-if="s.updated_at"> · {{ formatTime(s.updated_at) }}</template>
            </div>
          </div>
          <el-button type="primary" size="small" @click.stop="resume(s.session_id)">继续学习</el-button>
        </div>

        <el-collapse class="new-collapse">
          <el-collapse-item title="开始新的知识渐构" name="new">
            <div class="start-row">
              <el-input
                v-model="knowledge"
                placeholder="如：求导法则"
                style="width: 280px"
                @keydown.enter="onStart"
              />
              <el-button type="primary" :loading="starting" :disabled="!knowledge.trim()" @click="onStart">
                开始学习
              </el-button>
            </div>
            <p class="muted small">「我想学…」这类口语也可以，系统会自动清洗知识点本体（如「求导法则」）。</p>
          </el-collapse-item>
        </el-collapse>
      </template>

      <!-- 无进行中会话：新建引导 -->
      <template v-else>
        <p class="muted">
          还没有进行中的知识渐构。输入一个待学知识点，开始第一次知识渐构
          （拆初稿靶图 → 评估学况 → 制定材料 → 继承模型 → 验证模型）。
        </p>
        <div class="start-row">
          <el-input
            v-model="knowledge"
            placeholder="如：求导法则"
            style="width: 280px"
            @keydown.enter="onStart"
          />
          <el-button type="primary" :loading="starting" :disabled="!knowledge.trim()" @click="onStart">
            开始学习
          </el-button>
        </div>
        <p class="muted small">「我想学…」这类口语也可以，系统会自动清洗知识点本体（如「求导法则」）。</p>
      </template>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { listSessions, startSession } from '../api/learning'

const router = useRouter()
const knowledge = ref('')
const starting = ref(false)
const sessions = ref<any[]>([])

// 进行中 = 阶段尚未到 done
const ongoingSessions = computed(() => sessions.value.filter((s) => s.stage !== 'done'))

const STAGE_LABELS: Record<string, string> = {
  describe: '描述知识',
  evaluate: '评估学况',
  materials: '制定材料',
  inherit: '继承模型',
  verify: '待验证',
  replan: '复诊',
  done: '已完成',
}

function stageLabel(stage?: string) {
  return STAGE_LABELS[stage || ''] || stage || '-'
}

function formatTime(t?: string) {
  if (!t) return ''
  return String(t).replace('T', ' ').slice(0, 16)
}

async function loadSessions() {
  try {
    const data = await listSessions(50)
    sessions.value = data.items || []
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '加载知识渐构失败')
  }
}

function resume(sessionId: string) {
  localStorage.setItem('ld_active_session', sessionId)
  router.push(`/learning?session=${sessionId}`)
}

async function onStart() {
  const k = knowledge.value.trim()
  if (!k || starting.value) return
  starting.value = true
  try {
    const res = await startSession({ knowledge: k })
    const sid = res.session.session_id
    localStorage.setItem('ld_active_session', sid)
    ElMessage.success(`已开始知识渐构：${res.session.knowledge}`)
    await router.push(`/learning?session=${sid}`)
  } catch (e: any) {
    ElMessage.error(e?.response?.data?.detail || '开始知识渐构失败')
  } finally {
    starting.value = false
  }
}

onMounted(loadSessions)
</script>

<style scoped>
.desc {
  color: #606266;
  margin-bottom: 16px;
  line-height: 1.6;
}
.primary {
  margin-bottom: 16px;
}
.card-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.session-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 10px 12px;
  margin-bottom: 8px;
  cursor: pointer;
  transition: border-color 0.2s;
}
.session-item:hover {
  border-color: #409eff;
}
.knowledge {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 4px;
}
.muted {
  color: #909399;
  font-size: 13px;
}
.small {
  margin-top: 8px;
}
.start-row {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-top: 12px;
  flex-wrap: wrap;
}
.new-collapse {
  margin-top: 12px;
}
</style>
