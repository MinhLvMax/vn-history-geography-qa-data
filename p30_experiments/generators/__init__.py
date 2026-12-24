"""Package `30_experiments.generators` — Các adapter triển khai `GeneratorPort` (`Groq`, `Ollama`, `Agy CLI`)."""

from p30_experiments.generators.agy_cli_generator import AgyCliGeneratorAdapter
from p30_experiments.generators.groq_generator import GroqGeneratorAdapter
from p30_experiments.generators.ollama_generator import OllamaGeneratorAdapter
from p30_experiments.generators.prompt_builder import (
    build_generation_messages,
    extract_cited_evidence_ids,
    format_context_block,
)

__all__ = [
    "AgyCliGeneratorAdapter",
    "GroqGeneratorAdapter",
    "OllamaGeneratorAdapter",
    "build_generation_messages",
    "extract_cited_evidence_ids",
    "format_context_block",
]
