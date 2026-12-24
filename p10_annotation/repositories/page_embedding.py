"""Entity và Repository cho bảng `page_embedding`."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import sqlite3

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import parse_datetime


@dataclass
class PageEmbedding:
    """Vector biểu diễn ngữ nghĩa của một trang sách (bảng `page_embedding`)."""

    page_id: str
    provider: str
    model_name: str
    dimension: int
    vector_data: bytes
    token_count: int | None = None
    id: int | None = None
    created_at: datetime | None = None


class PageEmbeddingRepository:
    """Kho truy xuất vector nhúng của các trang sách (bảng `page_embedding`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `PageEmbeddingRepository`. Dùng khi cần tra cứu vector của trang sách."""
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> PageEmbedding:
        """Chuyển một dòng `sqlite3.Row` của bảng `page_embedding` thành đối tượng `PageEmbedding`. Dùng nội bộ ở `get_by_page_id()`."""
        return PageEmbedding(
            id=int(row["id"]),
            page_id=row["page_id"],
            provider=row["provider"],
            model_name=row["model_name"],
            dimension=int(row["dimension"]),
            token_count=int(row["token_count"]) if row["token_count"] is not None else None,
            vector_data=bytes(row["vector_data"]),
            created_at=parse_datetime(row["created_at"]),
        )

    def get_by_page_id(
        self, page_id: str, model_name: str | None = None
    ) -> list[PageEmbedding]:
        """Lấy các vector embedding gắn với một `page_id`."""
        with self._db.session(read_only=True) as conn:
            if model_name:
                rows = conn.execute(
                    "SELECT * FROM page_embedding WHERE page_id = ? AND model_name = ? ORDER BY id",
                    (page_id, model_name),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM page_embedding WHERE page_id = ? ORDER BY id",
                    (page_id,),
                ).fetchall()
            return [self._to_entity(r) for r in rows]

    def count(self) -> int:
        """Tổng số bản ghi vector embedding."""
        with self._db.session(read_only=True) as conn:
            return int(conn.execute("SELECT COUNT(*) FROM page_embedding").fetchone()[0])
