"""Usecase lấy trọn bộ thông tin chi tiết của một câu hỏi để hiển thị đối chiếu."""

from __future__ import annotations

from dataclasses import dataclass

from p10_annotation.repositories import (
    BenchmarkGroup,
    BenchmarkGroupRepository,
    EntityNotFound,
    Page,
    PageRepository,
    QaAnnotation,
    QaAnnotationRepository,
    QaEvidence,
    QaEvidenceRepository,
    QaQuestion,
    QaQuestionRepository,
)


@dataclass
class EvidenceWithPage:
    """Một bằng chứng đi kèm đối tượng `Page` gốc (nếu bằng chứng lấy từ bảng `page`)."""

    evidence: QaEvidence
    page: Page | None = None


@dataclass
class QuestionDetailResult:
    """Toàn bộ dữ liệu cần thiết để hiển thị chi tiết một câu hỏi trên màn hình duyệt."""

    question: QaQuestion
    group: BenchmarkGroup | None
    evidences: list[EvidenceWithPage]
    annotations: list[QaAnnotation]


class GetQuestionDetailUseCase:
    """Gom câu hỏi, cụm `benchmark_group`, danh sách bằng chứng kèm trang sách và các phiếu chấm."""

    def __init__(
        self,
        question_repo: QaQuestionRepository,
        group_repo: BenchmarkGroupRepository,
        evidence_repo: QaEvidenceRepository,
        page_repo: PageRepository,
        annotation_repo: QaAnnotationRepository,
    ) -> None:
        """Nhận các repository cần thiết. Được khởi tạo trong `annotation_ui.py`."""
        self._question_repo = question_repo
        self._group_repo = group_repo
        self._evidence_repo = evidence_repo
        self._page_repo = page_repo
        self._annotation_repo = annotation_repo

    def execute(self, question_id: str) -> QuestionDetailResult:
        """Truy xuất đầy đủ chi tiết câu hỏi, bằng chứng (kèm toàn văn trang sách) và các phiếu chấm.

        Mục đích: Cung cấp dữ liệu trọn gói cho màn hình kiểm duyệt trong một lời gọi duy nhất.
        Nơi dùng: Gọi trong `AnnotationUI.run()` mỗi khi người dùng chọn hoặc chuyển câu hỏi.
        """
        question = self._question_repo.get(question_id)
        if question is None:
            raise EntityNotFound(f"Không tìm thấy câu hỏi: {question_id}")

        group = self._group_repo.get(question.group_id) if question.group_id else None
        raw_evidences = self._evidence_repo.list_by_question(question_id)

        page_ids = [ev.page_id for ev in raw_evidences if ev.is_book_evidence and ev.page_id]
        pages_map = {p.page_id: p for p in self._page_repo.get_many(page_ids)}
        evidences_with_page = [
            EvidenceWithPage(
                evidence=ev,
                page=pages_map.get(ev.page_id) if ev.page_id else None,
            )
            for ev in raw_evidences
        ]
        annotations = self._annotation_repo.list_by_question(question_id)

        return QuestionDetailResult(
            question=question,
            group=group,
            evidences=evidences_with_page,
            annotations=annotations,
        )
