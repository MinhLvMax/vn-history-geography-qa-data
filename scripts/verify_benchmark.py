"""Kiểm tra độc lập toàn bộ bộ benchmark 500 câu trong 00_data/vn_history_geography.db và exports/."""

import json
import sqlite3
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from config import DB_PATH, EXPORTS_DIR

conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
cur = conn.cursor()

assert cur.execute("PRAGMA integrity_check;").fetchone()[0] == "ok", "Integrity failed"
assert cur.execute("PRAGMA foreign_key_check;").fetchall() == [], "FK check failed"

n_groups = cur.execute("SELECT COUNT(*) FROM benchmark_group").fetchone()[0]
n_q = cur.execute("SELECT COUNT(*) FROM qa_question").fetchone()[0]
n_ev = cur.execute("SELECT COUNT(*) FROM qa_evidence").fetchone()[0]
n_q_no_ev = cur.execute(
    "SELECT COUNT(*) FROM qa_question q WHERE NOT EXISTS (SELECT 1 FROM qa_evidence e WHERE e.question_id = q.question_id)"
).fetchone()[0]
n_q_no_grp = cur.execute("SELECT COUNT(*) FROM qa_question WHERE group_id IS NULL").fetchone()[0]

# Verify 100% verbatim substring match for all book evidences
bad_quotes = 0
for eid, pid, quote, page_text in cur.execute(
    "SELECT e.evidence_id, e.page_id, e.quote, p.text FROM qa_evidence e JOIN page p ON e.page_id = p.page_id"
):
    if quote not in page_text:
        bad_quotes += 1

# Verify 0 group leakage across splits
leak = cur.execute(
    """
    SELECT g.group_id FROM benchmark_group g
    JOIN qa_question q ON q.group_id = g.group_id
    GROUP BY g.group_id
    HAVING COUNT(DISTINCT g.split) > 1
    """
).fetchall()

# Verify exported files match DB counts
exp_json = json.loads((EXPORTS_DIR / "vi_hist_geo_qa_500.json").read_text(encoding="utf-8"))
exp_dev = [json.loads(l) for l in (EXPORTS_DIR / "vi_hist_geo_qa_dev.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
exp_test = [json.loads(l) for l in (EXPORTS_DIR / "vi_hist_geo_qa_test.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

print(f"DB checks: groups={n_groups}, questions={n_q}, evidences={n_ev}, q_without_ev={n_q_no_ev}, q_without_grp={n_q_no_grp}")
print(f"Verbatim book-quote mismatches: {bad_quotes}")
print(f"Split leakage groups: {len(leak)}")
print(f"Exports: json={len(exp_json)}, dev={len(exp_dev)}, test={len(exp_test)}, dev+test={len(exp_dev)+len(exp_test)}")

assert n_q == 500
assert n_q_no_ev == 0
assert n_q_no_grp == 0
assert bad_quotes == 0
assert len(leak) == 0
assert len(exp_json) == 500
assert len(exp_dev) + len(exp_test) == 500

print("\n=== 1 SAMPLE QUESTION PER CATEGORY (FROM SQLITE) ===")
cats = [
    "historical_place_fact",
    "name_evolution",
    "administrative_evolution",
    "historical_to_current_mapping",
    "event_place_reasoning",
    "multi_hop_temporal_qa",
    "reorganization_2025",
]
for cat in cats:
    row = cur.execute(
        """
        SELECT q.question_id, g.split, q.group_id, q.question, q.reference_answer, q.from_year, q.to_year
        FROM qa_question q
        JOIN benchmark_group g ON q.group_id = g.group_id
        WHERE q.category = ?
        LIMIT 1
        """,
        (cat,),
    ).fetchone()
    evs = cur.execute(
        "SELECT evidence_order, page_id, external_source, substr(quote, 1, 140) FROM qa_evidence WHERE question_id = ? ORDER BY evidence_order",
        (row[0],),
    ).fetchall()
    print(f"\n[{cat}] {row[0]} | split={row[1]} | group={row[2]} | years={row[5]}..{row[6]}")
    print(f"  Q: {row[3]}")
    print(f"  A: {row[4]}")
    for eo, pid, ext, qprev in evs:
        src = pid if pid else (ext[:60] + "...")
        print(f"  Ev{eo} ({src}): {qprev!r}")

conn.close()
print("\nALL INDEPENDENT CHECKS PASSED!")
