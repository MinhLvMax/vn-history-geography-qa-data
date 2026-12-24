"""Entrypoint khởi chạy giao diện Streamlit gán nhãn Benchmark QA.

Bấm nút Run ▶ trực tiếp trên tệp này trong PyCharm (hoặc chạy `python 10_annotation/entrypoint/run_annotation_ui.py`)
để tự động mở giao diện web mà không cần gõ `streamlit run` trong terminal.
"""

from __future__ import annotations

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from streamlit import runtime
from streamlit.web import cli as stcli

from p10_annotation.composition import build_annotation_ui


def main() -> None:
    """Điểm khởi chạy giao diện: tự bật Streamlit nếu chạy bằng Python/PyCharm, hoặc lắp UI qua `composition.bootstrap` và chạy.

    Mục đích: Giữ tệp entrypoint thật mỏng — chỉ lo khởi chạy Streamlit và gọi `build_annotation_ui().run()`.
    Nơi dùng: Khối `if __name__ == "__main__":` khi bấm Run ▶ trên tệp này.
    """
    if runtime.exists():
        build_annotation_ui().run()
    else:
        sys.argv = ["streamlit", "run", str(Path(__file__).resolve()), *sys.argv[1:]]
        sys.exit(stcli.main())


if __name__ == "__main__":
    main()
