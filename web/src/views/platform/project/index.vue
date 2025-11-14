<script setup lang="ts">
import { ref, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import {
  fetchProjectSummaries,
  createProject,
  deleteProject,
  type ProjectSummary
} from "@/api/projectDocs";

const projects = ref<ProjectSummary[]>([]);
const loading = ref(false);
const creating = ref(false);
const formVisible = ref(false);
const form = ref({ code: "", name: "", description: "" });

const loadProjects = async () => {
  loading.value = true;
  try {
    const response = await fetchProjectSummaries();
    projects.value = response.projects;
  } catch (error) {
    console.error(error);
    ElMessage.error("加载项目列表失败");
  } finally {
    loading.value = false;
  }
};

const resetForm = () => {
  form.value = { code: "", name: "", description: "" };
};

const handleCreate = async () => {
  if (!form.value.code || !form.value.name) {
    ElMessage.warning("请填写项目编码和名称");
    return;
  }
  creating.value = true;
  try {
    await createProject({
      code: form.value.code,
      name: form.value.name,
      description: form.value.description || undefined
    });
    ElMessage.success("项目创建成功");
    formVisible.value = false;
    resetForm();
    loadProjects();
  } catch (error) {
    console.error(error);
    ElMessage.error("创建项目失败，可能编码已存在");
  } finally {
    creating.value = false;
  }
};

const handleDelete = async (code: string) => {
  await ElMessageBox.confirm(`确定删除项目 ${code} ? 此操作不可恢复。`, "警告", {
    type: "warning"
  });
  await deleteProject(code);
  ElMessage.success("已删除项目");
  loadProjects();
};

const formatBreakdown = (summary: ProjectSummary) =>
  Object.entries(summary.doc_type_breakdown || {})
    .map(([key, value]) => `${key}: ${value}`)
    .join(" / ") || "暂无数据";

onMounted(() => {
  loadProjects();
});
</script>

<template>
  <div class="platform-page">
    <el-card class="panel">
      <template #header>
        <div class="panel-header">
          <div>
            <h2>项目管理</h2>
            <p>维护项目列表，并与 RAG 文档仓库关联。</p>
          </div>
          <el-button type="primary" @click="formVisible = true">新增项目</el-button>
        </div>
      </template>

      <el-table :data="projects" v-loading="loading" border>
        <el-table-column prop="project" label="项目编码" width="150" />
        <el-table-column prop="name" label="项目名称" min-width="200" />
        <el-table-column prop="description" label="描述" min-width="220" />
        <el-table-column label="文档统计" min-width="200">
          <template #default="{ row }">
            <div class="doc-breakdown">
              <el-tag type="success" size="small">总数 {{ row.total_documents }}</el-tag>
              <span>{{ formatBreakdown(row) }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="160">
          <template #default="{ row }">
            <el-button type="danger" plain size="small" @click="handleDelete(row.project)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="formVisible" title="新增项目" width="420px" @close="resetForm">
      <el-form label-width="100px">
        <el-form-item label="项目编码">
          <el-input v-model="form.code" placeholder="例如 A" maxlength="10" />
        </el-form-item>
        <el-form-item label="项目名称">
          <el-input v-model="form.name" placeholder="A 项目的正式名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input type="textarea" v-model="form.description" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="formVisible = false">取消</el-button>
        <el-button type="primary" :loading="creating" @click="handleCreate">保存</el-button>
      </template>
    </el-dialog>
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
  align-items: center;
  justify-content: space-between;
}

.panel-header h2 {
  margin: 0;
}

.doc-breakdown {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}
</style>
