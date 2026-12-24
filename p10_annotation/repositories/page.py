"""Entity và Repository cho bảng `page`."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
import sqlite3
from typing import Any

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import parse_datetime, parse_json


class PageStatus(StrEnum):
    """Trạng thái xử lý của trang sách trong bảng `page`."""

    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass
class Page:
    """Một trang sách trong bộ 15 tập Lịch sử Việt Nam (bảng `page`)."""

    page_id: str
    text: str
    status: PageStatus | str = PageStatus.COMPLETED
    page_metadata: dict[str, Any] = field(default_factory=dict)
    retry_count: int = 0
    page_overlap_200: str | None = None
    graph_extraction: dict[str, Any] | None = None
    provider: str | None = None
    model: str | None = None
    created_at: datetime | None = None

    @property
    def volume(self) -> int | None:
        """Trả về số tập sách (1..15) rút từ `page_metadata`. Dùng khi hiển thị nguồn sách ở `annotation_usecase.py`."""
        val = self.page_metadata.get("volume")
        return int(val) if val is not None else None

    @property
    def page_number(self) -> int | None:
        """Trả về số trang in của tập sách từ `page_metadata`. Dùng khi hiển thị trích dẫn trang ở `annotation_usecase.py`."""
        val = self.page_metadata.get("page_number")
        return int(val) if val is not None else None

    @property
    def period(self) -> str:
        """Trả về tên giai đoạn lịch sử của tập sách (vd: 'Từ khởi thủy đến thế kỷ X'). Dùng để hiển thị ngữ cảnh ở UI."""
        return str(self.page_metadata.get("period") or "")


class PageRepository:
    """Kho truy xuất các trang sách lịch sử (bảng `page`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `PageRepository`. Được khởi tạo trong `AnnotationUseCase.__init__()`."""
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> Page:
        """Chuyển một dòng `sqlite3.Row` của bảng `page` thành đối tượng `Page`. Dùng nội bộ trong các hàm `get`/`list`/`search`."""
        raw_status = row["status"]
        try:
            parsed_status: PageStatus | str = PageStatus(raw_status)
        except ValueError:
            parsed_status = raw_status
        return Page(
            page_id=row["page_id"],
            text=row["text"],
            page_metadata=parse_json(row["page_metadata"], {}),
            status=parsed_status,
            created_at=parse_datetime(row["created_at"]),
            retry_count=int(row["retry_count"]),
            page_overlap_200=row["page_overlap_200"],
            graph_extraction=parse_json(row["graph_extraction"], None),
            provider=row["provider"],
            model=row["model"],
        )

    def get(self, page_id: str) -> Page | None:
        """Lấy một trang sách theo `page_id` (vd: 'tap_01_trang_0048')."""
        with self._db.session(read_only=True) as conn:
            row = conn.execute(
                "SELECT * FROM page WHERE page_id = ?", (page_id,)
            ).fetchone()
            return self._to_entity(row) if row else None

    def get_many(self, page_ids: list[str]) -> list[Page]:
        """Lấy nhiều trang sách theo danh sách `page_id`."""
        if not page_ids:
            return []
        placeholders = ",".join("?" for _ in page_ids)
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                f"SELECT * FROM page WHERE page_id IN ({placeholders}) ORDER BY page_id",
                tuple(page_ids),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_by_volume(self, volume: int, limit: int = 100, offset: int = 0) -> list[Page]:
        """Lấy danh sách trang thuộc một tập sách cụ thể (1..15)."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                """
                SELECT * FROM page
                WHERE CAST(json_extract(page_metadata, '$.volume') AS INTEGER) = ?
                ORDER BY page_id
                LIMIT ? OFFSET ?
                """,
                (volume, limit, offset),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def search_text(self, keyword: str, limit: int = 20) -> list[Page]:
        """Tìm nhanh trang sách chứa từ khóa trong cột `text`."""
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT * FROM page WHERE text LIKE ? ORDER BY page_id LIMIT ?",
                (f"%{keyword}%", limit),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def count(self) -> int:
        """Tổng số trang sách trong CSDL."""
        with self._db.session(read_only=True) as conn:
            return int(conn.execute("SELECT COUNT(*) FROM page").fetchone()[0])
