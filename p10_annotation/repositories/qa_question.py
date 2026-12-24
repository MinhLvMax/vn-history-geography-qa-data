"""Entity và Repository cho bảng `qa_question`."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
import sqlite3
from typing import Any

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import EntityAlreadyExists, EntityNotFound, dump_json, parse_datetime, parse_json
from p10_annotation.repositories.benchmark_group import BenchmarkSplit
from p10_annotation.repositories.qa_annotation import AnnotationRole, AnnotatorType


class QaCategory(StrEnum):
    """7 nhóm câu hỏi chuẩn của bộ benchmark (cột `qa_question.category`)."""

    HISTORICAL_PLACE_FACT = "historical_place_fact"
    NAME_EVOLUTION = "name_evolution"
    ADMINISTRATIVE_EVOLUTION = "administrative_evolution"
    HISTORICAL_TO_CURRENT_MAPPING = "historical_to_current_mapping"
    EVENT_PLACE_REASONING = "event_place_reasoning"
    MULTI_HOP_TEMPORAL_QA = "multi_hop_temporal_qa"
    REORGANIZATION_2025 = "reorganization_2025"


@dataclass
class QaQuestion:
    """Một câu hỏi đánh giá Lịch sử – Địa lý Việt Nam (bảng `qa_question`)."""

    question_id: str
    category: QaCategory | str
    question: str
    group_id: str | None = None
    reference_answer: str | None = None
    from_year: int | None = None
    to_year: int | None = None
    exact_date: str | None = None  # ISO 'YYYY-MM-DD'
    gold_entities: list[str] = field(default_factory=list)
    gold_graph_path: list[str] = field(default_factory=list)
    created_at: datetime | None = None
    updated_at: datetime | None = None


class QaQuestionRepository:
    """Kho lưu trữ câu hỏi benchmark (bảng `qa_question`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `QaQuestionRepository`. Được khởi tạo trong `AnnotationUseCase.__init__()`."""
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> QaQuestion:
        """Chuyển một dòng `sqlite3.Row` của bảng `qa_question` thành đối tượng `QaQuestion`. Dùng nội bộ trong `get`/`list_*`."""
        return QaQuestion(
            question_id=row["question_id"],
            group_id=row["group_id"],
            category=QaCategory(row["category"]),
            question=row["question"],
            reference_answer=row["reference_answer"],
            from_year=int(row["from_year"]) if row["from_year"] is not None else None,
            to_year=int(row["to_year"]) if row["to_year"] is not None else None,
            exact_date=row["exact_date"],
            gold_entities=parse_json(row["gold_entities"], []),
            gold_graph_path=parse_json(row["gold_graph_path"], []),
            created_at=parse_datetime(row["created_at"]),
            updated_at=parse_datetime(row["updated_at"]),
        )

    def add(self, item: QaQuestion) -> QaQuestion:
        """Thêm câu hỏi mới (ném EntityAlreadyExists nếu trùng ID hoặc trùng nội dung câu hỏi)."""
        try:
            with self._db.session() as conn:
                conn.execute(
                    """
                    INSERT INTO qa_question (
                        question_id, group_id, category, question, reference_answer,
                        from_year, to_year, exact_date, gold_entities, gold_graph_path
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item.question_id,
                        item.group_id,
                        item.category,
                        item.question,
                        item.reference_answer,
                        item.from_year,
                        item.to_year,
                        item.exact_date,
                        dump_json(item.gold_entities),
                        dump_json(item.gold_graph_path),
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise EntityAlreadyExists(f"Câu hỏi đã tồn tại hoặc vi phạm ràng buộc: {item.question_id}") from exc
        return self.get(item.question_id) or item

    def get(self, question_id: str) -> QaQuestion | None:
        """Lấy câu hỏi theo `question_id`."""
        with self._db.session(read_only=True) as conn:
            row = conn.execute(
                "SELECT * FROM qa_question WHERE question_id = ?", (question_id,)
            ).fetchone()
            return self._to_entity(row) if row else None

    def list_all(self, limit: int | None = None, offset: int = 0) -> list[QaQuestion]:
        """Lấy toàn bộ câu hỏi (hỗ trợ phân trang tùy chọn)."""
        with self._db.session(read_only=True) as conn:
            if limit is not None:
                rows = conn.execute(
                    "SELECT * FROM qa_question ORDER BY question_id LIMIT ? OFFSET ?",
                    (limit, offset),
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM qa_question ORDER BY question_id").fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_category(self, category: QaCategory | str) -> list[QaQuestion]:
        """Lấy danh sách câu hỏi theo `QaCategory`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT * FROM qa_question WHERE category = ? ORDER BY question_id",
                (str(category),),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_group(self, group_id: str) -> list[QaQuestion]:
        """Lấy các câu hỏi thuộc cùng một `group_id`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT * FROM qa_question WHERE group_id = ? ORDER BY question_id",
                (group_id,),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_split(
        self,
        split: BenchmarkSplit | str,
        category: QaCategory | str | None = None,
    ) -> list[QaQuestion]:
        """Lấy câu hỏi thuộc tập `BenchmarkSplit.DEV` hoặc `BenchmarkSplit.TEST` (JOIN với `benchmark_group`)."""
        with self._db.session(read_only=True) as conn:
            if category:
                rows = conn.execute(
                    """
                    SELECT q.* FROM qa_question q
                    JOIN benchmark_group g ON q.group_id = g.group_id
                    WHERE g.split = ? AND q.category = ?
                    ORDER BY q.question_id
                    """,
                    (str(split), str(category)),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT q.* FROM qa_question q
                    JOIN benchmark_group g ON q.group_id = g.group_id
                    WHERE g.split = ?
                    ORDER BY q.question_id
                    """,
                    (str(split),),
                ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_unannotated(
        self,
        annotator_id: str,
        annotator_type: AnnotatorType | str = AnnotatorType.HUMAN,
        role: AnnotationRole | str = AnnotationRole.ANNOTATOR,
        category: QaCategory | str | None = None,
        limit: int | None = None,
    ) -> list[QaQuestion]:
        """Lấy danh sách câu hỏi CHƯA được `annotator_id` chấm ở vai trò chỉ định."""
        sql = """
            SELECT q.* FROM qa_question q
            WHERE NOT EXISTS (
                SELECT 1 FROM qa_annotation a
                WHERE a.question_id = q.question_id
                  AND a.annotator_type = ?
                  AND a.annotator_id = ?
                  AND a.role = ?
            )
        """
        params: list[Any] = [str(annotator_type), annotator_id, str(role)]
        if category:
            sql += " AND q.category = ?"
            params.append(str(category))
        sql += " ORDER BY q.question_id"
        if limit is not None:
            sql += " LIMIT ?"
            params.append(limit)

        with self._db.session(read_only=True) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
            return [self._to_entity(r) for r in rows]

    def update(self, item: QaQuestion) -> QaQuestion:
        """Cập nhật nội dung câu hỏi, đáp án chuẩn, mốc thời gian hoặc thực thể."""
        with self._db.session() as conn:
            cur = conn.execute(
                """
                UPDATE qa_question
                SET group_id = ?, category = ?, question = ?, reference_answer = ?,
                    from_year = ?, to_year = ?, exact_date = ?,
                    gold_entities = ?, gold_graph_path = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE question_id = ?
                """,
                (
                    item.group_id,
                    item.category,
                    item.question,
                    item.reference_answer,
                    item.from_year,
                    item.to_year,
                    item.exact_date,
                    dump_json(item.gold_entities),
                    dump_json(item.gold_graph_path),
                    item.question_id,
                ),
            )
            if cur.rowcount == 0:
                raise EntityNotFound(f"Không tìm thấy câu hỏi: {item.question_id}")
        return self.get(item.question_id) or item

    def delete(self, question_id: str) -> None:
        """Xóa câu hỏi (tự động xóa kèm `qa_evidence` và `qa_annotation`)."""
        with self._db.session() as conn:
            conn.execute("DELETE FROM qa_question WHERE question_id = ?", (question_id,))

    def count_by_category(self) -> dict[str, int]:
        """Thống kê số câu hỏi theo từng `category`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT category, COUNT(*) AS cnt FROM qa_question GROUP BY category ORDER BY category"
            ).fetchall()
            return {row["category"]: int(row["cnt"]) for row in rows}
