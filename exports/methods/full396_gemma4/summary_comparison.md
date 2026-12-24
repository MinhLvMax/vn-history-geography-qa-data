# Tổng hợp So sánh các Phương pháp (`full396_gemma4` — `test`, N=396)

- **Thời điểm tổng hợp:** `2026-12-24 19:19:50`
- **Số phương pháp đã có kết quả:** `6` (llm_only, bm25_rag, vector_rag, hybrid_text_rag, static_kg_rag, vigeotimekg_full)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `seed=42`

## 1. So sánh tầng Truy xuất (Retrieval, %)

| Phương pháp | R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | Evid.R@5 | Evid.R@10 | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `bm25_rag` | 53.0 | 66.2 | **71.2** | 79.3 | **60.9** | 59.7 | **67.5** | 74.9 | 95.1 |
| `vector_rag` | 43.9 | 60.1 | **66.2** | 72.5 | **53.1** | 52.3 | **61.2** | 67.4 | 122.4 |
| `hybrid_text_rag` | 63.6 | 79.3 | **82.1** | 85.1 | **71.9** | 69.3 | **76.1** | 80.3 | 6045.2 |
| `static_kg_rag` | 53.8 | 70.5 | **76.5** | 83.3 | **63.3** | 62.4 | **72.1** | 78.4 | 76.2 |
| `vigeotimekg_full` | 65.9 | 81.1 | **83.3** | 86.6 | **73.7** | 72.2 | **79.7** | 82.7 | 12684.2 |

## 2. So sánh tầng Sinh câu trả lời (End-to-End QA, %)

| Phương pháp | Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `llm_only` | **51.0** | 80.5 | 0.0 | 0.0 | **25.8** | **1.0** | 100.0 | 1329 |
| `bm25_rag` | **60.9** | 77.5 | 65.6 | 66.2 | **72.2** | **97.0** | 5.3 | 1266 |
| `vector_rag` | **57.0** | 80.1 | 59.7 | 58.5 | **61.1** | **99.1** | 1.5 | 1194 |
| `hybrid_text_rag` | **62.3** | 80.5 | 71.2 | 70.8 | **73.5** | **98.0** | 4.0 | 1239 |
| `static_kg_rag` | **63.6** | 78.9 | 70.9 | 71.3 | **77.4** | **95.8** | 7.8 | 1335 |
| `vigeotimekg_full` | **67.2** | 81.2 | 77.0 | 78.4 | **87.5** | **98.9** | 1.8 | 1361 |

## 3. Phân rã `Correctness` (%) theo 7 nhóm `category`

| Nhóm `category` | `llm_only` | `bm25_rag` | `vector_rag` | `hybrid_text_rag` | `static_kg_rag` | `vigeotimekg_full` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 24.1 | 58.0 | 45.5 | 63.4 | 74.1 | 71.4 |
| `name_evolution` | 28.6 | 80.4 | 75.9 | 91.1 | 80.4 | 92.0 |
| `administrative_evolution` | 21.7 | 87.5 | 70.0 | 83.3 | 87.5 | 95.8 |
| `historical_to_current_mapping` | 25.8 | 82.0 | 71.9 | 86.7 | 88.3 | 96.9 |
| `event_place_reasoning` | 31.2 | 82.1 | 57.1 | 70.5 | 83.9 | 91.1 |
| `multi_hop_temporal_qa` | 27.1 | 36.8 | 30.6 | 38.2 | 45.8 | 74.3 |
| `reorganization_2025` | 18.8 | 96.9 | 100.0 | 100.0 | 96.9 | 96.9 |

## 4. Phân rã `Token-F1` (%) theo 7 nhóm `category`

| Nhóm `category` | `llm_only` | `bm25_rag` | `vector_rag` | `hybrid_text_rag` | `static_kg_rag` | `vigeotimekg_full` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 51.7 | 53.9 | 51.6 | 57.8 | 60.9 | 58.7 |
| `name_evolution` | 60.4 | 66.8 | 66.3 | 72.3 | 67.1 | 73.3 |
| `administrative_evolution` | 50.4 | 66.4 | 59.4 | 65.5 | 66.5 | 70.8 |
| `historical_to_current_mapping` | 50.7 | 62.1 | 59.4 | 65.7 | 66.4 | 70.3 |
| `event_place_reasoning` | 57.8 | 75.6 | 67.7 | 72.3 | 75.8 | 79.4 |
| `multi_hop_temporal_qa` | 46.7 | 41.0 | 36.6 | 41.6 | 46.8 | 53.8 |
| `reorganization_2025` | 33.3 | 68.4 | 68.5 | 68.9 | 67.3 | 67.2 |
