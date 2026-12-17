<template>
  <div class="mat-card">
    <div class="mat-head">
      <div class="mat-title">
        <span class="step-badge">制定材料</span>
        <b>学习材料包 · {{ knowledge }}</b>
      </div>
      <div class="mat-chips">
        <span class="ld-chip knowledge">{{ materials.length }} 条材料</span>
        <span class="ld-chip" :class="passed ? 'upper' : 'lower'">
          六维评审 {{ passed ? '通过' : '未通过' }}
        </span>
        <span v-if="degradedCount" class="ld-chip transfer">模板兜底 {{ degradedCount }}</span>
      </div>
    </div>

    <div class="mat-rule">
      <span class="jg-dot d">#d 上料</span>
      <span class="jg-dot e">#e 下料 / 正负例</span>
      <span class="jg-dot t">#t 对比例组</span>
      <span class="jg-dot v">#v 验证材料</span>
      <span class="mat-rule-note">按模型（子模型）分开组织，避免 A 的例子和 B 的例子混在一起</span>
    </div>

    <div v-if="groups.length" class="mat-groups">
      <div v-for="g in groups" :key="g.id" class="mat-group">
        <div class="mat-group-head">
          <span class="submodel-name">{{ g.name }}</span>
          <span class="submodel-id">{{ g.id }}</span>
          <span class="ld-chip custom">{{ g.modelLabel }}</span>
          <span class="ld-muted">{{ g.items.length }} 条</span>
        </div>
        <JianggouList :items="g.paragraphs" />
      </div>
    </div>
    <div v-else class="mat-empty">尚未生成学习材料。</div>

    <div v-if="criticIssues.length" class="mat-issues">
      <div class="issues-title">评审意见（{{ criticIssues.length }}）</div>
      <div v-for="(it, i) in criticIssues.slice(0, 4)" :key="i" class="issue-row">
        <span class="ld-chip lower">{{ it.rule || it.code || 'C' }}</span>
        <span>{{ it.message || it.detail || '' }}</span>
      </div>
    </div>
    <div v-if="hints.length" class="mat-hints">
      <span class="hints-label">材料对治提示：</span>
      <span v-for="(h, i) in hints" :key="i" class="hint-item">{{ h }}</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import JianggouList from '../JianggouList.vue'
import { materialsToJianggou } from '../../utils/jianggou'

const props = withDefaults(
  defineProps<{
    knowledge?: string
    materials?: any[]
    critic?: any
    graph?: any
    degradedCount?: number
    hints?: string[]
  }>(),
  { knowledge: '', materials: () => [], critic: {}, graph: null, degradedCount: 0, hints: () => [] },
)

const materials = computed(() => (Array.isArray(props.materials) ? props.materials : []))
const passed = computed(() => Boolean(props.critic?.passed))
const criticIssues = computed<any[]>(() =>
  Array.isArray(props.critic?.issues) ? props.critic.issues : [],
)

const groups = computed(() => {
  const submodels: any[] = Array.isArray(props.graph?.submodels) ? props.graph.submodels : []
  const known = new Map(submodels.map((s) => [String(s.id), s]))
  const grouped = new Map<string, any[]>()
  for (const m of materials.value) {
    const sid = String(m?.submodel_id || '未分组')
    if (!grouped.has(sid)) grouped.set(sid, [])
    grouped.get(sid)!.push(m)
  }
  const ids = [...submodels.map((s) => String(s.id)), ...grouped.keys()].filter(
    (id, i, arr) => arr.indexOf(id) === i && (grouped.has(id) || known.has(id)),
  )
  return ids
    .filter((id) => grouped.has(id))
    .map((id) => {
      const sub = known.get(id)
      const items = grouped.get(id) || []
      return {
        id,
        name: sub?.name || items[0]?.submodel_name || id,
        modelLabel: sub?.model_type === 'associative' ? '联结模型' : '判别模型',
        items,
        paragraphs: materialsToJianggou(items),
      }
    })
})
</script>

<style scoped>
.mat-card {
  border: 1px solid #f0dcb8;
  border-radius: 12px;
  background: #fff;
  padding: 12px 14px;
  margin-top: 8px;
}
.mat-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.mat-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--ld-ink);
}
.step-badge {
  font-size: 11px;
  font-weight: 700;
  color: #fff;
  background: var(--ld-transfer);
  border-radius: 5px;
  padding: 1px 7px;
}
.mat-chips {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.mat-rule {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  align-items: center;
  margin: 9px 0;
  font-size: 11px;
}
.jg-dot {
  padding: 1px 6px;
  border-radius: 4px;
  font-weight: 600;
}
.jg-dot.d {
  color: var(--ld-upper);
  background: var(--ld-upper-bg);
}
.jg-dot.e {
  color: var(--ld-lower);
  background: var(--ld-lower-bg);
}
.jg-dot.t {
  color: var(--ld-transfer);
  background: var(--ld-transfer-bg);
}
.jg-dot.v {
  color: var(--ld-verify);
  background: var(--ld-verify-bg);
}
.mat-rule-note {
  color: var(--ld-faint);
}
.mat-groups {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.mat-group {
  border: 1px solid var(--ld-line-soft);
  border-radius: 10px;
  padding: 9px 10px;
  background: #fcfcfd;
}
.mat-group-head {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.submodel-name {
  font-size: 13px;
  font-weight: 700;
  color: var(--ld-ink);
}
.submodel-id {
  font-family: 'Consolas', monospace;
  font-size: 11px;
  color: var(--ld-faint);
}
.mat-empty {
  font-size: 12px;
  color: var(--ld-muted);
}
.mat-issues {
  margin-top: 9px;
  padding: 8px 10px;
  background: var(--ld-lower-bg);
  border-radius: 8px;
}
.issues-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-lower);
  margin-bottom: 4px;
}
.issue-row {
  display: flex;
  gap: 6px;
  font-size: 12px;
  color: #7a4b4b;
  line-height: 1.55;
  padding: 1px 0;
}
.mat-hints {
  margin-top: 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  align-items: center;
}
.hints-label {
  font-size: 11px;
  font-weight: 700;
  color: var(--ld-muted);
}
.hint-item {
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 5px;
  background: var(--ld-transfer-bg);
  color: var(--ld-transfer);
}
</style>
