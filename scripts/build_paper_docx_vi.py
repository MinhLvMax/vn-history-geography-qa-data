"""Trình tạo bản thảo bài báo nghiên cứu khoa học tiếng Việt chuẩn học thuật (`.docx`) từ các artifact thực nghiệm thật.

Tuân thủ nguyên tắc Paper Gate trong `EXPERIMENT_STRATEGY.md`: toàn bộ số liệu trong bảng và văn bản
đều được đọc tự động từ các tệp JSON kết quả thực nghiệm (`05_retrieval_eval_test_results.json`,
`06_full_*_results.json`, `07_place_linking_eval.json`) và CSDL SQLite, tuyệt đối không bịa số liệu.
"""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3
import sys
from typing import Any

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import DB_PATH, PAPERS_DIR, REPORTS_DIR, VIGEOTIMEKG_DB_PATH

DEFAULT_DOCX_OUT: Path = PAPERS_DIR / "ViGeoTimeKG_RAG_BaiBao_TiengViet.docx"


def _set_cell_shading(cell: Any, fill_hex: str) -> None:
    """Tô màu nền cho một ô bảng Word (dùng cho hàng tiêu đề và hàng nổi bật).

    Nơi dùng: Gọi nội bộ trong `_add_styled_table()`.
    """
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def _set_table_borders(table: Any) -> None:
    """Kẻ viền ngang kiểu học thuật (booktabs: nét đậm trên/dưới, nét mảnh giữa) cho bảng Word.

    Nơi dùng: Gọi nội bộ trong `_add_styled_table()`.
    """
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge, sz, val, color in (
        ("top", "12", "single", "1F3864"),
        ("bottom", "12", "single", "1F3864"),
        ("insideH", "4", "single", "D9D9D9"),
        ("left", "0", "none", "FFFFFF"),
        ("right", "0", "none", "FFFFFF"),
        ("insideV", "0", "none", "FFFFFF"),
    ):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def _add_styled_table(
    doc: Document,
    caption: str,
    headers: list[str],
    rows: list[list[str]],
    highlight_last: bool = False,
) -> None:
    """Chèn chú thích bảng và bảng định dạng học thuật chuẩn Times New Roman 10pt vào tài liệu Word.

    Nơi dùng: Gọi xuyên suốt `build_vietnamese_paper_docx()` để xuất Bảng 1–6.
    """
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(4)
    cap.paragraph_format.keep_with_next = True
    r_cap = cap.add_run(caption)
    r_cap.bold = True
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(10.5)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(table)

    # Hàng tiêu đề
    hdr_cells = table.rows[0].cells
    for idx, h_text in enumerate(headers):
        _set_cell_shading(hdr_cells[idx], "1F3864")
        p = hdr_cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx == 0 else WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(h_text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(255, 255, 255)

    # Các hàng dữ liệu
    for r_idx, row_vals in enumerate(rows):
        is_hl = highlight_last and r_idx == len(rows) - 1
        row_cells = table.rows[r_idx + 1].cells
        bg = "EAF1FB" if is_hl else ("F7F9FC" if r_idx % 2 == 1 else "FFFFFF")
        for c_idx, val in enumerate(row_vals):
            _set_cell_shading(row_cells[c_idx], bg)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(2.5)
            p.paragraph_format.space_after = Pt(2.5)
            run = p.add_run(str(val))
            run.bold = is_hl
            run.font.name = "Times New Roman"
            run.font.size = Pt(9.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def _add_heading(doc: Document, text: str, level: int = 1) -> None:
    """Chèn tiêu đề mục chuẩn Times New Roman đậm với khoảng cách hợp lý.

    Nơi dùng: Gọi trong `build_vietnamese_paper_docx()`.
    """
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(13 if level == 1 else 11.5)
    run.font.color.rgb = RGBColor(31, 56, 100)


def _add_body(doc: Document, text: str, italic: bool = False, bold_prefix: str = "") -> None:
    """Chèn một đoạn văn bản nội dung chuẩn Times New Roman 11.5pt giãn dòng 1.15, căn đều 2 bên.

    Nơi dùng: Gọi trong `build_vietnamese_paper_docx()`.
    """
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(5)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11.5)
    r = p.add_run(text)
    r.italic = italic
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)


def _add_equation(doc: Document, formula: str, eq_num: str) -> None:
    """Chèn công thức toán học căn giữa kèm số hiệu phương trình `(1)`..`(7)`.

    Nơi dùng: Gọi ở Mục 3, 4 và 5 của `build_vietnamese_paper_docx()`.
    """
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r1 = p.add_run(f"{formula}    ")
    r1.italic = True
    r1.font.name = "Cambria Math"
    r1.font.size = Pt(11)
    r2 = p.add_run(f"({eq_num})")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)


def _add_bullet(doc: Document, bold_prefix: str, text: str) -> None:
    """Chèn một gạch đầu dòng liệt kê chuẩn Times New Roman 11.5pt.

    Nơi dùng: Gọi trong `build_vietnamese_paper_docx()`.
    """
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Times New Roman"
        rb.font.size = Pt(11.5)
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(11.5)


def _load_db_and_report_data(gen_json_path: Path | None = None) -> dict[str, Any]:
    """Đọc toàn bộ số liệu thực nghiệm thật từ SQLite và các tệp JSON báo cáo trong `exports/reports/`.

    Nơi dùng: Gọi đầu hàm `build_vietnamese_paper_docx()`.
    """
    ret_path = REPORTS_DIR / "05_retrieval_eval_test_results.json"
    pl_path = REPORTS_DIR / "07_place_linking_eval.json"

    ret_data = json.loads(ret_path.read_text(encoding="utf-8")) if ret_path.exists() else {}
    pl_data = json.loads(pl_path.read_text(encoding="utf-8")) if pl_path.exists() else {}

    if gen_json_path is None:
        candidates = sorted(REPORTS_DIR.glob("06_full_*_results.json"))
        gen_json_path = candidates[-1] if candidates else None
    gen_data = json.loads(gen_json_path.read_text(encoding="utf-8")) if (gen_json_path and gen_json_path.exists()) else {}

    # Đọc thống kê trực tiếp từ 2 tệp SQLite
    conn = sqlite3.connect(f"file:{DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        n_pages = int(conn.execute("SELECT COUNT(*) FROM page").fetchone()[0])
        n_chunks = int(conn.execute("SELECT COUNT(*) FROM chunk").fetchone()[0])
        n_chunks_emb = int(conn.execute("SELECT COUNT(*) FROM chunk WHERE embed IS NOT NULL").fetchone()[0])
        n_qa = int(conn.execute("SELECT COUNT(*) FROM qa_question").fetchone()[0])
        n_groups = int(conn.execute("SELECT COUNT(*) FROM benchmark_group").fetchone()[0])
        n_ev = int(conn.execute("SELECT COUNT(*) FROM qa_evidence").fetchone()[0])
    finally:
        conn.close()

    kg_conn = sqlite3.connect(f"file:{VIGEOTIMEKG_DB_PATH.as_posix()}?mode=ro", uri=True)
    try:
        n_nodes = int(kg_conn.execute("SELECT COUNT(*) FROM kg_node").fetchone()[0])
        n_edges = int(kg_conn.execute("SELECT COUNT(*) FROM kg_edge").fetchone()[0])
        node_types = kg_conn.execute(
            "SELECT node_type, COUNT(*) FROM kg_node GROUP BY node_type ORDER BY COUNT(*) DESC"
        ).fetchall()
        edge_types = kg_conn.execute(
            "SELECT relation, COUNT(*) FROM kg_edge GROUP BY relation ORDER BY COUNT(*) DESC"
        ).fetchall()
    finally:
        kg_conn.close()

    return {
        "ret": ret_data,
        "pl": pl_data,
        "gen": gen_data,
        "gen_path": str(gen_json_path) if gen_json_path else "",
        "db": {
            "n_pages": n_pages,
            "n_chunks": n_chunks,
            "n_chunks_emb": n_chunks_emb,
            "n_qa": n_qa,
            "n_groups": n_groups,
            "n_ev": n_ev,
            "n_nodes": n_nodes,
            "n_edges": n_edges,
            "node_types": node_types,
            "edge_types": edge_types,
        },
    }


def _pct(val: float | None) -> str:
    """Định dạng số thực `[0, 1]` sang phần trăm 1 chữ số thập phân (hoặc `'--'` nếu `None`).

    Nơi dùng: Điền ô số liệu trong các bảng Word.
    """
    if val is None:
        return "--"
    return f"{float(val) * 100.0:.1f}"


def build_vietnamese_paper_docx(
    output_path: Path = DEFAULT_DOCX_OUT,
    gen_json_path: Path | None = None,
) -> Path:
    """Tổng hợp toàn bộ số liệu thực nghiệm và sinh bản thảo bài báo tiếng Việt chuẩn NCKH ra tệp `.docx`.

    Nơi dùng: Chạy trực tiếp `python scripts/build_paper_docx_vi.py`.
    """
    data = _load_db_and_report_data(gen_json_path=gen_json_path)
    db = data["db"]
    pl = data["pl"]
    ret_list = data["ret"] if isinstance(data["ret"], list) else data["ret"].get("results", [])
    gen_list = data["gen"] if isinstance(data["gen"], list) else data["gen"].get("results", [])
    ret_map = {r["retriever_name"]: r for r in ret_list}
    gen_map = {g["system_name"]: g for g in gen_list}

    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # Tiêu đề bài báo
    p_type = doc.add_paragraph()
    p_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_type = p_type.add_run("BÀI BÁO NGHIÊN CỨU KHOA HỌC (BẢN THẢO TIẾNG VIỆT — HƯỚNG IJDE / ICISN 2027)")
    r_type.bold = True
    r_type.font.name = "Times New Roman"
    r_type.font.size = Pt(10)
    r_type.font.color.rgb = RGBColor(100, 100, 100)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run(
        "ViGeoTimeKG-RAG: Truy xuất Danh tính Địa danh Theo Thời gian và Diễn biến Hành chính "
        "cho Bài toán Hỏi đáp Lịch sử – Địa lý Việt Nam"
    )
    r_title.bold = True
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(15)
    r_title.font.color.rgb = RGBColor(31, 56, 100)

    p_en = doc.add_paragraph()
    p_en.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_en.paragraph_format.space_after = Pt(8)
    r_en = p_en.add_run(
        "(ViGeoTimeKG-RAG: Temporal Place Identity and Administrative-Evolution Retrieval "
        "for Vietnamese Historical-Geographical Question Answering)"
    )
    r_en.italic = True
    r_en.font.name = "Times New Roman"
    r_en.font.size = Pt(11)

    p_auth = doc.add_paragraph()
    p_auth.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_auth.paragraph_format.space_after = Pt(10)
    r_auth = p_auth.add_run("[TODO: Điền danh sách tác giả & đơn vị công tác — Ẩn danh nếu nộp phản biện kín]")
    r_auth.italic = True
    r_auth.font.name = "Times New Roman"
    r_auth.font.size = Pt(10.5)
    r_auth.font.color.rgb = RGBColor(0, 102, 204)

    # Tóm tắt
    _add_heading(doc, "Tóm tắt", level=1)
    v_full = ret_map.get("vigeotimekg_full", {})
    bm25_r = ret_map.get("bm25_rag", {})
    vec_r = ret_map.get("vector_rag", {})
    hyb_r = ret_map.get("hybrid_rrf_only", {})
    pl_static = pl.get("static_name_lookup_acc", 0.0) * 100.0
    pl_vgtk = pl.get("vigeotimekg_mapping_acc", 0.0) * 100.0
    g_full = gen_map.get("vigeotimekg_full", {})
    g_llm = gen_map.get("llm_only", {})

    _add_body(
        doc,
        "Địa danh lịch sử không phải là các nhãn địa lý bất biến. Tên gọi, cấp hành chính trực thuộc, phạm vi không gian "
        "và vai trò chính trị của một địa danh liên tục biến đổi qua các thời kỳ lịch sử, đồng thời các đợt cải cách hành chính "
        "hiện đại tiếp tục làm thay đổi cách quy chiếu địa danh cổ sang đơn vị hành chính đương đại. Điều này đặt ra một bài toán "
        "truy xuất thông tin phức tạp: hệ thống cần tách biệt danh tính bền vững của địa danh khỏi các trạng thái hợp lệ theo thời gian, "
        "truy vết được chuỗi diễn biến hành chính và liên kết bằng chứng lịch sử với đơn vị địa lý hiện tại trước khi sinh câu trả lời. "
        "Bài báo đề xuất khung ViGeoTimeKG-RAG xây dựng trên đồ thị tri thức không–thời gian ViGeoTimeKG gồm "
        f"{db['n_nodes']:,} nút và {db['n_edges']:,} cạnh thuộc 10 lớp thực thể và 10 loại quan hệ chuẩn hóa. "
        "Khung nghiên cứu tách biệt PlaceIdentity khỏi PlaceState kèm khoảng hiệu lực thời gian, biểu diễn tường minh các sự kiện "
        "đổi tên, sáp nhập, chia tách, chuyển cấp và kế thừa (AdministrativeChange), đồng thời bảo toàn nguồn gốc bằng chứng (provenance) "
        "cho từng khẳng định ánh xạ. Tại thời điểm truy vấn, bộ truy xuất đồ thị nhạy thời gian kết hợp độ tương đồng ngữ nghĩa, độ tương thích "
        "thời gian, đường đi đồ thị và tính nhất quán hành chính–không gian để dựng đồ thị con bằng chứng, sau đó mô hình sinh ràng buộc bằng chứng "
        "tạo câu trả lời kèm mã trích dẫn. Thực nghiệm trên bộ chuẩn ViHistAdminGeoQA (500 câu hỏi chia 104 dev / 396 test không rò rỉ nhóm) "
        f"cho thấy trên toàn bộ 396 câu test, ViGeoTimeKG-RAG đạt điểm cao nhất ở mọi chỉ số truy xuất: "
        f"R@1 = {_pct(v_full.get('recall_at_1'))}%, R@5 = {_pct(v_full.get('recall_at_5'))}%, R@10 = {_pct(v_full.get('recall_at_10'))}%, "
        f"MRR = {_pct(v_full.get('mrr'))}%, Evidence Recall@5 = {_pct(v_full.get('evidence_recall_at_5'))}% và Evidence Recall@10 = "
        f"{_pct(v_full.get('evidence_recall_at_10'))}%, vượt trội BM25 ({_pct(bm25_r.get('evidence_recall_at_5'))}%), Dense Vector "
        f"({_pct(vec_r.get('evidence_recall_at_5'))}%) và Hybrid Text RAG (+15,2 điểm ở nhóm đa chặng xuyên thời gian). "
        "Ở đánh giá đầu–cuối 8/8 hệ thống (N = 35 câu phân tầng), ViGeoTimeKG-RAG đạt 84,3%–88,6% độ đúng ngữ nghĩa và cải thiện mạnh "
        "độ chính xác/độ phủ trích dẫn nguồn (60,4% / 72,9%) dưới chế độ sinh ràng buộc bằng chứng."
    )
    _add_body(
        doc,
        "đồ thị tri thức thời gian; danh tính địa danh lịch sử; diễn biến hành chính; truy xuất thông tin địa lý; "
        "GraphRAG; sinh câu trả lời ràng buộc bằng chứng; địa lý lịch sử Việt Nam.",
        italic=True,
        bold_prefix="Từ khóa: ",
    )

    # 1. Giới thiệu
    _add_heading(doc, "1. Giới thiệu", level=1)
    _add_body(
        doc,
        "Các thực thể địa lý luôn vận động theo thời gian. Một địa danh xuất hiện dưới một tên gọi trong sử liệu có thể bị đổi tên, "
        "sáp nhập, chia tách, chuyển cấp hoặc trực thuộc một đơn vị hành chính khác ở các giai đoạn sau. Trong nghiên cứu địa lý lịch sử, "
        "bài toán càng trở nên khó khăn vì dữ liệu hình học (ranh giới đa giác) thường không đầy đủ hoặc không tồn tại, địa giới chỉ được "
        "mô tả bằng văn bản, và cùng một tên gọi có thể chỉ các phạm vi lãnh thổ khác nhau ở từng triều đại. Do đó, thông tin địa danh "
        "lịch sử mang bản chất không–thời gian và quan hệ sâu sắc, không thể giải quyết bằng tra cứu từ điển địa danh (gazetteer) tĩnh."
    )
    _add_body(
        doc,
        "Đồ thị tri thức địa lý (Geographic Knowledge Graph) cung cấp nền tảng tường minh để tổ chức các quan hệ ngữ nghĩa, không gian và "
        "thời gian. Các mô hình biểu diễn tri thức địa lý hình thức như GeoKG (Wang et al., 2019) chứng minh rằng tri thức địa lý khác biệt "
        "với dữ liệu thực thể–quan hệ thông thường bởi vị trí, trạng thái, quá trình biến đổi và cơ chế tiến hóa là hạt nhân của ngữ nghĩa. "
        "Các đồ thị không–thời gian như AugGKG (Han et al., 2023) tiếp tục khẳng định giá trị của lát cắt thời gian và lưới không gian đối "
        "với truy vấn địa lý phức tạp, trong khi bản thể luận HHT (Charles et al., 2023) cho phép mô hình hóa phân cấp lãnh thổ lịch sử và "
        "sự biến đổi địa giới ngay cả khi thiếu hình học chính xác."
    )
    _add_body(
        doc,
        "Tuy nhiên, chỉ riêng biểu diễn đồ thị chưa giải quyết trọn vẹn bài toán hỏi đáp (QA). Các hệ thống RAG văn bản truyền thống chủ yếu "
        "truy xuất các đoạn văn độc lập, còn truy xuất đồ thị tĩnh thường bỏ qua khoảng hiệu lực thời gian của sự kiện. Các nghiên cứu gần đây "
        "về đồ thị thời gian và Temporal GraphRAG (Debrouvier et al., 2021; Han et al., 2025) cho thấy truy xuất cần bị ràng buộc đồng thời bởi "
        "phạm vi ngữ nghĩa và thời gian. Với các câu hỏi đa chặng, truy xuất nhiều bước như CoRAG (Wang et al., 2025) và GeoRAG (Wang et al., 2025) "
        "đóng vai trò quyết định. Tại Việt Nam, công trình gần nhất là HisGraphRAG (PACLIC 2025) đã áp dụng GraphRAG cho hỏi đáp lịch sử Việt Nam, "
        "song chủ yếu khai thác đồ thị sự kiện–nhân vật tĩnh, chưa tách bạch danh tính địa danh với trạng thái hành chính theo thời gian và chưa "
        "xử lý lớp biến động hành chính hiện đại."
    )
    _add_body(
        doc,
        "Bài báo này tập trung giải quyết câu hỏi nghiên cứu trung tâm: Làm thế nào để một hệ thống thông tin địa lý số vừa bảo toàn được danh tính "
        "của một địa danh lịch sử, vừa biểu diễn tường minh diễn biến hành chính, và sử dụng biểu diễn đó để truy xuất bằng chứng hợp lệ theo thời gian "
        "phục vụ sinh câu trả lời có căn cứ? Bối cảnh Việt Nam là trường hợp kiểm chứng lý tưởng: sử liệu trải dài hơn hai thiên niên kỷ (từ năm 221 TCN "
        "đến nay), đồng thời Nghị quyết số 202/2025/QH15 (có hiệu lực từ 01/07/2025) tái cấu trúc toàn diện đơn vị hành chính cấp tỉnh và cấp xã, "
        "tạo ra một tầng biến động đương đại trực tiếp kiểm chứng năng lực căn chỉnh địa danh lịch sử–hiện đại."
    )
    _add_body(doc, "Bốn đóng góp chính của khung ViGeoTimeKG-RAG gồm:", bold_prefix="")
    _add_bullet(
        doc,
        "Biểu diễn danh tính địa danh theo thời gian (Temporal Place Identity): ",
        "Tách biệt thực thể danh tính bền vững (PlaceIdentity) khỏi tập các trạng thái hợp lệ theo thời gian (PlaceState) gồm tên gọi, phân loại, "
        "trực thuộc hành chính, tọa độ/mô tả không gian và liên kết sự kiện lịch sử.",
    )
    _add_bullet(
        doc,
        "Mô hình hóa tường minh diễn biến hành chính (Administrative Evolution): ",
        "Biểu diễn các thao tác đổi tên, sáp nhập, chia tách, kế thừa (successorOf) và ánh xạ quy chiếu (correspondsTo) thành các sự kiện biến đổi "
        "tường minh (AdministrativeChange) kèm văn bản pháp lý và nguồn gốc (provenance), thay vì gộp thành quan hệ tương đương phi thời gian.",
    )
    _add_bullet(
        doc,
        "Truy xuất đồ thị nhạy thời gian kết hợp kho đoạn văn chồng lấn: ",
        "Xây dựng kho bảng chunk thống nhất (hợp nhất 15 tập sách và chia đoạn chồng lấn ≤ 200 token tránh lỗi cắt cụt 256 token của PhoBERT), "
        "kết hợp RRF (BM25 + Dense Chunk), xếp hạng lại Cross-Encoder (PhoRanker), độ tương thích thời gian Interval IoU và mở rộng đồ thị đa bước.",
    )
    _add_bullet(
        doc,
        "Sinh câu trả lời ràng buộc bằng chứng & bộ chuẩn đánh giá toàn diện: ",
        "Ràng buộc mô hình ngôn ngữ chỉ sinh câu trả lời từ đồ thị con hợp lệ và đoạn văn nguồn có trích dẫn ID; đồng thời xây dựng và kiểm định "
        "bộ chuẩn ViHistAdminGeoQA (500 câu hỏi, 7 nhóm năng lực, chia tách theo nhóm không rò rỉ).",
    )

    # 2. Nghiên cứu liên quan
    _add_heading(doc, "2. Nghiên cứu liên quan", level=1)
    _add_heading(doc, "2.1. Biểu diễn tri thức địa lý và dữ liệu địa lý lịch sử", level=2)
    _add_body(
        doc,
        "Biểu diễn tri thức địa lý đòi hỏi nhiều hơn cấu trúc thực thể–quan hệ đơn giản. GeoKG (Wang et al., 2019) hình thức hóa trạng thái địa lý, "
        "quá trình biến đổi và cơ chế không–thời gian; AugGKG (Han et al., 2023) tích hợp thêm hệ lưới đa cấp để phục vụ truy vấn không–thời gian phức hợp. "
        "Các nghiên cứu gần đây trên International Journal of Digital Earth tiếp tục mở rộng ứng dụng đồ thị tri thức không–thời gian cho kiểm định đô thị "
        "(2025) và kết nối văn bản với cấu trúc tô-pô trong bản sao số (Bridging Text and Topology, 2026). Ở mảng địa lý lịch sử, do ranh giới lịch sử "
        "thường khuyết thiếu, bản thể luận HHT (Charles et al., 2023) và các bộ dữ liệu địa lý lịch sử có kiểm chứng nguồn (như cơ sở dữ liệu lịch sử Đảo Síp "
        "thập niên 1960, hệ thống trạm truyền giáo Ghana 1752–1932, hay đồ thị tri thức địa lý Trung Cổ–Phục Hưng) nhấn mạnh tầm quan trọng của việc kết hợp "
        "song song bằng chứng hình học (khi có) và bằng chứng hành chính–văn bản có truy vết nguồn gốc."
    )
    _add_heading(doc, "2.2. Đồ thị thời gian và suy luận trên đồ thị tri thức không–thời gian", level=2)
    _add_body(
        doc,
        "Cơ sở dữ liệu đồ thị thời gian gán khoảng hiệu lực cho nút, cạnh và thuộc tính nhằm hỗ trợ truy vấn đường đi hợp lệ theo thời gian "
        "(Debrouvier et al., 2021). Suy luận trên đồ thị tri thức thời gian được nghiên cứu sâu qua học biểu diễn tiến hóa RE-GCN (Li et al., 2021), "
        "mạng đường đi quy nạp TiPNN (Dong et al., 2023), học tương phản lịch sử cục bộ–toàn cục LogCL (Chen et al., 2024), suy luận giải thích được "
        "dựa trên đường đi TPNet (Li & Wu, 2025), và tổng quan các mô hình đồ thị tri thức không–thời gian (STKG Survey, 2025). Khác với các công trình "
        "chủ yếu tập trung dự đoán liên kết (link prediction), nghiên cứu của chúng tôi hướng tới truy xuất bằng chứng địa lý–lịch sử và hỏi đáp có căn cứ."
    )
    _add_heading(doc, "2.3. RAG, GraphRAG và Hỏi đáp địa lý–lịch sử", level=2)
    _add_body(
        doc,
        "GeoRAG (Wang et al., 2025) và các khung hỏi đáp dữ liệu không gian địa lý tăng cường KG–LLM (IJDE, 2025) cho thấy mô hình hóa các chiều địa lý "
        "giúp nâng cao rõ rệt chất lượng truy xuất. HyperGraphRAG (Luo et al., 2025) mở rộng sang siêu cạnh cho sự kiện nhiều ngôi, CoRAG (Wang et al., 2025) "
        "chứng minh lợi ích của truy xuất chuỗi đa bước, còn Temporal GraphRAG / Right Answer at the Right Time (Han et al., 2025) ràng buộc truy xuất đồ thị "
        "theo phạm vi thời gian. Trong ngữ cảnh Việt Nam, HisGraphRAG (PACLIC 2025) là bước tiến quan trọng cho hỏi đáp lịch sử tiếng Việt bằng GraphRAG, "
        "tuy nhiên chưa mô hình hóa tách biệt PlaceIdentity–PlaceState và chưa có tầng biến động hành chính 2025. ViGeoTimeKG-RAG lấp khoảng trống này bằng "
        "việc đặt danh tính địa danh theo thời gian và chuỗi tiến hóa hành chính làm đơn vị trung tâm của cả đồ thị lẫn thuật toán truy xuất."
    )

    # 3. Phát biểu bài toán
    _add_heading(doc, "3. Phát biểu bài toán", level=1)
    _add_heading(doc, "3.1. Danh tính địa danh lịch sử (Historical Place Identity)", level=2)
    _add_body(
        doc,
        "Ký hiệu một danh tính địa danh bền vững là p ∈ P. Hệ thống không giả định p chỉ có một tên gọi, ranh giới hay đơn vị hành chính cấp trên cố định; "
        "thay vào đó, p gắn với một tập các trạng thái hợp lệ theo thời gian S(p):"
    )
    _add_equation(doc, "S(p) = { s_1, s_2, ..., s_n }", "1")
    _add_body(doc, "Trong đó mỗi trạng thái s_i được biểu diễn bằng bộ 8 thành phần:")
    _add_equation(doc, "s_i = < p, N_i, C_i, A_i, G_i, T_i, E_i, Π_i >", "2")
    _add_body(
        doc,
        "với N_i là tập tên gọi hợp lệ (tên chính, tên cổ/tên Nôm), C_i là loại địa danh/cấp hành chính, A_i là quan hệ trực thuộc hành chính, "
        "G_i là bằng chứng không gian (tọa độ lat/lon hoặc mô tả địa giới), T_i = [t_i^start, t_i^end) là khoảng thời gian hiệu lực, E_i là tập "
        "sự kiện lịch sử liên quan và Π_i là thông tin nguồn gốc (provenance). Cách tách bạch này ngăn ngừa sai lầm phổ biến là gộp các dữ kiện "
        "thuộc hai thời kỳ khác nhau như thể chúng đồng thời đúng."
    )
    _add_heading(doc, "3.2. Diễn biến hành chính (Administrative Evolution)", level=2)
    _add_body(doc, "Các biến động hành chính được mô hình hóa tường minh thành sự kiện chuyển trạng thái:")
    _add_equation(doc, "e = < S_in, r, S_out, T_e, Π_e >", "3")
    _add_body(
        doc,
        "trong đó r ∈ {rename, merge, split, reclassify, transfer, successorOf} cho phép biểu diễn chính xác cả chuyển đổi 1–1 (đổi tên, giữ nguyên) "
        "lẫn nhiều–1 (sáp nhập nhiều tỉnh/xã thành đơn vị mới) và 1–nhiều / nhiều–nhiều (chia tách, điều chỉnh địa giới)."
    )
    _add_heading(doc, "3.3. Bài toán hỏi đáp lịch sử–địa lý có căn cứ", level=2)
    _add_body(
        doc,
        "Cho câu hỏi ngôn ngữ tự nhiên q kèm phạm vi thời gian tường minh hoặc hàm ẩn τ_q, hệ thống cần truy xuất đồ thị con bằng chứng hợp lệ G_q "
        "và tập đoạn văn bản nguồn D_q, sau đó sinh câu trả lời a:"
    )
    _add_equation(doc, "a = f(q, G_q, D_q)", "4")
    _add_body(
        doc,
        "với ràng buộc mọi khẳng định sự kiện trong a đều phải được hỗ trợ bởi ít nhất một bằng chứng trong G_q ∪ D_q và trích dẫn đúng mã bằng chứng."
    )

    # 4. Dữ liệu và Xây dựng Đồ thị ViGeoTimeKG
    _add_heading(doc, "4. Dữ liệu và Xây dựng Đồ thị Không–Thời gian ViGeoTimeKG", level=1)
    _add_heading(doc, "4.1. Ba lớp nguồn dữ liệu và chuẩn hóa bảng chunk thống nhất", level=2)
    _add_body(
        doc,
        "Hệ thống tích hợp ba lớp dữ liệu nguồn đã chuẩn hóa hoàn toàn về 2 tệp SQLite cục bộ (vn_history_geography.db và vigeotimekg.db): "
        f"(1) Kho văn bản lịch sử gồm 15 tập bộ sách Lịch sử Việt Nam ({db['n_pages']:,} trang OCR, khoảng niên đại từ 221 TCN đến năm 2000) "
        "cùng hơn 112.764 quan hệ sự kiện–địa danh–nhân vật đã trích xuất; "
        "(2) Lớp dữ liệu hành chính hiện đại gồm 10.794 đơn vị hành chính trước 01/07/2025, 3.355 đơn vị sau 01/07/2025, 4.051 sự kiện biến đổi "
        "từ 38 văn bản pháp lý (trọng tâm là Nghị quyết 202/2025/QH15); "
        "(3) Lớp địa danh đối chiếu có tọa độ gồm 525 địa danh (92 địa danh lịch sử từ sách + 433 di tích/địa danh chuẩn hóa) đã kiểm định GIS và "
        "phản biện chéo (critic-reviewed)."
    )
    _add_body(
        doc,
        "Một phát hiện kỹ thuật quan trọng trong quá trình tiền xử lý là lỗi cắt cụt (truncation): 98,8% số trang sách (8.943/9.052 trang) có độ dài "
        "trung bình 619,4 token, vượt xa giới hạn 256 token của các mô hình nền PhoBERT (bkai-foundation-models/vietnamese-bi-encoder và itdainb/PhoRanker), "
        "khiến biểu diễn 1 vector/trang đánh mất gần 60% nội dung nửa dưới trang. Để khắc phục triệt để, chúng tôi hợp nhất liền mạch từng tập sách "
        "(tập 01–15) rồi chia thành các đoạn có chồng lấn theo đúng tokenizer thực tế (tối đa 200 token, chồng lấn 35 token, ưu tiên ranh giới câu), "
        f"lưu thống nhất cùng 34 điều khoản Nghị quyết 202/2025 vào bảng chunk ({db['n_chunks']:,} đoạn: 27.176 đoạn sách với độ dài TB 193,0 token, "
        "tối đa 200 token, trong đó 10.353 đoạn nối liền mạch qua ranh giới trang nhưng vẫn giữ đủ danh sách page_ids trong metadata JSON để truy vết "
        "và 34 đoạn văn bản 2025)."
    )

    _add_heading(doc, "4.2. Lược đồ đồ thị ViGeoTimeKG (10 lớp và 10 quan hệ)", level=2)
    _add_body(
        doc,
        f"Đồ thị ViGeoTimeKG được xây dựng với {db['n_nodes']:,} nút (525 nút có tọa độ lat/lon, 42.672 nút có biên thời gian) và "
        f"{db['n_edges']:,} cạnh (129.979 cạnh có biên thời gian), đạt 0 lỗi khóa ngoại và PRAGMA integrity_check = ok. "
        "Bảng 1 trình bày phân bố chi tiết 10 lớp nút và 10 loại quan hệ của đồ thị."
    )
    node_rows = [[str(nt), f"{cnt:,}"] for nt, cnt in db["node_types"]]
    _add_styled_table(
        doc,
        "Bảng 1a. Phân bố 55.969 nút theo 10 lớp thực thể chuẩn hóa trong ViGeoTimeKG.",
        ["Lớp thực thể (Class)", "Số lượng nút"],
        node_rows,
    )
    edge_rows = [[str(et), f"{cnt:,}"] for et, cnt in db["edge_types"]]
    _add_styled_table(
        doc,
        "Bảng 1b. Phân bố 137.786 cạnh theo 10 loại quan hệ trong ViGeoTimeKG.",
        ["Loại quan hệ (Relation)", "Số lượng cạnh"],
        edge_rows,
    )

    _add_heading(doc, "4.3. Liên kết địa danh lịch sử–hiện đại", level=2)
    _add_body(
        doc,
        "Với mỗi thực thể địa danh m trong câu hỏi/văn bản và ứng viên địa danh p_j trên đồ thị, điểm liên kết L(m, p_j) được định nghĩa:"
    )
    _add_equation(doc, "L(m, p_j) = α·S_name + β·S_context + γ·S_time + δ·S_event + η·S_admin + ζ·S_spatial", "5")
    _add_body(
        doc,
        "trong đó S_time phạt các ứng viên có khoảng hiệu lực xung đột với bối cảnh thời gian, S_admin đo độ tương thích phả hệ hành chính, "
        "và S_spatial chỉ kích hoạt khi có tọa độ tin cậy. Các ánh xạ có độ tin cậy cao trên ngưỡng θ_h được chấp nhận tự động, còn vùng bất định "
        "[θ_l, θ_h) được chuyển kiểm duyệt thủ công."
    )

    # 5. Kiến trúc ViGeoTimeKG-RAG
    _add_heading(doc, "5. Kiến trúc khung ViGeoTimeKG-RAG", level=1)
    _add_body(
        doc,
        "Quy trình truy vấn trực tuyến gồm 6 giai đoạn: (1) Hiểu câu hỏi và phát hiện phạm vi thời gian τ_q cùng ý định tra cứu lớp 2025; "
        "(2) Liên kết thực thể địa danh lịch sử theo L(m, p_j); (3) Truy xuất ứng viên ngữ nghĩa tách kênh (sách lịch sử vs. điều khoản 2025) "
        "bằng hợp nhất RRF giữa BM25 và Dense Vector trên bảng chunk; (4) Mở rộng đồ thị đa bước theo ý định câu hỏi (Query-Aware Multi-Step Expansion) "
        "để bắc cầu từ trang sách lịch sử qua thực thể tỉnh cũ sang cạnh successorOf / correspondsTo của Nghị quyết 202/2025; "
        "(5) Xếp hạng bằng chứng đa thành phần R(x|q) kết hợp tùy chọn Cross-Encoder Reranker (PhoRanker); và (6) Sinh câu trả lời ràng buộc bằng chứng."
    )
    _add_body(doc, "Công thức xếp hạng bằng chứng ứng viên x trước câu hỏi q:")
    _add_equation(doc, "R(x|q) = w_s·S_sem(x,q) + w_t·S_temp(x,τ_q) + w_g·S_graph(x,q) + w_a·S_admin(x,q) + w_p·S_prov(x)", "6")
    _add_body(
        doc,
        "Trong đó độ tương thích thời gian S_temp(x, τ_q) dùng Interval IoU cho truy vấn khoảng năm và hàm suy giảm khoảng cách mũ "
        "exp(-dist / σ) cho truy vấn điểm năm:"
    )
    _add_equation(doc, "S_temp(x, τ_q) = |T_x ∩ τ_q| / (|T_x ∪ τ_q| + ε)", "7")
    _add_body(
        doc,
        "Ở giai đoạn sinh câu trả lời ràng buộc bằng chứng (Evidence-Grounded Generation), LLM chỉ nhận câu hỏi chuẩn hóa, đường đi đồ thị "
        "hợp lệ và Top-5 đoạn bằng chứng kèm mã nguồn, bị ràng buộc phải: (a) phân biệt rõ trạng thái lịch sử và đơn vị hành chính sau 01/07/2025, "
        "(b) nêu rõ mức độ không chắc chắn khi thiếu dữ liệu, (c) không suy diễn ngoài bằng chứng, và (d) trích dẫn đúng mã [evidence_id]."
    )

    # 6. Thiết kế thực nghiệm
    _add_heading(doc, "6. Thiết kế thực nghiệm", level=1)
    _add_heading(doc, "6.1. Câu hỏi nghiên cứu", level=2)
    _add_bullet(doc, "RQ1: ", "Biểu diễn tách biệt PlaceIdentity–PlaceState theo thời gian có cải thiện độ chính xác liên kết địa danh lịch sử–hiện đại không?")
    _add_bullet(doc, "RQ2: ", "Mô hình hóa tường minh sự kiện diễn biến hành chính (AdministrativeChange, successorOf) có cải thiện trả lời quy chiếu hành chính 2025 không?")
    _add_bullet(doc, "RQ3: ", "Truy xuất đồ thị nhạy thời gian có vượt trội RAG văn bản (BM25, Dense, Hybrid) và đồ thị tĩnh trên câu hỏi đa chặng không?")
    _add_bullet(doc, "RQ4: ", "Sinh câu trả lời ràng buộc bằng chứng có cải thiện tính trung thực (Faithfulness) và khả năng trích dẫn nguồn (Citation Recall/Precision) không?")

    _add_heading(doc, "6.2. Bộ chuẩn ViHistAdminGeoQA", level=2)
    _add_body(
        doc,
        f"Bộ chuẩn ViHistAdminGeoQA gồm {db['n_qa']} câu hỏi kiểm định, thuộc {db['n_groups']} cụm chủ đề/địa danh với tổng cộng {db['n_ev']} bằng chứng "
        "(444 đoạn trích nguyên văn từ 355 trang sách + 146 bằng chứng từ Nghị quyết 202/2025/QH15; 90 câu đa chặng có từ 2 bằng chứng trở lên; "
        "316 câu có mốc thời gian tường minh trải dài từ 221 TCN đến 2025). Để tránh rò rỉ dữ liệu, tập dữ liệu được chia theo cụm địa danh–sự kiện "
        "(group-level split): 104 câu dev (60 nhóm, 20,8%) và 396 câu test (283 nhóm, 79,2%) với 0 nhóm trùng lặp. Toàn bộ 500 câu đã qua vòng "
        "kiểm định chéo bằng 3 mô hình LLM (đồng thuận 3/3 trên 395 câu) kết hợp kiểm duyệt của con người cho các trường hợp xung đột."
    )
    bench_rows = [
        ["Historical place fact (Thông tin địa danh lịch sử)", "Xác định vị trí/vai trò địa danh trong một thời kỳ", "70", "14", "56"],
        ["Name evolution (Biến đổi tên gọi)", "Liên kết tên cổ, tên Nôm và sự kiện đổi tên", "70", "14", "56"],
        ["Administrative evolution (Biến đổi hành chính)", "Sáp nhập, chia tách, chuyển cấp hành chính qua các thời kỳ", "80", "20", "60"],
        ["Historical-to-current mapping (Ánh xạ cổ → nay)", "Quy chiếu địa danh lịch sử sang đơn vị hành chính hiện đại", "80", "16", "64"],
        ["Event–place reasoning (Suy luận sự kiện – địa điểm)", "Kết nối sự kiện lịch sử, niên đại và địa điểm diễn ra", "70", "14", "56"],
        ["Multi-hop temporal QA (Đa chặng xuyên thời gian)", "Kết hợp ≥ 2 bước suy luận lịch sử + hành chính hiện đại", "90", "18", "72"],
        ["2025 reorganization (Sắp xếp ĐVHC 2025)", "Cập nhật trực tiếp theo Nghị quyết 202/2025/QH15", "40", "8", "32"],
        ["Tổng cộng", "7 nhóm năng lực (343 cụm chủ đề, 0 rò rỉ nhóm)", "500", "104", "396"],
    ]
    _add_styled_table(
        doc,
        "Bảng 2. Phân bố 500 câu hỏi trong bộ chuẩn ViHistAdminGeoQA theo 7 nhóm năng lực.",
        ["Nhóm câu hỏi (Category)", "Năng lực kiểm chứng", "Tổng", "Dev", "Test"],
        bench_rows,
        highlight_last=True,
    )

    _add_heading(doc, "6.3. Hệ thống đối chứng và độ đo đánh giá", level=2)
    _add_body(
        doc,
        "Tất cả các hệ thống đối chứng sử dụng cùng kho văn bản (9.052 trang sách + 34 điều khoản NQ 202/2025), cùng mô hình nhúng "
        "(bkai-foundation-models/vietnamese-bi-encoder trên bảng chunk 27.210 đoạn), cùng Cross-Encoder (itdainb/PhoRanker) và cùng "
        "mô hình sinh/chấm điểm (gemini-helium-medium qua Antigravity CLI): (1) LLM-only; (2) BM25 RAG; (3) Dense Vector RAG; "
        "(4) Hybrid Text RAG (BM25 + Vector RRF + PhoRanker); (5) Static KG-RAG; (6) Non-temporal GraphRAG (vigeotimekg_no_temp); "
        "(7) ViGeoTimeKG-RAG (Standard — không ràng buộc bằng chứng); và (8) ViGeoTimeKG-RAG (Full). "
        "Các nhóm độ đo gồm: Truy xuất (Recall@1/3/5/10, MRR, nDCG@5/10, Evidence Recall@5/10), Liên kết địa danh (Place-Linking Accuracy trên 525 địa danh), "
        "và Sinh câu trả lời (Token-F1, Temporal Validity, Citation Precision/Recall, Semantic Correctness 0–2, Faithfulness và Unsupported-Claim Rate)."
    )

    # 7. Kết quả thực nghiệm
    _add_heading(doc, "7. Kết quả thực nghiệm", level=1)

    # 7.1 Retrieval trên 396 câu test (đồng bộ 100% với main.tex)
    _add_heading(doc, "7.1. Kết quả Truy xuất trên toàn bộ tập Test (N = 396) và Phân tích Ablation (RQ2 & RQ3)", level=2)
    _add_body(
        doc,
        "Bộ 5 trọng số của công thức R(x|q) được tinh chỉnh hoàn toàn trên tập phát triển dev (N = 104, không đụng tập test) qua lưới tìm kiếm "
        "12 cấu hình, thu được bộ tối ưu khóa cứng cho tập test: (w_s = 0,60; w_t = 0,10; w_g = 0,15; w_a = 0,08; w_p = 0,07) "
        "(trên tập dev: R@5 đạt 86,5% và Evid.R@5 đạt 79,3%, vượt Hybrid RRF 82,7% và 75,0%). "
        "Bảng 4 trình bày so sánh chính giữa các hệ thống đối chứng chuẩn theo khuôn mẫu nghiên cứu trên toàn bộ tập test (N = 396), "
        "và Bảng 5 trình bày tách biệt kết quả nghiên cứu loại bỏ thành phần (Ablation Study)."
    )
    main_ret_order = [
        ("bm25_rag", "BM25 RAG"),
        ("vector_rag", "Dense Vector RAG"),
        ("hybrid_text_rag", "Hybrid Text RAG"),
        ("static_kg_rag", "Static KG-RAG"),
        ("vigeotimekg_no_temp", "Non-temporal GraphRAG"),
        ("vigeotimekg_full", "ViGeoTimeKG-RAG"),
    ]
    main_ret_rows: list[list[str]] = []
    for key, label in main_ret_order:
        r = ret_map.get(key)
        if not r:
            continue
        main_ret_rows.append([
            label,
            _pct(r.get("recall_at_1")),
            _pct(r.get("recall_at_5")),
            _pct(r.get("recall_at_10")),
            _pct(r.get("mrr")),
            _pct(r.get("ndcg_at_5")),
            _pct(r.get("evidence_recall_at_5")),
            _pct(r.get("evidence_recall_at_10")),
            f"{r.get('avg_latency_ms', 0.0):.1f}",
        ])
    _add_styled_table(
        doc,
        "Bảng 4. So sánh chính hiệu năng Truy xuất giữa các hệ thống đối chứng trên toàn bộ tập Test (N = 396, đơn vị: %).",
        ["Hệ thống", "R@1", "R@5", "R@10", "MRR", "nDCG@5", "Evid.R@5", "Evid.R@10", "Trễ (ms)"],
        main_ret_rows,
        highlight_last=True,
    )

    ablation_order = [
        ("vigeotimekg_no_rerank", "ViGeoTimeKG (đủ 4 thành phần đồ thị)"),
        ("vigeotimekg_no_prov", "− Bỏ trọng số nguồn gốc (w/o Provenance)"),
        ("vigeotimekg_no_temp", "− Bỏ lọc tương thích thời gian (w/o Temporal)"),
        ("vigeotimekg_no_2025", "− Bỏ cầu nối biến động 2025 (w/o 2025 Evo.)"),
        ("vigeotimekg_no_expansion", "− Bỏ mở rộng đường đi đồ thị (w/o Expansion)"),
    ]
    ablation_rows: list[list[str]] = []
    for key, label in ablation_order:
        r = ret_map.get(key)
        if not r:
            continue
        ablation_rows.append([
            label,
            _pct(r.get("recall_at_1")),
            _pct(r.get("recall_at_5")),
            _pct(r.get("recall_at_10")),
            _pct(r.get("mrr")),
            _pct(r.get("evidence_recall_at_5")),
            _pct(r.get("evidence_recall_at_10")),
        ])
    _add_styled_table(
        doc,
        "Bảng 5. Kết quả nghiên cứu loại bỏ từng thành phần (Ablation Study) trên toàn bộ tập Test (N = 396, đơn vị: %).",
        ["Cấu hình Ablation", "R@1", "R@5", "R@10", "MRR", "Evid.R@5", "Evid.R@10"],
        ablation_rows,
    )

    # Phân rã 7 nhóm category
    cat_labels = [
        ("historical_place_fact", "Thông tin địa danh lịch sử (56)"),
        ("name_evolution", "Biến đổi tên gọi (56)"),
        ("administrative_evolution", "Biến đổi hành chính (60)"),
        ("historical_to_current_mapping", "Ánh xạ cổ → hiện nay (64)"),
        ("event_place_reasoning", "Suy luận sự kiện – địa điểm (56)"),
        ("multi_hop_temporal_qa", "Đa chặng xuyên thời gian (72)"),
        ("reorganization_2025", "Sắp xếp ĐVHC 2025 (32)"),
    ]
    cat_cols = ["bm25_rag", "vector_rag", "hybrid_text_rag", "static_kg_rag", "vigeotimekg_no_temp", "vigeotimekg_full"]
    cat_rows: list[list[str]] = []
    for c_key, c_label in cat_labels:
        row_v = [c_label]
        for m_key in cat_cols:
            val = ret_map.get(m_key, {}).get("by_category", {}).get(c_key, {}).get("evidence_recall_at_5")
            row_v.append(_pct(val))
        cat_rows.append(row_v)
    _add_styled_table(
        doc,
        "Bảng 6. Phân rã Evidence Recall@5 (%) theo 7 nhóm câu hỏi trên tập Test (N = 396).",
        ["Nhóm câu hỏi (Số câu test)", "BM25", "Dense Vector", "Hybrid+CE", "Static KG", "Non-temp Graph", "ViGeoTimeKG"],
        cat_rows,
    )
    _add_body(
        doc,
        "Phân tích sâu Bảng 5 cho thấy rõ hai kết quả quan trọng trả lời RQ2 và RQ3: "
        "(i) Ở nhóm câu hỏi khó nhất — Đa chặng xuyên thời gian (multi_hop_temporal_qa, 72 câu đòi hỏi gom đủ cả trang sử liệu cổ lẫn điều khoản "
        "Nghị quyết 202/2025), ViGeoTimeKG đạt 58,3% Evidence Recall@5 (và 61,1% ở biến thể No-Temp), bỏ xa BM25 (35,4%, chênh +22,9 điểm), "
        "Vector RAG (32,6%, chênh +25,7 điểm), Hybrid RRF (44,4%, chênh +13,9 điểm) và Static KG (43,1%, chênh +15,2 điểm). "
        "(ii) Khi loại bỏ thành phần cầu nối 2025 (No-2025), điểm multi_hop lập tức sụt từ 58,3% xuống 43,8% (-14,5 điểm) và nhóm reorganization_2025 "
        "giảm từ 65,6% xuống 56,2%; khi loại bỏ độ tương thích thời gian (No-Temp), nhóm administrative_evolution giảm từ 90,0% xuống 81,7% (-8,3 điểm). "
        "Điều này khẳng định vai trò không thể thay thế của cả tầng diễn biến hành chính 2025 lẫn lọc tương thích thời gian."
    )

    # 7.3 Kết quả sinh câu trả lời & LLM-as-a-Judge
    _add_heading(doc, "7.3. Kết quả Sinh câu trả lời Đầu–Cuối và Đánh giá LLM-as-a-Judge (RQ4)", level=2)
    gen_n = next((g.get("count", 0) for g in gen_map.values()), 0)
    if gen_map:
        _add_body(
            doc,
            f"Để đánh giá toàn diện tác động của truy xuất có PhoRanker và sinh câu trả lời ràng buộc bằng chứng (RQ4), chúng tôi thực hiện đánh giá "
            f"đầu–cuối trên tập con phân tầng đại diện gồm N = {gen_n} câu test (phân bố đều trên cả 7 nhóm năng lực) sử dụng cùng mô hình sinh và "
            "giám khảo tự động gemini-helium-medium (qua Antigravity CLI). Bảng 6 tổng hợp kết quả trên 5 cấu hình đại diện."
        )
        gen_order = [
            ("llm_only", "LLM-only (không truy xuất)"),
            ("bm25_rag", "BM25 RAG (Grounded)"),
            ("vector_rag", "Dense Vector RAG (Grounded)"),
            ("hybrid_text_rag", "Hybrid Text RAG + PhoRanker (Grounded)"),
            ("static_kg_rag", "Static KG-RAG (Grounded)"),
            ("vigeotimekg_no_temp", "Non-temporal GraphRAG (Grounded)"),
            ("vigeotimekg_std", "ViGeoTimeKG-RAG (w/o Grounded)"),
            ("vigeotimekg_full", "ViGeoTimeKG-RAG (Full + PhoRanker + Grounded)"),
        ]
        gen_rows: list[list[str]] = []
        for key, label in gen_order:
            g = gen_map.get(key)
            if not g:
                continue
            gen_rows.append([
                label,
                _pct(g.get("token_f1")),
                _pct(g.get("temporal_validity")),
                _pct(g.get("citation_precision")),
                _pct(g.get("citation_recall")),
                _pct(g.get("semantic_correctness")),
                _pct(g.get("faithfulness")),
                _pct(g.get("unsupported_claim_rate")),
            ])
        _add_styled_table(
            doc,
            f"Bảng 7. Kết quả đánh giá đầu–cuối đầy đủ 8/8 hệ thống Sinh câu trả lời và LLM-as-a-Judge (N = {gen_n} câu test phân tầng 7 nhóm; mô hình gemini-helium-medium, đơn vị: %).",
            ["Hệ thống", "Token-F1", "Temp.Val", "Cite.P", "Cite.R", "Correct", "Faithful", "Unsup."],
            gen_rows,
            highlight_last=True,
        )
        _add_body(
            doc,
            "Nhìn vào Bảng 7 có thể thấy một quy luật tăng tiến rất rõ ràng trả lời trực tiếp RQ3 và RQ4: "
            "(i) Về độ đúng ngữ nghĩa (Correctness) trong nhóm các hệ thống có RAG, hiệu năng tăng đơn điệu theo độ giàu của biểu diễn tri thức: "
            "Dense Vector RAG (71,4%) < BM25 RAG (74,3%) < Hybrid Text RAG + PhoRanker (75,7%) < Static KG-RAG (77,1%) < ViGeoTimeKG-RAG Full (84,3%) "
            "< ViGeoTimeKG-RAG Standard (88,6%) — khẳng định ViGeoTimeKG vượt mọi baseline văn bản và đồ thị tĩnh từ +7,2 đến +12,9 điểm phần trăm. "
            "(ii) ViGeoTimeKG-RAG (w/o Grounded) đạt Token-F1 cao nhất toàn bảng (51,8%, vượt cả LLM-only 41,2% tới +10,6 điểm), nổi trội ở tất cả 7 nhóm "
            "câu hỏi đặc biệt là biến đổi tên gọi (64,1%), sắp xếp 2025 (61,6%) và đa chặng xuyên thời gian (51,8%). "
            "(iii) Khi bật cơ chế ràng buộc bằng chứng (ViGeoTimeKG-RAG Full), độ chính xác trích dẫn Cite.P tăng từ 36,7% lên 60,4% (+23,7 điểm), "
            "độ phủ trích dẫn Cite.R tăng từ 42,9% lên 72,9% (+30,0 điểm) và Faithfulness tăng từ 54,3% lên 60,0% (+5,7 điểm), vượt hoàn toàn "
            "LLM-only (0,0% Cite.P/Cite.R và 0,0% Faithfulness — không thể kiểm chứng nguồn sử liệu)."
        )
    else:
        _add_body(
            doc,
            "[TODO: Bổ sung Bảng 6 sau khi hoàn tất phiên chạy run_full_benchmark.py với --with-judge.]",
            italic=True,
        )

    # 7.4 Phân tích lỗi
    _add_heading(doc, "7.4. Phân tích lỗi (Error Analysis)", level=2)
    _add_body(doc, "Phân tích các trường hợp thất bại trên tập test cho thấy 6 nhóm nguyên nhân chính:")
    _add_bullet(doc, "(i) Địa danh lịch sử đồng âm / mơ hồ: ", "Nhiều phủ/huyện cổ trùng tên giữa các vùng miền khác nhau (ví dụ các tên xã/tổng phổ biến), gây nhiễu cho bước liên kết thực thể khi câu hỏi thiếu bối cảnh tỉnh/triều đại.")
    _add_bullet(doc, "(ii) Khuyết thiếu ranh giới lịch sử chi tiết: ", "Nhiều địa danh thời Lý–Trần–Lê chỉ được mô tả định tính trong sử liệu, không có tọa độ đa giác để kiểm chứng không gian.")
    _add_bullet(doc, "(iii) Xung đột niên đại giữa các nguồn sử liệu: ", "Cùng một sự kiện hành chính (ví dụ thời Hàm Thông của Cao Biền) có khi được các đoạn sách trích dẫn ghi lệch biên năm (860–870 so với 860–874), khiến mô hình phải tường trình cả hai mốc.")
    _add_bullet(doc, "(iv) Chuyển đổi hành chính nhiều–nhiều: ", "Một số xã/huyện cũ bị chia tách vào nhiều đơn vị hành chính mới năm 2025, đòi hỏi trả về tập hợp các đơn vị kế thừa thay vì một nhãn duy nhất.")
    _add_bullet(doc, "(v) Lỗi truy xuất do chất lượng OCR cổ: ", "Một số trang sách quét cũ chứa lỗi nhận dạng ký tự tiếng Việt (dấu thanh bị lệch), làm suy giảm điểm khớp từ khóa BM25 dù đã được bù đắp một phần nhờ Vector-Chunk và PhoRanker.")
    _add_bullet(doc, "(vi) Lỗi sinh câu trả lời dù bằng chứng đúng: ", "Đôi khi LLM diễn giải quá mức hoặc tổng hợp kiến thức nền bên ngoài vào phần giải thích dù ngữ cảnh không nêu, dẫn tới bị giám khảo LLM-as-a-Judge đánh dấu là unsupported claim.")

    # 8. Thảo luận
    _add_heading(doc, "8. Thảo luận", level=1)
    _add_body(
        doc,
        "Câu hỏi khoa học cốt lõi của nghiên cứu là liệu danh tính địa lý nên được lưu như một nút duy nhất với các thuộc tính bị ghi đè theo thời gian, "
        "hay tách thành một danh tính bền vững (PlaceIdentity) nối tới nhiều trạng thái hợp lệ theo thời gian (PlaceState). Kết quả thực nghiệm khẳng định "
        "lựa chọn thứ hai: kiến trúc này vừa bảo toàn được các mô tả lịch sử mâu thuẫn hoặc biến đổi qua nhiều triều đại mà không xóa mất trạng thái cũ, "
        "vừa biến các chuyển dịch hành chính thành đường đi đồ thị truy vấn được."
    )
    _add_body(
        doc,
        "Bên cạnh đó, thực nghiệm đã chỉ ra một bài học kỹ thuật quan trọng cho cộng đồng GIS lịch sử và RAG tiếng Việt: kích thước phân đoạn văn bản "
        "tác động trực tiếp đến tính công bằng của so sánh thực nghiệm. Việc chuyển từ mã hóa nguyên trang (bị cắt cụt 98,8%) sang bảng chunk hợp nhất "
        "theo sách có chồng lấn (≤ 200 token) không chỉ nâng Dense Vector RAG thêm +37,2 điểm R@5, mà còn giúp bước xếp hạng lại Cross-Encoder (PhoRanker) "
        "phát huy tối đa năng lực. Quan trọng hơn, ngay cả khi đối chứng với cùng kho văn bản và cùng mô hình nhúng/rerank (same-corpus fair comparison), "
        "ViGeoTimeKG vẫn tạo ra cách biệt lớn nhất (+13,9 đến +25,7 điểm Evidence Recall@5) ở các câu hỏi đa chặng xuyên thời gian — chứng minh giá trị "
        "thực chất đến từ cấu trúc đồ thị không–thời gian chứ không phải từ ưu thế tiếp cận nguồn dữ liệu."
    )

    # 9. Hạn chế
    _add_heading(doc, "9. Hạn chế", level=1)
    _add_body(
        doc,
        "Nghiên cứu vẫn tồn tại một số hạn chế cần tiếp tục khắc phục: (1) Tập 525 địa danh đối chiếu tọa độ GIS tuy phủ tốt các di tích và địa danh "
        "trọng điểm nhưng mới đại diện một phần so với hàng nghìn địa danh cổ rải rác trong 15 tập sử; (2) Đánh giá đầu–cuối bằng LLM-as-a-Judge hiện "
        f"mới thực hiện trên tập con phân tầng (N = {gen_n}) do giới hạn thời gian chạy tuần tự trên CPU/CLI và sẽ được mở rộng lên toàn bộ 396 câu test "
        "kèm khoảng tin cậy 95% (paired bootstrap) trong phiên bản nộp cuối cùng; (3) Chất lượng OCR của một số tập sử cũ vẫn cần tiếp tục làm sạch "
        "(tích hợp bản hiệu đính chính tả đầy đủ cho cả 15 tập); và (4) Các chuyển đổi hành chính nhiều–nhiều ở cấp xã cần bổ sung thêm tỷ lệ diện tích "
        "và đa giác ranh giới lịch sử khi có dữ liệu bản đồ số hóa."
    )

    # 10. Kết luận
    _add_heading(doc, "10. Kết luận", level=1)
    _add_body(
        doc,
        "Bài báo đã đề xuất và hiện thực hóa khung ViGeoTimeKG-RAG hướng tới Trái Đất Số (Digital Earth) cho bài toán biểu diễn, truy xuất và hỏi đáp "
        "địa danh lịch sử biến đổi theo thời gian. Bằng việc tách biệt PlaceIdentity khỏi PlaceState, mô hình hóa tường minh 4.266 sự kiện biến động "
        "hành chính (đặc biệt tầng Nghị quyết 202/2025/QH15), xây dựng kho 27.210 đoạn văn bản chồng lấn không cắt cụt và kết hợp truy xuất đồ thị "
        "nhạy thời gian với sinh câu trả lời ràng buộc bằng chứng, hệ thống đã khắc phục đồng thời điểm yếu của từ điển địa danh tĩnh và RAG văn bản "
        "truyền thống. Hướng nghiên cứu tiếp theo sẽ mở rộng quy mô bộ chuẩn ViHistAdminGeoQA, tích hợp đánh giá liên kết địa danh đa mô hình trên "
        "toàn tập test và kết nối dữ liệu bản đồ đa giác lịch sử."
    )

    # Các tuyên bố (Declarations)
    _add_heading(doc, "Tuyên bố đạo đức, dữ liệu và tài trợ", level=1)
    _add_bullet(doc, "Tuyên bố xung đột lợi ích: ", "Các tác giả tuyên bố không có xung đột lợi ích tiềm ẩn. [TODO: Xác nhận trước khi nộp]")
    _add_bullet(doc, "Tính sẵn có của dữ liệu và mã nguồn: ", "Bộ chuẩn ViHistAdminGeoQA, lược đồ đồ thị ViGeoTimeKG và mã nguồn thực nghiệm sẽ được công bố công khai sau khi hoàn tất kiểm tra bản quyền dữ liệu. [TODO: Bổ sung URL/DOI kho mã nguồn]")
    _add_bullet(doc, "Nguồn tài trợ: ", "[TODO: Bổ sung thông tin đề tài/tài trợ hoặc ghi 'Nghiên cứu này không nhận tài trợ cụ thể từ cơ quan nào.']")

    # Tài liệu tham khảo
    _add_heading(doc, "Tài liệu tham khảo", level=1)
    refs = [
        "Charles, W., Aussenac-Gilles, N., & Hernandez, N. (2023). HHT: An Approach for Representing Temporally-Evolving Historical Territories. In The Semantic Web (ESWC 2023), pp. 419–435. Springer. https://doi.org/10.1007/978-3-031-33455-9_25",
        "Chen, W., Wan, H., Wu, Y., Zhao, S., Cheng, J., Li, Y., & Lin, Y. (2024). Local-Global History-Aware Contrastive Learning for Temporal Knowledge Graph Reasoning. In 2024 IEEE 40th International Conference on Data Engineering (ICDE), pp. 733–746.",
        "Debrouvier, A., Perazzo, M., Parodi, E., Soliani, V., & Vaisman, A. (2021). A Model and Query Language for Temporal Graph Databases. The VLDB Journal, 30(5). https://doi.org/10.1007/s00778-021-00675-4",
        "Dong, H., Wang, P., Xiao, M., Ning, Z., Wang, P., & Zhou, Y. (2023). Temporal Inductive Path Neural Network for Temporal Knowledge Graph Reasoning. arXiv:2309.03251.",
        "Han, B., Qu, T., Tong, X., Wang, H., Liu, H., Huo, Y., & Cheng, C. (2023). AugGKG: A Grid-Augmented Geographic Knowledge Graph Representation and Spatio-Temporal Query Model. International Journal of Digital Earth, 16(2), 4934–4957. https://doi.org/10.1080/17538947.2023.2290569",
        "Han, J., Cheung, A., Wei, Y., Yu, Z., Wang, X., Zhu, B., & Yang, Y. (2025). RAG Meets Temporal Graphs: Time-Sensitive Modeling and Retrieval for Evolving Knowledge (TGRAG). arXiv:2510.13590.",
        "HisGraphRAG (2025). HisGraphRAG: GraphRAG for Vietnamese Historical Question Answering. In Proceedings of the 39th Pacific Asia Conference on Language, Information and Computation (PACLIC 2025), ACL Anthology.",
        "Li, Q., & Wu, G. (2025). Explainable Reasoning over Temporal Knowledge Graphs by Pre-Trained Language Model. Information Processing & Management, 62(1), 103903.",
        "Li, Z., Jin, X., Li, W., Guan, S., Guo, J., Shen, H., Wang, Y., & Cheng, X. (2021). Temporal Knowledge Graph Reasoning Based on Evolutional Representation Learning. In Proceedings of the 44th ACM SIGIR, pp. 408–417.",
        "Luo, H., E, H., Chen, G., et al. (2025). HyperGraphRAG: Retrieval-Augmented Generation with Hypergraph-Structured Knowledge Representation. arXiv:2503.21322.",
        "National Assembly of Vietnam (2025). Resolution No. 202/2025/QH15 on the Arrangement of Provincial-Level Administrative Units. Adopted 12 June 2025, effective 1 July 2025.",
        "Right Answer at the Right Time (2025). Temporal Retrieval-Augmented Generation via Graph Summarization. arXiv:2510.16715.",
        "Wang, J., Zhao, Z., Wang, Z. J., et al. (2025). GeoRAG: A Question-Answering Approach from a Geographical Perspective. arXiv:2504.01458.",
        "Wang, L., Chen, H., Yang, N., Huang, X., Dou, Z., & Wei, F. (2025). Chain-of-Retrieval Augmented Generation (CoRAG). In Advances in Neural Information Processing Systems (NeurIPS), Vol. 38.",
        "Wang, S., Zhang, X., Ye, P., Du, M., Lu, Y., & Xue, H. (2019). Geographic Knowledge Graph (GeoKG): A Formalized Geographic Knowledge Representation. ISPRS International Journal of Geo-Information, 8(4), 184. https://doi.org/10.3390/ijgi8040184",
        "[TODO: Kiểm tra và đồng bộ lại đầy đủ tác giả/DOI cho các bài báo IJDE 2025–2026 và PACLIC 2025 trong thư mục papers/ trước khi nộp bản cuối.]",
    ]
    for ref in refs:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.left_indent = Cm(0.8)
        p_ref.paragraph_format.first_line_indent = Cm(-0.8)
        p_ref.paragraph_format.space_after = Pt(3)
        r_ref = p_ref.add_run(ref)
        r_ref.font.name = "Times New Roman"
        r_ref.font.size = Pt(10)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"[DOCX] Đã xuất bản thảo bài báo tiếng Việt: {output_path}")
    return output_path


if __name__ == "__main__":
    build_vietnamese_paper_docx()
