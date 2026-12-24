"""Script đánh giá ĐỘC LẬP cho phương pháp 3: `vector_rag` (Truy xuất Vector Bi-Encoder + Sinh có dẫn nguồn).

Chạy trực tiếp: `python p30_experiments/methods/run_vector_rag.py`
"""

from __future__ import annotations

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH
from p30_experiments.methods._runner_core import run_single_method
from p30_experiments.ports import GenerationMode
from p30_experiments.retrievers import VectorRetriever


def main() -> None:
    run_single_method(
        method_name="vector_rag",
        retriever_factory=lambda: VectorRetriever(source_db_path=DB_PATH, retriever_name="vector_rag"),
        generation_mode=GenerationMode.GROUNDED,
    )


if __name__ == "__main__":
    main()
