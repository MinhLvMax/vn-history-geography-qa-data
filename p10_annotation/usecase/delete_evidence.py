"""UseCase xóa một bằng chứng (`qa_evidence`) theo `evidence_id`."""

from __future__ import annotations

from p10_annotation.repositories import QaEvidenceRepository


class DeleteEvidenceUseCase:
    """UseCase xóa một bản ghi bằng chứng trong bảng `qa_evidence`."""

    def __init__(self, evidence_repo: QaEvidenceRepository) -> None:
        """Nhận `QaEvidenceRepository` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()`.
        """
        self._evidence_repo = evidence_repo

    def execute(self, evidence_id: int) -> None:
        """Xóa bằng chứng theo `evidence_id` khỏi SQLite.

        Nơi dùng: Gọi từ nút xóa bằng chứng trong `AnnotationUI._render_evidences()`.
        """
        self._evidence_repo.delete(evidence_id)
