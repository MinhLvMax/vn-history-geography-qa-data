"""Factory khởi tạo các Adapter triển khai `LlmAnnotationPort` (`agy`, `groq`, `ollama`)."""

from __future__ import annotations

from p10_annotation.adapters import AgyCliAnnotationAdapter, GroqAnnotationAdapter, OllamaAnnotationAdapter
from p10_annotation.ports import LlmAnnotationPort


def build_agy_annotator(
    model_name: str,
    effort: str | None = None,
    annotator_id: str | None = None,
    timeout: float = 300.0,
) -> AgyCliAnnotationAdapter:
    """Khởi tạo adapter chấm nhãn qua Antigravity CLI (`agy`).

    Nơi dùng: Gọi trực tiếp hoặc qua `build_llm_annotator(provider="agy", ...)` để truyền vào `RunLlmAnnotationUseCase`.
    """
    return AgyCliAnnotationAdapter(
        model_name=model_name,
        effort=effort,
        annotator_id=annotator_id,
        timeout=timeout,
    )


def build_groq_annotator(
    model_name: str = "openai/gpt-oss-120b",
    api_key: str | None = None,
    reasoning_effort: str | None = None,
    annotator_id: str | None = None,
    timeout: float = 120.0,
) -> GroqAnnotationAdapter:
    """Khởi tạo adapter chấm nhãn qua Groq Cloud API.

    Nơi dùng: Gọi trực tiếp hoặc qua `build_llm_annotator(provider="groq", ...)` để truyền vào `RunLlmAnnotationUseCase`.
    """
    return GroqAnnotationAdapter(
        model_name=model_name,
        api_key=api_key,
        reasoning_effort=reasoning_effort,
        annotator_id=annotator_id,
        timeout=timeout,
    )


def build_ollama_annotator(
    model_name: str,
    base_url: str | None = None,
    api_key: str | None = None,
    reasoning_effort: str | bool | None = None,
    annotator_id: str | None = None,
    timeout: float = 300.0,
) -> OllamaAnnotationAdapter:
    """Khởi tạo adapter chấm nhãn qua Ollama (Local hoặc Cloud).

    Nơi dùng: Gọi trực tiếp hoặc qua `build_llm_annotator(provider="ollama", ...)` để truyền vào `RunLlmAnnotationUseCase`.
    """
    return OllamaAnnotationAdapter(
        model_name=model_name,
        base_url=base_url,
        api_key=api_key,
        reasoning_effort=reasoning_effort,
        annotator_id=annotator_id,
        timeout=timeout,
    )


def build_llm_annotator(
    provider: str,
    model_name: str,
    effort: str | None = None,
    api_key: str | None = None,
    base_url: str | None = None,
    annotator_id: str | None = None,
    timeout: float = 300.0,
) -> LlmAnnotationPort:
    """Chọn và khởi tạo đúng Adapter `LlmAnnotationPort` theo tên `provider` (`agy`, `groq`, `ollama`).

    Mục đích: Tách riêng logic tạo lõi annotator khỏi việc lắp ráp UseCase và Repository trong `bootstrap.py`.
    Nơi dùng: Gọi bởi `composition.bootstrap.build_annotation_ui()` khi người dùng đổi nền tảng trên giao diện.
    """
    p = provider.strip().casefold()
    if p == "agy":
        return build_agy_annotator(
            model_name=model_name,
            effort=effort,
            annotator_id=annotator_id,
            timeout=timeout,
        )
    if p == "groq":
        return build_groq_annotator(
            model_name=model_name,
            api_key=api_key,
            reasoning_effort=effort,
            annotator_id=annotator_id,
            timeout=min(timeout, 180.0),
        )
    if p == "ollama":
        return build_ollama_annotator(
            model_name=model_name,
            base_url=base_url,
            api_key=api_key,
            reasoning_effort=effort,
            annotator_id=annotator_id,
            timeout=timeout,
        )
    raise ValueError(
        f"Chưa hỗ trợ nền tảng LLM: {provider!r} (hỗ trợ: 'agy', 'groq', 'ollama')."
    )
