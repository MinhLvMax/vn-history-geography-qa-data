"""Script đánh giá ĐỘC LẬP cho phương pháp 1: `llm_only` (LLM thuần không có ngữ cảnh truy xuất).

Chạy trực tiếp: `python p30_experiments/methods/run_llm_only.py`
"""

from __future__ import annotations

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from p30_experiments.methods._runner_core import run_single_method
from p30_experiments.ports import GenerationMode


def main() -> None:
    run_single_method(
        method_name="llm_only",
        retriever_factory=lambda: None,
        generation_mode=GenerationMode.LLM_ONLY,
    )


if __name__ == "__main__":
    main()
