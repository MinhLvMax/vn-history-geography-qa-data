"""Package usecase — mỗi usecase là 1 class với 1 phương thức `execute(...)`."""

from p10_annotation.usecase.delete_annotation import DeleteAnnotationUseCase
from p10_annotation.usecase.delete_evidence import DeleteEvidenceUseCase
from p10_annotation.usecase.get_question_detail import (
    EvidenceWithPage,
    GetQuestionDetailUseCase,
    QuestionDetailResult,
)
from p10_annotation.usecase.list_annotation_queue import (
    FILTER_LLM_FLAGGED_ALL,
    FILTER_LLM_FLAGGED_PENDING,
    AnnotationQueueResult,
    ListAnnotationQueueUseCase,
)
from p10_annotation.usecase.list_annotations_overview import (
    AnnotationRecordView,
    AnnotationsOverviewResult,
    ListAnnotationsOverviewUseCase,
    RaterSummary,
)
from p10_annotation.usecase.load_ui_settings import LoadUiSettingsUseCase
from p10_annotation.usecase.run_llm_annotation import LlmAnnotationRunResult, RunLlmAnnotationUseCase
from p10_annotation.usecase.save_annotation import SaveAnnotationUseCase
from p10_annotation.usecase.save_evidence import SaveEvidenceUseCase
from p10_annotation.usecase.save_ui_settings import SaveUiSettingsUseCase
from p10_annotation.usecase.update_question import UpdateQuestionUseCase

__all__ = [
    "AnnotationQueueResult",
    "AnnotationRecordView",
    "AnnotationsOverviewResult",
    "DeleteAnnotationUseCase",
    "DeleteEvidenceUseCase",
    "EvidenceWithPage",
    "FILTER_LLM_FLAGGED_ALL",
    "FILTER_LLM_FLAGGED_PENDING",
    "GetQuestionDetailUseCase",
    "ListAnnotationQueueUseCase",
    "ListAnnotationsOverviewUseCase",
    "LlmAnnotationRunResult",
    "LoadUiSettingsUseCase",
    "QuestionDetailResult",
    "RaterSummary",
    "RunLlmAnnotationUseCase",
    "SaveAnnotationUseCase",
    "SaveEvidenceUseCase",
    "SaveUiSettingsUseCase",
    "UpdateQuestionUseCase",
]
