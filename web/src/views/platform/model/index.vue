<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage } from "element-plus";
import {
  fetchAIProviders,
  setPrimaryAIProvider,
  updateAIProvider,
  type AIProvider
} from "@/api/ai";

type ProviderRow = AIProvider & {
  editBaseUrl: string;
  editApiKey: string;
};

const loading = ref(false);
const providers = ref<ProviderRow[]>([]);
const savingId = ref<number | null>(null);
const defaultingId = ref<number | null>(null);

const governanceChecklist = [
  "支持多模型路由与自动降级策略",
  "可视化配额告警并推送到中台通知中心",
  "数据脱敏与审计日志默认开启",
  "与后端 RAG 服务共享统一密钥管理"
];

const loadProviders = async () => {
  loading.value = true;
  try {
    const response = await fetchAIProviders();
    providers.value = response.providers.map(provider => ({
      ...provider,
      editBaseUrl: provider.base_url,
      editApiKey: ""
    }));
  } catch (error) {
    console.error(error);
    ElMessage.error("获取模型列表失败");
  } finally {
    loading.value = false;
  }
};

const handleSave = async (row: ProviderRow) => {
  const payload: { base_url?: string; api_key?: string } = {};
  if (row.editBaseUrl && row.editBaseUrl !== row.base_url) {
    payload.base_url = row.editBaseUrl;
  }
  if (row.editApiKey) {
    payload.api_key = row.editApiKey;
  }

  if (!Object.keys(payload).length) {
    ElMessage.info("请修改基础 URL 或输入新的 API Key 再保存");
    return;
  }

  try {
    savingId.value = row.id;
    const updated = await updateAIProvider(row.id, payload);
    row.base_url = updated.base_url;
    row.editBaseUrl = updated.base_url;
    row.masked_api_key = updated.masked_api_key;
    row.api_key_set = updated.api_key_set;
    row.editApiKey = "";
    row.is_primary = updated.is_primary;
    ElMessage.success(`已更新 ${row.name}`);
  } catch (error) {
    console.error(error);
    ElMessage.error("保存失败，请检查 URL 或 API Key");
  } finally {
    savingId.value = null;
  }
};

const handleSetDefault = async (row: ProviderRow) => {
  try {
    defaultingId.value = row.id;
    await setPrimaryAIProvider(row.id);
    providers.value.forEach(provider => {
      provider.is_primary = provider.id === row.id;
    });
    ElMessage.success(`${row.name} 已设为默认 AI`);
  } catch (error) {
    console.error(error);
    ElMessage.error("设置默认失败");
  } finally {
    defaultingId.value = null;
  }
};

onMounted(() => {
  loadProviders();
});
</script>

<template>
  <div class="platform-page">
    <el-card class="panel">
      <template #header>
        <div class="panel-header">
          <div>
            <h2>大模型接入配置</h2>
            <p>从后端获取的模型供应商列表，可配置 Base URL、API Key，并指定默认 AI。</p>
          </div>
          <el-tag type="success">共 {{ providers.length }} 个供应商</el-tag>
        </div>
      </template>

      <el-table :data="providers" border v-loading="loading">
        <el-table-column label="模型/版本" min-width="220">
          <template #default="{ row }">
            <div class="provider-name">
              <span>{{ row.name }}</span>
              <el-tag v-if="row.is_primary" type="success" size="small">默认</el-tag>
            </div>
            <p class="provider-desc">{{ row.description }}</p>
          </template>
        </el-table-column>
        <el-table-column label="基础 URL" min-width="240">
          <template #default="{ row }">
            <el-input v-model="row.editBaseUrl" placeholder="https://api.example.com" />
          </template>
        </el-table-column>
        <el-table-column label="API Key" min-width="220">
          <template #default="{ row }">
            <el-input
              v-model="row.editApiKey"
              placeholder="输入新的 API Key"
              show-password
            />
            <small v-if="row.api_key_set && !row.editApiKey" class="hint">
              当前：{{ row.masked_api_key || "已配置" }}
            </small>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button
              type="primary"
              size="small"
              :loading="savingId === row.id"
              @click="handleSave(row)"
            >
              保存配置
            </el-button>
            <el-button
              size="small"
              :type="row.is_primary ? 'success' : 'default'"
              plain
              :disabled="row.is_primary"
              :loading="defaultingId === row.id"
              @click="handleSetDefault(row)"
            >
              {{ row.is_primary ? '当前默认' : '设为默认' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="panel">
      <template #header>
        <div class="panel-header">
          <h3>治理 Checklist</h3>
        </div>
      </template>
      <el-timeline>
        <el-timeline-item v-for="item in governanceChecklist" :key="item" type="primary">
          {{ item }}
        </el-timeline-item>
      </el-timeline>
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
  gap: 1rem;
}

.panel-header h2,
.panel-header h3 {
  margin: 0;
}

.panel-header p {
  margin: 0.375rem 0 0;
  color: #667085;
}

.provider-name {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 600;
}

.provider-desc {
  margin: 0.2rem 0 0;
  color: #8a92a6;
  font-size: 0.85rem;
}

.hint {
  display: block;
  margin-top: 0.25rem;
  color: #98a2b3;
  font-size: 12px;
}
</style>
