"""Entity và Repository cho bảng `ui_setting` (lưu cấu hình giao diện dạng key-value)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import sqlite3
from typing import Any

from p10_annotation.database import SqliteDatabase

from p10_annotation.repositories.base import dump_json, parse_datetime, parse_json


@dataclass
class UiSetting:
    """Một cặp khóa-giá trị cấu hình giao diện lưu trong bảng `ui_setting`."""

    setting_key: str
    setting_value: str
    updated_at: datetime | None = None


class UiSettingRepository:
    """Kho lưu trữ cấu hình giao diện dạng key-value (bảng `ui_setting`)."""

    def __init__(self, db: SqliteDatabase) -> None:
        """Gắn kết nối `SqliteDatabase` cho `UiSettingRepository`.

        Nơi dùng: Khởi tạo trong tầng `composition` hoặc các use case quản lý cấu hình giao diện.
        """
        self._db = db

    @staticmethod
    def _to_entity(row: sqlite3.Row) -> UiSetting:
        """Chuyển một dòng `sqlite3.Row` của bảng `ui_setting` thành đối tượng `UiSetting`.

        Nơi dùng: Gọi nội bộ trong `get()`, `set()`, `list_all()`.
        """
        return UiSetting(
            setting_key=row["setting_key"],
            setting_value=row["setting_value"],
            updated_at=parse_datetime(row["updated_at"]),
        )

    def get(self, setting_key: str) -> UiSetting | None:
        """Lấy đầy đủ bản ghi `UiSetting` theo `setting_key` (trả `None` nếu chưa có).

        Nơi dùng: Khi cần đọc cả giá trị lẫn thời điểm `updated_at` của một cấu hình.
        """
        with self._db.session(read_only=True) as conn:
            row = conn.execute(
                "SELECT setting_key, setting_value, updated_at FROM ui_setting WHERE setting_key = ?",
                (setting_key,),
            ).fetchone()
            return self._to_entity(row) if row else None

    def get_value(self, setting_key: str, default: str | None = None) -> str | None:
        """Đọc nhanh giá trị chuỗi theo `setting_key`, trả `default` nếu chưa tồn tại.

        Nơi dùng: Khôi phục lựa chọn mặc định cho các ô nhập liệu/select trên giao diện.
        """
        item = self.get(setting_key)
        return item.setting_value if item is not None else default

    def get_json(self, setting_key: str, default: Any = None) -> Any:
        """Đọc và giải mã giá trị JSON (số, bool, list, dict) theo `setting_key`.

        Nơi dùng: Khôi phục các tham số không phải chuỗi như `batch_size`, `min_interval_sec` hoặc bộ lọc.
        """
        item = self.get(setting_key)
        if item is None:
            return default
        return parse_json(item.setting_value, default)

    def set(self, setting_key: str, setting_value: str) -> UiSetting:
        """Thêm mới hoặc ghi đè (`UPSERT`) giá trị chuỗi cho `setting_key`.

        Nơi dùng: Gọi khi người dùng thay đổi một tùy chọn trên giao diện cần lưu bền vững vào SQLite.
        """
        with self._db.session() as conn:
            conn.execute(
                """
                INSERT INTO ui_setting (setting_key, setting_value, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(setting_key) DO UPDATE SET
                    setting_value = excluded.setting_value,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (setting_key, setting_value),
            )
            row = conn.execute(
                "SELECT setting_key, setting_value, updated_at FROM ui_setting WHERE setting_key = ?",
                (setting_key,),
            ).fetchone()
            return self._to_entity(row)

    def set_json(self, setting_key: str, value: Any) -> UiSetting:
        """Mã hóa `value` sang chuỗi JSON rồi lưu (`UPSERT`) theo `setting_key`.

        Nơi dùng: Lưu cấu hình có kiểu dữ liệu số, boolean, list hoặc dict từ giao diện.
        """
        return self.set(setting_key, dump_json(value))

    def set_many(self, settings: dict[str, str]) -> list[UiSetting]:
        """Lưu hàng loạt nhiều cặp `setting_key -> setting_value` trong cùng một transaction.

        Nơi dùng: Lưu đồng bộ toàn bộ trạng thái form/sidebar cấu hình cùng lúc.
        """
        if not settings:
            return []
        with self._db.session() as conn:
            conn.executemany(
                """
                INSERT INTO ui_setting (setting_key, setting_value, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(setting_key) DO UPDATE SET
                    setting_value = excluded.setting_value,
                    updated_at = CURRENT_TIMESTAMP
                """,
                list(settings.items()),
            )
            placeholders = ", ".join("?" for _ in settings)
            rows = conn.execute(
                f"SELECT setting_key, setting_value, updated_at FROM ui_setting "
                f"WHERE setting_key IN ({placeholders}) ORDER BY setting_key",
                tuple(settings.keys()),
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def list_all(self) -> list[UiSetting]:
        """Lấy toàn bộ các bản ghi cấu hình giao diện, sắp xếp theo `setting_key`.

        Nơi dùng: Hiển thị hoặc kiểm tra toàn bộ cấu hình đang lưu trong DB.
        """
        with self._db.session(read_only=True) as conn:
            rows = conn.execute(
                "SELECT setting_key, setting_value, updated_at FROM ui_setting ORDER BY setting_key"
            ).fetchall()
            return [self._to_entity(r) for r in rows]

    def as_dict(self) -> dict[str, str]:
        """Nạp toàn bộ bảng `ui_setting` thành dict `{setting_key: setting_value}`.

        Nơi dùng: Nạp một lần khi khởi động giao diện để tránh truy vấn lặp lại nhiều lần.
        """
        return {item.setting_key: item.setting_value for item in self.list_all()}

    def delete(self, setting_key: str) -> None:
        """Xóa một cấu hình theo `setting_key` (đưa tùy chọn về mặc định).

        Nơi dùng: Khi cần reset một cấu hình giao diện cụ thể.
        """
        with self._db.session() as conn:
            conn.execute("DELETE FROM ui_setting WHERE setting_key = ?", (setting_key,))
