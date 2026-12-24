"""Adapter sinh câu trả lời sử dụng Ollama API (Local hoặc Cloud) bằng thư viện chuẩn `urllib.request`."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import time
from typing import Any
from urllib import error as urllib_error
from urllib import request as urllib_request

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import OLLAMA_API_KEY, OLLAMA_HOST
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


class OllamaGeneratorAdapter(GeneratorPort):
    """Triển khai `GeneratorPort` gọi `{OLLAMA_HOST}/api/chat` (không cần cài thêm SDK ngoài)."""

    def __init__(
        self,
        model_name: str,
        base_url: str | None = None,
        api_key: str | None = None,
        temperature: float = 0.0,
        timeout: float = 180.0,
    ) -> None:
        """Khởi tạo adapter Ollama với `model_name` tự do và cấu hình host/key từ `.env`.

        Nơi dùng: Khởi tạo trong script chạy thực nghiệm sinh câu trả lời bằng Ollama Cloud / Local.
        """
        if not model_name or not model_name.strip():
            raise GenerationError("Vui lòng truyền `model_name` hợp lệ cho Ollama.")
        self.model_name = model_name.strip()
        self.base_url = (base_url or OLLAMA_HOST or "http://localhost:11434").rstrip("/")
        self.api_key = api_key if api_key is not None else OLLAMA_API_KEY
        self.temperature = temperature
        self.timeout = timeout

    @property
    def name(self) -> str:
        """Tên định danh mô hình Ollama."""
        return f"ollama:{self.model_name}"

    def generate(
        self,
        query: str,
        retrieval: RetrievalResult | None = None,
        mode: GenerationMode = GenerationMode.GROUNDED,
    ) -> GeneratedAnswer:
        """Gửi yêu cầu HTTP POST tới `/api/chat` của Ollama và trả về `GeneratedAnswer`.

        Nơi dùng: Gọi bởi pipeline đánh giá đầu-cuối `run_full_benchmark`.
        """
        t0 = time.perf_counter()
        messages = build_generation_messages(query, retrieval, mode)
        payload: dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "options": {"temperature": self.temperature},
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = urllib_request.Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib_request.urlopen(req, timeout=self.timeout) as resp:
                raw_body = resp.read().decode("utf-8", errors="replace")
        except urllib_error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace") if exc.fp else str(exc)
            if exc.code == 429:
                raise GenerationRateLimitError(f"Ollama chạm giới hạn 429: {err_body}") from exc
            raise GenerationError(f"Ollama HTTP {exc.code}: {err_body}") from exc
        except Exception as exc:
            raise GenerationError(f"Lỗi kết nối Ollama ({self.base_url}): {exc}") from exc

        data = json.loads(raw_body)
        answer = str((data.get("message") or {}).get("content") or "").strip()
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return GeneratedAnswer(
            generator_name=self.name,
            mode=mode,
            query=query,
            answer=answer,
            cited_evidence_ids=extract_cited_evidence_ids(answer, retrieval),
            latency_ms=elapsed_ms,
            input_tokens=data.get("prompt_eval_count"),
            output_tokens=data.get("eval_count"),
            raw_response=answer,
        )


def main() -> None:
    """Chạy kiểm thử nóng `OllamaGeneratorAdapter` trực tiếp trong terminal (chế độ `LLM_ONLY`).

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `ollama_generator.py` để test nhanh Ollama Cloud / Local.
    """
    model = input("Tên model Ollama (vd: beam:cloud, qwen3): ").strip()
    if not model:
        print("Chưa nhập tên model.")
        return
    gen = OllamaGeneratorAdapter(model_name=model)
    print(f"Sẵn sàng ({gen.name} @ {gen.base_url}). Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[Ollama] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        try:
            ans = gen.generate(query, retrieval=None, mode=GenerationMode.LLM_ONLY)
            print(f"\n[{ans.latency_ms} ms | in={ans.input_tokens} out={ans.output_tokens}]\n{ans.answer}")
        except GenerationError as exc:
            print(f"Lỗi: {exc}")


if __name__ == "__main__":
    main()
