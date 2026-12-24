"""Port (giao diện trừu tượng) cho tầng Sinh câu trả lời (`GeneratorPort`) theo 3 chế độ trong `main.tex`."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import StrEnum

from p30_experiments.ports.retriever_port import RetrievalResult


class GenerationMode(StrEnum):
    """Chế độ sinh câu trả lời tương ứng các cấu hình thực nghiệm trong `main.tex`."""

    LLM_ONLY = "llm_only"
    STANDARD = "standard"
    GROUNDED = "grounded"


class GenerationError(Exception):
    """Lỗi gốc phát sinh khi gọi mô hình LLM sinh câu trả lời."""


class GenerationRateLimitError(GenerationError):
    """Lỗi chạm giới hạn tốc độ / quota (HTTP 429) từ nhà cung cấp LLM."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        """Lưu thông điệp lỗi và thời gian đề xuất chờ trước khi thử lại (giây).

        Nơi dùng: Ném từ các adapter `GeneratorPort` khi gặp 429 để runner tự backoff.
        """
        super().__init__(message)
        self.retry_after = retry_after


@dataclass
class GeneratedAnswer:
    """Kết quả sinh câu trả lời của LLM kèm danh sách ID bằng chứng được trích dẫn và thống kê độ trễ/token."""

    generator_name: str
    mode: GenerationMode
    query: str
    answer: str
    cited_evidence_ids: list[str] = field(default_factory=list)
    latency_ms: float = 0.0
    input_tokens: int | None = None
    output_tokens: int | None = None
    raw_response: str | None = None


class GeneratorPort(ABC):
    """Giao diện chung cho tầng sinh câu trả lời (`LLM-only`, `Standard RAG`, `Evidence-Grounded Generation`)."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Tên định danh mô hình sinh câu trả lời (vd: `'groq:openai/gpt-oss-120b'`, `'ollama:qwen3'`)."""

    @abstractmethod
    def generate(
        self,
        query: str,
        retrieval: RetrievalResult | None = None,
        mode: GenerationMode = GenerationMode.GROUNDED,
    ) -> GeneratedAnswer:
        """Sinh câu trả lời cho `query` dựa trên kết quả truy xuất `retrieval` (hoặc không có nếu `LLM_ONLY`).

        Mục đích: Tách biệt logic gọi LLM khỏi chiến lược truy xuất để so sánh công bằng các chế độ trên cùng 1 model.
        Nơi dùng: Gọi từ pipeline đánh giá đầu-cuối (`run_full_benchmark`).
        """
