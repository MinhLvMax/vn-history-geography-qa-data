"""Cấu hình dùng chung: tự nạp `.env`, quản lý đường dẫn thư mục, CSDL SQLite, biến môi trường và hằng số benchmark."""

from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Thư mục gốc & nạp tệp .env
# ---------------------------------------------------------------------------
REPO_ROOT: Path = Path(__file__).resolve().parent
ENV_PATH: Path = REPO_ROOT / ".env"


def _load_env_file(env_path: Path) -> None:
    """Nạp các cặp `KEY=VALUE` từ tệp `.env` vào `os.environ` (không ghi đè biến đã có sẵn).

    Mục đích: Ưu tiên dùng `python-dotenv` nếu đã cài; nếu chưa cài thì tự đọc `.env` bằng Python thuần.
    Nơi dùng: Tự động gọi 1 lần khi import `config.py`.
    """
    if not env_path.exists():
        return
    if load_dotenv is not None:
        load_dotenv(dotenv_path=env_path, override=False)
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[7:].strip()
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if key:
            os.environ.setdefault(key, value)


def _get_env(key: str, default: str | None = None) -> str | None:
    """Đọc biến môi trường theo `key`, chuẩn hóa chuỗi rỗng thành `default`.

    Nơi dùng: Gọi nội bộ trong `config.py` để khai báo các biến cấu hình dùng chung.
    """
    raw = os.environ.get(key)
    if raw is None:
        return default
    cleaned = raw.strip()
    return cleaned if cleaned else default


_load_env_file(ENV_PATH)

# ---------------------------------------------------------------------------
# Biến môi trường API & Hạ tầng (đọc từ .env / os.environ)
# ---------------------------------------------------------------------------
GROQ_API_KEY: str | None = _get_env("GROQ_API_KEY")
OPENAI_API_KEY: str | None = _get_env("OPENAI_API_KEY")
OPENROUTER_API_KEY: str | None = _get_env("OPENROUTER_API_KEY")
GOOGLE_API_KEY: str | None = _get_env("GOOGLE_API_KEY")

OLLAMA_API_KEY: str | None = _get_env("OLLAMA_API_KEY")
OLLAMA_HOST: str | None = _get_env("OLLAMA_HOST", "http://localhost:11434")

NEO4J_URI: str | None = _get_env("NEO4J_URI")
NEO4J_USER: str | None = _get_env("NEO4J_USER")
NEO4J_PASSWORD: str | None = _get_env("NEO4J_PASSWORD")

# ---------------------------------------------------------------------------
# Các thư mục con của repo
# ---------------------------------------------------------------------------
DATA_DIR: Path = REPO_ROOT / "p00_data"
DUNG_DATA_DIR: Path = DATA_DIR / "dung_data" / "data" / "data"
ANNOTATION_DIR: Path = REPO_ROOT / "p10_annotation"
CHUNKING_DIR: Path = REPO_ROOT / "p15_chunking"
VIGEOTIMEKG_DIR: Path = REPO_ROOT / "p20_vigeotimekg"
EXPERIMENTS_DIR: Path = REPO_ROOT / "p30_experiments"
PAPERS_DIR: Path = REPO_ROOT / "p40_Papers"
SQL_DIR: Path = REPO_ROOT / "sql"
SCRIPTS_DIR: Path = REPO_ROOT / "scripts"
EXPORTS_DIR: Path = REPO_ROOT / "exports"
REPORTS_DIR: Path = EXPORTS_DIR / "reports"

# ---------------------------------------------------------------------------
# Đường dẫn CSDL SQLite (có thể ghi đè qua biến môi trường VNHIS_DB_PATH)
# ---------------------------------------------------------------------------
DB_FILENAME: str = "vn_history_geography.db"
DB_PATH: Path = Path(_get_env("VNHIS_DB_PATH") or str(DATA_DIR / DB_FILENAME))
VIGEOTIMEKG_DB_FILENAME: str = "vigeotimekg.db"
VIGEOTIMEKG_DB_PATH: Path = Path(
    _get_env("VIGEOTIMEKG_DB_PATH") or str(DATA_DIR / VIGEOTIMEKG_DB_FILENAME)
)

# ---------------------------------------------------------------------------
# Đường dẫn các tệp JSON / JSONL xuất mặc định
# ---------------------------------------------------------------------------
EXPORT_ALL_JSON: Path = EXPORTS_DIR / "vi_hist_geo_qa_500.json"
EXPORT_ALL_JSONL: Path = EXPORTS_DIR / "vi_hist_geo_qa_500.jsonl"
EXPORT_DEV_JSONL: Path = EXPORTS_DIR / "vi_hist_geo_qa_dev.jsonl"
EXPORT_TEST_JSONL: Path = EXPORTS_DIR / "vi_hist_geo_qa_test.jsonl"
EXPORT_SUMMARY_JSON: Path = EXPORTS_DIR / "benchmark_summary.json"

# ---------------------------------------------------------------------------
# Hằng số cấu hình bộ Benchmark 500 QA
# ---------------------------------------------------------------------------
BENCHMARK_QUOTAS: dict[str, int] = {
    "historical_place_fact": 70,
    "name_evolution": 70,
    "administrative_evolution": 80,
    "historical_to_current_mapping": 80,
    "event_place_reasoning": 70,
    "multi_hop_temporal_qa": 90,
    "reorganization_2025": 40,
}

QA_CATEGORIES: tuple[str, ...] = tuple(BENCHMARK_QUOTAS.keys())
BENCHMARK_SPLITS: tuple[str, ...] = ("dev", "test")
DEV_SPLIT_RATIO: float = 0.2

ANNOTATOR_TYPES: tuple[str, ...] = ("human", "llm")
ANNOTATION_ROLES: tuple[str, ...] = ("annotator", "adjudicator", "llm_judge")
ANNOTATION_STATUSES: tuple[str, ...] = (
    "verified",
    "rejected",
    "needs_revision",
    "adjudication_required",
)

# ---------------------------------------------------------------------------
# Danh mục mô hình LLM cho tính năng gán nhãn bằng Agent ({model_id: tên hiển thị})
# (Đồng bộ trực tiếp từ lệnh `agy models` trên máy)
# ---------------------------------------------------------------------------
AGY_MODELS: dict[str, str] = {
    "gemini-4-neon-medium": "Gemini Neon (Medium)",
    "gemini-4-neon-high": "Gemini Neon (High)",
    "gemini-4-neon-xhigh": "Gemini Neon (XHigh)",
    "gemini-4-neon-low": "Gemini Neon (Low)",
    "gemini-4-carbon-medium": "Gemini Carbon (Medium)",
    "gemini-4-carbon-high": "Gemini Carbon (High)",
    "gemini-4-carbon-low": "Gemini Carbon (Low)",
    "gemini-helium-medium": "Gemini Helium (Medium)",
    "gemini-helium-high": "Gemini Helium (High)",
    "gemini-helium-xhigh": "Gemini Helium (XHigh)",
    "gemini-helium-low": "Gemini Helium (Low)",
    "gemini-4-hydrogen-medium": "Gemini Hydrogen (Medium)",
    "gemini-4-hydrogen-high": "Gemini Hydrogen (High)",
    "gemini-4-hydrogen-xhigh": "Gemini Hydrogen (XHigh)",
    "gemini-4-hydrogen-low": "Gemini Hydrogen (Low)",
    "gemini-pro-orchestrator-neon": "Orchestrator (Neon)",
    "gemini-pro-orchestrator": "Orchestrator (Carbon)",
    "claude-sonnet-5-5-medium": "Claude Sonnet 5.5 (Medium)",
    "claude-sonnet-5-5-high": "Claude Sonnet 5.5 (High)",
    "claude-sonnet-5-5-low": "Claude Sonnet 5.5 (Low)",
    "claude-opus-5-5-medium": "Claude Opus 5.5 (Medium)",
    "claude-opus-5-5-high": "Claude Opus 5.5 (High)",
    "claude-opus-5-5-low": "Claude Opus 5.5 (Low)",
}

GROQ_MODELS: dict[str, str] = {
    "llama-3.3-70b-versatile": "Llama 3.3 70B Versatile",
    "qwen/qwen3-32b": "Qwen 3 32B",
    "openai/gpt-oss-120b": "GPT-OSS 120B",
    "meta-llama/llama-4-scout-17b-16e-instruct": "Llama 4 Scout 17B",
}

AGY_EFFORT_LEVELS: tuple[str, ...] = ("none", "low", "medium", "high", "xhigh", "max")
