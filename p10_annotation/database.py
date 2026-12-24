"""Quản lý kết nối SQLite cho CSDL vn_history_geography.db."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
import sys
from typing import Iterator

from config import DB_PATH as DEFAULT_DB_PATH


class SqliteDatabase:
    """Quản lý kết nối SQLite chuẩn hóa (bật `foreign_keys = ON`, trả về `sqlite3.Row`)."""

    def __init__(self, db_path: str | Path = DEFAULT_DB_PATH) -> None:
        """Lưu đường dẫn tệp SQLite sẽ dùng cho mọi kết nối (mặc định lấy từ `config.DB_PATH`).

        Nơi dùng: Khởi tạo 1 lần trong `AnnotationUseCase.__init__()` rồi truyền vào các Repository.
        """
        self.db_path = Path(db_path)

    def connect(self, read_only: bool = False) -> sqlite3.Connection:
        """Mở kết nối SQLite mới (bật `PRAGMA foreign_keys = ON` và `row_factory = sqlite3.Row`).

        Mục đích: Đảm bảo mọi truy vấn đều tôn trọng khóa ngoại và đọc được cột theo tên.
        Nơi dùng: Gọi nội bộ bởi `session()`.
        """
        if not self.db_path.exists():
            raise FileNotFoundError(f"Không tìm thấy tệp CSDL SQLite: {self.db_path}")

        if read_only:
            conn = sqlite3.connect(f"file:{self.db_path.as_posix()}?mode=ro", uri=True)
        else:
            conn = sqlite3.connect(str(self.db_path))

        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    @contextmanager
    def session(self, read_only: bool = False) -> Iterator[sqlite3.Connection]:
        """Context manager mở phiên làm việc SQLite, tự `commit` khi xong, `rollback` nếu lỗi và luôn đóng kết nối.

        Mục đích: Tránh rò rỉ kết nối hoặc khóa file DB khi có ngoại lệ.
        Nơi dùng: Dùng trong mọi hàm truy vấn/ghi dữ liệu của cả 6 Repository.
        """
        conn = self.connect(read_only=read_only)
        try:
            yield conn
            if not read_only:
                conn.commit()
        except Exception:
            if not read_only:
                conn.rollback()
            raise
        finally:
            conn.close()
