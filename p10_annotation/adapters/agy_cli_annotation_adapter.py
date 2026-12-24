"""Adapter triển khai `LlmAnnotationPort` bằng cách gọi Antigravity CLI (`agy`) qua subprocess."""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess
from typing import Any

from p10_annotation.ports import LlmAnnotationError, LlmAnnotationPort, LlmRateLimitError
from p10_annotation.repositories import Page, QaAnnotation, QaEvidence, QaQuestion

from p10_annotation.adapters.judge_prompt import BATCH_ANNOTATION_SCHEMA, build_batch_prompt, parse_batch_payload

_RATE_LIMIT_PATTERNS = (
    "429",
    "rate limit",
    "rate_limit",
    "too many requests",
    "quota",
    "resource_exhausted",
    "exhausted",
    "hạn ngạch",
)


def _detect_rate_limit(message: str) -> float | None:
    """Kiểm tra thông báo lỗi có phải giới hạn tốc độ / quota không và trích `retry_after` (nếu có).

    Nơi dùng: Gọi trong `AgyCliAnnotationAdapter._run_cli()` để phân biệt lỗi 429 với lỗi thông thường.
    """
    low = message.casefold()
    if not any(pat in low for pat in _RATE_LIMIT_PATTERNS):
        return None
    m = re.search(r"retry[-_ ]?after[:\s]+(\d+(?:\.\d+)?)", low)
    if m:
        return float(m.group(1))
    m_sec = re.search(r"(\d+(?:\.\d+)?)\s*(?:s|sec|seconds|giây)", low)
    return float(m_sec.group(1)) if m_sec else 30.0


class AgyCliAnnotationAdapter(LlmAnnotationPort):
    """Adapter gọi trực tiếp `agy` (Antigravity CLI) qua `subprocess.run` ở chế độ non-interactive."""

    def __init__(
        self,
        model_name: str,
        effort: str | None = None,
        annotator_id: str | None = None,
        agy_path: str | None = None,
        timeout: float = 300.0,
        cwd: Path | None = None,
    ) -> None:
        """Cấu hình lệnh `agy`, model, mức suy luận `effort` và thời gian chờ tối đa.

        Mục đích: Tận dụng trực tiếp Antigravity CLI đã đăng nhập trên máy mà không cần API key riêng.
        Nơi dùng: Khởi tạo rồi truyền vào `RunLlmAnnotationUseCase`.
        """
        self.model_name = model_name
        self.effort = effort
        self.timeout = timeout
        self.cwd = cwd
        self._annotator_id = annotator_id or (
            f"agy:{model_name}:{effort}" if effort else f"agy:{model_name}"
        )
        self.agy_path = agy_path or shutil.which("agy")
        if not self.agy_path:
            raise LlmAnnotationError(
                "Không tìm thấy lệnh 'agy' trong PATH. Hãy cài Antigravity CLI và đăng nhập trước."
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
        """Gửi 1 lô câu hỏi qua `agy` (stdin + `--json-schema`) và trả về `list[QaAnnotation]`.

        Nơi dùng: Gọi bởi `RunLlmAnnotationUseCase.execute()` cho từng lô câu hỏi.
        """
        if not questions:
            return []
        prompt = build_batch_prompt(questions, evidences_by_question, pages_by_id)
        structured = self._run_cli(prompt)
        valid_ids = {q.question_id for q in questions}
        return parse_batch_payload(structured, annotator_id=self.annotator_id, valid_question_ids=valid_ids)

    def _run_cli(self, prompt: str) -> dict[str, Any] | str:
        """Thực thi tiến trình con `agy` ở chế độ in JSON có cấu trúc và đọc kết quả từ stdout.

        Mục đích: Truyền prompt qua `stdin` để tránh giới hạn độ dài dòng lệnh của Windows.
        Nơi dùng: Gọi nội bộ bởi `judge_batch()`.
        """
        cmd = [
            self.agy_path,
            "--output-format",
            "json",
            "--json-schema",
            json.dumps(BATCH_ANNOTATION_SCHEMA, ensure_ascii=False),
            "--model",
            self.model_name,
            "--disable-slash-commands",
        ]
        if self.effort:
            cmd += ["--effort", self.effort]

        try:
            completed = subprocess.run(
                cmd,
                input=prompt,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=self.timeout,
                cwd=self.cwd,
            )
        except subprocess.TimeoutExpired as exc:
            raise LlmAnnotationError(
                f"Antigravity CLI quá thời gian chờ ({self.timeout}s)."
            ) from exc

        if completed.returncode != 0:
            err_detail = (completed.stderr or completed.stdout).strip()
            try:
                err_json = json.loads(completed.stdout)
                if isinstance(err_json, dict) and err_json.get("error"):
                    err_detail = str(err_json["error"])
            except json.JSONDecodeError:
                pass
            retry_after = _detect_rate_limit(err_detail)
            if retry_after is not None:
                raise LlmRateLimitError(
                    f"Antigravity CLI chạm giới hạn (exit {completed.returncode}): {err_detail}",
                    retry_after=retry_after,
                )
            raise LlmAnnotationError(
                f"Antigravity CLI lỗi (exit {completed.returncode}): {err_detail}"
            )

        try:
            result = json.loads(completed.stdout)
        except json.JSONDecodeError as exc:
            raise LlmAnnotationError(
                f"Không parse được stdout JSON của Antigravity CLI: {completed.stdout[:500]}"
            ) from exc

        if result.get("status") == "ERROR" or result.get("is_error") or result.get("error"):
            err_msg = str(result.get("error") or result.get("response") or result.get("result") or "")
            retry_after = _detect_rate_limit(err_msg)
            if retry_after is not None:
                raise LlmRateLimitError(
                    f"Antigravity CLI báo giới hạn quota/rate limit: {err_msg}",
                    retry_after=retry_after,
                )
            raise LlmAnnotationError(f"Antigravity CLI trả về lỗi: {err_msg}")

        structured = result.get("structured_output")
        if structured is not None:
            return structured

        raw_text = (result.get("response") or result.get("result") or "").strip()
        if not raw_text:
            raise LlmAnnotationError("Antigravity CLI trả về nội dung rỗng.")
        return raw_text
