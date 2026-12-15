<template>
  <div class="loop-timeline">
    <div class="panel-head">循环时间线（再诊断看得见）</div>
    <el-empty
      v-if="!timeline.length"
      description="暂无复诊回环记录（验证失败并复诊后显示每轮验证报告 → 失败类型 → 改方）"
      :image-size="56"
    />
    <el-timeline v-else>
      <el-timeline-item
        v-for="(t, ti) in timeline"
        :key="ti"
        :timestamp="`第 ${t.round} 轮`"
        :type="t.action === 'continue' && t.next_step === 'done' ? 'success' : 'warning'"
      >
        <div>
          <b>验证报告</b>：泛化度 {{ verificationLevelLabel(t.generalization_level) }}；
          失败子模型 {{ (t.failed_submodels || []).join('、') || '—' }}
        </div>
        <div><b>失败类型（原词）</b>：{{ failureLabelOf(t.dominant_failure) }}</div>
        <div>
          <b>改方</b>：{{ actionLabel(t.action) }}（{{ t.strategy || '-' }}）→
          <b class="transition-inline">转场：{{ transitionOf(t.action, t.next_step) }}</b>
          <span v-if="t.reason" class="muted">｜{{ t.reason }}</span>
        </div>
      </el-timeline-item>
    </el-timeline>
  </div>
</template>

<script setup lang="ts">
import {
  actionLabel,
  failureLabelOf,
  transitionOf,
  verificationLevelLabel,
} from '../../utils/learningEvents'

defineProps<{ timeline: any[] }>()
</script>

<style scoped>
.panel-head {
  font-weight: 600;
  margin-bottom: 8px;
}
.transition-inline {
  color: #409eff;
}
.muted {
  color: #909399;
  font-size: 12px;
}
</style>
