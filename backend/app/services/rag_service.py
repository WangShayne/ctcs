from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

try:
    from raganything import RAGAnything
except ImportError:  # pragma: no cover - optional dependency
    RAGAnything = None


@dataclass(slots=True)
class RagBatchResult:
    processed: int
    successful_files: list[str]
    failed_files: dict[str, str]


class RagAnythingService:
    """Thin wrapper around the rag-anything batch processor."""

    def __init__(self) -> None:
        if RAGAnything is None:
            raise ImportError(
                "raganything is not installed. Install it via `uv pip install raganything`."
            )
        self._rag = RAGAnything()

    def process_documents(
        self,
        *,
        file_paths: Sequence[str],
        output_dir: str,
        max_workers: int = 4,
        show_progress: bool = False,
    ) -> RagBatchResult:
        batch_result = self._rag.process_documents_batch(
            file_paths=list(file_paths),
            output_dir=output_dir,
            max_workers=max_workers,
            show_progress=show_progress,
        )
        failed = getattr(batch_result, "failed_files", {}) or {}
        return RagBatchResult(
            processed=len(getattr(batch_result, "successful_files", [])),
            successful_files=list(getattr(batch_result, "successful_files", [])),
            failed_files=dict(failed),
        )
