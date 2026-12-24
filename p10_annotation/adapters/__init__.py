"""Package adapters — các adapter gọi LLM triển khai `LlmAnnotationPort`."""

from p10_annotation.adapters.agy_cli_annotation_adapter import AgyCliAnnotationAdapter
from p10_annotation.adapters.groq_annotation_adapter import GroqAnnotationAdapter
from p10_annotation.adapters.judge_prompt import (
    BATCH_ANNOTATION_SCHEMA,
    build_batch_messages,
    build_batch_prompt,
    parse_batch_payload,
)
from p10_annotation.adapters.ollama_annotation_adapter import OllamaAnnotationAdapter

__all__ = [
    "AgyCliAnnotationAdapter",
    "BATCH_ANNOTATION_SCHEMA",
    "GroqAnnotationAdapter",
    "OllamaAnnotationAdapter",
    "build_batch_messages",
    "build_batch_prompt",
    "parse_batch_payload",
]
