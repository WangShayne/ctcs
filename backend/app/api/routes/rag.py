from fastapi import APIRouter, HTTPException

from app.models.schemas import RagProcessRequest, RagProcessResponse, RagProcessResult
from app.services.rag_service import RagAnythingService

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/process", response_model=RagProcessResponse)
async def process_documents(payload: RagProcessRequest) -> RagProcessResponse:
  """Process a batch of documents through RAG-Anything."""
  try:
    service = RagAnythingService()
    result = service.process_documents(
      file_paths=payload.files,
      output_dir=payload.output_dir,
      max_workers=payload.max_workers,
      show_progress=payload.show_progress,
    )
  except ImportError as exc:  # dependency missing
    raise HTTPException(status_code=500, detail=str(exc)) from exc
  except Exception as exc:  # propagate rag-anything runtime errors
    raise HTTPException(status_code=500, detail=f"RAG batch failed: {exc}") from exc

  return RagProcessResponse(
    summary=RagProcessResult(
      processed=result.processed,
      successful_files=result.successful_files,
      failed_files=result.failed_files,
    )
  )
