"""UseCase đọc toàn bộ cấu hình giao diện đã lưu từ bảng `ui_setting`."""

from __future__ import annotations

from p10_annotation.repositories import UiSettingRepository


class LoadUiSettingsUseCase:
    """UseCase nạp toàn bộ cặp `setting_key -> setting_value` từ bảng `ui_setting`."""

    def __init__(self, ui_setting_repo: UiSettingRepository) -> None:
        """Nhận `UiSettingRepository` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()`.
        """
        self._ui_setting_repo = ui_setting_repo

    def execute(self) -> dict[str, str]:
        """Trả về toàn bộ cấu hình giao diện đang lưu dưới dạng `dict[str, str]`.

        Nơi dùng: Gọi một lần khi khởi tạo phiên trong `AnnotationUI._init_session_state()`.
        """
        return self._ui_setting_repo.as_dict()
