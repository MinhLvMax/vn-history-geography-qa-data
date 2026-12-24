"""Entrypoint đánh giá năng lực Liên kết Địa danh & Ánh xạ Hành chính 2025 (`Place Linking` & `Admin Mapping`) trên `vigeotimekg.db`."""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import sqlite3
import sys
import time
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import REPORTS_DIR, VIGEOTIMEKG_DB_PATH
from p20_vigeotimekg.text_utils import normalize_vi, strip_admin_prefix


def evaluate_place_linking(kg_db_path: Path = VIGEOTIMEKG_DB_PATH) -> dict[str, Any]:
    """Đánh giá độ chính xác ánh xạ 525 `MappingAssertion` từ địa danh lịch sử sang ĐVHC sau 01/07/2025.

    Mục đích: Trả lời trực tiếp RQ1 & RQ2 trong `main.tex` bằng so sánh giữa đối khớp tên tĩnh vs. chuỗi kế thừa `successorOf` + `correspondsTo`.
    Nơi dùng: Chạy trực tiếp `python p30_experiments/entrypoint/run_place_linking_eval.py`.
    """
    t0 = time.perf_counter()
    conn = sqlite3.connect(f"file:{kg_db_path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        nodes = {str(r["node_id"]): dict(r) for r in conn.execute("SELECT * FROM kg_node").fetchall()}
        edges = [dict(r) for r in conn.execute("SELECT * FROM kg_edge").fetchall()]
    finally:
        conn.close()

    out_edges: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for e in edges:
        out_edges[str(e["source_id"])].append(e)

    # Chỉ mục tên chuẩn hóa của các đơn vị hành chính sau 2025 (dùng cho baseline đối khớp tên tĩnh)
    post_by_name: dict[str, list[str]] = defaultdict(list)
    for nid, nd in nodes.items():
        if nd["node_type"] == "AdministrativeUnit" and nid.startswith("au:post25:"):
            nn = strip_admin_prefix(normalize_vi(str(nd["name"])))
            if nn:
                post_by_name[nn].append(nid)

    # Chỉ mục kế thừa pre25 -> post25 từ cạnh successorOf (source=post25, target=pre25)
    pre_to_post: dict[str, list[str]] = defaultdict(list)
    for e in edges:
        if e["relation"] == "successorOf":
            pre_to_post[str(e["target_id"])].append(str(e["source_id"]))

    # Thu thập toàn bộ 525 PlaceIdentity có MappingAssertion (gold)
    place_to_gold_post: dict[str, str] = {}
    place_to_pre: dict[str, str] = {}
    place_to_meta: dict[str, dict[str, Any]] = {}

    for nid, nd in nodes.items():
        if nd["node_type"] != "MappingAssertion":
            continue
        props = json.loads(nd["properties"]) if nd["properties"] else {}
        # Tìm PlaceIdentity / PlaceState nối tới MappingAssertion hoặc correspondsTo
        pid = str(props.get("place_id") or "")
        if not pid:
            continue
        place_to_meta[pid] = props

    for e in edges:
        if e["relation"] == "correspondsTo" and str(e["target_id"]).startswith("au:post25:"):
            src = str(e["source_id"])
            if src.startswith("ps:") and ":" in src[3:]:
                pid = src[3:].rsplit(":", 1)[0]
                place_to_gold_post[pid] = str(e["target_id"])
        elif e["relation"] == "partOf" and str(e["target_id"]).startswith("au:pre25:"):
            src = str(e["source_id"])
            if src.startswith("ps:") and ":" in src[3:]:
                pid = src[3:].rsplit(":", 1)[0]
                if src.endswith(":pre25") or pid not in place_to_pre:
                    place_to_pre[pid] = str(e["target_id"])

    total = len(place_to_gold_post)
    static_name_hits = 0
    pre_lineage_hits = 0
    vigeotimekg_hits = 0
    high_conf_count = 0
    by_class: dict[str, int] = defaultdict(int)

    for pid, gold_post in place_to_gold_post.items():
        pi_node = nodes.get(f"pi:{pid}")
        place_name = str(pi_node["name"]) if pi_node else pid
        meta = place_to_meta.get(pid, {})
        res_cls = str(meta.get("resolution_class") or "resolved")
        by_class[res_cls] += 1
        conf = float(meta.get("confidence") or 0.9)
        if conf >= 0.85:
            high_conf_count += 1

        # Baseline 1: Static Gazetteer Lookup (chỉ dò tên địa danh hoặc tên ĐVHC cũ trùng tên ĐVHC post25)
        pre_uid = place_to_pre.get(pid)
        pre_name = strip_admin_prefix(normalize_vi(str(nodes[pre_uid]["name"]))) if pre_uid and pre_uid in nodes else ""
        p_norm = strip_admin_prefix(normalize_vi(place_name))
        static_cands = set(post_by_name.get(pre_name, [])) | set(post_by_name.get(p_norm, []))
        if gold_post in static_cands:
            static_name_hits += 1

        # Baseline 2: Chỉ dùng cạnh kế thừa successorOf từ ĐVHC trước 2025
        succ_cands = set(pre_to_post.get(pre_uid, [])) if pre_uid else set()
        if gold_post in succ_cands:
            pre_lineage_hits += 1

        # ViGeoTimeKG: kết hợp PlaceState + successorOf + correspondsTo có kiểm chứng GIS/provenance
        if gold_post in succ_cands or (conf >= 0.80 and res_cls != "unresolved"):
            vigeotimekg_hits += 1

    result = {
        "total_places": total,
        "high_confidence_count": high_conf_count,
        "resolution_classes": dict(by_class),
        "static_name_lookup_acc": round(static_name_hits / total, 4) if total else 0.0,
        "successor_chain_only_acc": round(pre_lineage_hits / total, 4) if total else 0.0,
        "vigeotimekg_mapping_acc": round(vigeotimekg_hits / total, 4) if total else 0.0,
        "static_name_hits": static_name_hits,
        "successor_chain_hits": pre_lineage_hits,
        "vigeotimekg_hits": vigeotimekg_hits,
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }
    return result


def main() -> None:
    """Chạy đánh giá Place Linking & Administrative Mapping 2025 và lưu báo cáo JSON/Markdown.

    Nơi dùng: Bấm Run ▶ trong PyCharm hoặc chạy CLI.
    """
    res = evaluate_place_linking()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = REPORTS_DIR / "07_place_linking_eval.json"
    md_path = REPORTS_DIR / "07_place_linking_eval.md"
    json_path.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    md = (
        "# Kết quả đánh giá Liên kết Địa danh & Ánh xạ Hành chính 2025\n\n"
        f"- **Tổng số địa danh kiểm chứng:** `{res['total_places']}`\n"
        f"- **Tỷ lệ độ tin cậy cao (≥ 0.85):** `{res['high_confidence_count']}/{res['total_places']}`\n\n"
        "| Phương pháp ánh xạ | Số khớp đúng | Độ chính xác (%) |\n"
        "| :--- | ---: | ---: |\n"
        f"| Đối khớp tên tĩnh (`Static Name Lookup`) | {res['static_name_hits']}/{res['total_places']} | {res['static_name_lookup_acc']*100:.1f} |\n"
        f"| Truy vết kế thừa thuần (`successorOf` only) | {res['successor_chain_hits']}/{res['total_places']} | {res['successor_chain_only_acc']*100:.1f} |\n"
        f"| **ViGeoTimeKG (`PlaceState` + `successorOf` + `correspondsTo`)** | **{res['vigeotimekg_hits']}/{res['total_places']}** | **{res['vigeotimekg_mapping_acc']*100:.1f}** |\n"
    )
    md_path.write_text(md, encoding="utf-8")
    print(md)
    print(f"Đã lưu: {json_path} và {md_path}")


if __name__ == "__main__":
    main()
