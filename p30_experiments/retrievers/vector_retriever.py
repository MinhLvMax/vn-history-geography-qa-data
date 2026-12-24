"""Adapter truy xuất Dense Vector (`VectorRetriever`) đọc trực tiếp từ bảng `chunk` (`id`, `text`, `embed`, `metadata`)."""

from __future__ import annotations

from pathlib import Path
import sys
import time
from typing import Any, Callable

import numpy as np
from sentence_transformers import SentenceTransformer

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH
from p10_annotation.database import SqliteDatabase
from p10_annotation.repositories import ChunkRecord, ChunkRepository
from p30_experiments.ports import RetrievalError, RetrievalResult, RetrievedEvidence, RetrieverPort


class VectorRetriever(RetrieverPort):
    """Bộ truy xuất vector đặc (Cosine Similarity) trên bảng `chunk` thống nhất cho mọi nguồn (sách + NQ 202/2025)."""

    def __init__(
        self,
        source_db_path: Path = DB_PATH,
        model_name: str = "bkai-foundation-models/vietnamese-bi-encoder",
        query_embedder: Callable[[str], np.ndarray] | None = None,
        deduplicate_by_source: bool = True,
        retriever_name: str = "vector_rag",
    ) -> None:
        """Nạp toàn bộ ma trận vector `float32` đã nhúng từ bảng `chunk` vào RAM để tìm kiếm nhanh bằng Cosine.

        Mục đích: Thay thế bảng `page_embedding` cũ (bị cắt cụt ở 256 token) bằng các chunk có overlap ≤ 200 token.
        Nơi dùng: Baseline `vector_rag` và làm nhánh Dense trong `HybridTextRetriever`.
        """
        self._source_db_path = Path(source_db_path)
        self._model_name = model_name
        self._query_embedder = query_embedder
        self._deduplicate_by_source = deduplicate_by_source
        self._st_model: SentenceTransformer | None = None
        self._name = retriever_name

        self._chunks: list[ChunkRecord] = []
        self._matrix: np.ndarray = np.empty((0, 0), dtype=np.float32)
        self._query_cache: dict[str, np.ndarray] = {}
        self._load_chunk_embeddings()

    @property
    def name(self) -> str:
        """Tên định danh chế độ truy xuất Dense Vector."""
        return self._name

    def _get_st_model(self) -> SentenceTransformer:
        """Khởi tạo (một lần) và trả về mô hình `SentenceTransformer` để mã hóa câu hỏi truy vấn.

        Nơi dùng: Gọi nội bộ trong `_encode_query()`.
        """
        if self._st_model is None:
            self._st_model = SentenceTransformer(self._model_name)
        return self._st_model

    def _load_chunk_embeddings(self) -> None:
        """Đọc toàn bộ bản ghi đã có `embed` từ bảng `chunk` qua `ChunkRepository` và chuẩn hóa L2 ma trận vector.

        Nơi dùng: Gọi một lần trong `__init__()`.
        """
        repo = ChunkRepository(db=SqliteDatabase(self._source_db_path))
        all_chunks = repo.list_all(include_embed=True)

        vecs: list[np.ndarray] = []
        expected_dim: int | None = None
        for ch in all_chunks:
            if ch.embed is None:
                continue
            meta_model = ch.metadata.get("model_name")
            if meta_model and meta_model != self._model_name:
                continue
            arr = np.frombuffer(ch.embed, dtype=np.float32)
            if arr.size == 0:
                continue
            if expected_dim is None:
                expected_dim = int(arr.shape[0])
            elif int(arr.shape[0]) != expected_dim:
                continue
            self._chunks.append(ch)
            vecs.append(arr)

        if vecs:
            mat = np.vstack(vecs).astype(np.float32)
            norms = np.linalg.norm(mat, axis=1, keepdims=True)
            norms = np.where(norms == 0.0, 1.0, norms)
            self._matrix = mat / norms

    def _encode_query(self, query: str) -> np.ndarray:
        """Chuyển câu hỏi `query` sang vector 768 chiều đã chuẩn hóa L2 (có cache theo chuỗi `query`).

        Nơi dùng: Gọi nội bộ trong `retrieve()`.
        """
        cached = self._query_cache.get(query)
        if cached is not None:
            return cached
        if self._query_embedder is not None:
            vec = np.asarray(self._query_embedder(query), dtype=np.float32).reshape(-1)
        else:
            model = self._get_st_model()
            vec = np.asarray(
                model.encode(query, normalize_embeddings=True, show_progress_bar=False),
                dtype=np.float32,
            ).reshape(-1)

        norm = float(np.linalg.norm(vec))
        out = vec / norm if norm > 0.0 else vec
        self._query_cache[query] = out
        return out

    @staticmethod
    def _chunk_to_evidence(chunk: ChunkRecord, score: float) -> RetrievedEvidence:
        """Chuyển một `ChunkRecord` khớp truy vấn thành `RetrievedEvidence` giữ đủ thông tin truy vết trang/nguồn.

        Nơi dùng: Gọi nội bộ trong `retrieve()`.
        """
        meta = dict(chunk.metadata)
        source_kind = str(meta.get("source_kind") or "book")
        primary_page_id = meta.get("primary_page_id")
        page_ids = meta.get("page_ids") or []
        if not primary_page_id and page_ids:
            primary_page_id = page_ids[0]

        if source_kind == "book":
            ev_id = str(primary_page_id or chunk.id)
            page_id = str(primary_page_id) if primary_page_id else None
            ext_src = None
        else:
            ev_id = str(meta.get("source_id") or chunk.id)
            page_id = None
            ext_src = str(meta.get("external_source") or "") or None

        meta["chunk_id"] = chunk.id
        return RetrievedEvidence(
            evidence_id=ev_id,
            source_kind=source_kind,
            text=chunk.text,
            score=round(score, 4),
            page_id=page_id,
            external_source=ext_src,
            from_year=meta.get("from_year"),
            to_year=meta.get("to_year"),
            score_breakdown={"s_sem": round(score, 4)},
            metadata=meta,
        )

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        from_year: int | None = None,
        to_year: int | None = None,
    ) -> RetrievalResult:
        """Tính Cosine Similarity trên toàn bộ bảng `chunk`, gom theo đơn vị trang/nguồn và trả về `top_k` cao nhất.

        Nơi dùng: Chạy baseline `vector_rag` và tái sử dụng làm nhánh Dense trong `HybridTextRetriever`.
        """
        t0 = time.perf_counter()
        if self._matrix.size == 0:
            raise RetrievalError(
                f"Bảng `chunk` chưa có vector nào cho mô hình `{self._model_name}`. "
                "Hãy chạy `python p15_chunking/entrypoint/build_chunks.py --embed-only` trước."
            )

        q_vec = self._encode_query(query)
        sims = self._matrix @ q_vec
        pool_k = min(len(self._chunks), max(top_k * 6, 60))
        top_indices = np.argpartition(-sims, pool_k - 1)[:pool_k]
        top_indices = top_indices[np.argsort(-sims[top_indices])]

        evidences: list[RetrievedEvidence] = []
        seen_ids: set[str] = set()
        for idx in top_indices:
            ch = self._chunks[int(idx)]
            sc = float(sims[int(idx)])
            ev = self._chunk_to_evidence(ch, sc)
            if self._deduplicate_by_source:
                if ev.evidence_id in seen_ids:
                    continue
                seen_ids.add(ev.evidence_id)
            evidences.append(ev)
            if len(evidences) >= top_k:
                break

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return RetrievalResult(
            retriever_name=self.name,
            query=query,
            evidences=evidences,
            latency_ms=elapsed_ms,
        )


def main() -> None:
    """Chạy kiểm thử nóng `VectorRetriever` (đọc bảng `chunk`) trực tiếp trong terminal.

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `vector_retriever.py` để test nhanh truy xuất vector theo chunk.
    """
    print("Đang nạp ma trận vector từ bảng `chunk`...")
    retriever = VectorRetriever()
    dim = retriever._matrix.shape[1] if retriever._matrix.ndim == 2 else 0
    print(f"Sẵn sàng ({len(retriever._chunks):,} chunk đã nhúng, dim={dim}). Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[Vector-Chunk] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        try:
            res = retriever.retrieve(query, top_k=5)
        except RetrievalError as exc:
            print(f"Lỗi: {exc}")
            break
        print(f"Thời gian: {res.latency_ms} ms")
        for idx, ev in enumerate(res.evidences, start=1):
            snippet = " ".join(ev.text.split())[:180]
            cid = ev.metadata.get("chunk_id", "")
            print(f"  {idx}. [{ev.evidence_id}] ({cid}) score={ev.score} | {snippet}...")


if __name__ == "__main__":
    main()
