# Báo cáo Đánh giá Độc lập: `vector_rag`

- **Đợt thực nghiệm (`run_tag`):** `strat35_seed42_gemma4`
- **Thời điểm xuất:** `2026-12-24 14:09:34`
- **Tập dữ liệu:** `test` · `N = 35` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=grounded`

## 1. Chỉ số tầng Truy xuất (Retrieval)

| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 34.3% | 51.4% | **57.1%** | 62.9% | **43.1%** | 44.5% | 46.3% | **54.3%** | 60.0% | 134.8 |

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **57.0%** | 81.4% | 53.4% | 54.3% | **55.7%** | **94.3%** | 8.6% | 1010 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 5 | 20.0% | 6.7% | 40.0% | 20.0% | **20.0%** | 100.0% |
| `name_evolution` | 5 | 80.0% | 56.7% | 82.3% | 80.0% | **80.0%** | 90.0% |
| `administrative_evolution` | 5 | 80.0% | 65.0% | 57.6% | 80.0% | **60.0%** | 80.0% |
| `historical_to_current_mapping` | 5 | 60.0% | 35.8% | 45.0% | 60.0% | **50.0%** | 100.0% |
| `event_place_reasoning` | 5 | 40.0% | 32.5% | 67.5% | 40.0% | **50.0%** | 90.0% |
| `multi_hop_temporal_qa` | 5 | 20.0% | 25.0% | 34.7% | 20.0% | **30.0%** | 100.0% |
| `reorganization_2025` | 5 | 80.0% | 80.0% | 72.0% | 80.0% | **100.0%** | 100.0% |

## 4. Nhật ký mổ xẻ lỗi (18/35 câu chưa đạt tuyệt đối)

- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3214`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `['tap_04_trang_0127', 'tap_02_trang_0417', 'tap_03_trang_0395', 'tap_03_trang_0089', 'tap_05_trang_0213']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến việc hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng quân đội nào trong tổ chức quân sự – hành chính thế kỷ XVII–XVIII ở Đàng Ngoài.
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3333`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `['tap_02_trang_0087', 'tap_03_trang_0391', 'tap_03_trang_0020', 'tap_05_trang_0108', 'tap_04_trang_0103']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "Hiến doanh" hay việc đây là lỵ sở của trấn nào dưới thời Lê – Trịnh.
- **`qa_0037`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.24`
  - *Gold:* `['tap_05_trang_0135']` · *Top-5 Retrieved:* `['tap_04_trang_0036', 'tap_05_trang_0091', 'tap_05_trang_0513', 'tap_03_trang_0474', 'tap_05_trang_0125']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về việc phủ Nam Sách kiêm quản những huyện nào trong hệ thống hành chính nửa đầu thế kỷ XIX thời Nguyễn.
- **`qa_0063`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1408`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0557', 'tap_10_trang_0252', 'tap_13_trang_0164', 'tap_10_trang_0258', 'tap_10_trang_0215']` · *Cited:* `['tap_10_trang_0252']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin chi tiết về danh sách các tỉnh và thành phố cụ thể bao gồm trong Khu VII ở Nam Bộ giai đoạn 1945–1950, chỉ có thông tin Khu VII có căn cứ Tân Uyên dọc sông Đồng N
- **`qa_0131`** (`name_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`0.0` · F1=`0.5517`
  - *Gold:* `['tap_06_trang_0301']` · *Top-5 Retrieved:* `['tap_02_trang_0117', 'tap_04_trang_0112', 'tap_04_trang_0129', 'tap_04_trang_0041', 'tap_05_trang_0099']` · *Cited:* `['tap_04_trang_0129']`
  - *Trả lời:* Huyện Tuy Viễn thuộc phủ Hoài Nhân (tỉnh Bình Định sau này) ngày nay là phủ Tuy Phước [tap_04_trang_0129].
- **`qa_0171`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`0.0` · CiteR=`1.0` · F1=`0.4906`
  - *Gold:* `['tap_10_trang_0232']` · *Top-5 Retrieved:* `['tap_10_trang_0232', 'chg:2025-07-01:p:20', 'chg:2025-07-01:p:14', 'chg:2025-07-01:p:42', 'tap_14_trang_0291']` · *Cited:* `['tap_10_trang_0232', 'chg:2025-07-01:p:20', 'chg:2025-07-01:p:14', 'chg:2025-07-01:p:42', 'tap_14_trang_0291']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về Nghị định ngày 29/5/1947 hoặc danh sách các tỉnh sáp nhập vào Khu XI [tap_10_trang_0232], [chg:2025-07-01:p:20], [chg:2025-07-01:p:14], [chg:2025-07-01:p:42], 
- **`qa_0219`** (`administrative_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.274`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:31', 'chg:2025-07-01:p:75', 'chg:2025-07-01:p:80', 'chg:2025-07-01:p:52', 'chg:2025-07-01:p:37']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc sắp xếp đơn vị hành chính đối với tỉnh Bình Dương theo Nghị quyết 202/2025/QH15. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0273`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.25`
  - *Gold:* `['tap_03_trang_0580']` · *Top-5 Retrieved:* `['tap_02_trang_0146', 'tap_03_trang_0372', 'tap_05_trang_0248', 'tap_01_trang_0333', 'tap_05_trang_0556']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến địa điểm nhà ông ngoại vua Lê Thánh Tông hoặc nơi ông chào đời năm 1442.
- **`qa_0278`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.0952`
  - *Gold:* `['tap_04_trang_0055']` · *Top-5 Retrieved:* `['tap_02_trang_0348', 'tap_02_trang_0019', 'tap_03_trang_0501', 'tap_04_trang_0275', 'tap_02_trang_0042']` · *Cited:* `['tap_04_trang_0275']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến việc thế lực nhà Mạc từ Cao Bằng tiến chiếm Đoàn Thành để chia thế lực vào thế kỷ XVII. Bằng chứng [tap_04_trang_0275] chỉ nhắc đến Đoàn Thành là n
- **`qa_0284`** (`historical_to_current_mapping`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.383`
  - *Gold:* `['tap_04_trang_0333']` · *Top-5 Retrieved:* `['tap_04_trang_0330', 'tap_04_trang_0339', 'tap_04_trang_0333', 'tap_04_trang_0337', 'tap_04_trang_0335']` · *Cited:* `['tap_04_trang_0333']`
  - *Trả lời:* Vùng núi Tây Sơn Thượng đạo, nơi ba anh em nhà Tây Sơn dựng cờ khởi nghĩa và xây dựng thành lũy trên đỉnh đèo An Khê, nay thuộc tỉnh Gia Lai [tap_04_trang_0333].
- **`qa_0326`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.338`
  - *Gold:* `['tap_06_trang_0217']` · *Top-5 Retrieved:* `['tap_06_trang_0104', 'tap_06_trang_0128', 'tap_08_trang_0384', 'tap_09_trang_0037', 'tap_07_trang_0559']` · *Cited:* `['tap_06_trang_0128']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về sự kiện nghĩa binh đốt cháy tàu chiến Pháp vào ngày 15 tháng 3 năm 1884. Bằng chứng chỉ ghi nhận sự kiện đốt tàu chiến Espérance của Pháp trên sông Nhật Tảo và
- **`qa_0328`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4737`
  - *Gold:* `['tap_06_trang_0223']` · *Top-5 Retrieved:* `['tap_06_trang_0203', 'tap_06_trang_0169', 'tap_06_trang_0135', 'tap_10_trang_0590', 'tap_06_trang_0320']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về sự kiện quân Pháp thua chạy vào ngày 4 tháng 4 năm 1885.
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.0` · F1=`0.7143`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `['tap_11_trang_0434', 'tap_10_trang_0536', 'tap_10_trang_0165', 'tap_09_trang_0269', 'tap_13_trang_0441']` · *Cited:* `['tap_11_trang_0434']`
  - *Trả lời:* Hội nghị Giơnevơ khai mạc vào ngày 8 tháng 5 năm 1954 [tap_11_trang_0434] tại thành phố Giơnevơ [tap_11_trang_0434].
- **`qa_0411`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2247`
  - *Gold:* `['tap_03_trang_0313', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0368', 'tap_04_trang_0088', 'tap_03_trang_0469', 'tap_02_trang_0086', 'tap_01_trang_0437']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "Làng Kính Chủ", "tổng Kính Chủ", "huyện Giáp Sơn", "phủ Kinh Môn" hay "Nghị quyết 202/2025/QH15". Do đó, tôi không đủ bằng chứng để trả lờ
- **`qa_0419`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3368`
  - *Gold:* `['tap_03_trang_0577', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_01_trang_0438', 'tap_03_trang_0469', 'tap_02_trang_0146', 'tap_02_trang_0233', 'tap_03_trang_0501']` · *Cited:* `['tap_01_trang_0438']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, làng Mộ Trạch xưa là ấp Khả Mộ, hiện nay thuộc xã Tân Hồng, huyện Bình Giang, tỉnh Hải Dương [tap_01_trang_0438]. Tuy nhiên, các tài liệu cung cấp không có thông tin về Nghị quyết 2
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.25`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_05_trang_0097', 'tap_04_trang_0112', 'tap_02_trang_0244', 'tap_04_trang_0035', 'tap_02_trang_0368']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về xã Tiên Sơn, huyện Yên Lạc, thủ lĩnh Nguyễn Danh Phương hay Nghị quyết 202/2025/QH15. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0436`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.4138`
  - *Gold:* `['tap_04_trang_0559', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0642', 'tap_01_trang_0652', 'tap_04_trang_0205', 'tap_04_trang_0559', 'tap_04_trang_0611']` · *Cited:* `['tap_04_trang_0559']`
  - *Trả lời:* Làng Diên Hà, quê hương của Lê Quý Đôn, trước sắp xếp năm 2025 thuộc tỉnh Thái Bình [tap_04_trang_0559]. Tuy nhiên, các bằng chứng văn bản được cung cấp không có thông tin về Nghị quyết 202/2025/QH15 nên không đủ căn cứ 
- **`qa_0454`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.5098`
  - *Gold:* `['tap_08_trang_0491', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_08_trang_0491', 'tap_08_trang_0492', 'tap_08_trang_0346', 'tap_10_trang_0199', 'tap_07_trang_0393']` · *Cited:* `['tap_08_trang_0491']`
  - *Trả lời:* Địa điểm xảy ra vụ án nhà số 7 đường Barbier ngày 8/12/1928 (nay là phố Lý Trần Quán) thuộc Thành phố Hồ Chí Minh [tap_08_trang_0491]. Ngữ cảnh cung cấp không có thông tin về Nghị quyết 202/2025/QH15 hay việc hợp nhất th
