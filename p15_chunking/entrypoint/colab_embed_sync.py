"""Công cụ xuất danh sách `chunk` gọn nhẹ lên Google Colab (GPU) để nhúng vector và nạp ngược lại vào SQLite.

Cách dùng:
  1. Xuất file nén gọn (~6 MB): `python p15_chunking/entrypoint/colab_embed_sync.py --export`
  2. Chạy notebook `exports/colab/embed_chunks_colab.ipynb` trên Google Colab (Runtime -> T4 GPU).
  3. Tải `chunk_embeddings.npz` về máy rồi nạp vào DB:
     `python p15_chunking/entrypoint/colab_embed_sync.py --import exports/colab/chunk_embeddings.npz`
"""

from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, EXPORTS_DIR
from p10_annotation.database import SqliteDatabase
from p10_annotation.repositories import ChunkRepository

DEFAULT_COLAB_DIR: Path = EXPORTS_DIR / "colab"
DEFAULT_EXPORT_PATH: Path = DEFAULT_COLAB_DIR / "chunks_to_embed.jsonl.gz"
DEFAULT_IMPORT_PATH: Path = DEFAULT_COLAB_DIR / "chunk_embeddings.npz"


def export_chunks_for_colab(
    output_path: Path = DEFAULT_EXPORT_PATH,
    model_name: str = "bkai-foundation-models/vietnamese-bi-encoder",
    export_all: bool = False,
) -> tuple[int, Path]:
    """Xuất các chunk chưa có vector (chỉ gồm `id` và `text`) ra tệp `.jsonl.gz` siêu gọn để tải lên Colab.

    Mục đích: Tránh phải tải cả tệp SQLite hàng trăm MB lên Google Colab.
    Nơi dùng: Chạy với cờ `--export` trong `colab_embed_sync.py`.
    """
    repo = ChunkRepository(db=SqliteDatabase(DB_PATH))
    repo.ensure_table()
    chunks = repo.list_all(include_embed=False) if export_all else repo.list_unembedded(model_name=model_name)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(output_path, "wt", encoding="utf-8", compresslevel=6) as stream:
        for ch in chunks:
            stream.write(json.dumps({"id": ch.id, "text": ch.text}, ensure_ascii=False) + "\n")

    size_mb = output_path.stat().st_size / (1024 * 1024)
    print(f"[Export] Đã xuất {len(chunks):,} chunk ra `{output_path}` ({size_mb:.2f} MB).")
    return len(chunks), output_path


def import_embeddings_from_colab(
    npz_path: Path = DEFAULT_IMPORT_PATH,
    default_model_name: str = "bkai-foundation-models/vietnamese-bi-encoder",
    batch_size: int = 2000,
) -> int:
    """Đọc tệp `chunk_embeddings.npz` tải từ Google Colab về và cập nhật cột `embed` + `metadata` trong bảng `chunk`.

    Nơi dùng: Chạy với cờ `--import <đường_dẫn_npz>` trong `colab_embed_sync.py`.
    """
    if not npz_path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp vector từ Colab: {npz_path}")

    t0 = time.perf_counter()
    data = np.load(npz_path, allow_pickle=False)
    ids = [str(x) for x in data["ids"].tolist()]
    embeddings = np.asarray(data["embeddings"], dtype=np.float32)
    model_name = str(data["model_name"].item()) if "model_name" in data else default_model_name

    if embeddings.ndim != 2 or len(ids) != embeddings.shape[0]:
        raise ValueError(
            f"Kích thước dữ liệu không khớp: {len(ids)} ids vs ma trận shape={embeddings.shape}."
        )

    dim = int(embeddings.shape[1])
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    norms = np.where(norms == 0.0, 1.0, norms)
    embeddings = (embeddings / norms).astype(np.float32)

    repo = ChunkRepository(db=SqliteDatabase(DB_PATH))
    existing_meta: dict[str, dict[str, Any]] = {
        ch.id: dict(ch.metadata) for ch in repo.list_all(include_embed=False)
    }

    updated = 0
    for start in range(0, len(ids), batch_size):
        batch_items: list[tuple[str, bytes, dict[str, Any]]] = []
        end = min(start + batch_size, len(ids))
        for idx in range(start, end):
            cid = ids[idx]
            if cid not in existing_meta:
                continue
            meta = existing_meta[cid]
            meta["model_name"] = model_name
            meta["dimension"] = dim
            batch_items.append((cid, embeddings[idx].tobytes(), meta))
        updated += repo.update_embeddings(batch_items)

    elapsed = time.perf_counter() - t0
    print(
        f"[Import] Đã nạp {updated:,} vector (`{model_name}`, dim={dim}) vào bảng `chunk` "
        f"trong {elapsed:.1f}s (Tổng đã nhúng: {repo.count_embedded():,}/{repo.count():,})."
    )
    return updated


def main() -> None:
    """Điều phối lệnh `--export` (xuất chunk lên Colab) và `--import` (nạp vector `.npz` từ Colab về SQLite).

    Nơi dùng: Chạy trực tiếp trong PyCharm hoặc terminal.
    """
    parser = argparse.ArgumentParser(description="Export/Import chunk embeddings between SQLite and Google Colab")
    parser.add_argument("--export", action="store_true", help="Xuất danh sách chunk cần nhúng ra tệp .jsonl.gz.")
    parser.add_argument(
        "--import",
        dest="import_path",
        type=str,
        default="",
        help="Đường dẫn tệp chunk_embeddings.npz tải từ Google Colab về để nạp vào bảng `chunk`.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="bkai-foundation-models/vietnamese-bi-encoder",
        help="Tên mô hình nhúng mục tiêu.",
    )
    parser.add_argument("--all", dest="export_all", action="store_true", help="Xuất toàn bộ chunk kể cả đã có vector.")
    args = parser.parse_args()

    if args.export:
        export_chunks_for_colab(output_path=DEFAULT_EXPORT_PATH, model_name=args.model, export_all=args.export_all)
    if args.import_path:
        import_embeddings_from_colab(npz_path=Path(args.import_path), default_model_name=args.model)
    if not args.export and not args.import_path:
        if DEFAULT_IMPORT_PATH.exists():
            import_embeddings_from_colab(npz_path=DEFAULT_IMPORT_PATH, default_model_name=args.model)
        else:
            export_chunks_for_colab(output_path=DEFAULT_EXPORT_PATH, model_name=args.model, export_all=args.export_all)


if __name__ == "__main__":
    main()
