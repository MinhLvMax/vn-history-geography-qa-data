# Báo cáo Đánh giá Độc lập: `vigeotimekg_full`

- **Đợt thực nghiệm (`run_tag`):** `strat35_seed42_gemma4`
- **Thời điểm xuất:** `2026-12-24 14:25:59`
- **Tập dữ liệu:** `test` · `N = 35` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=grounded`

## 1. Chỉ số tầng Truy xuất (Retrieval)

| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 51.4% | 74.3% | **77.1%** | 82.9% | **63.7%** | 65.2% | 67.0% | **75.7%** | 81.4% | 9413.2 |

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **59.5%** | 87.1% | 70.0% | 70.0% | **70.0%** | **94.3%** | 8.6% | 1192 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 5 | 20.0% | 12.9% | 38.3% | 20.0% | **20.0%** | 100.0% |
| `name_evolution` | 5 | 100.0% | 60.0% | 63.7% | 80.0% | **60.0%** | 80.0% |
| `administrative_evolution` | 5 | 100.0% | 86.7% | 57.2% | 80.0% | **60.0%** | 100.0% |
| `historical_to_current_mapping` | 5 | 100.0% | 74.0% | 68.4% | 100.0% | **100.0%** | 100.0% |
| `event_place_reasoning` | 5 | 60.0% | 62.5% | 63.3% | 60.0% | **70.0%** | 90.0% |
| `multi_hop_temporal_qa` | 5 | 70.0% | 70.0% | 53.0% | 70.0% | **80.0%** | 90.0% |
| `reorganization_2025` | 5 | 80.0% | 80.0% | 72.7% | 80.0% | **100.0%** | 100.0% |

## 4. Nhật ký mổ xẻ lỗi (11/35 câu chưa đạt tuyệt đối)

- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3273`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `['tap_04_trang_0127', 'tap_04_trang_0217', 'tap_04_trang_0276', 'tap_04_trang_0176', 'tap_04_trang_0270']` · *Cited:* `['tap_04_trang_0176']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin cụ thể về việc hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng quân đội nào trong tổ chức quân sự – hành chính thế kỷ XVII–XVIII ở Đàng Ngoài [tap_04_trang_0176
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2308`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `['tap_04_trang_0096', 'tap_04_trang_0258', 'tap_04_trang_0176', 'tap_04_trang_0103', 'tap_04_trang_0171']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "Hiến doanh" hay lỵ sở của các trấn dưới thời Lê – Trịnh. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0037`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2182`
  - *Gold:* `['tap_05_trang_0135']` · *Top-5 Retrieved:* `['tap_05_trang_0513', 'tap_05_trang_0263', 'tap_05_trang_0110', 'tap_05_trang_0091', 'tap_04_trang_0036']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "phủ Nam Sách" hay các huyện mà phủ này kiêm quản trong hệ thống hành chính nửa đầu thế kỷ XIX thời Nguyễn.
- **`qa_0063`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1754`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0557', 'tap_10_trang_0043', 'tap_10_trang_0289', 'tap_10_trang_0400', 'tap_10_trang_0160']` · *Cited:* `['tap_10_trang_0043', 'tap_10_trang_0160', 'tap_10_trang_0400']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin chi tiết về danh sách cụ thể các tỉnh và thành phố bao gồm trong Khu VII ở Nam Bộ trong giai đoạn 1945–1950 [tap_10_trang_0043], [tap_10_trang_0160], [tap_10_tran
- **`qa_0107`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3902`
  - *Gold:* `['tap_03_trang_0525']` · *Top-5 Retrieved:* `['tap_03_trang_0100', 'tap_03_trang_0525', 'tap_01_trang_0179', 'tap_04_trang_0377', 'tap_03_trang_0526']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến đoạn sông Hát hay xã Cù Sơn.
- **`qa_0131`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`0.0` · CiteR=`1.0` · F1=`0.3462`
  - *Gold:* `['tap_06_trang_0301']` · *Top-5 Retrieved:* `['tap_06_trang_0273', 'tap_06_trang_0301', 'tap_06_trang_0324', 'tap_06_trang_0305', 'tap_02_trang_0098']` · *Cited:* `['tap_06_trang_0301']`
  - *Trả lời:* Dựa trên bằng chứng được cung cấp, Mai Xuân Thưởng quê ở thôn Phú Lạc, xã Bình Thành, huyện Tây Sơn [tap_06_trang_0301]. Văn bản không đề cập đến "huyện Tuy Viễn" hay việc huyện này ngày nay mang tên là huyện nào.
- **`qa_0169`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`1.0` · F1=`0.4444`
  - *Gold:* `['tap_05_trang_0345']` · *Top-5 Retrieved:* `['tap_05_trang_0345', 'tap_05_trang_0686', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:38', 'chg:2025-07-01:p:40']` · *Cited:* `['tap_05_trang_0345']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, mỏ đồng Tụ Long thuộc châu Vị Xuyên, tỉnh Tuyên Quang [tap_05_trang_0345]. Tuy nhiên, tài liệu không cung cấp thông tin về việc vùng Tụ Long bị sáp nhập vào đơn vị hành chính nào kh
- **`qa_0171`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.5283`
  - *Gold:* `['tap_10_trang_0232']` · *Top-5 Retrieved:* `['tap_10_trang_0232', 'tap_10_trang_0434', 'tap_10_trang_0258', 'tap_10_trang_0435', 'chg:2025-07-01:p:14']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về Nghị định ngày 29/5/1947 hay việc sáp nhập hai tỉnh nào vào Khu XI.
- **`qa_0328`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`0.0` · F1=`0.3333`
  - *Gold:* `['tap_06_trang_0223']` · *Top-5 Retrieved:* `['tap_06_trang_0222', 'tap_06_trang_0209', 'tap_06_trang_0273', 'tap_06_trang_0313', 'tap_06_trang_0327']` · *Cited:* `['tap_06_trang_0222']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về sự kiện quân Pháp thua chạy vào ngày 4 tháng 4 năm 1885. Bằng chứng chỉ ghi nhận quân Pháp tháo chạy về Chù vào ngày 1-4-1885 sau thất bại tại Lạng Sơn [tap_06
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3871`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `['tap_11_trang_0434', 'tap_11_trang_0449', 'tap_12_trang_0142', 'tap_11_trang_0442', 'tap_12_trang_0219']` · *Cited:* `['tap_11_trang_0434']`
  - *Trả lời:* Hội nghị Giơnevơ chính thức diễn ra từ ngày 8 tháng 5 năm 1954 [tap_11_trang_0434] tại thành phố Gicmevơ (Geneva) [tap_11_trang_0434].
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`0.0` · F1=`0.3714`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_05_trang_0115', 'tap_02_trang_0368', 'tap_04_trang_0287', 'tap_04_trang_0112', 'chg:2025-07-01:p:33']` · *Cited:* `['tap_05_trang_0115', 'chg:2025-07-01:p:33']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp: - Trước sắp xếp năm 2025: Huyện Yên Lạc thuộc trấn Sơn Tây [tap_05_trang_0115]. Tuy nhiên, ngữ cảnh không cung cấp thông tin về việc xã Tiên Sơn thuộc tỉnh nào trong giai đoạn hiện 
