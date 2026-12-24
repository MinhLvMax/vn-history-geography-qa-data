"""Entity và Repository cho bảng `chunk` (`id`, `text`, `embed`, `metadata`) dùng chung cho mọi nguồn."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
import json
import sqlite3
from typing import Any, Iterable

from p10_annotation.database import SqliteDatabase
from p10_annotation.repositories.base import parse_datetime

_CREATE_CHUNK_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS chunk (
    id         TEXT PRIMARY KEY,
    text       TEXT NOT NULL,
    embed      BLOB,
    metadata   TEXT NOT NULL DEFAULT '{}',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


@dataclass
class ChunkRecord:
    """Một đoạn văn bản (chunk) thống nhất cho mọi nguồn dữ liệu lưu trong bảng `chunk`."""

    id: str
    text: str
    embed: bytes | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime | None = None


class ChunkRepository:
    """Kho lưu trữ và truy xuất bảng `chunk` trong `vn_history_geography.db`."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `ChunkRepository`.

        Nơi dùng: Khởi tạo trong pipeline tạo/nhúng chunk (`p15_chunking`) và các bộ truy xuất (`p30_experiments`).
        """
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> ChunkRecord:
        """Chuyển một dòng `sqlite3.Row` của bảng `chunk` thành đối tượng `ChunkRecord`.

        Nơi dùng: Gọi nội bộ bởi các phương thức truy vấn danh sách `chunk`.
        """
        raw_meta = row["metadata"]
        try:
            meta = json.loads(raw_meta) if raw_meta else {}
        except (TypeError, ValueError):
            meta = {}
        raw_embed = row["embed"]
        return ChunkRecord(
            id=str(row["id"]),
            text=str(row["text"]),
            embed=bytes(raw_embed) if raw_embed is not None else None,
            metadata=meta if isinstance(meta, dict) else {},
            created_at=parse_datetime(row["created_at"]),
        )

    def ensure_table(self) -> None:
        """Bảo đảm bảng `chunk` đã tồn tại trong CSDL trước khi ghi dữ liệu.

        Nơi dùng: Gọi đầu pipeline `p15_chunking/entrypoint/build_chunks.py`.
        """
        with self._db.session() as conn:
            conn.execute(_CREATE_CHUNK_TABLE_SQL)

    def clear_all(self) -> int:
        """Xóa toàn bộ bản ghi trong bảng `chunk` (dùng khi chạy cờ `--rebuild`).

        Nơi dùng: Gọi bởi `build_chunks.py` khi người dùng yêu cầu dựng lại toàn bộ chunk.
        """
        with self._db.session() as conn:
            cur = conn.execute("DELETE FROM chunk")
            return int(cur.rowcount)

    def upsert_many(self, chunks: Iterable[ChunkRecord]) -> int:
        """Thêm mới hoặc cập nhật hàng loạt bản ghi `ChunkRecord` vào bảng `chunk`.

        Nơi dùng: Gọi sau khi chia đoạn sách hoặc văn bản luật trong `build_chunks.py`.
        """
        rows = [
            (
                c.id,
                c.text,
                c.embed,
                json.dumps(c.metadata, ensure_ascii=False),
            )
            for c in chunks
        ]
        if not rows:
            return 0
        with self._db.session() as conn:
            conn.executemany(
                """
                INSERT INTO chunk (id, text, embed, metadata)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    text = excluded.text,
                    embed = COALESCE(excluded.embed, chunk.embed),
                    metadata = excluded.metadata
                """,
                rows,
            )
            return len(rows)

    def update_embeddings(self, items: Iterable[tuple[str, bytes, dict[str, Any]]]) -> int:
        """Cập nhật hàng loạt cột `embed` và `metadata` (`model_name`, `dimension`) cho các chunk đã nhúng xong.

        Nơi dùng: Gọi theo từng batch trong `ChunkEmbedder` để tự động lưu checkpoint khi nhúng.
        """
        rows = [
            (embed_bytes, json.dumps(meta, ensure_ascii=False), chunk_id)
            for chunk_id, embed_bytes, meta in items
        ]
        if not rows:
            return 0
        with self._db.session() as conn:
            conn.executemany(
                "UPDATE chunk SET embed = ?, metadata = ? WHERE id = ?",
                rows,
            )
            return len(rows)

    def list_all(self, include_embed: bool = True) -> list[ChunkRecord]:
        """Đọc toàn bộ bản ghi trong bảng `chunk` (tùy chọn bỏ qua BLOB `embed` để tiết kiệm RAM).

        Nơi dùng: Gọi khi nạp kho tìm kiếm hoặc kiểm tra thống kê chunk.
        """
        cols = (
            "id, text, embed, metadata, created_at"
            if include_embed
            else "id, text, NULL AS embed, metadata, created_at"
        )
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(f"SELECT {cols} FROM chunk ORDER BY id").fetchall()
            return [self._to_entity(r) for r in rows]

    def list_unembedded(self, model_name: str | None = None) -> list[ChunkRecord]:
        """Lấy các chunk chưa có vector `embed` (hoặc có `model_name` khác mục tiêu) để chạy nhúng bổ sung.

        Nơi dùng: Gọi trong `ChunkEmbedder.embed_pending()` để tự động tiếp tục khi chạy lại.
        """
        with self._db.session(read_only=True) as conn:
            if not model_name:
                rows = conn.execute(
                    "SELECT id, text, NULL AS embed, metadata, created_at FROM chunk WHERE embed IS NULL ORDER BY id"
                ).fetchall()
                return [self._to_entity(r) for r in rows]

            all_rows = conn.execute(
                "SELECT id, text, CASE WHEN embed IS NULL THEN 0 ELSE 1 END AS has_embed, metadata, created_at "
                "FROM chunk ORDER BY id"
            ).fetchall()
            pending: list[ChunkRecord] = []
            for r in all_rows:
                raw_meta = r["metadata"]
                try:
                    meta = json.loads(raw_meta) if raw_meta else {}
                except (TypeError, ValueError):
                    meta = {}
                if not int(r["has_embed"]) or meta.get("model_name") != model_name:
                    pending.append(
                        ChunkRecord(
                            id=str(r["id"]),
                            text=str(r["text"]),
                            embed=None,
                            metadata=meta if isinstance(meta, dict) else {},
                            created_at=parse_datetime(r["created_at"]),
                        )
                    )
            return pending

    def count(self) -> int:
        """Đếm tổng số bản ghi hiện có trong bảng `chunk`.

        Nơi dùng: Hiển thị thống kê tiến độ sau khi tạo/nhúng chunk.
        """
        with self._db.session(read_only=True) as conn:
            return int(conn.execute("SELECT COUNT(*) FROM chunk").fetchone()[0])

    def count_embedded(self) -> int:
        """Đếm số bản ghi đã có vector `embed` (`embed IS NOT NULL`) trong bảng `chunk`.

        Nơi dùng: Hiển thị tiến độ nhúng trong `build_chunks.py`.
        """
        with self._db.session(read_only=True) as conn:
            return int(conn.execute("SELECT COUNT(*) FROM chunk WHERE embed IS NOT NULL").fetchone()[0])
