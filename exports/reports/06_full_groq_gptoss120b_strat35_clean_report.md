# Kết quả đánh giá đầu-cuối QA (Full Benchmark — `test`, N=35)

- **Thời điểm chạy:** `2026-12-24 12:23:20`

## 1. So sánh tổng thể giữa các hệ thống (%)

| Hệ thống | Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `llm_only` | **47.7** | 72.9 | 0.0 | 0.0 | **8.6** | 7.1 | 94.3 | 1094 |
| `bm25_rag` | **59.2** | 61.9 | 54.3 | 54.3 | **72.9** | 92.9 | 11.4 | 956 |
| `hybrid_text_rag` | **59.6** | 64.3 | 28.1 | 28.6 | **75.7** | 90.0 | 14.3 | 726 |
| `static_kg_rag` | **61.0** | 57.6 | 55.7 | 52.9 | **75.7** | 91.4 | 11.4 | 1176 |
| `vigeotimekg_full` | **63.1** | 62.4 | 57.1 | 58.6 | **81.4** | 91.4 | 11.4 | 1538 |

## 2. Phân rã `Token-F1` (%) theo 7 nhóm `category`

| Nhóm `category` | `llm_only` | `bm25_rag` | `hybrid_text_rag` | `static_kg_rag` | `vigeotimekg_full` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 40.5 | 68.2 | 68.2 | 70.4 | 69.4 |
| `name_evolution` | 64.4 | 71.2 | 72.8 | 73.3 | 74.2 |
| `administrative_evolution` | 53.5 | 63.4 | 64.3 | 61.9 | 58.2 |
| `historical_to_current_mapping` | 53.8 | 61.8 | 62.9 | 50.8 | 60.1 |
| `event_place_reasoning` | 33.8 | 44.6 | 44.9 | 55.2 | 54.4 |
| `multi_hop_temporal_qa` | 43.5 | 43.2 | 39.9 | 41.5 | 47.1 |
| `reorganization_2025` | 44.2 | 61.8 | 64.0 | 74.1 | 78.0 |
