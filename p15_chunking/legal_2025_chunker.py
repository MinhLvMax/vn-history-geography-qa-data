"""Tạo các `ChunkRecord` từ 34 điều khoản sắp xếp tỉnh 2025 (Nghị quyết 202/2025/QH15) trong `vigeotimekg.db`."""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import sqlite3
import sys
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import VIGEOTIMEKG_DB_PATH
from p10_annotation.repositories import ChunkRecord
from p15_chunking.text_splitter import TokenOverlapSplitter


class Legal2025Chunker:
    """Đọc 34 sự kiện sáp nhập hành chính cấp tỉnh năm 2025 từ `vigeotimekg.db` và đóng gói thành `ChunkRecord`."""

    def __init__(
        self,
        kg_db_path: Path = VIGEOTIMEKG_DB_PATH,
        splitter: TokenOverlapSplitter | None = None,
    ) -> None:
        """Khởi tạo đường dẫn `vigeotimekg.db` và bộ chia đoạn `TokenOverlapSplitter`.

        Nơi dùng: Gọi trong `p15_chunking/entrypoint/build_chunks.py` để lưu nguồn 2025 vào chung bảng `chunk`.
        """
        self.kg_db_path = Path(kg_db_path)
        self.splitter = splitter or TokenOverlapSplitter(max_tokens=200, overlap_tokens=35)

    def build_chunks(self) -> list[ChunkRecord]:
        """Trích xuất 34 đoạn Nghị quyết 202/2025/QH15 từ `vigeotimekg.db` và chuyển thành danh sách `ChunkRecord`.

        Nơi dùng: Gọi trong `build_chunks.py` cùng với `BookChunker` để nạp mọi nguồn vào bảng `chunk`.
        """
        if not self.kg_db_path.exists():
            return []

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

        chunks: list[ChunkRecord] = []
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
                full_text = (
                    f"Nghị quyết {legal_basis} (hiệu lực 01/07/2025): "
                    f"{to_label} không thực hiện sáp nhập đơn vị hành chính cấp tỉnh, giữ nguyên địa giới."
                )
            else:
                full_text = (
                    f"Nghị quyết {legal_basis} (hiệu lực 01/07/2025): "
                    f"Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của {from_label} "
                    f"thành đơn vị hành chính cấp tỉnh mới có tên gọi là {to_label}."
                )

            ext_src = f"Nghị quyết số {legal_basis} | {to_label}"
            spans = self.splitter.split(full_text)
            for c_idx, sp in enumerate(spans):
                chunk_id = f"legal_2025:{cid}:chunk_{c_idx + 1:03d}"
                meta: dict[str, Any] = {
                    "source_kind": "legal_2025",
                    "source_id": cid,
                    "change_id": cid,
                    "external_source": ext_src,
                    "from_provinces": from_names,
                    "to_provinces": to_names,
                    "unchanged_boundary": unchanged,
                    "legal_basis": legal_basis,
                    "from_year": 2025,
                    "to_year": 2025,
                    "chunk_index": c_idx,
                    "token_count": sp.token_count,
                }
                chunks.append(
                    ChunkRecord(
                        id=chunk_id,
                        text=sp.text,
                        embed=None,
                        metadata=meta,
                    )
                )
        return chunks
