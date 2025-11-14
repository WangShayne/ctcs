<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { ElMessage } from "element-plus";
import {
  fetchProjectSummaries,
  fetchProjectDocuments,
  uploadProjectDocument,
  generateProjectTestDoc,
  type ProjectDocument,
  type ProjectSummary
} from "@/api/projectDocs";

const summaries = ref<ProjectSummary[]>([]);
const documents = ref<ProjectDocument[]>([]);
const selectedProject = ref("A");
const loadingDocs = ref(false);
const loadingSummary = ref(false);
const uploading = ref(false);
const generating = ref(false);
const uploadDocType = ref("design_spec");
const selectedFile = ref<File | null>(null);

const docTypeOptions = [
  { value: "design_spec", label: "设计需求" },
  { value: "protocol", label: "通讯协议" },
  { value: "functional_spec", label: "功能规范" },
  { value: "test_map", label: "测试思维导图" },
  { value: "test_doc", label: "测试文档" }
];

const currentSummary = computed(() =>
  summaries.value.find(item => item.project === selectedProject.value)
);

const loadSummaries = async () => {
  loadingSummary.value = true;
  try {
    const response = await fetchProjectSummaries();
    summaries.value = response.projects.length
      ? response.projects
      : [
          {
            project: "A",
            total_documents: 0,
            doc_type_breakdown: {}
          }
        ];
    if (!summaries.value.some(item => item.project === selectedProject.value)) {
      selectedProject.value = summaries.value[0].project;
    }
  } catch (error) {
    console.error(error);
    ElMessage.error("获取项目概览失败");
  } finally {
    loadingSummary.value = false;
  }
};

const loadDocuments = async () => {
  loadingDocs.value = true;
  try {
    const response = await fetchProjectDocuments(selectedProject.value);
    documents.value = response.documents;
  } catch (error) {
    console.error(error);
    ElMessage.error("读取文档列表失败");
  } finally {
    loadingDocs.value = false;
  }
};

const handleProjectChange = () => {
  loadDocuments();
};

const handleFileChange = (event: Event) => {
  const target = event.target as HTMLInputElement;
  if (target.files?.length) {
    selectedFile.value = target.files[0];
  }
};

const handleUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning("请选择要上传的文件");
    return;
  }
  uploading.value = true;
  try {
    await uploadProjectDocument(selectedProject.value, uploadDocType.value, selectedFile.value);
    selectedFile.value = null;
    (document.getElementById("doc-upload-input") as HTMLInputElement).value = "";
    ElMessage.success("上传成功");
    await Promise.all([loadDocuments(), loadSummaries()]);
  } catch (error) {
    console.error(error);
    ElMessage.error("上传失败");
  } finally {
    uploading.value = false;
  }
};

const handleGenerate = async () => {
  generating.value = true;
  try {
    const response = await generateProjectTestDoc(selectedProject.value);
    ElMessage.success(response.rag_status || "已生成测试文档");
    await Promise.all([loadDocuments(), loadSummaries()]);
  } catch (error) {
    console.error(error);
    const message =
      error instanceof Error ? error.message : "生成测试文档失败，请检查项目是否已有文档";
    ElMessage.error(message);
  } finally {
    generating.value = false;
  }
};

const formatSize = (bytes: number) => {
  if (!bytes) return "0 B";
  const sizes = ["B", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
};

const formatDate = (value: string) => new Date(value).toLocaleString();

onMounted(async () => {
  await loadSummaries();
  await loadDocuments();
});
</script>

<template>
  <div class="platform-page">
    <el-card class="panel">
      <template #header>
        <div class="panel-header">
          <div>
            <h2>RAG 数据管理</h2>
            <p>对不同项目的需求、协议、思维导图等文档进行归档，并通过 RAG-Anything 自动生成测试文档。</p>
          </div>
          <div class="header-actions">
            <el-select v-model="selectedProject" style="width: 160px" @change="handleProjectChange">
              <el-option
                v-for="project in summaries"
                :key="project.project"
                :label="project.project"
                :value="project.project"
              />
            </el-select>
            <el-button type="primary" :loading="generating" @click="handleGenerate">
              生成测试文档
            </el-button>
          </div>
        </div>
      </template>

      <el-row :gutter="12" class="stats-row">
        <el-col :sm="12" :md="6" v-for="item in docTypeOptions" :key="item.value">
          <el-card shadow="hover">
            <div class="stat-value">
              {{ currentSummary?.doc_type_breakdown?.[item.value] || 0 }}
            </div>
            <p class="stat-label">{{ item.label }}</p>
          </el-card>
        </el-col>
      </el-row>

      <div class="uploader">
        <el-select v-model="uploadDocType" placeholder="文档类型" style="width: 200px">
          <el-option v-for="item in docTypeOptions" :key="item.value" :label="item.label" :value="item.value" />
        </el-select>
        <input id="doc-upload-input" type="file" @change="handleFileChange" />
        <el-button type="primary" :loading="uploading" @click="handleUpload">上传</el-button>
      </div>

      <el-table :data="documents" v-loading="loadingDocs" border>
        <el-table-column prop="doc_type" label="类型" width="140">
          <template #default="{ row }">
            <el-tag :type="row.doc_type === 'test_doc' ? 'success' : 'info'">
              {{ docTypeOptions.find(item => item.value === row.doc_type)?.label || row.doc_type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="filename" label="文件名" min-width="240" />
        <el-table-column prop="size" label="大小" width="120">
          <template #default="{ row }">{{ formatSize(row.size) }}</template>
        </el-table-column>
        <el-table-column prop="uploaded_at" label="上传时间" width="200">
          <template #default="{ row }">{{ formatDate(row.uploaded_at) }}</template>
        </el-table-column>
        <el-table-column label="状态" width="150">
          <template #default="{ row }">
            <el-tag :type="row.is_generated ? 'success' : 'info'">
              {{ row.is_generated ? 'AI 生成' : '上传' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-card class="panel">
      <template #header>
        <h3>治理 Checklist</h3>
      </template>
      <el-alert
        title="所有上传文档都会自动归档在项目目录中，并可由 RAG-Anything 进行批量处理以生成新的测试文档。"
        type="info"
        show-icon
      />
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

.panel-header h2 {
  margin: 0;
}

.panel-header p {
  margin: 0.375rem 0 0;
  color: #667085;
}

.header-actions {
  display: flex;
  gap: 0.75rem;
  align-items: center;
}

.stats-row {
  margin-bottom: 1rem;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 600;
  text-align: center;
}

.stat-label {
  text-align: center;
  margin: 0;
  color: #8a92a6;
}

.uploader {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  margin-bottom: 1rem;
}

input[type="file"] {
  border: 1px dashed #dcdfe6;
  padding: 0.3rem;
  flex: 1;
}
</style>
