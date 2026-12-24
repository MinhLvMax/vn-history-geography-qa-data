# Kết quả đánh giá đầu-cuối QA (Full Benchmark — `test`, N=35)

- **Thời điểm chạy:** `2026-12-24 02:06:50`

## 1. So sánh tổng thể giữa các hệ thống (%)

| Hệ thống | Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `llm_only` | **41.2** | 77.8 | 0.0 | 0.0 | **97.1** | 0.0 | 100.0 | 17558 |
| `bm25_rag` | **28.1** | 67.7 | 58.0 | 70.0 | **74.3** | 58.6 | 57.1 | 9552 |
| `vector_rag` | **27.4** | 63.4 | 54.9 | 67.1 | **71.4** | 88.6 | 22.9 | 10003 |
| `hybrid_text_rag` | **27.5** | 62.9 | 57.3 | 82.9 | **75.7** | 81.4 | 37.1 | 9789 |
| `static_kg_rag` | **26.3** | 64.9 | 63.2 | 74.3 | **77.1** | 61.4 | 57.1 | 9951 |
| `vigeotimekg_no_temp` | **28.8** | 68.4 | 58.9 | 74.3 | **84.3** | 58.6 | 65.7 | 9859 |
| `vigeotimekg_std` | **51.8** | 74.6 | 36.7 | 42.9 | **88.6** | 54.3 | 65.7 | 8348 |
| `vigeotimekg_full` | **26.9** | 65.1 | 60.4 | 72.9 | **84.3** | 60.0 | 65.7 | 9593 |

## 2. Phân rã `Token-F1` (%) theo 7 nhóm `category`

| Nhóm `category` | `llm_only` | `bm25_rag` | `vector_rag` | `hybrid_text_rag` | `static_kg_rag` | `vigeotimekg_no_temp` | `vigeotimekg_std` | `vigeotimekg_full` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 41.8 | 20.0 | 17.9 | 17.0 | 16.0 | 16.9 | 45.9 | 16.6 |
| `name_evolution` | 53.8 | 25.9 | 23.9 | 26.0 | 22.9 | 23.3 | 64.1 | 21.8 |
| `administrative_evolution` | 37.5 | 28.9 | 29.5 | 28.1 | 24.1 | 29.6 | 44.8 | 25.2 |
| `historical_to_current_mapping` | 23.4 | 14.7 | 15.3 | 17.1 | 14.1 | 14.1 | 41.3 | 15.1 |
| `event_place_reasoning` | 31.2 | 26.1 | 18.7 | 20.8 | 22.4 | 37.0 | 53.0 | 32.7 |
| `multi_hop_temporal_qa` | 51.3 | 28.7 | 33.1 | 32.5 | 28.9 | 34.9 | 51.8 | 36.1 |
| `reorganization_2025` | 49.1 | 52.5 | 53.5 | 51.1 | 55.7 | 45.9 | 61.6 | 41.2 |
