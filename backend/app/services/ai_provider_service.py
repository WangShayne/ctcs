"""In-memory AI provider registry used by the management API."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

AIProviderRecord = Dict[str, Any]


_AI_PROVIDERS: List[AIProviderRecord] = [
  {
    'id': 1,
    'name': 'DeepSeek-R1',
    'description': '企业内推理模型，适合复杂推断与测试生成。',
    'base_url': 'https://api.deepseek.com',
    'api_key': 'replace-with-real-key',
  },
  {
    'id': 2,
    'name': 'Qwen-Max',
    'description': '通义千问旗舰模型，覆盖通用对话与编程场景。',
    'base_url': 'https://dashscope.aliyuncs.com',
    'api_key': None,
  },
  {
    'id': 3,
    'name': 'OpenAI GPT-4o',
    'description': 'OpenAI 对话模型，适用于跨语言多模态任务。',
    'base_url': 'https://api.openai.com/v1',
    'api_key': None,
  },
]

_PRIMARY_PROVIDER_ID = 1


def _mask_api_key(api_key: Optional[str]) -> Optional[str]:
  if not api_key:
    return None
  if len(api_key) <= 4:
    return '*' * len(api_key)
  return f"{api_key[:4]}***{api_key[-4:]}"


def _serialize(provider: AIProviderRecord) -> AIProviderRecord:
  return {
    'id': provider['id'],
    'name': provider['name'],
    'description': provider['description'],
    'base_url': provider['base_url'],
    'is_primary': provider['id'] == _PRIMARY_PROVIDER_ID,
    'api_key_set': bool(provider.get('api_key')),
    'masked_api_key': _mask_api_key(provider.get('api_key')),
  }


def list_providers() -> List[AIProviderRecord]:
  return [_serialize(provider) for provider in _AI_PROVIDERS]


def update_provider(
  provider_id: int,
  *,
  base_url: Optional[str] = None,
  api_key: Optional[str] = None,
) -> AIProviderRecord:
  if base_url is None and api_key is None:
    raise ValueError('At least one field must be provided for update')

  for provider in _AI_PROVIDERS:
    if provider['id'] == provider_id:
      if base_url is not None:
        provider['base_url'] = base_url
      if api_key is not None:
        provider['api_key'] = api_key
      return _serialize(provider)

  raise LookupError(f'AI provider {provider_id} not found')


def set_primary_provider(provider_id: int) -> AIProviderRecord:
  global _PRIMARY_PROVIDER_ID

  for provider in _AI_PROVIDERS:
    if provider['id'] == provider_id:
      _PRIMARY_PROVIDER_ID = provider_id
      return _serialize(provider)

  raise LookupError(f'AI provider {provider_id} not found')
