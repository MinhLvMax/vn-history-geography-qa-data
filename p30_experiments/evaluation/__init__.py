"""Package `p30_experiments.evaluation` — Chỉ số đánh giá Retrieval, Generation và xuất báo cáo Markdown/LaTeX."""

from p30_experiments.evaluation.generation_metrics import (
    GenerationAggregateMetrics,
    GenerationSampleMetrics,
    LlmAnswerJudge,
    aggregate_generation_metrics,
    compute_citation_precision_recall,
    compute_exact_match,
    compute_temporal_validity,
    compute_token_f1,
    evaluate_generation_sample,
)
from p30_experiments.evaluation.report_exporter import (
    export_generation_reports,
    export_retrieval_reports,
)
from p30_experiments.evaluation.retrieval_metrics import (
    RetrievalAggregateMetrics,
    RetrievalSampleMetrics,
    aggregate_retrieval_metrics,
    evaluate_retrieval_sample,
    is_evidence_match,
)

__all__ = [
    "GenerationAggregateMetrics",
    "GenerationSampleMetrics",
    "LlmAnswerJudge",
    "RetrievalAggregateMetrics",
    "RetrievalSampleMetrics",
    "aggregate_generation_metrics",
    "aggregate_retrieval_metrics",
    "compute_citation_precision_recall",
    "compute_exact_match",
    "compute_temporal_validity",
    "compute_token_f1",
    "evaluate_generation_sample",
    "evaluate_retrieval_sample",
    "export_generation_reports",
    "export_retrieval_reports",
    "is_evidence_match",
]
