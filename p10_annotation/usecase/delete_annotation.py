"""Usecase xóa một phiếu chấm duyệt khỏi bảng `qa_annotation`."""

from __future__ import annotations

from p10_annotation.repositories import QaAnnotationRepository


class DeleteAnnotationUseCase:
    """Xóa phiếu chấm duyệt theo `annotation_id`."""

    def __init__(self, annotation_repo: QaAnnotationRepository) -> None:
        """Nhận `QaAnnotationRepository`. Được khởi tạo trong `annotation_ui.py`."""
        self._annotation_repo = annotation_repo

    def execute(self, annotation_id: int) -> None:
        """Xóa một phiếu chấm khỏi CSDL theo `annotation_id`.

        Mục đích: Cho phép hủy phiếu chấm nếu người duyệt bấm nhầm.
        Nơi dùng: Gọi trong `AnnotationUI.run()` khi bấm nút "Xóa phiếu chấm hiện tại của tôi".
        """
        self._annotation_repo.delete(annotation_id)
