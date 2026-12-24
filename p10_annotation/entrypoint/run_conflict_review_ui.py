"""Entrypoint khởi chạy giao diện dùng 1 lần để duyệt nhanh các câu xung đột LLM (so sánh Trước / Sau).

Bấm nút Run ▶ trực tiếp trên tệp này trong PyCharm (hoặc chạy `python 10_annotation/entrypoint/run_conflict_review_ui.py`)
để tự động mở giao diện đối chiếu Vòng 1 vs. Bản đã sửa và duyệt Gold 1 chạm.
"""

from __future__ import annotations

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from streamlit import runtime
from streamlit.web import cli as stcli

from p10_annotation.composition import build_conflict_review_ui


def main() -> None:
    """Khởi chạy Streamlit cho `ConflictReviewUI` (tự bật server nếu chạy trực tiếp từ Python/PyCharm).

    Nơi dùng: Khối `if __name__ == "__main__":` khi bấm Run ▶ trên tệp này.
    """
    if runtime.exists():
        build_conflict_review_ui().run()
    else:
        sys.argv = ["streamlit", "run", str(Path(__file__).resolve()), *sys.argv[1:]]
        sys.exit(stcli.main())


if __name__ == "__main__":
    main()
