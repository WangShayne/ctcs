from fastapi import APIRouter, HTTPException

from app.models.schemas import AIProvider, AIProviderListResponse, AIProviderUpdateRequest
from app.services import ai_provider_service


router = APIRouter(prefix='/ai/providers', tags=['ai-providers'])


@router.get('', response_model=AIProviderListResponse)
async def list_ai_providers() -> AIProviderListResponse:
  providers = [AIProvider(**provider) for provider in ai_provider_service.list_providers()]
  return AIProviderListResponse(providers=providers)


@router.put('/{provider_id}', response_model=AIProvider)
async def update_ai_provider(provider_id: int, payload: AIProviderUpdateRequest) -> AIProvider:
  try:
    provider = ai_provider_service.update_provider(
      provider_id,
      base_url=str(payload.base_url) if payload.base_url is not None else None,
      api_key=payload.api_key,
    )
  except (LookupError, ValueError) as exc:
    raise HTTPException(status_code=400 if isinstance(exc, ValueError) else 404, detail=str(exc)) from exc

  return AIProvider(**provider)


@router.post('/{provider_id}/primary', response_model=AIProvider)
async def set_primary_ai_provider(provider_id: int) -> AIProvider:
  try:
    provider = ai_provider_service.set_primary_provider(provider_id)
  except LookupError as exc:
    raise HTTPException(status_code=404, detail=str(exc)) from exc

  return AIProvider(**provider)
