# Báo cáo Đánh giá Độc lập: `llm_only`

- **Đợt thực nghiệm (`run_tag`):** `strat35_seed42_gemma4`
- **Thời điểm xuất:** `2026-12-24 14:06:53`
- **Tập dữ liệu:** `test` · `N = 35` (ngẫu nhiên phân tầng `seed=42`)
- **Generator:** `ollama:gemma4:31b` · **Judge:** `ollama:deepseek-v4.1-flash` · `mode=llm_only`

## 2. Chỉ số tầng Sinh câu trả lời (End-to-End QA)

| Token-F1 | Temp.Val | Cite.P | Cite.R | Correctness | Faithfulness | Unsupp.Rate | Độ trễ TB (ms) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **50.5%** | 80.1% | 0.0% | 0.0% | **18.6%** | **0.0%** | 100.0% | 1203 |

## 3. Phân rã chi tiết theo 7 nhóm `category`

| Nhóm `category` | N | Evid.R@5 | MRR | Token-F1 | Cite.R | Correctness | Faithfulness |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `historical_place_fact` | 5 | — | — | 55.4% | 0.0% | **40.0%** | 0.0% |
| `name_evolution` | 5 | — | — | 64.0% | 0.0% | **0.0%** | 0.0% |
| `administrative_evolution` | 5 | — | — | 56.5% | 0.0% | **20.0%** | 0.0% |
| `historical_to_current_mapping` | 5 | — | — | 42.8% | 0.0% | **20.0%** | 0.0% |
| `event_place_reasoning` | 5 | — | — | 57.1% | 0.0% | **20.0%** | 0.0% |
| `multi_hop_temporal_qa` | 5 | — | — | 44.5% | 0.0% | **20.0%** | 0.0% |
| `reorganization_2025` | 5 | — | — | 32.8% | 0.0% | **10.0%** | 0.0% |

## 4. Nhật ký mổ xẻ lỗi (35/35 câu chưa đạt tuyệt đối)

- **`qa_0016`** (`historical_place_fact`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.7742`
  - *Gold:* `['tap_03_trang_0572']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Làng Lam Sơn (quê hương của danh tướng Lê Khôi) thuộc **huyện Thọ Xuân, tỉnh Thanh Hóa**.
- **`qa_0022`** (`historical_place_fact`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.4103`
  - *Gold:* `['tap_04_trang_0093']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Trong tổ chức quân sự – hành chính thế kỷ XVII–XVIII ở Đàng Ngoài, hai xứ Thái Nguyên và Tuyên Quang thuộc lực lượng **quân Lương Sơn**.
- **`qa_0029`** (`historical_place_fact`) · EvidR@5=`—` · Corr=`1.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.8182`
  - *Gold:* `['tap_04_trang_0274']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Dưới thời Lê – Trịnh, **Hiến doanh** là lỵ sở của **trấn Sơn Nam**.
- **`qa_0037`** (`historical_place_fact`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.4`
  - *Gold:* `['tap_05_trang_0135']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Trong hệ thống hành chính nửa đầu thế kỷ XIX thời Nguyễn, **phủ Nam Sách** (thuộc tỉnh Hải Hưng) kiêm quản 3 huyện là: **Nam Sách, Thanh Miện và Kinh Môn**.
- **`qa_0063`** (`historical_place_fact`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3659`
  - *Gold:* `['tap_10_trang_0136']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Trong giai đoạn 1945–1950, **Khu VII** (thuộc Nam Bộ) bao gồm các tỉnh và thành phố sau: 1. **Thành phố Sài Gòn** 2. **Tỉnh Chợ Lớn** 3. **Tỉnh Gia Định** 4. **Tỉnh Bà Rịa** 5. **Tỉnh Biên Hòa** Đây là khu vực trọng điểm
- **`qa_0091`** (`name_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.549`
  - *Gold:* `['tap_02_trang_0174']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Năm 1068, vua Lý Thánh Tông đã đổi hương Thổ Lỗi thành **hương Quê Ngoại**. Về sau, đơn vị này được đổi cấp thành **phủ**.
- **`qa_0099`** (`name_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.4889`
  - *Gold:* `['tap_02_trang_0567']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Huyện Hoành Sơn thời Trần (quê của Trương Xán) về sau được đổi thành **châu Hoành Sơn**, nay thuộc địa phận **huyện Hoằng Hóa, tỉnh Thanh Hóa**.
- **`qa_0107`** (`name_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.7027`
  - *Gold:* `['tap_03_trang_0525']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Đoạn sông Hát chảy qua xã Cù Sơn (huyện Thạch Hà, tỉnh Hà Tĩnh) còn được gọi là **sông Ngàn Sâu**.
- **`qa_0112`** (`name_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.6786`
  - *Gold:* `['tap_04_trang_0113']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Năm 1744, khi chúa Nguyễn Phúc Khoát xưng vương, tên gọi trị sở (phủ) và nơi ở của chúa đã được đổi thành **Phú Xuân**.
- **`qa_0131`** (`name_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.7826`
  - *Gold:* `['tap_06_trang_0301']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Huyện Tuy Viễn ngày nay là **huyện Hoài Nhơn**, tỉnh Bình Định.
- **`qa_0169`** (`administrative_evolution`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.7667`
  - *Gold:* `['tap_05_trang_0345']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Vào cuối thế kỷ XIX, theo tinh thần Hiệp ước Thiên Tân, vùng Tụ Long đã bị sáp nhập vào **tỉnh Vân Nam** (Trung Quốc).
- **`qa_0171`** (`administrative_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.7692`
  - *Gold:* `['tap_10_trang_0232']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Theo Nghị định ngày 29/5/1947, hai tỉnh được sáp nhập vào Khu XI (trước đó là Khu II) là tỉnh **Thái Nguyên** và tỉnh **Bắc Kạn**.
- **`qa_0177`** (`administrative_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.7241`
  - *Gold:* `['tap_10_trang_0434']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Ngày 16/12/1948, khu Hồng Gai được tách ra khỏi tỉnh **Quảng Yên** để thành lập đơn vị hành chính mới mang tên **Khu Hồng Gai** và trực thuộc **Liên khu 3**.
- **`qa_0213`** (`administrative_evolution`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3188`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Thông tin bạn cung cấp về **"Nghị quyết số 202/2025/QH15 ngày 12/6/2025"** là **không chính xác** (hoặc là giả định). **Lý do:** 1. **Về thời gian:** Hiện tại chưa đến tháng 6 năm 2025, nên không thể có Nghị quyết ban hà
- **`qa_0219`** (`administrative_evolution`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.2485`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Theo Nghị quyết số 1264/NQ-UBTVQH15 (được thông qua và có hiệu lực từ ngày 01/01/2025), thành phố Thuận An và thành phố Dĩ An của tỉnh Bình Dương sẽ được sáp nhập để thành lập **thành phố mới trực thuộc thành phố Hồ Chí 
- **`qa_0230`** (`historical_to_current_mapping`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3784`
  - *Gold:* `['tap_01_trang_0293']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Thành Ô Diên (kinh đô của Lý Phật Tử thế kỷ VI) nay thuộc địa phận **xã Ô Diên, huyện Thường Tín, thành phố Hà Nội**.
- **`qa_0273`** (`historical_to_current_mapping`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.507`
  - *Gold:* `['tap_03_trang_0580']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Địa điểm nhà ông ngoại vua Lê Thánh Tông (ông là cụ Nguyễn Trãi) ở mạn tây nam Quốc Tử Giám, nơi vua Lê Thánh Tông chào đời năm 1442, nay thuộc khu vực **phố Văn Miếu và một phần phố Quốc Tử Giám**, quận Đống Đa, Hà Nội.
- **`qa_0276`** (`historical_to_current_mapping`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.375`
  - *Gold:* `['tap_03_trang_0605']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Làng Nhị Khê ngày nay thuộc **xã Nhị Khê, huyện Thuận Thành, tỉnh Bắc Ninh**.
- **`qa_0278`** (`historical_to_current_mapping`) · EvidR@5=`—` · Corr=`1.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.5`
  - *Gold:* `['tap_04_trang_0055']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Đoàn Thành (hay còn gọi là Đoàn Thành trấn) nay thuộc địa phận **thành phố Lạng Sơn, tỉnh Lạng Sơn**.
- **`qa_0284`** (`historical_to_current_mapping`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.381`
  - *Gold:* `['tap_04_trang_0333']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Vùng núi Tây Sơn Thượng đạo ngày nay thuộc địa bàn các huyện **An Lão, Vĩnh Thạnh và một phần huyện Tây Sơn** của tỉnh **Bình Định**.
- **`qa_0311`** (`event_place_reasoning`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.386`
  - *Gold:* `['tap_04_trang_0249']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Năm 1682, Công ty Đông Ấn Pháp đã xin phép Chúa Nguyễn và chính quyền địa phương để **thiết lập một thương điếm (trạm giao thương)** tại Phố Hiến nhằm đẩy mạnh hoạt động buôn bán và giao thương với Việt Nam.
- **`qa_0326`** (`event_place_reasoning`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.6818`
  - *Gold:* `['tap_06_trang_0217']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Ngày 15 tháng 3 năm 1884, nghĩa binh đã đốt cháy tàu chiến của Pháp khi tàu đi qua **sông Nhật Lệ** (Quảng Bình).
- **`qa_0328`** (`event_place_reasoning`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.375`
  - *Gold:* `['tap_06_trang_0223']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Ngày 4 tháng 4 năm 1885, sau khi bị quân Cờ đen và quân đội nhà Nguyễn tấn công trong cuộc phản công tại kinh thành Huế, quân Pháp đã phải thua chạy về **Thuận An**.
- **`qa_0344`** (`event_place_reasoning`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.8718`
  - *Gold:* `['tap_09_trang_0236']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Cuộc nổi dậy tại làng Sơn Lộc tháng 2 năm 1931 diễn ra ở **huyện Thạch Hà, tỉnh Hà Tĩnh**.
- **`qa_0360`** (`event_place_reasoning`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.5405`
  - *Gold:* `['tap_11_trang_0418']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Hội nghị quốc tế Giơnevơ năm 1954 chính thức khai mạc vào ngày **8 tháng 5 năm 1954** tại thành phố **Giơnevơ (Geneva), Thụy Sĩ**.
- **`qa_0411`** (`multi_hop_temporal_qa`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3049`
  - *Gold:* `['tap_03_trang_0313', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Câu trả lời ngắn gọn và chính xác như sau: 1. **Trước năm 2025:** Làng Kính Chủ (thuộc huyện Giáp Sơn, phủ Kinh Môn) thuộc tỉnh **Hải Hưng** (giai đoạn 1962–1996), sau đó thuộc tỉnh **Hải Dương** (từ năm 1997). 2. **Sau 
- **`qa_0419`** (`multi_hop_temporal_qa`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.475`
  - *Gold:* `['tap_03_trang_0577', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Câu trả lời ngắn gọn và chính xác như sau: * **Trước năm 2025:** Làng Mộ Trạch thuộc huyện Yên Mô, **tỉnh Ninh Bình**. * **Sau Nghị quyết 202/2025/QH15:** Làng Mộ Trạch trực thuộc **thành phố trực thuộc trung ương (Thành
- **`qa_0431`** (`multi_hop_temporal_qa`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.4737`
  - *Gold:* `['tap_04_trang_0286', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Câu trả lời ngắn gọn và chính xác như sau: * **Trước sắp xếp năm 2025:** Xã Tiên Sơn, huyện Yên Lạc thuộc tỉnh **Vĩnh Phúc**. * **Sau Nghị quyết 1253/NQ-UBTVQH15** (có hiệu lực từ 01/01/2025 - *Lưu ý: Bạn ghi nhầm số hiệ
- **`qa_0436`** (`multi_hop_temporal_qa`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.507`
  - *Gold:* `['tap_04_trang_0559', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Câu trả lời ngắn gọn và chính xác như sau: * **Trước sắp xếp năm 2025:** Làng Diên Hà thuộc tỉnh **Thanh Hóa**. * **Sau Nghị quyết 202/2025/QH15:** Làng Diên Hà nằm trên địa bàn tỉnh **Nghệ An**.
- **`qa_0454`** (`multi_hop_temporal_qa`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.4667`
  - *Gold:* `['tap_08_trang_0491', 'Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhp']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Địa điểm xảy ra vụ án nhà số 7 đường Barbier ngày 8/12/1928 thuộc thành phố **Hải Phòng**. Theo Nghị quyết 202/2025/QH15, thành phố Hải Phòng hợp nhất với **tỉnh Quảng Ninh** và **tỉnh Hải Dương**.
- **`qa_0467`** (`reorganization_2025`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.422`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội về việc sắp xếp đơn vị h']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Thông tin bạn cung cấp về **"Nghị quyết 202/2025/QH15"** là **không chính xác**. Hiện nay, không có nghị quyết nào của Quốc hội khóa XV quy định về việc hợp nhất các đơn vị cấp tỉnh để hình thành "thành phố Hải Phòng mới
- **`qa_0469`** (`reorganization_2025`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3378`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội về việc sắp xếp đơn vị h']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Thông tin bạn cung cấp về **"Nghị quyết 202/2025/QH15"** là **không chính xác**. Hiện nay, không có văn bản pháp luật nào mang số hiệu này và **không có việc hợp nhất các đơn vị cấp tỉnh để hình thành tỉnh Quảng Trị mới*
- **`qa_0474`** (`reorganization_2025`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.2147`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội về việc sắp xếp đơn vị h']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Thông tin bạn cung cấp về **"Nghị quyết 202/2025/QH15"** và việc sáp nhập các tỉnh/thành phố để thành lập **"tỉnh Lâm Đồng mới"** là **không chính xác**. Hiện nay: 1. **Không có Nghị quyết 202/2025/QH15** của Quốc hội qu
- **`qa_0475`** (`reorganization_2025`) · EvidR@5=`—` · Corr=`0.0` · Faith=`0.0` · CiteR=`0.0` · F1=`0.3846`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội về việc sắp xếp đơn vị h']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Thông tin bạn cung cấp về **"Nghị quyết 202/2025/QH15 năm 2025"** là **không chính xác**. Hiện nay, không có nghị quyết nào của Quốc hội khóa XV quy định về việc hợp nhất các đơn vị cấp tỉnh để hình thành "tỉnh Đắk Lắk m
- **`qa_0490`** (`reorganization_2025`) · EvidR@5=`—` · Corr=`0.5` · Faith=`0.0` · CiteR=`0.0` · F1=`0.2803`
  - *Gold:* `['Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội về việc sắp xếp đơn vị h']` · *Top-5 Retrieved:* `[]` · *Cited:* `[]`
  - *Trả lời:* Hiện tại, **không có Nghị quyết số 202/2025/QH15** (vì năm 2025 chưa đến thời điểm ban hành các nghị quyết với số hiệu này và Quốc hội khóa XV chưa có văn bản nào như vậy). Tuy nhiên, căn cứ theo các chủ trương hiện nay 
