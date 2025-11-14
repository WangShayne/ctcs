from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.schemas import (
  DocumentListResponse,
  DocumentMetadata,
  GenerateTestDocRequest,
  GenerateTestDocResponse,
  ProjectCreateRequest,
  ProjectResponse,
  ProjectSummaryResponse,
  UploadDocumentResponse,
)
from app.services import project_docs_service
from app.db.models.project import Project
from app.db.session import get_db


router = APIRouter(prefix='/projects', tags=['projects'])


def _to_metadata(record: project_docs_service.DocumentRecord) -> DocumentMetadata:
  return DocumentMetadata(
    id=record.id,
    project=record.project,
    doc_type=record.doc_type,
    filename=record.filename,
    size=record.size,
    uploaded_at=record.uploaded_at,
    is_generated=record.is_generated,
  )


def _get_project_or_404(db: Session, code: str) -> Project:
  normalized = code.upper()
  project = db.scalar(select(Project).where(Project.code == normalized))
  if project is None:
    raise HTTPException(status_code=404, detail='项目不存在')
  return project


@router.get('', response_model=ProjectSummaryResponse)
async def list_projects(db: Session = Depends(get_db)) -> ProjectSummaryResponse:
  db_projects = db.scalars(select(Project).order_by(Project.created_at)).all()
  doc_summaries = {item['project']: item for item in project_docs_service.list_project_summaries()}
  payload = []
  for project in db_projects:
    summary = doc_summaries.get(project.code, {'total_documents': 0, 'doc_type_breakdown': {}})
    payload.append({
      'project': project.code,
      'name': project.name,
      'description': project.description,
      'total_documents': summary['total_documents'],
      'doc_type_breakdown': summary['doc_type_breakdown'],
    })
  return ProjectSummaryResponse(projects=payload)


@router.post('', response_model=ProjectResponse, status_code=201)
async def create_project(payload: ProjectCreateRequest, db: Session = Depends(get_db)) -> ProjectResponse:
  code = payload.code.upper()
  existing = db.scalar(select(Project).where(Project.code == code))
  if existing:
    raise HTTPException(status_code=409, detail='项目已存在')

  project = Project(code=code, name=payload.name, description=payload.description)
  db.add(project)
  db.commit()
  db.refresh(project)
  project_docs_service.get_project_directory(code)
  return ProjectResponse(code=project.code, name=project.name, description=project.description, created_at=project.created_at)


@router.delete('/{project_code}', status_code=204)
async def delete_project(project_code: str, db: Session = Depends(get_db)) -> Response:
  project = _get_project_or_404(db, project_code)
  db.delete(project)
  db.commit()
  project_docs_service.delete_project_assets(project.code)
  return Response(status_code=204)


@router.get('/{project}/documents', response_model=DocumentListResponse)
async def list_project_documents(project: str, db: Session = Depends(get_db)) -> DocumentListResponse:
  _get_project_or_404(db, project)
  records = project_docs_service.list_documents(project.upper())
  return DocumentListResponse(documents=[_to_metadata(record) for record in records])


@router.post('/{project}/documents/upload', response_model=UploadDocumentResponse)
async def upload_project_document(
  project: str,
  doc_type: str = Form(...),
  file: UploadFile = File(...),
  db: Session = Depends(get_db),
) -> UploadDocumentResponse:
  if not doc_type:
    raise HTTPException(status_code=400, detail='doc_type 不能为空')

  _get_project_or_404(db, project)
  project = project.upper()
  project_dir = project_docs_service.get_project_directory(project)
  destination = project_dir / file.filename
  contents = await file.read()
  if not contents:
    raise HTTPException(status_code=400, detail='文件内容为空')

  destination.write_bytes(contents)
  record = project_docs_service.register_document(
    project=project,
    doc_type=doc_type,
    filename=file.filename,
    stored_path=str(destination.resolve()),
    size=destination.stat().st_size,
    is_generated=False,
  )
  return UploadDocumentResponse(document=_to_metadata(record))


@router.post('/{project}/rag/generate-test-doc', response_model=GenerateTestDocResponse)
async def generate_test_doc(project: str, payload: GenerateTestDocRequest | None = None, db: Session = Depends(get_db)) -> GenerateTestDocResponse:
  _get_project_or_404(db, project)
  project = project.upper()
  try:
    new_doc, status = project_docs_service.generate_test_document(project, title=payload.title if payload else None)
  except ValueError as exc:
    raise HTTPException(status_code=400, detail=str(exc)) from exc

  return GenerateTestDocResponse(document=_to_metadata(new_doc), rag_status=status)
