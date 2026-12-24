"""Lõi chạy đánh giá độc lập cho 1 phương pháp duy nhất (Retrieval + Generation + Error Diagnosis).

Mỗi phương pháp lưu kết quả vào thư mục riêng:
    `exports/methods/<run_tag>/<method_name>/`
        ├── predictions.jsonl   # Checkpoint từng câu (lưu đầy đủ gold, retrieved, graph_paths, answer, metrics)
        ├── metrics.json        # Tổng hợp Retrieval + Generation + phân rã 7 category
        └── report.md           # Báo cáo Markdown độc lập + bảng mổ xẻ câu sai để debug nhanh
"""

from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, replace
from datetime import datetime
import json
from pathlib import Path
import random
import sys
import threading
import time
from typing import Any, Callable

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import EXPORTS_DIR, QA_CATEGORIES
from p10_annotation.repositories import QaEvidence, QaQuestion
from p30_experiments.entrypoint.run_retrieval_eval import load_benchmark_split
from p30_experiments.evaluation import (
    GenerationAggregateMetrics,
    GenerationSampleMetrics,
    LlmAnswerJudge,
    RetrievalAggregateMetrics,
    RetrievalSampleMetrics,
    aggregate_generation_metrics,
    aggregate_retrieval_metrics,
    evaluate_generation_sample,
    evaluate_retrieval_sample,
)
from p30_experiments.generators import (
    AgyCliGeneratorAdapter,
    GroqGeneratorAdapter,
    OllamaGeneratorAdapter,
)
from p30_experiments.methods import eval_config as cfg
from p30_experiments.ports import (
    GenerationMode,
    GenerationRateLimitError,
    GeneratorPort,
    RetrievalResult,
    RetrieverPort,
)

METHODS_EXPORTS_DIR: Path = EXPORTS_DIR / "methods"


def build_generator(provider: str, model_name: str) -> GeneratorPort:
    """Khởi tạo adapter LLM theo `provider` (`ollama`, `groq`, `agy`)."""
    p = provider.strip().casefold()
    if p == "ollama":
        return OllamaGeneratorAdapter(model_name=model_name)
    if p == "groq":
        return GroqGeneratorAdapter(model_name=model_name)
    if p == "agy":
        return AgyCliGeneratorAdapter(model_name=model_name)
    raise ValueError(f"Chưa hỗ trợ provider: {provider!r} (chọn: ollama, groq, agy).")


def load_or_create_sample_dataset(
    run_dir: Path,
    split: str,
    limit: int,
    seed: int,
) -> list[tuple[QaQuestion, str, list[QaEvidence]]]:
    """Lấy tập câu hỏi chuẩn (ngẫu nhiên phân tầng `seed` đều 7 nhóm & 15 tập) và khóa vào `sample_manifest.json`."""
    full_ds = load_benchmark_split(split=split, limit=0)
    by_qid = {q.question_id: (q, sp, evs) for q, sp, evs in full_ds}
    manifest_path = run_dir / "sample_manifest.json"

    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        qids = [qid for qid in manifest.get("question_ids", []) if qid in by_qid]
        if qids:
            return [by_qid[qid] for qid in qids]

    if limit <= 0 or limit >= len(full_ds):
        selected = list(full_ds)
    else:
        rng = random.Random(seed)
        by_cat: dict[str, list[tuple[QaQuestion, str, list[QaEvidence]]]] = {}
        for item in full_ds:
            by_cat.setdefault(str(item[0].category), []).append(item)

        cats = [c for c in QA_CATEGORIES if c in by_cat]
        per_cat = max(1, limit // max(1, len(cats)))
        remainder = max(0, limit - per_cat * len(cats))

        selected = []
        for idx, cat in enumerate(cats):
            pool = list(by_cat[cat])
            rng.shuffle(pool)
            take = per_cat + (1 if idx < remainder else 0)
            selected.extend(pool[:take])
        selected.sort(key=lambda it: it[0].question_id)

    # Thống kê phân bố tập sách để kiểm tra tính đại diện
    vol_dist: Counter[str] = Counter()
    cat_dist: Counter[str] = Counter()
    for q, _, evs in selected:
        cat_dist[str(q.category)] += 1
        for ev in evs:
            if ev.page_id and ev.page_id.startswith("tap_"):
                vol_dist[ev.page_id.split("_")[1]] += 1
            else:
                vol_dist["EXT_2025"] += 1

    run_dir.mkdir(parents=True, exist_ok=True)
    manifest_payload = {
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "split": split,
        "limit": len(selected),
        "seed": seed,
        "category_distribution": dict(sorted(cat_dist.items())),
        "volume_distribution": dict(sorted(vol_dist.items())),
        "question_ids": [q.question_id for q, _, _ in selected],
    }
    manifest_path.write_text(json.dumps(manifest_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return selected


def _load_predictions_ckpt(path: Path) -> dict[str, dict[str, Any]]:
    done: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return done
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            done[str(rec["question_id"])] = rec
        except (KeyError, ValueError):
            continue
    return done


def _append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def _generate_with_retry(
    generator: GeneratorPort,
    query: str,
    retrieval: RetrievalResult | None,
    mode: GenerationMode,
    max_retries: int = 5,
) -> Any:
    for attempt in range(max_retries + 1):
        try:
            return generator.generate(query, retrieval=retrieval, mode=mode)
        except GenerationRateLimitError as exc:
            if attempt >= max_retries:
                raise
            wait_s = exc.retry_after if exc.retry_after else (5.0 * (2**attempt))
            time.sleep(wait_s)
        except Exception:
            if attempt >= 2:
                raise
            time.sleep(3.0 * (attempt + 1))
    raise RuntimeError("Không thể hoàn tất generate.")


def _judge_with_retry(
    judge: LlmAnswerJudge | None,
    question: str,
    reference: str,
    answer: str,
    evidences: list[Any],
    graph_paths: list[str],
) -> dict[str, float | None] | None:
    if judge is None:
        return None
    for attempt in range(4):
        try:
            res = judge.judge(question, reference, answer, evidences, graph_paths=graph_paths)
            if res.get("semantic_correctness") is not None:
                return res
        except GenerationRateLimitError as exc:
            wait_s = exc.retry_after if exc.retry_after else (5.0 * (2**attempt))
            time.sleep(wait_s)
        except Exception:
            time.sleep(2.0 * (attempt + 1))
    return None


def _pct(val: float | None) -> str:
    return f"{val * 100.0:.1f}%" if val is not None else "—"


def _render_single_method_report(
    method_name: str,
    config_info: dict[str, Any],
    ret_agg: RetrievalAggregateMetrics | None,
    gen_agg: GenerationAggregateMetrics | None,
    records: list[dict[str, Any]],
) -> str:
    """Sinh báo cáo Markdown chi tiết cho RIÊNG 1 phương pháp kèm mục mổ xẻ lỗi."""
    lines: list[str] = [
        f"# Báo cáo Đánh giá Độc lập: `{method_name}`",
        "",
        f"- **Đợt thực nghiệm (`run_tag`):** `{config_info['run_tag']}`",
        f"- **Thời điểm xuất:** `{config_info['timestamp']}`",
        f"- **Tập dữ liệu:** `{config_info['split']}` · `N = {config_info['count']}` (ngẫu nhiên phân tầng `seed={config_info['seed']}`)",
        f"- **Generator:** `{config_info['generator']}` · **Judge:** `{config_info['judge']}` · `mode={config_info['generation_mode']}`",
        "",
    ]

    if ret_agg is not None:
        lines.extend(
            [
                "## 1. Chỉ số tầng Truy xuất (Retrieval)",
                "",
                "| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |",
                "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                f"| {_pct(ret_agg.recall_at_1)} | {_pct(ret_agg.recall_at_3)} | **{_pct(ret_agg.recall_at_5)}** | "
                f"{_pct(ret_agg.recall_at_10)} | **{_pct(ret_agg.mrr)}** | {_pct(ret_agg.ndcg_at_5)} | "
                f"{_pct(ret_agg.ndcg_at_10)} | **{_pct(ret_agg.evidence_recall_at_5)}** | "
                f"{_pct(ret_agg.evidence_recall_at_10)} | {ret_agg.avg_latency_ms:.1f} |",
                "",
            ]
        )

    if gen_agg is not None:
        lines.extend(
            [
                "## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)",
                "",
                "| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |",
                "| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                f"| **{_pct(gen_agg.token_f1)}** | {_pct(gen_agg.temporal_validity)} | {_pct(gen_agg.citation_precision)} | "
                f"{_pct(gen_agg.citation_recall)} | **{_pct(gen_agg.semantic_correctness)}** | "
                f"**{_pct(gen_agg.faithfulness)}** | {_pct(gen_agg.unsupported_claim_rate)} | {gen_agg.avg_latency_ms:.0f} |",
                "",
            ]
        )

    lines.extend(
        [
            "## 3. Phân rã chi tiết theo 7 nhóm `category`",
            "",
            "| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |",
            "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for cat in QA_CATEGORIES:
        r_cat = ret_agg.by_category.get(cat, {}) if ret_agg else {}
        g_cat = gen_agg.by_category.get(cat, {}) if gen_agg else {}
        n_cat = int(g_cat.get("count") or r_cat.get("count") or 0)
        if n_cat == 0:
            continue
        lines.append(
            f"| `{cat}` | {n_cat} | {_pct(r_cat.get('evidence_recall_at_5'))} | {_pct(r_cat.get('mrr'))} | "
            f"{_pct(g_cat.get('token_f1'))} | {_pct(g_cat.get('citation_recall'))} | "
            f"**{_pct(g_cat.get('semantic_correctness'))}** | {_pct(g_cat.get('faithfulness'))} |"
        )
    lines.append("")

    # Mục 4: Mổ xẻ câu sai / lỗi để debug trực tiếp
    if gen_agg is not None:
        wrong_or_unsupp = [
            r
            for r in records
            if (r.get("generation_metrics") or {}).get("semantic_correctness") in (0.0, 0.5)
            or (r.get("generation_metrics") or {}).get("unsupported_claim") == 1.0
        ]
        lines.extend(
            [
                f"## 4. Nhật ký mổ xẻ lỗi ({len(wrong_or_unsupp)}/{len(records)} câu chưa đạt tuyệt đối)",
                "",
            ]
        )
        for r in wrong_or_unsupp:
            gm = r.get("generation_metrics") or {}
            rm = r.get("retrieval_metrics") or {}
            gold_ids = r.get("gold_evidence_ids") or []
            ret_ids = (r.get("retrieved_ids") or [])[:5]
            ans_short = " ".join(str(r.get("answer") or "").split())[:220]
            lines.append(
                f"- **`{r['question_id']}`** (`{r['category']}`) · "
                f"EvidR@5=`{rm.get('evidence_recall_at_5', '—')}` · "
                f"Corr=`{gm.get('semantic_correctness')}` · Faith=`{gm.get('faithfulness')}` · "
                f"CiteR=`{gm.get('citation_recall')}` · F1=`{gm.get('token_f1')}`\n"
                f"  - *Gold:* `{gold_ids}` · *Top-5 Retrieved:* `{ret_ids}` · *Cited:* `{r.get('cited_evidence_ids', [])}`\n"
                f"  - *Trả lời:* {ans_short}"
            )
        lines.append("")

    return "\n".join(lines)


def run_single_method(
    method_name: str,
    retriever_factory: Callable[[], RetrieverPort | None],
    generation_mode: GenerationMode = GenerationMode.GROUNDED,
    *,
    run_tag: str | None = None,
    split: str | None = None,
    limit: int | None = None,
    seed: int | None = None,
    top_k: int | None = None,
    gen_provider: str | None = None,
    gen_model: str | None = None,
    use_judge: bool | None = None,
    judge_provider: str | None = None,
    judge_model: str | None = None,
    retrieval_only: bool | None = None,
    workers: int | None = None,
    delay: float | None = None,
    reset: bool | None = None,
) -> Path:
    """Chạy độc lập 1 phương pháp theo cấu hình trong `eval_config.py` (có thể ghi đè từng tham số nếu muốn)."""
    eff_run_tag = cfg.RUN_TAG if run_tag is None else run_tag
    eff_split = cfg.SPLIT if split is None else split
    eff_limit = cfg.LIMIT if limit is None else limit
    eff_seed = cfg.SEED if seed is None else seed
    eff_top_k = cfg.TOP_K if top_k is None else top_k
    eff_gen_provider = cfg.GEN_PROVIDER if gen_provider is None else gen_provider
    eff_gen_model = cfg.GEN_MODEL if gen_model is None else gen_model
    eff_use_judge = cfg.USE_JUDGE if use_judge is None else use_judge
    eff_judge_provider = cfg.JUDGE_PROVIDER if judge_provider is None else judge_provider
    eff_judge_model = cfg.JUDGE_MODEL if judge_model is None else judge_model
    eff_retrieval_only = cfg.RETRIEVAL_ONLY if retrieval_only is None else retrieval_only
    eff_workers = cfg.WORKERS if workers is None else workers
    eff_delay = cfg.DELAY_SECONDS if delay is None else delay
    eff_reset = cfg.RESET_CHECKPOINT if reset is None else reset

    run_dir = METHODS_EXPORTS_DIR / eff_run_tag
    method_dir = run_dir / method_name
    method_dir.mkdir(parents=True, exist_ok=True)

    ckpt_path = method_dir / "predictions.jsonl"
    if eff_reset and ckpt_path.exists():
        ckpt_path.unlink()

    dataset = load_or_create_sample_dataset(
        run_dir=run_dir,
        split=eff_split,
        limit=eff_limit,
        seed=eff_seed,
    )
    done_map = _load_predictions_ckpt(ckpt_path)

    print(f"=== [{method_name}] run_tag={eff_run_tag} | N={len(dataset)} ({eff_split}, seed={eff_seed}) | Đã có checkpoint: {len(done_map)} ===")

    # Khởi tạo retriever (nếu có và cần chạy thêm)
    pending_qs = [(idx, q, sp, evs) for idx, (q, sp, evs) in enumerate(dataset, start=1) if q.question_id not in done_map]
    retriever: RetrieverPort | None = None
    if pending_qs:
        retriever = retriever_factory()

    # Bước 1: Chạy Retrieval tuần tự (tránh tranh chấp SQLite / PyTorch CrossEncoder) và chấm Top-10
    retrieval_cache: dict[str, tuple[RetrievalResult | None, RetrievalSampleMetrics | None]] = {}
    for _, q, sp, gold_evs in pending_qs:
        if retriever is None:
            retrieval_cache[q.question_id] = (None, None)
            continue
        ret_top10 = retriever.retrieve(q.question, top_k=max(10, eff_top_k))
        rm = evaluate_retrieval_sample(
            question_id=q.question_id,
            category=str(q.category),
            split=sp,
            retrieved_evidences=ret_top10.evidences,
            gold_evidences=gold_evs,
            latency_ms=ret_top10.latency_ms,
        )
        # Cắt Top-K đưa vào Generator để công bằng
        ret_for_gen = replace(ret_top10, evidences=ret_top10.evidences[:eff_top_k])
        retrieval_cache[q.question_id] = (ret_for_gen, rm)
        retrieval_cache[q.question_id + ":top10_ids"] = ([ev.evidence_id for ev in ret_top10.evidences[:10]], None)  # type: ignore[assignment]

    # Bước 2: Chạy Generation + Judge (nếu không bật RETRIEVAL_ONLY)
    generator: GeneratorPort | None = None
    judge: LlmAnswerJudge | None = None
    if pending_qs and not eff_retrieval_only:
        generator = build_generator(eff_gen_provider, eff_gen_model)
        if eff_use_judge:
            judge_gen = (
                generator
                if (eff_judge_provider == eff_gen_provider and eff_judge_model == eff_gen_model)
                else build_generator(eff_judge_provider, eff_judge_model)
            )
            judge = LlmAnswerJudge(judge_gen)

    lock = threading.Lock()

    def _eval_one(item: tuple[int, QaQuestion, str, list[QaEvidence]]) -> dict[str, Any] | None:
        _, q, sp, gold_evs = item
        ret_for_gen, rm = retrieval_cache[q.question_id]
        top10_ids: list[str] = retrieval_cache.get(q.question_id + ":top10_ids", ([], None))[0]  # type: ignore[assignment]
        gold_ids = [ev.page_id if ev.page_id else (ev.external_source or "")[:80] for ev in gold_evs]

        answer_text = ""
        cited_ids: list[str] = []
        gm: GenerationSampleMetrics | None = None

        if generator is not None:
            try:
                ans = _generate_with_retry(generator, q.question, ret_for_gen, generation_mode)
            except Exception as exc:
                print(f"  [Lỗi generate] {q.question_id}: {exc}")
                return None
            answer_text = ans.answer
            cited_ids = ans.cited_evidence_ids
            ret_evs = ret_for_gen.evidences if ret_for_gen else []
            ret_paths = ret_for_gen.graph_paths if ret_for_gen else []
            judge_scores = _judge_with_retry(judge, q.question, q.reference_answer or "", answer_text, ret_evs, ret_paths)
            if judge is not None and judge_scores is None:
                print(f"  [Lỗi judge] {q.question_id}: Không nhận được điểm giám khảo, sẽ bỏ qua để chạy bù.")
                return None
            gm = evaluate_generation_sample(
                question_id=q.question_id,
                category=str(q.category),
                split=sp,
                prediction=answer_text,
                reference=q.reference_answer or "",
                from_year=q.from_year,
                to_year=q.to_year,
                cited_ids=cited_ids,
                retrieved_evidences=ret_evs,
                gold_evidences=gold_evs,
                latency_ms=ans.latency_ms,
                judge_scores=judge_scores,
            )

        rec: dict[str, Any] = {
            "method_name": method_name,
            "question_id": q.question_id,
            "category": str(q.category),
            "split": sp,
            "question": q.question,
            "reference_answer": q.reference_answer or "",
            "gold_evidence_ids": gold_ids,
            "retrieved_ids": top10_ids,
            "graph_paths": (ret_for_gen.graph_paths[:8] if ret_for_gen else []),
            "answer": answer_text,
            "cited_evidence_ids": cited_ids,
            "retrieval_metrics": asdict(rm) if rm is not None else None,
            "generation_metrics": asdict(gm) if gm is not None else None,
        }
        with lock:
            _append_jsonl(ckpt_path, rec)
        if eff_delay > 0 and generator is not None:
            time.sleep(eff_delay)
        return rec

    if pending_qs:
        run_workers = 1 if (eff_retrieval_only or eff_workers <= 1) else eff_workers
        done_now = len(done_map)
        if run_workers == 1:
            for it in pending_qs:
                rec = _eval_one(it)
                if rec is not None:
                    done_map[rec["question_id"]] = rec
                    done_now += 1
                    if done_now % 10 == 0 or done_now == len(dataset):
                        gm_d = rec.get("generation_metrics") or {}
                        rm_d = rec.get("retrieval_metrics") or {}
                        print(f"  [{method_name}] {done_now}/{len(dataset)} · EvidR@5={rm_d.get('evidence_recall_at_5', '—')} · Corr={gm_d.get('semantic_correctness', '—')} · F1={gm_d.get('token_f1', '—')}")
        else:
            with ThreadPoolExecutor(max_workers=run_workers) as pool:
                futs = [pool.submit(_eval_one, it) for it in pending_qs]
                for fut in as_completed(futs):
                    rec = fut.result()
                    if rec is not None:
                        done_map[rec["question_id"]] = rec
                        done_now += 1
                        if done_now % 10 == 0 or done_now == len(dataset):
                            gm_d = rec.get("generation_metrics") or {}
                            rm_d = rec.get("retrieval_metrics") or {}
                            print(f"  [{method_name}] {done_now}/{len(dataset)} · EvidR@5={rm_d.get('evidence_recall_at_5', '—')} · Corr={gm_d.get('semantic_correctness', '—')} · F1={gm_d.get('token_f1', '—')}")

    # Bước 3: Tổng hợp chỉ số & xuất metrics.json + report.md riêng cho phương pháp này
    ordered_records = [done_map[q.question_id] for q, _, _ in dataset if q.question_id in done_map]
    ret_samples = [
        RetrievalSampleMetrics(**r["retrieval_metrics"])
        for r in ordered_records
        if r.get("retrieval_metrics") is not None
    ]
    gen_samples = [
        GenerationSampleMetrics(**r["generation_metrics"])
        for r in ordered_records
        if r.get("generation_metrics") is not None
    ]

    ret_agg = aggregate_retrieval_metrics(method_name, ret_samples, scope=eff_split) if ret_samples else None
    gen_agg = aggregate_generation_metrics(method_name, gen_samples, scope=eff_split) if gen_samples else None

    config_info = {
        "method_name": method_name,
        "run_tag": eff_run_tag,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "split": eff_split,
        "count": len(ordered_records),
        "seed": eff_seed,
        "top_k": eff_top_k,
        "generation_mode": generation_mode.value,
        "generator": "none" if eff_retrieval_only else f"{eff_gen_provider}:{eff_gen_model}",
        "judge": "none" if (eff_retrieval_only or not eff_use_judge) else f"{eff_judge_provider}:{eff_judge_model}",
    }

    metrics_payload = {
        "config": config_info,
        "retrieval": asdict(ret_agg) if ret_agg is not None else None,
        "generation": asdict(gen_agg) if gen_agg is not None else None,
    }
    metrics_path = method_dir / "metrics.json"
    report_path = method_dir / "report.md"
    metrics_path.write_text(json.dumps(metrics_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report_path.write_text(
        _render_single_method_report(method_name, config_info, ret_agg, gen_agg, ordered_records),
        encoding="utf-8",
    )

    print(f"\n[XONG {method_name}] Đã lưu kết quả độc lập tại: {method_dir}")
    if ret_agg is not None:
        print(f"  Retrieval : R@1={_pct(ret_agg.recall_at_1)} | R@5={_pct(ret_agg.recall_at_5)} | MRR={_pct(ret_agg.mrr)} | Evid.R@5={_pct(ret_agg.evidence_recall_at_5)}")
    if gen_agg is not None:
        print(f"  Generation: F1={_pct(gen_agg.token_f1)} | CiteR={_pct(gen_agg.citation_recall)} | Corr={_pct(gen_agg.semantic_correctness)} | Faith={_pct(gen_agg.faithfulness)} | Unsupp={_pct(gen_agg.unsupported_claim_rate)}")
    return method_dir
