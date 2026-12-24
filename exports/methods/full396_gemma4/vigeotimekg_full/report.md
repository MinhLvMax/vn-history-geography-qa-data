# Báo cáo Đánh giá Độc lập: `vigeotimekg_full`

- **Đợt thực nghiệm (`run_tag`):** `full396_gemma4`
- **Thời điểm xuất:** `2026-12-24 19:19:37`
- **Tập dữ liệu:** `test` · `N = 396` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=grounded`

## 1. Chỉ số tầng Truy xuất (Retrieval)

| R@1 | R@3 | R@5 | R@10 | MRR | nDCG@5 | nDCG@10 | Evid.R@5 | Evid.R@10 | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 65.9% | 81.1% | **83.3%** | 86.6% | **73.7%** | 72.2% | 73.3% | **79.7%** | 82.7% | 12684.2 |

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **67.2%** | 81.2% | 77.0% | 78.4% | **87.5%** | **98.9%** | 1.8% | 1361 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 56 | 60.7% | 47.2% | 58.7% | 60.7% | **71.4%** | 99.1% |
| `name_evolution` | 56 | 91.1% | 79.8% | 73.3% | 89.3% | **92.0%** | 100.0% |
| `administrative_evolution` | 60 | 95.0% | 86.4% | 70.8% | 95.0% | **95.8%** | 100.0% |
| `historical_to_current_mapping` | 64 | 95.3% | 85.9% | 70.3% | 95.3% | **96.9%** | 100.0% |
| `event_place_reasoning` | 56 | 87.5% | 75.7% | 79.4% | 83.9% | **91.1%** | 99.1% |
| `multi_hop_temporal_qa` | 72 | 59.0% | 70.8% | 53.8% | 56.2% | **74.3%** | 95.1% |
| `reorganization_2025` | 32 | 65.6% | 64.1% | 67.2% | 65.6% | **96.9%** | 100.0% |

## 4. Nhật ký mổ xẻ lỗi (57/396 câu chưa đạt tuyệt đối)

- **`qa_0005`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2192`
  - *Gold:* `['tap_01_trang_0459']` · *Top-5 Retrieved:* `['tap_01_trang_0433', 'tap_01_trang_0451', 'tap_01_trang_0456', 'tap_02_trang_0233', 'tap_02_trang_0172']` · *Cited:* `['tap_01_trang_0451']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về "huyện Lâm Ấp" dưới thời Tần. Tài liệu chỉ ghi nhận nhà Tần đặt Tượng quận thuộc đất tây nam Quảng Tây và một phần Quý Châu, Trung Quốc, còn huyện Tượng Lâm (đ
- **`qa_0015`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2188`
  - *Gold:* `['tap_03_trang_0433']` · *Top-5 Retrieved:* `['tap_02_trang_0171', 'tap_03_trang_0466', 'tap_02_trang_0170', 'tap_02_trang_0233', 'tap_02_trang_0037']` · *Cited:* `['tap_03_trang_0466']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, tài liệu chỉ đề cập Yên Bang là nơi thủy binh triều Mạc giong thuyền ra biển để tiến vào Quảng Nam [tap_03_trang_0466], nhưng không cung cấp thông tin về việc vùng đất này tương ứng
- **`qa_0021`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2439`
  - *Gold:* `['tap_04_trang_0036']` · *Top-5 Retrieved:* `['tap_04_trang_0202', 'tap_04_trang_0203', 'chg:2025-07-01:p:44', 'tap_03_trang_0300', 'tap_04_trang_0502']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về xã Trà Bát hoặc huyện cổ mà xã này trực thuộc vào thế kỷ XVII–XVIII.
- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `['tap_04_trang_0127', 'tap_04_trang_0217', 'tap_04_trang_0276', 'tap_04_trang_0176', 'tap_04_trang_0270']` · *Cited:* `['tap_04_trang_0176', 'tap_04_trang_0276']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin chi tiết về việc hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng quân đội cụ thể nào trong tổ chức quân sự – hành chính ở Đàng Ngoài thế kỷ XVII–XVIII. Các tài 
- **`qa_0025`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4651`
  - *Gold:* `['tap_04_trang_0194']` · *Top-5 Retrieved:* `['tap_05_trang_0158', 'tap_04_trang_0153', 'tap_04_trang_0608', 'tap_04_trang_0112', 'tap_04_trang_0502']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến châu Xuân Đài và xã Đông Thẩm thuộc phủ nào dưới thời chúa Nguyễn.
- **`qa_0026`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.375`
  - *Gold:* `['tap_04_trang_0195']` · *Top-5 Retrieved:* `['tap_04_trang_0222', 'tap_04_trang_0217', 'tap_05_trang_0407', 'tap_04_trang_0203', 'tap_04_trang_0235']` · *Cited:* `['tap_05_trang_0407']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về xã Tiên Lễ hay sản vật nhân sâm, và chỉ có thông tin làng Phù Lưu thuộc huyện Từ Sơn, tỉnh Bắc Ninh [tap_05_trang_0407]. Do đó, không đủ bằng chứng để trả lời 
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2308`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `['tap_04_trang_0096', 'tap_04_trang_0258', 'tap_04_trang_0176', 'tap_04_trang_0103', 'tap_04_trang_0171']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "Hiến doanh" hay lỵ sở của các trấn dưới thời Lê – Trịnh. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0034`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2222`
  - *Gold:* `['tap_05_trang_0116']` · *Top-5 Retrieved:* `['tap_05_trang_0580', 'tap_05_trang_0561', 'tap_04_trang_0136', 'tap_05_trang_0132', 'tap_06_trang_0310']` · *Cited:* `['tap_04_trang_0136']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin chi tiết về các phủ và huyện thuộc tỉnh Phú Yên dưới triều Nguyễn (nửa đầu thế kỷ XIX). Văn bản chỉ đề cập đến việc chúa Nguyễn Phúc Tần đánh lấy lại đất Phú Yên 
- **`qa_0035`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.0` · F1=`0.4364`
  - *Gold:* `['tap_05_trang_0117']` · *Top-5 Retrieved:* `['tap_05_trang_0580', 'tap_05_trang_0618', 'tap_05_trang_0027', 'tap_05_trang_0094', 'tap_02_trang_0306']` · *Cited:* `['tap_05_trang_0580']`
  - *Trả lời:* Trong tổ chức hành chính thời Nguyễn, cụm địa danh Sơn - Hưng - Tuyên chỉ ba tỉnh là Sơn La (không được nêu tên cụ thể nhưng nằm trong chức danh Thự Tổng đốc Sơn - Hưng - Tuyên), Hưng Hóa và Tuyên Quang [tap_05_trang_058
- **`qa_0037`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.24`
  - *Gold:* `['tap_05_trang_0135']` · *Top-5 Retrieved:* `['tap_05_trang_0513', 'tap_05_trang_0263', 'tap_05_trang_0110', 'tap_05_trang_0091', 'tap_04_trang_0036']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về việc phủ Nam Sách kiêm quản những huyện nào trong hệ thống hành chính nửa đầu thế kỷ XIX thời Nguyễn.
- **`qa_0039`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2`
  - *Gold:* `['tap_05_trang_0252']` · *Top-5 Retrieved:* `['tap_04_trang_0188', 'tap_05_trang_0297', 'tap_05_trang_0222', 'tap_02_trang_0226', 'tap_04_trang_0298']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin nào đề cập đến "xã Mai Xá" hay việc xã này thuộc dinh nào vào thời Nguyễn. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0048`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3243`
  - *Gold:* `['tap_07_trang_0396']` · *Top-5 Retrieved:* `['tap_07_trang_0616', 'tap_07_trang_0099', 'tap_07_trang_0129', 'tap_07_trang_0081', 'tap_07_trang_0025']` · *Cited:* `['tap_07_trang_0099']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến mỏ Hà Tu hay công ty quản lý mỏ này [tap_07_trang_0099].
- **`qa_0051`** (`historical_place_fact`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.6316`
  - *Gold:* `['tap_08_trang_0541']` · *Top-5 Retrieved:* `['tap_08_trang_0334', 'tap_08_trang_0541', 'tap_04_trang_0316', 'tap_08_trang_0153', 'tap_02_trang_0477']` · *Cited:* `['tap_08_trang_0334', 'tap_08_trang_0541']`
  - *Trả lời:* Trong giai đoạn 1919–1930, địa bàn Yên Viên nơi đặt Nhà máy gạch Hưng Ký được ghi nhận thuộc Hà Nội [tap_08_trang_0334] và Bắc Ninh [tap_08_trang_0541].
- **`qa_0061`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0400', 'tap_10_trang_0043', 'tap_11_trang_0255', 'tap_10_trang_0433', 'tap_10_trang_0566']` · *Cited:* `['tap_10_trang_0433']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin chi tiết về danh sách các tỉnh cụ thể thuộc Khu IV trong giai đoạn 1945–1950; tài liệu chỉ đề cập đến việc Khu 4 và Phân khu Bình Trị Thiên được hợp nhất thành Li
- **`qa_0062`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2143`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0557', 'tap_10_trang_0252', 'tap_10_trang_0566', 'tap_10_trang_0258', 'tap_10_trang_0162']` · *Cited:* `['tap_10_trang_0252', 'tap_10_trang_0566']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có văn bản nào liệt kê chi tiết danh sách đầy đủ các tỉnh thuộc Khu V trong thời kỳ 1945–1950. Các tài liệu chỉ đề cập đến một số địa danh liên quan đến Khu V như vùng tự do N
- **`qa_0064`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1647`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `['tap_10_trang_0612', 'tap_10_trang_0566', 'tap_10_trang_0618', 'tap_11_trang_0487', 'tap_10_trang_0503']` · *Cited:* `['tap_10_trang_0503']`
  - *Trả lời:* Trong giai đoạn 1945–1950, khu vực tiền tệ ở Bắc Bộ và Bắc Trung Bộ (bao gồm Việt Bắc, đồng bằng Bắc Bộ, Thanh - Nghệ - Tĩnh và Quảng Bình) lưu hành giấy bạc do Chính phủ Trung ương phát hành [tap_10_trang_0503]. Tuy nhi
- **`qa_0069`** (`historical_place_fact`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2333`
  - *Gold:* `['tap_12_trang_0380']` · *Top-5 Retrieved:* `['tap_12_trang_0104', 'tap_13_trang_0164', 'tap_13_trang_0118', 'tap_12_trang_0392', 'tap_11_trang_0220']` · *Cited:* `['tap_12_trang_0104']`
  - *Trả lời:* Dựa trên bằng chứng được cung cấp, văn bản có đề cập đến việc thành lập Khu tự trị Tây Bắc vào năm 1955 [tap_12_trang_0104], tuy nhiên không cung cấp thông tin chi tiết về việc khu tự trị này bao gồm những tỉnh nào.
- **`qa_0080`** (`name_evolution`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.9`
  - *Gold:* `['tap_01_trang_0457']` · *Top-5 Retrieved:* `['tap_01_trang_0457', 'tap_01_trang_0458', 'tap_02_trang_0097', 'tap_01_trang_0461', 'tap_01_trang_0359']` · *Cited:* `['tap_01_trang_0457']`
  - *Trả lời:* Theo sách Tân Đường thư, sau niên hiệu Chí Đức (756–758), Lâm Ấp đổi tên là Hoàn Vương và còn được gọi là Chiêm Bất Lao hoặc Chiêm Bà [tap_01_trang_0457].
- **`qa_0117`** (`name_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4074`
  - *Gold:* `['tap_04_trang_0457']` · *Top-5 Retrieved:* `['tap_05_trang_0310', 'tap_04_trang_0430', 'tap_05_trang_0110', 'tap_05_trang_0145', 'tap_04_trang_0458']` · *Cited:* `['tap_04_trang_0458']`
  - *Trả lời:* Dưới thời Nguyễn Ánh, dinh Trường Đồn được đổi tên thành dinh Trấn Định vào năm 1781 [tap_04_trang_0458]. Tuy nhiên, bằng chứng cung cấp không có thông tin về việc đơn vị này tương ứng với tỉnh nào sau này.
- **`qa_0123`** (`name_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1967`
  - *Gold:* `['tap_05_trang_0126']` · *Top-5 Retrieved:* `['tap_05_trang_0547', 'tap_05_trang_0546', 'tap_05_trang_0459', 'tap_05_trang_0549', 'tap_05_trang_0544']` · *Cited:* `['tap_05_trang_0547', 'tap_05_trang_0544']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào cho thấy Phiên An là một tỉnh hay được đổi tên thành tỉnh khác; Phiên An được nhắc đến là một thành (thành Phiên An) và là căn cứ cuối cùng của nghĩa quân Lê 
- **`qa_0130`** (`name_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4118`
  - *Gold:* `['tap_06_trang_0278']` · *Top-5 Retrieved:* `['tap_05_trang_0363', 'tap_05_trang_0467', 'tap_02_trang_0117', 'tap_02_trang_0373', 'tap_06_trang_0323']` · *Cited:* `['tap_05_trang_0363']`
  - *Trả lời:* Dựa trên bằng chứng được cung cấp, huyện Lang Tài thời kỳ này (thế kỷ XIX) có tên gọi là huyện Lang Tài [tap_05_trang_0363].
- **`qa_0132`** (`name_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.5`
  - *Gold:* `['tap_06_trang_0359']` · *Top-5 Retrieved:* `['tap_06_trang_0345', 'tap_09_trang_0073', 'tap_06_trang_0352', 'tap_08_trang_0263', 'tap_05_trang_0039']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến việc Toàn quyền Đông Dương ra Nghị định năm 1899 để đổi tên gọi đơn vị hành chính "hạt" ở Nam Kỳ thành tên gọi khác.
- **`qa_0143`** (`administrative_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4359`
  - *Gold:* `['tap_02_trang_0098']` · *Top-5 Retrieved:* `['tap_02_trang_0620', 'tap_02_trang_0174', 'tap_02_trang_0171', 'tap_08_trang_0299', 'tap_02_trang_0374']` · *Cited:* `['tap_02_trang_0374']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin cụ thể về tên gọi đơn vị hành chính cấp cơ sở ở khu vực miền núi vào thế kỷ X. Tài liệu chỉ đề cập đến việc đơn vị "sách" và "trại" được dùng cho miền núi nhưng k
- **`qa_0145`** (`administrative_evolution`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.7216`
  - *Gold:* `['tap_02_trang_0640']` · *Top-5 Retrieved:* `['tap_02_trang_0640', 'tap_02_trang_0434', 'tap_04_trang_0029', 'tap_02_trang_0495', 'tap_02_trang_0436']` · *Cited:* `['tap_02_trang_0640', 'tap_02_trang_0434']`
  - *Trả lời:* Năm 1307, nhà Trần cử Hành khiển Đoàn Nhữ Hài đến cai quản và đổi hai châu Ồ, Lý thành châu Thuận và châu Hóa [tap_02_trang_0640]. Vùng đất này tương ứng với địa bàn ngày nay là vùng phía nam tỉnh Quảng Trị và Thừa Thiên
- **`qa_0199`** (`administrative_evolution`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.5854`
  - *Gold:* `['tap_14_trang_0051']` · *Top-5 Retrieved:* `['tap_12_trang_0380', 'tap_14_trang_0291', 'tap_06_trang_0363', 'chg:2025-07-01:p:01', 'chg:2025-07-01:p:42']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc tỉnh Hà Tây sáp nhập vào thành phố Hà Nội vào năm nào.
- **`qa_0265`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3636`
  - *Gold:* `['tap_03_trang_0380']` · *Top-5 Retrieved:* `['tap_03_trang_0299', 'tap_02_trang_0368', 'tap_02_trang_0109', 'tap_05_trang_0467', 'tap_01_trang_0384']` · *Cited:* `['tap_03_trang_0299']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về huyện Lôi Dương là quê gốc họ Trịnh ở xã Thủy Chú hay đất Tống Sơn là quê gốc họ Nguyễn. Bằng chứng chỉ đề cập huyện Lôi Dương, phủ Thanh Hóa (quê của Lê Niệm)
- **`qa_0272`** (`historical_to_current_mapping`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2989`
  - *Gold:* `['tap_03_trang_0562']` · *Top-5 Retrieved:* `['tap_02_trang_0447', 'tap_04_trang_0055', 'tap_03_trang_0397', 'tap_04_trang_0309', 'tap_02_trang_0172']` · *Cited:* `['tap_04_trang_0309', 'tap_04_trang_0055']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến danh tướng Đặng Dung hay xác định huyện Thiên Lộc thuộc trấn Nghệ An xưa nay là địa phương nào. Các tài liệu chỉ nhắc đến huyện Thiên Lộc là một tr
- **`qa_0302`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3`
  - *Gold:* `['tap_02_trang_0245']` · *Top-5 Retrieved:* `['tap_02_trang_0135', 'tap_03_trang_0449', 'tap_05_trang_0275', 'tap_02_trang_0244', 'tap_06_trang_0379']` · *Cited:* `['tap_02_trang_0244']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc khơi đào dòng sông nào vào năm 1089 dưới triều Lý. Các sự kiện đào sông thời Lý được ghi nhận bao gồm đào kênh Đãn Nãi năm 1029 và đào kênh Lầm năm 1051 [
- **`qa_0309`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3226`
  - *Gold:* `['tap_03_trang_0496']` · *Top-5 Retrieved:* `['tap_05_trang_0560', 'tap_05_trang_0561', 'tap_06_trang_0181', 'tap_02_trang_0618', 'tap_04_trang_0277']` · *Cited:* `['tap_04_trang_0277']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về cuộc nổi dậy do "Lê Ý" lãnh đạo. Chỉ có thông tin về cuộc nổi dậy do Lê Duy Mật lãnh đạo bắt đầu từ cuối năm 1738 tại vùng Cẩm Thủy, Thanh Hóa [tap_04_trang_02
- **`qa_0312`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2791`
  - *Gold:* `['tap_04_trang_0272']` · *Top-5 Retrieved:* `['tap_04_trang_0296', 'tap_06_trang_0181', 'tap_04_trang_0276', 'tap_05_trang_0537', 'tap_06_trang_0046']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng văn bản được cung cấp, không có thông tin về cuộc khởi nghĩa nông dân do Thoan và Thiều lãnh đạo.
- **`qa_0328`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`0.0` · F1=`0.3333`
  - *Gold:* `['tap_06_trang_0223']` · *Top-5 Retrieved:* `['tap_06_trang_0222', 'tap_06_trang_0209', 'tap_06_trang_0273', 'tap_06_trang_0313', 'tap_06_trang_0327']` · *Cited:* `['tap_06_trang_0222']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về sự kiện quân Pháp thua chạy vào ngày 4 tháng 4 năm 1885. Bằng chứng chỉ ghi nhận quân Pháp tháo chạy về Chù vào ngày 1-4-1885 sau thất bại tại Lạng Sơn [tap_06
- **`qa_0346`** (`event_place_reasoning`) · EvidR@5=`1.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`1.0` · F1=`0.8713`
  - *Gold:* `['tap_09_trang_0253']` · *Top-5 Retrieved:* `['tap_09_trang_0253', 'tap_09_trang_0252', 'tap_09_trang_0225', 'tap_09_trang_0255', 'tap_09_trang_0223']` · *Cited:* `['tap_09_trang_0253']`
  - *Trả lời:* Trong tháng 9 và tháng 10/1930, công nhân và binh lính Hải Phòng đã vô hiệu hóa hai chuyến tàu Pháp cập bến Sáu Kho đi Hương Cảng nhằm phối hợp với quân đội Tường Giới Thạch đàn áp cách mạng Trung Quốc [tap_09_trang_0253
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4667`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `['tap_11_trang_0434', 'tap_11_trang_0449', 'tap_12_trang_0142', 'tap_11_trang_0442', 'tap_12_trang_0219']` · *Cited:* `['tap_11_trang_0434']`
  - *Trả lời:* Hội nghị Giơnevơ chính thức diễn ra từ ngày 8 tháng 5 năm 1954 [tap_11_trang_0434] tại thành phố Giơnevơ [tap_11_trang_0434].
- **`qa_0375`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4231`
  - *Gold:* `['tap_02_trang_0029', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0171', 'tap_02_trang_0233', 'tap_02_trang_0371', 'tap_02_trang_0173', 'tap_02_trang_0370']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến "Hồng Châu" thời Lý hoặc việc chia thành hai phủ Thượng Hồng và Hạ Hồng. Do đó, không đủ bằng chứng để xác định vùng đất này tương ứng với tỉnh nào
- **`qa_0383`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.5` · CiteR=`0.0` · F1=`0.1707`
  - *Gold:* `['tap_02_trang_0349', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0233', 'tap_03_trang_0300', 'tap_02_trang_0448', 'chg:2025-07-01:p:56', 'chg:2025-07-01:p:42']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến hai ấp Thần Khê và Cả Lũ hoặc việc Trần Tự Khánh cấp đất cho tướng Nộn. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0392`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.4318`
  - *Gold:* `['tap_02_trang_0512', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0512', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:04', 'chg:2025-07-01:p:20', 'tap_02_trang_0545']` · *Cited:* `['tap_02_trang_0512']`
  - *Trả lời:* Châu Thùy Vĩ trên tuyến đường bộ dọc hữu ngạn sông Thao thời Trần tương ứng với hai tỉnh Lào Cai và Yên Bái [tap_02_trang_0512]. Tuy nhiên, trong các bằng chứng được cung cấp không có thông tin về việc sáp nhập hai tỉnh 
- **`qa_0396`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1728`
  - *Gold:* `['tap_02_trang_0568', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_01_trang_0283', 'tap_03_trang_0299', 'tap_03_trang_0277', 'tap_01_trang_0385', 'tap_01_trang_0218']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến xã Hạ Lạc, huyện Thanh Lâm hay nhân vật Hạ Nghi thời Trần. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0397`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1667`
  - *Gold:* `['tap_02_trang_0568', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0299', 'tap_06_trang_0258', 'chg:2025-07-01:p:24', 'chg:2025-07-01:p:44', 'tap_06_trang_0254']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về xã Song Khê hay huyện Yên Dũng trong văn bản và đường đồ thị. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0399`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1538`
  - *Gold:* `['tap_02_trang_0571', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:33', 'chg:2025-07-01:p:24', 'tap_02_trang_0368', 'chg:2025-07-01:p:25', 'chg:2025-07-01:p:79']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về "Xã Ba Lỗ", "huyện Tân Phúc" hay "Đoàn Xuân Lôi". Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0400`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.3023`
  - *Gold:* `['tap_02_trang_0571', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0369', 'tap_02_trang_0172', 'tap_02_trang_0171', 'chg:2025-07-01:p:38', 'chg:2025-07-01:p:40']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến "Huyện Nha Nghi" thời Trần. Do đó, không đủ bằng chứng để xác định huyện này tương ứng với địa danh nào hiện nay cũng như trạng thái sau Nghị quyết
- **`qa_0404`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`1.0` · Faith=`0.5` · CiteR=`0.5` · F1=`0.4946`
  - *Gold:* `['tap_02_trang_0654', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0654', 'tap_02_trang_0126', 'tap_02_trang_0125', 'tap_02_trang_0637', 'tap_02_trang_0655']` · *Cited:* `['tap_02_trang_0654']`
  - *Trả lời:* Vào thế kỷ XI–XIII, khi kinh đô Champa chuyển dịch xuống phía Nam, kiến trúc tháp miếu tập trung tại vùng nay là Bình Định [tap_02_trang_0654]. Theo dữ liệu đồ thị, tỉnh Bình Định (trước 2025) sau đợt sắp xếp năm 2025 na
- **`qa_0416`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.0789`
  - *Gold:* `['tap_03_trang_0518', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0516', 'tap_03_trang_0093', 'tap_03_trang_0525', 'tap_15_trang_0067', 'tap_03_trang_0533']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến "Châu Thu Vật" hay sự kiện "Vũ Công Kỷ tung quân đánh quân Mạc". Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0421`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1644`
  - *Gold:* `['tap_03_trang_0596', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_01_trang_0438', 'tap_06_trang_0304', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:40', 'chg:2025-07-01:p:38']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về làng Phương Lai, huyện Vũ Tiên hay Tiến sĩ Nguyễn Bảo, do đó không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0422`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1579`
  - *Gold:* `['tap_03_trang_0600', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_01_trang_0385', 'tap_01_trang_0282', 'chg:2025-07-01:p:79', 'chg:2025-07-01:p:48', 'chg:2025-07-01:p:19']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về danh sĩ Nguyễn Dữ, làng Đỗ Tùng hay huyện Trường Tân. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0423`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.169`
  - *Gold:* `['tap_03_trang_0615', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_02_trang_0568', 'chg:2025-07-01:p:38', 'tap_02_trang_0573', 'chg:2025-07-01:p:42', 'chg:2025-07-01:p:37']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về xã Phúc Khê, huyện Thanh Quan hay Thám hoa Quách Đình Bảo. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0424`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.0` · F1=`0.4255`
  - *Gold:* `['tap_03_trang_0620', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0299', 'chg:2025-07-01:p:33', 'chg:2025-07-01:p:51', 'tap_05_trang_0115', 'tap_04_trang_0288']` · *Cited:* `['tap_05_trang_0115', 'tap_04_trang_0288']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp: - Trước sắp xếp năm 2025, huyện Lập Thạch thuộc Sơn Tây [tap_05_trang_0115], [tap_04_trang_0288]. - Sau Nghị quyết 202/2025/QH15, Tỉnh Vĩnh Phúc (pre25) được sắp xếp thành Tỉnh Phú 
- **`qa_0427`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.1591`
  - *Gold:* `['tap_04_trang_0270', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_04_trang_0275', 'tap_04_trang_0104', 'tap_04_trang_0276', 'tap_03_trang_0299', 'tap_04_trang_0280']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến "vùng Lạc Thổ" hay cuộc nổi dậy của thổ tù thiểu số tại trấn Thanh Hóa vào năm 1734. Do đó, tôi không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.4103`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_05_trang_0115', 'tap_02_trang_0368', 'tap_04_trang_0287', 'tap_04_trang_0112', 'chg:2025-07-01:p:33']` · *Cited:* `['tap_05_trang_0115', 'chg:2025-07-01:p:33']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp: - Trước sắp xếp năm 2025: Huyện Yên Lạc thuộc trấn Sơn Tây [tap_05_trang_0115]. Tuy nhiên, các tài liệu cung cấp không có thông tin về việc xã Tiên Sơn thuộc tỉnh nào trước năm 2025
- **`qa_0433`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.0513`
  - *Gold:* `['tap_04_trang_0328', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_14_trang_0243', 'tap_14_trang_0240', 'tap_05_trang_0213', 'chg:2025-07-01:p:68', 'chg:2025-07-01:p:42']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin nào đề cập đến "Căn cứ Truông Mây của nghĩa quân nông dân Đàng Trong thế kỷ XVIII". Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0438`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.5934`
  - *Gold:* `['tap_06_trang_0245', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_06_trang_0244', 'tap_04_trang_0377', 'tap_06_trang_0258', 'tap_06_trang_0236', 'chg:2025-07-01:p:44']` · *Cited:* `['tap_06_trang_0244', 'chg:2025-07-01:p:44']`
  - *Trả lời:* Huyện Tuyên Hóa trước sắp xếp năm 2025 thuộc tỉnh Quảng Bình [tap_06_trang_0244]. Sau Nghị quyết 202/2025/QH15 (hiệu lực từ 01/07/2025), toàn bộ diện tích và dân số của tỉnh Quảng Bình và tỉnh Quảng Trị được sắp xếp thàn
- **`qa_0445`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.2558`
  - *Gold:* `['tap_07_trang_0572', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:25', 'tap_06_trang_0324', 'chg:2025-07-01:p:24', 'chg:2025-07-01:p:19', 'chg:2025-07-01:p:66']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về "Làng Yên Nhiên, phủ Vĩnh Tường, tỉnh Vĩnh Yên" hay "Đội Cấn" trong văn bản và đồ thị suy luận. Do đó, không đủ bằng chứng để trả lời câu hỏi này.
- **`qa_0450`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.5` · F1=`0.5263`
  - *Gold:* `['tap_03_trang_0078', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_03_trang_0078', 'tap_09_trang_0704', 'chg:2025-07-01:p:40', 'tap_03_trang_0088', 'tap_06_trang_0050']` · *Cited:* `['tap_03_trang_0078', 'chg:2025-07-01:p:40']`
  - *Trả lời:* Châu Thái Nguyên (nơi diễn ra các cuộc khởi nghĩa của Chu Sư Nhan, Trần Nguyên Khoáng và Nguyễn Đa Bí) trước năm 2025 thuộc tỉnh Thái Nguyên [tap_03_trang_0078]. Theo đường suy luận đồ thị, Tỉnh Thái Nguyên (pre25) là ti
- **`qa_0451`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.4685`
  - *Gold:* `['tap_04_trang_0350', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_04_trang_0350', 'tap_04_trang_0352', 'tap_04_trang_0351', 'tap_04_trang_0338', 'tap_04_trang_0444']` · *Cited:* `['tap_04_trang_0350', 'tap_04_trang_0352', 'tap_04_trang_0444']`
  - *Trả lời:* Dinh Long Hồ thế kỷ XVIII (nơi diễn ra trận đánh úp quân Tây Sơn tháng 11/1777) tương ứng với tỉnh Vĩnh Long ngày nay [tap_04_trang_0350], [tap_04_trang_0352], [tap_04_trang_0444]. Về việc sáp nhập theo Nghị quyết 202/20
- **`qa_0452`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`1.0` · CiteR=`0.5` · F1=`0.5915`
  - *Gold:* `['tap_04_trang_0359', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_04_trang_0359', 'tap_04_trang_0362', 'tap_04_trang_0361', 'tap_05_trang_0451', 'tap_04_trang_0360']` · *Cited:* `['tap_04_trang_0359']`
  - *Trả lời:* Địa danh Mân Thít trước năm 2025 thuộc tỉnh Vĩnh Long [tap_04_trang_0359]. Theo đường suy luận đồ thị, tỉnh Vĩnh Long (pre25) hợp nhất với tỉnh Trà Vinh (pre25) để trở thành tỉnh Vĩnh Long (post25) sau năm 2025.
- **`qa_0453`** (`multi_hop_temporal_qa`) · EvidR@5=`0.5` · Corr=`0.5` · Faith=`0.5` · CiteR=`0.5` · F1=`0.6067`
  - *Gold:* `['tap_04_trang_0606', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_04_trang_0606', 'tap_05_trang_0616', 'tap_04_trang_0162', 'chg:2025-07-01:p:20', 'chg:2025-07-01:p:86']` · *Cited:* `['tap_04_trang_0606']`
  - *Trả lời:* Phường An Vĩnh ở Cù Lao Ré (nơi lưu giữ tài liệu năm 1776) trước năm 2025 thuộc tỉnh Quảng Ngãi [tap_04_trang_0606]. Theo Nghị quyết 202/2025/QH15 và đường suy luận đồ thị, tỉnh Quảng Ngãi không thực hiện sáp nhập mà giữ
- **`qa_0455`** (`multi_hop_temporal_qa`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3404`
  - *Gold:* `['tap_04_trang_0070', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `['tap_10_trang_0434', 'tap_10_trang_0435', 'tap_14_trang_0291', 'chg:2025-07-01:p:14', 'chg:2025-07-01:p:20']` · *Cited:* `['chg:2025-07-01:p:14', 'chg:2025-07-01:p:20']`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về "Vùng Sơn Dương" hay việc tỉnh nào sáp nhập theo Nghị quyết 202/2025/QH15 để hình thành tỉnh mới (ngoại trừ thông tin tỉnh Sơn La và Lạng Sơn giữ nguyên địa gi
- **`qa_0494`** (`reorganization_2025`) · EvidR@5=`0.0` · Corr=`0.0` · Faith=`1.0` · CiteR=`0.0` · F1=`0.5484`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội về việc sắp xếp đơn vị h']` · *Top-5 Retrieved:* `['chg:2025-07-01:p:42', 'chg:2025-07-01:p:38', 'chg:2025-07-01:p:22', 'chg:2025-07-01:p:11', 'chg:2025-07-01:p:40']` · *Cited:* `[]`
  - *Trả lời:* Dựa trên các bằng chứng được cung cấp, không có thông tin về việc Huế có thuộc diện sắp xếp, sáp nhập đơn vị hành chính cấp tỉnh theo Nghị quyết 202/2025/QH15 hay không.
