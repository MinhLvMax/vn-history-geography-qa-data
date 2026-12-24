"""Adapter truy xuất Hybrid Text (`HybridTextRetriever`) kết hợp BM25 + Vector (RRF) và tùy chọn Cross-Encoder Reranker."""

from __future__ import annotations

from pathlib import Path
import sys
import time

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from p30_experiments.ports import RetrievalError, RetrievalResult, RetrievedEvidence, RetrieverPort
from p30_experiments.retrievers.bm25_retriever import Bm25Retriever
from p30_experiments.retrievers.corpus_store import CorpusStore
from p30_experiments.retrievers.reranker import CrossEncoderReranker
from p30_experiments.retrievers.vector_retriever import VectorRetriever


class HybridTextRetriever(RetrieverPort):
    """Kết hợp BM25 + Vector bằng RRF, sau đó tùy chọn xếp hạng lại bằng `CrossEncoderReranker` (`PhoRanker`)."""

    def __init__(
        self,
        sparse_retriever: RetrieverPort,
        dense_retriever: RetrieverPort,
        reranker: CrossEncoderReranker | None = None,
        rrf_k: int = 60,
        candidate_multiplier: int = 4,
        rerank_candidates: int = 20,
        retriever_name: str = "hybrid_text_rag",
    ) -> None:
        """Nhận vào bộ truy xuất từ khóa (`sparse_retriever`), vector (`dense_retriever`) và tùy chọn `reranker` qua DI.

        Nơi dùng: Baseline `Hybrid Text RAG` (có hoặc không có `PhoRanker`) trong `p30_experiments`.
        """
        self._sparse = sparse_retriever
        self._dense = dense_retriever
        self._reranker = reranker
        self._rrf_k = rrf_k
        self._candidate_multiplier = candidate_multiplier
        self._rerank_candidates = rerank_candidates
        self._name = retriever_name

    @property
    def name(self) -> str:
        """Tên định danh chế độ truy xuất Hybrid Text."""
        return self._name

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        from_year: int | None = None,
        to_year: int | None = None,
    ) -> RetrievalResult:
        """Gọi BM25 & Vector lấy ứng viên, gộp hạng theo RRF, và xếp hạng lại bằng `reranker` (nếu có).

        Nơi dùng: Chạy baseline `hybrid_text_rag` trong bộ đánh giá thực nghiệm.
        """
        t0 = time.perf_counter()
        pool_target = max(top_k, self._rerank_candidates) if self._reranker is not None else top_k
        cand_k = max(pool_target * self._candidate_multiplier, 30)
        res_sparse = self._sparse.retrieve(query, top_k=cand_k, from_year=from_year, to_year=to_year)
        res_dense = self._dense.retrieve(query, top_k=cand_k, from_year=from_year, to_year=to_year)

        rrf_scores: dict[str, float] = {}
        ev_map: dict[str, RetrievedEvidence] = {}
        breakdowns: dict[str, dict[str, float]] = {}

        # Ưu tiên giữ đoạn chunk gọn từ dense nếu cả 2 nhánh cùng trả về chung 1 evidence_id
        for rank, ev in enumerate(res_dense.evidences, start=1):
            rrf_scores[ev.evidence_id] = rrf_scores.get(ev.evidence_id, 0.0) + 1.0 / (self._rrf_k + rank)
            ev_map[ev.evidence_id] = ev
            breakdowns.setdefault(ev.evidence_id, {})["rank_dense"] = float(rank)

        for rank, ev in enumerate(res_sparse.evidences, start=1):
            rrf_scores[ev.evidence_id] = rrf_scores.get(ev.evidence_id, 0.0) + 1.0 / (self._rrf_k + rank)
            ev_map.setdefault(ev.evidence_id, ev)
            breakdowns.setdefault(ev.evidence_id, {})["rank_sparse"] = float(rank)

        ranked_ids = sorted(rrf_scores.keys(), key=lambda eid: rrf_scores[eid], reverse=True)[:pool_target]
        evidences: list[RetrievedEvidence] = []
        for eid in ranked_ids:
            base = ev_map[eid]
            sc = round(rrf_scores[eid], 6)
            bd = dict(base.score_breakdown)
            bd.update(breakdowns.get(eid, {}))
            bd["s_rrf"] = sc
            evidences.append(
                RetrievedEvidence(
                    evidence_id=base.evidence_id,
                    source_kind=base.source_kind,
                    text=base.text,
                    score=sc,
                    page_id=base.page_id,
                    external_source=base.external_source,
                    from_year=base.from_year,
                    to_year=base.to_year,
                    score_breakdown=bd,
                    metadata=dict(base.metadata),
                )
            )

        if self._reranker is not None:
            evidences = self._reranker.rerank(query=query, evidences=evidences, top_k=top_k)
        else:
            evidences = evidences[:top_k]

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return RetrievalResult(
            retriever_name=self.name,
            query=query,
            evidences=evidences,
            latency_ms=elapsed_ms,
        )


def main() -> None:
    """Chạy kiểm thử nóng `HybridTextRetriever` (BM25 + Vector-Chunk + PhoRanker) trực tiếp trong terminal.

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `hybrid_text_retriever.py` để test nhanh.
    """
    print("Đang nạp BM25 + Vector (bảng `chunk`) + PhoRanker cho HybridTextRetriever...")
    corpus = CorpusStore()
    retriever = HybridTextRetriever(
        sparse_retriever=Bm25Retriever(corpus=corpus),
        dense_retriever=VectorRetriever(),
        reranker=CrossEncoderReranker(),
    )
    print("Sẵn sàng. Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[Hybrid+Rerank] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        try:
            res = retriever.retrieve(query, top_k=5)
        except RetrievalError as exc:
            print(f"Lỗi: {exc}")
            break
        print(f"Thời gian: {res.latency_ms} ms")
        for idx, ev in enumerate(res.evidences, start=1):
            snippet = " ".join(ev.text.split())[:180]
            print(f"  {idx}. [{ev.evidence_id}] ({ev.source_kind}) score={ev.score} | {snippet}...")


if __name__ == "__main__":
    main()
