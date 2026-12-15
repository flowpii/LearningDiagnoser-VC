<template>
  <div>
    <h2>学习诊断首页</h2>
    <p class="desc">
      学诊把《学习观》第 34 章「描述知识 → 评估学况 → 制定材料 → 继承模型 → 验证模型」落成多智能体流水线。
    </p>
    <el-row :gutter="16">
      <el-col :span="8">
        <el-card shadow="hover" class="entry" @click="$router.push('/chat')">
          <h3>AI 学诊助手</h3>
          <p>自然语言对话：自动意图路由，一键走「拆靶图 → 配材料 → 语义评审」全链路（SSE 流式）。</p>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="entry" @click="$router.push('/pipeline')">
          <h3>全链路</h3>
          <p>输入待学知识点，直接跑 Architect → MaterialSmith → Critic 并落库，查看历史运行。</p>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="entry" @click="$router.push('/learning')">
          <h3>学习会话</h3>
          <p>材料集 → Coach 五阶段阶段化会话（定向 → 示范 → 练习 → 变式 → 反馈）。</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts"></script>

<style scoped>
.desc {
  color: #606266;
  margin-bottom: 18px;
}
.entry {
  cursor: pointer;
  min-height: 130px;
}
.entry h3 {
  margin: 0 0 8px;
}
.entry p {
  color: #909399;
  font-size: 13px;
  line-height: 1.6;
}
</style>
