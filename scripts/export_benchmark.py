"""Xuất bộ benchmark QA từ 00_data/vn_history_geography.db ra thư mục exports/ (chỉ đọc DB, không ghi đè).

Hỗ trợ 3 chế độ truy xuất (`--mode`):
  - `all` (mặc định): Xuất toàn bộ câu hỏi trong `qa_question`.
  - `human-gold` (hoặc `--only-human-verified`): Chỉ xuất các câu đã có phiếu `human` đạt `verified` & `2/2/2`
    (ưu tiên vai trò `adjudicator` trước `annotator`).
  - `hybrid-gold`: Áp dụng quy tắc 3 tầng — ưu tiên phiếu `human` (`adjudicator` > `annotator`, phủ quyết mọi
    phiếu `llm` cũ); nếu chưa có phiếu `human` thì chỉ lấy câu có đủ `--min-llm-consensus` (mặc định 3) LLM
    đồng thuận tuyệt đối `verified` & `2/2/2` và không có bất kỳ LLM nào gắn cờ.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from config import DB_PATH, EXPORTS_DIR


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    """Ghi danh sách bản ghi ra tệp `.jsonl` (mỗi dòng là 1 đối tượng JSON, giữ nguyên tiếng Việt).

    Nơi dùng: Gọi trong `main()` để xuất các tệp `*.jsonl`, `*_dev.jsonl`, `*_test.jsonl`.
    """
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        for row in rows:
            stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def _is_gold_pass_annotation(ann: dict[str, Any]) -> bool:
    """Kiểm tra một phiếu chấm có đạt chuẩn `verified` và điểm tuyệt đối `2/2/2` hay không.

    Nơi dùng: Gọi nội bộ trong `evaluate_gold_decision()`.
    """
    return (
        ann["status"] == "verified"
        and ann["correctness"] == 2
        and ann["evidence_sufficiency"] == 2
        and ann["temporal_correctness"] == 2
    )


def evaluate_gold_decision(
    annotations: list[dict[str, Any]],
    mode: str = "all",
    min_llm_consensus: int = 3,
) -> tuple[bool, str]:
    """Đánh giá 1 câu hỏi theo quy tắc ưu tiên 3 tầng (`human adjudicator` > `human annotator` > `llm đồng thuận`).

    Mục đích: Rút ra đúng 1 kết luận duy nhất (`đạt / không đạt`) cùng nguồn quyết định (`decision_source`)
    khi một câu hỏi có nhiều bản ghi trong `qa_annotation`.
    Nơi dùng: Gọi trong `load_benchmark_from_db()` cho từng câu hỏi.
    """
    human_anns = [a for a in annotations if a["annotator_type"] == "human"]
    adjudicator_anns = [a for a in human_anns if a["role"] == "adjudicator"]
    llm_anns = [a for a in annotations if a["annotator_type"] == "llm"]

    # Tầng 1: Có phiếu phân xử của người thật (adjudicator) → quyết định cuối cùng
    if adjudicator_anns:
        passed = any(_is_gold_pass_annotation(a) for a in adjudicator_anns)
        return (True if mode == "all" else passed), (
            "human_adjudicator_pass" if passed else "human_adjudicator_reject"
        )

    # Tầng 2: Có phiếu người thật (annotator) → phủ quyết mọi phiếu LLM cũ
    if human_anns:
        passed = any(_is_gold_pass_annotation(a) for a in human_anns)
        return (True if mode == "all" else passed), (
            "human_annotator_pass" if passed else "human_annotator_reject"
        )

    # Tầng 3: Chưa có phiếu người thật → xét đồng thuận tuyệt đối giữa các LLM
    distinct_llm_ids = {a["annotator_id"] for a in llm_anns}
    llm_unanimous = (
        len(distinct_llm_ids) >= min_llm_consensus
        and len(llm_anns) >= min_llm_consensus
        and all(_is_gold_pass_annotation(a) for a in llm_anns)
    )
    if llm_unanimous:
        return (mode in ("all", "hybrid-gold")), "llm_unanimous_pass"

    source = "llm_flagged_pending_human" if llm_anns else "unannotated"
    return (mode == "all"), source


def load_benchmark_from_db(
    db_path: Path,
    mode: str = "all",
    min_llm_consensus: int = 3,
) -> tuple[list[dict[str, Any]], dict[str, int], Counter[str]]:
    """Đọc toàn bộ câu hỏi, nhóm `split`, bằng chứng và phiếu chấm từ SQLite (chế độ chỉ đọc).

    Mục đích: Gom dữ liệu chuẩn từ nhiều bảng thành danh sách dict phẳng để xuất JSON/JSONL, đồng thời
    lọc theo chế độ `all` / `human-gold` / `hybrid-gold` bằng quy tắc 3 tầng.
    Nơi dùng: Gọi trong `main()` của script này.
    """
    conn = sqlite3.connect(f"file:{db_path.as_posix()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    page_volumes: dict[str, int] = {}
    for row in cur.execute("SELECT page_id, page_metadata FROM page"):
        try:
            page_volumes[row["page_id"]] = int(json.loads(row["page_metadata"]).get("volume", 0))
        except Exception:
            page_volumes[row["page_id"]] = 0

    evidences_by_q: dict[str, list[dict[str, Any]]] = {}
    for row in cur.execute(
        """
        SELECT question_id, evidence_order, page_id, external_source, quote
        FROM qa_evidence
        ORDER BY question_id, evidence_order, evidence_id
        """
    ):
        evidences_by_q.setdefault(row["question_id"], []).append(
            {
                "page_id": row["page_id"],
                "external_source": row["external_source"],
                "quote": row["quote"],
            }
        )

    annotations_by_q: dict[str, list[dict[str, Any]]] = {}
    has_ann_table = cur.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'qa_annotation'"
    ).fetchone()
    if has_ann_table:
        for row in cur.execute(
            """
            SELECT annotation_id, question_id, annotator_type, annotator_id, role,
                   status, correctness, evidence_sufficiency, temporal_correctness,
                   notes, created_at
            FROM qa_annotation
            ORDER BY question_id, annotation_id
            """
        ):
            annotations_by_q.setdefault(row["question_id"], []).append(
                {
                    "annotation_id": row["annotation_id"],
                    "annotator_type": row["annotator_type"],
                    "annotator_id": row["annotator_id"],
                    "role": row["role"],
                    "status": row["status"],
                    "correctness": row["correctness"],
                    "evidence_sufficiency": row["evidence_sufficiency"],
                    "temporal_correctness": row["temporal_correctness"],
                    "notes": row["notes"],
                    "created_at": row["created_at"],
                }
            )

    records: list[dict[str, Any]] = []
    decision_counts: Counter[str] = Counter()
    for row in cur.execute(
        """
        SELECT q.question_id, q.group_id, g.group_name, g.split, q.category,
               q.question, q.reference_answer, q.from_year, q.to_year, q.exact_date,
               q.gold_entities, q.gold_graph_path
        FROM qa_question q
        LEFT JOIN benchmark_group g ON q.group_id = g.group_id
        ORDER BY q.question_id
        """
    ):
        qid = row["question_id"]
        anns = annotations_by_q.get(qid, [])
        include, decision_source = evaluate_gold_decision(
            anns,
            mode=mode,
            min_llm_consensus=min_llm_consensus,
        )
        decision_counts[decision_source] += 1
        if not include:
            continue

        records.append(
            {
                "question_id": qid,
                "group_id": row["group_id"],
                "group_name": row["group_name"],
                "split": row["split"],
                "category": row["category"],
                "question": row["question"],
                "reference_answer": row["reference_answer"],
                "temporal_scope": {
                    "from_year": row["from_year"],
                    "to_year": row["to_year"],
                    "exact_date": row["exact_date"],
                },
                "gold_entities": json.loads(row["gold_entities"]) if row["gold_entities"] else [],
                "gold_graph_path": json.loads(row["gold_graph_path"]) if row["gold_graph_path"] else [],
                "gold_decision_source": decision_source,
                "evidences": evidences_by_q.get(qid, []),
                "annotations": anns,
            }
        )

    conn.close()
    return records, page_volumes, decision_counts


def main() -> None:
    """Điểm chạy CLI của script: đọc tham số dòng lệnh, áp quy tắc 3 tầng và ghi 5 tệp vào `exports/`.

    Nơi dùng: Chạy trực tiếp bằng `python scripts/export_benchmark.py [--mode all|human-gold|hybrid-gold]`.
    """
    parser = argparse.ArgumentParser(description="Export QA benchmark from SQLite to exports/")
    parser.add_argument(
        "--mode",
        choices=("all", "human-gold", "hybrid-gold"),
        default="all",
        help=(
            "Chế độ lọc xuất: 'all' (toàn bộ 500 câu), 'human-gold' (chỉ câu có phiếu human 2/2/2), "
            "'hybrid-gold' (phiếu human 2/2/2 hoặc đồng thuận đủ N/N LLM 2/2/2 khi chưa có human)."
        ),
    )
    parser.add_argument(
        "--only-human-verified",
        action="store_true",
        help="Tương đương `--mode human-gold` (giữ tương thích ngược).",
    )
    parser.add_argument(
        "--min-llm-consensus",
        type=int,
        default=3,
        help="Số lượng mô hình LLM tối thiểu phải cùng đạt verified 2/2/2 trong chế độ `hybrid-gold` (mặc định: 3).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=EXPORTS_DIR,
        help="Thư mục đầu ra (mặc định: exports/).",
    )
    args = parser.parse_args()

    mode = "human-gold" if args.only_human_verified else args.mode
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy CSDL: {DB_PATH}")

    records, page_volumes, decision_counts = load_benchmark_from_db(
        DB_PATH,
        mode=mode,
        min_llm_consensus=args.min_llm_consensus,
    )
    out_dir: Path = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    if mode == "human-gold":
        prefix = split_prefix = "vi_hist_geo_qa_gold"
        summary_name = "benchmark_gold_summary.json"
    elif mode == "hybrid-gold":
        prefix = split_prefix = "vi_hist_geo_qa_hybrid_gold"
        summary_name = "benchmark_hybrid_gold_summary.json"
    else:
        prefix = "vi_hist_geo_qa_500"
        split_prefix = "vi_hist_geo_qa"
        summary_name = "benchmark_summary.json"

    (out_dir / f"{prefix}.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    write_jsonl(out_dir / f"{prefix}.jsonl", records)

    dev_rows = [r for r in records if r["split"] == "dev"]
    test_rows = [r for r in records if r["split"] == "test"]
    unsplit_rows = [r for r in records if r["split"] not in ("dev", "test")]
    write_jsonl(out_dir / f"{split_prefix}_dev.jsonl", dev_rows)
    write_jsonl(out_dir / f"{split_prefix}_test.jsonl", test_rows)

    dev_groups = {r["group_id"] for r in dev_rows if r["group_id"]}
    test_groups = {r["group_id"] for r in test_rows if r["group_id"]}
    overlap_groups = dev_groups & test_groups

    vol_dist: Counter[int] = Counter()
    total_evs = book_evs = ext_evs = 0
    ann_by_type_status: Counter[str] = Counter()
    exported_decision_counts: Counter[str] = Counter()
    for r in records:
        exported_decision_counts[r["gold_decision_source"]] += 1
        for ev in r["evidences"]:
            total_evs += 1
            if ev["page_id"]:
                book_evs += 1
                vol_dist[page_volumes.get(ev["page_id"], 0)] += 1
            else:
                ext_evs += 1
        for a in r["annotations"]:
            ann_by_type_status[f"{a['annotator_type']}:{a['status']}"] += 1

    categories = sorted({r["category"] for r in records})
    summary = {
        "export_mode": mode,
        "min_llm_consensus": args.min_llm_consensus,
        "total_questions": len(records),
        "total_groups": len({r["group_id"] for r in records if r["group_id"]}),
        "total_evidences": total_evs,
        "book_evidences": book_evs,
        "external_evidences": ext_evs,
        "split_counts": {
            "dev": len(dev_rows),
            "test": len(test_rows),
            "unassigned": len(unsplit_rows),
        },
        "group_leakage_count": len(overlap_groups),
        "all_db_decision_breakdown": dict(sorted(decision_counts.items())),
        "exported_decision_breakdown": dict(sorted(exported_decision_counts.items())),
        "category_counts": dict(Counter(r["category"] for r in records)),
        "category_split_breakdown": {
            cat: {
                "dev": sum(1 for r in dev_rows if r["category"] == cat),
                "test": sum(1 for r in test_rows if r["category"] == cat),
            }
            for cat in categories
        },
        "book_evidence_by_volume": {str(k): vol_dist[k] for k in sorted(vol_dist)},
        "annotation_counts": dict(ann_by_type_status),
    }
    (out_dir / summary_name).write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(
        f"[{mode}] Exported {len(records)} questions to {out_dir} "
        f"(dev={len(dev_rows)}, test={len(test_rows)}, leakage={len(overlap_groups)})"
    )
    print(f"Decision breakdown (exported): {dict(sorted(exported_decision_counts.items()))}")


if __name__ == "__main__":
    main()
