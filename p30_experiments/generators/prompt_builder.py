"""Tiện ích xây dựng prompt cho 3 chế độ sinh câu trả lời (`LLM_ONLY`, `STANDARD`, `GROUNDED`) và trích ID trích dẫn."""

from __future__ import annotations

import re

from p30_experiments.ports import GenerationMode, RetrievalResult

_CITATION_RE = re.compile(r"\[([^\[\]\n]{2,200})\]")
_INVISIBLE_SPACE_RE = re.compile(r"[\u200b\u200c\u200d\ufeff\u202f\u00a0]")


def format_context_block(
    retrieval: RetrievalResult | None,
    max_chars_per_doc: int = 4000,
) -> str:
    """Định dạng các đường đồ thị (`graph_paths`) và bằng chứng truy xuất thành khối ngữ cảnh có gắn `[evidence_id]`.

    Nơi dùng: Gọi trong `build_generation_messages()` cho chế độ `STANDARD` và `GROUNDED`.
    """
    if retrieval is None:
        return "(Không có ngữ cảnh truy xuất)"

    parts: list[str] = []
    if retrieval.graph_paths:
        parts.append("### ĐƯỜNG SUY LUẬN ĐỒ THỊ (ViGeoTimeKG):")
        for path in retrieval.graph_paths[:10]:
            parts.append(f"- {path}")
        parts.append("")

    if retrieval.evidences:
        parts.append("### BẰNG CHỨNG VĂN BẢN TRUY XUẤT:")
        for ev in retrieval.evidences:
            time_tag = (
                f" | niên đại: {ev.from_year}→{ev.to_year}"
                if ev.from_year is not None or ev.to_year is not None
                else ""
            )
            snippet = ev.text.strip()
            if len(snippet) > max_chars_per_doc:
                snippet = snippet[:max_chars_per_doc] + "..."
            parts.append(f"[{ev.evidence_id}] (nguồn: {ev.source_kind}{time_tag})\n{snippet}\n")
    else:
        parts.append("(Không truy xuất được bằng chứng nào)")

    return "\n".join(parts).strip()


def build_generation_messages(
    query: str,
    retrieval: RetrievalResult | None,
    mode: GenerationMode,
) -> list[dict[str, str]]:
    """Tạo danh sách messages (`system`, `user`) đúng yêu cầu từng chế độ trong `main.tex` (Mục 4.4).

    Mục đích: Giữ prompt thống nhất tuyệt đối giữa Groq, Ollama và Agy CLI để so sánh công bằng các chế độ.
    Nơi dùng: Gọi trong `GroqGeneratorAdapter`, `OllamaGeneratorAdapter`, `AgyCliGeneratorAdapter`.
    """
    if mode == GenerationMode.LLM_ONLY:
        system = (
            "Bạn là chuyên gia Lịch sử và Địa lý hành chính Việt Nam. "
            "Hãy trả lời câu hỏi ngắn gọn, chính xác bằng tiếng Việt."
        )
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Câu hỏi: {query}"},
        ]

    context = format_context_block(retrieval)
    if mode == GenerationMode.STANDARD:
        system = (
            "Bạn là trợ lý trả lời câu hỏi Lịch sử và Địa lý hành chính Việt Nam. "
            "Hãy tham khảo ngữ cảnh được cung cấp để trả lời ngắn gọn, rõ ràng bằng tiếng Việt."
        )
        user = f"{context}\n\nCâu hỏi: {query}\nTrả lời:"
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

    # Mode GROUNDED: tuân thủ đúng 4 yêu cầu (a)-(d) trong Mục 4.4 của main.tex
    system = (
        "Bạn là hệ thống trả lời câu hỏi Lịch sử – Địa lý Việt Nam có ràng buộc bằng chứng (ViGeoTimeKG-RAG).\n"
        "QUY TẮC BẮT BUỘC:\n"
        "(a) Chỉ khi câu hỏi liên quan đến đơn vị hành chính hiện nay hoặc đợt sắp xếp năm 2025, hãy phân biệt rạch ròi trạng thái địa danh lịch sử (trước 2025) và đơn vị hành chính hiện hành (sau 01/07/2025); KHÔNG tự viết thêm ghi chú về mốc 2025 cho các câu chỉ hỏi sự kiện hoặc địa danh lịch sử cổ.\n"
        "(b) Chỉ khẳng định những thông tin có mặt trong đường đồ thị hoặc bằng chứng văn bản được cung cấp; nếu ngữ cảnh hoàn toàn không có thông tin cần thiết mới nêu rõ là không đủ bằng chứng.\n"
        "(c) Tuyệt đối không tự bịa thêm sự kiện, năm hoặc đơn vị hành chính không có trong ngữ cảnh.\n"
        "(d) Trả lời ngắn gọn, súc tích bằng tiếng Việt (tập trung trả lời trực tiếp câu hỏi trong 1–3 câu) và trích dẫn mã bằng chứng dạng `[evidence_id]` ngay sau các ý chính."
    )
    user = f"{context}\n\nCâu hỏi: {query}\nHãy trả lời ngắn gọn, chính xác và kèm trích dẫn `[evidence_id]`:"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def extract_cited_evidence_ids(
    answer_text: str,
    retrieval: RetrievalResult | None,
) -> list[str]:
    """Trích xuất danh sách `evidence_id` hợp lệ xuất hiện trong câu trả lời dạng `[evidence_id]`.

    Nơi dùng: Gọi ở cuối `generate()` của các adapter Generator để phục vụ tính *Citation Precision / Recall*.
    """
    valid_ids = {ev.evidence_id for ev in retrieval.evidences} if retrieval else set()
    found: list[str] = []
    cleaned_text = _INVISIBLE_SPACE_RE.sub("", answer_text or "")
    for m in _CITATION_RE.finditer(cleaned_text):
        for part in re.split(r"[,;\s]+", m.group(1)):
            cid = part.strip("[]().,;:`'\" ")
            if cid in valid_ids and cid not in found:
                found.append(cid)
    return found
