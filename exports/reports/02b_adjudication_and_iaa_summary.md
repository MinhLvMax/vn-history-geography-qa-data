# 02b. Tổng hợp Hậu kiểm Người thật (Post-Adjudication) & Chỉ số Đồng thuận Gwet's AC1

- **Cập nhật từ CSDL:** `p00_data/vn_history_geography.db` (đồng bộ với `exports/benchmark_summary.json` ngày `2026-12-24`)
- **Tổng số câu hỏi benchmark:** **500** (`dev`: **104**, `test`: **396**, `group_leakage`: **0**)
- **Tổng số bằng chứng sau hậu kiểm:** **595** (`449` trích nguyên văn từ 15 tập *Lịch sử Việt Nam* + `146` từ Nghị quyết 202/2025/QH15; tăng +5 bằng chứng sách so với bản chụp Vòng 1 `590` nhờ bổ sung trích dẫn khi sửa các câu bị gắn cờ).

## 1. Kết quả kiểm duyệt 2 tầng (3 LLM + Người thật)

| Tầng quyết định (`gold_decision_source`) | Số câu | Tỷ lệ | Trạng thái cuối |
| :--- | ---: | ---: | :--- |
| Đồng thuận tuyệt đối 3/3 LLM (`llm_unanimous_pass`, `verified 2/2/2`) | **395** | **79.0%** | Đạt Gold |
| Người thật hậu kiểm & chỉnh sửa (`human_annotator_pass`, `verified 2/2/2`) | **105** | **21.0%** | Đạt Gold (105/105 câu bị gắn cờ đã xử lý xong) |
| Còn tồn đọng (`pending_human`) | **0** | **0.0%** | — |
| **Tổng cộng đạt chuẩn Hybrid Gold** | **500** | **100.0%** | Hoàn tất |

## 2. Chỉ số đồng thuận liên người chấm Vòng 1 (3 LLM trên 500 câu)

> **Lưu ý thống kê (*Prevalence Paradox*):** Do phần lớn câu hỏi đạt điểm tối đa `2` (~97–98%), Fleiss' Kappa bị kéo thấp mạnh dù tỷ lệ đồng thuận thực tế rất cao. Vì vậy cần báo cáo song song **Raw Agreement** và **Gwet's AC1** (bền vững trước phân bố lệch).

| Tiêu chí đánh giá | Đồng thuận cặp thô (%) | Đồng thuận 3/3 (%) | Fleiss' Kappa (κ) | Gwet's AC1 |
| :--- | ---: | ---: | ---: | ---: |
| Kết luận tổng (`status`) | **86.53%** | **79.80%** | 0.2043 | **0.8379** |
| Độ đúng đáp án (`correctness`) | **98.00%** | **97.00%** | -0.0101 | **0.9798** |
| Độ đầy đủ bằng chứng (`evidence_sufficiency`) | **97.07%** | **95.60%** | 0.3379 | **0.9700** |
| Độ chuẩn mốc thời gian (`temporal_correctness`) | **88.53%** | **82.80%** | 0.1702 | **0.8768** |
