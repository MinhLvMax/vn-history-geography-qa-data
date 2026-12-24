"""Script tổng hợp báo cáo so sánh từ các thư mục phương pháp đã chạy độc lập trong `exports/methods/<RUN_TAG>/`.

Chỉ cần bấm Run ▶ trực tiếp trên tệp này (tự đọc `RUN_TAG` trong `eval_config.py`).
"""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import sys
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import QA_CATEGORIES
from p30_experiments.methods import eval_config as cfg
from p30_experiments.methods._runner_core import METHODS_EXPORTS_DIR

PREFERRED_ORDER: tuple[str, ...] = (
    "llm_only",
    "bm25_rag",
    "vector_rag",
    "hybrid_rrf_only",
    "hybrid_text_rag",
    "static_kg_rag",
    "vigeotimekg_no_temp",
    "vigeotimekg_no_2025",
    "vigeotimekg_no_expansion",
    "vigeotimekg_no_prov",
    "vigeotimekg_no_rerank",
    "vigeotimekg_std",
    "vigeotimekg_full",
)


def _pct(val: float | None) -> str:
    return f"{val * 100.0:.1f}" if val is not None else "—"


def _tex_esc(text: str) -> str:
    return text.replace("_", r"\_")


def _sort_key(name: str) -> tuple[int, str]:
    try:
        return (PREFERRED_ORDER.index(name), name)
    except ValueError:
        return (len(PREFERRED_ORDER), name)


def aggregate_run(run_tag: str) -> dict[str, Path]:
    """Đọc mọi `*/metrics.json` trong `exports/methods/<run_tag>/` và xuất báo cáo so sánh `.md`, `.tex`, `.json`."""
    run_dir = METHODS_EXPORTS_DIR / run_tag
    if not run_dir.exists():
        raise FileNotFoundError(f"Không tìm thấy thư mục đợt chạy: {run_dir}")

    entries: list[dict[str, Any]] = []
    for sub in sorted(run_dir.iterdir(), key=lambda p: _sort_key(p.name)):
        mpath = sub / "metrics.json"
        if sub.is_dir() and mpath.exists():
            entries.append(json.loads(mpath.read_text(encoding="utf-8")))

    if not entries:
        raise RuntimeError(f"Chưa có tệp `metrics.json` nào trong {run_dir}")

    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    first_cfg = entries[0]["config"]
    n_count = first_cfg.get("count", 0)
    scope = first_cfg.get("split", "test")

    ret_entries = [e for e in entries if e.get("retrieval")]
    gen_entries = [e for e in entries if e.get("generation")]

    md: list[str] = [
        f"# Tổng hợp So sánh các Phương pháp (`{run_tag}` — `{scope}`, N={n_count})",
        "",
        f"- **Thời điểm tổng hợp:** `{now_str}`",
        f"- **Số phương pháp đã có kết quả:** `{len(entries)}` ({', '.join(e['config']['method_name'] for e in entries)})",
        f"- **Generator:** `{first_cfg.get('generator')}` · **Judge:** `{first_cfg.get('judge')}` · `seed={first_cfg.get('seed')}`",
        "",
    ]

    if ret_entries:
        md.extend(
            [
                "## 1. So sánh tầng Truy xuất (Retrieval, %)",
                "",
                "| Phương pháp | R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | Evid.R@5 | Evid.R@10 | Độ trễ (ms) |",
                "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for e in ret_entries:
            name = e["config"]["method_name"]
            r = e["retrieval"]
            md.append(
                f"| `{name}` | {_pct(r['recall_at_1'])} | {_pct(r['recall_at_3'])} | **{_pct(r['recall_at_5'])}** | "
                f"{_pct(r['recall_at_10'])} | **{_pct(r['mrr'])}** | {_pct(r['ndcg_at_5'])} | "
                f"**{_pct(r['evidence_recall_at_5'])}** | {_pct(r['evidence_recall_at_10'])} | {r['avg_latency_ms']:.1f} |"
            )
        md.append("")

    if gen_entries:
        md.extend(
            [
                "## 2. So sánh tầng Sinh câu trả lời (End-to-End QA, %)",
                "",
                "| Phương pháp | Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ (ms) |",
                "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for e in gen_entries:
            name = e["config"]["method_name"]
            g = e["generation"]
            md.append(
                f"| `{name}` | **{_pct(g['token_f1'])}** | {_pct(g['temporal_validity'])} | "
                f"{_pct(g['citation_precision'])} | {_pct(g['citation_recall'])} | "
                f"**{_pct(g['semantic_correctness'])}** | **{_pct(g['faithfulness'])}** | "
                f"{_pct(g['unsupported_claim_rate'])} | {g['avg_latency_ms']:.0f} |"
            )

        md.extend(
            [
                "",
                "## 3. Phân rã `Correctness` (%) theo 7 nhóm `category`",
                "",
                "| Nhóm `category` | " + " | ".join(f"`{e['config']['method_name']}`" for e in gen_entries) + " |",
                "| :--- | " + " | ".join("---:" for _ in gen_entries) + " |",
            ]
        )
        for cat in QA_CATEGORIES:
            vals = [_pct(e["generation"]["by_category"].get(cat, {}).get("semantic_correctness")) for e in gen_entries]
            md.append(f"| `{cat}` | " + " | ".join(vals) + " |")

        md.extend(
            [
                "",
                "## 4. Phân rã `Token-F1` (%) theo 7 nhóm `category`",
                "",
                "| Nhóm `category` | " + " | ".join(f"`{e['config']['method_name']}`" for e in gen_entries) + " |",
                "| :--- | " + " | ".join("---:" for _ in gen_entries) + " |",
            ]
        )
        for cat in QA_CATEGORIES:
            vals = [_pct(e["generation"]["by_category"].get(cat, {}).get("token_f1")) for e in gen_entries]
            md.append(f"| `{cat}` | " + " | ".join(vals) + " |")
        md.append("")

    # Sinh bảng LaTeX tổng hợp End-to-End QA
    tex_lines: list[str] = [
        f"% Auto-generated by p30_experiments/methods/aggregate_reports.py ({run_tag})",
        r"\begin{table}[htbp]",
        r"\centering",
        f"\\caption{{End-to-end QA performance on stratified {scope} sample ($N={n_count}$, seed={first_cfg.get('seed')}, values in \\%).}}",
        r"\label{tab:generation_results}",
        r"\begin{tabular}{lccccccc}",
        r"\toprule",
        r"Method & Token-F1 & Temp.Val & Cite.P & Cite.R & Correct. & Faith. & Unsupp. \\",
        r"\midrule",
    ]
    for e in gen_entries:
        name = e["config"]["method_name"]
        g = e["generation"]
        tex_lines.append(
            f"{_tex_esc(name)} & {_pct(g['token_f1'])} & {_pct(g['temporal_validity'])} & "
            f"{_pct(g['citation_precision'])} & {_pct(g['citation_recall'])} & "
            f"{_pct(g['semantic_correctness'])} & {_pct(g['faithfulness'])} & {_pct(g['unsupported_claim_rate'])} \\\\"
        )
    tex_lines.extend([r"\bottomrule", r"\end{tabular}", r"\end{table}", ""])

    md_path = run_dir / "summary_comparison.md"
    tex_path = run_dir / "summary_generation_table.tex"
    json_path = run_dir / "summary_all.json"

    md_path.write_text("\n".join(md), encoding="utf-8")
    tex_path.write_text("\n".join(tex_lines), encoding="utf-8")
    json_path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Đã tổng hợp {len(entries)} phương pháp vào:\n  - {md_path}\n  - {tex_path}\n  - {json_path}")
    return {"md": md_path, "tex": tex_path, "json": json_path}


def main() -> None:
    aggregate_run(cfg.RUN_TAG)


if __name__ == "__main__":
    main()
