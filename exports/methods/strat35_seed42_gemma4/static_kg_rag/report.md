# Báo cáo Đánh giá Độc lập: `static_kg_rag`

- **Đợt thực nghiệm (`run_tag`):** `strat35_seed42_gemma4`
- **Thời điểm xuất:** `2026-12-24 14:17:16`
- **Tập dữ liệu:** `test` · `N = 35` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=grounded`

## 1. Chỉ số tầng Truy xuất (Retrieval)

| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 57.1% | 62.9% | **68.6%** | 77.1% | **62.5%** | 61.2% | 63.7% | **67.1%** | 74.3% | 41.7 |

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **57.6%** | 81.4% | 58.6% | 58.6% | **60.0%** | **95.7%** | 5.7% | 1224 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 5 | 20.0% | 23.3% | 33.4% | 20.0% | **20.0%** | 100.0% |
| `name_evolution` | 5 | 100.0% | 80.0% | 67.5% | 60.0% | **60.0%** | 100.0% |
| `administrative_evolution` | 5 | 80.0% | 68.3% | 55.4% | 60.0% | **40.0%** | 100.0% |
| `historical_to_current_mapping` | 5 | 60.0% | 60.0% | 55.3% | 60.0% | **70.0%** | 80.0% |
| `event_place_reasoning` | 5 | 80.0% | 80.0% | 72.6% | 80.0% | **80.0%** | 100.0% |
| `multi_hop_temporal_qa` | 5 | 50.0% | 62.0% | 48.8% | 50.0% | **50.0%** | 90.0% |
| `reorganization_2025` | 5 | 80.0% | 64.0% | 70.4% | 80.0% | **100.0%** | 100.0% |

## 4. Nhật ký mổ xẻ lỗi (15/35 câu chưa đạt tuyệt đối)

- **`qa_0016`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2785`
  - *Gold:* `['tap_03_trang_0572']` · *Top-5 Retrieved:* `['tap_03_trang_0299', 'tap_06_trang_0324', 'tap_03_trang_0559', 'tap_02_trang_0368', 'tap_06_trang_0278']` · *Cited:* `['tap_02_trang_0368']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về làng Lam Sơn là quê hương của danh tướng Lê Khôi. Chỉ có thông tin về hương Lam Sơn là quê hương Mường Việt của Lê Lợi và nhiều công thần khai quốc thời Lê Sơ,
- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2118`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `['tap_04_trang_0205', 'tap_04_trang_0201', 'tap_04_trang_0176', 'tap_04_trang_0258', 'tap_04_trang_0251']` · *Cited:* `['tap_04_trang_0176']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng quân đội nào trong tổ chức quân sự – hành chính thế kỷ XVII–XVIII ở Đàng Ngoài. Các tài liệu chỉ đề cập 
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3158`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `['tap_04_trang_0021', 'tap_05_trang_0613', 'tap_04_trang_0171', 'tap_04_trang_0582', 'tap_04_trang_0258']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên đường suy luận đồ thị, Hiến doanh là một bộ phận thuộc Xã Sơn Nam. Tuy nhiên, trong các bằng chứng văn bản được cung cấp, không có thông tin chi tiết về việc Hiến doanh là lỵ sở của trấn nào dưới thời Lê – Trịnh
- **`qa_0063`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2128`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0400', 'tap_10_trang_0043', 'tap_10_trang_0557', 'tap_10_trang_0563', 'tap_10_trang_0097']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên dữ liệu cung cấp, không có bằng chứng văn bản nào liệt kê chi tiết danh sách các tỉnh và thành phố cụ thể thuộc Khu VII trong giai đoạn 1945–1950. Đường suy luận đồ thị có đề cập đến Thành phố Bà Rịa, Thành phố 
- **`qa_0107`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2963`
  - *Gold:* `['tap_03_trang_0525']` · *Top-5 Retrieved:* `['tap_03_trang_0525', 'tap_05_trang_0202', 'tap_01_trang_0092', 'tap_04_trang_0370', 'tap_05_trang_0526']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến đoạn sông Hát hay xã Cù Sơn. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0131`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.75`
  - *Gold:* `['tap_06_trang_0301']` · *Top-5 Retrieved:* `['tap_04_trang_0330', 'tap_06_trang_0301', 'tap_06_trang_0302', 'tap_06_trang_0304', 'tap_06_trang_0278']` · *Cited:* `['tap_04_trang_0330']`
  - *Trả lời:* Huyện Tuy Viễn ở tỉnh Bình Định ngày nay là huyện Tuy Phước [tap_04_trang_0330].
- **`qa_0169`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`1.0` · F1=`0.4231`
  - *Gold:* `['tap_05_trang_0345']` · *Top-5 Retrieved:* `['tap_05_trang_0345', 'tap_05_trang_0672', 'tap_06_trang_0219', 'tap_05_trang_0686', 'tap_06_trang_0032']` · *Cited:* `['tap_05_trang_0345']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, văn bản chỉ cho biết mỏ đồng Tụ Long thuộc châu Vị Xuyên tỉnh Tuyên Quang [tap_05_trang_0345], nhưng không cung cấp thông tin về việc vùng này bị sáp nhập vào đơn vị hành chính nào 
- **`qa_0171`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.6207`
  - *Gold:* `['tap_10_trang_0232']` · *Top-5 Retrieved:* `['tap_10_trang_0232', 'tap_10_trang_0228', 'tap_10_trang_0227', 'tap_10_trang_0435', 'tap_10_trang_0213']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về Nghị định ngày 29/5/1947 hay việc sáp nhập hai tỉnh nào vào Khu XI (trước đó là Khu II).
- **`qa_0213`** (`administrative_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3448`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:79', 'chg:2025-07-01:p:48', 'chg:2025-07-01:p:31', 'chg:2025-07-01:p:92', 'chg:2025-07-01:p:37']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về việc sắp xếp hay sáp nhập tỉnh Bình Định theo Nghị quyết 202/2025/QH15.
- **`qa_0276`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.2812`
  - *Gold:* `['tap_03_trang_0605']` · *Top-5 Retrieved:* `['tap_02_trang_0453', 'tap_01_trang_0218', 'tap_01_trang_0227', 'tap_03_trang_0215', 'tap_05_trang_0168']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên dữ liệu được cung cấp, không có thông tin về làng Nhị Khê, huyện Thượng Phúc hay danh nhân Nguyễn Trãi trong các bằng chứng văn bản và đường suy luận đồ thị. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0278`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2034`
  - *Gold:* `['tap_04_trang_0055']` · *Top-5 Retrieved:* `['tap_04_trang_0206', 'tap_04_trang_0154', 'tap_06_trang_0139', 'tap_04_trang_0183', 'tap_04_trang_0099']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên đường suy luận đồ thị, Đoàn Thành hiện nay thuộc Tỉnh Lạng Sơn. Tuy nhiên, trong các bằng chứng văn bản được cung cấp không có thông tin về việc thế lực nhà Mạc từ Cao Bằng tiến chiếm Đoàn Thành để chia thế lực 
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2985`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `['tap_12_trang_0219', 'tap_12_trang_0031', 'tap_11_trang_0430', 'tap_11_trang_0497', 'tap_11_trang_0442']` · *Cited:* `['tap_11_trang_0442']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về ngày chính thức khai mạc và thành phố nơi diễn ra Hội nghị quốc tế Giơnevơ năm 1954. Các tài liệu chỉ đề cập đến việc ký hiệp định đình chỉ chiến sự vào ngày 2
- **`qa_0411`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.5` · F1=`0.6301`
  - *Gold:* `['tap_03_trang_0313', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0313', 'chg:2025-07-01:p:20', 'chg:2025-07-01:p:14', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:40']` · *Cited:* `['tap_03_trang_0313']`
  - *Trả lời:* Làng Kính Chủ thời Lê – Nguyễn thuộc tỉnh Hải Dương [tap_03_trang_0313]. Sau Nghị quyết 202/2025/QH15, địa danh này hiện là thôn Dương Nham, xã Phạm Mệnh, huyện Kinh Môn, tỉnh Hải Dương [tap_03_trang_0313].
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2609`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_05_trang_0527', 'chg:2025-07-01:p:33', 'chg:2025-07-01:p:15', 'chg:2025-07-01:p:66', 'chg:2025-07-01:p:80']` · *Cited:* `['chg:2025-07-01:p:33', 'chg:2025-07-01:p:15', 'chg:2025-07-01:p:66', 'chg:2025-07-01:p:80']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp: - Xã Tiên Sơn thuộc Tỉnh Bắc Ninh [ViGeoTimeKG]. - Không có thông tin trong các văn bản pháp luật về việc sắp xếp đơn vị hành chính đối với Tỉnh Bắc Ninh hoặc xã Tiên Sơn theo Nghị 
- **`qa_0436`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.0845`
  - *Gold:* `['tap_04_trang_0559', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:24', 'chg:2025-07-01:p:08', 'chg:2025-07-01:p:19', 'chg:2025-07-01:p:96', 'chg:2025-07-01:p:37']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên bằng chứng được cung cấp, không có thông tin về vị trí hành chính của Làng Diên Hà hay Bảng nhãn Lê Quý Đôn, do đó không đủ bằng chứng để trả lời câu hỏi này.
