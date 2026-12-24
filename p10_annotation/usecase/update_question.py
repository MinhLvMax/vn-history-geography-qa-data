"""Usecase cập nhật nội dung câu hỏi, đáp án chuẩn, mốc thời gian và thực thể trong `qa_question`."""

from __future__ import annotations

from p10_annotation.repositories import (
    EntityNotFound,
    QaCategory,
    QaQuestion,
    QaQuestionRepository,
)


class UpdateQuestionUseCase:
    """Chỉnh sửa trực tiếp nội dung một câu hỏi benchmark trong SQLite."""

    def __init__(self, question_repo: QaQuestionRepository) -> None:
        """Nhận `QaQuestionRepository`. Được khởi tạo trong `annotation_ui.py`."""
        self._question_repo = question_repo

    def execute(
        self,
        question_id: str,
        question_text: str,
        reference_answer: str,
        category: QaCategory | str,
        from_year: int | str | None = None,
        to_year: int | str | None = None,
        exact_date: str | None = None,
        gold_entities: list[str] | str | None = None,
        gold_graph_path: list[str] | str | None = None,
    ) -> QaQuestion:
        """Kiểm tra hợp lệ dữ liệu sửa đổi (năm, danh sách thực thể) và cập nhật bản ghi `qa_question`.

        Mục đích: Cho phép người duyệt sửa ngay câu hỏi/đáp án khi phát hiện thiếu sót trong quá trình kiểm duyệt.
        Nơi dùng: Gọi trong `AnnotationUI.run()` khi bấm nút "Lưu chỉnh sửa câu hỏi" ở cột trái.
        """
        existing = self._question_repo.get(question_id)
        if existing is None:
            raise EntityNotFound(f"Không tìm thấy câu hỏi: {question_id}")

        def _to_int(val: int | str | None) -> int | None:
            """Chuyển chuỗi hoặc số nguyên sang `int | None`. Dùng nội bộ trong `execute()`."""
            if val is None:
                return None
            if isinstance(val, int):
                return val
            s = val.strip()
            return int(s) if s else None

        def _to_list(val: list[str] | str | None) -> list[str]:
            """Chuyển chuỗi nhiều dòng hoặc `list[str]` thành danh sách sạch. Dùng nội bộ trong `execute()`."""
            if val is None:
                return []
            if isinstance(val, list):
                return [x.strip() for x in val if x and x.strip()]
            return [line.strip() for line in val.splitlines() if line.strip()]

        clean_q = question_text.strip()
        if not clean_q:
            raise ValueError("Nội dung câu hỏi không được để trống.")

        fy = _to_int(from_year)
        ty = _to_int(to_year)
        if fy is not None and ty is not None and fy > ty:
            raise ValueError(f"`from_year` ({fy}) không được lớn hơn `to_year` ({ty}).")

        existing.question = clean_q
        existing.reference_answer = reference_answer.strip() or None
        existing.category = QaCategory(category)
        existing.from_year = fy
        existing.to_year = ty
        existing.exact_date = exact_date.strip() if exact_date and exact_date.strip() else None
        existing.gold_entities = _to_list(gold_entities)
        existing.gold_graph_path = _to_list(gold_graph_path)
        return self._question_repo.update(existing)
