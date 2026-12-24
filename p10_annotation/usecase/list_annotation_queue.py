"""Usecase tải và lọc danh sách câu hỏi phục vụ gán nhãn kèm thống kê tiến độ và cờ xung đột LLM."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from p10_annotation.repositories import (
    AnnotationRole,
    AnnotationScore,
    AnnotationStatus,
    AnnotatorType,
    BenchmarkGroup,
    BenchmarkGroupRepository,
    BenchmarkSplit,
    QaAnnotation,
    QaAnnotationRepository,
    QaCategory,
    QaQuestion,
    QaQuestionRepository,
)

FILTER_LLM_FLAGGED_PENDING = "⚠️ Xung đột LLM (chưa duyệt)"
FILTER_LLM_FLAGGED_ALL = "⚠️ Tất cả xung đột LLM"


def _is_llm_flagged(ann: QaAnnotation) -> bool:
    """Kiểm tra một phiếu LLM có gắn cờ cần xem lại (status != verified hoặc có điểm < 2) hay không.

    Nơi dùng: Gọi nội bộ trong `ListAnnotationQueueUseCase.execute()` để đếm số cờ LLM theo từng câu hỏi.
    """
    return (
        ann.status != AnnotationStatus.VERIFIED
        or ann.correctness != AnnotationScore.CORRECT
        or ann.evidence_sufficiency != AnnotationScore.CORRECT
        or ann.temporal_correctness != AnnotationScore.CORRECT
    )


@dataclass
class AnnotationQueueResult:
    """Kết quả trả về khi tải hàng đợi gán nhãn cho một người/model chấm."""

    filtered_questions: list[QaQuestion]
    groups_map: dict[str, BenchmarkGroup]
    rater_annotations: dict[str, QaAnnotation]
    total_questions: int
    annotated_count: int
    human_gold_count: int
    llm_flag_counts: dict[str, int] = field(default_factory=dict)
    llm_total_counts: dict[str, int] = field(default_factory=dict)
    flagged_pending_count: int = 0


class ListAnnotationQueueUseCase:
    """Lấy danh sách câu hỏi theo bộ lọc, hỗ trợ lọc & xếp ưu tiên các câu bị LLM gắn cờ."""

    def __init__(
        self,
        question_repo: QaQuestionRepository,
        group_repo: BenchmarkGroupRepository,
        annotation_repo: QaAnnotationRepository,
    ) -> None:
        """Nhận các repository cần thiết qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()`.
        """
        self._question_repo = question_repo
        self._group_repo = group_repo
        self._annotation_repo = annotation_repo

    def execute(
        self,
        annotator_id: str,
        annotator_type: AnnotatorType | str = AnnotatorType.HUMAN,
        role: AnnotationRole | str = AnnotationRole.ANNOTATOR,
        status_filter: str = "Chưa chấm",
        category_filter: QaCategory | str | None = None,
        split_filter: BenchmarkSplit | str | None = None,
        keyword: str = "",
    ) -> AnnotationQueueResult:
        """Tải toàn bộ câu hỏi, lọc theo trạng thái chấm/xung đột LLM/nhóm/split/từ khóa và thống kê tiến độ.

        Mục đích: Tách riêng nghiệp vụ lọc hàng đợi gán nhãn khỏi giao diện Streamlit; tự động sắp xếp
        các câu có nhiều LLM gắn cờ nhất (3/3 → 2/3 → 1/3) lên đầu khi chọn chế độ lọc xung đột.
        Nơi dùng: Gọi ở thanh lọc phía trên (`_render_top_bar`) trong `annotation_ui.py`.
        """
        all_questions = self._question_repo.list_all()
        groups_map = {g.group_id: g for g in self._group_repo.list_all()}
        all_anns = self._annotation_repo.list_all()

        rater_annotations: dict[str, QaAnnotation] = {}
        llm_flag_counts: dict[str, int] = defaultdict(int)
        llm_total_counts: dict[str, int] = defaultdict(int)

        for ann in all_anns:
            if (
                ann.annotator_id == annotator_id
                and str(ann.annotator_type) == str(annotator_type)
                and str(ann.role) == str(role)
            ):
                rater_annotations[ann.question_id] = ann
            if ann.annotator_type == AnnotatorType.LLM:
                llm_total_counts[ann.question_id] += 1
                if _is_llm_flagged(ann):
                    llm_flag_counts[ann.question_id] += 1

        flagged_pending_count = sum(
            1
            for q in all_questions
            if llm_flag_counts.get(q.question_id, 0) > 0 and q.question_id not in rater_annotations
        )

        valid_statuses = {s.value for s in AnnotationStatus}
        kw = keyword.strip().casefold()
        filtered: list[QaQuestion] = []

        for q in all_questions:
            if category_filter and category_filter != "Tất cả" and q.category != category_filter:
                continue

            grp = groups_map.get(q.group_id or "")
            q_split = grp.split if grp else None
            if split_filter and split_filter != "Tất cả" and q_split != split_filter:
                continue

            my_ann = rater_annotations.get(q.question_id)
            n_flags = llm_flag_counts.get(q.question_id, 0)

            if status_filter == FILTER_LLM_FLAGGED_PENDING:
                if n_flags == 0 or my_ann is not None:
                    continue
            elif status_filter == FILTER_LLM_FLAGGED_ALL:
                if n_flags == 0:
                    continue
            elif status_filter == "Chưa chấm" and my_ann is not None:
                continue
            elif status_filter == "Đã chấm" and my_ann is None:
                continue
            elif status_filter in valid_statuses:
                if my_ann is None or my_ann.status != status_filter:
                    continue

            if kw:
                haystack = f"{q.question_id} {q.question} {q.reference_answer or ''}".casefold()
                if kw not in haystack:
                    continue

            filtered.append(q)

        # Khi lọc xung đột LLM, ưu tiên đưa các câu bị nhiều model gắn cờ nhất (3/3 → 2/3 → 1/3) lên trước
        if status_filter in (FILTER_LLM_FLAGGED_PENDING, FILTER_LLM_FLAGGED_ALL):
            filtered.sort(
                key=lambda q: (-llm_flag_counts.get(q.question_id, 0), q.question_id)
            )

        return AnnotationQueueResult(
            filtered_questions=filtered,
            groups_map=groups_map,
            rater_annotations=rater_annotations,
            total_questions=len(all_questions),
            annotated_count=len(rater_annotations),
            human_gold_count=sum(1 for a in rater_annotations.values() if a.is_human_gold_pass),
            llm_flag_counts=dict(llm_flag_counts),
            llm_total_counts=dict(llm_total_counts),
            flagged_pending_count=flagged_pending_count,
        )
