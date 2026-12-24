"""Khởi tạo và cập nhật toàn bộ các bảng benchmark QA trong 00_data/vn_history_geography.db."""

from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import DB_PATH, SQL_DIR


def main() -> None:
    """Thực thi lần lượt các tệp `sql/*.sql` để khởi tạo/cập nhật bảng benchmark rồi kiểm tra khóa ngoại & toàn vẹn DB.

    Nơi dùng: Chạy trực tiếp bằng `python scripts/init_benchmark_tables.py` mỗi khi thêm file migration SQL mới.
    """
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Không tìm thấy CSDL: {DB_PATH}")

    sql_files = sorted(SQL_DIR.glob("*.sql"))
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        for sql_file in sql_files:
            conn.executescript(sql_file.read_text(encoding="utf-8"))
        conn.commit()

        fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
        if fk_errors:
            raise RuntimeError(f"Lỗi khóa ngoại: {fk_errors}")
        integrity = conn.execute("PRAGMA integrity_check;").fetchone()[0]
        if integrity != "ok":
            raise RuntimeError(f"Lỗi integrity_check: {integrity}")

        tables = [
            t[0]
            for t in conn.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name != 'sqlite_sequence' ORDER BY name"
            ).fetchall()
        ]
        print("Các bảng hiện có:", tables)
        for tbl in ("benchmark_group", "qa_question", "qa_evidence", "qa_annotation", "ui_setting", "chunk"):
            cols = [c[1] for c in conn.execute(f'PRAGMA table_info("{tbl}")').fetchall()]
            cnt = conn.execute(f'SELECT COUNT(*) FROM "{tbl}"').fetchone()[0]
            print(f"  - {tbl} ({cnt} dòng): {cols}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
