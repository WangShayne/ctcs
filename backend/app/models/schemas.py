from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator
from pydantic.config import ConfigDict


class HealthResponse(BaseModel):
  status: str


class TestCase(BaseModel):
  id: int
  title: str
  description: str


class TestCaseCollection(BaseModel):
  test_cases: list[TestCase]


class RagProcessRequest(BaseModel):
  files: list[str] = Field(..., description="Absolute paths to local documents")
  output_dir: str = Field("./output", description="Directory to write processed assets")
  max_workers: int = Field(4, ge=1, le=32, description="Thread pool size for processing")
  show_progress: bool = Field(False, description="Enable verbose progress display")


class RagProcessResult(BaseModel):
  processed: int = 0
  successful_files: list[str] = Field(default_factory=list)
  failed_files: dict[str, str] = Field(default_factory=dict)


class RagProcessResponse(BaseModel):
  summary: RagProcessResult


class AIProvider(BaseModel):
  id: int
  name: str
  description: str
  base_url: HttpUrl
  is_primary: bool
  api_key_set: bool
  masked_api_key: str | None = None

  model_config = ConfigDict(from_attributes=True)


class AIProviderListResponse(BaseModel):
  providers: list[AIProvider]


class AIProviderUpdateRequest(BaseModel):
  base_url: HttpUrl | None = None
  api_key: str | None = None

  @field_validator('api_key', mode='before')
  @classmethod
  def empty_string_to_none(cls, value: str | None) -> str | None:
    if isinstance(value, str) and not value.strip():
      return None
    return value

  @field_validator('base_url', mode='before')
  @classmethod
  def blank_url_to_none(cls, value: str | None) -> str | None:
    if isinstance(value, str) and not value.strip():
      return None
    return value

  @model_validator(mode='after')
  def validate_payload(self):
    if self.base_url is None and self.api_key is None:
      raise ValueError('base_url 或 api_key 至少填写一项')
    return self


class DocumentMetadata(BaseModel):
  id: str
  project: str
  doc_type: str
  filename: str
  size: int
  uploaded_at: str
  is_generated: bool = False


class DocumentListResponse(BaseModel):
  documents: list[DocumentMetadata]


class UploadDocumentResponse(BaseModel):
  document: DocumentMetadata


class ProjectSummary(BaseModel):
  project: str
  name: str
  description: str | None = None
  total_documents: int = 0
  doc_type_breakdown: dict[str, int] = Field(default_factory=dict)


class ProjectSummaryResponse(BaseModel):
  projects: list[ProjectSummary]


class GenerateTestDocRequest(BaseModel):
  title: str | None = None


class GenerateTestDocResponse(BaseModel):
  document: DocumentMetadata
  rag_status: str | None = None


class ProjectCreateRequest(BaseModel):
  code: str
  name: str
  description: str | None = None


class ProjectResponse(BaseModel):
  code: str
  name: str
  description: str | None = None
  created_at: datetime | None = None
