# 01. Thống kê tổng quan bộ Benchmark QA (ViHistAdminGeoQA)

- **Thời điểm xuất báo cáo:** `2026-12-22 20:03:55`
- **Nguồn CSDL:** `00_data/vn_history_geography.db`

## 1. Quy mô tổng quát

| Chỉ số | Giá trị |
| :--- | ---: |
| Tổng số câu hỏi (`qa_question`) | **500** |
| Tổng số cụm chủ đề/địa danh (`benchmark_group`) | **343** |
| Phân chia tập `dev` / `test` (câu hỏi) | **104** (20.8%) / **396** (79.2%) |
| Phân chia tập `dev` / `test` (nhóm `group_id`) | **60** / **283** |
| Rò rỉ nhóm giữa `dev` và `test` (Group Leakage) | **0** |
| Tổng số bằng chứng (`qa_evidence`) | **590** (TB 1.18 bằng chứng/câu) |
| Bằng chứng trích nguyên văn từ sách (*Lịch sử Việt Nam* 15 tập) | **444** (trên **355** trang / 9,052 trang kho) |
| Bằng chứng từ văn bản chính thức (Nghị quyết 202/2025/QH15) | **146** |
| Số câu có từ 2 bằng chứng trở lên (đa chặng / đối chiếu) | **90** (18.0%) |
| Số câu có ràng buộc mốc thời gian tường minh (`from_year`/`to_year`/`exact_date`) | **316** (63.2%) |
| Khoảng niên đại bao phủ | **-221 → 2025** |
| Độ dài trung bình câu hỏi / đáp án chuẩn (số từ) | **27.2** từ / **23.6** từ |

## 2. Phân bố theo 7 nhóm `category`

| Nhóm `category` | Mô tả tiếng Việt | Tổng | Tỷ lệ | `dev` | `test` | Có mốc năm | Đa bằng chứng | TB từ câu hỏi | TB từ đáp án |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | Thông tin trực tiếp về địa danh | **70** | 14.0% | 14 | 56 | 7 | 0 | 20.9 | 13.6 |
| `name_evolution` | Biến đổi tên gọi địa danh | **70** | 14.0% | 14 | 56 | 29 | 0 | 25.6 | 19.2 |
| `administrative_evolution` | Biến đổi hành chính – phân cấp | **80** | 16.0% | 20 | 60 | 80 | 0 | 28.9 | 31.5 |
| `historical_to_current_mapping` | Ánh xạ địa danh cổ → hiện nay | **80** | 16.0% | 16 | 64 | 0 | 0 | 25.4 | 15.0 |
| `event_place_reasoning` | Suy luận sự kiện – địa điểm | **70** | 14.0% | 14 | 56 | 70 | 0 | 21.4 | 18.5 |
| `multi_hop_temporal_qa` | Hỏi đáp đa chặng xuyên thời gian | **90** | 18.0% | 18 | 72 | 90 | 90 | 37.3 | 38.0 |
| `reorganization_2025` | Sắp xếp đơn vị hành chính 2025 | **40** | 8.0% | 8 | 32 | 40 | 0 | 27.9 | 27.3 |

## 3. Phân bố bằng chứng theo 15 tập sách *Lịch sử Việt Nam* & Nguồn ngoài

| Nguồn | Giai đoạn | Số trang được trích | Số bằng chứng |
| :--- | :--- | ---: | ---: |
| Tập 01 | Từ khởi thủy đến thế kỷ X | 31 | 38 |
| Tập 02 | Từ thế kỷ X đến thế kỷ XIV | 68 | 88 |
| Tập 03 | Từ thế kỷ XV đến thế kỷ XVI | 59 | 71 |
| Tập 04 | Từ thế kỷ XVII đến thế kỷ XVIII | 59 | 73 |
| Tập 05 | Từ năm 1802 đến năm 1858 | 34 | 38 |
| Tập 06 | Từ năm 1858 đến năm 1896 | 25 | 31 |
| Tập 07 | Từ năm 1897 đến năm 1918 | 10 | 11 |
| Tập 08 | Từ năm 1919 đến năm 1930 | 10 | 13 |
| Tập 09 | Từ năm 1930 đến năm 1945 | 13 | 19 |
| Tập 10 | Từ năm 1945 đến năm 1950 | 14 | 25 |
| Tập 11 | Từ năm 1951 đến năm 1954 | 11 | 11 |
| Tập 12 | Từ năm 1954 đến năm 1965 | 7 | 9 |
| Tập 13 | Từ năm 1965 đến năm 1975 | 6 | 6 |
| Tập 14 | Từ năm 1975 đến năm 1986 | 6 | 9 |
| Tập 15 | Từ năm 1986 đến năm 2000 | 2 | 2 |
| Nghị quyết 202/2025/QH15 (nguồn ngoài) | Sắp xếp ĐVHC cấp tỉnh 2025 | — | 146 |
| **Tổng cộng** | | **355 trang sách** | **590 bằng chứng** |
