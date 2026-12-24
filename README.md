# ViGeoTimeKG-RAG & ViHistAdminGeoQA

> **Khung truy xuất tri thức không–thời gian và bộ dữ liệu chuẩn Hỏi–Đáp Lịch sử – Địa lý hành chính Việt Nam**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Benchmark: 500 QA](https://img.shields.io/badge/ViHistAdminGeoQA-500%20QA%20%7C%200%25%20Leakage-2ea44f)](exports/benchmark_summary.json)
[![ViGeoTimeKG: 55.9k Nodes](https://img.shields.io/badge/ViGeoTimeKG-55%2C969%20Nodes%20%7C%20137%2C786%20Edges-1f6feb)](exports/reports/04_vigeotimekg_statistics.md)
[![Retrieval R@10: 87.1%](https://img.shields.io/badge/Retrieval%20R%4010-87.1%25-orange)](exports/reports/05_retrieval_eval_test_report.md)

---

## Mục lục

- [1. Tổng quan & Động lực nghiên cứu](#1-tổng-quan--động-lực-nghiên-cứu)
- [2. Kiến trúc hệ thống & Pipeline](#2-kiến-trúc-hệ-thống--pipeline)
- [3. Đồ thị tri thức không–thời gian ViGeoTimeKG](#3-đồ-thị-tri-thức-khôngthời-gian-vigeotimekg)
- [4. Bộ dữ liệu chuẩn ViHistAdminGeoQA](#4-bộ-dữ-liệu-chuẩn-vihistadmingeoqa)
- [5. Kết quả thực nghiệm chính](#5-kết-quả-thực-nghiệm-chính)
- [6. Cấu trúc thư mục](#6-cấu-trúc-thư-mục)
- [7. Cài đặt & Tái lập thực nghiệm](#7-cài-đặt--tái-lập-thực-nghiệm)
- [8. Tính khả dụng của dữ liệu](#8-tính-khả-dụng-của-dữ-liệu)
- [9. Trích dẫn (BibTeX)](#9-trích-dẫn-bibtex)

---

## 1. Tổng quan & Động lực nghiên cứu

Địa danh lịch sử không phải là nhãn địa lý tĩnh: tên gọi, cấp hành chính, đơn vị chủ quản và phạm vi không gian của cùng một vùng đất biến đổi liên tục qua các triều đại và các đợt cải cách hành chính — tiêu biểu là **Nghị quyết 202/2025/QH15** về sắp xếp đơn vị hành chính cấp tỉnh của Việt Nam năm 2025. Các hệ thống RAG thuần văn bản hoặc đồ thị tri thức tĩnh thường trộn lẫn thông tin giữa các thời kỳ, gặp khó khăn khi truy vết biến động hành chính và ánh xạ địa danh cổ sang địa bàn hiện hành.

Repository này cung cấp mã nguồn, dữ liệu benchmark đã xuất và kết quả thực nghiệm cho hai đóng góp chính:

1. **ViGeoTimeKG-RAG:** Khung biểu diễn và truy xuất không–thời gian tách bạch **bản sắc địa danh bền vững** (`PlaceIdentity`) khỏi **trạng thái theo thời kỳ** (`PlaceState`), mô hình hóa tường minh các biến động hành chính (sáp nhập, chia tách, đổi tên, thay đổi cấp bậc, kế thừa) kèm nguồn trích dẫn (`EvidencePassage`), và kết hợp ngữ nghĩa – ràng buộc thời gian – đường đi đồ thị khi truy xuất.
2. **ViHistAdminGeoQA:** Bộ benchmark gồm **500 câu hỏi Hỏi–Đáp** (`104 dev` / `396 test`, **0%** rò rỉ nhóm giữa `dev` và `test`), bao phủ niên đại từ **221 TCN đến 2025**, với **595 bằng chứng** trích nguyên văn từ bộ sách *Lịch sử Việt Nam* (15 tập) và Nghị quyết 202/2025/QH15, được kiểm định chất lượng qua quy trình kết hợp 3 mô hình LLM độc lập và chuyên gia con người.

---

## 2. Kiến trúc hệ thống & Pipeline

```mermaid
flowchart LR
    subgraph S["1. Nguồn tri thức (Local DB)"]
        B["Lịch sử Việt Nam<br/>(15 tập · 9,052 trang)"]
        L["Nghị quyết 202/2025/QH15<br/>& Dữ liệu hành chính 2025"]
    end

    subgraph P["2. Xây dựng chỉ mục & Tri thức"]
        C["p15_chunking<br/>Chia đoạn overlap & Nhúng vector"]
        K["p20_vigeotimekg<br/>ViGeoTimeKG (10 Class · 10 Quan hệ)"]
        A["p10_annotation<br/>Gán nhãn 3 tầng & Kiểm duyệt"]
    end

    subgraph E["3. Truy xuất & Đánh giá (p30_experiments)"]
        R["Temporal Graph Retriever<br/>(BM25 + Dense + KG Path + Temporal + Rerank)"]
        G["Grounded Generator<br/>(LLM sinh câu trả lời kèm dẫn nguồn)"]
        M["Evaluation & Reports<br/>(Retrieval · Place Linking · End-to-End QA)"]
    end

    B --> C
    L --> C
    B --> K
    L --> K
    B --> A
    L --> A

    C --> R
    K --> R
    A -->|"ViHistAdminGeoQA<br/>(500 QA)"| M
    R --> G --> M
```

---

## 3. Đồ thị tri thức không–thời gian `ViGeoTimeKG`

Đồ thị được xây dựng hoàn toàn tự động từ kho văn bản lịch sử và dữ liệu biến động hành chính 2025 (`p20_vigeotimekg`), vượt qua kiểm tra toàn vẹn SQLite (`integrity_check = ok`, `0` lỗi khóa ngoại):

- **Tổng số nút (`kg_node`):** **55,969** (trong đó **42,672** nút có mốc năm; **525** nút có tọa độ địa lý `lat/lon`).
- **Tổng số cạnh (`kg_edge`):** **137,786** (trong đó **129,979** cạnh có khoảng hiệu lực thời gian).
- **Lược đồ 10 lớp nút & 10 quan hệ:**

<details>
<summary><strong>Xem chi tiết phân bố 10 Class và 10 Quan hệ của ViGeoTimeKG</strong></summary>

| Lớp thực thể (`node_type`) | Số nút | Quan hệ (`relation`) | Số cạnh |
| :--- | ---: | :--- | ---: |
| `AdministrativeUnit` | 14,149 | `validDuring` | 37,627 |
| `HistoricalEvent` | 13,376 | `partOf` | 21,823 |
| `EvidencePassage` | 9,144 | `supportedBy` | 18,565 |
| `PlaceName` | 6,659 | `occurredAt` | 18,529 |
| `PlaceIdentity` | 6,637 | `changedBy` | 12,078 |
| `AdministrativeChange` | 4,266 | `successorOf` | 10,634 |
| `PlaceState` | 1,142 | `derivedFrom` | 9,669 |
| `MappingAssertion` | 525 | `hasName` | 6,665 |
| `SourceDocument` | 54 | `hasState` | 1,142 |
| `HistoricalPeriod` | 17 | `correspondsTo` | 1,054 |

*Nguồn thống kê:* [exports/reports/04_vigeotimekg_statistics.md](exports/reports/04_vigeotimekg_statistics.md)

</details>

---

## 4. Bộ dữ liệu chuẩn `ViHistAdminGeoQA`

### 4.1. Thống kê phân bố theo 7 nhóm câu hỏi

Bộ dữ liệu gồm **500 câu hỏi** phân vào **343 cụm chủ đề/địa danh** (`benchmark_group`), chia theo cụm thành **`dev` (104 câu · 60 cụm)** và **`test` (396 câu · 283 cụm)** nhằm đảm bảo **0% rò rỉ thực thể/nhóm** giữa tập phát triển và tập kiểm thử. Tổng cộng có **595 bằng chứng** (`449` đoạn trích từ 15 tập *Lịch sử Việt Nam* + `146` điều khoản từ Nghị quyết 202/2025/QH15).

| Nhóm (`category`) | Mô tả | Tổng | Tỷ lệ | `dev` | `test` | Đặc điểm chính |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `historical_place_fact` | Thông tin trực tiếp về địa danh | **70** | 14.0% | 14 | 56 | Định vị địa danh lịch sử trực tiếp |
| `name_evolution` | Biến đổi tên gọi địa danh | **70** | 14.0% | 14 | 56 | Lịch sử đổi tên theo triều đại/mốc năm |
| `administrative_evolution` | Biến đổi hành chính – phân cấp | **80** | 16.0% | 20 | 60 | 100% có ràng buộc mốc năm tường minh |
| `historical_to_current_mapping` | Ánh xạ địa danh cổ → hiện nay | **80** | 16.0% | 16 | 64 | Liên kết địa danh lịch sử sang địa bàn hiện đại |
| `event_place_reasoning` | Suy luận sự kiện – địa điểm | **70** | 14.0% | 14 | 56 | 100% gắn sự kiện lịch sử với không gian & năm |
| `multi_hop_temporal_qa` | Hỏi đáp đa chặng xuyên thời gian | **90** | 18.0% | 18 | 72 | 100% đa bằng chứng (≥ 2 nguồn) & mốc năm |
| `reorganization_2025` | Sắp xếp đơn vị hành chính 2025 | **40** | 8.0% | 8 | 32 | Đối chiếu trực tiếp Nghị quyết 202/2025/QH15 |
| **Tổng cộng** | **7 nhóm bài toán** | **500** | **100%** | **104** | **396** | **0% Group Leakage · Niên đại -221 → 2025** |

### 4.2. Quy trình kiểm định chất lượng (Hybrid-Gold)

Mỗi câu hỏi được chấm theo 3 tiêu chí (`correctness`, `evidence_sufficiency`, `temporal_correctness` — thang `0–2`) bởi **3 mô hình LLM độc lập** (`Gemini Helium`, `Ollama beam:cloud`, `Groq gpt-oss-120b`). Mọi câu có ít nhất 1 cờ bất đồng hoặc chưa đạt đồng thuận tuyệt đối `2/2/2` đều được chuyên gia rà soát và hiệu đính thủ công trên giao diện [p10_annotation](p10_annotation/):

- **Đồng thuận tuyệt đối 3/3 LLM (`llm_unanimous_pass`):** `395` câu hỏi (`79.0%`).
- **Kiểm duyệt & hiệu đính trực tiếp bởi chuyên gia (`human_annotator_pass`):** `105` câu hỏi (`21.0%`).
- **Tỷ lệ đạt chuẩn Hybrid-Gold sau hiệu đính:** **`500 / 500` (`100%`)**.

### 4.3. Ví dụ mẫu trong bộ dữ liệu (`JSON`)

Trích mẫu câu hỏi đa chặng xuyên thời gian (`qa_0371`, nhóm `multi_hop_temporal_qa`, tập `test`) nối từ khởi nghĩa Hai Bà Trưng (năm 40) đến đợt sáp nhập tỉnh năm 2025:

```json
{
  "question_id": "qa_0371",
  "group_id": "grp_admin2025_bac_ninh",
  "split": "test",
  "category": "multi_hop_temporal_qa",
  "question": "Địa danh Ngọc Lâm (nơi bà Thánh Thiên đóng quân hưởng ứng khởi nghĩa Hai Bà Trưng) trước đợt sắp xếp hành chính năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 địa bàn này trực thuộc tỉnh nào?",
  "reference_answer": "Trước năm 2025, Ngọc Lâm thuộc huyện Yên Dũng, tỉnh Bắc Giang. Sau Nghị quyết 202/2025/QH15, tỉnh Bắc Giang sáp nhập với tỉnh Bắc Ninh thành tỉnh Bắc Ninh mới, nên địa bàn này nay thuộc tỉnh Bắc Ninh.",
  "temporal_scope": { "from_year": 40, "to_year": 2025, "exact_date": null },
  "gold_entities": ["Ngọc Lâm", "Bà Thánh Thiên", "Bắc Giang", "Bắc Ninh"],
  "gold_graph_path": [
    "Ngọc Lâm (Yên Dũng) -> LOCATED_IN_PRE2025 -> Bắc Giang",
    "Bắc Giang -> MERGED_2025_INTO -> Bắc Ninh"
  ],
  "gold_decision_source": "human_annotator_pass",
  "evidences": [
    {
      "page_id": "tap_01_trang_0222",
      "external_source": null,
      "quote": "Phía đông có bà Lê Chân ờ An Biên (Hải Phòng), bà Thánh Thiên ở Ngọc Lâm (Yên Dũng, Bắc Giang)..."
    },
    {
      "page_id": null,
      "external_source": "Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | Điều 1 - Bắc Ninh",
      "quote": "Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Bắc Giang và tỉnh Bắc Ninh thành tỉnh mới có tên gọi là Bắc Ninh."
    }
  ]
}
```

### 4.4. Các tệp dữ liệu đã xuất sẵn (`exports/`)

| Tệp | Mô tả |
| :--- | :--- |
| [exports/vi_hist_geo_qa_500.jsonl](exports/vi_hist_geo_qa_500.jsonl) / [`.json`](exports/vi_hist_geo_qa_500.json) | Toàn bộ 500 câu hỏi kèm bằng chứng và phiếu chấm |
| [exports/vi_hist_geo_qa_dev.jsonl](exports/vi_hist_geo_qa_dev.jsonl) | Tập phát triển `dev` (104 câu hỏi) |
| [exports/vi_hist_geo_qa_test.jsonl](exports/vi_hist_geo_qa_test.jsonl) | Tập kiểm thử `test` (396 câu hỏi) |
| [exports/vi_hist_geo_qa_hybrid_gold.jsonl](exports/vi_hist_geo_qa_hybrid_gold.jsonl) | Bản phát hành Hybrid-Gold (kèm các tệp `_dev` và `_test`) |
| [exports/benchmark_summary.json](exports/benchmark_summary.json) | Thống kê phân bố & kiểm định tổng hợp |

---

## 5. Kết quả thực nghiệm chính

### 5.1. Đánh giá Truy xuất trên toàn bộ tập `test` (`N = 396`)

Đánh giá không dùng token LLM giữa các phương pháp cơ sở, các biến thể lược bỏ thành phần (ablation) và hệ thống đầy đủ `vigeotimekg_full`:

| Chế độ truy xuất | R@1 (%) | R@3 (%) | R@5 (%) | R@10 (%) | MRR (%) | nDCG@10 (%) | Evid.R@5 (%) | Evid.R@10 (%) | Độ trễ (ms) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `bm25_rag` | 53.0 | 66.2 | 71.2 | 79.3 | 60.9 | 62.2 | 67.5 | 74.9 | 60.0 |
| `vector_rag` | 43.9 | 60.1 | 66.2 | 72.5 | 53.1 | 54.2 | 61.2 | 67.4 | 45.7 |
| `hybrid_rrf_only` | 59.9 | 75.0 | 79.3 | 84.6 | 68.5 | 68.4 | 73.2 | 79.7 | 114.8 |
| `hybrid_text_rag` | 61.4 | 78.8 | 82.1 | 85.1 | 70.5 | 69.8 | 76.1 | 80.2 | 428.0 |
| `static_kg_rag` | 53.5 | 69.4 | 75.5 | 82.3 | 62.8 | 63.8 | 71.1 | 77.5 | 66.2 |
| `vigeotimekg_no_temp` *(ablation)* | 57.8 | 73.5 | 79.5 | 84.3 | 66.8 | 68.1 | 76.0 | 80.8 | 142.9 |
| `vigeotimekg_no_2025` *(ablation)* | 51.0 | 67.4 | 76.0 | 83.3 | 61.2 | 62.3 | 70.3 | 78.3 | 135.2 |
| `vigeotimekg_no_expansion` *(ablation)* | 52.0 | 69.2 | 74.5 | 82.8 | 61.8 | 62.9 | 68.9 | 78.2 | 142.4 |
| `vigeotimekg_no_rerank` *(ablation)* | 58.8 | 73.7 | 79.8 | 84.9 | 67.6 | 68.7 | 76.4 | 81.3 | 140.6 |
| **`vigeotimekg_full`** | **65.1** | **79.5** | **83.1** | **87.1** | **73.1** | **73.2** | **79.2** | **83.5** | 314.9 |

> **Nhận xét nổi bật:** Trên nhóm câu hỏi khó nhất **`multi_hop_temporal_qa`**, `vigeotimekg_full` đạt **59.0% Evidence Recall@5**, vượt trội **+15.2 điểm phần trăm** so với `hybrid_text_rag` (43.8%) và **+23.6 điểm phần trăm** so với `bm25_rag` (35.4%). Chi tiết phân rã theo 7 nhóm xem tại [exports/reports/05_retrieval_eval_test_report.md](exports/reports/05_retrieval_eval_test_report.md).

### 5.2. Đánh giá Liên kết Địa danh & Ánh xạ Hành chính 2025 (`N = 525`)

| Phương pháp ánh xạ địa danh lịch sử → 2025 | Số khớp đúng | Độ chính xác (%) |
| :--- | ---: | ---: |
| Đối khớp tên tĩnh (`Static Name Lookup`) | 110 / 525 | 20.9 |
| Truy vết kế thừa thuần (`successorOf` only) | 521 / 525 | 99.2 |
| **ViGeoTimeKG (`PlaceState` + `successorOf` + `correspondsTo`)** | **525 / 525** | **100.0** |

*Chi tiết:* [exports/reports/07_place_linking_eval.md](exports/reports/07_place_linking_eval.md)

### 5.3. Đánh giá Đầu–Cuối QA (End-to-End RAG, tập phân tầng `test` `N = 35`)

Kết quả đối chiếu trên mẫu phân tầng đều 7 nhóm (`5` câu/nhóm × `7` nhóm = `35` câu trên `test`):

| Hệ thống | Token-F1 (%) | Temp.Val (%) | Cite.P (%) | Cite.R (%) | Correctness (%) | Faithfulness (%) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `llm_only` *(không truy xuất)* | 41.2 | 77.8 | 0.0 | 0.0 | 97.1 | 0.0 |
| `bm25_rag` | 28.1 | 67.7 | 58.0 | 70.0 | 74.3 | 58.6 |
| `vector_rag` | 27.4 | 63.4 | 54.9 | 67.1 | 71.4 | 88.6 |
| `hybrid_text_rag` | 27.5 | 62.9 | 57.3 | 82.9 | 75.7 | 81.4 |
| `static_kg_rag` | 26.3 | 64.9 | 63.2 | 74.3 | 77.1 | 61.4 |
| `vigeotimekg_full` *(trích dẫn chặt)* | 26.9 | 65.1 | 60.4 | 72.9 | 84.3 | 60.0 |
| **`vigeotimekg_std`** *(prompt súc tích)* | **51.8** | **74.6** | 36.7 | 42.9 | **88.6** | 54.3 |

*Chi tiết phân rã theo 7 nhóm:* [exports/reports/06_full_agy_helium_strat35_v2_report.md](exports/reports/06_full_agy_helium_strat35_v2_report.md)

---

## 6. Cấu trúc thư mục

```text
vn-history-geography-qa-data/
├── config.py                     # Cấu hình trung tâm (đường dẫn, biến môi trường, quota 7 nhóm QA)
├── requirements.txt              # Danh sách thư viện Python cần thiết
├── .env.example                  # Mẫu cấu hình API key & đường dẫn CSDL
├── sql/                          # 01–04 SQL schema cho bảng QA, annotation, UI setting & chunk
├── p10_annotation/               # Công cụ Streamlit gán nhãn, kiểm duyệt xung đột & LLM-as-a-Judge
│   ├── adapters/                 # Bộ chuyển đổi gọi Groq, Ollama, Agy CLI
│   ├── repositories/             # Tầng truy cập SQLite (question, evidence, annotation, chunk...)
│   ├── usecase/                  # Nghiệp vụ gán nhãn & chấm điểm
│   ├── ui/                       # Giao diện Streamlit gán nhãn & duyệt xung đột
│   └── entrypoint/               # run_annotation_ui.py, run_conflict_review_ui.py
├── p15_chunking/                 # Chia đoạn văn bản có overlap (sách + NQ 202/2025) & nhúng vector
│   └── entrypoint/               # build_chunks.py, colab_embed_sync.py
├── p20_vigeotimekg/              # Xây dựng đồ thị tri thức không–thời gian ViGeoTimeKG
│   ├── builders/                 # place_builder, admin_builder, history_builder
│   ├── sql/                      # Schema 10 Class & 10 Quan hệ (01_init_vigeotimekg.sql)
│   └── entrypoint/               # build_vigeotimekg.py
├── p30_experiments/              # Framework đánh giá truy xuất, liên kết địa danh & End-to-End RAG
│   ├── retrievers/               # BM25, Vector, Hybrid, Reranker, Static KG, ViGeoTimeKG
│   ├── generators/               # Prompt builder & adapter sinh câu trả lời
│   ├── evaluation/               # Metrics truy xuất, sinh câu trả lời & xuất báo cáo MD/LaTeX
│   └── entrypoint/               # run_retrieval_eval.py, run_place_linking_eval.py, run_full_benchmark.py
├── scripts/                      # init_benchmark_tables.py, export_benchmark.py, verify_benchmark.py
└── exports/                      # Bộ benchmark JSON/JSONL, notebook Colab & toàn bộ báo cáo thực nghiệm
    ├── colab/                    # embed_chunks_colab.ipynb, run_retrieval_eval_colab.ipynb
    ├── experiments/              # Log câu trả lời & điểm chấm từng câu (JSONL)
    └── reports/                  # Báo cáo Markdown, JSON và bảng LaTeX (.tex)
```

---

## 7. Cài đặt & Tái lập thực nghiệm

### Bước 1: Tạo môi trường Python 3.12+

```bash
git clone https://github.com/MinhLvMax/vn-history-geography-qa-data.git
cd vn-history-geography-qa-data

python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
# source .venv/bin/activate

pip install -r requirements.txt
```

### Bước 2: Cấu hình biến môi trường

Sao chép `.env.example` thành `.env` và điền khóa API của nhà cung cấp LLM bạn sử dụng (chỉ cần thiết khi chạy gán nhãn LLM hoặc đánh giá sinh câu trả lời; đánh giá truy xuất thuần chạy **0 token LLM**):

```bash
cp .env.example .env
```

### Bước 3: Khởi chạy từng giai đoạn trong pipeline

```bash
# 1. Khởi tạo các bảng benchmark trong SQLite (yêu cầu CSDL gốc trong p00_data/)
python scripts/init_benchmark_tables.py

# 2. Mở giao diện Streamlit gán nhãn hoặc kiểm duyệt xung đột
python p10_annotation/entrypoint/run_annotation_ui.py
python p10_annotation/entrypoint/run_conflict_review_ui.py

# 3. Chia đoạn văn bản có overlap và nhúng vector (hoặc dùng exports/colab/embed_chunks_colab.ipynb)
python p15_chunking/entrypoint/build_chunks.py

# 4. Xây dựng đồ thị ViGeoTimeKG và xuất báo cáo thống kê
python p20_vigeotimekg/entrypoint/build_vigeotimekg.py

# 5. Đánh giá truy xuất trên tập test (N=396, không tốn token LLM)
python p30_experiments/entrypoint/run_retrieval_eval.py --split test --top-k 10

# 6. Đánh giá liên kết địa danh & ánh xạ hành chính 2025 (N=525)
python p30_experiments/entrypoint/run_place_linking_eval.py

# 7. Đánh giá đầu–cuối QA (Retrieve -> Generate -> Judge, hỗ trợ checkpoint & resume)
python p30_experiments/entrypoint/run_full_benchmark.py --provider groq --split test

# 8. Xuất và kiểm định tính toàn vẹn bộ benchmark ra thư mục exports/
python scripts/export_benchmark.py --mode hybrid-gold
python scripts/verify_benchmark.py
```

---

## 8. Tính khả dụng của dữ liệu

- **Có sẵn trực tiếp trong repository:** Toàn bộ bộ benchmark `ViHistAdminGeoQA` (500 câu hỏi ở định dạng `.json` và `.jsonl`, chia sẵn `dev`/`test`), kết quả log thực nghiệm và toàn bộ báo cáo/bảng số liệu nằm trong thư mục [exports/](exports/).
- **Loại trừ khỏi Git do giới hạn dung lượng (100 MB/tệp của GitHub):**
  - `p00_data/vn_history_geography.db` (~378 MB): Kho văn bản OCR 15 tập *Lịch sử Việt Nam* và CSDL gốc.
  - `p00_data/vigeotimekg.db` (~66 MB): Tệp SQLite đồ thị ViGeoTimeKG đã biên dịch (có thể dựng lại bằng `build_vigeotimekg.py`).
  - `exports/colab/chunk_embeddings.npz` (~84 MB): Vector nhúng các đoạn văn bản (có thể tạo lại qua `build_chunks.py` hoặc [exports/colab/embed_chunks_colab.ipynb](exports/colab/embed_chunks_colab.ipynb)).

Để tái lập các bước yêu cầu kho văn bản gốc (bước 3–7), hãy đặt `vn_history_geography.db` và `vigeotimekg.db` vào thư mục `p00_data/` (hoặc cấu hình biến `VNHIS_DB_PATH`, `VIGEOTIMEKG_DB_PATH` trong `.env`).

---

## 9. Trích dẫn (BibTeX)

Nếu bạn sử dụng bộ dữ liệu **ViHistAdminGeoQA** hoặc mã nguồn **ViGeoTimeKG-RAG** trong nghiên cứu của mình, vui lòng trích dẫn:

```bibtex
@article{vigeotimekg_rag_2026,
  title   = {ViGeoTimeKG-RAG: Temporal Place Identity and Administrative-Evolution Retrieval for Vietnamese Historical-Geographical Question Answering},
  author  = {Anonymous Author(s)},
  journal = {Under Review},
  year    = {2026},
  url     = {https://github.com/MinhLvMax/vn-history-geography-qa-data}
}
```
