# 02. Báo cáo kiểm định Vòng 1 bằng 3 LLM độc lập (Pre-Adjudication Audit)

- **Thời điểm chụp số liệu:** `2026-12-22 20:03:55`
- **Tổng số phiếu chấm LLM Vòng 1:** `1,500` phiếu (3 mô hình × 500 câu)
- **Số phiếu chấm người thật (`human`) hiện có:** `0`

> **Lưu ý cho bài báo:** Đây là kết quả đánh giá độc lập **Vòng 1 (trước khi chỉnh sửa thủ công)** dùng để báo cáo quy trình *Multi-LLM Pre-Screening & Quality Control*.

## 1. Tổng hợp kết quả theo từng mô hình LLM

| Mô hình (`annotator_id`) | Tổng | `verified` | `needs_revision` | `rejected` | Tỷ lệ đạt | TB Đáp án | TB Bằng chứng | TB Thời gian |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `agy:gemini-helium-medium:medium` | 500 | **454** | 46 | 0 | **90.8%** | 1.998 | 1.970 | 1.934 |
| `groq:openai/gpt-oss-120b` | 500 | **492** | 8 | 0 | **98.4%** | 1.986 | 1.988 | 1.998 |
| `ollama:beam:cloud` | 500 | **414** | 86 | 0 | **82.8%** | 1.986 | 1.974 | 1.844 |

## 2. Phân bố thang điểm `0 / 1 / 2` theo 3 tiêu chí chấm

| Mô hình (`annotator_id`) | Đáp án (2 / 1 / 0) | Bằng chứng (2 / 1 / 0) | Thời gian (2 / 1 / 0) |
| :--- | :---: | :---: | :---: |
| `agy:gemini-helium-medium:medium` | 499 / 1 / 0 | 485 / 15 / 0 | 467 / 33 / 0 |
| `groq:openai/gpt-oss-120b` | 493 / 7 / 0 | 494 / 6 / 0 | 499 / 1 / 0 |
| `ollama:beam:cloud` | 493 / 7 / 0 | 487 / 13 / 0 | 422 / 78 / 0 |

## 3. Mức độ đồng thuận giữa 3 LLM trên toàn bộ 500 câu

| Nhóm kết luận (3 LLM) | Số câu | Tỷ lệ | Ý nghĩa xử lý |
| :--- | ---: | ---: | :--- |
| **0/3 gắn cờ** (3/3 đồng thuận `verified` & `2/2/2`) | **395** | **79.0%** | Độ tin cậy cao, dùng cho kiểm tra mẫu & chốt Gold |
| **1/3 gắn cờ** (2 đạt, 1 `needs_revision`) | **74** | 14.8% | Bất đồng nhẹ, rà nhanh theo ghi chú của 1 model |
| **2/3 gắn cờ** (1 đạt, 2 `needs_revision`) | **27** | 5.4% | Bất đồng mạnh, ưu tiên kiểm tra kỹ |
| **3/3 gắn cờ** (cả 3 cùng `needs_revision`) | **4** | 0.8% | Ưu tiên cao nhất — gần như chắc chắn cần sửa |
| **Tổng số câu đưa vào kiểm duyệt thủ công (≥1 cờ)** | **105** | **21.0%** | Tập Adjudication thủ công |

## 4. Chỉ số đồng thuận liên người chấm (Inter-Annotator Agreement — IAA)

### 4.1. Fleiss' Kappa (3 mô hình LLM)

| Tiêu chí đánh giá | Fleiss' Kappa (κ) |
| :--- | ---: |
| Kết luận tổng (`status`: verified vs. needs_revision) | **0.2043** |
| Độ đúng đáp án (`correctness`: 0/1/2) | **-0.0101** |
| Độ đầy đủ bằng chứng (`evidence_sufficiency`: 0/1/2) | **0.3379** |
| Độ chuẩn mốc thời gian (`temporal_correctness`: 0/1/2) | **0.1702** |

### 4.2. Đồng thuận từng cặp mô hình (Pairwise Agreement & Cohen's Kappa cho `status`)

| Cặp mô hình | Đồng thuận thô (%) | Cohen's Kappa (κ) |
| :--- | ---: | ---: |
| `agy:gemini-helium-medium:medium` vs. `groq:openai/gpt-oss-120b` | **90.80%** | **0.1243** |
| `agy:gemini-helium-medium:medium` vs. `ollama:beam:cloud` | **86.00%** | **0.3975** |
| `groq:openai/gpt-oss-120b` vs. `ollama:beam:cloud` | **82.80%** | **0.0575** |

## 5. Phân bố câu bị gắn cờ theo 7 nhóm `category`

| Nhóm `category` | Tổng | 3/3 Đạt | 1/3 Cờ | 2/3 Cờ | 3/3 Cờ | Tổng cần rà (≥1 cờ) | Tỷ lệ cần rà |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 70 | 56 | 5 | 9 | 0 | **14** | 20.0% |
| `name_evolution` | 70 | 60 | 8 | 2 | 0 | **10** | 14.3% |
| `administrative_evolution` | 80 | 72 | 5 | 2 | 1 | **8** | 10.0% |
| `historical_to_current_mapping` | 80 | 56 | 17 | 7 | 0 | **24** | 30.0% |
| `event_place_reasoning` | 70 | 62 | 6 | 0 | 2 | **8** | 11.4% |
| `multi_hop_temporal_qa` | 90 | 50 | 32 | 7 | 1 | **40** | 44.4% |
| `reorganization_2025` | 40 | 39 | 1 | 0 | 0 | **1** | 2.5% |

- **Phân bổ câu cần rà theo split:** `dev` = **31** câu · `test` = **74** câu.

## 6. Gợi ý đoạn mô tả số liệu đưa vào bài báo (EN Draft)

> *To ensure benchmark reliability prior to manual adjudication, all 500 candidate QA pairs were independently audited by three heterogeneous LLM judges (`agy:gemini-helium-medium`, `groq:openai/gpt-oss-120b`, and `ollama:beam:cloud`), yielding 1,500 structured quality assessments across answer correctness, evidence sufficiency, and temporal accuracy. Of the 500 items, 395 (79.0%) achieved unanimous 3/3 verification with perfect 2/2/2 scores, whereas 105 (21.0%) were flagged by at least one judge (4 by all three, 27 by two, and 74 by one) and routed to human adjudication.*
