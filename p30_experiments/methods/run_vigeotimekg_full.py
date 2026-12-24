"""Script đánh giá ĐỘC LẬP cho phương pháp 6: `vigeotimekg_full` (Hệ thống chính ViGeoTimeKG đầy đủ).

Chạy trực tiếp: `python p30_experiments/methods/run_vigeotimekg_full.py`
"""

from __future__ import annotations

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, VIGEOTIMEKG_DB_PATH
from p30_experiments.methods._runner_core import run_single_method
from p30_experiments.ports import GenerationMode
from p30_experiments.retrievers import (
    Bm25Retriever,
    CorpusStore,
    CrossEncoderReranker,
    VectorRetriever,
    ViGeoTimeKgRetriever,
)


def main() -> None:
    def _build_retriever() -> ViGeoTimeKgRetriever:
        corpus = CorpusStore(source_db_path=DB_PATH, kg_db_path=VIGEOTIMEKG_DB_PATH)
        bm25 = Bm25Retriever(corpus=corpus)
        vector = VectorRetriever(source_db_path=DB_PATH, retriever_name="vector_rag")
        reranker = CrossEncoderReranker()
        return ViGeoTimeKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            dense_retriever=vector,
            reranker=reranker,
            rerank_candidates=12,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            retriever_name="vigeotimekg_full",
        )

    run_single_method(
        method_name="vigeotimekg_full",
        retriever_factory=_build_retriever,
        generation_mode=GenerationMode.GROUNDED,
    )


if __name__ == "__main__":
    main()
