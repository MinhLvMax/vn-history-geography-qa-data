"""Entrypoint xây dựng đồ thị không–thời gian `00_data/vigeotimekg.db` từ `vn_history_geography.db` + `dung_data`.

Bấm nút Run ▶ trực tiếp trên tệp này trong PyCharm (hoặc chạy `python 20_vigeotimekg/entrypoint/build_vigeotimekg.py`)
để tạo mới toàn bộ đồ thị ViGeoTimeKG theo đúng 10 class & 10 quan hệ của `main.tex`, kiểm tra toàn vẹn khóa ngoại
và xuất báo cáo thống kê đồ thị sang `exports/reports/04_vigeotimekg_statistics.md`.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
import sys
import time

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, DUNG_DATA_DIR, REPORTS_DIR, VIGEOTIMEKG_DB_PATH
from p20_vigeotimekg.builders import build_admin_layer, build_history_layer, build_place_layer
from p20_vigeotimekg.database import KgDatabase


def _collect_and_export_stats(
    db: KgDatabase,
    report_path: Path,
    elapsed_sec: float,
    linked_place: int,
    linked_admin: int,
    new_book_place: int,
) -> dict[str, object]:
    """Kiểm tra toàn vẹn SQLite (`foreign_key_check`, `integrity_check`), thống kê 10 class & 10 quan hệ và xuất `.md`.

    Nơi dùng: Gọi ở cuối `main()` sau khi hoàn tất 3 builder.
    """
    with db.session(read_only=True) as conn:
        fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_errors:
            raise RuntimeError(f"Lỗi khóa ngoại trong vigeotimekg.db: {fk_errors[:5]}")
        integrity = conn.execute("PRAGMA integrity_check;").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"Lỗi integrity_check: {integrity}")

        total_nodes = int(conn.execute("SELECT COUNT(*) FROM kg_node").fetchone()[0])
        total_edges = int(conn.execute("SELECT COUNT(*) FROM kg_edge").fetchone()[0])
        geo_nodes = int(
            conn.execute("SELECT COUNT(*) FROM kg_node WHERE lat IS NOT NULL AND lon IS NOT NULL").fetchone()[0]
        )
        temporal_nodes = int(
            conn.execute("SELECT COUNT(*) FROM kg_node WHERE from_year IS NOT NULL OR to_year IS NOT NULL").fetchone()[0]
        )
        temporal_edges = int(
            conn.execute("SELECT COUNT(*) FROM kg_edge WHERE from_year IS NOT NULL OR to_year IS NOT NULL").fetchone()[0]
        )

        node_counts = [
            (r["node_type"], int(r["cnt"]))
            for r in conn.execute(
                "SELECT node_type, COUNT(*) AS cnt FROM kg_node GROUP BY node_type ORDER BY cnt DESC"
            ).fetchall()
        ]
        edge_counts = [
            (r["relation"], int(r["cnt"]))
            for r in conn.execute(
                "SELECT relation, COUNT(*) AS cnt FROM kg_edge GROUP BY relation ORDER BY cnt DESC"
            ).fetchall()
        ]
        layer_counts = [
            (r["source_layer"], int(r["cnt"]))
            for r in conn.execute(
                "SELECT source_layer, COUNT(*) AS cnt FROM kg_node GROUP BY source_layer ORDER BY cnt DESC"
            ).fetchall()
        ]

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# 04. Thống kê Đồ thị Không–Thời gian ViGeoTimeKG (`00_data/vigeotimekg.db`)",
        "",
        f"- **Thời điểm khởi tạo:** `{now_str}` (thời gian chạy: `{elapsed_sec:.2f}s`)",
        f"- **Tệp CSDL:** `00_data/vigeotimekg.db` (`PRAGMA integrity_check = ok`, `0` lỗi khóa ngoại)",
        f"- **Tổng số nút (`kg_node`):** **{total_nodes:,}** (trong đó có tọa độ `lat/lon`: **{geo_nodes:,}** · có mốc năm: **{temporal_nodes:,}**)",
        f"- **Tổng số cạnh (`kg_edge`):** **{total_edges:,}** (có mốc năm: **{temporal_edges:,}**)",
        f"- **Liên kết thực thể `Location` từ sách 15 tập:** khớp `PlaceIdentity` anh Dũng: **{linked_place:,}** lượt · khớp `AdministrativeUnit`: **{linked_admin:,}** lượt · giữ thành `PlaceIdentity` sách cổ: **{new_book_place:,}** nút duy nhất.",
        "",
        "## 1. Phân bố nút theo 10 Class (`main.tex`)",
        "",
        "| Class (`node_type`) | Số lượng nút |",
        "| :--- | ---: |",
        *[f"| `{t}` | **{c:,}** |" for t, c in node_counts],
        "",
        "## 2. Phân bố cạnh theo 10 Quan hệ (`main.tex`)",
        "",
        "| Quan hệ (`relation`) | Số lượng cạnh |",
        "| :--- | ---: |",
        *[f"| `{r}` | **{c:,}** |" for r, c in edge_counts],
        "",
        "## 3. Phân bố nút theo lớp nguồn dữ liệu (`source_layer`)",
        "",
        "| Nguồn (`source_layer`) | Số lượng nút |",
        "| :--- | ---: |",
        *[f"| `{l}` | **{c:,}** |" for l, c in layer_counts],
        "",
    ]
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")

    return {
        "total_nodes": total_nodes,
        "total_edges": total_edges,
        "node_counts": node_counts,
        "edge_counts": edge_counts,
        "geo_nodes": geo_nodes,
        "temporal_nodes": temporal_nodes,
        "temporal_edges": temporal_edges,
    }


def main() -> None:
    """Khởi tạo `00_data/vigeotimekg.db`, chạy 3 builder theo thứ tự và xuất báo cáo thống kê đồ thị.

    Nơi dùng: Chạy trực tiếp bằng PyCharm Run ▶ hoặc `python 20_vigeotimekg/entrypoint/build_vigeotimekg.py`.
    """
    t0 = time.perf_counter()
    db = KgDatabase(VIGEOTIMEKG_DB_PATH)
    print(f"[1/4] Khởi tạo schema mới tại {db.db_path} ...")
    db.init_schema(reset=True)

    print(f"[2/4] Nạp tầng Hành chính 2025 từ {DUNG_DATA_DIR} ...")
    admin_res = build_admin_layer(db, DUNG_DATA_DIR)
    print(f"      -> {admin_res.node_count:,} nút, {admin_res.edge_count:,} cạnh hành chính.")

    print(f"[3/4] Nạp tầng 525 Địa danh GIS & Phả hệ 2025 ...")
    place_res = build_place_layer(db, admin_res, DUNG_DATA_DIR)
    print(f"      -> {place_res.node_count:,} nút, {place_res.edge_count:,} cạnh địa danh/ánh xạ.")

    print(f"[4/4] Nạp tầng 9,052 trang sử & sự kiện từ {DB_PATH} ...")
    hist_res = build_history_layer(db, admin_res, place_res, DB_PATH)
    print(
        f"      -> {hist_res.evidence_pages:,} trang, {hist_res.events_created:,} sự kiện, "
        f"khớp Place={hist_res.linked_to_dung_place:,}, khớp Admin={hist_res.linked_to_dung_admin:,}, "
        f"địa danh cổ mới={hist_res.created_book_place:,}."
    )

    elapsed = time.perf_counter() - t0
    report_path = REPORTS_DIR / "04_vigeotimekg_statistics.md"
    stats = _collect_and_export_stats(
        db=db,
        report_path=report_path,
        elapsed_sec=elapsed,
        linked_place=hist_res.linked_to_dung_place,
        linked_admin=hist_res.linked_to_dung_admin,
        new_book_place=hist_res.created_book_place,
    )
    print(
        f"\nHOÀN TẤT trong {elapsed:.2f}s! Tổng: {stats['total_nodes']:,} nút · "
        f"{stats['total_edges']:,} cạnh · Báo cáo: {report_path}"
    )


if __name__ == "__main__":
    main()
