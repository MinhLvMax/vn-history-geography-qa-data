# vn-history-geography-qa-data (ViHistAdminGeoQA & ViGeoTimeKG-RAG)

Bộ dữ liệu chuẩn **ViHistAdminGeoQA** (500 câu hỏi Hỏi–Đáp Lịch sử – Địa lý hành chính Việt Nam) cùng toàn bộ mã nguồn xây dựng đồ thị tri thức không–thời gian (**ViGeoTimeKG**), công cụ gán nhãn bán tự động, chia đoạn văn bản và đánh giá truy xuất / sinh câu trả lời (RAG).

## Tổng quan bộ Benchmark

- **Quy mô:** 500 câu hỏi (`104 dev` / `396 test`, 0% rò rỉ nhóm `benchmark_group`), 590 bằng chứng trích nguyên văn từ bộ sách *Lịch sử Việt Nam* (15 tập) và Nghị quyết 202/2025/QH15 về sắp xếp đơn vị hành chính cấp tỉnh năm 2025.
- **Khoảng niên đại:** `-221` đến `2025`.
- **7 nhóm câu hỏi:**
  1. `historical_place_fact` (70) — Thông tin trực tiếp về địa danh
  2. `name_evolution` (70) — Biến đổi tên gọi địa danh
  3. `administrative_evolution` (80) — Biến đổi hành chính – phân cấp
  4. `historical_to_current_mapping` (80) — Ánh xạ địa danh cổ → hiện nay
  5. `event_place_reasoning` (70) — Suy luận sự kiện – địa điểm
  6. `multi_hop_temporal_qa` (90) — Hỏi đáp đa chặng xuyên thời gian
  7. `reorganization_2025` (40) — Sắp xếp đơn vị hành chính 2025

## Cấu trúc thư mục

```text
.
├── config.py               # Cấu hình trung tâm (đường dẫn, biến môi trường, quota benchmark)
├── sql/                    # Schema SQL khởi tạo các bảng SQLite cho benchmark & chunk
├── p10_annotation/         # Công cụ Streamlit gán nhãn, kiểm duyệt xung đột & LLM-as-a-Judge
├── p15_chunking/           # Pipeline chia đoạn có overlap & nhúng vector (local / Colab)
├── p20_vigeotimekg/        # Pipeline xây dựng đồ thị tri thức không–thời gian ViGeoTimeKG
├── p30_experiments/        # Framework đánh giá truy xuất (BM25, Vector, Hybrid, KG) & End-to-End RAG
├── scripts/                # Tiện ích khởi tạo bảng, xuất & kiểm định benchmark
├── exports/                # Dữ liệu benchmark đã xuất (JSON/JSONL), báo cáo & notebook Colab
├── .env.example            # Mẫu biến môi trường
└── requirements.txt        # Thư viện Python cần thiết
```

> **Lưu ý về dữ liệu cục bộ:** Thư mục `p00_data/` (chứa CSDL SQLite `vn_history_geography.db`, `vigeotimekg.db` và dữ liệu nguồn thô) cùng các tệp nhúng vector nặng trong `exports/colab/` (`*.npz`, `*.gz`, `*.zip`) được loại trừ khỏi Git do vượt giới hạn dung lượng.

## Cài đặt môi trường

Yêu cầu **Python 3.12+**:

```bash
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
# source .venv/bin/activate

pip install -r requirements.txt
```

Sao chép `.env.example` thành `.env` và điền khóa API tương ứng (chỉ cần điền provider bạn sử dụng):

```bash
cp .env.example .env
```

## Các lệnh chính

```bash
# 1. Khởi tạo các bảng benchmark trong SQLite
python scripts/init_benchmark_tables.py

# 2. Mở giao diện Streamlit gán nhãn / duyệt xung đột
python p10_annotation/entrypoint/run_annotation_ui.py
python p10_annotation/entrypoint/run_conflict_review_ui.py

# 3. Chia đoạn có overlap và nhúng vector
python p15_chunking/entrypoint/build_chunks.py

# 4. Xây dựng đồ thị ViGeoTimeKG và xuất thống kê
python p20_vigeotimekg/entrypoint/build_vigeotimekg.py

# 5. Đánh giá truy xuất (không tốn token LLM)
python p30_experiments/entrypoint/run_retrieval_eval.py --split test --top-k 10

# 6. Chạy đánh giá đầu–cuối (Retrieve → Generate → Judge)
python p30_experiments/entrypoint/run_full_benchmark.py --provider groq --split test

# 7. Xuất & kiểm định bộ benchmark ra exports/
python scripts/export_benchmark.py
python scripts/verify_benchmark.py
```
