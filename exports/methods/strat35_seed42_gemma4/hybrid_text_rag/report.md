# Báo cáo Đánh giá Độc lập: `hybrid_text_rag`

- **Đợt thực nghiệm (`run_tag`):** `strat35_seed42_gemma4`
- **Thời điểm xuất:** `2026-12-24 14:16:22`
- **Tập dữ liệu:** `test` · `N = 35` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=grounded`

## 1. Chỉ số tầng Truy xuất (Retrieval)

| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 62.9% | 71.4% | **74.3%** | 77.1% | **67.9%** | 64.7% | 66.8% | **68.6%** | 74.3% | 5766.6 |

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **63.0%** | 81.4% | 71.4% | 68.6% | **68.6%** | **95.7%** | 8.6% | 1144 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 5 | 40.0% | 26.7% | 62.6% | 40.0% | **60.0%** | 100.0% |
| `name_evolution` | 5 | 100.0% | 90.0% | 75.3% | 100.0% | **80.0%** | 90.0% |
| `administrative_evolution` | 5 | 80.0% | 70.0% | 59.2% | 80.0% | **60.0%** | 90.0% |
| `historical_to_current_mapping` | 5 | 80.0% | 65.0% | 55.7% | 80.0% | **70.0%** | 100.0% |
| `event_place_reasoning` | 5 | 60.0% | 63.3% | 75.5% | 60.0% | **70.0%** | 100.0% |
| `multi_hop_temporal_qa` | 5 | 40.0% | 80.0% | 38.5% | 40.0% | **40.0%** | 90.0% |
| `reorganization_2025` | 5 | 80.0% | 80.0% | 74.1% | 80.0% | **100.0%** | 100.0% |

## 4. Nhật ký mổ xẻ lỗi (14/35 câu chưa đạt tuyệt đối)

- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3396`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `['tap_04_trang_0127', 'tap_04_trang_0119', 'tap_04_trang_0217', 'tap_04_trang_0270', 'tap_05_trang_0341']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng quân đội nào trong tổ chức quân sự – hành chính thế kỷ XVII–XVIII ở Đàng Ngoài.
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3256`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `['tap_04_trang_0103', 'tap_04_trang_0258', 'tap_04_trang_0096', 'tap_04_trang_0171', 'tap_03_trang_0020']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "Hiến doanh" hay việc Hiến doanh là lỵ sở của trấn nào dưới thời Lê – Trịnh.
- **`qa_0131`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`1.0` · F1=`0.3099`
  - *Gold:* `['tap_06_trang_0301']` · *Top-5 Retrieved:* `['tap_06_trang_0305', 'tap_06_trang_0301', 'tap_04_trang_0129', 'tap_02_trang_0117', 'tap_06_trang_0273']` · *Cited:* `['tap_06_trang_0301', 'tap_04_trang_0129']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp: - Mai Xuân Thưởng quê ở thôn Phú Lạc, xã Bình Thành, huyện Tây Sơn [tap_06_trang_0301]. - Huyện Tuy Viễn thuộc phủ Hoài Nhân, tức phủ Tuy Phước (tỉnh Bình Định sau này) [tap_04_tran
- **`qa_0171`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`1.0` · F1=`0.4906`
  - *Gold:* `['tap_10_trang_0232']` · *Top-5 Retrieved:* `['tap_10_trang_0232', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:20', 'tap_10_trang_0435', 'chg:2025-07-01:p:14']` · *Cited:* `['tap_10_trang_0232']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về Nghị định ngày 29/5/1947 hoặc danh sách các tỉnh sáp nhập vào Khu XI [tap_10_trang_0232].
- **`qa_0213`** (`administrative_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3214`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:31', 'chg:2025-07-01:p:75', 'chg:2025-07-01:p:37', 'chg:2025-07-01:p:48', 'chg:2025-07-01:p:68']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc sắp xếp hay sáp nhập tỉnh Bình Định theo Nghị quyết 202/2025/QH15.
- **`qa_0278`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1154`
  - *Gold:* `['tap_04_trang_0055']` · *Top-5 Retrieved:* `['tap_02_trang_0348', 'tap_04_trang_0099', 'tap_04_trang_0173', 'tap_04_trang_0154', 'tap_04_trang_0206']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến địa danh "Đoàn Thành" hoặc việc thế lực nhà Mạc từ Cao Bằng tiến chiếm địa điểm này để chia thế lực vào thế kỷ XVII.
- **`qa_0284`** (`historical_to_current_mapping`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.3913`
  - *Gold:* `['tap_04_trang_0333']` · *Top-5 Retrieved:* `['tap_04_trang_0330', 'tap_06_trang_0255', 'tap_04_trang_0335', 'tap_04_trang_0333', 'tap_04_trang_0334']` · *Cited:* `['tap_04_trang_0333']`
  - *Trả lời:* Vùng núi Tây Sơn Thượng đạo, nơi ba anh em nhà Tây Sơn lập căn cứ và xây dựng thành lũy trên đỉnh đèo An Khê, nay thuộc tỉnh Gia Lai [tap_04_trang_0333].
- **`qa_0328`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4737`
  - *Gold:* `['tap_06_trang_0223']` · *Top-5 Retrieved:* `['tap_06_trang_0169', 'tap_06_trang_0209', 'tap_06_trang_0222', 'tap_06_trang_0235', 'tap_06_trang_0313']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về sự kiện quân Pháp thua chạy vào ngày 4 tháng 4 năm 1885.
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.0` · F1=`0.5`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `['tap_11_trang_0434', 'tap_12_trang_0023', 'tap_11_trang_0442', 'tap_12_trang_0219', 'tap_12_trang_0141']` · *Cited:* `['tap_11_trang_0434', 'tap_11_trang_0442']`
  - *Trả lời:* Hội nghị Giơnevơ diễn ra từ ngày 8 tháng 5 năm 1954 [tap_11_trang_0434] tại thành phố Giơnevơ [tap_11_trang_0442].
- **`qa_0411`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.3579`
  - *Gold:* `['tap_03_trang_0313', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0313', 'tap_02_trang_0086', 'tap_03_trang_0469', 'tap_02_trang_0368', 'tap_01_trang_0437']` · *Cited:* `['tap_03_trang_0313']`
  - *Trả lời:* Làng Kính Chủ thời Lê - Nguyễn (thuộc tổng Kính Chủ, huyện Giáp Sơn, phủ Kinh Môn) trước năm 2025 thuộc tỉnh Hải Dương [tap_03_trang_0313]. Tuy nhiên, các bằng chứng được cung cấp không có thông tin về Nghị quyết 202/202
- **`qa_0419`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.4396`
  - *Gold:* `['tap_03_trang_0577', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0577', 'tap_01_trang_0438', 'tap_02_trang_0226', 'tap_02_trang_0233', 'tap_03_trang_0469']` · *Cited:* `['tap_03_trang_0577']`
  - *Trả lời:* Làng Mộ Trạch, huyện Đường An xưa (quê hương Lê Quang Bí) trước năm 2025 thuộc tỉnh Hải Dương [tap_03_trang_0577]. Tuy nhiên, các bằng chứng cung cấp không có thông tin về Nghị quyết 202/2025/QH15 nên không đủ căn cứ để 
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.15`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:15', 'chg:2025-07-01:p:33', 'chg:2025-07-01:p:80', 'chg:2025-07-01:p:19', 'tap_02_trang_0368']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về xã Tiên Sơn, huyện Yên Lạc hay thủ lĩnh Nguyễn Danh Phương. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0436`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.5` · F1=`0.4468`
  - *Gold:* `['tap_04_trang_0559', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_04_trang_0559', 'chg:2025-07-01:p:19', 'chg:2025-07-01:p:15', 'chg:2025-07-01:p:24', 'tap_04_trang_0205']` · *Cited:* `['tap_04_trang_0559']`
  - *Trả lời:* Làng Diên Hà, quê hương của Lê Quý Đôn, trước sắp xếp năm 2025 thuộc tỉnh Thái Bình [tap_04_trang_0559]. Dựa trên các bằng chứng được cung cấp về Nghị quyết 202/2025/QH15, không có thông tin về việc sắp xếp đơn vị hành c
- **`qa_0454`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.5321`
  - *Gold:* `['tap_08_trang_0491', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_08_trang_0491', 'tap_08_trang_0492', 'tap_09_trang_0505', 'tap_07_trang_0393', 'tap_08_trang_0346']` · *Cited:* `['tap_08_trang_0491']`
  - *Trả lời:* Địa điểm xảy ra vụ án nhà số 7 đường Barbier ngày 8/12/1928 (nay là phố Lý Trần Quán) trước năm 2025 thuộc Thành phố Hồ Chí Minh [tap_08_trang_0491]. Tuy nhiên, các bằng chứng được cung cấp không có thông tin về Nghị quy
