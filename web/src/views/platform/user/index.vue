<script setup lang="ts">
const roles = [
  { name: "平台管理员", scopes: "全局配置、审计、用户管理" },
  { name: "业务测试负责人", scopes: "RAG 数据集、用例编排" },
  { name: "访客", scopes: "只读仪表盘" }
];

const operations = [
  "批量导入组织架构并同步至权限中心",
  "SAML / OAuth 单点登录映射角色",
  "安全策略（2FA、密码过期、IP 白名单）",
  "行为审计日志可回溯 180 天"
];
</script>

<template>
  <div class="platform-page">
    <el-card class="panel">
      <template #header>
        <div class="panel-header">
          <div>
            <h2>用户与角色矩阵</h2>
            <p>结合组织架构与细粒度权限的统一管控。</p>
          </div>
          <el-button type="primary">新增角色</el-button>
        </div>
      </template>

      <el-descriptions :column="3" border>
        <el-descriptions-item v-for="role in roles" :key="role.name" :label="role.name">
          {{ role.scopes }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-card class="panel">
      <template #header>
        <h3>安全运营清单</h3>
      </template>
      <el-row :gutter="16">
        <el-col v-for="item in operations" :key="item" :md="12" :sm="24">
          <el-result icon="success" title="就绪">
            <template #sub-title>
              <span>{{ item }}</span>
            </template>
          </el-result>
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
</style>
