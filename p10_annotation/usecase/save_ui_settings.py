"""UseCase lưu một hoặc nhiều cặp cấu hình giao diện vào bảng `ui_setting`."""

from __future__ import annotations

from p10_annotation.repositories import UiSetting, UiSettingRepository


class SaveUiSettingsUseCase:
    """UseCase lưu hàng loạt cặp `setting_key -> setting_value` (`UPSERT`) vào bảng `ui_setting`."""

    def __init__(self, ui_setting_repo: UiSettingRepository) -> None:
        """Nhận `UiSettingRepository` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()`.
        """
        self._ui_setting_repo = ui_setting_repo

    def execute(self, settings: dict[str, str]) -> list[UiSetting]:
        """Lưu các cặp khóa-giá trị cấu hình vào SQLite và trả về danh sách `UiSetting` đã lưu.

        Nơi dùng: Gọi trong `AnnotationUI._persist_settings()` mỗi khi người dùng đổi tùy chọn trên UI.
        """
        cleaned = {
            str(k).strip(): str(v)
            for k, v in settings.items()
            if str(k).strip()
        }
        if not cleaned:
            return []
        return self._ui_setting_repo.set_many(cleaned)
