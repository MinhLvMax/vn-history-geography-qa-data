"""Gói `p15_chunking`: hợp nhất sách, chia đoạn có overlap và nhúng vector thống nhất vào bảng `chunk`."""

from p15_chunking.book_chunker import BookChunker
from p15_chunking.chunk_embedder import ChunkEmbedder
from p15_chunking.legal_2025_chunker import Legal2025Chunker
from p15_chunking.text_splitter import TextSpan, TokenOverlapSplitter

__all__ = [
    "BookChunker",
    "ChunkEmbedder",
    "Legal2025Chunker",
    "TextSpan",
    "TokenOverlapSplitter",
]
