"""Entrypoint chạy đánh giá toàn bộ các chế độ Truy xuất (`0` token LLM) và xuất bảng Markdown + LaTeX.

Bấm nút Run ▶ trực tiếp trong PyCharm hoặc chạy CLI:
  `python p30_experiments/entrypoint/run_retrieval_eval.py --split test --top-k 10`
"""

from __future__ import annotations

import argparse
from importlib.util import find_spec
from pathlib import Path
import sys
import time

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, REPORTS_DIR, VIGEOTIMEKG_DB_PATH
from p10_annotation.database import SqliteDatabase
from p10_annotation.repositories import (
    BenchmarkGroupRepository,
    QaEvidence,
    QaEvidenceRepository,
    QaQuestion,
    QaQuestionRepository,
)
from p30_experiments.evaluation import (
    RetrievalAggregateMetrics,
    RetrievalSampleMetrics,
    aggregate_retrieval_metrics,
    evaluate_retrieval_sample,
    export_retrieval_reports,
)
from p30_experiments.ports import RetrieverPort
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


def load_benchmark_split(
    split: str = "test",
    limit: int = 0,
) -> list[tuple[QaQuestion, str, list[QaEvidence]]]:
    """Đọc danh sách `(QaQuestion, split, list[QaEvidence])` từ `p00_data/vn_history_geography.db`.

    Nơi dùng: Gọi trong `run_retrieval_eval.py` và `run_full_benchmark.py`.
    """
    db = SqliteDatabase(DB_PATH)
    q_repo = QaQuestionRepository(db)
    g_repo = BenchmarkGroupRepository(db)
    ev_repo = QaEvidenceRepository(db)

    groups_map = {g.group_id: str(g.split or "") for g in g_repo.list_all()}
    items: list[tuple[QaQuestion, str, list[QaEvidence]]] = []
    for q in q_repo.list_all():
        q_split = groups_map.get(q.group_id or "", "")
        if split != "all" and q_split != split:
            continue
        evs = ev_repo.list_by_question(q.question_id)
        items.append((q, q_split, evs))
    if limit > 0:
        items = items[:limit]
    return items


def build_retrievers(
    include_vector: bool = True,
    include_rerank: bool = True,
    rerank_candidates: int = 12,
) -> list[RetrieverPort]:
    """Khởi tạo các bộ truy xuất (BM25, Vector-Chunk, Hybrid + Rerank, Static KG, và các biến thể ViGeoTimeKG).

    Mục đích: Dùng chung 1 `CorpusStore`, 1 `Bm25Retriever`, 1 `VectorRetriever` và 1 `CrossEncoderReranker` (có cache).
    Nơi dùng: Gọi trong `main()` của `run_retrieval_eval.py`.
    """
    corpus = CorpusStore(source_db_path=DB_PATH, kg_db_path=VIGEOTIMEKG_DB_PATH)
    bm25 = Bm25Retriever(corpus=corpus, retriever_name="bm25_rag")
    retrievers: list[RetrieverPort] = [bm25]

    dense: VectorRetriever | None = None
    reranker: CrossEncoderReranker | None = None
    if include_vector and find_spec("sentence_transformers") is not None:
        dense = VectorRetriever(source_db_path=DB_PATH, retriever_name="vector_rag")
        retrievers.append(dense)
        retrievers.append(
            HybridTextRetriever(
                sparse_retriever=bm25,
                dense_retriever=dense,
                reranker=None,
                retriever_name="hybrid_rrf_only",
            )
        )
        if include_rerank:
            reranker = CrossEncoderReranker()
            retrievers.append(
                HybridTextRetriever(
                    sparse_retriever=bm25,
                    dense_retriever=dense,
                    reranker=reranker,
                    rerank_candidates=rerank_candidates,
                    retriever_name="hybrid_text_rag",
                )
            )
    elif include_vector:
        print(
            "[Lưu ý] Chưa cài `sentence-transformers` nên tạm bỏ qua `vector_rag` và `hybrid_text_rag` "
            "(cài bằng `pip install sentence-transformers` để chạy thêm 2 chế độ này)."
        )

    retrievers.append(
        StaticKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            retriever_name="static_kg_rag",
        )
    )
    retrievers.append(
        ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=dense,
            reranker=None,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            weights=RankingWeights(w_sem=0.65, w_temp=0.0, w_graph=0.18, w_admin=0.10, w_prov=0.07),
            use_multi_step_2025=True,
            retriever_name="vigeotimekg_no_temp",
        )
    )
    retrievers.append(
        ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=dense,
            reranker=None,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            weights=RankingWeights(w_sem=0.60, w_temp=0.10, w_graph=0.15, w_admin=0.08, w_prov=0.07),
            use_multi_step_2025=False,
            retriever_name="vigeotimekg_no_2025",
        )
    )
    retrievers.append(
        ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=dense,
            reranker=None,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            weights=RankingWeights(w_sem=0.60, w_temp=0.10, w_graph=0.15, w_admin=0.08, w_prov=0.07),
            use_multi_step_2025=False,
            use_graph_expansion=False,
            retriever_name="vigeotimekg_no_expansion",
        )
    )
    retrievers.append(
        ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=dense,
            reranker=None,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            weights=RankingWeights(w_sem=0.65, w_temp=0.10, w_graph=0.17, w_admin=0.08, w_prov=0.0),
            use_multi_step_2025=True,
            retriever_name="vigeotimekg_no_prov",
        )
    )
    retrievers.append(
        ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=dense,
            reranker=None,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            weights=RankingWeights(w_sem=0.60, w_temp=0.10, w_graph=0.15, w_admin=0.08, w_prov=0.07),
            use_multi_step_2025=True,
            retriever_name="vigeotimekg_no_rerank",
        )
    )
    retrievers.append(
        ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=dense,
            reranker=reranker,
            rerank_candidates=rerank_candidates,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            weights=RankingWeights(w_sem=0.60, w_temp=0.10, w_graph=0.15, w_admin=0.08, w_prov=0.07),
            use_multi_step_2025=True,
            retriever_name="vigeotimekg_full",
        )
    )
    return retrievers


def main() -> None:
    """Chạy đánh giá Retrieval trên toàn bộ tập `split` và xuất báo cáo `.md`, `.tex`, `.json` vào `exports/reports/`.

    Nơi dùng: Bấm Run ▶ trong PyCharm hoặc chạy trực tiếp qua CLI.
    """
    parser = argparse.ArgumentParser(description="Evaluate all retrieval baselines + ViGeoTimeKG (0 LLM tokens)")
    parser.add_argument("--split", choices=("test", "dev", "all"), default="test")
    parser.add_argument("--top-k", type=int, default=10)
    parser.add_argument("--limit", type=int, default=0, help="Giới hạn số câu chạy thử (0 = chạy hết).")
    parser.add_argument("--no-vector", action="store_true", help="Bỏ qua VectorRetriever kể cả khi đã cài.")
    parser.add_argument("--no-rerank", action="store_true", help="Tắt PhoRanker để chạy nhanh chỉ số không rerank.")
    parser.add_argument("--rerank-candidates", type=int, default=12, help="Số ứng viên đưa qua PhoRanker.")
    parser.add_argument("--out-dir", type=Path, default=REPORTS_DIR)
    args = parser.parse_args()

    t0 = time.perf_counter()
    dataset = load_benchmark_split(split=args.split, limit=args.limit)
    print(f"Đã nạp {len(dataset)} câu hỏi (split={args.split}). Đang khởi tạo các Retriever...")
    retrievers = build_retrievers(
        include_vector=not args.no_vector,
        include_rerank=not args.no_rerank,
        rerank_candidates=args.rerank_candidates,
    )

    aggregates: list[RetrievalAggregateMetrics] = []
    for ret in retrievers:
        t_r = time.perf_counter()
        samples: list[RetrievalSampleMetrics] = []
        for q, q_split, gold_evs in dataset:
            res = ret.retrieve(q.question, top_k=max(args.top_k, 10))
            samples.append(
                evaluate_retrieval_sample(
                    question_id=q.question_id,
                    category=str(q.category),
                    split=q_split,
                    retrieved_evidences=res.evidences,
                    gold_evidences=gold_evs,
                    latency_ms=res.latency_ms,
                )
            )
        agg = aggregate_retrieval_metrics(ret.name, samples, scope=args.split)
        aggregates.append(agg)
        print(
            f"  [{ret.name:20s}] R@1={agg.recall_at_1*100:5.1f}% | R@5={agg.recall_at_5*100:5.1f}% | "
            f"MRR={agg.mrr*100:5.1f}% | Evid.R@5={agg.evidence_recall_at_5*100:5.1f}% | "
            f"Evid.R@10={agg.evidence_recall_at_10*100:5.1f}% ({time.perf_counter()-t_r:.1f}s)"
        )

    prefix = f"05_retrieval_eval_{args.split}"
    paths = export_retrieval_reports(aggregates, out_dir=args.out_dir, prefix=prefix)
    print(f"\nHoàn tất trong {time.perf_counter()-t0:.1f}s! Đã xuất:")
    for k, p in paths.items():
        print(f"  - {k}: {p}")


if __name__ == "__main__":
    main()
