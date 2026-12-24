"""Entrypoint chạy thực nghiệm đầu-cuối (Retrieve → Generate → Judge) có lưu checkpoint từng câu và tự resume.

Ví dụ chạy CLI:
  `python p30_experiments/entrypoint/run_full_benchmark.py --provider ollama --model beam:cloud --split test --limit 20`
  `python p30_experiments/entrypoint/run_full_benchmark.py --provider groq --model openai/gpt-oss-20b --delay 6 --modes llm_only,bm25_rag,vigeotimekg_full`
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
import json
from pathlib import Path
import sys
import threading
import time
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, EXPORTS_DIR, REPORTS_DIR, VIGEOTIMEKG_DB_PATH
from p30_experiments.entrypoint.run_retrieval_eval import load_benchmark_split
from p30_experiments.evaluation import (
    GenerationAggregateMetrics,
    GenerationSampleMetrics,
    LlmAnswerJudge,
    aggregate_generation_metrics,
    evaluate_generation_sample,
    export_generation_reports,
)
from p30_experiments.generators import (
    AgyCliGeneratorAdapter,
    GroqGeneratorAdapter,
    OllamaGeneratorAdapter,
)
from p30_experiments.ports import (
    GenerationMode,
    GenerationRateLimitError,
    GeneratorPort,
    RetrievalResult,
    RetrieverPort,
)
from p30_experiments.retrievers import (
    Bm25Retriever,
    CorpusStore,
    CrossEncoderReranker,
    HybridTextRetriever,
    RankingWeights,
    StaticKgRetriever,
    VectorRetriever,
    ViGeoTimeKgRetriever,
)


def _build_generator(provider: str, model_name: str) -> GeneratorPort:
    """Khởi tạo đúng `GeneratorPort` (`groq`, `ollama` hoặc `agy`) theo tên `provider`.

    Nơi dùng: Gọi trong `main()` để dùng chung 1 mô hình sinh câu trả lời cho toàn bộ các chế độ so sánh.
    """
    p = provider.strip().casefold()
    if p == "groq":
        return GroqGeneratorAdapter(model_name=model_name)
    if p == "ollama":
        return OllamaGeneratorAdapter(model_name=model_name)
    if p == "agy":
        return AgyCliGeneratorAdapter(model_name=model_name)
    raise ValueError(f"Chưa hỗ trợ provider: {provider!r} (chọn: groq, ollama, agy).")


def _load_checkpoint(checkpoint_path: Path) -> dict[tuple[str, str], dict[str, Any]]:
    """Đọc các bản ghi đã chạy xong từ tệp JSONL checkpoint để tự động bỏ qua khi chạy tiếp (resume).

    Nơi dùng: Gọi ở đầu `main()`.
    """
    done: dict[tuple[str, str], dict[str, Any]] = {}
    if not checkpoint_path.exists():
        return done
    for raw_line in checkpoint_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
            key = (str(rec["system_name"]), str(rec["question_id"]))
            done[key] = rec
        except (KeyError, ValueError):
            continue
    return done


def _append_checkpoint(checkpoint_path: Path, record: dict[str, Any]) -> None:
    """Ghi nối thêm 1 bản ghi kết quả JSONL vào tệp checkpoint ngay sau khi sinh xong 1 câu.

    Nơi dùng: Gọi trong vòng lặp chạy từng câu hỏi của `main()`.
    """
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    with checkpoint_path.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def _generate_with_retry(
    generator: GeneratorPort,
    query: str,
    retrieval: RetrievalResult | None,
    mode: GenerationMode,
    max_retries: int = 3,
) -> Any:
    """Gọi `generator.generate(...)` có tự động chờ backoff khi gặp HTTP 429 (`GenerationRateLimitError`).

    Nơi dùng: Gọi trong vòng lặp thực nghiệm của `main()`.
    """
    for attempt in range(max_retries + 1):
        try:
            return generator.generate(query, retrieval=retrieval, mode=mode)
        except GenerationRateLimitError as exc:
            if attempt >= max_retries:
                raise
            wait_s = exc.retry_after if exc.retry_after else (10.0 * (2**attempt))
            print(f"    [429] Chờ {wait_s:.1f}s rồi thử lại (lần {attempt + 1}/{max_retries})...")
            time.sleep(wait_s)
    raise RuntimeError("Không thể hoàn tất generate sau khi thử lại.")


def main() -> None:
    """Chạy đầy đủ pipeline QA cho các chế độ đã chọn, lưu checkpoint từng câu và xuất báo cáo `.md`/`.tex`.

    Nơi dùng: Bấm Run ▶ trong PyCharm hoặc chạy qua CLI.
    """
    parser = argparse.ArgumentParser(description="Run end-to-end QA benchmark with JSONL checkpointing")
    parser.add_argument("--provider", choices=("groq", "ollama", "agy"), default="groq")
    parser.add_argument("--model", type=str, default="openai/gpt-oss-20b")
    parser.add_argument("--split", choices=("test", "dev", "all"), default="test")
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--limit", type=int, default=20, help="Số câu chạy thử (đặt 0 để chạy toàn bộ split).")
    parser.add_argument("--stratified", action="store_true", help="Khi --limit > 0, chọn đều câu hỏi trên cả 7 nhóm category.")
    parser.add_argument("--no-rerank", action="store_true", help="Tắt PhoRanker trong hybrid_text_rag & vigeotimekg_full.")
    parser.add_argument("--delay", type=float, default=1.5, help="Thời gian nghỉ (giây) giữa 2 request LLM.")
    parser.add_argument(
        "--modes",
        type=str,
        default="llm_only,bm25_rag,vector_rag,hybrid_text_rag,static_kg_rag,vigeotimekg_std,vigeotimekg_full",
        help="Danh sách chế độ cách nhau dấu phẩy.",
    )
    parser.add_argument("--with-judge", action="store_true", help="Bật chấm thêm LLM-as-a-Judge.")
    parser.add_argument("--judge-provider", choices=("groq", "ollama", "agy"), default="", help="Provider riêng cho Judge (mặc định dùng chung --provider).")
    parser.add_argument("--judge-model", type=str, default="", help="Model riêng cho Judge (mặc định dùng chung --model).")
    parser.add_argument("--workers", type=int, default=1, help="Số luồng gọi LLM song song (mặc định: 1).")
    parser.add_argument("--run-id", type=str, default="", help="Tên phiên lưu checkpoint (mặc định tự tạo).")
    args = parser.parse_args()

    selected_modes = [m.strip() for m in args.modes.split(",") if m.strip()]
    run_id = args.run_id or f"{args.provider}_{args.model.replace('/', '_').replace(':', '_')}_{args.split}"
    checkpoint_path = EXPORTS_DIR / "experiments" / f"{run_id}.jsonl"

    if args.stratified and args.limit > 0:
        full_ds = load_benchmark_split(split=args.split, limit=0)
        by_cat: dict[str, list[Any]] = {}
        for item in full_ds:
            by_cat.setdefault(str(item[0].category), []).append(item)
        cats = list(by_cat.keys())
        per_cat = max(1, args.limit // max(1, len(cats)))
        dataset: list[Any] = []
        for c in cats:
            dataset.extend(by_cat[c][:per_cat])
        dataset = dataset[: args.limit]
    else:
        dataset = load_benchmark_split(split=args.split, limit=args.limit)
    done_map = _load_checkpoint(checkpoint_path)
    print(f"Phiên `{run_id}` · {len(dataset)} câu ({args.split}) · Đã có checkpoint: {len(done_map)} bản ghi.")

    corpus = CorpusStore(source_db_path=DB_PATH, kg_db_path=VIGEOTIMEKG_DB_PATH)
    bm25 = Bm25Retriever(corpus=corpus)
    vector = VectorRetriever(source_db_path=DB_PATH, retriever_name="vector_rag")
    reranker = None if args.no_rerank else CrossEncoderReranker()
    hybrid = HybridTextRetriever(
        sparse_retriever=bm25,
        dense_retriever=vector,
        reranker=reranker,
        rerank_candidates=12,
        retriever_name="hybrid_text_rag",
    )
    static_kg = StaticKgRetriever(corpus=corpus, bm25_retriever=bm25, kg_db_path=VIGEOTIMEKG_DB_PATH)
    vigeotimekg_no_temp = ViGeoTimeKgRetriever(
        corpus=corpus,
        bm25_retriever=bm25,
        dense_retriever=vector,
        reranker=None,
        kg_db_path=VIGEOTIMEKG_DB_PATH,
        weights=RankingWeights(w_sem=0.50, w_temp=0.0, w_graph=0.25, w_admin=0.15, w_prov=0.10),
        use_multi_step_2025=True,
        retriever_name="vigeotimekg_no_temp",
    )
    vigeotimekg = ViGeoTimeKgRetriever(
        corpus=corpus,
        bm25_retriever=bm25,
        dense_retriever=vector,
        reranker=reranker,
        rerank_candidates=12,
        kg_db_path=VIGEOTIMEKG_DB_PATH,
        retriever_name="vigeotimekg_full",
    )

    mode_registry: dict[str, tuple[RetrieverPort | None, GenerationMode]] = {
        "llm_only": (None, GenerationMode.LLM_ONLY),
        "bm25_rag": (bm25, GenerationMode.GROUNDED),
        "vector_rag": (vector, GenerationMode.GROUNDED),
        "hybrid_text_rag": (hybrid, GenerationMode.GROUNDED),
        "static_kg_rag": (static_kg, GenerationMode.GROUNDED),
        "vigeotimekg_no_temp": (vigeotimekg_no_temp, GenerationMode.GROUNDED),
        "vigeotimekg_std": (vigeotimekg, GenerationMode.STANDARD),
        "vigeotimekg_full": (vigeotimekg, GenerationMode.GROUNDED),
    }

    generator = _build_generator(args.provider, args.model)
    if args.with_judge:
        j_provider = args.judge_provider or args.provider
        j_model = args.judge_model or args.model
        judge_gen = (
            generator
            if (j_provider == args.provider and j_model == args.model)
            else _build_generator(j_provider, j_model)
        )
        judge = LlmAnswerJudge(judge_gen)
    else:
        judge = None

    ckpt_lock = threading.Lock()

    def _judge_with_retry(q_obj: Any, ans_text: str, ret_evs: list[Any], ret_paths: list[str]) -> dict[str, float | None] | None:
        if judge is None:
            return None
        for attempt in range(4):
            try:
                return judge.judge(q_obj.question, q_obj.reference_answer or "", ans_text, ret_evs, graph_paths=ret_paths)
            except GenerationRateLimitError as exc:
                if attempt >= 3:
                    return None
                wait_s = exc.retry_after if exc.retry_after else (5.0 * (2**attempt))
                time.sleep(wait_s)
            except Exception:
                return None
        return None

    aggregates: list[GenerationAggregateMetrics] = []
    for sys_name in selected_modes:
        if sys_name not in mode_registry:
            print(f"[Bỏ qua] Không nhận diện được chế độ `{sys_name}`.")
            continue
        retriever, gen_mode = mode_registry[sys_name]
        samples_by_idx: dict[int, GenerationSampleMetrics] = {}
        pending_items: list[tuple[int, Any, str, list[Any], RetrievalResult | None]] = []
        print(f"\n=== Chạy chế độ: {sys_name} ({gen_mode.value}) ===")

        # Bước 1: Kiểm tra checkpoint & chạy truy xuất tuần tự (an toàn cho SQLite và CrossEncoder)
        for idx, (q, q_split, gold_evs) in enumerate(dataset, start=1):
            key = (sys_name, q.question_id)
            if key in done_map:
                rec = done_map[key]
                samples_by_idx[idx] = GenerationSampleMetrics(**rec["metrics"])
                continue
            retrieval_res = retriever.retrieve(q.question, top_k=args.top_k) if retriever is not None else None
            pending_items.append((idx, q, q_split, gold_evs, retrieval_res))

        def _process_one(item: tuple[int, Any, str, list[Any], RetrievalResult | None]) -> tuple[int, GenerationSampleMetrics | None]:
            idx_i, q_i, split_i, gold_i, ret_i = item
            try:
                ans = _generate_with_retry(generator, q_i.question, ret_i, gen_mode)
            except Exception as exc:
                print(f"  [Lỗi] {q_i.question_id}: {exc}")
                return idx_i, None
            ret_evs = ret_i.evidences if ret_i else []
            ret_paths = ret_i.graph_paths if ret_i else []
            judge_scores = _judge_with_retry(q_i, ans.answer, ret_evs, ret_paths)
            sample_m = evaluate_generation_sample(
                question_id=q_i.question_id,
                category=str(q_i.category),
                split=split_i,
                prediction=ans.answer,
                reference=q_i.reference_answer or "",
                from_year=q_i.from_year,
                to_year=q_i.to_year,
                cited_ids=ans.cited_evidence_ids,
                retrieved_evidences=ret_evs,
                gold_evidences=gold_i,
                latency_ms=ans.latency_ms,
                judge_scores=judge_scores,
            )
            with ckpt_lock:
                _append_checkpoint(
                    checkpoint_path,
                    {
                        "system_name": sys_name,
                        "question_id": q_i.question_id,
                        "category": str(q_i.category),
                        "split": split_i,
                        "answer": ans.answer,
                        "cited_evidence_ids": ans.cited_evidence_ids,
                        "metrics": asdict(sample_m),
                    },
                )
            if args.delay > 0:
                time.sleep(args.delay)
            return idx_i, sample_m

        completed_cnt = len(samples_by_idx)
        workers = max(1, args.workers)
        if workers == 1:
            for item in pending_items:
                idx_i, sm = _process_one(item)
                if sm is not None:
                    samples_by_idx[idx_i] = sm
                    completed_cnt += 1
                    if completed_cnt % 10 == 0 or completed_cnt == len(dataset):
                        print(f"  [{sys_name}] {completed_cnt}/{len(dataset)} · F1={sm.token_f1:.3f} · CiteR={sm.citation_recall:.2f}")
        else:
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futs = [pool.submit(_process_one, it) for it in pending_items]
                for fut in as_completed(futs):
                    idx_i, sm = fut.result()
                    if sm is not None:
                        samples_by_idx[idx_i] = sm
                        completed_cnt += 1
                        if completed_cnt % 10 == 0 or completed_cnt == len(dataset):
                            print(f"  [{sys_name}] {completed_cnt}/{len(dataset)} · F1={sm.token_f1:.3f} · CiteR={sm.citation_recall:.2f}")

        samples = [samples_by_idx[k] for k in sorted(samples_by_idx)]

        agg = aggregate_generation_metrics(sys_name, samples, scope=args.split)
        aggregates.append(agg)
        print(
            f"-> [{sys_name}] N={agg.count} | Token-F1={agg.token_f1*100:.1f}% | "
            f"TempVal={agg.temporal_validity*100:.1f}% | CiteR={agg.citation_recall*100:.1f}%"
        )

    paths = export_generation_reports(aggregates, out_dir=REPORTS_DIR, prefix=f"06_full_{run_id}")
    print("\nĐã xuất báo cáo Generation:")
    for k, p in paths.items():
        print(f"  - {k}: {p}")


if __name__ == "__main__":
    main()
