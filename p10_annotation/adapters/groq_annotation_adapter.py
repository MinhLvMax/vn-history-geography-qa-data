"""Adapter triển khai `LlmAnnotationPort` sử dụng Groq Cloud API (`groq` SDK)."""

from __future__ import annotations

from typing import Any

from config import GROQ_API_KEY

try:
    from groq import APIError, Groq, RateLimitError
except ImportError:  # Cho phép import package khi chưa cài `groq`
    Groq = None  # type: ignore[assignment,misc]
    APIError = Exception  # type: ignore[assignment,misc]
    RateLimitError = Exception  # type: ignore[assignment,misc]

from p10_annotation.ports import LlmAnnotationError, LlmAnnotationPort, LlmRateLimitError
from p10_annotation.repositories import Page, QaAnnotation, QaEvidence, QaQuestion

from p10_annotation.adapters.judge_prompt import build_batch_messages, parse_batch_payload


def _extract_retry_after(exc: Exception) -> float | None:
    """Đọc header `retry-after` từ phản hồi HTTP 429 của Groq SDK (nếu có).

    Nơi dùng: Gọi nội bộ trong `GroqAnnotationAdapter.judge_batch()` khi gặp `RateLimitError`.
    """
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None)
    if headers:
        raw = headers.get("retry-after") or headers.get("Retry-After")
        if raw:
            try:
                return float(raw)
            except ValueError:
                pass
    return None


class GroqAnnotationAdapter(LlmAnnotationPort):
    """Adapter gọi Groq Cloud API (`chat.completions.create` với `json_object`) theo lô."""

    def __init__(
        self,
        model_name: str = "llama-3.3-70b-versatile",
        api_key: str | None = None,
        reasoning_effort: str | None = None,
        temperature: float = 0.0,
        annotator_id: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        """Khởi tạo client Groq SDK với API key (tham số hoặc biến môi trường `GROQ_API_KEY`).

        Mục đích: Chấm duyệt nhanh các lô câu hỏi bằng hạ tầng Groq với định dạng JSON ổn định.
        Nơi dùng: Khởi tạo trực tiếp hoặc qua `composition.bootstrap.build_groq_annotation_usecase()`.
        """
        if Groq is None:
            raise LlmAnnotationError(
                "Chưa cài thư viện `groq`. Hãy chạy `pip install groq` trong .venv trước."
            )

        resolved_key = api_key or GROQ_API_KEY
        if not resolved_key:
            raise LlmAnnotationError(
                "Thiếu Groq API key. Hãy truyền `api_key=...` hoặc khai báo `GROQ_API_KEY` trong tệp `.env`."
            )

        self.model_name = model_name
        self.reasoning_effort = reasoning_effort
        self.temperature = temperature
        self._annotator_id = annotator_id or (
            f"groq:{model_name}:{reasoning_effort}" if reasoning_effort else f"groq:{model_name}"
        )
        self.client = Groq(api_key=resolved_key, timeout=timeout, max_retries=0)

    @property
    def annotator_id(self) -> str:
        """Tên định danh model lưu vào cột `qa_annotation.annotator_id`."""
        return self._annotator_id

    def judge_batch(
        self,
        questions: list[QaQuestion],
        evidences_by_question: dict[str, list[QaEvidence]],
        pages_by_id: dict[str, Page] | None = None,
    ) -> list[QaAnnotation]:
        """Gửi 1 lô câu hỏi lên Groq Chat Completions (JSON mode) và trả về `list[QaAnnotation]`.

        Nơi dùng: Gọi bởi `RunLlmAnnotationUseCase.execute()` cho từng lô câu hỏi.
        """
        if not questions:
            return []

        messages = build_batch_messages(questions, evidences_by_question, pages_by_id)
        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "response_format": {"type": "json_object"},
        }
        if self.reasoning_effort:
            kwargs["reasoning_effort"] = self.reasoning_effort

        try:
            response = self.client.chat.completions.create(**kwargs)
        except RateLimitError as exc:
            raise LlmRateLimitError(
                f"Groq API chạm giới hạn tốc độ (429): {exc}",
                retry_after=_extract_retry_after(exc),
            ) from exc
        except APIError as exc:
            raise LlmAnnotationError(f"Groq API lỗi: {exc}") from exc
        except Exception as exc:
            raise LlmAnnotationError(f"Lỗi không xác định khi gọi Groq API: {exc}") from exc

        raw_content = (response.choices[0].message.content or "").strip()
        if not raw_content:
            raise LlmAnnotationError("Groq API trả về nội dung rỗng.")

        valid_ids = {q.question_id for q in questions}
        return parse_batch_payload(
            raw_content,
            annotator_id=self.annotator_id,
            valid_question_ids=valid_ids,
        )
