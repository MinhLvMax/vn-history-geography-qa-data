"""Thành phần dùng chung cho các repository (exceptions và hàm chuyển đổi dữ liệu)."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from typing import Any


class RepositoryError(Exception):
    """Lỗi gốc của tầng Repository."""


class EntityNotFound(RepositoryError):
    """Không tìm thấy bản ghi theo khóa yêu cầu."""


class EntityAlreadyExists(RepositoryError):
    """Bản ghi vi phạm ràng buộc khóa chính hoặc UNIQUE."""


def utcnow() -> datetime:
    """Trả về thời điểm hiện tại theo múi giờ UTC.

    Nơi dùng: Hàm tiện ích dùng chung khi cần tạo timestamp phía Python cho các entity.
    """
    return datetime.now(timezone.utc)


def parse_datetime(raw: str | None) -> datetime | None:
    """Chuyển chuỗi thời gian từ SQLite/ISO sang đối tượng `datetime` (trả `None` nếu rỗng/lỗi).

    Nơi dùng: Gọi trong `_to_entity()` của `PageRepository`, `PageEmbeddingRepository`, `QaQuestionRepository`, `QaAnnotationRepository`.
    """
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError:
        return None


def parse_json(raw: Any, default: Any) -> Any:
    """Giải mã chuỗi JSON lưu trong cột SQLite sang `dict`/`list` (trả `default` nếu `None` hoặc lỗi).

    Nơi dùng: Gọi trong `_to_entity()` của `PageRepository` (`page_metadata`, `graph_extraction`) và `QaQuestionRepository` (`gold_entities`, `gold_graph_path`).
    """
    if raw is None:
        return default
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return default


def dump_json(value: Any) -> str:
    """Chuyển `list`/`dict` Python sang chuỗi JSON giữ nguyên dấu tiếng Việt (`ensure_ascii=False`).

    Nơi dùng: Gọi trong `QaQuestionRepository.add()` và `update()` khi lưu `gold_entities` và `gold_graph_path`.
    """
    return json.dumps(value, ensure_ascii=False)
