"""Script đánh giá ĐỘC LẬP cho phương pháp 5: `static_kg_rag` (Đồ thị tĩnh 1-hop, không thời gian, không 2025).

Chạy trực tiếp: `python p30_experiments/methods/run_static_kg_rag.py`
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
from p30_experiments.retrievers import Bm25Retriever, CorpusStore, StaticKgRetriever


def main() -> None:
    def _build_retriever() -> StaticKgRetriever:
        corpus = CorpusStore(source_db_path=DB_PATH, kg_db_path=VIGEOTIMEKG_DB_PATH)
        bm25 = Bm25Retriever(corpus=corpus)
        return StaticKgRetriever(
            corpus=corpus,
            bm25_retriever=bm25,
            kg_db_path=VIGEOTIMEKG_DB_PATH,
            retriever_name="static_kg_rag",
        )

    run_single_method(
        method_name="static_kg_rag",
        retriever_factory=_build_retriever,
        generation_mode=GenerationMode.GROUNDED,
    )


if __name__ == "__main__":
    main()
