"""Adapter triển khai `LlmAnnotationPort` sử dụng Ollama `/api/chat` (hỗ trợ cả Local lẫn Ollama Cloud)."""

from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from config import OLLAMA_API_KEY, OLLAMA_HOST

from p10_annotation.ports import LlmAnnotationError, LlmAnnotationPort, LlmRateLimitError
from p10_annotation.repositories import Page, QaAnnotation, QaEvidence, QaQuestion

from p10_annotation.adapters.judge_prompt import BATCH_ANNOTATION_SCHEMA, build_batch_messages, parse_batch_payload

DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"


def _normalize_base_url(raw_url: str | None) -> str:
    """Chuẩn hóa URL gốc của Ollama (bỏ hậu tố `/api/chat`, `/api`, `/v1` nếu có).

    Nơi dùng: Gọi trong `OllamaAnnotationAdapter.__init__()`.
    """
    url = (raw_url or DEFAULT_OLLAMA_BASE_URL).strip().rstrip("/")
    for suffix in ("/api/chat", "/api", "/v1"):
        if url.endswith(suffix):
            url = url[: -len(suffix)].rstrip("/")
            break
    return url or DEFAULT_OLLAMA_BASE_URL


def _parse_think_value(think: str | bool | None) -> bool | str | None:
    """Chuyển cấu hình suy luận sang giá trị `think` hợp lệ của Ollama API.

    Mục đích: Hỗ trợ bật/tắt thinking hoặc truyền mức (`low`, `medium`, `high`) tương tự `ollama_llm.py`.
    Nơi dùng: Gọi trong `OllamaAnnotationAdapter.judge_batch()`.
    """
    if think is None or isinstance(think, bool):
        return think
    normalized = think.strip().lower()
    if not normalized:
        return None
    if normalized in {"true", "on", "yes", "1", "enabled", "think"}:
        return True
    if normalized in {"false", "off", "no", "0", "disabled", "none"}:
        return False
    return think.strip()


class OllamaAnnotationAdapter(LlmAnnotationPort):
    """Adapter gọi trực tiếp Ollama `/api/chat` bằng thư viện chuẩn `urllib` (không cần cài SDK ngoài)."""

    def __init__(
        self,
        model_name: str,
        base_url: str | None = None,
        api_key: str | None = None,
        reasoning_effort: str | bool | None = None,
        temperature: float = 0.0,
        annotator_id: str | None = None,
        timeout: float = 300.0,
    ) -> None:
        """Khởi tạo kết nối Ollama với `model_name`, `base_url` (mặc định từ `config.OLLAMA_HOST`) và `api_key`.

        Mục đích: Chấm duyệt các lô câu hỏi bằng bất kỳ model nào trên Ollama Local hoặc Ollama Cloud.
        Nơi dùng: Khởi tạo trực tiếp hoặc qua `composition.bootstrap.build_ollama_annotation_usecase()`.
        """
        clean_model = model_name.strip()
        if not clean_model:
            raise LlmAnnotationError("`model_name` của Ollama không được để trống.")

        self.model_name = clean_model
        self.base_url = _normalize_base_url(base_url or OLLAMA_HOST)
        self.api_key = api_key if api_key is not None else OLLAMA_API_KEY
        self.reasoning_effort = reasoning_effort
        self.temperature = temperature
        self.timeout = timeout
        self._annotator_id = annotator_id or (
            f"ollama:{clean_model}:{reasoning_effort}"
            if isinstance(reasoning_effort, str) and reasoning_effort.strip()
            else f"ollama:{clean_model}"
        )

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
        """Gửi 1 lô câu hỏi tới Ollama `/api/chat` (có JSON Schema `format`) và trả về `list[QaAnnotation]`.

        Nơi dùng: Gọi bởi `RunLlmAnnotationUseCase.execute()` cho từng lô câu hỏi.
        """
        if not questions:
            return []

        messages = build_batch_messages(questions, evidences_by_question, pages_by_id)
        payload: dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "stream": False,
            "format": BATCH_ANNOTATION_SCHEMA,
            "options": {"temperature": self.temperature},
        }
        think_val = _parse_think_value(self.reasoning_effort)
        if think_val is not None:
            payload["think"] = think_val

        data = self._post_chat(payload)
        raw_content = ((data.get("message") or {}).get("content") or "").strip()
        if not raw_content:
            raise LlmAnnotationError("Ollama trả về nội dung rỗng.")

        valid_ids = {q.question_id for q in questions}
        return parse_batch_payload(
            raw_content,
            annotator_id=self.annotator_id,
            valid_question_ids=valid_ids,
        )

    def _post_chat(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Gửi yêu cầu HTTP POST JSON tới `{base_url}/api/chat` và chuyển lỗi 429 sang `LlmRateLimitError`.

        Nơi dùng: Gọi nội bộ bởi `judge_batch()`.
        """
        url = f"{self.base_url}/api/chat"
        headers: dict[str, str] = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        req = Request(
            url=url,
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8")
        except HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace").strip()
            except Exception:
                pass
            if exc.code == 429:
                retry_hdr = exc.headers.get("Retry-After") if exc.headers else None
                retry_after = float(retry_hdr) if retry_hdr and retry_hdr.isdigit() else None
                raise LlmRateLimitError(
                    f"Ollama chạm giới hạn tốc độ (429): {err_body or exc.reason}",
                    retry_after=retry_after,
                ) from exc
            raise LlmAnnotationError(
                f"Ollama API lỗi HTTP {exc.code} tại {url}: {err_body or exc.reason}"
            ) from exc
        except URLError as exc:
            raise LlmAnnotationError(f"Không kết nối được tới Ollama tại {url}: {exc.reason}") from exc
        except TimeoutError as exc:
            raise LlmAnnotationError(f"Ollama quá thời gian chờ ({self.timeout:.0f}s) tại {url}.") from exc

        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as exc:
            raise LlmAnnotationError(f"Không parse được JSON phản hồi từ Ollama: {body[:400]}") from exc
        if not isinstance(parsed, dict):
            raise LlmAnnotationError("Phản hồi từ Ollama không phải JSON object.")
        if parsed.get("error"):
            raise LlmAnnotationError(f"Ollama trả về lỗi: {parsed['error']}")
        return parsed
