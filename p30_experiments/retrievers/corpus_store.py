"""Kho văn bản dùng chung cho các bộ truy xuất (đọc thuần từ 2 tệp SQLite: `vn_history_geography.db` & `vigeotimekg.db`)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
import json
from pathlib import Path
import sqlite3
from typing import Any

from config import DB_PATH, VIGEOTIMEKG_DB_PATH
from p20_vigeotimekg.text_utils import VOLUME_PERIOD_SPANS, normalize_vi


@dataclass
class CorpusDocument:
    """Một tài liệu văn bản đơn vị trong kho tìm kiếm (1 trang sách hoặc 1 điều khoản sắp xếp tỉnh 2025)."""

    doc_id: str
    source_kind: str
    text: str
    norm_tokens: list[str]
    page_id: str | None = None
    external_source: str | None = None
    from_year: int | None = None
    to_year: int | None = None
    provenance_score: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


class CorpusStore:
    """Nạp một lần toàn bộ kho văn bản (9,052 trang sử + 34 điều khoản tỉnh 2025) từ 2 CSDL SQLite."""

    def __init__(
        self,
        source_db_path: Path = DB_PATH,
        kg_db_path: Path = VIGEOTIMEKG_DB_PATH,
        include_legal_2025: bool = True,
    ) -> None:
        """Khởi tạo kho tài liệu thuần từ `vn_history_geography.db` và `vigeotimekg.db` (không phụ thuộc `dung_data`).

        Mục đích: Bảo đảm mọi baseline (BM25, Vector, Hybrid, Static KG, ViGeoTimeKG) chỉ làm việc trên 2 tệp SQLite.
        Nơi dùng: Khởi tạo trong các retriever hoặc truyền dùng chung qua dependency injection.
        """
        self.source_db_path = Path(source_db_path)
        self.kg_db_path = Path(kg_db_path)
        self.include_legal_2025 = include_legal_2025
        self.documents: list[CorpusDocument] = []
        self.by_id: dict[str, CorpusDocument] = {}
        self._load()

    def _load(self) -> None:
        """Đọc 9,052 trang sách từ `vn_history_geography.db` và 34 sự kiện sắp xếp tỉnh 2025 từ `vigeotimekg.db`.

        Nơi dùng: Gọi một lần trong `__init__()`.
        """
        self._load_book_pages()
        if self.include_legal_2025 and self.kg_db_path.exists():
            self._load_legal_2025_from_kg()

    def _load_book_pages(self) -> None:
        """Đọc toàn bộ bảng `page` (15 tập *Lịch sử Việt Nam*) từ `vn_history_geography.db`.

        Nơi dùng: Gọi nội bộ trong `_load()`.
        """
        conn = sqlite3.connect(f"file:{self.source_db_path.as_posix()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                "SELECT page_id, page_metadata, text FROM page ORDER BY page_id"
            ).fetchall()
        finally:
            conn.close()

        for row in rows:
            pid = str(row["page_id"])
            text = str(row["text"] or "")
            meta: dict[str, Any] = {}
            if row["page_metadata"]:
                try:
                    meta = json.loads(row["page_metadata"])
                except (TypeError, ValueError):
                    meta = {}
            vol = int(meta.get("volume") or 0)
            y1, y2 = VOLUME_PERIOD_SPANS.get(vol, (None, None))
            doc = CorpusDocument(
                doc_id=pid,
                source_kind="book",
                text=text,
                norm_tokens=normalize_vi(text).split(),
                page_id=pid,
                external_source=None,
                from_year=y1,
                to_year=y2,
                provenance_score=0.95,
                metadata={"volume": vol, "page_number": meta.get("page_number"), "period": meta.get("period")},
            )
            self.documents.append(doc)
            self.by_id[pid] = doc

    def _load_legal_2025_from_kg(self) -> None:
        """Đọc 34 nút `AdministrativeChange` cấp tỉnh 2025 và các cạnh `successorOf` trực tiếp từ `vigeotimekg.db`.

        Nơi dùng: Gọi nội bộ trong `_load()` để nạp 34 đoạn văn bản Nghị quyết 202/2025 mà không đụng `dung_data`.
        """
        conn = sqlite3.connect(f"file:{self.kg_db_path.as_posix()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            change_rows = conn.execute(
                """
                SELECT node_id, properties
                FROM kg_node
                WHERE node_type = 'AdministrativeChange'
                  AND node_id LIKE 'chg:2025-07-01:p:%'
                ORDER BY node_id
                """
            ).fetchall()

            succ_rows = conn.execute(
                """
                SELECT e.evidence_id AS chg_id, n_to.name AS to_name, n_from.name AS from_name
                FROM kg_edge e
                JOIN kg_node n_to ON e.source_id = n_to.node_id
                JOIN kg_node n_from ON e.target_id = n_from.node_id
                WHERE e.relation = 'successorOf'
                  AND e.evidence_id LIKE 'chg:2025-07-01:p:%'
                ORDER BY e.evidence_id, n_from.name
                """
            ).fetchall()
        finally:
            conn.close()

        from_by_chg: dict[str, list[str]] = defaultdict(list)
        to_by_chg: dict[str, list[str]] = defaultdict(list)
        for r in succ_rows:
            cid = str(r["chg_id"])
            fn = str(r["from_name"])
            tn = str(r["to_name"])
            if fn not in from_by_chg[cid]:
                from_by_chg[cid].append(fn)
            if tn not in to_by_chg[cid]:
                to_by_chg[cid].append(tn)

        for row in change_rows:
            cid = str(row["node_id"])
            props = json.loads(row["properties"]) if row["properties"] else {}
            from_names = from_by_chg.get(cid, [])
            to_names = to_by_chg.get(cid, [])
            to_label = ", ".join(to_names)
            from_label = ", ".join(from_names)
            unchanged = bool(props.get("unchanged_boundary"))
            legal_basis = str(props.get("legal_basis") or "202/2025/QH15")

            if unchanged:
                text = (
                    f"Nghị quyết {legal_basis} (hiệu lực 01/07/2025): "
                    f"{to_label} không thực hiện sáp nhập đơn vị hành chính cấp tỉnh, giữ nguyên địa giới."
                )
            else:
                text = (
                    f"Nghị quyết {legal_basis} (hiệu lực 01/07/2025): "
                    f"Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của {from_label} "
                    f"thành đơn vị hành chính cấp tỉnh mới có tên gọi là {to_label}."
                )
            ext_src = f"Nghị quyết số {legal_basis} | {to_label}"
            doc = CorpusDocument(
                doc_id=cid,
                source_kind="legal_2025",
                text=text,
                norm_tokens=normalize_vi(text).split(),
                page_id=None,
                external_source=ext_src,
                from_year=2025,
                to_year=2025,
                provenance_score=1.0,
                metadata={
                    "change_id": cid,
                    "from_provinces": from_names,
                    "to_provinces": to_names,
                    "unchanged_boundary": unchanged,
                    "legal_basis": legal_basis,
                },
            )
            self.documents.append(doc)
            self.by_id[cid] = doc
