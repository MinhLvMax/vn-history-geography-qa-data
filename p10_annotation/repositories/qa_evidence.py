"""Entity và Repository cho bảng `qa_evidence`."""

from __future__ import annotations

from dataclasses import dataclass
import sqlite3

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import EntityNotFound


@dataclass
class QaEvidence:
    """Một bằng chứng gốc (từ bảng `page` hoặc nguồn ngoài) của câu hỏi (bảng `qa_evidence`)."""

    question_id: str
    quote: str
    evidence_order: int = 1
    page_id: str | None = None
    external_source: str | None = None
    evidence_id: int | None = None

    def __post_init__(self) -> None:
        """Kiểm tra ngay khi khởi tạo đối tượng rằng chỉ điền đúng 1 trong 2: `page_id` hoặc `external_source`."""
        has_page = self.page_id is not None
        has_ext = self.external_source is not None
        if has_page == has_ext:
            raise ValueError(
                "QaEvidence phải có đúng một trong hai trường: `page_id` hoặc `external_source`."
            )

    @property
    def is_book_evidence(self) -> bool:
        """Trả `True` nếu bằng chứng lấy từ bảng `page` (sách sử), `False` nếu từ nguồn ngoài. Dùng ở `_render_evidences()`."""
        return self.page_id is not None


class QaEvidenceRepository:
    """Kho lưu trữ bằng chứng gắn với từng câu hỏi (bảng `qa_evidence`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `QaEvidenceRepository`. Được khởi tạo trong `AnnotationUseCase.__init__()`."""
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> QaEvidence:
        """Chuyển một dòng `sqlite3.Row` của bảng `qa_evidence` thành đối tượng `QaEvidence`. Dùng nội bộ trong `get`/`list_*`."""
        return QaEvidence(
            evidence_id=int(row["evidence_id"]),
            question_id=row["question_id"],
            evidence_order=int(row["evidence_order"]),
            page_id=row["page_id"],
            external_source=row["external_source"],
            quote=row["quote"],
        )

    def add(self, evidence: QaEvidence) -> QaEvidence:
        """Thêm một bằng chứng mới cho câu hỏi và trả về bản ghi có `evidence_id`."""
        with self._db.session() as conn:
            cur = conn.execute(
                """
                INSERT INTO qa_evidence (
                    question_id, evidence_order, page_id, external_source, quote
                ) VALUES (?, ?, ?, ?, ?)
                """,
                (
                    evidence.question_id,
                    evidence.evidence_order,
                    evidence.page_id,
                    evidence.external_source,
                    evidence.quote,
                ),
            )
            evidence.evidence_id = int(cur.lastrowid)
        return evidence

    def get(self, evidence_id: int) -> QaEvidence | None:
        """Lấy bằng chứng theo `evidence_id`."""
        with self._db.session(read_only=True) as conn:
            row = conn.execute(
                "SELECT * FROM qa_evidence WHERE evidence_id = ?", (evidence_id,)
            ).fetchone()
            return self._to_entity(row) if row else None

    def list_by_question(self, question_id: str) -> list[QaEvidence]:
        """Lấy toàn bộ bằng chứng của một câu hỏi theo đúng thứ tự `evidence_order`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                """
                SELECT * FROM qa_evidence
                WHERE question_id = ?
                ORDER BY evidence_order, evidence_id
                """,
                (question_id,),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_page(self, page_id: str) -> list[QaEvidence]:
        """Tìm tất cả bằng chứng đang trích dẫn một trang sách `page_id`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT * FROM qa_evidence WHERE page_id = ? ORDER BY question_id, evidence_order",
                (page_id,),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def update(self, evidence: QaEvidence) -> QaEvidence:
        """Cập nhật thông tin bằng chứng theo `evidence_id`."""
        if evidence.evidence_id is None:
            raise ValueError("Cần `evidence_id` để cập nhật QaEvidence.")
        with self._db.session() as conn:
            cur = conn.execute(
                """
                UPDATE qa_evidence
                SET evidence_order = ?, page_id = ?, external_source = ?, quote = ?
                WHERE evidence_id = ?
                """,
                (
                    evidence.evidence_order,
                    evidence.page_id,
                    evidence.external_source,
                    evidence.quote,
                    evidence.evidence_id,
                ),
            )
            if cur.rowcount == 0:
                raise EntityNotFound(f"Không tìm thấy bằng chứng: {evidence.evidence_id}")
        return evidence

    def delete(self, evidence_id: int) -> None:
        """Xóa một bằng chứng theo `evidence_id`."""
        with self._db.session() as conn:
            conn.execute("DELETE FROM qa_evidence WHERE evidence_id = ?", (evidence_id,))

    def delete_by_question(self, question_id: str) -> None:
        """Xóa toàn bộ bằng chứng của một câu hỏi."""
        with self._db.session() as conn:
            conn.execute("DELETE FROM qa_evidence WHERE question_id = ?", (question_id,))
