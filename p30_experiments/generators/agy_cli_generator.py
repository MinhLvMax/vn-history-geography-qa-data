"""Adapter sinh câu trả lời sử dụng Antigravity CLI (`agy`) qua `subprocess.run`."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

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


class AgyCliGeneratorAdapter(GeneratorPort):
    """Triển khai `GeneratorPort` gọi trực tiếp `agy` CLI ở chế độ non-interactive (`stdin` + `--output-format json`)."""

    def __init__(
        self,
        model_name: str = "gemini-helium-medium",
        effort: str | None = None,
        agy_bin: str | None = None,
        timeout: float = 180.0,
    ) -> None:
        """Tìm tệp thực thi `agy` trên máy và cấu hình tên mô hình + mức suy luận `effort` (tùy chọn).

        Nơi dùng: Khởi tạo trong script chạy thực nghiệm sinh câu trả lời bằng Antigravity CLI.
        """
        resolved_bin = agy_bin or shutil.which("agy") or r"C:\Users\Admin\AppData\Local\agy\bin\agy.EXE"
        self.agy_bin = resolved_bin
        self.model_name = model_name
        self.effort = effort
        self.timeout = timeout

    @property
    def name(self) -> str:
        """Tên định danh mô hình Antigravity CLI."""
        return f"agy:{self.model_name}:{self.effort}" if self.effort else f"agy:{self.model_name}"

    def generate(
        self,
        query: str,
        retrieval: RetrievalResult | None = None,
        mode: GenerationMode = GenerationMode.GROUNDED,
    ) -> GeneratedAnswer:
        """Ghép prompt, truyền qua `stdin` cho `agy --output-format json` và trích xuất câu trả lời + `[evidence_id]`.

        Nơi dùng: Gọi bởi pipeline đánh giá đầu-cuối `run_full_benchmark`.
        """
        t0 = time.perf_counter()
        messages = build_generation_messages(query, retrieval, mode)
        prompt = "\n\n".join(f"[{m['role'].upper()}]\n{m['content']}" for m in messages)

        cmd = [
            self.agy_bin,
            "--output-format",
            "json",
            "--model",
            self.model_name,
            "--disable-slash-commands",
        ]
        if self.effort:
            cmd.extend(["--effort", self.effort])

        try:
            proc = subprocess.run(
                cmd,
                input=prompt,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=self.timeout,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise GenerationError(f"Antigravity CLI quá thời gian chờ ({self.timeout}s).") from exc
        except Exception as exc:
            raise GenerationError(f"Không thể gọi agy CLI: {exc}") from exc

        stdout = (proc.stdout or "").strip()
        stderr = (proc.stderr or "").strip()
        if proc.returncode != 0:
            detail = stderr or stdout
            low = detail.lower()
            if "429" in low or "rate limit" in low or "quota" in low or "exhausted" in low:
                raise GenerationRateLimitError(f"agy CLI chạm giới hạn quota: {detail}")
            raise GenerationError(f"agy CLI lỗi (code={proc.returncode}): {detail}")

        answer = stdout
        try:
            parsed = json.loads(stdout)
            if isinstance(parsed, dict):
                if parsed.get("status") == "ERROR" or parsed.get("is_error") or parsed.get("error"):
                    err_msg = str(parsed.get("error") or parsed.get("response") or parsed.get("result") or "")
                    low = err_msg.lower()
                    if "429" in low or "rate limit" in low or "quota" in low or "exhausted" in low:
                        raise GenerationRateLimitError(f"agy CLI báo giới hạn quota: {err_msg}")
                    raise GenerationError(f"agy CLI trả về lỗi: {err_msg}")
                answer = str(parsed.get("response") or parsed.get("result") or "").strip()
        except json.JSONDecodeError:
            pass

        if not answer:
            raise GenerationError("agy CLI trả về nội dung rỗng.")

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return GeneratedAnswer(
            generator_name=self.name,
            mode=mode,
            query=query,
            answer=answer,
            cited_evidence_ids=extract_cited_evidence_ids(answer, retrieval),
            latency_ms=elapsed_ms,
            raw_response=stdout,
        )


def main() -> None:
    """Chạy kiểm thử nóng `AgyCliGeneratorAdapter` trực tiếp trong terminal (chế độ `LLM_ONLY`).

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `agy_cli_generator.py` để test nhanh Antigravity CLI.
    """
    model = input("Model agy (Enter = gemini-helium-medium): ").strip() or "gemini-helium-medium"
    gen = AgyCliGeneratorAdapter(model_name=model)
    print(f"Sẵn sàng ({gen.name}). Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[Agy] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        try:
            ans = gen.generate(query, retrieval=None, mode=GenerationMode.LLM_ONLY)
            print(f"\n[{ans.latency_ms} ms]\n{ans.answer}")
        except GenerationError as exc:
            print(f"Lỗi: {exc}")


if __name__ == "__main__":
    main()
