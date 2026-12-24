"""Cổng giao tiếp (Port) cho các bộ chấm duyệt QA tự động bằng LLM theo lô (batch)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from p10_annotation.repositories import Page, QaAnnotation, QaEvidence, QaQuestion


class LlmAnnotationError(Exception):
    """Lỗi gốc khi gọi LLM chấm duyệt (lỗi mạng, JSON sai định dạng, timeout...)."""


class LlmRateLimitError(LlmAnnotationError):
    """Bị giới hạn tốc độ (HTTP 429 / quota). Kèm `retry_after` (giây) nếu có."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        """Khởi tạo lỗi rate limit kèm thời gian chờ gợi ý `retry_after` (giây).

        Nơi dùng: Adapter ném ra khi gặp HTTP 429; UseCase bắt để chờ backoff và thử lại.
        """
        super().__init__(message)
        self.retry_after = retry_after


@runtime_checkable
class LlmAnnotationPort(Protocol):
    """Port chuẩn cho mọi Adapter LLM (OpenAI/Gemini/Groq/Ollama/CLI).

    Mục đích: Tách biệt chiến lược gom lô, giãn nhịp, retry và lưu SQLite (ở UseCase)
    khỏi cách gọi API/CLI cụ thể của từng nhà cung cấp (ở Adapter).
    Nơi dùng: Truyền vào `RunLlmAnnotationUseCase` để chạy chấm hàng loạt.
    """

    @property
    def annotator_id(self) -> str:
        """Tên định danh model để lưu vào `qa_annotation.annotator_id` (vd: 'gemini-2.5-flash')."""
        ...

    def judge_batch(
        self,
        questions: list[QaQuestion],
        evidences_by_question: dict[str, list[QaEvidence]],
        pages_by_id: dict[str, Page] | None = None,
    ) -> list[QaAnnotation]:
        """Chấm một lô câu hỏi (vd 10–15 câu) trong MỘT request duy nhất.

        - Trả về trực tiếp danh sách `QaAnnotation` (đã gán sẵn `annotator_type=LLM`, `role=LLM_JUDGE`).
        - Gặp HTTP 429 / rate limit thì ném `LlmRateLimitError(retry_after=...)` để UseCase tự backoff.
        """
        ...
