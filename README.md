# vn-history-geography-qa-data

Dữ liệu benchmark, mã nguồn xây dựng đồ thị tri thức và thực nghiệm Hỏi–Đáp lịch sử – địa lý hành chính Việt Nam (`ViHistAdminGeoQA` & `ViGeoTimeKG`).

```text
vn-history-geography-qa-data/
├── exports/                        # Dữ liệu benchmark đã xuất và kết quả thực nghiệm
│   ├── colab/                      # Notebook nhúng vector và đánh giá retrieval trên Colab
│   ├── experiments/                # Đầu ra dự đoán của các mô hình LLM
│   ├── methods/                    # Kết quả, metrics và bảng so sánh theo từng phương pháp
│   ├── reports/                    # Báo cáo thống kê, IAA, retrieval, place linking và QA
│   ├── vi_hist_geo_qa_*.json(l)    # Bộ dữ liệu QA 500 câu, hybrid gold và các tập dev/test
│   └── benchmark_*_summary.json    # Tóm tắt thống kê bộ benchmark
├── p10_annotation/                 # Công cụ gán nhãn dữ liệu QA
│   ├── adapters/                   # Adapter gọi LLM gán nhãn (Groq, Ollama, Agy CLI)
│   ├── composition/                # Khởi tạo và ghép nối phụ thuộc
│   ├── entrypoint/                 # Điểm chạy giao diện gán nhãn và rà soát xung đột
│   ├── ports/                      # Giao diện (port) bộ gán nhãn LLM
│   ├── repositories/               # Truy vấn SQLite cho QA, trang, chunk và bằng chứng
│   ├── ui/                         # Giao diện Streamlit gán nhãn và đối soát
│   ├── usecase/                    # Nghiệp vụ gán nhãn, lưu bằng chứng, cấu hình UI
│   └── database.py                 # Kết nối cơ sở dữ liệu gán nhãn
├── p15_chunking/                   # Chia đoạn văn bản và tạo vector embedding
│   ├── entrypoint/                 # Script xây dựng chunk và đồng bộ embedding từ Colab
│   ├── book_chunker.py             # Chia đoạn bộ sách Lịch sử Việt Nam
│   ├── legal_2025_chunker.py       # Chia đoạn văn bản hành chính 2025
│   ├── text_splitter.py            # Bộ tách đoạn văn bản
│   └── chunk_embedder.py           # Tạo vector embedding cho chunk
├── p20_vigeotimekg/                # Xây dựng đồ thị tri thức không–thời gian ViGeoTimeKG
│   ├── builders/                   # Bộ dựng nút/cạnh địa danh, hành chính và lịch sử
│   ├── entrypoint/                 # Script xây dựng toàn bộ đồ thị
│   ├── sql/                        # Schema SQLite khởi tạo bảng đồ thị
│   ├── database.py                 # Kết nối cơ sở dữ liệu đồ thị
│   ├── models.py                   # Mô hình dữ liệu nút và cạnh
│   └── text_utils.py               # Chuẩn hóa văn bản và trích xuất thực thể
├── p30_experiments/                # Thực nghiệm truy xuất và đánh giá Hỏi–Đáp
│   ├── entrypoint/                 # Script đánh giá retrieval, place linking và full benchmark
│   ├── evaluation/                 # Độ đo retrieval, generation và xuất báo cáo
│   ├── generators/                 # Bộ sinh câu trả lời LLM và tạo prompt
│   ├── methods/                    # Các phương pháp so sánh (LLM-only, BM25, Vector, Hybrid, Static KG, ViGeoTimeKG)
│   ├── ports/                      # Giao diện (port) retriever và generator
│   └── retrievers/                 # Các bộ truy xuất văn bản, vector, đồ thị và reranker
├── scripts/                        # Script tiện ích (khởi tạo bảng, xuất/kiểm tra benchmark, tạo docx)
├── sql/                            # Schema SQLite cho các bảng benchmark và chunk
├── .env.example                    # Mẫu biến môi trường
├── .gitignore                      # Danh sách file/thư mục loại trừ khỏi Git
├── config.py                       # Cấu hình đường dẫn và tham số dùng chung
├── LICENSE                         # Giấy phép sử dụng (CC BY 4.0)
└── requirements.txt                # Danh sách thư viện Python phụ thuộc
```
