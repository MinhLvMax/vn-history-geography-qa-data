"""UseCase tổng hợp và lọc toàn bộ dữ liệu trong bảng `qa_annotation` để hiển thị trên giao diện."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from p10_annotation.repositories import (
    AnnotationStatus,
    QaAnnotation,
    QaAnnotationRepository,
    QaQuestion,
    QaQuestionRepository,
)


@dataclass
class RaterSummary:
    """Thống kê tổng hợp theo từng nguồn chấm (`annotator_type`, `annotator_id`, `role`)."""

    annotator_type: str
    annotator_id: str
    role: str
    total: int
    verified: int
    needs_revision: int
    rejected: int
    adjudication_required: int
    avg_correctness: float | None
    avg_evidence: float | None
    avg_temporal: float | None


@dataclass
class AnnotationRecordView:
    """Một dòng kết hợp phiếu chấm `QaAnnotation` với thông tin cơ bản của câu hỏi tương ứng."""

    annotation: QaAnnotation
    question: QaQuestion | None
    has_disagreement: bool


@dataclass
class AnnotationsOverviewResult:
    """Kết quả tổng hợp cho trang xem bảng gán nhãn `qa_annotation`."""

    total_annotations: int
    total_questions_covered: int
    disagreement_question_count: int
    available_annotators: list[str]
    rater_summaries: list[RaterSummary]
    filtered_rows: list[AnnotationRecordView]


def _mean(values: list[int]) -> float | None:
    """Tính trung bình cộng của danh sách điểm số nguyên, trả `None` nếu rỗng.

    Nơi dùng: Gọi nội bộ trong `ListAnnotationsOverviewUseCase.execute()` để tính điểm trung bình từng nguồn chấm.
    """
    return round(sum(values) / len(values), 2) if values else None


class ListAnnotationsOverviewUseCase:
    """UseCase truy vấn, thống kê và lọc dữ liệu toàn bộ bảng `qa_annotation`."""

    def __init__(
        self,
        annotation_repo: QaAnnotationRepository,
        question_repo: QaQuestionRepository,
    ) -> None:
        """Nhận `QaAnnotationRepository` và `QaQuestionRepository` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()`.
        """
        self._annotation_repo = annotation_repo
        self._question_repo = question_repo

    def execute(
        self,
        annotator_type_filter: str = "Tất cả",
        annotator_id_filter: str = "Tất cả",
        status_filter: str = "Tất cả",
        category_filter: str = "Tất cả",
        only_disagreement: bool = False,
        keyword: str = "",
    ) -> AnnotationsOverviewResult:
        """Trả về thống kê theo nguồn chấm và danh sách phiếu `qa_annotation` sau khi áp bộ lọc.

        Nơi dùng: Gọi trong `AnnotationOverviewUI.render()` của tab `📊 Bảng gán nhãn`.
        """
        all_annotations = self._annotation_repo.list_all()
        questions_by_id = {q.question_id: q for q in self._question_repo.list_all()}

        # Xác định các câu hỏi có bất đồng kết luận giữa các nguồn chấm khác nhau
        statuses_by_qid: dict[str, set[str]] = defaultdict(set)
        for ann in all_annotations:
            statuses_by_qid[ann.question_id].add(str(ann.status))
        disagreement_qids = {qid for qid, st_set in statuses_by_qid.items() if len(st_set) > 1}

        # Thống kê tổng hợp theo từng nguồn chấm (không bị ảnh hưởng bởi bộ lọc bảng chi tiết)
        grouped_by_rater: dict[tuple[str, str, str], list[QaAnnotation]] = defaultdict(list)
        annotator_ids_set: set[str] = set()
        for ann in all_annotations:
            key = (str(ann.annotator_type), ann.annotator_id, str(ann.role))
            grouped_by_rater[key].append(ann)
            annotator_ids_set.add(ann.annotator_id)

        rater_summaries: list[RaterSummary] = []
        for (a_type, a_id, role), items in sorted(grouped_by_rater.items()):
            counts = {s.value: 0 for s in AnnotationStatus}
            c_scores: list[int] = []
            e_scores: list[int] = []
            t_scores: list[int] = []
            for item in items:
                st_val = str(item.status)
                if st_val in counts:
                    counts[st_val] += 1
                if item.correctness is not None:
                    c_scores.append(int(item.correctness))
                if item.evidence_sufficiency is not None:
                    e_scores.append(int(item.evidence_sufficiency))
                if item.temporal_correctness is not None:
                    t_scores.append(int(item.temporal_correctness))
            rater_summaries.append(
                RaterSummary(
                    annotator_type=a_type,
                    annotator_id=a_id,
                    role=role,
                    total=len(items),
                    verified=counts[AnnotationStatus.VERIFIED.value],
                    needs_revision=counts[AnnotationStatus.NEEDS_REVISION.value],
                    rejected=counts[AnnotationStatus.REJECTED.value],
                    adjudication_required=counts[AnnotationStatus.ADJUDICATION_REQUIRED.value],
                    avg_correctness=_mean(c_scores),
                    avg_evidence=_mean(e_scores),
                    avg_temporal=_mean(t_scores),
                )
            )

        # Lọc bảng chi tiết theo các tiêu chí người dùng chọn
        kw = keyword.strip().casefold()
        filtered_rows: list[AnnotationRecordView] = []
        for ann in all_annotations:
            q = questions_by_id.get(ann.question_id)
            has_disagreement = ann.question_id in disagreement_qids

            if annotator_type_filter != "Tất cả" and str(ann.annotator_type) != annotator_type_filter:
                continue
            if annotator_id_filter != "Tất cả" and ann.annotator_id != annotator_id_filter:
                continue
            if status_filter != "Tất cả" and str(ann.status) != status_filter:
                continue
            if category_filter != "Tất cả":
                if q is None or str(q.category) != category_filter:
                    continue
            if only_disagreement and not has_disagreement:
                continue
            if kw:
                haystack = " ".join(
                    [
                        ann.question_id,
                        ann.annotator_id,
                        ann.notes or "",
                        q.question if q else "",
                        (q.reference_answer or "") if q else "",
                    ]
                ).casefold()
                if kw not in haystack:
                    continue

            filtered_rows.append(
                AnnotationRecordView(
                    annotation=ann,
                    question=q,
                    has_disagreement=has_disagreement,
                )
            )

        return AnnotationsOverviewResult(
            total_annotations=len(all_annotations),
            total_questions_covered=len(statuses_by_qid),
            disagreement_question_count=len(disagreement_qids),
            available_annotators=sorted(annotator_ids_set),
            rater_summaries=rater_summaries,
            filtered_rows=filtered_rows,
        )
