"""Bộ xếp hạng lại bằng chứng (`CrossEncoderReranker`) sử dụng mô hình Cross-Encoder (`itdainb/PhoRanker`)."""

from __future__ import annotations

import math
from pathlib import Path
import sys
from typing import Any

from sentence_transformers import CrossEncoder

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from p30_experiments.ports import RetrievedEvidence


class CrossEncoderReranker:
    """Xếp hạng lại danh sách `RetrievedEvidence` theo điểm tương tác trực tiếp `(query, text)` của Cross-Encoder."""

    def __init__(
        self,
        model_name: str = "itdainb/PhoRanker",
        max_length: int = 256,
        batch_size: int = 32,
    ) -> None:
        """Khởi tạo cấu hình mô hình Cross-Encoder (mặc định `itdainb/PhoRanker`, `max_length=256`) kèm bộ nhớ đệm điểm.

        Nơi dùng: Truyền dùng chung vào `HybridTextRetriever(reranker=...)` và `ViGeoTimeKgRetriever(reranker=...)`.
        """
        self.model_name = model_name
        self.max_length = max_length
        self.batch_size = max(1, batch_size)
        self._model: CrossEncoder | None = None
        self._score_cache: dict[tuple[str, str], float] = {}

    def _get_model(self) -> CrossEncoder:
        """Lazy-load mô hình `CrossEncoder` một lần duy nhất khi bắt đầu chấm điểm.

        Nơi dùng: Gọi nội bộ trong `score_evidences()`.
        """
        if self._model is None:
            self._model = CrossEncoder(self.model_name, max_length=self.max_length)
        return self._model

    @staticmethod
    def _best_windows(text: str, window_chars: int = 750, stride_chars: int = 500) -> list[str]:
        """Cắt văn bản dài thành các cửa sổ trượt ngắn vừa giới hạn 256 token của `PhoRanker` (chunk ngắn giữ nguyên 1 cửa sổ).

        Mục đích: Bảo đảm cả ứng viên từ BM25 (nguyên trang dài) lẫn ứng viên từ bảng `chunk` đều được chấm trọn vẹn.
        Nơi dùng: Gọi nội bộ trong `score_evidences()`.
        """
        cleaned = text.strip()
        if len(cleaned) <= window_chars:
            return [cleaned]
        windows: list[str] = []
        pos = 0
        while pos < len(cleaned):
            windows.append(cleaned[pos : pos + window_chars])
            if pos + window_chars >= len(cleaned):
                break
            pos += stride_chars
        return windows

    @staticmethod
    def _sigmoid(x: float) -> float:
        """Chuẩn hóa điểm logit của Cross-Encoder về khoảng `[0, 1]` bằng hàm sigmoid.

        Nơi dùng: Dùng khi kết hợp điểm Cross-Encoder với công thức 5 thành phần `[0, 1]` của `ViGeoTimeKgRetriever`.
        """
        if x >= 0:
            return 1.0 / (1.0 + math.exp(-min(x, 40.0)))
        ex = math.exp(max(x, -40.0))
        return ex / (1.0 + ex)

    def score_evidences(
        self,
        query: str,
        evidences: list[RetrievedEvidence],
        normalize: bool = False,
    ) -> dict[str, float]:
        """Chấm điểm (có cache theo `(query, evidence_id)`) cho danh sách `evidences` và trả về dict `{evidence_id: score}`.

        Nơi dùng: Gọi bởi `rerank()` và `ViGeoTimeKgRetriever.retrieve()` để tránh chấm trùng cùng một ứng viên.
        """
        if not evidences:
            return {}

        uncached: list[RetrievedEvidence] = []
        for ev in evidences:
            if (query, ev.evidence_id) not in self._score_cache:
                uncached.append(ev)

        if uncached:
            model = self._get_model()
            pairs: list[tuple[str, str]] = []
            owner_ids: list[str] = []
            for ev in uncached:
                for win in self._best_windows(ev.text):
                    pairs.append((query, win))
                    owner_ids.append(ev.evidence_id)

            raw_scores: Any = model.predict(pairs, batch_size=self.batch_size, show_progress_bar=False)
            best_by_id: dict[str, float] = {}
            for eid, sc in zip(owner_ids, raw_scores):
                val = float(sc)
                prev = best_by_id.get(eid)
                if prev is None or val > prev:
                    best_by_id[eid] = val
            for eid, val in best_by_id.items():
                self._score_cache[(query, eid)] = val

        out: dict[str, float] = {}
        for ev in evidences:
            raw = self._score_cache.get((query, ev.evidence_id), 0.0)
            out[ev.evidence_id] = self._sigmoid(raw) if normalize else raw
        return out

    def rerank(
        self,
        query: str,
        evidences: list[RetrievedEvidence],
        top_k: int = 5,
    ) -> list[RetrievedEvidence]:
        """Chấm điểm từng ứng viên trong `evidences` với `query`, cập nhật `s_rerank` và trả về `top_k` cao nhất.

        Nơi dùng: Gọi ở bước 2 của `HybridTextRetriever.retrieve()`.
        """
        if not evidences:
            return []

        scores_map = self.score_evidences(query=query, evidences=evidences, normalize=False)
        scored: list[tuple[float, RetrievedEvidence]] = []
        for ev in evidences:
            r_sc = round(scores_map.get(ev.evidence_id, 0.0), 6)
            bd = dict(ev.score_breakdown)
            bd["s_pre_rerank"] = ev.score
            bd["s_rerank"] = r_sc
            scored.append(
                (
                    r_sc,
                    RetrievedEvidence(
                        evidence_id=ev.evidence_id,
                        source_kind=ev.source_kind,
                        text=ev.text,
                        score=r_sc,
                        page_id=ev.page_id,
                        external_source=ev.external_source,
                        from_year=ev.from_year,
                        to_year=ev.to_year,
                        score_breakdown=bd,
                        metadata=dict(ev.metadata),
                    ),
                )
            )

        scored.sort(key=lambda item: item[0], reverse=True)
        return [ev for _, ev in scored[:top_k]]
