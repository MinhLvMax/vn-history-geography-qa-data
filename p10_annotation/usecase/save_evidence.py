"""UseCase thêm mới hoặc cập nhật một bằng chứng (`qa_evidence`) của câu hỏi."""

from __future__ import annotations

from p10_annotation.repositories import PageRepository, QaEvidence, QaEvidenceRepository


class SaveEvidenceUseCase:
    """UseCase kiểm tra hợp lệ và lưu (thêm mới hoặc cập nhật) bản ghi `QaEvidence`."""

    def __init__(
        self,
        evidence_repo: QaEvidenceRepository,
        page_repo: PageRepository,
    ) -> None:
        """Nhận `QaEvidenceRepository` và `PageRepository` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()`.
        """
        self._evidence_repo = evidence_repo
        self._page_repo = page_repo

    def execute(
        self,
        question_id: str,
        quote: str,
        source_kind: str,
        page_id: str | None = None,
        external_source: str | None = None,
        evidence_order: int = 1,
        evidence_id: int | None = None,
    ) -> QaEvidence:
        """Kiểm tra tính hợp lệ của nguồn (`page_id` tồn tại trong bảng `page` hoặc `external_source`) rồi lưu vào SQLite.

        Mục đích: Bảo đảm ràng buộc XOR giữa `page_id` và `external_source` và tránh lỗi gõ sai mã trang sách.
        Nơi dùng: Gọi từ form sửa / thêm bằng chứng trong `AnnotationUI._render_evidences()`.
        """
        cleaned_quote = quote.strip()
        if not cleaned_quote:
            raise ValueError("Trích dẫn bằng chứng (`quote`) không được để trống.")

        resolved_page_id: str | None = None
        resolved_ext: str | None = None

        if source_kind == "book":
            resolved_page_id = (page_id or "").strip()
            if not resolved_page_id:
                raise ValueError("Vui lòng nhập mã trang sách (`page_id`, vd: `tap_08_trang_0523`).")
            if self._page_repo.get(resolved_page_id) is None:
                raise ValueError(f"Không tìm thấy trang sách `{resolved_page_id}` trong bảng `page`.")
        else:
            resolved_ext = (external_source or "").strip()
            if not resolved_ext:
                raise ValueError("Vui lòng nhập thông tin nguồn ngoài (`external_source`).")

        entity = QaEvidence(
            evidence_id=evidence_id,
            question_id=question_id,
            evidence_order=max(1, int(evidence_order)),
            page_id=resolved_page_id,
            external_source=resolved_ext,
            quote=cleaned_quote,
        )
        if evidence_id is None:
            return self._evidence_repo.add(entity)
        return self._evidence_repo.update(entity)
