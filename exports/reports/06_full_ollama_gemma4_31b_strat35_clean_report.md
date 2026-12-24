# Kết quả đánh giá đầu-cuối QA (Full Benchmark — `test`, N=35)

- **Thời điểm chạy:** `2026-12-24 11:49:40`

## 1. So sánh tổng thể giữa các hệ thống (%)

| Hệ thống | Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `llm_only` | **48.4** | 76.7 | 0.0 | 0.0 | **25.7** | 0.0 | 100.0 | 958 |
| `bm25_rag` | **62.6** | 74.8 | 65.7 | 65.7 | **75.7** | 98.6 | 2.9 | 977 |
| `vector_rag` | **58.4** | 70.5 | 60.5 | 65.7 | **70.0** | 98.6 | 2.9 | 1051 |
| `hybrid_text_rag` | **62.9** | 71.9 | 67.4 | 71.4 | **72.9** | 97.1 | 5.7 | 1002 |
| `static_kg_rag` | **61.9** | 74.8 | 72.9 | 71.4 | **77.1** | 95.7 | 5.7 | 1034 |
| `vigeotimekg_full` | **62.1** | 71.4 | 64.3 | 67.1 | **82.9** | 100.0 | 0.0 | 2193 |

## 2. Phân rã `Token-F1` (%) theo 7 nhóm `category`

| Nhóm `category` | `llm_only` | `bm25_rag` | `vector_rag` | `hybrid_text_rag` | `static_kg_rag` | `vigeotimekg_full` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 58.5 | 70.3 | 61.9 | 74.1 | 72.6 | 71.1 |
| `name_evolution` | 64.0 | 75.0 | 66.2 | 74.7 | 74.0 | 64.2 |
| `administrative_evolution` | 62.4 | 72.9 | 59.8 | 61.5 | 69.0 | 58.0 |
| `historical_to_current_mapping` | 39.2 | 49.5 | 58.1 | 69.4 | 48.7 | 60.7 |
| `event_place_reasoning` | 47.6 | 59.0 | 50.7 | 47.0 | 58.6 | 65.3 |
| `multi_hop_temporal_qa` | 33.6 | 38.2 | 38.7 | 40.2 | 41.2 | 45.1 |
| `reorganization_2025` | 33.9 | 73.5 | 73.5 | 73.6 | 69.4 | 70.3 |
