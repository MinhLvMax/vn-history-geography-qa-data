"""Bộ nhúng vector hàng loạt (`ChunkEmbedder`) theo batch, tự động lưu checkpoint vào bảng `chunk`."""

from __future__ import annotations

from pathlib import Path
import sys
import time
from typing import Any

import numpy as np
from sentence_transformers import SentenceTransformer

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from p10_annotation.repositories import ChunkRecord, ChunkRepository


class ChunkEmbedder:
    """Mã hóa văn bản trong bảng `chunk` sang vector `float32` chuẩn hóa L2 và cập nhật dần vào SQLite."""

    def __init__(
        self,
        repository: ChunkRepository,
        model_name: str = "bkai-foundation-models/vietnamese-bi-encoder",
        batch_size: int = 64,
    ) -> None:
        """Khởi tạo kho `ChunkRepository`, tên mô hình `SentenceTransformer` và kích thước batch.

        Nơi dùng: Khởi tạo trong `p15_chunking/entrypoint/build_chunks.py`.
        """
        self.repository = repository
        self.model_name = model_name
        self.batch_size = max(1, batch_size)
        self._model: SentenceTransformer | None = None

    def get_model(self) -> SentenceTransformer:
        """Nạp (một lần) và trả về mô hình `SentenceTransformer` để tái sử dụng cho cả tokenizer lẫn encode.

        Nơi dùng: Gọi bởi `build_chunks.py` (lấy `model.tokenizer`) và `embed_pending()`.
        """
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_pending(self, force_reembed: bool = False) -> int:
        """Mã hóa toàn bộ chunk chưa có vector (hoặc khác model) theo từng batch và lưu ngay vào SQLite.

        Mục đích: Cho phép dừng giữa chừng và chạy lại tự động tiếp tục (resume) mà không mất công nhúng lại.
        Nơi dùng: Gọi ở bước 2 của `p15_chunking/entrypoint/build_chunks.py`.
        """
        if force_reembed:
            pending: list[ChunkRecord] = self.repository.list_all(include_embed=False)
        else:
            pending = self.repository.list_unembedded(model_name=self.model_name)

        total = len(pending)
        if total == 0:
            print(f"[Embed] Toàn bộ chunk đã có vector của `{self.model_name}`.")
            return 0

        model = self.get_model()
        t0 = time.perf_counter()
        done = 0
        print(f"[Embed] Bắt đầu nhúng {total:,} chunk bằng `{self.model_name}` (batch_size={self.batch_size})...")

        for start in range(0, total, self.batch_size):
            batch = pending[start : start + self.batch_size]
            texts = [c.text for c in batch]
            vecs = np.asarray(
                model.encode(
                    texts,
                    batch_size=self.batch_size,
                    normalize_embeddings=True,
                    show_progress_bar=False,
                ),
                dtype=np.float32,
            )
            if vecs.ndim == 1:
                vecs = vecs.reshape(1, -1)

            dim = int(vecs.shape[1])
            updates: list[tuple[str, bytes, dict[str, Any]]] = []
            for chunk, vec in zip(batch, vecs):
                norm = float(np.linalg.norm(vec))
                vec_norm = (vec / norm) if norm > 0.0 else vec
                meta = dict(chunk.metadata)
                meta["model_name"] = self.model_name
                meta["dimension"] = dim
                updates.append((chunk.id, vec_norm.astype(np.float32).tobytes(), meta))

            self.repository.update_embeddings(updates)
            done += len(batch)

            if done == total or (start // self.batch_size + 1) % 10 == 0:
                elapsed = time.perf_counter() - t0
                rate = done / elapsed if elapsed > 0 else 0.0
                eta = (total - done) / rate if rate > 0 else 0.0
                print(
                    f"  -> {done:,}/{total:,} ({done * 100.0 / total:5.1f}%) "
                    f"| {rate:5.1f} chunk/s | đã chạy {elapsed:5.1f}s | còn ~{eta:5.1f}s"
                )

        return done
