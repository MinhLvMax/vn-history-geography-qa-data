"""Adapter sinh câu trả lời sử dụng Groq Cloud API (`GroqGeneratorAdapter`)."""

from __future__ import annotations

from pathlib import Path
import sys
import time
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import GROQ_API_KEY

try:
    from groq import APIError, Groq, RateLimitError
except ImportError:
    Groq = None  # type: ignore[assignment,misc]
    APIError = Exception  # type: ignore[assignment,misc]
    RateLimitError = Exception  # type: ignore[assignment,misc]

from p30_experiments.generators.prompt_builder import (
    build_generation_messages,
    extract_cited_evidence_ids,
)
from p30_experiments.ports import (
    GeneratedAnswer,
    GenerationError,
    GenerationMode,
    GenerationRateLimitError,
    GeneratorPort,
    RetrievalResult,
)


def _extract_retry_after(exc: Exception) -> float | None:
    """Đọc header `retry-after` từ phản hồi HTTP 429 của Groq SDK (nếu có).

    Nơi dùng: Gọi nội bộ trong `GroqGeneratorAdapter.generate()`.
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


class GroqGeneratorAdapter(GeneratorPort):
    """Triển khai `GeneratorPort` gọi Groq Chat Completions API cho cả 3 chế độ (`LLM_ONLY`, `STANDARD`, `GROUNDED`)."""

    def __init__(
        self,
        model_name: str = "openai/gpt-oss-120b",
        api_key: str | None = None,
        temperature: float = 0.0,
        max_tokens: int = 1024,
        timeout: float = 120.0,
    ) -> None:
        """Khởi tạo client Groq SDK với API key từ tham số hoặc biến môi trường `GROQ_API_KEY`.

        Nơi dùng: Khởi tạo trong script chạy thực nghiệm sinh câu trả lời bằng Groq.
        """
        if Groq is None:
            raise GenerationError("Chưa cài thư viện `groq`. Hãy chạy `pip install groq` trong .venv.")
        resolved_key = api_key or GROQ_API_KEY
        if not resolved_key:
            raise GenerationError("Thiếu `GROQ_API_KEY` trong `.env` hoặc tham số `api_key`.")
        self.model_name = model_name
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.client = Groq(api_key=resolved_key, timeout=timeout, max_retries=0)

    @property
    def name(self) -> str:
        """Tên định danh mô hình Groq."""
        return f"groq:{self.model_name}"

    def generate(
        self,
        query: str,
        retrieval: RetrievalResult | None = None,
        mode: GenerationMode = GenerationMode.GROUNDED,
    ) -> GeneratedAnswer:
        """Gọi Groq API sinh câu trả lời và trích xuất các `[evidence_id]` được dẫn nguồn.

        Nơi dùng: Gọi bởi pipeline đánh giá đầu-cuối `run_full_benchmark`.
        """
        t0 = time.perf_counter()
        messages = build_generation_messages(query, retrieval, mode)
        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        try:
            resp = self.client.chat.completions.create(**kwargs)
        except RateLimitError as exc:
            raise GenerationRateLimitError(
                f"Groq API chạm giới hạn 429: {exc}", retry_after=_extract_retry_after(exc)
            ) from exc
        except APIError as exc:
            raise GenerationError(f"Groq API lỗi: {exc}") from exc
        except Exception as exc:
            raise GenerationError(f"Lỗi không xác định khi gọi Groq: {exc}") from exc

        answer = (resp.choices[0].message.content or "").strip()
        usage = getattr(resp, "usage", None)
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return GeneratedAnswer(
            generator_name=self.name,
            mode=mode,
            query=query,
            answer=answer,
            cited_evidence_ids=extract_cited_evidence_ids(answer, retrieval),
            latency_ms=elapsed_ms,
            input_tokens=getattr(usage, "prompt_tokens", None),
            output_tokens=getattr(usage, "completion_tokens", None),
            raw_response=answer,
        )


def main() -> None:
    """Chạy kiểm thử nóng `GroqGeneratorAdapter` trực tiếp trong terminal (chế độ `LLM_ONLY`).

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `groq_generator.py` để test nhanh API Groq.
    """
    model = input("Model Groq (Enter = openai/gpt-oss-20b): ").strip() or "openai/gpt-oss-20b"
    gen = GroqGeneratorAdapter(model_name=model)
    print(f"Sẵn sàng ({gen.name}). Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[Groq] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        try:
            ans = gen.generate(query, retrieval=None, mode=GenerationMode.LLM_ONLY)
            print(f"\n[{ans.latency_ms} ms | in={ans.input_tokens} out={ans.output_tokens}]\n{ans.answer}")
        except GenerationError as exc:
            print(f"Lỗi: {exc}")


if __name__ == "__main__":
    main()
