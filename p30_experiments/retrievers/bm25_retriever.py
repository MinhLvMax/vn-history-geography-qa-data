"""Adapter truy xuất BM25 (`Bm25Retriever`) cài đặt Okapi BM25 bằng Python thuần + chỉ mục đảo."""

from __future__ import annotations

from collections import Counter, defaultdict
import math
from pathlib import Path
import sys
import time

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from p20_vigeotimekg.text_utils import normalize_vi
from p30_experiments.ports import RetrievalResult, RetrievedEvidence, RetrieverPort
from p30_experiments.retrievers.corpus_store import CorpusStore


class Bm25Retriever(RetrieverPort):
    """Bộ truy xuất từ khóa Okapi BM25 (`k1=1.5`, `b=0.75`) trên kho văn bản `CorpusStore`."""

    def __init__(
        self,
        corpus: CorpusStore | None = None,
        k1: float = 1.5,
        b: float = 0.75,
        retriever_name: str = "bm25_rag",
    ) -> None:
        """Xây chỉ mục đảo BM25 một lần trên toàn bộ `CorpusStore` để truy vấn trong vài mili-giây.

        Nơi dùng: Baseline #2 (`BM25 RAG`) và làm thành phần từ khóa cho `HybridTextRetriever` / `ViGeoTimeKgRetriever`.
        """
        self._corpus = corpus or CorpusStore()
        self._k1 = k1
        self._b = b
        self._name = retriever_name

        self._n_docs = len(self._corpus.documents)
        self._doc_lens: list[int] = []
        self._postings: dict[str, list[tuple[int, int]]] = defaultdict(list)

        for idx, doc in enumerate(self._corpus.documents):
            tokens = doc.norm_tokens
            self._doc_lens.append(len(tokens))
            tf = Counter(tokens)
            for term, freq in tf.items():
                self._postings[term].append((idx, freq))

        self._avgdl = (sum(self._doc_lens) / self._n_docs) if self._n_docs else 1.0
        self._idf: dict[str, float] = {
            term: math.log((self._n_docs - len(plist) + 0.5) / (len(plist) + 0.5) + 1.0)
            for term, plist in self._postings.items()
        }

    @property
    def name(self) -> str:
        """Tên định danh chế độ truy xuất BM25."""
        return self._name

    @property
    def corpus(self) -> CorpusStore:
        """Trả về `CorpusStore` đang được đánh chỉ mục."""
        return self._corpus

    def score_all(self, query: str, source_kind: str | None = None) -> dict[int, float]:
        """Tính điểm BM25 cho các tài liệu có ít nhất 1 từ khóa trùng với `query` (tùy chọn lọc theo `source_kind`).

        Nơi dùng: Gọi nội bộ trong `retrieve()` và bởi `ViGeoTimeKgRetriever` để tách truy xuất trang sách khỏi văn bản 2025.
        """
        q_tokens = normalize_vi(query).split()
        if not q_tokens or self._n_docs == 0:
            return {}
        scores: dict[int, float] = defaultdict(float)
        for term in set(q_tokens):
            plist = self._postings.get(term)
            if not plist:
                continue
            idf = self._idf[term]
            for doc_idx, tf in plist:
                if source_kind is not None and self._corpus.documents[doc_idx].source_kind != source_kind:
                    continue
                dl = self._doc_lens[doc_idx]
                denom = tf + self._k1 * (1.0 - self._b + self._b * dl / self._avgdl)
                scores[doc_idx] += idf * (tf * (self._k1 + 1.0)) / denom
        return dict(scores)

    def retrieve_by_kind(self, query: str, source_kind: str, top_k: int = 10) -> list[RetrievedEvidence]:
        """Truy xuất `top_k` tài liệu thuộc đúng loại `source_kind` (`'book'` hoặc `'legal_2025'`) theo điểm BM25.

        Nơi dùng: Gọi trong `ViGeoTimeKgRetriever` để lấy trang sách lịch sử không bị nhiễu bởi 34 điều khoản NQ 202/2025.
        """
        raw_scores = self.score_all(query, source_kind=source_kind)
        ranked = sorted(raw_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        max_s = ranked[0][1] if ranked and ranked[0][1] > 0 else 1.0
        out: list[RetrievedEvidence] = []
        for doc_idx, sc in ranked:
            doc = self._corpus.documents[doc_idx]
            out.append(
                RetrievedEvidence(
                    evidence_id=doc.doc_id,
                    source_kind=doc.source_kind,
                    text=doc.text,
                    score=round(sc, 4),
                    page_id=doc.page_id,
                    external_source=doc.external_source,
                    from_year=doc.from_year,
                    to_year=doc.to_year,
                    score_breakdown={"s_bm25": round(sc, 4), "s_sem": round(sc / max_s, 4)},
                    metadata=dict(doc.metadata),
                )
            )
        return out

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        from_year: int | None = None,
        to_year: int | None = None,
    ) -> RetrievalResult:
        """Truy xuất `top_k` tài liệu có điểm Okapi BM25 cao nhất cho câu hỏi `query`.

        Nơi dùng: Chạy baseline `bm25_rag` và tái sử dụng trong `HybridTextRetriever`.
        """
        t0 = time.perf_counter()
        raw_scores = self.score_all(query)
        ranked = sorted(raw_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        max_s = ranked[0][1] if ranked and ranked[0][1] > 0 else 1.0

        evidences: list[RetrievedEvidence] = []
        for doc_idx, sc in ranked:
            doc = self._corpus.documents[doc_idx]
            norm_sc = round(sc / max_s, 4)
            evidences.append(
                RetrievedEvidence(
                    evidence_id=doc.doc_id,
                    source_kind=doc.source_kind,
                    text=doc.text,
                    score=round(sc, 4),
                    page_id=doc.page_id,
                    external_source=doc.external_source,
                    from_year=doc.from_year,
                    to_year=doc.to_year,
                    score_breakdown={"s_bm25": round(sc, 4), "s_sem": norm_sc},
                    metadata=dict(doc.metadata),
                )
            )

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return RetrievalResult(
            retriever_name=self.name,
            query=query,
            evidences=evidences,
            latency_ms=elapsed_ms,
        )


def main() -> None:
    """Chạy kiểm thử nóng `Bm25Retriever` trực tiếp trong terminal (nhập câu hỏi để xem Top-5).

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `bm25_retriever.py` để test nhanh.
    """
    print("Đang nạp chỉ mục BM25...")
    retriever = Bm25Retriever()
    print(f"Sẵn sàng ({len(retriever.corpus.documents):,} tài liệu). Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[BM25] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        res = retriever.retrieve(query, top_k=5)
        print(f"Thời gian: {res.latency_ms} ms")
        for idx, ev in enumerate(res.evidences, start=1):
            snippet = " ".join(ev.text.split())[:180]
            print(f"  {idx}. [{ev.evidence_id}] ({ev.source_kind}) score={ev.score} | {snippet}...")


if __name__ == "__main__":
    main()
