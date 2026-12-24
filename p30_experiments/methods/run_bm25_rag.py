"""Script đánh giá ĐỘC LẬP cho phương pháp 2: `bm25_rag` (Truy xuất từ khóa BM25 + Sinh có dẫn nguồn).

Chạy trực tiếp: `python p30_experiments/methods/run_bm25_rag.py`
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
from p30_experiments.retrievers import Bm25Retriever, CorpusStore


def main() -> None:
    def _build_retriever() -> Bm25Retriever:
        corpus = CorpusStore(source_db_path=DB_PATH, kg_db_path=VIGEOTIMEKG_DB_PATH)
        return Bm25Retriever(corpus=corpus, retriever_name="bm25_rag")

    run_single_method(
        method_name="bm25_rag",
        retriever_factory=_build_retriever,
        generation_mode=GenerationMode.GROUNDED,
    )


if __name__ == "__main__":
    main()
