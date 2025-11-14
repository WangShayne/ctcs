import { http } from "@/utils/http";

export type AIProvider = {
  id: number;
  name: string;
  description: string;
  base_url: string;
  is_primary: boolean;
  api_key_set: boolean;
  masked_api_key?: string | null;
};

export type AIProviderListResponse = {
  providers: AIProvider[];
};

export type AIProviderUpdatePayload = {
  base_url?: string;
  api_key?: string;
};

export const fetchAIProviders = () =>
  http.get<AIProviderListResponse>("/api/ai/providers");

export const updateAIProvider = (id: number, data: AIProviderUpdatePayload) =>
  http.request<AIProvider>("put", `/api/ai/providers/${id}`, { data });

export const setPrimaryAIProvider = (id: number) =>
  http.request<AIProvider>("post", `/api/ai/providers/${id}/primary`);
