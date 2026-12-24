"""Entity và Repository cho bảng `qa_annotation`."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import IntEnum, StrEnum
import sqlite3

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import EntityAlreadyExists, parse_datetime


class AnnotatorType(StrEnum):
    """Phân loại chủ thể chấm duyệt (cột `qa_annotation.annotator_type`)."""

    HUMAN = "human"
    LLM = "llm"


class AnnotationRole(StrEnum):
    """Vai trò của phiếu chấm duyệt (cột `qa_annotation.role`)."""

    ANNOTATOR = "annotator"
    ADJUDICATOR = "adjudicator"
    LLM_JUDGE = "llm_judge"


class AnnotationStatus(StrEnum):
    """Trạng thái kết luận của phiếu chấm duyệt (cột `qa_annotation.status`)."""

    VERIFIED = "verified"
    REJECTED = "rejected"
    NEEDS_REVISION = "needs_revision"
    ADJUDICATION_REQUIRED = "adjudication_required"


class AnnotationScore(IntEnum):
    """Thang điểm 0–2 cho `correctness`, `evidence_sufficiency`, `temporal_correctness`."""

    WRONG = 0
    PARTIAL = 1
    CORRECT = 2


@dataclass
class QaAnnotation:
    """Một phiếu nhận xét/gán nhãn (bởi người thật hoặc LLM) cho câu hỏi (bảng `qa_annotation`)."""

    question_id: str
    annotator_type: AnnotatorType | str
    annotator_id: str
    status: AnnotationStatus | str
    role: AnnotationRole | str = AnnotationRole.ANNOTATOR
    correctness: AnnotationScore | int | None = None
    evidence_sufficiency: AnnotationScore | int | None = None
    temporal_correctness: AnnotationScore | int | None = None
    notes: str | None = None
    annotation_id: int | None = None
    created_at: datetime | None = None

    @property
    def is_human_gold_pass(self) -> bool:
        """Đạt chuẩn xuất tập Gold: người thật xác nhận `VERIFIED` với điểm 2/2/2."""
        return (
            self.annotator_type == AnnotatorType.HUMAN
            and self.status == AnnotationStatus.VERIFIED
            and self.correctness == AnnotationScore.CORRECT
            and self.evidence_sufficiency == AnnotationScore.CORRECT
            and self.temporal_correctness == AnnotationScore.CORRECT
        )


class QaAnnotationRepository:
    """Kho lưu trữ phiếu gán nhãn / nhận xét của người thật & LLM (bảng `qa_annotation`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `QaAnnotationRepository`. Được khởi tạo trong `AnnotationUseCase.__init__()`."""
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> QaAnnotation:
        """Chuyển một dòng `sqlite3.Row` của bảng `qa_annotation` thành đối tượng `QaAnnotation`. Dùng nội bộ trong `get`/`list_*`/`upsert`."""
        return QaAnnotation(
            annotation_id=int(row["annotation_id"]),
            question_id=row["question_id"],
            annotator_type=AnnotatorType(row["annotator_type"]),
            annotator_id=row["annotator_id"],
            role=AnnotationRole(row["role"]),
            status=AnnotationStatus(row["status"]),
            correctness=AnnotationScore(row["correctness"]) if row["correctness"] is not None else None,
            evidence_sufficiency=(
                AnnotationScore(row["evidence_sufficiency"])
                if row["evidence_sufficiency"] is not None
                else None
            ),
            temporal_correctness=(
                AnnotationScore(row["temporal_correctness"])
                if row["temporal_correctness"] is not None
                else None
            ),
            notes=row["notes"],
            created_at=parse_datetime(row["created_at"]),
        )

    def add(self, annotation: QaAnnotation) -> QaAnnotation:
        """Thêm phiếu chấm mới (ném EntityAlreadyExists nếu cùng người/model đã chấm vai trò này)."""
        try:
            with self._db.session() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO qa_annotation (
                        question_id, annotator_type, annotator_id, role,
                        status, correctness, evidence_sufficiency, temporal_correctness, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        annotation.question_id,
                        annotation.annotator_type,
                        annotation.annotator_id,
                        annotation.role,
                        annotation.status,
                        annotation.correctness,
                        annotation.evidence_sufficiency,
                        annotation.temporal_correctness,
                        annotation.notes,
                    ),
                )
                annotation.annotation_id = int(cur.lastrowid)
        except sqlite3.IntegrityError as exc:
            raise EntityAlreadyExists(
                f"Phiếu chấm đã tồn tại cho ({annotation.question_id}, {annotation.annotator_type}, {annotation.annotator_id}, {annotation.role})"
            ) from exc
        return self.get(annotation.annotation_id) or annotation

    def upsert(self, annotation: QaAnnotation) -> QaAnnotation:
        """Thêm mới hoặc ghi đè phiếu chấm của cùng `(question_id, annotator_type, annotator_id, role)`."""
        with self._db.session() as conn:
            conn.execute(
                """
                INSERT INTO qa_annotation (
                    question_id, annotator_type, annotator_id, role,
                    status, correctness, evidence_sufficiency, temporal_correctness, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(question_id, annotator_type, annotator_id, role) DO UPDATE SET
                    status = excluded.status,
                    correctness = excluded.correctness,
                    evidence_sufficiency = excluded.evidence_sufficiency,
                    temporal_correctness = excluded.temporal_correctness,
                    notes = excluded.notes,
                    created_at = CURRENT_TIMESTAMP
                """,
                (
                    annotation.question_id,
                    annotation.annotator_type,
                    annotation.annotator_id,
                    annotation.role,
                    annotation.status,
                    annotation.correctness,
                    annotation.evidence_sufficiency,
                    annotation.temporal_correctness,
                    annotation.notes,
                ),
            )
            row = conn.execute(
                """
                SELECT * FROM qa_annotation
                WHERE question_id = ? AND annotator_type = ? AND annotator_id = ? AND role = ?
                """,
                (
                    annotation.question_id,
                    annotation.annotator_type,
                    annotation.annotator_id,
                    annotation.role,
                ),
            ).fetchone()
            return self._to_entity(row)

    def get(self, annotation_id: int) -> QaAnnotation | None:
        """Lấy phiếu chấm theo `annotation_id`."""
        with self._db.session(read_only=True) as conn:
            row = conn.execute(
                "SELECT * FROM qa_annotation WHERE annotation_id = ?", (annotation_id,)
            ).fetchone()
            return self._to_entity(row) if row else None

    def list_all(self) -> list[QaAnnotation]:
        """Lấy toàn bộ phiếu chấm trong bảng `qa_annotation`, sắp theo `question_id` và `annotation_id`.

        Nơi dùng: Gọi trong `ListAnnotationsOverviewUseCase.execute()` để hiển thị bảng tổng hợp gán nhãn.
        """
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                """
                SELECT * FROM qa_annotation
                ORDER BY question_id, annotator_type, annotator_id, annotation_id
                """
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_question(self, question_id: str) -> list[QaAnnotation]:
        """Lấy toàn bộ phiếu chấm (cả người lẫn LLM) của một câu hỏi."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT * FROM qa_annotation WHERE question_id = ? ORDER BY annotation_id",
                (question_id,),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_annotator(
        self,
        annotator_id: str,
        annotator_type: AnnotatorType | str | None = None,
    ) -> list[QaAnnotation]:
        """Lấy toàn bộ phiếu chấm do một người hoặc một model LLM thực hiện."""
        with self._db.session(read_only=True) as conn:
            if annotator_type:
                rows = conn.execute(
                    """
                    SELECT * FROM qa_annotation
                    WHERE annotator_id = ? AND annotator_type = ?
                    ORDER BY question_id, annotation_id
                    """,
                    (annotator_id, str(annotator_type)),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM qa_annotation
                    WHERE annotator_id = ?
                    ORDER BY question_id, annotation_id
                    """,
                    (annotator_id,),
                ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_human_verified_question_ids(self) -> list[str]:
        """Trả về danh sách `question_id` đã được người thật xác nhận `VERIFIED` đạt 2/2/2."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                """
                SELECT DISTINCT question_id FROM qa_annotation
                WHERE annotator_type = ?
                  AND status = ?
                  AND correctness = ?
                  AND evidence_sufficiency = ?
                  AND temporal_correctness = ?
                ORDER BY question_id
                """,
                (
                    AnnotatorType.HUMAN,
                    AnnotationStatus.VERIFIED,
                    AnnotationScore.CORRECT,
                    AnnotationScore.CORRECT,
                    AnnotationScore.CORRECT,
                ),
            ).fetchall()
            return [row["question_id"] for row in rows]

    def count_by_status(
        self, annotator_type: AnnotatorType | str | None = None
    ) -> dict[str, int]:
        """Thống kê số phiếu chấm theo `AnnotationStatus`."""
        with self._db.session(read_only=True) as conn:
            if annotator_type:
                rows = conn.execute(
                    """
                    SELECT status, COUNT(*) AS cnt FROM qa_annotation
                    WHERE annotator_type = ?
                    GROUP BY status ORDER BY status
                    """,
                    (str(annotator_type),),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT status, COUNT(*) AS cnt FROM qa_annotation GROUP BY status ORDER BY status"
                ).fetchall()
            return {row["status"]: int(row["cnt"]) for row in rows}

    def delete(self, annotation_id: int) -> None:
        """Xóa một phiếu chấm theo `annotation_id`."""
        with self._db.session() as conn:
            conn.execute(
                "DELETE FROM qa_annotation WHERE annotation_id = ?", (annotation_id,)
            )
