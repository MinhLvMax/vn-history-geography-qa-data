"""Bộ chia đoạn văn bản theo số token thực tế có chồng lấn (overlap) và giữ nguyên ranh giới câu."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Any, Callable

_UNIT_RE = re.compile(r"[^\n.!?]+(?:[.!?]+|\n+|$)")
_WORD_RE = re.compile(r"\S+")


@dataclass(frozen=True)
class TextSpan:
    """Một đoạn văn bản con kèm vị trí ký tự `[start_char, end_char)` trong văn bản gốc và số token."""

    start_char: int
    end_char: int
    text: str
    token_count: int


class TokenOverlapSplitter:
    """Chia văn bản dài thành các chunk vừa khung token của mô hình (mặc định ≤ 210 token, chồng lấn ~35 token)."""

    def __init__(
        self,
        max_tokens: int = 200,
        overlap_tokens: int = 35,
        token_counter: Callable[[str], int] | None = None,
    ) -> None:
        """Khởi tạo giới hạn token mỗi chunk, số token chồng lấn và hàm đếm token.

        Mục đích: Bảo đảm mọi chunk đều nằm gọn trong giới hạn 256 token của PhoBERT (`vietnamese-bi-encoder`, `PhoRanker`).
        Nơi dùng: Khởi tạo trong `BookChunker` và `Legal2025Chunker`.
        """
        if max_tokens <= 20:
            raise ValueError("`max_tokens` phải lớn hơn 20.")
        if overlap_tokens < 0 or overlap_tokens >= max_tokens:
            raise ValueError("`overlap_tokens` phải nằm trong khoảng [0, max_tokens).")
        self.max_tokens = max_tokens
        self.overlap_tokens = overlap_tokens
        self._token_counter = token_counter or self._approx_token_count

    @staticmethod
    def _approx_token_count(text: str) -> int:
        """Ước lượng an toàn số token PhoBERT từ số từ trắng khi không truyền tokenizer ngoài.

        Nơi dùng: Hàm đếm mặc định nếu không dùng `AutoTokenizer`.
        """
        words = _WORD_RE.findall(text)
        return max(1, int(len(words) * 1.35)) if words else 0

    @classmethod
    def from_hf_tokenizer(
        cls,
        tokenizer: Any,
        max_tokens: int = 200,
        overlap_tokens: int = 35,
    ) -> TokenOverlapSplitter:
        """Tạo `TokenOverlapSplitter` dùng đúng tokenizer HuggingFace của mô hình nhúng (đếm chính xác token).

        Nơi dùng: Khởi tạo trong `build_chunks.py` với tokenizer của `bkai-foundation-models/vietnamese-bi-encoder`.
        """

        def _count(text: str) -> int:
            """Đếm số token thực tế (không thêm special tokens) bằng tokenizer của mô hình."""
            if not text.strip():
                return 0
            return len(tokenizer.encode(text, add_special_tokens=False))

        return cls(max_tokens=max_tokens, overlap_tokens=overlap_tokens, token_counter=_count)

    def _extract_atomic_units(self, full_text: str) -> list[tuple[int, int, str, int]]:
        """Tách văn bản thành các câu/đoạn nguyên tử kèm vị trí ký tự; câu nào vượt `max_tokens` sẽ tách tiếp theo từ.

        Nơi dùng: Gọi nội bộ trong `split()`.
        """
        units: list[tuple[int, int, str, int]] = []
        for match in _UNIT_RE.finditer(full_text):
            raw = match.group(0)
            stripped = raw.strip()
            if not stripped:
                continue
            lead_ws = len(raw) - len(raw.lstrip())
            trail_ws = len(raw) - len(raw.rstrip())
            s_idx = match.start() + lead_ws
            e_idx = match.end() - trail_ws
            tok = self._token_counter(stripped)
            if tok <= self.max_tokens:
                units.append((s_idx, e_idx, stripped, tok))
                continue

            # Nếu một câu đơn lẻ quá dài (thường do OCR thiếu dấu chấm), chia nhỏ theo ranh giới từ
            word_matches = list(_WORD_RE.finditer(full_text, s_idx, e_idx))
            cur_start_idx = 0
            while cur_start_idx < len(word_matches):
                lo = cur_start_idx
                hi = len(word_matches)
                best = cur_start_idx + 1
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    seg_s = word_matches[cur_start_idx].start()
                    seg_e = word_matches[mid - 1].end()
                    seg_text = full_text[seg_s:seg_e]
                    if self._token_counter(seg_text) <= self.max_tokens:
                        best = mid
                        lo = mid
                    else:
                        hi = mid - 1
                seg_s = word_matches[cur_start_idx].start()
                seg_e = word_matches[best - 1].end()
                seg_text = full_text[seg_s:seg_e]
                units.append((seg_s, seg_e, seg_text, self._token_counter(seg_text)))
                cur_start_idx = best
        return units

    def split(self, full_text: str) -> list[TextSpan]:
        """Chia `full_text` thành danh sách `TextSpan` có chồng lấn `overlap_tokens` và bảo toàn vị trí ký tự gốc.

        Nơi dùng: Gọi bởi `BookChunker` (trên toàn bộ 1 tập sách đã nối) và `Legal2025Chunker`.
        """
        if not full_text or not full_text.strip():
            return []

        units = self._extract_atomic_units(full_text)
        if not units:
            return []

        spans: list[TextSpan] = []
        n = len(units)
        idx = 0

        while idx < n:
            start_idx = idx
            end_idx = idx
            acc_tokens = 0

            while end_idx < n:
                u_tok = units[end_idx][3]
                if end_idx > start_idx and acc_tokens + u_tok > self.max_tokens:
                    break
                acc_tokens += u_tok
                end_idx += 1

            chunk_start = units[start_idx][0]
            chunk_end = units[end_idx - 1][1]
            chunk_text = full_text[chunk_start:chunk_end].strip()

            # Kiểm tra lại số token thực tế trên chuỗi ghép để chắc chắn không vượt max_tokens
            real_tok = self._token_counter(chunk_text)
            while real_tok > self.max_tokens and end_idx - start_idx > 1:
                end_idx -= 1
                chunk_end = units[end_idx - 1][1]
                chunk_text = full_text[chunk_start:chunk_end].strip()
                real_tok = self._token_counter(chunk_text)

            spans.append(
                TextSpan(
                    start_char=chunk_start,
                    end_char=chunk_end,
                    text=chunk_text,
                    token_count=real_tok,
                )
            )

            if end_idx >= n:
                break

            # Lùi lại một số câu cuối để tạo phần chồng lấn (overlap_tokens) cho chunk tiếp theo
            if self.overlap_tokens > 0:
                back_idx = end_idx
                ov_tok = 0
                while back_idx > start_idx + 1:
                    prev_tok = units[back_idx - 1][3]
                    if ov_tok + prev_tok > self.overlap_tokens and ov_tok > 0:
                        break
                    ov_tok += prev_tok
                    back_idx -= 1
                idx = back_idx
            else:
                idx = end_idx

        return spans
