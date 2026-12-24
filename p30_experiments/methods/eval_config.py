"""Cấu hình trung tâm cho các script chạy đánh giá độc lập trong `p30_experiments/methods/`.

Cách dùng:
  1. Sửa trực tiếp các biến bên dưới (hiện đã đặt sẵn chạy FULL 396 câu `test`).
  2. Bấm Run ▶ trực tiếp từng file `run_llm_only.py`, `run_bm25_rag.py`, ..., `run_vigeotimekg_full.py`.
  3. Cuối cùng bấm Run ▶ file `aggregate_reports.py` để tự động gom bảng so sánh `.md` và `.tex`.
"""

# --- Đợt chạy & Tập dữ liệu ---
RUN_TAG: str = "full396_gemma4"       # Thư mục đầu ra: exports/methods/<RUN_TAG>/<ten_phuong_phap>/
SPLIT: str = "test"                   # "test" (396 câu) | "dev" (104 câu) | "all" (500 câu)
LIMIT: int = 0                        # 0 = chạy FULL toàn bộ split; > 0 = lấy mẫu ngẫu nhiên phân tầng N câu
SEED: int = 42                        # Seed cố định khi LIMIT > 0
TOP_K: int = 5                        # Số bằng chứng đưa vào LLM (tầng Retrieval luôn chấm tới Top-10)

# --- Mô hình Sinh câu trả lời (Generator) ---
GEN_PROVIDER: str = "ollama"          # "ollama" | "groq" | "agy"
GEN_MODEL: str = "gemma4:31b"

# --- Mô hình Giám khảo độc lập (LLM-as-a-Judge) ---
USE_JUDGE: bool = True                # True = bật chấm Correctness/Faithfulness/Unsupp | False = tắt
JUDGE_PROVIDER: str = "ollama"        # "ollama" | "groq" | "agy"
JUDGE_MODEL: str = "deepseek-v4.1-flash"

# --- Chế độ thực thi ---
RETRIEVAL_ONLY: bool = False          # True = chỉ đo Retrieval (không gọi LLM); False = đo cả Retrieval + Generation
WORKERS: int = 5                      # Số luồng gọi LLM song song (4–6 phù hợp với Ollama Cloud)
DELAY_SECONDS: float = 0.1            # Thời gian nghỉ (giây) giữa 2 request mỗi luồng
RESET_CHECKPOINT: bool = False        # False = tự chạy tiếp từ checkpoint; True = xóa kết quả cũ chạy lại từ đầu
