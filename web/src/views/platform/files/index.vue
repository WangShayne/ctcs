<script setup lang="ts">
const steps = [
  {
    title: "文件上传",
    detail: "支持 PDF、DOCX、Markdown、结构化 CSV，调用后端 RAG 清洗链。"
  },
  {
    title: "预处理",
    detail: "统一分块策略 + 元数据抽取，自动写入 RAG 数据仓。"
  },
  {
    title: "质检回放",
    detail: "随机抽样 diff 与 Embedding 召回率验证。"
  },
  {
    title: "发布",
    detail: "与测试用例及大模型策略绑定，提供灰度/回滚。"
  }
];
</script>

<template>
  <div class="platform-page">
    <el-card class="panel">
      <template #header>
        <div class="panel-header">
          <div>
            <h2>文件管理流程</h2>
            <p>中台统一处理所有进入 RAG 管道的文件资产。</p>
          </div>
          <el-button type="primary">上传文档</el-button>
        </div>
      </template>

      <el-steps :space="150" direction="vertical">
        <el-step v-for="step in steps" :key="step.title" :title="step.title">
          <template #description>
            <p class="step-detail">{{ step.detail }}</p>
          </template>
        </el-step>
      </el-steps>
    </el-card>

    <el-card class="panel">
      <template #header>
        <h3>最新上传统计</h3>
      </template>
      <el-row :gutter="16">
        <el-col :sm="12" :xs="24">
          <el-statistic title="本周新增文档" :value="36" />
        </el-col>
        <el-col :sm="12" :xs="24">
          <el-statistic title="等待质检" :value="5" />
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<style scoped>
.platform-page {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding: 1.5rem;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.panel-header h2 {
  margin: 0;
}

.panel-header p {
  margin: 0.375rem 0 0;
  color: #667085;
}

.step-detail {
  margin: 0.5rem 0 0;
  color: #5c6c7f;
}
</style>
