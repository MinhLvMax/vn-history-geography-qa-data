"""Package composition — nơi lắp ráp phụ thuộc (Dependency Injection / Bootstrap)."""

from p10_annotation.composition.bootstrap import (
    build_annotation_ui,
    build_conflict_review_ui,
    build_llm_annotation_usecase,
)
from p10_annotation.composition.llm_annotator_factory import (
    build_agy_annotator,
    build_groq_annotator,
    build_llm_annotator,
    build_ollama_annotator,
)

__all__ = [
    "build_agy_annotator",
    "build_annotation_ui",
    "build_conflict_review_ui",
    "build_groq_annotator",
    "build_llm_annotation_usecase",
    "build_llm_annotator",
    "build_ollama_annotator",
]
