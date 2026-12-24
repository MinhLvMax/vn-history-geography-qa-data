# Báo cáo Đánh giá Độc lập: `bm25_rag`

- **Đợt thực nghiệm (`run_tag`):** `strat35_seed42_gemma4`
- **Thời điểm xuất:** `2026-12-24 14:08:35`
- **Tập dữ liệu:** `test` · `N = 35` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=grounded`

## 1. Chỉ số tầng Truy xuất (Retrieval)

| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 51.4% | 60.0% | **62.9%** | 71.4% | **57.2%** | 57.3% | 59.9% | **62.9%** | 70.0% | 40.4 |

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **54.4%** | 80.0% | 55.7% | 57.1% | **54.3%** | **97.1%** | 2.9% | 1041 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 5 | 0.0% | 3.3% | 23.9% | 0.0% | **0.0%** | 100.0% |
| `name_evolution` | 5 | 100.0% | 90.0% | 61.9% | 80.0% | **60.0%** | 80.0% |
| `administrative_evolution` | 5 | 80.0% | 70.0% | 56.0% | 60.0% | **40.0%** | 100.0% |
| `historical_to_current_mapping` | 5 | 60.0% | 60.0% | 51.4% | 60.0% | **60.0%** | 100.0% |
| `event_place_reasoning` | 5 | 80.0% | 80.0% | 72.7% | 80.0% | **90.0%** | 100.0% |
| `multi_hop_temporal_qa` | 5 | 40.0% | 32.9% | 40.5% | 40.0% | **30.0%** | 100.0% |
| `reorganization_2025` | 5 | 80.0% | 64.0% | 74.1% | 80.0% | **100.0%** | 100.0% |

## 4. Nhật ký mổ xẻ lỗi (17/35 câu chưa đạt tuyệt đối)

- **`qa_0016`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2785`
  - *Gold:* `['tap_03_trang_0572']` · *Top-5 Retrieved:* `['tap_03_trang_0299', 'tap_06_trang_0324', 'tap_03_trang_0559', 'tap_02_trang_0368', 'tap_06_trang_0278']` · *Cited:* `['tap_02_trang_0368']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về làng Lam Sơn là quê hương của danh tướng Lê Khôi; chỉ có thông tin về hương Lam Sơn là quê hương Mường Việt của Lê Lợi và nhiều công thần khai quốc thời Lê Sơ,
- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3396`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `['tap_04_trang_0205', 'tap_04_trang_0119', 'tap_04_trang_0270', 'tap_05_trang_0341', 'tap_04_trang_0164']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng quân đội nào trong tổ chức quân sự – hành chính thế kỷ XVII–XVIII ở Đàng Ngoài.
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2308`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `['tap_04_trang_0021', 'tap_05_trang_0613', 'tap_04_trang_0171', 'tap_04_trang_0582', 'tap_04_trang_0258']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "Hiến doanh" hay lỵ sở của các trấn dưới thời Lê – Trịnh. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0037`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.24`
  - *Gold:* `['tap_05_trang_0135']` · *Top-5 Retrieved:* `['tap_05_trang_0701', 'tap_05_trang_0513', 'tap_05_trang_0091', 'tap_05_trang_0110', 'tap_05_trang_0510']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về việc phủ Nam Sách kiêm quản những huyện nào trong hệ thống hành chính nửa đầu thế kỷ XIX thời Nguyễn.
- **`qa_0063`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1087`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0043', 'tap_10_trang_0557', 'tap_10_trang_0563', 'tap_10_trang_0097', 'tap_09_trang_0676']` · *Cited:* `['tap_10_trang_0043', 'tap_10_trang_0563']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, văn bản chỉ đề cập đến việc thành lập các chiến khu VII, VIII, IX tại Nam Bộ vào cuối tháng 11-1945 [tap_10_trang_0043] và các hoạt động tác chiến của Khu VII [tap_10_trang_0563], n
- **`qa_0107`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2963`
  - *Gold:* `['tap_03_trang_0525']` · *Top-5 Retrieved:* `['tap_03_trang_0525', 'tap_05_trang_0202', 'tap_01_trang_0092', 'tap_04_trang_0370', 'tap_05_trang_0526']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến đoạn sông Hát hay xã Cù Sơn. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0131`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`0.0` · CiteR=`1.0` · F1=`0.3`
  - *Gold:* `['tap_06_trang_0301']` · *Top-5 Retrieved:* `['tap_06_trang_0301', 'tap_06_trang_0304', 'tap_06_trang_0278', 'tap_06_trang_0271', 'tap_06_trang_0322']` · *Cited:* `['tap_06_trang_0301']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến "huyện Tuy Viễn" hay việc huyện này ngày nay mang tên là huyện nào; tài liệu chỉ ghi nhận Mai Xuân Thưởng quê ở thôn Phú Lạc, xã Bình Thành, huyện 
- **`qa_0169`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`1.0` · F1=`0.5`
  - *Gold:* `['tap_05_trang_0345']` · *Top-5 Retrieved:* `['tap_05_trang_0345', 'tap_05_trang_0672', 'tap_06_trang_0219', 'tap_05_trang_0686', 'tap_06_trang_0032']` · *Cited:* `['tap_05_trang_0345']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc vùng Tụ Long bị sáp nhập vào đơn vị hành chính nào khi thực dân Pháp hoạch định biên giới theo tinh thần Hiệp ước Thiên Tân; tài liệu chỉ ghi nhận mỏ đồng
- **`qa_0171`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.6`
  - *Gold:* `['tap_10_trang_0232']` · *Top-5 Retrieved:* `['tap_10_trang_0232', 'tap_10_trang_0435', 'tap_10_trang_0228', 'tap_10_trang_0213', 'tap_12_trang_0380']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về Nghị định ngày 29/5/1947 hay việc sáp nhập hai tỉnh nào vào Khu XI (trước đó là Khu II).
- **`qa_0213`** (`administrative_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3214`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:79', 'chg:2025-07-01:p:48', 'chg:2025-07-01:p:31', 'chg:2025-07-01:p:92', 'chg:2025-07-01:p:37']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc sắp xếp hay sáp nhập tỉnh Bình Định theo Nghị quyết 202/2025/QH15.
- **`qa_0276`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2903`
  - *Gold:* `['tap_03_trang_0605']` · *Top-5 Retrieved:* `['tap_02_trang_0453', 'tap_01_trang_0218', 'tap_01_trang_0227', 'tap_03_trang_0215', 'tap_05_trang_0168']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến làng Nhị Khê, huyện Thượng Phúc hay quê hương của danh nhân Nguyễn Trãi. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0278`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1154`
  - *Gold:* `['tap_04_trang_0055']` · *Top-5 Retrieved:* `['tap_04_trang_0206', 'tap_04_trang_0154', 'tap_06_trang_0139', 'tap_04_trang_0183', 'tap_04_trang_0099']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến địa danh "Đoàn Thành" hoặc việc thế lực nhà Mạc từ Cao Bằng tiến chiếm địa điểm này để chia thế lực vào thế kỷ XVII.
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.0` · F1=`0.303`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `['tap_12_trang_0219', 'tap_12_trang_0031', 'tap_11_trang_0430', 'tap_11_trang_0497', 'tap_11_trang_0442']` · *Cited:* `['tap_11_trang_0442']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, văn bản không nêu rõ ngày chính thức khai mạc của Hội nghị quốc tế Giơnevơ, chỉ cung cấp thông tin hội nghị diễn ra tại Giơnevơ [tap_11_trang_0442] và kết thúc bằng việc ký hiệp địn
- **`qa_0411`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2474`
  - *Gold:* `['tap_03_trang_0313', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:20', 'chg:2025-07-01:p:14', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:04', 'chg:2025-07-01:p:11']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về vị trí hành chính của Làng Kính Chủ thời Lê – Nguyễn trước năm 2025 cũng như đơn vị hành chính cấp tỉnh quản lý địa danh này sau Nghị quyết 202/2025/QH15. Do đ
- **`qa_0419`** (`multi_hop_temporal_qa`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.5833`
  - *Gold:* `['tap_03_trang_0577', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:48', 'tap_03_trang_0577', 'chg:2025-07-01:p:31', 'chg:2025-07-01:p:79', 'chg:2025-07-01:p:44']` · *Cited:* `['tap_03_trang_0577', 'chg:2025-07-01:p:31']`
  - *Trả lời:* Trước năm 2025, làng Mộ Trạch, huyện Đường An (quê hương Lê Quang Bí) thuộc tỉnh Hải Dương [tap_03_trang_0577]. Sau khi Nghị quyết 202/2025/QH15 có hiệu lực từ ngày 01/07/2025, toàn bộ diện tích và dân số của tỉnh Hải Dư
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3059`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:33', 'chg:2025-07-01:p:15', 'chg:2025-07-01:p:66', 'chg:2025-07-01:p:80', 'chg:2025-07-01:p:19']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về xã Tiên Sơn, huyện Yên Lạc hay trấn Sơn Tây, do đó không đủ bằng chứng để xác định đơn vị hành chính này trước và sau năm 2025.
- **`qa_0436`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.0833`
  - *Gold:* `['tap_04_trang_0559', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:24', 'chg:2025-07-01:p:08', 'chg:2025-07-01:p:37', 'chg:2025-07-01:p:19', 'chg:2025-07-01:p:96']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên bằng chứng được cung cấp, không có thông tin về vị trí hành chính của Làng Diên Hà hay nhà bác học Lê Quý Đôn, do đó không đủ bằng chứng để trả lời câu hỏi này.
