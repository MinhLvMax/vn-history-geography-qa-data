"""Entrypoint hợp nhất 15 tập sách + nguồn NQ 202/2025, chia đoạn có overlap và nhúng vector vào bảng `chunk`.

Bấm nút Run ▶ trực tiếp trong PyCharm hoặc chạy CLI:
  - Tạo chunk + nhúng toàn bộ: `python p15_chunking/entrypoint/build_chunks.py`
  - Chỉ tạo chunk (chưa nhúng): `python p15_chunking/entrypoint/build_chunks.py --chunk-only`
  - Nhúng tiếp các chunk chưa có vector: `python p15_chunking/entrypoint/build_chunks.py --embed-only`
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import time

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, VIGEOTIMEKG_DB_PATH
from p10_annotation.database import SqliteDatabase
from p10_annotation.repositories import ChunkRepository
from p15_chunking.book_chunker import BookChunker
from p15_chunking.chunk_embedder import ChunkEmbedder
from p15_chunking.legal_2025_chunker import Legal2025Chunker
from p15_chunking.text_splitter import TokenOverlapSplitter


def main() -> None:
    """Thực thi pipeline tạo bảng `chunk`, chia đoạn sách + luật 2025 có overlap và nhúng vector hàng loạt.

    Nơi dùng: Chạy trực tiếp trong PyCharm hoặc terminal để xây dựng kho vector thống nhất cho mọi nguồn.
    """
    parser = argparse.ArgumentParser(description="Build overlapping chunks & embeddings into SQLite `chunk` table")
    parser.add_argument(
        "--model",
        type=str,
        default="bkai-foundation-models/vietnamese-bi-encoder",
        help="Tên mô hình SentenceTransformer dùng cho cả đếm token lẫn nhúng vector.",
    )
    parser.add_argument("--max-tokens", type=int, default=200, help="Số token tối đa mỗi chunk (mặc định 200 < 256).")
    parser.add_argument("--overlap-tokens", type=int, default=35, help="Số token chồng lấn giữa 2 chunk liên tiếp.")
    parser.add_argument("--batch-size", type=int, default=64, help="Kích thước lô khi nhúng vector.")
    parser.add_argument("--chunk-only", action="store_true", help="Chỉ chia đoạn và lưu bảng `chunk`, chưa chạy nhúng.")
    parser.add_argument("--embed-only", action="store_true", help="Bỏ qua bước chia đoạn, chỉ nhúng các chunk chưa có vector.")
    parser.add_argument("--rebuild", action="store_true", help="Xóa toàn bộ bảng `chunk` cũ và dựng lại từ đầu.")
    parser.add_argument("--force-reembed", action="store_true", help="Nhúng lại toàn bộ chunk kể cả đã có vector.")
    args = parser.parse_args()

    t0 = time.perf_counter()
    repo = ChunkRepository(db=SqliteDatabase(DB_PATH))
    repo.ensure_table()

    embedder = ChunkEmbedder(
        repository=repo,
        model_name=args.model,
        batch_size=args.batch_size,
    )

    if not args.embed_only:
        if args.rebuild:
            deleted = repo.clear_all()
            print(f"[Chunk] Đã xóa {deleted:,} bản ghi cũ trong bảng `chunk`.")

        print(f"[Chunk] Đang nạp tokenizer của `{args.model}` (max_tokens={args.max_tokens}, overlap={args.overlap_tokens})...")
        model = embedder.get_model()
        splitter = TokenOverlapSplitter.from_hf_tokenizer(
            tokenizer=model.tokenizer,
            max_tokens=args.max_tokens,
            overlap_tokens=args.overlap_tokens,
        )

        print("[Chunk] Bước 1/2: Hợp nhất 15 tập sách và chia đoạn có overlap...")
        book_chunks = BookChunker(db_path=DB_PATH, splitter=splitter).build_chunks()
        n_book = repo.upsert_many(book_chunks)
        max_book_tok = max((c.metadata.get("token_count", 0) for c in book_chunks), default=0)
        avg_book_tok = (
            sum(c.metadata.get("token_count", 0) for c in book_chunks) / len(book_chunks)
            if book_chunks
            else 0.0
        )
        cross_page = sum(1 for c in book_chunks if len(c.metadata.get("page_ids") or []) > 1)
        print(
            f"  -> Đã lưu {n_book:,} chunk sách | token TB={avg_book_tok:.1f}, max={max_book_tok} "
            f"| vắt ngang trang: {cross_page:,} chunk."
        )

        print("[Chunk] Bước 2/2: Tạo chunk cho nguồn Nghị quyết 202/2025 từ `vigeotimekg.db`...")
        legal_chunks = Legal2025Chunker(kg_db_path=VIGEOTIMEKG_DB_PATH, splitter=splitter).build_chunks()
        n_legal = repo.upsert_many(legal_chunks)
        print(f"  -> Đã lưu {n_legal:,} chunk nguồn `legal_2025`.")

    if not args.chunk_only:
        embedder.embed_pending(force_reembed=args.force_reembed)

    total_chunks = repo.count()
    embedded_chunks = repo.count_embedded()
    elapsed = time.perf_counter() - t0
    print(
        f"\n[Hoàn tất] Bảng `chunk` tại `{DB_PATH}`: "
        f"{total_chunks:,} chunk ({embedded_chunks:,} đã nhúng) · Tổng thời gian {elapsed:.1f}s."
    )


if __name__ == "__main__":
    main()
