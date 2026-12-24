"""Trang giao diện trình bày, thống kê và tra cứu toàn bộ dữ liệu trong bảng `qa_annotation`."""

from __future__ import annotations

import csv
import html
import io
from typing import Any, Callable

import streamlit as st

from p10_annotation.repositories import AnnotationStatus, AnnotatorType, QaCategory
from p10_annotation.usecase import (
    AnnotationRecordView,
    AnnotationsOverviewResult,
    ListAnnotationsOverviewUseCase,
)

OVERVIEW_STATUS_TAG: dict[str, str] = {
    AnnotationStatus.VERIFIED.value: "✅ verified",
    AnnotationStatus.NEEDS_REVISION.value: "✏️ needs_revision",
    AnnotationStatus.REJECTED.value: "❌ rejected",
    AnnotationStatus.ADJUDICATION_REQUIRED.value: "⚖️ adjudication",
}


def _safe_index(options: list[Any], value: Any, default: int = 0) -> int:
    """Tìm vị trí của `value` trong `options`, trả `default` nếu không tồn tại.

    Nơi dùng: Khôi phục chỉ số `index` an toàn cho các bộ lọc `st.selectbox` trên trang bảng gán nhãn.
    """
    try:
        return options.index(value)
    except ValueError:
        return default


def _build_csv_bytes(rows: list[AnnotationRecordView]) -> bytes:
    """Chuyển danh sách phiếu chấm đang lọc sang nội dung CSV mã hóa UTF-8 BOM để mở chuẩn trên Excel.

    Nơi dùng: Gọi trong `AnnotationOverviewUI.render()` cho nút tải file CSV.
    """
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        [
            "annotation_id",
            "question_id",
            "category",
            "annotator_type",
            "annotator_id",
            "role",
            "status",
            "correctness",
            "evidence_sufficiency",
            "temporal_correctness",
            "has_disagreement",
            "notes",
            "created_at",
        ]
    )
    for item in rows:
        ann = item.annotation
        writer.writerow(
            [
                ann.annotation_id or "",
                ann.question_id,
                str(item.question.category) if item.question else "",
                str(ann.annotator_type),
                ann.annotator_id,
                str(ann.role),
                str(ann.status),
                "" if ann.correctness is None else int(ann.correctness),
                "" if ann.evidence_sufficiency is None else int(ann.evidence_sufficiency),
                "" if ann.temporal_correctness is None else int(ann.temporal_correctness),
                "yes" if item.has_disagreement else "no",
                ann.notes or "",
                ann.created_at.strftime("%Y-%m-%d %H:%M:%S") if ann.created_at else "",
            ]
        )
    return buffer.getvalue().encode("utf-8-sig")


class AnnotationOverviewUI:
    """Giao diện trình bày tổng quan, lọc và đối chiếu dữ liệu bảng `qa_annotation`."""

    def __init__(
        self,
        list_overview_uc: ListAnnotationsOverviewUseCase,
    ) -> None:
        """Nhận `ListAnnotationsOverviewUseCase` qua Dependency Injection.

        Nơi dùng: Khởi tạo trong `composition.bootstrap.build_annotation_ui()` và truyền vào `AnnotationUI`.
        """
        self._list_overview_uc = list_overview_uc

    def render(
        self,
        saved_settings: dict[str, str] | None = None,
        persist_settings: Callable[[dict[str, str]], None] | None = None,
    ) -> None:
        """Vẽ toàn bộ trang trình bày bảng `qa_annotation` gồm KPI, thống kê nguồn chấm, bảng lọc và đối chiếu câu.

        Nơi dùng: Gọi trong tab `📊 Bảng gán nhãn` của `AnnotationUI.run()`.
        """
        saved = saved_settings or {}

        # Nạp trước để lấy danh sách nguồn chấm hiện có và KPI tổng quát
        base_overview = self._list_overview_uc.execute()
        if base_overview.total_annotations == 0:
            st.info("Bảng `qa_annotation` hiện chưa có phiếu chấm nào. Hãy duyệt thủ công hoặc chạy Agent ở các tab bên cạnh.")
            return

        # 1. Hàng chỉ số tổng quan (KPI)
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Tổng số phiếu chấm", f"{base_overview.total_annotations:,}")
        k2.metric("Số câu đã có phiếu", f"{base_overview.total_questions_covered:,}")
        k3.metric("Số nguồn chấm", len(base_overview.rater_summaries))
        k4.metric("Câu có bất đồng kết luận", f"{base_overview.disagreement_question_count:,}")

        # 2. Bảng tổng hợp theo từng nguồn chấm (người / LLM)
        st.markdown("<div class='zone-title'>Tổng hợp theo từng nguồn chấm (annotator)</div>", unsafe_allow_html=True)
        summary_rows = [
            {
                "Loại": r.annotator_type,
                "Nguồn chấm (annotator_id)": r.annotator_id,
                "Vai trò": r.role,
                "Tổng phiếu": r.total,
                "✅ Verified": r.verified,
                "✏️ Cần sửa": r.needs_revision,
                "❌ Loại bỏ": r.rejected,
                "⚖️ Phân xử": r.adjudication_required,
                "Tỷ lệ đạt (%)": round((r.verified / r.total) * 100, 1) if r.total else 0.0,
                "TB Đáp án": r.avg_correctness,
                "TB Bằng chứng": r.avg_evidence,
                "TB Thời gian": r.avg_temporal,
            }
            for r in base_overview.rater_summaries
        ]
        st.dataframe(summary_rows, use_container_width=True, hide_index=True)

        # 3. Thanh bộ lọc chi tiết cho bảng `qa_annotation`
        st.markdown("<div class='zone-title'>Tra cứu chi tiết bảng qa_annotation</div>", unsafe_allow_html=True)
        annotator_options = ["Tất cả", *base_overview.available_annotators]
        type_options = ["Tất cả", *[t.value for t in AnnotatorType]]
        status_options = ["Tất cả", *[s.value for s in AnnotationStatus]]
        category_options = ["Tất cả", *[c.value for c in QaCategory]]

        with st.container(border=True):
            c1, c2, c3, c4 = st.columns([2.4, 1.2, 1.6, 2.0])
            with c1:
                annotator_id_filter = st.selectbox(
                    "Nguồn chấm (annotator_id)",
                    options=annotator_options,
                    index=_safe_index(annotator_options, saved.get("overview.annotator_id"), 0),
                    key="ov_annotator_id",
                )
            with c2:
                annotator_type_filter = st.selectbox(
                    "Loại",
                    options=type_options,
                    index=_safe_index(type_options, saved.get("overview.annotator_type"), 0),
                    key="ov_annotator_type",
                )
            with c3:
                status_filter = st.selectbox(
                    "Trạng thái",
                    options=status_options,
                    index=_safe_index(status_options, saved.get("overview.status"), 0),
                    key="ov_status",
                )
            with c4:
                category_filter = st.selectbox(
                    "Nhóm câu hỏi",
                    options=category_options,
                    index=_safe_index(category_options, saved.get("overview.category"), 0),
                    key="ov_category",
                )

            b1, b2 = st.columns([3.5, 2.0], vertical_alignment="bottom")
            with b1:
                keyword = st.text_input(
                    "Tìm theo mã câu, nội dung câu hỏi hoặc ghi chú nhận xét",
                    placeholder="vd: qa_0126, Bắc Giang, thiếu bằng chứng...",
                    key="ov_keyword",
                )
            with b2:
                only_disagreement = st.checkbox(
                    "Chỉ hiện các câu có bất đồng giữa các nguồn chấm",
                    value=saved.get("overview.only_disagreement") == "true",
                    key="ov_only_disagreement",
                )

        if persist_settings is not None:
            persist_settings(
                {
                    "overview.annotator_id": annotator_id_filter,
                    "overview.annotator_type": annotator_type_filter,
                    "overview.status": status_filter,
                    "overview.category": category_filter,
                    "overview.only_disagreement": "true" if only_disagreement else "false",
                }
            )

        overview: AnnotationsOverviewResult = self._list_overview_uc.execute(
            annotator_type_filter=annotator_type_filter,
            annotator_id_filter=annotator_id_filter,
            status_filter=status_filter,
            category_filter=category_filter,
            only_disagreement=only_disagreement,
            keyword=keyword,
        )

        # 4. Thanh kết quả lọc + nút xuất CSV
        h_left, h_right = st.columns([4, 1.5], vertical_alignment="center")
        unique_qids = list(dict.fromkeys(item.annotation.question_id for item in overview.filtered_rows))
        with h_left:
            st.caption(
                f"Đang hiển thị **{len(overview.filtered_rows):,}** phiếu chấm "
                f"trên **{len(unique_qids):,}** câu hỏi."
            )
        with h_right:
            st.download_button(
                "📥 Tải CSV bảng lọc",
                data=_build_csv_bytes(overview.filtered_rows),
                file_name="qa_annotations_filtered.csv",
                mime="text/csv",
                use_container_width=True,
                disabled=not overview.filtered_rows,
            )

        if not overview.filtered_rows:
            st.info("Không có phiếu chấm nào khớp bộ lọc hiện tại.")
            return

        # 5. Bảng dữ liệu chi tiết
        detail_rows = [
            {
                "ID": item.annotation.annotation_id,
                "Mã câu": item.annotation.question_id,
                "Nhóm": str(item.question.category) if item.question else "",
                "Loại": str(item.annotation.annotator_type),
                "Nguồn chấm": item.annotation.annotator_id,
                "Trạng thái": OVERVIEW_STATUS_TAG.get(str(item.annotation.status), str(item.annotation.status)),
                "Đáp án": None if item.annotation.correctness is None else int(item.annotation.correctness),
                "Bằng chứng": (
                    None
                    if item.annotation.evidence_sufficiency is None
                    else int(item.annotation.evidence_sufficiency)
                ),
                "Thời gian": (
                    None
                    if item.annotation.temporal_correctness is None
                    else int(item.annotation.temporal_correctness)
                ),
                "Bất đồng": "⚠️" if item.has_disagreement else "",
                "Ghi chú": item.annotation.notes or "",
                "Thời điểm": (
                    item.annotation.created_at.strftime("%Y-%m-%d %H:%M")
                    if item.annotation.created_at
                    else ""
                ),
            }
            for item in overview.filtered_rows
        ]
        st.dataframe(detail_rows, use_container_width=True, hide_index=True, height=420)

        # 6. Khối soi đối chiếu toàn bộ phiếu chấm của 1 câu hỏi cụ thể
        self._render_question_comparison(unique_qids, base_overview)

    def _render_question_comparison(
        self,
        candidate_qids: list[str],
        full_overview: AnnotationsOverviewResult,
    ) -> None:
        """Hiển thị câu hỏi, đáp án chuẩn và bảng đối chiếu tất cả nhận xét của các nguồn cho 1 câu được chọn.

        Nơi dùng: Gọi ở cuối `render()` để người duyệt đối chiếu nhanh nhận xét của nhiều model trên cùng 1 câu.
        """
        st.markdown("<div class='zone-title'>Đối chiếu nhận xét của các nguồn theo từng câu</div>", unsafe_allow_html=True)
        with st.container(border=True):
            chosen_qid = st.selectbox(
                "Chọn mã câu để xem toàn bộ nhận xét từ mọi nguồn chấm",
                options=candidate_qids,
                index=0,
                key="ov_compare_qid",
            )
            matched = [item for item in full_overview.filtered_rows if item.annotation.question_id == chosen_qid]
            if not matched:
                return

            q = matched[0].question
            if q is not None:
                st.markdown(
                    f"<span class='meta-pill meta-pill-accent'>{html.escape(q.question_id)}</span>"
                    f"<span class='meta-pill'>{html.escape(str(q.category))}</span>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<div class='qa-question-text'>{html.escape(q.question)}</div>",
                    unsafe_allow_html=True,
                )
                ans_html = html.escape(q.reference_answer or "(Chưa có đáp án chuẩn)").replace("\n", "<br>")
                st.markdown(f"<div class='qa-answer-box'>{ans_html}</div>", unsafe_allow_html=True)

            compare_rows = [
                {
                    "Nguồn chấm": f"{m.annotation.annotator_type}:{m.annotation.annotator_id}",
                    "Vai trò": str(m.annotation.role),
                    "Kết luận": OVERVIEW_STATUS_TAG.get(str(m.annotation.status), str(m.annotation.status)),
                    "Điểm (Đ/BC/TG)": (
                        f"{m.annotation.correctness}/"
                        f"{m.annotation.evidence_sufficiency}/"
                        f"{m.annotation.temporal_correctness}"
                    ),
                    "Ghi chú nhận xét": m.annotation.notes or "",
                }
                for m in matched
            ]
            st.dataframe(compare_rows, use_container_width=True, hide_index=True)
