"""Giao diện web Streamlit gọn gàng, 2 vùng rõ ràng (Thông tin | Duyệt) kèm thanh lọc phía trên.

Lớp `AnnotationUI` chỉ nhận các UseCase qua Dependency Injection (không tự khởi tạo DB/Repository).
Để chạy giao diện, hãy khởi chạy từ `entrypoint/run_annotation_ui.py`.
"""

from __future__ import annotations

import html
import re
from typing import Any, Callable

import streamlit as st

from config import (
    AGY_EFFORT_LEVELS,
    AGY_MODELS,
    GROQ_API_KEY,
    GROQ_MODELS,
    OLLAMA_API_KEY,
    OLLAMA_HOST,
)

from p10_annotation.repositories import (
    AnnotationRole,
    AnnotationScore,
    AnnotationStatus,
    AnnotatorType,
    BenchmarkSplit,
    QaAnnotation,
    QaCategory,
    QaQuestion,
)
from p10_annotation.usecase import (
    FILTER_LLM_FLAGGED_ALL,
    FILTER_LLM_FLAGGED_PENDING,
    AnnotationQueueResult,
    DeleteAnnotationUseCase,
    DeleteEvidenceUseCase,
    EvidenceWithPage,
    GetQuestionDetailUseCase,
    ListAnnotationQueueUseCase,
    LlmAnnotationRunResult,
    LoadUiSettingsUseCase,
    RunLlmAnnotationUseCase,
    SaveAnnotationUseCase,
    SaveEvidenceUseCase,
    SaveUiSettingsUseCase,
    UpdateQuestionUseCase,
)

from p10_annotation.ui.annotation_overview_ui import AnnotationOverviewUI

CUSTOM_MODEL_OPTION = "__custom__"
PROVIDER_MODEL_CATALOG: dict[str, dict[str, str]] = {
    "agy": AGY_MODELS,
    "groq": GROQ_MODELS,
}

SCORE_SHORT_LABELS: dict[AnnotationScore, str] = {
    AnnotationScore.CORRECT: "2 · Đạt",
    AnnotationScore.PARTIAL: "1 · Một phần",
    AnnotationScore.WRONG: "0 · Sai",
}

STATUS_LABELS: dict[AnnotationStatus, str] = {
    AnnotationStatus.VERIFIED: "✅ Đạt chuẩn (verified)",
    AnnotationStatus.NEEDS_REVISION: "✏️ Cần sửa (needs_revision)",
    AnnotationStatus.REJECTED: "❌ Loại bỏ (rejected)",
    AnnotationStatus.ADJUDICATION_REQUIRED: "⚖️ Cần phân xử (adjudication)",
}

STATUS_TAG: dict[AnnotationStatus, str] = {
    AnnotationStatus.VERIFIED: "✅",
    AnnotationStatus.NEEDS_REVISION: "✏️",
    AnnotationStatus.REJECTED: "❌",
    AnnotationStatus.ADJUDICATION_REQUIRED: "⚖️",
}

_CUSTOM_CSS = """
<style>
    /* Giữ khoảng đệm đủ tránh bị thanh header cố định của Streamlit che mất tab */
    .block-container {
        padding-top: 3.1rem;
        padding-bottom: 1.2rem;
        max-width: 1440px;
    }
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none;
    }
    /* Thẻ pill nhỏ cho metadata */
    .meta-pill {
        display: inline-block;
        padding: 2px 10px;
        margin-right: 6px;
        margin-bottom: 4px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: #f1f5f9;
        color: #334155;
        border: 1px solid #e2e8f0;
    }
    .meta-pill-accent {
        background: #eef2ff;
        color: #3730a3;
        border-color: #c7d2fe;
    }
    .meta-pill-time {
        background: #fef3c7;
        color: #92400e;
        border-color: #fde68a;
    }
    .meta-pill-danger {
        background: #fee2e2;
        color: #991b1b;
        border-color: #fca5a5;
    }
    .meta-pill-ok {
        background: #dcfce7;
        color: #166534;
        border-color: #86efac;
    }
    .llm-note-flag {
        background: #fffbeb;
        border-left: 4px solid #dc2626;
        padding: 8px 12px;
        border-radius: 0 6px 6px 0;
        font-size: 0.9rem;
        line-height: 1.5;
        color: #7c2d12;
        margin-bottom: 6px;
    }
    .llm-note-ok {
        background: #f8fafc;
        border-left: 3px solid #16a34a;
        padding: 6px 12px;
        border-radius: 0 6px 6px 0;
        font-size: 0.86rem;
        line-height: 1.45;
        color: #334155;
        margin-bottom: 5px;
    }
    /* Khối câu hỏi & đáp án */
    .qa-question-text {
        font-size: 1.15rem;
        font-weight: 600;
        line-height: 1.55;
        color: #0f172a;
        margin: 8px 0 14px 0;
    }
    .qa-answer-box {
        background: #f0fdf4;
        border-left: 4px solid #16a34a;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        font-size: 0.98rem;
        line-height: 1.6;
        color: #14532d;
        margin-bottom: 10px;
    }
    /* Khối trích dẫn bằng chứng */
    .ev-quote-box {
        background: #f8fafc;
        border-left: 3px solid #64748b;
        padding: 10px 14px;
        border-radius: 0 6px 6px 0;
        font-size: 0.93rem;
        line-height: 1.6;
        color: #1e293b;
        margin: 6px 0;
    }
    .ev-header {
        font-size: 0.84rem;
        font-weight: 600;
        color: #475569;
        margin-bottom: 4px;
    }
    .zone-title {
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748b;
        margin-bottom: 8px;
    }
</style>
"""


def _safe_index(options: list[Any], value: Any, default: int = 0) -> int:
    """Tìm vị trí của `value` trong danh sách `options`, trả về `default` nếu không tồn tại.

    Nơi dùng: Khôi phục chỉ số `index` an toàn cho các `st.selectbox` từ cấu hình đã lưu trong DB.
    """
    try:
        return options.index(value)
    except ValueError:
        return default


def _safe_int(raw: str | None, default: int, min_val: int, max_val: int) -> int:
    """Chuyển chuỗi cấu hình sang `int` trong khoảng `[min_val, max_val]`, trả `default` nếu lỗi.

    Nơi dùng: Khôi phục `batch_size`, `max_retries`, `limit` cho tab Agent từ bảng `ui_setting`.
    """
    if raw is None:
        return default
    try:
        val = int(raw)
    except (TypeError, ValueError):
        return default
    return max(min_val, min(max_val, val))


def _safe_float(raw: str | None, default: float, min_val: float, max_val: float) -> float:
    """Chuyển chuỗi cấu hình sang `float` trong khoảng `[min_val, max_val]`, trả `default` nếu lỗi.

    Nơi dùng: Khôi phục `min_interval_sec` cho tab Agent từ bảng `ui_setting`.
    """
    if raw is None:
        return default
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return default
    return max(min_val, min(max_val, val))


def _highlight_quote_in_text(page_text: str, quote: str) -> str:
    """Chuyển toàn văn trang sách sang HTML an toàn và tô vàng đúng đoạn `quote` (bỏ qua khác biệt xuống dòng OCR).

    Mục đích: Giúp người duyệt tìm thấy ngay câu trích dẫn trong cả trang sách dài kể cả khi bản OCR ngắt dòng.
    Nơi dùng: Gọi trong `AnnotationUI._render_evidences_read()`.
    """
    escaped_text = html.escape(page_text)
    escaped_quote = html.escape(quote).strip()
    if escaped_quote:
        if escaped_quote in escaped_text:
            highlighted = escaped_text.replace(
                escaped_quote,
                f"<mark style='background-color:#fef08a; padding:1px 3px; border-radius:3px;'>{escaped_quote}</mark>",
                1,
            )
        else:
            tokens = escaped_quote.split()
            pattern = re.compile(r"\s+".join(re.escape(tok) for tok in tokens))
            highlighted = pattern.sub(
                lambda m: (
                    f"<mark style='background-color:#fef08a; padding:1px 3px; border-radius:3px;'>{m.group(0)}</mark>"
                ),
                escaped_text,
                count=1,
            )
    else:
        highlighted = escaped_text
    return highlighted.replace("\n", "<br>")


class AnnotationUI:
    """Tầng giao diện Streamlit 2 vùng (Thông tin | Duyệt) với thanh lọc ngang ở trên cùng."""

    def __init__(
        self,
        list_queue_uc: ListAnnotationQueueUseCase,
        get_detail_uc: GetQuestionDetailUseCase,
        save_annotation_uc: SaveAnnotationUseCase,
        delete_annotation_uc: DeleteAnnotationUseCase,
        update_question_uc: UpdateQuestionUseCase,
        save_evidence_uc: SaveEvidenceUseCase | None = None,
        delete_evidence_uc: DeleteEvidenceUseCase | None = None,
        load_ui_settings_uc: LoadUiSettingsUseCase | None = None,
        save_ui_settings_uc: SaveUiSettingsUseCase | None = None,
        overview_ui: AnnotationOverviewUI | None = None,
        llm_usecase_factory: Callable[..., RunLlmAnnotationUseCase] | None = None,
        db_label: str = "vn_history_geography.db",
    ) -> None:
        """Nhận vào các UseCase nghiệp vụ, trang tổng quan bảng gán nhãn và factory LLM qua Dependency Injection.

        Mục đích: Tách hoàn toàn tầng UI khỏi việc khởi tạo CSDL, Repository và Adapter LLM.
        Nơi dùng: Được lắp ráp và trả về bởi `composition.bootstrap.build_annotation_ui()`.
        """
        self.list_queue_uc = list_queue_uc
        self.get_detail_uc = get_detail_uc
        self.save_annotation_uc = save_annotation_uc
        self.delete_annotation_uc = delete_annotation_uc
        self.update_question_uc = update_question_uc
        self.save_evidence_uc = save_evidence_uc
        self.delete_evidence_uc = delete_evidence_uc
        self.load_ui_settings_uc = load_ui_settings_uc
        self.save_ui_settings_uc = save_ui_settings_uc
        self.overview_ui = overview_ui
        self.llm_usecase_factory = llm_usecase_factory
        self.db_label = db_label

    def _get_saved_settings(self) -> dict[str, str]:
        """Nạp bảng `ui_setting` một lần vào `st.session_state` để dùng xuyên suốt phiên làm việc.

        Nơi dùng: Gọi trong `_init_session_state()`, `_render_top_bar()`, `_render_agent_tab()`.
        """
        if "_ui_settings" not in st.session_state:
            st.session_state["_ui_settings"] = (
                self.load_ui_settings_uc.execute() if self.load_ui_settings_uc is not None else {}
            )
        return st.session_state["_ui_settings"]

    def _persist_settings(self, updates: dict[str, str]) -> None:
        """Chỉ ghi xuống bảng `ui_setting` những khóa có giá trị thay đổi so với bộ nhớ đệm phiên.

        Nơi dùng: Gọi sau khi người dùng chọn hoặc thay đổi các tùy chọn trên giao diện.
        """
        cache = self._get_saved_settings()
        changed = {k: str(v) for k, v in updates.items() if cache.get(k) != str(v)}
        if not changed:
            return
        cache.update(changed)
        if self.save_ui_settings_uc is not None:
            self.save_ui_settings_uc.execute(changed)

    def _init_session_state(self) -> None:
        """Khởi tạo các biến trạng thái phiên và khôi phục tùy chọn đã lưu từ bảng `ui_setting`.

        Nơi dùng: Gọi đầu tiên trong `run()`.
        """
        saved = self._get_saved_settings()

        saved_type = saved.get("manual.annotator_type", AnnotatorType.HUMAN.value)
        try:
            default_type = AnnotatorType(saved_type)
        except ValueError:
            default_type = AnnotatorType.HUMAN

        saved_role = saved.get("manual.annotator_role", AnnotationRole.ANNOTATOR.value)
        try:
            default_role = AnnotationRole(saved_role)
        except ValueError:
            default_role = AnnotationRole.ANNOTATOR

        st.session_state.setdefault("selected_qid", saved.get("manual.selected_qid") or None)
        st.session_state.setdefault("flash_msg", None)
        st.session_state.setdefault("annotator_id", saved.get("manual.annotator_id") or "minh")
        st.session_state.setdefault("annotator_type", default_type)
        st.session_state.setdefault("annotator_role", default_role)

    def _render_top_bar(
        self,
    ) -> tuple[AnnotatorType, str, AnnotationRole, AnnotationQueueResult]:
        """Vẽ thanh điều khiển & bộ lọc ngang phía trên cùng (thay cho sidebar bên trái).

        Mục đích: Tận dụng tối đa chiều ngang màn hình cho 2 vùng Thông tin và Duyệt.
        Nơi dùng: Gọi ở đầu `run()`.
        """
        # Hàng 1: Tiêu đề gọn + người chấm + nút cấu hình phụ
        h_left, h_mid, h_right = st.columns([4, 3, 2], vertical_alignment="center")
        with h_left:
            st.markdown(f"### 🏷️ Duyệt Benchmark QA &nbsp; <span style='font-size:0.8rem; color:#64748b; font-weight:400;'>({self.db_label})</span>", unsafe_allow_html=True)

        with h_right:
            with st.popover(
                f"👤 {st.session_state['annotator_id']} ({st.session_state['annotator_type']})",
                use_container_width=True,
            ):
                new_type: AnnotatorType = st.selectbox(
                    "Loại người chấm",
                    options=list(AnnotatorType),
                    index=list(AnnotatorType).index(st.session_state["annotator_type"]),
                )
                new_id = st.text_input(
                    "Tên / Mã người chấm",
                    value=st.session_state["annotator_id"],
                ).strip() or "minh"
                new_role: AnnotationRole = st.selectbox(
                    "Vai trò",
                    options=list(AnnotationRole),
                    index=list(AnnotationRole).index(st.session_state["annotator_role"]),
                )
                st.session_state["annotator_type"] = new_type
                st.session_state["annotator_id"] = new_id
                st.session_state["annotator_role"] = new_role

        annotator_type: AnnotatorType = st.session_state["annotator_type"]
        annotator_id: str = st.session_state["annotator_id"]
        role: AnnotationRole = st.session_state["annotator_role"]

        # Hàng 2: Thanh bộ lọc ngang gọn gàng trong 1 container
        saved = self._get_saved_settings()
        status_options = [
            FILTER_LLM_FLAGGED_PENDING,
            FILTER_LLM_FLAGGED_ALL,
            "Chưa chấm",
            "Tất cả",
            "Đã chấm",
            *[s.value for s in AnnotationStatus],
        ]
        category_options = ["Tất cả", *[c.value for c in QaCategory]]
        split_options = ["Tất cả", *[s.value for s in BenchmarkSplit]]

        with st.container(border=True):
            f1, f2, f3, f4 = st.columns([2.4, 2.4, 1.2, 2.5])
            with f1:
                status_filter = st.selectbox(
                    "Trạng thái",
                    options=status_options,
                    index=_safe_index(status_options, saved.get("manual.status_filter"), 0),
                )
            with f2:
                category_filter = st.selectbox(
                    "Nhóm câu hỏi",
                    options=category_options,
                    index=_safe_index(category_options, saved.get("manual.category_filter"), 0),
                )
            with f3:
                split_filter = st.selectbox(
                    "Tập (split)",
                    options=split_options,
                    index=_safe_index(split_options, saved.get("manual.split_filter"), 0),
                )
            with f4:
                keyword = st.text_input(
                    "Tìm kiếm",
                    placeholder="Mã câu (qa_0371) hoặc từ khóa...",
                )

        self._persist_settings(
            {
                "manual.annotator_type": str(annotator_type),
                "manual.annotator_id": annotator_id,
                "manual.annotator_role": str(role),
                "manual.status_filter": status_filter,
                "manual.category_filter": category_filter,
                "manual.split_filter": split_filter,
            }
        )

        queue = self.list_queue_uc.execute(
            annotator_id=annotator_id,
            annotator_type=annotator_type,
            role=role,
            status_filter=status_filter,
            category_filter=category_filter,
            split_filter=split_filter,
            keyword=keyword,
        )

        # Hiển thị tiến độ gọn gàng ngay trên hàng tiêu đề giữa
        with h_mid:
            pct = int(round((queue.annotated_count / queue.total_questions) * 100)) if queue.total_questions else 0
            st.caption(
                f"Tiến độ: **{queue.annotated_count}/{queue.total_questions}** ({pct}%) · "
                f"Gold 2/2/2: **{queue.human_gold_count}** · "
                f"Xung đột còn: **{queue.flagged_pending_count}** · "
                f"Đang lọc: **{len(queue.filtered_questions)}**"
            )
            st.progress(queue.annotated_count / queue.total_questions if queue.total_questions else 0.0)

        return annotator_type, annotator_id, role, queue

    def _render_evidences_read(self, evidences: list[EvidenceWithPage]) -> None:
        """Hiển thị gọn gàng danh sách bằng chứng để đọc đối chiếu (không lẫn form chỉnh sửa).

        Nơi dùng: Gọi trong sub-tab `📄 Bằng chứng` của `_render_manual_workspace()`.
        """
        if not evidences:
            st.warning("Câu hỏi này chưa có bằng chứng đính kèm.")
            return

        for item in evidences:
            ev = item.evidence
            page = item.page
            with st.container(border=True):
                if ev.is_book_evidence and ev.page_id:
                    if page and page.volume:
                        title = f"#{ev.evidence_order} · Tập {page.volume}, trang {page.page_number} · {page.period} ({ev.page_id})"
                    else:
                        title = f"#{ev.evidence_order} · Sách ({ev.page_id})"
                    st.markdown(f"<div class='ev-header'>{html.escape(title)}</div>", unsafe_allow_html=True)
                    st.markdown(
                        f"<div class='ev-quote-box'>{html.escape(ev.quote)}</div>",
                        unsafe_allow_html=True,
                    )
                    if page:
                        with st.expander("📖 Xem toàn văn trang sách gốc"):
                            st.markdown(
                                f"<div style='max-height:260px; overflow-y:auto; font-size:0.88rem; line-height:1.6; color:#1e293b;'>"
                                f"{_highlight_quote_in_text(page.text, ev.quote)}"
                                f"</div>",
                                unsafe_allow_html=True,
                            )
                else:
                    src = ev.external_source or "Nguồn ngoài"
                    st.markdown(f"<div class='ev-header'>#{ev.evidence_order} · {html.escape(src)}</div>", unsafe_allow_html=True)
                    st.markdown(
                        f"<div class='ev-quote-box'>{html.escape(ev.quote)}</div>",
                        unsafe_allow_html=True,
                    )

    def _render_unified_edit_form(
        self,
        q: QaQuestion,
        evidences: list[EvidenceWithPage],
        annotator_type: AnnotatorType,
        annotator_id: str,
        role: AnnotationRole,
        filtered: list[QaQuestion],
        current_idx: int,
    ) -> None:
        """Hiển thị 1 form hợp nhất sửa đồng thời Câu hỏi + Bằng chứng + Chốt Gold trong 1 lần bấm.

        Mục đích: Giảm số lần click và rerun khi cần chỉnh cả `qa_question` lẫn `qa_evidence` trên câu xung đột.
        Nơi dùng: Gọi trong sub-tab `✏️ Sửa tất cả (1 form)` của `_render_manual_workspace()`.
        """
        with st.form(key=f"unified_edit_{q.question_id}"):
            st.markdown("**1. Câu hỏi & Đáp án**")
            ed_q = st.text_area("Câu hỏi", value=q.question, height=70)
            ed_a = st.text_area("Đáp án chuẩn", value=q.reference_answer or "", height=80)
            e1, e2, e3, e4 = st.columns(4)
            categories_list = list(QaCategory)
            ed_cat = e1.selectbox(
                "Nhóm",
                options=categories_list,
                index=categories_list.index(QaCategory(q.category))
                if q.category in [c.value for c in categories_list]
                else 0,
            )
            ed_fy = e2.text_input("from_year", value="" if q.from_year is None else str(q.from_year))
            ed_ty = e3.text_input("to_year", value="" if q.to_year is None else str(q.to_year))
            ed_dt = e4.text_input("exact_date", value=q.exact_date or "")

            ev_inputs: list[dict[str, Any]] = []
            if self.save_evidence_uc is not None:
                st.divider()
                st.markdown(f"**2. Bằng chứng hiện có ({len(evidences)})**")
                for idx, item in enumerate(evidences, start=1):
                    ev = item.evidence
                    c_kind, c_src, c_del = st.columns([1.4, 2.2, 0.7], vertical_alignment="bottom")
                    ev_kind = c_kind.selectbox(
                        f"Nguồn #{idx}",
                        options=["book", "external"],
                        index=0 if ev.is_book_evidence else 1,
                        key=f"uev_kind_{ev.evidence_id}",
                        format_func=lambda k: "Sách (page_id)" if k == "book" else "Nguồn ngoài",
                    )
                    ev_src_val = c_src.text_input(
                        f"Mã trang / Nguồn ngoài #{idx}",
                        value=(ev.page_id or "") if ev.is_book_evidence else (ev.external_source or ""),
                        key=f"uev_src_{ev.evidence_id}",
                        placeholder="vd: tap_08_trang_0523 hoặc Nghị quyết 202/2025...",
                    )
                    ev_del = c_del.checkbox("Xóa", key=f"uev_del_{ev.evidence_id}")
                    ev_quote = st.text_area(
                        f"Quote #{idx}",
                        value=ev.quote,
                        height=75,
                        key=f"uev_q_{ev.evidence_id}",
                    )
                    ev_inputs.append(
                        {
                            "evidence_id": ev.evidence_id,
                            "evidence_order": ev.evidence_order,
                            "kind": ev_kind,
                            "src": ev_src_val,
                            "quote": ev_quote,
                            "delete": ev_del,
                        }
                    )

                st.markdown("**3. Thêm bằng chứng mới (tùy chọn — để trống Quote nếu không thêm)**")
                n_kind_col, n_src_col = st.columns([1.4, 2.9])
                new_ev_kind = n_kind_col.selectbox(
                    "Loại nguồn mới",
                    options=["book", "external"],
                    index=0,
                    key=f"uev_new_kind_{q.question_id}",
                    format_func=lambda k: "Sách (page_id)" if k == "book" else "Nguồn ngoài",
                )
                new_ev_src = n_src_col.text_input(
                    "Mã trang / Nguồn ngoài mới",
                    value="",
                    key=f"uev_new_src_{q.question_id}",
                    placeholder="vd: tap_11_trang_0442",
                )
                new_ev_quote = st.text_area(
                    "Quote mới",
                    value="",
                    height=70,
                    key=f"uev_new_q_{q.question_id}",
                    placeholder="Dán đoạn trích mới tại đây nếu muốn thêm bằng chứng...",
                )
            else:
                new_ev_kind, new_ev_src, new_ev_quote = "book", "", ""

            st.divider()
            gold_note = st.text_input(
                "Ghi chú duyệt (lưu vào phiếu `human` khi bấm Lưu & Đạt Gold)",
                value="",
                placeholder="vd: Đã sửa câu hỏi và cập nhật bằng chứng từ tap_08_trang_0523",
            )

            b_save_gold, b_save_only = st.columns([2, 1])
            save_and_gold = b_save_gold.form_submit_button(
                "💾 Lưu tất cả & ✅ Đạt Gold (tiếp)", type="primary", use_container_width=True
            )
            save_only = b_save_only.form_submit_button(
                "💾 Chỉ lưu sửa đổi", type="secondary", use_container_width=True
            )

            if save_and_gold or save_only:
                try:
                    self.update_question_uc.execute(
                        question_id=q.question_id,
                        question_text=ed_q,
                        reference_answer=ed_a,
                        category=ed_cat,
                        from_year=ed_fy,
                        to_year=ed_ty,
                        exact_date=ed_dt,
                        gold_entities="\n".join(q.gold_entities),
                        gold_graph_path="\n".join(q.gold_graph_path),
                    )
                    if self.save_evidence_uc is not None:
                        for item_in in ev_inputs:
                            eid = item_in["evidence_id"]
                            if item_in["delete"] and eid is not None and self.delete_evidence_uc is not None:
                                self.delete_evidence_uc.execute(eid)
                                continue
                            self.save_evidence_uc.execute(
                                question_id=q.question_id,
                                quote=item_in["quote"],
                                source_kind=item_in["kind"],
                                page_id=item_in["src"] if item_in["kind"] == "book" else None,
                                external_source=item_in["src"] if item_in["kind"] != "book" else None,
                                evidence_order=item_in["evidence_order"],
                                evidence_id=eid,
                            )
                        if new_ev_quote.strip():
                            next_order = (max((i["evidence_order"] for i in ev_inputs), default=0)) + 1
                            self.save_evidence_uc.execute(
                                question_id=q.question_id,
                                quote=new_ev_quote,
                                source_kind=new_ev_kind,
                                page_id=new_ev_src if new_ev_kind == "book" else None,
                                external_source=new_ev_src if new_ev_kind != "book" else None,
                                evidence_order=next_order,
                                evidence_id=None,
                            )

                    if save_and_gold:
                        self.save_annotation_uc.execute(
                            question_id=q.question_id,
                            annotator_type=annotator_type,
                            annotator_id=annotator_id,
                            role=role,
                            status=AnnotationStatus.VERIFIED,
                            correctness=AnnotationScore.CORRECT,
                            evidence_sufficiency=AnnotationScore.CORRECT,
                            temporal_correctness=AnnotationScore.CORRECT,
                            notes=gold_note.strip() or "Đã chỉnh sửa & xác nhận Gold",
                        )
                        st.session_state["flash_msg"] = f"💾✅ Đã lưu tất cả & duyệt Gold {q.question_id}"
                        self._advance_to_next(filtered, current_idx)
                    else:
                        st.session_state["flash_msg"] = f"💾 Đã lưu câu hỏi & bằng chứng {q.question_id}"
                    st.rerun()
                except Exception as exc:
                    st.error(f"Lỗi khi lưu: {exc}")

    def _render_flagged_summary_banner(self, annotations: list[QaAnnotation]) -> None:
        """Hiển thị gọn các lý do bị LLM gắn cờ ngay dưới khung Đáp án để đối chiếu không cần chuyển tab.

        Nơi dùng: Gọi trong cột trái của `_render_manual_workspace()`.
        """
        flagged = [
            a
            for a in annotations
            if a.status != AnnotationStatus.VERIFIED
            or a.correctness != AnnotationScore.CORRECT
            or a.evidence_sufficiency != AnnotationScore.CORRECT
            or a.temporal_correctness != AnnotationScore.CORRECT
        ]
        if not flagged:
            return
        lines_html = "".join(
            f"<div style='margin-bottom:3px;'><strong>🚩 {html.escape(a.annotator_id)} ({a.correctness}/{a.evidence_sufficiency}/{a.temporal_correctness}):</strong> "
            f"{html.escape(a.notes or '')}</div>"
            for a in flagged
        )
        st.markdown(f"<div class='llm-note-flag'>{lines_html}</div>", unsafe_allow_html=True)

    def _render_other_annotations(self, annotations: list[QaAnnotation]) -> None:
        """Hiển thị bảng gọn toàn bộ phiếu chấm của các nguồn (LLM & người) cho câu hỏi hiện tại.

        Nơi dùng: Gọi trong sub-tab `🤖 Phiếu chấm` của `_render_manual_workspace()`.
        """
        if not annotations:
            st.caption("Chưa có phiếu chấm nào từ LLM hoặc người chấm khác.")
            return
        rows: list[dict[str, Any]] = [
            {
                "Nguồn": f"{a.annotator_type}:{a.annotator_id}",
                "Kết luận": STATUS_TAG.get(AnnotationStatus(a.status), str(a.status)) + f" {a.status}",
                "Điểm (Đ/BC/TG)": f"{a.correctness}/{a.evidence_sufficiency}/{a.temporal_correctness}",
                "Ghi chú": a.notes or "",
            }
            for a in annotations
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)

    def _advance_to_next(self, filtered: list[QaQuestion], current_idx: int) -> None:
        """Tự động chuyển `selected_qid` sang câu kế tiếp trong danh sách đã lọc.

        Nơi dùng: Gọi trong `run()` sau khi bấm nút lưu & sang câu tiếp.
        """
        if current_idx + 1 < len(filtered):
            st.session_state["selected_qid"] = filtered[current_idx + 1].question_id
        elif len(filtered) > 1:
            st.session_state["selected_qid"] = filtered[0].question_id
        else:
            st.session_state["selected_qid"] = None

    def _render_agent_tab(self) -> None:
        """Vẽ tab cấu hình và chạy gán nhãn tự động bằng Agent (Antigravity CLI hoặc Groq).

        Mục đích: Cho phép chọn nền tảng, model, batch size, giãn nhịp, giới hạn số câu và theo dõi tiến độ trực tiếp.
        Nơi dùng: Gọi trong tab thứ 2 của `run()`.
        """
        if self.llm_usecase_factory is None:
            st.warning("Chưa cấu hình `llm_usecase_factory` trong bootstrap.")
            return

        saved = self._get_saved_settings()
        provider_options = ["agy", "groq", "ollama"]
        c_left, c_right = st.columns(2, gap="large")

        with c_left:
            st.markdown("<div class='zone-title'>1. Nền tảng & Mô hình Agent</div>", unsafe_allow_html=True)
            with st.container(border=True):
                provider = st.selectbox(
                    "Nền tảng (Provider)",
                    options=provider_options,
                    index=_safe_index(provider_options, saved.get("agent.provider"), 0),
                    format_func=lambda p: {
                        "agy": "Antigravity CLI (agy)",
                        "groq": "Groq Cloud API (groq)",
                        "ollama": "Ollama (Local / Cloud)",
                    }[p],
                )
                base_url: str | None = None
                api_key: str | None = None
                agent_settings_to_save: dict[str, str] = {"agent.provider": provider}

                if provider == "ollama":
                    model_name = st.text_input(
                        "Tên mô hình Ollama (nhập trực tiếp)",
                        value=saved.get("agent.ollama_model", ""),
                        placeholder="vd: qwen3:32b, qwen2.5:14b, llama3.3:70b, gpt-oss:120b...",
                    ).strip()
                    base_url = st.text_input(
                        "Ollama Host (mặc định lấy từ `.env`)",
                        value=saved.get("agent.ollama_host") or OLLAMA_HOST or "http://localhost:11434",
                    ).strip() or None
                    agent_settings_to_save["agent.ollama_model"] = model_name
                    if base_url:
                        agent_settings_to_save["agent.ollama_host"] = base_url
                    ollama_key_hint = (
                        "Ollama API Key (đã nạp từ `.env` — để trống để dùng key trong `.env`)"
                        if OLLAMA_API_KEY
                        else "Ollama API Key (để trống nếu chạy Ollama Local)"
                    )
                    raw_ollama_key = st.text_input(
                        ollama_key_hint,
                        type="password",
                        placeholder="Để trống để dùng OLLAMA_API_KEY từ .env" if OLLAMA_API_KEY else "(tùy chọn)",
                    ).strip()
                    api_key = raw_ollama_key or None
                else:
                    catalog = PROVIDER_MODEL_CATALOG[provider]
                    model_options = [*catalog.keys(), CUSTOM_MODEL_OPTION]
                    preset_key = f"agent.{provider}.model_preset"
                    custom_key = f"agent.{provider}.custom_model"
                    chosen_preset = st.selectbox(
                        "Mô hình (Model)",
                        options=model_options,
                        index=_safe_index(model_options, saved.get(preset_key), 0),
                        format_func=lambda m: (
                            "(Tự nhập tên model khác...)"
                            if m == CUSTOM_MODEL_OPTION
                            else f"{catalog[m]}  [{m}]"
                        ),
                    )
                    agent_settings_to_save[preset_key] = chosen_preset
                    if chosen_preset == CUSTOM_MODEL_OPTION:
                        model_name = st.text_input(
                            "Nhập mã model chính xác",
                            value=saved.get(custom_key, ""),
                            placeholder="vd: gemini-4-neon-medium hoặc openai/gpt-oss-120b",
                        ).strip()
                        agent_settings_to_save[custom_key] = model_name
                    else:
                        model_name = chosen_preset

                    if provider == "groq":
                        key_hint = (
                            "Groq API Key (đã nạp sẵn từ `.env` — để trống để dùng key trong `.env`)"
                            if GROQ_API_KEY
                            else "Groq API Key (chưa thấy trong `.env`, vui lòng nhập tại đây)"
                        )
                        raw_key = st.text_input(
                            key_hint,
                            type="password",
                            placeholder="Để trống để dùng GROQ_API_KEY từ .env" if GROQ_API_KEY else "gsk_...",
                        ).strip()
                        api_key = raw_key or None

                if provider == "agy":
                    effort_options = ["(Mặc định)", *AGY_EFFORT_LEVELS]
                elif provider == "ollama":
                    effort_options = ["(Mặc định)", "false", "true", "low", "medium", "high"]
                else:
                    effort_options = ["(Mặc định)", "low", "medium", "high"]
                effort_key = f"agent.{provider}.effort"
                effort_raw = st.selectbox(
                    "Mức suy luận (effort / think)",
                    options=effort_options,
                    index=_safe_index(effort_options, saved.get(effort_key), 0),
                )
                agent_settings_to_save[effort_key] = effort_raw
                effort = None if effort_raw == "(Mặc định)" else effort_raw

                default_ann_id = (
                    f"{provider}:{model_name}:{effort}" if effort else f"{provider}:{model_name}"
                ) if model_name else f"{provider}:custom"
                annotator_id = st.text_input(
                    "Mã lưu vào `qa_annotation.annotator_id`",
                    value=default_ann_id,
                ).strip() or default_ann_id

        with c_right:
            st.markdown("<div class='zone-title'>2. Chiến lược lô & Phạm vi chạy</div>", unsafe_allow_html=True)
            with st.container(border=True):
                p1, p2, p3 = st.columns(3)
                batch_size = int(
                    p1.number_input(
                        "Batch size (câu/req)",
                        min_value=1,
                        max_value=25,
                        value=_safe_int(saved.get("agent.batch_size"), 10, 1, 25),
                        step=1,
                    )
                )
                min_interval_sec = float(
                    p2.number_input(
                        "Giãn nhịp (giây)",
                        min_value=0.0,
                        max_value=120.0,
                        value=_safe_float(saved.get("agent.min_interval_sec"), 4.0, 0.0, 120.0),
                        step=0.5,
                    )
                )
                max_retries = int(
                    p3.number_input(
                        "Thử lại khi 429",
                        min_value=0,
                        max_value=10,
                        value=_safe_int(saved.get("agent.max_retries"), 3, 0, 10),
                        step=1,
                    )
                )

                agent_cat_options = ["Tất cả", *[c.value for c in QaCategory]]
                cat_choice = st.selectbox(
                    "Phạm vi nhóm câu hỏi",
                    options=agent_cat_options,
                    index=_safe_index(agent_cat_options, saved.get("agent.category_filter"), 0),
                    key="agent_cat_filter",
                )
                category_param = None if cat_choice == "Tất cả" else QaCategory(cat_choice)

                limit_val = int(
                    st.number_input(
                        "Giới hạn số câu chạy đợt này (0 = chạy toàn bộ câu chưa chấm)",
                        min_value=0,
                        max_value=500,
                        value=_safe_int(saved.get("agent.limit"), 10, 0, 500),
                        step=10,
                    )
                )
                limit_param = None if limit_val == 0 else limit_val

                agent_settings_to_save.update(
                    {
                        "agent.batch_size": str(batch_size),
                        "agent.min_interval_sec": str(min_interval_sec),
                        "agent.max_retries": str(max_retries),
                        "agent.category_filter": cat_choice,
                        "agent.limit": str(limit_val),
                    }
                )
                self._persist_settings(agent_settings_to_save)

                st.caption(
                    "💡 Hệ thống tự bỏ qua các câu đã được `annotator_id` này chấm trước đó và lưu ngay vào SQLite sau mỗi lô (tự resume nếu dừng giữa chừng)."
                )

                run_clicked = st.button(
                    "🚀 Bắt đầu gán nhãn bằng Agent",
                    type="primary",
                    use_container_width=True,
                    disabled=not bool(model_name),
                )

        if run_clicked:
            progress_bar = st.progress(0.0, text="Đang khởi tạo Agent...")
            log_box = st.empty()
            logs: list[str] = []

            def _on_batch_done(batch_idx: int, total_batches: int, saved: list[QaAnnotation]) -> None:
                """Cập nhật thanh tiến độ và nhật ký sau mỗi lô chấm xong."""
                progress_bar.progress(
                    batch_idx / total_batches if total_batches else 1.0,
                    text=f"Đang chạy lô {batch_idx}/{total_batches}...",
                )
                logs.append(f"Lô {batch_idx}/{total_batches}: đã lưu **{len(saved)}** phiếu vào SQLite.")
                log_box.markdown("\n\n".join(logs[-6:]))

            try:
                uc = self.llm_usecase_factory(
                    provider=provider,
                    model_name=model_name,
                    effort=effort,
                    api_key=api_key,
                    base_url=base_url,
                    annotator_id=annotator_id,
                )
                result: LlmAnnotationRunResult = uc.execute(
                    batch_size=batch_size,
                    min_interval_sec=min_interval_sec,
                    max_retries=max_retries,
                    category=category_param,
                    limit=limit_param,
                    on_batch_done=_on_batch_done,
                )
            except Exception as exc:
                progress_bar.empty()
                st.error(f"Không thể chạy Agent: {exc}")
                return

            progress_bar.progress(1.0, text="Hoàn tất!")
            if result.total_targeted == 0:
                st.info(f"Tất cả câu hỏi trong phạm vi đã được `{result.annotator_id}` chấm rồi.")
                return

            if result.stopped_by_rate_limit:
                st.warning(
                    f"Đã tạm dừng sớm do chạm giới hạn tốc độ / quota. Đã lưu an toàn **{result.saved_count}/{result.total_targeted}** câu — lần sau bấm chạy lại sẽ tự tiếp tục."
                )
            else:
                st.success(
                    f"Hoàn tất! Đã lưu **{result.saved_count}/{result.total_targeted}** phiếu chấm với mã `{result.annotator_id}`."
                )

            m1, m2, m3 = st.columns(3)
            m1.metric("Tổng mục tiêu", result.total_targeted)
            m2.metric("Đã lưu vào DB", result.saved_count)
            m3.metric("Chưa lưu / lỗi", len(result.failed_question_ids))

            if result.status_counts:
                st.markdown("**Phân bổ kết quả chấm:** " + " · ".join(
                    f"`{k}`: **{v}**" for k, v in sorted(result.status_counts.items())
                ))
            if result.failed_question_ids:
                with st.expander(f"Xem danh sách {len(result.failed_question_ids)} câu chưa chấm được"):
                    st.write(", ".join(result.failed_question_ids))

    def run(self) -> None:
        """Dựng toàn bộ giao diện gồm 2 tab: Duyệt thủ công (2 vùng) và Gán nhãn tự động bằng Agent.

        Nơi dùng: Gọi từ `entrypoint/run_annotation_ui.py` khi chạy trong Streamlit runtime.
        """
        st.set_page_config(
            page_title="Duyệt Benchmark QA — Lịch sử Địa lý VN",
            page_icon="🏷️",
            layout="wide",
            initial_sidebar_state="collapsed",
        )
        st.markdown(_CUSTOM_CSS, unsafe_allow_html=True)
        self._init_session_state()

        if st.session_state.get("flash_msg"):
            st.toast(st.session_state["flash_msg"])
            st.session_state["flash_msg"] = None

        tab_manual, tab_overview, tab_agent = st.tabs(
            ["🏷️ Duyệt câu hỏi", "📊 Bảng gán nhãn", "🤖 Gán nhãn bằng Agent"]
        )

        with tab_overview:
            if self.overview_ui is not None:
                self.overview_ui.render(
                    saved_settings=self._get_saved_settings(),
                    persist_settings=self._persist_settings,
                )
            else:
                st.warning("Chưa cấu hình `overview_ui` trong bootstrap.")

        with tab_agent:
            self._render_agent_tab()

        with tab_manual:
            try:
                annotator_type, annotator_id, role, queue = self._render_top_bar()
            except FileNotFoundError as exc:
                st.error(str(exc))
                return

            self._render_manual_workspace(annotator_type, annotator_id, role, queue)

    def _render_manual_workspace(
        self,
        annotator_type: AnnotatorType,
        annotator_id: str,
        role: AnnotationRole,
        queue: AnnotationQueueResult,
    ) -> None:
        """Vẽ thanh chuyển câu và 2 vùng chính (Thông tin | Duyệt) của tab duyệt thủ công.

        Nơi dùng: Gọi bên trong tab `🏷️ Duyệt câu hỏi` của `run()`.
        """
        filtered = queue.filtered_questions
        my_anns = queue.rater_annotations
        if not filtered:
            st.info("Không còn câu hỏi nào khớp bộ lọc hiện tại. Hãy đổi bộ lọc ở thanh phía trên.")
            return

        filtered_ids = [q.question_id for q in filtered]
        selected_qid = st.session_state.get("selected_qid")
        if selected_qid not in filtered_ids:
            selected_qid = filtered_ids[0]
            st.session_state["selected_qid"] = selected_qid
        self._persist_settings({"manual.selected_qid": selected_qid})
        current_idx = filtered_ids.index(selected_qid)

        # Thanh chuyển câu nhỏ gọn
        nav_prev, nav_sel, nav_next = st.columns([1, 6, 1], vertical_alignment="center")
        with nav_prev:
            if st.button("◀ Trước", use_container_width=True, disabled=current_idx == 0):
                st.session_state["selected_qid"] = filtered_ids[current_idx - 1]
                st.rerun()
        with nav_sel:
            q_cat_map = {q.question_id: q.category for q in filtered}
            chosen = st.selectbox(
                "Chọn câu",
                options=filtered_ids,
                index=current_idx,
                format_func=lambda qid: (
                    f"[{filtered_ids.index(qid) + 1}/{len(filtered_ids)}] {qid} · "
                    f"{q_cat_map[qid]}"
                    f"{f' · 🚩{queue.llm_flag_counts[qid]}/{queue.llm_total_counts.get(qid, 3)}' if queue.llm_flag_counts.get(qid, 0) > 0 else ''} · "
                    f"{STATUS_TAG.get(AnnotationStatus(my_anns[qid].status), '') if qid in my_anns else '⏳'}"
                ),
                label_visibility="collapsed",
            )
            if chosen != selected_qid:
                st.session_state["selected_qid"] = chosen
                st.rerun()
        with nav_next:
            if st.button("Tiếp ▶", use_container_width=True, disabled=current_idx >= len(filtered_ids) - 1):
                st.session_state["selected_qid"] = filtered_ids[current_idx + 1]
                st.rerun()

        detail = self.get_detail_uc.execute(selected_qid)
        q = detail.question
        grp = detail.group
        existing_ann = my_anns.get(q.question_id)

        # =====================================================================
        # BỐ CỤC 2 CỘT RỘNG THOÁNG: TRÁI (62% - ĐỌC & SỬA THEO TAB) | PHẢI (38% - CHỐT NHÃN)
        # =====================================================================
        col_info, col_review = st.columns([1.62, 1.0], gap="large")

        # ---------------- CỘT TRÁI: THÔNG TIN CÂU HỎI + SUB-TABS GỌN ----------------
        with col_info:
            with st.container(border=True):
                split_text = str(grp.split) if grp and grp.split else "chưa chia"
                time_text = q.exact_date or (
                    f"{q.from_year} → {q.to_year}"
                    if q.from_year is not None or q.to_year is not None
                    else "Không cố định năm"
                )
                n_llm_flags = queue.llm_flag_counts.get(q.question_id, 0)
                n_llm_total = queue.llm_total_counts.get(q.question_id, 0)
                llm_pill = ""
                if n_llm_flags > 0:
                    llm_pill = f"<span class='meta-pill meta-pill-danger'>🚩 {n_llm_flags}/{n_llm_total} LLM gắn cờ</span>"
                elif n_llm_total > 0:
                    llm_pill = f"<span class='meta-pill meta-pill-ok'>✅ {n_llm_total}/{n_llm_total} LLM đồng thuận</span>"
                pills = (
                    f"<span class='meta-pill meta-pill-accent'>{html.escape(q.question_id)}</span>"
                    f"<span class='meta-pill'>{html.escape(str(q.category))}</span>"
                    f"<span class='meta-pill'>split: {html.escape(split_text)}</span>"
                    f"<span class='meta-pill meta-pill-time'>🕒 {html.escape(time_text)}</span>"
                    f"{llm_pill}"
                )
                st.markdown(pills, unsafe_allow_html=True)
                st.markdown(
                    f"<div class='qa-question-text'>{html.escape(q.question)}</div>",
                    unsafe_allow_html=True,
                )
                ans_html = html.escape(q.reference_answer or "(Chưa có đáp án chuẩn)").replace("\n", "<br>")
                st.markdown(f"<div class='qa-answer-box'>{ans_html}</div>", unsafe_allow_html=True)

                if q.gold_entities:
                    st.caption("**Thực thể:** " + " · ".join(q.gold_entities))
                if q.gold_graph_path:
                    st.caption("**Đường đồ thị:** " + " | ".join(q.gold_graph_path))

                # Hiện gọn lý do các LLM gắn cờ ngay dưới đáp án (chỉ hiện khi có cờ)
                self._render_flagged_summary_banner(detail.annotations)

            sub_ev, sub_edit, sub_ann = st.tabs(
                [
                    f"📄 Bằng chứng ({len(detail.evidences)})",
                    "✏️ Sửa tất cả (1 form)",
                    f"🤖 Phiếu chấm ({len(detail.annotations)})",
                ]
            )
            with sub_ev:
                self._render_evidences_read(detail.evidences)
            with sub_edit:
                self._render_unified_edit_form(
                    q=q,
                    evidences=detail.evidences,
                    annotator_type=annotator_type,
                    annotator_id=annotator_id,
                    role=role,
                    filtered=filtered,
                    current_idx=current_idx,
                )
            with sub_ann:
                self._render_other_annotations(detail.annotations)

        # ---------------- CỘT PHẢI: VÙNG DUYỆT & CHẤM ĐIỂM ----------------
        with col_review:
            st.markdown("<div class='zone-title'>Vùng duyệt & chấm điểm</div>", unsafe_allow_html=True)
            with st.container(border=True):
                # Duyệt nhanh 1 chạm
                q_ok, q_rej = st.columns(2)
                with q_ok:
                    if st.button(
                        "✅ Đạt Gold (2/2/2)",
                        key=f"quick_ok_{q.question_id}",
                        type="primary",
                        use_container_width=True,
                    ):
                        self.save_annotation_uc.execute(
                            question_id=q.question_id,
                            annotator_type=annotator_type,
                            annotator_id=annotator_id,
                            role=role,
                            status=AnnotationStatus.VERIFIED,
                            correctness=AnnotationScore.CORRECT,
                            evidence_sufficiency=AnnotationScore.CORRECT,
                            temporal_correctness=AnnotationScore.CORRECT,
                            notes="",
                        )
                        st.session_state["flash_msg"] = f"✅ Đã duyệt {q.question_id}"
                        self._advance_to_next(filtered, current_idx)
                        st.rerun()
                with q_rej:
                    if st.button(
                        "❌ Loại bỏ",
                        key=f"quick_rej_{q.question_id}",
                        use_container_width=True,
                    ):
                        self.save_annotation_uc.execute(
                            question_id=q.question_id,
                            annotator_type=annotator_type,
                            annotator_id=annotator_id,
                            role=role,
                            status=AnnotationStatus.REJECTED,
                            correctness=AnnotationScore.WRONG,
                            evidence_sufficiency=AnnotationScore.WRONG,
                            temporal_correctness=AnnotationScore.WRONG,
                            notes="Loại nhanh trên giao diện duyệt",
                        )
                        st.session_state["flash_msg"] = f"❌ Đã loại {q.question_id}"
                        self._advance_to_next(filtered, current_idx)
                        st.rerun()

                st.divider()

                # Form chấm chi tiết gọn gàng (radio nằm ngang 1 dòng/tiêu chí)
                status_options = list(AnnotationStatus)
                score_options = [
                    AnnotationScore.CORRECT,
                    AnnotationScore.PARTIAL,
                    AnnotationScore.WRONG,
                ]
                init_status = (
                    AnnotationStatus(existing_ann.status)
                    if existing_ann
                    else AnnotationStatus.VERIFIED
                )
                init_corr = (
                    AnnotationScore(existing_ann.correctness)
                    if existing_ann and existing_ann.correctness is not None
                    else AnnotationScore.CORRECT
                )
                init_ev = (
                    AnnotationScore(existing_ann.evidence_sufficiency)
                    if existing_ann and existing_ann.evidence_sufficiency is not None
                    else AnnotationScore.CORRECT
                )
                init_temp = (
                    AnnotationScore(existing_ann.temporal_correctness)
                    if existing_ann and existing_ann.temporal_correctness is not None
                    else AnnotationScore.CORRECT
                )
                init_notes = existing_ann.notes or "" if existing_ann else ""

                with st.form(key=f"ann_form_{q.question_id}_{annotator_id}_{role}", border=False):
                    status = st.selectbox(
                        "Kết luận",
                        options=status_options,
                        index=status_options.index(init_status),
                        format_func=lambda s: STATUS_LABELS.get(s, str(s)),
                    )
                    correctness = st.radio(
                        "Độ đúng đáp án",
                        options=score_options,
                        index=score_options.index(init_corr),
                        format_func=lambda v: SCORE_SHORT_LABELS[v],
                        horizontal=True,
                    )
                    evidence_sufficiency = st.radio(
                        "Độ đầy đủ bằng chứng",
                        options=score_options,
                        index=score_options.index(init_ev),
                        format_func=lambda v: SCORE_SHORT_LABELS[v],
                        horizontal=True,
                    )
                    temporal_correctness = st.radio(
                        "Độ chuẩn mốc thời gian",
                        options=score_options,
                        index=score_options.index(init_temp),
                        format_func=lambda v: SCORE_SHORT_LABELS[v],
                        horizontal=True,
                    )
                    notes = st.text_area(
                        "Ghi chú",
                        value=init_notes,
                        height=76,
                        placeholder="Ghi ngắn lý do nếu cần sửa hoặc loại...",
                    )

                    b_next, b_save = st.columns([2, 1])
                    save_next = b_next.form_submit_button(
                        "💾 Lưu & Tiếp ▶", type="primary", use_container_width=True
                    )
                    save_only = b_save.form_submit_button("Lưu", use_container_width=True)

                    if save_only or save_next:
                        self.save_annotation_uc.execute(
                            question_id=q.question_id,
                            annotator_type=annotator_type,
                            annotator_id=annotator_id,
                            role=role,
                            status=status,
                            correctness=correctness,
                            evidence_sufficiency=evidence_sufficiency,
                            temporal_correctness=temporal_correctness,
                            notes=notes,
                        )
                        st.session_state["flash_msg"] = f"💾 Đã lưu {q.question_id}"
                        if save_next:
                            self._advance_to_next(filtered, current_idx)
                        st.rerun()

                if existing_ann and existing_ann.annotation_id is not None:
                    if st.button(
                        "🗑️ Xóa phiếu chấm của tôi",
                        key=f"del_ann_{existing_ann.annotation_id}",
                        use_container_width=True,
                    ):
                        self.delete_annotation_uc.execute(existing_ann.annotation_id)
                        st.session_state["flash_msg"] = f"🗑️ Đã xóa phiếu chấm của {q.question_id}"
                        st.rerun()
