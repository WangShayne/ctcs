import { http } from "@/utils/http";

export type ProjectSummary = {
  project: string;
  name: string;
  description?: string;
  total_documents: number;
  doc_type_breakdown: Record<string, number>;
};

export type ProjectSummaryResponse = {
  projects: ProjectSummary[];
};

export type ProjectDocument = {
  id: string;
  project: string;
  doc_type: string;
  filename: string;
  size: number;
  uploaded_at: string;
  is_generated: boolean;
};

export type DocumentListResponse = {
  documents: ProjectDocument[];
};

export const fetchProjectSummaries = () =>
  http.get<ProjectSummaryResponse>("/api/projects");

export const fetchProjectDocuments = (project: string) =>
  http.get<DocumentListResponse>(`/api/projects/${project}/documents`);

export const uploadProjectDocument = (
  project: string,
  docType: string,
  file: File
) => {
  const formData = new FormData();
  formData.append("doc_type", docType);
  formData.append("file", file);
  return http.request("post", `/api/projects/${project}/documents/upload`, {
    data: formData,
    headers: {
      "Content-Type": "multipart/form-data"
    }
  });
};

export const generateProjectTestDoc = (project: string) =>
  http.request<{ document: ProjectDocument; rag_status?: string }>(
    "post",
    `/api/projects/${project}/rag/generate-test-doc`
  );

export type ProjectPayload = {
  code: string;
  name: string;
  description?: string;
};

export const createProject = (payload: ProjectPayload) =>
  http.request<{ code: string; name: string; description?: string }>(
    "post",
    "/api/projects",
    { data: payload }
  );

export const deleteProject = (code: string) =>
  http.request<void>("delete", `/api/projects/${code}`);
