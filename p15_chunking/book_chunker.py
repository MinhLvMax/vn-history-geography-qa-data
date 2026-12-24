"""Hợp nhất toàn bộ các trang theo từng tập sách (`tap_01`..`tap_15`) và chia chunk có overlap kèm ánh xạ `page_ids`."""

from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3
import sys
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH
from p10_annotation.repositories import ChunkRecord
from p15_chunking.text_splitter import TokenOverlapSplitter

_VOLUME_PERIOD_SPANS: dict[int, tuple[int | None, int | None]] = {
    1: (-700, 938),
    2: (939, 1400),
    3: (1400, 1592),
    4: (1600, 1802),
    5: (1802, 1858),
    6: (1858, 1896),
    7: (1897, 1918),
    8: (1919, 1930),
    9: (1930, 1945),
    10: (1945, 1950),
    11: (1951, 1954),
    12: (1954, 1965),
    13: (1965, 1975),
    14: (1975, 1986),
    15: (1986, 2000),
}


@dataclass(frozen=True)
class _PageSpan:
    """Khoảng vị trí ký tự `[start_char, end_char)` của một trang sách trong văn bản tập sách đã hợp nhất."""

    start_char: int
    end_char: int
    page_id: str
    page_number: int | None


class BookChunker:
    """Đọc bảng `page`, hợp nhất nội dung theo từng tập sách và chia đoạn chồng lấn vừa khung token mô hình."""

    def __init__(
        self,
        db_path: Path = DB_PATH,
        splitter: TokenOverlapSplitter | None = None,
    ) -> None:
        """Khởi tạo đường dẫn CSDL sách và bộ chia đoạn `TokenOverlapSplitter`.

        Nơi dùng: Gọi trong `p15_chunking/entrypoint/build_chunks.py`.
        """
        self.db_path = Path(db_path)
        self.splitter = splitter or TokenOverlapSplitter(max_tokens=200, overlap_tokens=35)

    @staticmethod
    def _map_chunk_to_pages(
        chunk_start: int,
        chunk_end: int,
        page_spans: list[_PageSpan],
        page_starts: list[int],
    ) -> tuple[list[str], str | None]:
        """Tìm danh sách `page_ids` giao với `[chunk_start, chunk_end)` và trang chiếm nhiều ký tự nhất (`primary_page_id`).

        Nơi dùng: Gọi nội bộ trong `build_chunks()` để giữ nguyên khả năng truy vết trang sách cho mọi chunk vắt ngang trang.
        """
        idx = max(0, bisect_right(page_starts, chunk_start) - 1)
        page_ids: list[str] = []
        best_page_id: str | None = None
        best_overlap = -1

        while idx < len(page_spans):
            ps = page_spans[idx]
            if ps.start_char >= chunk_end:
                break
            ov = min(chunk_end, ps.end_char) - max(chunk_start, ps.start_char)
            if ov > 0:
                page_ids.append(ps.page_id)
                if ov > best_overlap:
                    best_overlap = ov
                    best_page_id = ps.page_id
            idx += 1

        return page_ids, best_page_id

    def build_chunks(self) -> list[ChunkRecord]:
        """Hợp nhất toàn bộ 15 tập sách từ bảng `page` và chia thành danh sách `ChunkRecord` có `metadata` đầy đủ.

        Nơi dùng: Gọi trong `build_chunks.py` trước khi lưu vào bảng `chunk`.
        """
        conn = sqlite3.connect(f"file:{self.db_path.as_posix()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                "SELECT page_id, page_metadata, text FROM page ORDER BY page_id"
            ).fetchall()
        finally:
            conn.close()

        grouped: dict[int, list[tuple[int, str, str, dict[str, Any]]]] = defaultdict(list)
        for row in rows:
            pid = str(row["page_id"])
            text = str(row["text"] or "").strip()
            if not text:
                continue
            try:
                meta = json.loads(row["page_metadata"]) if row["page_metadata"] else {}
            except (TypeError, ValueError):
                meta = {}
            vol = int(meta.get("volume") or 0)
            if vol <= 0 and pid.startswith("tap_"):
                try:
                    vol = int(pid.split("_")[1])
                except (IndexError, ValueError):
                    vol = 0
            page_num = int(meta.get("page_number") or 0)
            grouped[vol].append((page_num, pid, text, meta))

        all_chunks: list[ChunkRecord] = []
        for vol in sorted(grouped.keys()):
            pages = sorted(grouped[vol], key=lambda item: (item[0], item[1]))
            if not pages:
                continue

            first_meta = pages[0][3]
            book_name = str(first_meta.get("book_name") or f"Lịch sử Việt Nam tập {vol:02d}")
            period = str(first_meta.get("period") or "")
            from_year, to_year = _VOLUME_PERIOD_SPANS.get(vol, (None, None))
            source_id = f"tap_{vol:02d}"

            # Hợp nhất nội dung toàn tập sách thành 1 chuỗi liền mạch, ghi lại chính xác ranh giới từng trang
            parts: list[str] = []
            page_spans: list[_PageSpan] = []
            cursor = 0
            for page_num, pid, p_text, _ in pages:
                if parts:
                    parts.append("\n")
                    cursor += 1
                start_pos = cursor
                parts.append(p_text)
                cursor += len(p_text)
                page_spans.append(
                    _PageSpan(
                        start_char=start_pos,
                        end_char=cursor,
                        page_id=pid,
                        page_number=page_num if page_num > 0 else None,
                    )
                )

            merged_text = "".join(parts)
            page_starts = [ps.start_char for ps in page_spans]
            spans = self.splitter.split(merged_text)

            for c_idx, sp in enumerate(spans):
                page_ids, primary_page_id = self._map_chunk_to_pages(
                    sp.start_char, sp.end_char, page_spans, page_starts
                )
                chunk_id = f"book:{source_id}:chunk_{c_idx + 1:05d}"
                chunk_meta: dict[str, Any] = {
                    "source_kind": "book",
                    "source_id": source_id,
                    "volume": vol,
                    "book_name": book_name,
                    "period": period,
                    "from_year": from_year,
                    "to_year": to_year,
                    "page_ids": page_ids,
                    "primary_page_id": primary_page_id,
                    "chunk_index": c_idx,
                    "token_count": sp.token_count,
                    "start_char": sp.start_char,
                    "end_char": sp.end_char,
                }
                all_chunks.append(
                    ChunkRecord(
                        id=chunk_id,
                        text=sp.text,
                        embed=None,
                        metadata=chunk_meta,
                    )
                )

        return all_chunks
