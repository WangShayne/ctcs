import json
import shutil
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
  response = client.get('/api/health')
  assert response.status_code == 200
  assert response.json() == {'status': 'ok'}


def test_list_test_cases() -> None:
  response = client.get('/api/test-cases')
  assert response.status_code == 200
  payload = response.json()
  assert 'test_cases' in payload
  assert isinstance(payload['test_cases'], list)
  assert payload['test_cases'], 'expected seeded test cases'


def test_ai_providers_list_and_update() -> None:
  response = client.get('/api/ai/providers')
  assert response.status_code == 200
  providers = response.json()['providers']
  assert providers
  provider_id = providers[1]['id']

  new_url = 'https://example-qwen.aliyun.com'
  update_response = client.put(
    f'/api/ai/providers/{provider_id}',
    json={'base_url': new_url},
  )
  assert update_response.status_code == 200
  assert update_response.json()['base_url'].rstrip('/') == new_url.rstrip('/')

  # reset to original seed for subsequent tests
  reset_response = client.put(
    f'/api/ai/providers/{provider_id}',
    json={'base_url': providers[1]['base_url']},
  )
  assert reset_response.status_code == 200


def test_ai_provider_set_primary() -> None:
  response = client.post('/api/ai/providers/2/primary')
  assert response.status_code == 200
  assert response.json()['is_primary'] is True

  # revert to provider 1
  revert_response = client.post('/api/ai/providers/1/primary')
  assert revert_response.status_code == 200


def test_project_document_upload_and_generate(tmp_path) -> None:
  project = 'C'
  client.post('/api/projects', json={'code': project, 'name': 'C 项目'})
  upload_response = client.post(
    f'/api/projects/{project}/documents/upload',
    data={'doc_type': 'design_spec'},
    files={'file': ('design.txt', 'Design spec details'.encode('utf-8'), 'text/plain')},
  )
  assert upload_response.status_code == 200

  list_response = client.get(f'/api/projects/{project}/documents')
  assert list_response.status_code == 200
  docs = list_response.json()['documents']
  assert docs

  generate_response = client.post(f'/api/projects/{project}/rag/generate-test-doc')
  assert generate_response.status_code == 200
  assert generate_response.json()['document']['doc_type'] == 'test_doc'

  # cleanup storage artifacts for repeatable tests
  storage_dir = Path('storage')
  project_dir = storage_dir / 'projects' / project
  if project_dir.exists():
    shutil.rmtree(project_dir)
  index_file = storage_dir / 'docs_index.json'
  if index_file.exists():
    data = json.loads(index_file.read_text(encoding='utf-8'))
    filtered = [item for item in data if item.get('project') != project]
    index_file.write_text(json.dumps(filtered, ensure_ascii=False, indent=2), encoding='utf-8')

  client.delete(f'/api/projects/{project}')


def test_project_crud_flow() -> None:
  code = f"P{uuid4().hex[:4].upper()}"
  create_response = client.post('/api/projects', json={'code': code, 'name': f'项目{code}', 'description': 'auto test'})
  assert create_response.status_code == 201

  list_response = client.get('/api/projects')
  assert any(project['project'] == code for project in list_response.json()['projects'])

  delete_response = client.delete(f'/api/projects/{code}')
  assert delete_response.status_code == 204
