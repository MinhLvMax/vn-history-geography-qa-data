"""Giao diện dùng 1 lần để đối chiếu Bản gốc (SQLite) vs. Bản đề xuất (JSON nháp) cho 101 câu xung đột LLM.

Chỉ ghi thay đổi vào `qa_question`, `qa_evidence` và `qa_annotation` (nhãn `human`) khi người dùng chủ động
bấm nút duyệt (`✅ Áp bản sửa & Duyệt Gold` hoặc `🔒 Giữ bản gốc & Duyệt Gold`).
"""

from __future__ import annotations

import html
import json
from pathlib import Path
import re
from typing import Any

import streamlit as st

from config import REPORTS_DIR

from p10_annotation.repositories import (
    AnnotationRole,
    AnnotationScore,
    AnnotationStatus,
    AnnotatorType,
    PageRepository,
    QaAnnotation,
    QaCategory,
    QaQuestion,
)
from p10_annotation.usecase import (
    DeleteEvidenceUseCase,
    GetQuestionDetailUseCase,
    LoadUiSettingsUseCase,
    SaveAnnotationUseCase,
    SaveEvidenceUseCase,
    SaveUiSettingsUseCase,
    UpdateQuestionUseCase,
)

FROZEN_QIDS_SETTING_KEY = "conflict_review.frozen_qids"
PROPOSALS_PATH = REPORTS_DIR / "conflict_proposals.json"
ROUND1_SNAPSHOT_PATH = REPORTS_DIR / "round1_snapshot.json"

_CONFLICT_CSS = """
<style>
    .block-container {
        padding-top: 2.8rem;
        padding-bottom: 1.2rem;
        max-width: 1540px;
    }
    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none;
    }
    .pill {
        display: inline-block;
        padding: 2px 10px;
        margin-right: 6px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: #f1f5f9;
        color: #334155;
        border: 1px solid #e2e8f0;
    }
    .pill-id { background: #eef2ff; color: #3730a3; border-color: #c7d2fe; }
    .pill-flag { background: #fee2e2; color: #991b1b; border-color: #fca5a5; }
    .pill-edit { background: #dcfce7; color: #166534; border-color: #86efac; }
    .pill-keep { background: #e0f2fe; color: #075985; border-color: #7dd3fc; }
    .box-old {
        background: #fff7ed;
        border-left: 4px solid #f97316;
        padding: 10px 14px;
        border-radius: 0 8px 8px 0;
        font-size: 0.94rem;
        line-height: 1.55;
        color: #431407;
        margin-bottom: 8px;
    }
    .box-new {
        background: #f0fdf4;
        border-left: 4px solid #16a34a;
        padding: 10px 14px;
        border-radius: 0 8px 8px 0;
        font-size: 0.94rem;
        line-height: 1.55;
        color: #14532d;
        margin-bottom: 8px;
    }
    .box-neutral {
        background: #f8fafc;
        border-left: 3px solid #94a3b8;
        padding: 10px 14px;
        border-radius: 0 8px 8px 0;
        font-size: 0.94rem;
        line-height: 1.55;
        color: #1e293b;
        margin-bottom: 8px;
    }
    .box-flag {
        background: #fef2f2;
        border-left: 4px solid #dc2626;
        padding: 8px 12px;
        border-radius: 0 6px 6px 0;
        font-size: 0.87rem;
        line-height: 1.5;
        color: #7f1d1d;
        margin-bottom: 6px;
    }
    .box-rationale {
        background: #eff6ff;
        border-left: 4px solid #2563eb;
        padding: 9px 13px;
        border-radius: 0 6px 6px 0;
        font-size: 0.89rem;
        line-height: 1.5;
        color: #1e3a8a;
        margin-bottom: 10px;
    }
    .col-hdr {
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #64748b;
        margin-bottom: 8px;
    }
</style>
"""


def _highlight_quote(page_text: str, quote: str) -> str:
    """Tô vàng đoạn `quote` trong toàn văn trang sách (bỏ qua khác biệt xuống dòng OCR).

    Nơi dùng: Gọi khi người dùng bấm mở xem toàn văn trang sách ở cột đề xuất.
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


def _load_proposals(proposals_path: Path = PROPOSALS_PATH) -> dict[str, dict[str, Any]]:
    """Đọc tệp nháp `conflict_proposals.json` thành dict `{question_id: proposal}`.

    Nơi dùng: Gọi trong `ConflictReviewUI.run()`.
    """
    if not proposals_path.exists():
        return {}
    raw = json.loads(proposals_path.read_text(encoding="utf-8"))
    if isinstance(raw, dict) and "proposals" in raw:
        items = raw["proposals"]
    elif isinstance(raw, list):
        items = raw
    else:
        return {}
    return {str(item["question_id"]): item for item in items if isinstance(item, dict) and item.get("question_id")}


def _format_time_scope(from_year: int | None, to_year: int | None, exact_date: str | None) -> str:
    """Định dạng ngắn gọn mốc thời gian để so sánh Bản gốc vs. Bản đề xuất.

    Nơi dùng: Gọi trong `ConflictReviewUI._render_diff_columns()`.
    """
    if exact_date:
        return f"exact_date={exact_date} ({from_year}→{to_year})"
    if from_year is not None or to_year is not None:
        return f"{from_year} → {to_year}"
    return "Không cố định năm"


class ConflictReviewUI:
    """Giao diện đối chiếu Bản hiện tại (SQLite) vs. Đề xuất (JSON nháp) và áp dụng vào DB bằng 1 chạm."""

    def __init__(
        self,
        get_detail_uc: GetQuestionDetailUseCase,
        update_question_uc: UpdateQuestionUseCase,
        save_evidence_uc: SaveEvidenceUseCase,
        delete_evidence_uc: DeleteEvidenceUseCase,
        save_annotation_uc: SaveAnnotationUseCase,
        load_ui_settings_uc: LoadUiSettingsUseCase,
        save_ui_settings_uc: SaveUiSettingsUseCase,
        page_repo: PageRepository,
        proposals_path: Path = PROPOSALS_PATH,
    ) -> None:
        """Nhận các UseCase và `PageRepository` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_conflict_review_ui()`.
        """
        self._get_detail_uc = get_detail_uc
        self._update_question_uc = update_question_uc
        self._save_evidence_uc = save_evidence_uc
        self._delete_evidence_uc = delete_evidence_uc
        self._save_annotation_uc = save_annotation_uc
        self._load_ui_settings_uc = load_ui_settings_uc
        self._save_ui_settings_uc = save_ui_settings_uc
        self._page_repo = page_repo
        self._proposals_path = proposals_path

    def _get_frozen_qids(self, proposals: dict[str, dict[str, Any]]) -> list[str]:
        """Lấy danh sách 101 mã câu xung đột đã đóng băng trong `ui_setting` (fallback sang khóa của `proposals`).

        Nơi dùng: Gọi ở đầu `run()`.
        """
        settings = self._load_ui_settings_uc.execute()
        raw_frozen = settings.get(FROZEN_QIDS_SETTING_KEY)
        if raw_frozen:
            try:
                parsed = json.loads(raw_frozen)
                if isinstance(parsed, list) and parsed:
                    return [str(x) for x in parsed]
            except (TypeError, ValueError):
                pass
        return list(proposals.keys())

    @staticmethod
    def _count_llm_flags(annotations: list[QaAnnotation]) -> int:
        """Đếm số phiếu LLM gắn cờ cần xem lại của một câu hỏi.

        Nơi dùng: Gọi trong `run()` để hiển thị huy hiệu `🚩 X/3`.
        """
        return sum(
            1
            for a in annotations
            if a.annotator_type == AnnotatorType.LLM
            and (
                a.status != AnnotationStatus.VERIFIED
                or a.correctness != AnnotationScore.CORRECT
                or a.evidence_sufficiency != AnnotationScore.CORRECT
                or a.temporal_correctness != AnnotationScore.CORRECT
            )
        )

    @staticmethod
    def _get_human_annotation(annotations: list[QaAnnotation], annotator_id: str) -> QaAnnotation | None:
        """Tìm phiếu chấm của người duyệt hiện tại trong danh sách phiếu của câu hỏi.

        Nơi dùng: Gọi trong `run()` để tính tiến độ duyệt.
        """
        for a in annotations:
            if a.annotator_type == AnnotatorType.HUMAN and a.annotator_id == annotator_id:
                return a
        return None

    def _apply_proposal_to_db(
        self,
        cur_q: QaQuestion,
        cur_evs: list[Any],
        proposal: dict[str, Any],
    ) -> None:
        """Áp dụng bản đề xuất từ `conflict_proposals.json` vào `qa_question` và `qa_evidence` trong SQLite.

        Mục đích: Chỉ ghi vào CSDL khi người dùng bấm nút `✅ Áp bản sửa & Duyệt Gold`.
        Nơi dùng: Gọi trong `run()` khi người dùng đồng ý bản đề xuất.
        """
        new_q = proposal.get("question", cur_q.question)
        new_a = proposal.get("reference_answer", cur_q.reference_answer or "")
        new_fy = proposal.get("from_year", cur_q.from_year)
        new_ty = proposal.get("to_year", cur_q.to_year)
        new_dt = proposal.get("exact_date", cur_q.exact_date)

        self._update_question_uc.execute(
            question_id=cur_q.question_id,
            question_text=str(new_q),
            reference_answer=str(new_a),
            category=QaCategory(cur_q.category),
            from_year="" if new_fy is None else str(new_fy),
            to_year="" if new_ty is None else str(new_ty),
            exact_date="" if new_dt is None else str(new_dt),
            gold_entities="\n".join(cur_q.gold_entities),
            gold_graph_path="\n".join(cur_q.gold_graph_path),
        )

        prop_evs = proposal.get("evidences")
        if isinstance(prop_evs, list) and prop_evs:
            # Kiểm tra thay đổi bằng chứng trước khi ghi đè
            old_sig = [(e.evidence.page_id, e.evidence.external_source, e.evidence.quote) for e in cur_evs]
            new_sig = [(e.get("page_id") or None, e.get("external_source") or None, e.get("quote") or "") for e in prop_evs]
            if old_sig != new_sig:
                for item in cur_evs:
                    if item.evidence.evidence_id is not None:
                        self._delete_evidence_uc.execute(item.evidence.evidence_id)
                for idx, pev in enumerate(prop_evs, start=1):
                    pid = (pev.get("page_id") or "").strip() or None
                    ext = (pev.get("external_source") or "").strip() or None
                    self._save_evidence_uc.execute(
                        question_id=cur_q.question_id,
                        quote=str(pev.get("quote") or ""),
                        source_kind="book" if pid else "external",
                        page_id=pid,
                        external_source=ext,
                        evidence_order=idx,
                        evidence_id=None,
                    )

    def run(self) -> None:
        """Dựng giao diện đối chiếu Bản hiện tại (SQLite) vs. Bản đề xuất (JSON nháp) và chốt Gold 1 chạm.

        Nơi dùng: Gọi từ `entrypoint/run_conflict_review_ui.py`.
        """
        st.set_page_config(
            page_title="Duyệt đề xuất sửa 101 câu xung đột",
            page_icon="⚡",
            layout="wide",
            initial_sidebar_state="collapsed",
        )
        st.markdown(_CONFLICT_CSS, unsafe_allow_html=True)

        if st.session_state.get("cr_flash"):
            st.toast(st.session_state["cr_flash"])
            st.session_state["cr_flash"] = None

        proposals = _load_proposals(self._proposals_path)
        settings = self._load_ui_settings_uc.execute()
        annotator_id = settings.get("manual.annotator_id") or "minh"
        frozen_qids = self._get_frozen_qids(proposals)

        if not frozen_qids:
            st.warning("Chưa có danh sách câu xung đột đóng băng trong `ui_setting`.")
            return

        items_meta: list[dict[str, Any]] = []
        done_count = 0
        edit_proposal_count = 0
        for qid in frozen_qids:
            detail = self._get_detail_uc.execute(qid)
            human_ann = self._get_human_annotation(detail.annotations, annotator_id)
            prop = proposals.get(qid)
            action = (prop or {}).get("action", "missing")
            if human_ann is not None:
                done_count += 1
            if action == "edit":
                edit_proposal_count += 1
            items_meta.append(
                {
                    "qid": qid,
                    "detail": detail,
                    "human_ann": human_ann,
                    "proposal": prop,
                    "action": action,
                    "flags": self._count_llm_flags(detail.annotations),
                }
            )

        # Hàng tiêu đề + tiến độ + bộ lọc
        h1, h2, h3 = st.columns([3.2, 2.8, 2.0], vertical_alignment="center")
        with h1:
            st.markdown(
                f"### ⚡ Duyệt đề xuất 101 câu xung đột "
                f"<span style='font-size:0.82rem; color:#64748b; font-weight:400;'>· Người duyệt: {html.escape(annotator_id)}</span>",
                unsafe_allow_html=True,
            )
        with h2:
            pct = int(round(done_count / len(frozen_qids) * 100)) if frozen_qids else 100
            st.caption(
                f"Đã duyệt: **{done_count}/{len(frozen_qids)}** ({pct}%) · "
                f"Đề xuất sửa: **{edit_proposal_count}** · Đề xuất giữ nguyên: **{len(proposals) - edit_proposal_count}**"
            )
            st.progress(done_count / len(frozen_qids) if frozen_qids else 1.0)
        with h3:
            mode_filter = st.selectbox(
                "Lọc hàng đợi",
                options=["Chưa duyệt", "Chỉ câu đề xuất sửa (chưa duyệt)", "Chỉ câu giữ nguyên (chưa duyệt)", "Tất cả 101 câu", "Đã duyệt"],
                index=0,
                label_visibility="collapsed",
            )

        visible = [
            it
            for it in items_meta
            if (mode_filter == "Chưa duyệt" and it["human_ann"] is None)
            or (mode_filter == "Chỉ câu đề xuất sửa (chưa duyệt)" and it["human_ann"] is None and it["action"] == "edit")
            or (mode_filter == "Chỉ câu giữ nguyên (chưa duyệt)" and it["human_ann"] is None and it["action"] == "keep")
            or (mode_filter == "Đã duyệt" and it["human_ann"] is not None)
            or (mode_filter == "Tất cả 101 câu")
        ]

        if not visible:
            st.success("🎉 Đã duyệt xong toàn bộ câu trong bộ lọc hiện tại!")
            return

        visible_qids = [it["qid"] for it in visible]
        cur_qid = st.session_state.get("cr_qid")
        if cur_qid not in visible_qids:
            cur_qid = visible_qids[0]
            st.session_state["cr_qid"] = cur_qid
        cur_idx = visible_qids.index(cur_qid)
        cur_item = visible[cur_idx]
        cur_prop = cur_item["proposal"]

        def _jump_next() -> None:
            """Chuyển sang câu kế tiếp trong hàng đợi đang hiển thị."""
            if cur_idx + 1 < len(visible_qids):
                st.session_state["cr_qid"] = visible_qids[cur_idx + 1]
            elif len(visible_qids) > 1:
                st.session_state["cr_qid"] = visible_qids[0]

        # Thanh điều hướng + nút duyệt 1 chạm
        n_prev, n_sel, n_next, b_apply, b_keep, b_rej = st.columns(
            [0.65, 3.1, 0.65, 2.2, 1.85, 0.85], vertical_alignment="center"
        )
        with n_prev:
            if st.button("◀", use_container_width=True, disabled=cur_idx == 0):
                st.session_state["cr_qid"] = visible_qids[cur_idx - 1]
                st.rerun()
        with n_sel:
            meta_by_qid = {it["qid"]: it for it in visible}
            chosen = st.selectbox(
                "Chọn câu",
                options=visible_qids,
                index=cur_idx,
                label_visibility="collapsed",
                format_func=lambda qid: (
                    f"[{visible_qids.index(qid) + 1}/{len(visible_qids)}] {qid} · "
                    f"{meta_by_qid[qid]['detail'].question.category} · "
                    f"🚩{meta_by_qid[qid]['flags']}/3 · "
                    f"{'✏️ Đề xuất sửa' if meta_by_qid[qid]['action'] == 'edit' else ('🔒 Giữ nguyên' if meta_by_qid[qid]['action'] == 'keep' else '⏳')}"
                    f"{' · ✅' if meta_by_qid[qid]['human_ann'] is not None else ''}"
                ),
            )
            if chosen != cur_qid:
                st.session_state["cr_qid"] = chosen
                st.rerun()
        with n_next:
            if st.button("▶", use_container_width=True, disabled=cur_idx >= len(visible_qids) - 1):
                st.session_state["cr_qid"] = visible_qids[cur_idx + 1]
                st.rerun()
        with b_apply:
            apply_label = (
                "✅ Áp bản sửa & Duyệt Gold ▶"
                if cur_prop and cur_prop.get("action") == "edit"
                else "✅ Chấp nhận & Duyệt Gold ▶"
            )
            if st.button(apply_label, type="primary", use_container_width=True, disabled=cur_prop is None):
                try:
                    if cur_prop and cur_prop.get("action") == "edit":
                        self._apply_proposal_to_db(cur_item["detail"].question, cur_item["detail"].evidences, cur_prop)
                    note = (cur_prop or {}).get("rationale") or "Đã duyệt bản đề xuất & xác nhận Gold"
                    self._save_annotation_uc.execute(
                        question_id=cur_qid,
                        annotator_type=AnnotatorType.HUMAN,
                        annotator_id=annotator_id,
                        role=AnnotationRole.ANNOTATOR,
                        status=AnnotationStatus.VERIFIED,
                        correctness=AnnotationScore.CORRECT,
                        evidence_sufficiency=AnnotationScore.CORRECT,
                        temporal_correctness=AnnotationScore.CORRECT,
                        notes=note,
                    )
                    st.session_state["cr_flash"] = f"✅ Đã áp & duyệt Gold {cur_qid}"
                    _jump_next()
                    st.rerun()
                except Exception as exc:
                    st.error(f"Lỗi khi áp dụng đề xuất: {exc}")
        with b_keep:
            if st.button("🔒 Giữ gốc & Duyệt Gold", use_container_width=True):
                self._save_annotation_uc.execute(
                    question_id=cur_qid,
                    annotator_type=AnnotatorType.HUMAN,
                    annotator_id=annotator_id,
                    role=AnnotationRole.ANNOTATOR,
                    status=AnnotationStatus.VERIFIED,
                    correctness=AnnotationScore.CORRECT,
                    evidence_sufficiency=AnnotationScore.CORRECT,
                    temporal_correctness=AnnotationScore.CORRECT,
                    notes="Giữ nguyên bản gốc và xác nhận Gold",
                )
                st.session_state["cr_flash"] = f"🔒 Đã giữ bản gốc & duyệt Gold {cur_qid}"
                _jump_next()
                st.rerun()
        with b_rej:
            if st.button("❌ Loại", use_container_width=True):
                self._save_annotation_uc.execute(
                    question_id=cur_qid,
                    annotator_type=AnnotatorType.HUMAN,
                    annotator_id=annotator_id,
                    role=AnnotationRole.ANNOTATOR,
                    status=AnnotationStatus.REJECTED,
                    correctness=AnnotationScore.WRONG,
                    evidence_sufficiency=AnnotationScore.WRONG,
                    temporal_correctness=AnnotationScore.WRONG,
                    notes="Loại bỏ khi duyệt xung đột",
                )
                st.session_state["cr_flash"] = f"❌ Đã loại {cur_qid}"
                _jump_next()
                st.rerun()

        self._render_diff_columns(cur_item=cur_item)

    def _render_diff_columns(self, cur_item: dict[str, Any]) -> None:
        """Vẽ 2 cột so sánh trực diện: Trái (SQLite gốc + Cờ LLM) vs. Phải (Đề xuất từ JSON nháp).

        Nơi dùng: Gọi ở cuối `run()`.
        """
        detail = cur_item["detail"]
        cur_q: QaQuestion = detail.question
        cur_evs = detail.evidences
        prop: dict[str, Any] | None = cur_item["proposal"]
        action: str = cur_item["action"]

        action_badge = (
            "<span class='pill pill-edit'>✏️ ĐỀ XUẤT SỬA</span>"
            if action == "edit"
            else (
                "<span class='pill pill-keep'>🔒 ĐỀ XUẤT GIỮ NGUYÊN BẢN GỐC</span>"
                if action == "keep"
                else "<span class='pill'>⏳ Chưa có đề xuất</span>"
            )
        )
        st.markdown(
            f"<span class='pill pill-id'>{html.escape(cur_q.question_id)}</span>"
            f"<span class='pill'>{html.escape(str(cur_q.category))}</span>"
            f"<span class='pill pill-flag'>🚩 {cur_item['flags']}/3 LLM gắn cờ</span>"
            f"{action_badge}",
            unsafe_allow_html=True,
        )

        col_old, col_new = st.columns(2, gap="large")

        with col_old:
            st.markdown("<div class='col-hdr'>1. Bản hiện tại trong SQLite & Lý do LLM gắn cờ</div>", unsafe_allow_html=True)
            with st.container(border=True):
                cur_time = _format_time_scope(cur_q.from_year, cur_q.to_year, cur_q.exact_date)
                q_diff = bool(prop and prop.get("question", cur_q.question) != cur_q.question)
                a_diff = bool(prop and prop.get("reference_answer", cur_q.reference_answer) != (cur_q.reference_answer or ""))
                prop_time = (
                    _format_time_scope(prop.get("from_year"), prop.get("to_year"), prop.get("exact_date"))
                    if prop
                    else cur_time
                )
                t_diff = bool(prop and prop_time != cur_time)

                st.caption(f"Mốc thời gian hiện tại: `{cur_time}`")
                st.markdown(
                    f"<div class='{'box-old' if q_diff else 'box-neutral'}'><strong>Câu hỏi hiện tại:</strong><br>{html.escape(cur_q.question)}</div>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<div class='{'box-old' if a_diff else 'box-neutral'}'><strong>Đáp án hiện tại:</strong><br>{html.escape(cur_q.reference_answer or '')}</div>",
                    unsafe_allow_html=True,
                )
                if t_diff:
                    st.markdown(
                        f"<div class='box-old'><strong>Mốc thời gian hiện tại:</strong> {html.escape(cur_time)}</div>",
                        unsafe_allow_html=True,
                    )
                for item in cur_evs:
                    ev = item.evidence
                    src = ev.page_id or ev.external_source or "Nguồn ngoài"
                    st.markdown(
                        f"<div class='box-neutral'><strong>Bằng chứng #{ev.evidence_order} ({html.escape(str(src))}):</strong><br>{html.escape(ev.quote)}</div>",
                        unsafe_allow_html=True,
                    )

                flagged_anns = [
                    a
                    for a in detail.annotations
                    if a.annotator_type == AnnotatorType.LLM
                    and (
                        a.status != AnnotationStatus.VERIFIED
                        or a.correctness != AnnotationScore.CORRECT
                        or a.evidence_sufficiency != AnnotationScore.CORRECT
                        or a.temporal_correctness != AnnotationScore.CORRECT
                    )
                ]
                if flagged_anns:
                    st.markdown("**🚩 Lý do các LLM gắn cờ:**")
                    for a in flagged_anns:
                        sc = f"{a.correctness}/{a.evidence_sufficiency}/{a.temporal_correctness}"
                        st.markdown(
                            f"<div class='box-flag'><strong>{html.escape(a.annotator_id)} ({sc}):</strong> "
                            f"{html.escape(a.notes or '')}</div>",
                            unsafe_allow_html=True,
                        )

        with col_new:
            st.markdown("<div class='col-hdr'>2. Bản đề xuất (từ conflict_proposals.json)</div>", unsafe_allow_html=True)
            with st.container(border=True):
                if prop is None:
                    st.info("Chưa có đề xuất cho câu hỏi này trong `exports/reports/conflict_proposals.json`.")
                    return

                rationale = prop.get("rationale") or ""
                if rationale:
                    st.markdown(
                        f"<div class='box-rationale'><strong>💡 Phân tích & đề xuất:</strong> {html.escape(rationale)}</div>",
                        unsafe_allow_html=True,
                    )

                new_q = prop.get("question", cur_q.question)
                new_a = prop.get("reference_answer", cur_q.reference_answer or "")
                new_time = _format_time_scope(prop.get("from_year"), prop.get("to_year"), prop.get("exact_date"))
                cur_time = _format_time_scope(cur_q.from_year, cur_q.to_year, cur_q.exact_date)

                st.caption(f"Mốc thời gian đề xuất: `{new_time}`")
                st.markdown(
                    f"<div class='{'box-new' if new_q != cur_q.question else 'box-neutral'}'><strong>Câu hỏi đề xuất:</strong><br>{html.escape(str(new_q))}</div>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<div class='{'box-new' if new_a != (cur_q.reference_answer or '') else 'box-neutral'}'><strong>Đáp án đề xuất:</strong><br>{html.escape(str(new_a))}</div>",
                    unsafe_allow_html=True,
                )
                if new_time != cur_time:
                    st.markdown(
                        f"<div class='box-new'><strong>Mốc thời gian mới:</strong> {html.escape(new_time)}</div>",
                        unsafe_allow_html=True,
                    )

                cur_ev_sigs = {(e.evidence.page_id, e.evidence.external_source, e.evidence.quote) for e in cur_evs}
                prop_evs = prop.get("evidences") or [
                    {
                        "page_id": e.evidence.page_id,
                        "external_source": e.evidence.external_source,
                        "quote": e.evidence.quote,
                    }
                    for e in cur_evs
                ]
                for idx, pev in enumerate(prop_evs, start=1):
                    pid = pev.get("page_id") or None
                    ext = pev.get("external_source") or None
                    quote = str(pev.get("quote") or "")
                    ev_changed = (pid, ext, quote) not in cur_ev_sigs
                    src = pid or ext or "Nguồn ngoài"
                    st.markdown(
                        f"<div class='{'box-new' if ev_changed else 'box-neutral'}'><strong>Bằng chứng đề xuất #{idx} ({html.escape(str(src))}):</strong><br>{html.escape(quote)}</div>",
                        unsafe_allow_html=True,
                    )
                    if pid:
                        page = self._page_repo.get(pid)
                        if page is not None:
                            with st.expander(f"📖 Xem toàn văn trang sách ({pid})"):
                                st.markdown(
                                    f"<div style='max-height:260px; overflow-y:auto; font-size:0.88rem; line-height:1.6;'>"
                                    f"{_highlight_quote(page.text, quote)}</div>",
                                    unsafe_allow_html=True,
                                )
