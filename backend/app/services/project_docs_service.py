"""Project document management utilities for RAG ingestion."""

from __future__ import annotations

import json
import os
import shutil
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from app.services.rag_service import RagAnythingService, RagBatchResult

ROOT_DIR = Path(__file__).resolve().parents[2]
STORAGE_DIR = ROOT_DIR / "storage"
PROJECT_DIR = STORAGE_DIR / "projects"
INDEX_FILE = STORAGE_DIR / "docs_index.json"


@dataclass
class DocumentRecord:
  id: str
  project: str
  doc_type: str
  filename: str
  stored_path: str
  size: int
  uploaded_at: str
  is_generated: bool = False

  def to_dict(self) -> Dict[str, Any]:
    return {
      'id': self.id,
      'project': self.project,
      'doc_type': self.doc_type,
      'filename': self.filename,
      'stored_path': self.stored_path,
      'size': self.size,
      'uploaded_at': self.uploaded_at,
      'is_generated': self.is_generated,
    }


def _ensure_storage() -> None:
  PROJECT_DIR.mkdir(parents=True, exist_ok=True)


def _load_index() -> List[Dict[str, Any]]:
  if not INDEX_FILE.exists():
    return []
  with INDEX_FILE.open('r', encoding='utf-8') as fh:
    return json.load(fh)


def _save_index(records: List[Dict[str, Any]]) -> None:
  STORAGE_DIR.mkdir(parents=True, exist_ok=True)
  with INDEX_FILE.open('w', encoding='utf-8') as fh:
    json.dump(records, fh, ensure_ascii=False, indent=2)


def _now_iso() -> str:
  return datetime.now(timezone.utc).isoformat()


def register_document(
  *,
  project: str,
  doc_type: str,
  filename: str,
  stored_path: str,
  size: int,
  is_generated: bool = False,
) -> DocumentRecord:
  project = project.upper()
  _ensure_storage()
  records = _load_index()
  doc = DocumentRecord(
    id=str(uuid.uuid4()),
    project=project,
    doc_type=doc_type,
    filename=filename,
    stored_path=stored_path,
    size=size,
    uploaded_at=_now_iso(),
    is_generated=is_generated,
  )
  records.append(doc.to_dict())
  _save_index(records)
  return doc


def list_documents(project: str | None = None) -> List[DocumentRecord]:
  normalized = project.upper() if project else None
  records = _load_index()
  filtered = [r for r in records if normalized is None or r['project'] == normalized]
  return [DocumentRecord(**record) for record in sorted(filtered, key=lambda r: r['uploaded_at'], reverse=True)]


def list_project_summaries() -> List[Dict[str, Any]]:
  summaries: Dict[str, Dict[str, Any]] = {}
  for record in _load_index():
    project = record['project']
    entry = summaries.setdefault(project, {'project': project, 'total_documents': 0, 'doc_type_breakdown': {}})
    entry['total_documents'] += 1
    entry['doc_type_breakdown'][record['doc_type']] = entry['doc_type_breakdown'].get(record['doc_type'], 0) + 1
  return sorted(summaries.values(), key=lambda item: item['project'])


def delete_project_assets(project: str) -> None:
  project = project.upper()
  project_dir = PROJECT_DIR / project
  if project_dir.exists():
    shutil.rmtree(project_dir)
  records = _load_index()
  filtered = [record for record in records if record['project'] != project]
  _save_index(filtered)


def get_project_directory(project: str) -> Path:
  path = PROJECT_DIR / project
  path.mkdir(parents=True, exist_ok=True)
  return path


def generate_test_document(project: str, *, title: str | None = None) -> tuple[DocumentRecord, str | None]:
  docs = list_documents(project)
  if not docs:
    raise ValueError('项目暂无可用于生成的文档')

  rag_status: str | None = None
  file_paths = [record.stored_path for record in docs]
  if os.getenv('ENABLE_RAG_ANYTHING', 'false').lower() == 'true':
    try:
      rag_service = RagAnythingService()
      result: RagBatchResult = rag_service.process_documents(
        file_paths=file_paths,
        output_dir=str(get_project_directory(project)),
        max_workers=4,
        show_progress=False,
      )
      rag_status = f"RAGAnything 处理 {result.processed} 个文件，成功 {len(result.successful_files)} 个。"
    except ImportError as exc:
      rag_status = f"RAG 引擎不可用：{exc}"
    except Exception as exc:  # pragma: no cover - defensive
      rag_status = f"RAG 处理异常：{exc}"
  else:
    rag_status = 'RAGAnything 已跳过（设置 ENABLE_RAG_ANYTHING=true 启用真实处理）'

  project_dir = get_project_directory(project)
  timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
  filename = f"{project}_测试文档_{timestamp}.md"
  file_path = project_dir / filename

  content_lines = [
    f"# {project} 测试文档",
    f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
    "",
    "## 输入文档概览",
  ]
  for record in docs:
    content_lines.append(f"- {record.doc_type} · {record.filename}")

  if rag_status:
    content_lines.extend(["", f"> {rag_status}"])

  file_path.write_text('\n'.join(content_lines), encoding='utf-8')

  new_doc = register_document(
    project=project,
    doc_type='test_doc',
    filename=filename,
    stored_path=str(file_path),
    size=file_path.stat().st_size,
    is_generated=True,
  )
  return new_doc, rag_status
