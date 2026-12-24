"""Usecase lưu mới hoặc cập nhật (upsert) một phiếu chấm duyệt vào bảng `qa_annotation`."""

from __future__ import annotations

from p10_annotation.repositories import (
    AnnotationRole,
    AnnotationScore,
    AnnotationStatus,
    AnnotatorType,
    QaAnnotation,
    QaAnnotationRepository,
)


class SaveAnnotationUseCase:
    """Lưu hoặc ghi đè phiếu chấm của một người/model cho một câu hỏi."""

    def __init__(self, annotation_repo: QaAnnotationRepository) -> None:
        """Nhận `QaAnnotationRepository`. Được khởi tạo trong `annotation_ui.py` (hoặc script LLM-as-a-judge)."""
        self._annotation_repo = annotation_repo

    def execute(
        self,
        question_id: str,
        annotator_type: AnnotatorType | str,
        annotator_id: str,
        role: AnnotationRole | str,
        status: AnnotationStatus | str,
        correctness: AnnotationScore | int | None,
        evidence_sufficiency: AnnotationScore | int | None,
        temporal_correctness: AnnotationScore | int | None,
        notes: str = "",
    ) -> QaAnnotation:
        """Chuẩn hóa dữ liệu đầu vào và gọi `upsert()` để lưu phiếu chấm xuống SQLite.

        Mục đích: Tách logic ghi phiếu chấm khỏi UI, dễ tái sử dụng cho cả người chấm lẫn script chấm tự động bằng LLM.
        Nơi dùng: Gọi trong `AnnotationUI.run()` khi bấm nút chấm nhanh hoặc nút Lưu trên form cột phải.
        """
        clean_id = annotator_id.strip()
        if not clean_id:
            raise ValueError("`annotator_id` không được để trống.")

        annotation = QaAnnotation(
            question_id=question_id,
            annotator_type=AnnotatorType(annotator_type),
            annotator_id=clean_id,
            role=AnnotationRole(role),
            status=AnnotationStatus(status),
            correctness=AnnotationScore(correctness) if correctness is not None else None,
            evidence_sufficiency=(
                AnnotationScore(evidence_sufficiency)
                if evidence_sufficiency is not None
                else None
            ),
            temporal_correctness=(
                AnnotationScore(temporal_correctness)
                if temporal_correctness is not None
                else None
            ),
            notes=notes.strip() or None,
        )
        return self._annotation_repo.upsert(annotation)
