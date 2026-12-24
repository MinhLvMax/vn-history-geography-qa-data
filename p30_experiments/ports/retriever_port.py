"""Port (giao diện trừu tượng) cho tầng Truy xuất (`RetrieverPort`) trong thực nghiệm RAG / ViGeoTimeKG-RAG."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


class RetrievalError(Exception):
    """Lỗi gốc phát sinh trong quá trình truy xuất bằng chứng."""


@dataclass
class RetrievedEvidence:
    """Một đơn vị bằng chứng (trang sách, điều khoản pháp lý hoặc dữ kiện đồ thị) được bộ truy xuất trả về."""

    evidence_id: str
    source_kind: str
    text: str
    score: float
    page_id: str | None = None
    external_source: str | None = None
    from_year: int | None = None
    to_year: int | None = None
    score_breakdown: dict[str, float] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievalResult:
    """Kết quả đầy đủ của một lần truy xuất cho câu hỏi `query`, phục vụ cả Generator lẫn đo chỉ số đánh giá."""

    retriever_name: str
    query: str
    evidences: list[RetrievedEvidence] = field(default_factory=list)
    graph_paths: list[str] = field(default_factory=list)
    detected_from_year: int | None = None
    detected_to_year: int | None = None
    linked_place_ids: list[str] = field(default_factory=list)
    latency_ms: float = 0.0


class RetrieverPort(ABC):
    """Giao diện chung cho mọi chiến lược truy xuất (`BM25`, `Vector`, `Hybrid`, `Static KG`, `ViGeoTimeKG`)."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Tên định danh duy nhất của chế độ truy xuất (vd: `'bm25_rag'`, `'vector_rag'`, `'vigeotimekg'`)."""

    @abstractmethod
    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        from_year: int | None = None,
        to_year: int | None = None,
    ) -> RetrievalResult:
        """Truy xuất danh sách `top_k` bằng chứng phù hợp nhất (kèm đường đi đồ thị nếu có) cho câu hỏi `query`.

        Mục đích: Cho phép hoán đổi tự do các chế độ truy xuất trong cùng một pipeline đánh giá benchmark.
        Nơi dùng: Gọi từ các script đánh giá Retrieval (`run_retrieval_eval`) và Full QA (`run_full_benchmark`).
        """
