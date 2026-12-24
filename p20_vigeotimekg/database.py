"""Quản lý kết nối SQLite và ghi theo lô cho đồ thị `00_data/vigeotimekg.db`."""

from __future__ import annotations

from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from typing import Iterator

from config import VIGEOTIMEKG_DB_PATH, VIGEOTIMEKG_DIR

from p20_vigeotimekg.models import KgEdge, KgNode

SCHEMA_SQL_PATH = VIGEOTIMEKG_DIR / "sql" / "01_init_vigeotimekg.sql"


class KgDatabase:
    """Lớp quản lý kết nối, khởi tạo schema và nạp hàng loạt nút/cạnh cho `vigeotimekg.db`."""

    def __init__(self, db_path: str | Path = VIGEOTIMEKG_DB_PATH) -> None:
        """Lưu đường dẫn tệp SQLite đích (`00_data/vigeotimekg.db`).

        Nơi dùng: Khởi tạo trong `entrypoint/build_vigeotimekg.py` và các bộ truy xuất thực nghiệm.
        """
        self.db_path = Path(db_path)

    def init_schema(self, reset: bool = False) -> None:
        """Tạo mới (hoặc làm sạch nếu `reset=True`) cấu trúc bảng `kg_node` và `kg_edge`.

        Nơi dùng: Gọi ở đầu `build_vigeotimekg.py` trước khi chạy 3 builder nạp dữ liệu.
        """
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if reset and self.db_path.exists():
            self.db_path.unlink()
        schema_sql = SCHEMA_SQL_PATH.read_text(encoding="utf-8")
        with self.session() as conn:
            conn.executescript(schema_sql)

    @contextmanager
    def session(self, read_only: bool = False) -> Iterator[sqlite3.Connection]:
        """Mở phiên kết nối SQLite có bật `foreign_keys = ON` và tự động commit/rollback.

        Nơi dùng: Gọi trong `upsert_nodes()`, `insert_edges()` và các truy vấn đồ thị.
        """
        if read_only:
            uri = f"file:{self.db_path.as_posix()}?mode=ro"
            conn = sqlite3.connect(uri, uri=True)
        else:
            conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            if not read_only:
                conn.commit()
        except Exception:
            if not read_only:
                conn.rollback()
            raise
        finally:
            conn.close()

    def upsert_nodes(self, nodes: list[KgNode]) -> int:
        """Nạp hàng loạt danh sách `KgNode` vào bảng `kg_node` (giữ bản mới hơn nếu trùng `node_id`).

        Nơi dùng: Gọi từ `admin_builder`, `place_builder`, `history_builder`.
        """
        if not nodes:
            return 0
        rows = [
            (
                n.node_id,
                str(n.node_type),
                n.name,
                n.norm_name,
                n.from_year,
                n.to_year,
                n.from_date,
                n.to_date,
                n.lat,
                n.lon,
                n.confidence,
                n.source_layer,
                json.dumps(n.properties, ensure_ascii=False),
            )
            for n in nodes
        ]
        with self.session() as conn:
            conn.executemany(
                """
                INSERT INTO kg_node (
                    node_id, node_type, name, norm_name,
                    from_year, to_year, from_date, to_date,
                    lat, lon, confidence, source_layer, properties
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(node_id) DO UPDATE SET
                    name = excluded.name,
                    norm_name = excluded.norm_name,
                    from_year = COALESCE(excluded.from_year, kg_node.from_year),
                    to_year = COALESCE(excluded.to_year, kg_node.to_year),
                    from_date = COALESCE(excluded.from_date, kg_node.from_date),
                    to_date = COALESCE(excluded.to_date, kg_node.to_date),
                    lat = COALESCE(excluded.lat, kg_node.lat),
                    lon = COALESCE(excluded.lon, kg_node.lon),
                    confidence = COALESCE(excluded.confidence, kg_node.confidence),
                    properties = excluded.properties
                """,
                rows,
            )
        return len(rows)

    def insert_edges(self, edges: list[KgEdge]) -> int:
        """Nạp hàng loạt danh sách `KgEdge` vào bảng `kg_edge` (bỏ qua cạnh trùng theo `uq_kg_edge_unique`).

        Nơi dùng: Gọi từ `admin_builder`, `place_builder`, `history_builder`.
        """
        if not edges:
            return 0
        rows = [
            (
                e.source_id,
                str(e.relation),
                e.target_id,
                e.from_year,
                e.to_year,
                e.from_date,
                e.to_date,
                e.confidence,
                e.evidence_id,
                json.dumps(e.properties, ensure_ascii=False),
            )
            for e in edges
        ]
        with self.session() as conn:
            conn.executemany(
                """
                INSERT OR IGNORE INTO kg_edge (
                    source_id, relation, target_id,
                    from_year, to_year, from_date, to_date,
                    confidence, evidence_id, properties
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rows,
            )
        return len(rows)
