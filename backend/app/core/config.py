from pydantic import Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
  """Application configuration loaded from `.env`."""

  app_name: str = Field('CTCS API', alias='APP_NAME')
  backend_cors_origins: list[str] = Field(default_factory=lambda: ['http://localhost:5173'])

  database_url: str = Field(..., alias='DATABASE_URL')
  redis_url: str = Field(..., alias='REDIS_URL')
  ai_name: str = Field(..., alias='AI_NAME')
  ai_host: HttpUrl = Field(..., alias='AI_HOST')
  ai_api_key: str = Field(..., alias='AI_API_KEY')

  model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')


settings = Settings()  # type: ignore[arg-type]
