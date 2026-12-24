"""Hàm dùng chung dựng prompt chấm duyệt theo lô và parse kết quả JSON sang `list[QaAnnotation]`."""

from __future__ import annotations

import json
import re
from typing import Any

from p10_annotation.ports import LlmAnnotationError
from p10_annotation.repositories import (
    AnnotationRole,
    AnnotationScore,
    AnnotationStatus,
    AnnotatorType,
    Page,
    QaAnnotation,
    QaEvidence,
    QaQuestion,
)

# JSON Schema ép LLM / Antigravity CLI trả về đúng định dạng mảng phiếu chấm
BATCH_ANNOTATION_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "annotations": {
            "type": "array",
            "description": "Danh sách phiếu chấm duyệt cho từng câu hỏi trong lô.",
            "items": {
                "type": "object",
                "properties": {
                    "question_id": {"type": "string"},
                    "status": {
                        "type": "string",
                        "enum": [s.value for s in AnnotationStatus],
                    },
                    "correctness": {"type": "integer", "enum": [0, 1, 2]},
                    "evidence_sufficiency": {"type": "integer", "enum": [0, 1, 2]},
                    "temporal_correctness": {"type": "integer", "enum": [0, 1, 2]},
                    "notes": {
                        "type": "string",
                        "description": "Nhận xét ngắn gọn bằng tiếng Việt (nêu rõ lỗi nếu có điểm < 2).",
                    },
                },
                "required": [
                    "question_id",
                    "status",
                    "correctness",
                    "evidence_sufficiency",
                    "temporal_correctness",
                    "notes",
                ],
            },
        }
    },
    "required": ["annotations"],
}

_SYSTEM_RUBRIC = """\
Bạn là chuyên gia thẩm định bộ dữ liệu hỏi đáp (QA Benchmark) về Lịch sử – Địa lý – Hành chính Việt Nam.

# Nhiệm vụ
Đánh giá độc lập TỪNG câu hỏi trong danh sách JSON đầu vào dựa CHỈ trên bằng chứng (`evidences`) đính kèm.
KHÔNG suy diễn thêm dữ kiện ngoài bằng chứng. Tuyệt đối KHÔNG gọi bất kỳ tool built-in nào của CLI (đọc/ghi file, chạy lệnh, tìm web...), chỉ trả về kết quả structured output theo JSON schema.

# Thang điểm bắt buộc (0, 1, 2)
1. `correctness` (Độ đúng của `reference_answer` so với `question` và `evidences`):
   - 0: Sai sự thật, mâu thuẫn bằng chứng hoặc câu hỏi vô nghĩa/không phải địa danh.
   - 1: Đúng một phần, thiếu ý quan trọng hoặc diễn đạt mơ hồ.
   - 2: Chính xác, đầy đủ, trả lời trực tiếp câu hỏi.
2. `evidence_sufficiency` (Mức độ đầy đủ của `evidences` để chứng minh `reference_answer`):
   - 0: Bằng chứng không chứng minh được đáp án.
   - 1: Chỉ chứng minh được một phần (có ý trong đáp án không thấy trong `quote`).
   - 2: Mọi mệnh đề chính trong `reference_answer` đều được `evidences` hỗ trợ trực tiếp.
3. `temporal_correctness` (Độ chuẩn mốc thời gian `from_year`, `to_year`, `exact_date` và ngữ cảnh thời kỳ):
   - 0: Sai mốc thời gian / sai triều đại / lệch niên đại.
   - 1: Mốc thời gian mơ hồ hoặc chưa khớp hoàn toàn với câu hỏi/bằng chứng.
   - 2: Mốc thời gian rõ ràng, hợp lý và khớp bằng chứng (được phép `null` nếu câu không gắn năm cụ thể).

# Quy tắc gán `status`
- `verified`: CHỈ chọn khi cả 3 điểm đều bằng 2 (`2/2/2`) và câu hỏi độc lập, tự nhiên (không có cụm "theo đoạn tư liệu").
- `needs_revision`: Câu hỏi có giá trị nhưng cần sửa nhỏ về diễn đạt, đáp án, mốc năm hoặc bổ sung bằng chứng (có ít nhất 1 điểm = 1).
- `rejected`: Câu hỏi sai lịch sử, không phải địa danh/rác, hoặc bằng chứng hoàn toàn không liên quan (có điểm = 0).
- `adjudication_required`: Trường hợp mơ hồ cần chuyên gia đối chiếu thêm nguồn gốc.

# Yêu cầu đầu ra
Trả về ĐỦ mọi `question_id` có trong lô đầu vào, `notes` ngắn gọn 1–2 câu tiếng Việt nêu rõ điểm tốt hoặc lỗi cần sửa."""


def _format_evidence_item(ev: QaEvidence, pages_by_id: dict[str, Page] | None) -> dict[str, Any]:
    """Định dạng 1 `QaEvidence` kèm metadata ngắn (Tập/Thời kỳ/Trang) để gửi cho LLM.

    Nơi dùng: Gọi nội bộ trong `build_batch_prompt()`.
    """
    if ev.is_book_evidence and ev.page_id:
        page = pages_by_id.get(ev.page_id) if pages_by_id else None
        if page and page.volume:
            source = f"Sách Lịch sử Việt Nam | Tập {page.volume} | {page.period} | trang {page.page_number} ({ev.page_id})"
        else:
            source = f"Sách Lịch sử Việt Nam ({ev.page_id})"
    else:
        source = ev.external_source or "Nguồn ngoài"

    return {
        "order": ev.evidence_order,
        "source": source,
        "quote": ev.quote,
    }


def build_batch_messages(
    questions: list[QaQuestion],
    evidences_by_question: dict[str, list[QaEvidence]],
    pages_by_id: dict[str, Page] | None = None,
) -> list[dict[str, str]]:
    """Dựng cặp message `[system, user]` chuẩn Chat Completions (Groq/OpenAI) cho 1 lô câu hỏi.

    Mục đích: Tái sử dụng cùng một rubric và payload JSON cho các API dạng chat (`role: system/user`).
    Nơi dùng: Gọi trong `GroqAnnotationAdapter.judge_batch()`.
    """
    batch_payload = []
    for q in questions:
        evs = evidences_by_question.get(q.question_id, [])
        batch_payload.append({
            "question_id": q.question_id,
            "category": str(q.category),
            "question": q.question,
            "reference_answer": q.reference_answer or "",
            "temporal_scope": {
                "from_year": q.from_year,
                "to_year": q.to_year,
                "exact_date": q.exact_date,
            },
            "gold_entities": q.gold_entities,
            "gold_graph_path": q.gold_graph_path,
            "evidences": [_format_evidence_item(ev, pages_by_id) for ev in evs],
        })

    user_content = (
        f"<batch_items count=\"{len(batch_payload)}\">\n"
        f"{json.dumps(batch_payload, ensure_ascii=False, indent=2)}\n"
        f"</batch_items>\n\n"
        "Hãy thẩm định từng câu hỏi trong `<batch_items>` và CHỈ trả về JSON hợp lệ đúng định dạng:\n"
        '{"annotations": [{"question_id": "...", "status": "verified|needs_revision|rejected|adjudication_required", '
        '"correctness": 0|1|2, "evidence_sufficiency": 0|1|2, "temporal_correctness": 0|1|2, "notes": "..."}]}'
    )
    return [
        {"role": "system", "content": _SYSTEM_RUBRIC},
        {"role": "user", "content": user_content},
    ]


def build_batch_prompt(
    questions: list[QaQuestion],
    evidences_by_question: dict[str, list[QaEvidence]],
    pages_by_id: dict[str, Page] | None = None,
) -> str:
    """Dựng chuỗi prompt hoàn chỉnh (system rubric + JSON lô câu hỏi) để gửi cho LLM.

    Mục đích: Tập trung toàn bộ tiêu chí chấm duyệt và định dạng đầu vào tại một nơi duy nhất.
    Nơi dùng: Gọi trong `AgyCliAnnotationAdapter.judge_batch()` (và các Adapter khác nếu mở rộng).
    """
    batch_payload = []
    for q in questions:
        evs = evidences_by_question.get(q.question_id, [])
        batch_payload.append({
            "question_id": q.question_id,
            "category": str(q.category),
            "question": q.question,
            "reference_answer": q.reference_answer or "",
            "temporal_scope": {
                "from_year": q.from_year,
                "to_year": q.to_year,
                "exact_date": q.exact_date,
            },
            "gold_entities": q.gold_entities,
            "gold_graph_path": q.gold_graph_path,
            "evidences": [_format_evidence_item(ev, pages_by_id) for ev in evs],
        })

    return (
        f"<system>\n{_SYSTEM_RUBRIC}\n</system>\n\n"
        f"<batch_items count=\"{len(batch_payload)}\">\n"
        f"{json.dumps(batch_payload, ensure_ascii=False, indent=2)}\n"
        f"</batch_items>\n\n"
        "Hãy thẩm định từng câu hỏi trong `<batch_items>` và trả về JSON đúng schema `{\"annotations\": [...]}`."
    )


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Bóc tách đối tượng JSON từ chuỗi văn bản trả về (hỗ trợ bỏ code fence ```json nếu có).

    Nơi dùng: Gọi nội bộ bởi `parse_batch_payload()` khi Adapter trả về dạng chuỗi thay vì dict.
    """
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", cleaned, flags=re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise LlmAnnotationError(f"Không parse được JSON kết quả chấm duyệt: {cleaned[:400]}") from exc
    if not isinstance(parsed, dict):
        raise LlmAnnotationError("JSON kết quả chấm duyệt phải là một object chứa khóa 'annotations'.")
    return parsed


def parse_batch_payload(
    payload: dict[str, Any] | str,
    annotator_id: str,
    valid_question_ids: set[str],
) -> list[QaAnnotation]:
    """Chuyển JSON kết quả từ LLM thành danh sách `QaAnnotation` hợp lệ (tự chuẩn hóa ràng buộc 2/2/2).

    Mục đích: Tách riêng logic kiểm tra & chuyển đổi kết quả khỏi từng Adapter cụ thể.
    Nơi dùng: Gọi ở cuối `AgyCliAnnotationAdapter.judge_batch()`.
    """
    data = _extract_json_object(payload) if isinstance(payload, str) else payload
    raw_list = data.get("annotations")
    if not isinstance(raw_list, list):
        raise LlmAnnotationError(f"Thiếu danh sách 'annotations' trong kết quả LLM: {str(data)[:400]}")

    results: list[QaAnnotation] = []
    seen_qids: set[str] = set()

    for entry in raw_list:
        if not isinstance(entry, dict):
            continue
        qid = str(entry.get("question_id") or "").strip()
        if not qid or qid not in valid_question_ids or qid in seen_qids:
            continue

        try:
            status = AnnotationStatus(str(entry["status"]).strip())
            corr = AnnotationScore(int(entry["correctness"]))
            ev_suf = AnnotationScore(int(entry["evidence_sufficiency"]))
            temp = AnnotationScore(int(entry["temporal_correctness"]))
        except (KeyError, ValueError, TypeError):
            continue

        notes = str(entry.get("notes") or "").strip()
        # Đảm bảo tính nhất quán: không cho phép `verified` nếu có tiêu chí < 2
        if status == AnnotationStatus.VERIFIED and not (
            corr == AnnotationScore.CORRECT
            and ev_suf == AnnotationScore.CORRECT
            and temp == AnnotationScore.CORRECT
        ):
            status = AnnotationStatus.NEEDS_REVISION
            notes = (notes + " [Tự hạ từ verified xuống needs_revision vì có điểm < 2]").strip()

        results.append(
            QaAnnotation(
                question_id=qid,
                annotator_type=AnnotatorType.LLM,
                annotator_id=annotator_id,
                role=AnnotationRole.LLM_JUDGE,
                status=status,
                correctness=corr,
                evidence_sufficiency=ev_suf,
                temporal_correctness=temp,
                notes=notes or None,
            )
        )
        seen_qids.add(qid)

    return results
