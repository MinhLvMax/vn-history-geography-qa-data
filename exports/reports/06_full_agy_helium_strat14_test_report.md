# Kết quả đánh giá đầu-cuối QA (Full Benchmark — `test`, N=14)

- **Thời điểm chạy:** `2026-12-23 22:08:05`

## 1. So sánh tổng thể giữa các hệ thống (%)

| Hệ thống | Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `llm_only` | **38.8** | 79.7 | 0.0 | 0.0 | **92.9** | 0.0 | 100.0 | 20789 |
| `bm25_rag` | **25.1** | 63.8 | 58.3 | 67.9 | **78.6** | 60.7 | 57.1 | 10773 |
| `hybrid_text_rag` | **25.9** | 60.8 | 50.8 | 78.6 | **64.3** | 85.7 | 28.6 | 10732 |
| `vigeotimekg_std` | **48.0** | 70.8 | 39.3 | 46.4 | **85.7** | 53.6 | 71.4 | 9900 |
| `vigeotimekg_full` | **25.6** | 63.7 | 58.6 | 75.0 | **75.0** | 50.0 | 78.6 | 11217 |

## 2. Phân rã `Token-F1` (%) theo 7 nhóm `category`

| Nhóm `category` | `llm_only` | `bm25_rag` | `hybrid_text_rag` | `vigeotimekg_std` | `vigeotimekg_full` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 24.0 | 19.8 | 17.1 | 66.0 | 20.5 |
| `name_evolution` | 47.1 | 18.3 | 22.7 | 60.0 | 19.4 |
| `administrative_evolution` | 44.7 | 21.4 | 28.6 | 37.8 | 27.5 |
| `historical_to_current_mapping` | 19.3 | 14.9 | 15.1 | 19.6 | 11.3 |
| `event_place_reasoning` | 37.5 | 21.3 | 8.8 | 45.9 | 19.5 |
| `multi_hop_temporal_qa` | 47.8 | 32.3 | 36.8 | 41.9 | 35.5 |
| `reorganization_2025` | 50.9 | 48.0 | 52.0 | 64.4 | 45.6 |
