"""Entity và Repository cho bảng `benchmark_group`."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import sqlite3

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import EntityAlreadyExists, EntityNotFound


class BenchmarkSplit(StrEnum):
    """Tập phân chia dữ liệu của cụm câu hỏi (cột `benchmark_group.split`)."""

    DEV = "dev"
    TEST = "test"


@dataclass
class BenchmarkGroup:
    """Cụm địa danh/sự kiện dùng để chia `dev`/`test` chống rò rỉ (bảng `benchmark_group`)."""

    group_id: str
    group_name: str
    split: BenchmarkSplit | None = None
    notes: str | None = None


class BenchmarkGroupRepository:
    """Kho lưu trữ cụm chủ đề/địa danh chia `dev`/`test` (bảng `benchmark_group`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `BenchmarkGroupRepository`. Được khởi tạo trong `AnnotationUseCase.__init__()`."""
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> BenchmarkGroup:
        """Chuyển một dòng `sqlite3.Row` của bảng `benchmark_group` thành đối tượng `BenchmarkGroup`. Dùng nội bộ trong `get`/`list_*`."""
        return BenchmarkGroup(
            group_id=row["group_id"],
            group_name=row["group_name"],
            split=BenchmarkSplit(row["split"]) if row["split"] else None,
            notes=row["notes"],
        )

    def add(self, group: BenchmarkGroup) -> BenchmarkGroup:
        """Thêm cụm mới (ném EntityAlreadyExists nếu trùng `group_id`)."""
        try:
            with self._db.session() as conn:
                conn.execute(
                    """
                    INSERT INTO benchmark_group (group_id, group_name, split, notes)
                    VALUES (?, ?, ?, ?)
                    """,
                    (group.group_id, group.group_name, group.split, group.notes),
                )
        except sqlite3.IntegrityError as exc:
            raise EntityAlreadyExists(f"Group đã tồn tại hoặc không hợp lệ: {group.group_id}") from exc
        return group

    def get(self, group_id: str) -> BenchmarkGroup | None:
        """Lấy cụm theo `group_id`."""
        with self._db.session(read_only=True) as conn:
            row = conn.execute(
                "SELECT * FROM benchmark_group WHERE group_id = ?", (group_id,)
            ).fetchone()
            return self._to_entity(row) if row else None

    def list_all(self) -> list[BenchmarkGroup]:
        """Lấy toàn bộ cụm sắp theo `group_id`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute("SELECT * FROM benchmark_group ORDER BY group_id").fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_split(self, split: BenchmarkSplit | str) -> list[BenchmarkGroup]:
        """Lấy các cụm thuộc tập `BenchmarkSplit.DEV` hoặc `BenchmarkSplit.TEST`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT * FROM benchmark_group WHERE split = ? ORDER BY group_id",
                (str(split),),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def update(self, group: BenchmarkGroup) -> BenchmarkGroup:
        """Cập nhật tên, split hoặc ghi chú của cụm."""
        with self._db.session() as conn:
            cur = conn.execute(
                """
                UPDATE benchmark_group
                SET group_name = ?, split = ?, notes = ?
                WHERE group_id = ?
                """,
                (group.group_name, group.split, group.notes, group.group_id),
            )
            if cur.rowcount == 0:
                raise EntityNotFound(f"Không tìm thấy group: {group.group_id}")
        return group

    def delete(self, group_id: str) -> None:
        """Xóa cụm (các câu hỏi liên quan sẽ chuyển `group_id` thành NULL)."""
        with self._db.session() as conn:
            conn.execute("DELETE FROM benchmark_group WHERE group_id = ?", (group_id,))
