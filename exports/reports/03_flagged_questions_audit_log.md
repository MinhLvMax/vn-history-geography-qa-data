# 03. Nhật ký chi tiết các câu hỏi bị LLM gắn cờ (Vòng 1 — Pre-Adjudication)

- **Thời điểm chụp:** `2026-12-22 20:03:55`
- **Mức 1 (3/3 LLM cùng gắn cờ):** **4** câu
- **Mức 2 (2/3 LLM gắn cờ):** **27** câu
- **Mức 3 (1/3 LLM gắn cờ):** **74** câu
- **Tổng cộng cần kiểm duyệt thủ công:** **105** câu

## Mức 1 — Cả 3/3 LLM đều gắn cờ (Ưu tiên cao nhất)

### `qa_0147` · `administrative_evolution` · Mốc thời gian: `1466 → 1471`
- **Câu hỏi:** Về cơ cấu tổ chức chính quyền địa phương, vua Lê Thánh Tông đã thay thế mô hình 5 đạo thời Lê Thái Tổ bằng hệ thống đơn vị hành chính nào?
- **Đáp án chuẩn:** Lê Thánh Tông xóa bỏ việc chia đất nước thành 5 đạo của triều Lê Thái Tổ, đổi thành 12 đạo (sau gọi là 12 Thừa tuyên), rồi đến năm 1471 đặt thêm Thừa tuyên Quảng Nam.
- **Bằng chứng #1 (`tap_03_trang_0581`):** Vệcơ câu tô chức chính quyên, Lê Ihánh lông xóa bỏviệc
chia đất nước thành 5 đạo triêu Lê Thái Tổ, đôi thành 12 đạo, sau
gọi là 12 Thừa tuyên (năm 1471 đặt thêm Thừa tuyên Quảng Nam).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và được bằng chứng hỗ trợ trực tiếp. Tuy nhiên cần lưu ý temporal_scope ghi from_year 1466 nhưng đoạn bằng chứng đi kèm chỉ nêu năm 1471, nên cần bổ sung bằng chứng về mốc 1466 hoặc điều chỉnh lại mốc thời gian. |
| `groq:openai/gpt-oss-120b` | `needs_revision` | 2/2/1 | Bằng chứng không chỉ rõ năm 1466 cho việc đổi 5 đạo thành 12 đạo, nên độ chính xác thời gian chỉ một phần. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Nội dung đáp án được bằng chứng hỗ trợ, nhưng mốc from_year 1466 chưa xuất hiện trực tiếp trong trích dẫn, chỉ có năm 1471. |

### `qa_0341` · `event_place_reasoning` · Mốc thời gian: `1930 → 1930`
- **Câu hỏi:** Cuộc khởi nghĩa Yên Bái do Việt Nam Quốc dân Đảng tiến hành nổ ra vào thời điểm nào và ở địa phương nào?
- **Đáp án chuẩn:** Khởi nghĩa Yên Bái nổ ra vào tháng 2 năm 1930 tại Yên Bái.
- **Bằng chứng #1 (`tap_08_trang_0609`):** 2. Khởi nghĩa Yên Bái (tháng 2 năm 1930)

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/2 | Bằng chứng chỉ là tiêu đề mục nên xác nhận được mốc tháng 2 năm 1930, chưa nêu trực tiếp địa điểm "tại Yên Bái" (cũng như vai trò Việt Nam Quốc dân Đảng); cần bổ sung đoạn trích nội dung. |
| `groq:openai/gpt-oss-120b` | `needs_revision` | 1/1/2 | Câu trả lời đúng về thời gian nhưng địa điểm Yên Bái không được chứng cứ trực tiếp. |
| `ollama:beam:cloud` | `needs_revision` | 2/1/2 | Đáp án và mốc tháng 2 năm 1930 đúng, nhưng bằng chứng chưa nêu rõ 'tại Yên Bái' ngoài tên sự kiện. |

### `qa_0360` · `event_place_reasoning` · Mốc thời gian: `1954-04-26`
- **Câu hỏi:** Hội nghị quốc tế Giơnevơ năm 1954 chính thức khai mạc vào ngày nào và tại thành phố nào?
- **Đáp án chuẩn:** Hội nghị Giơnevơ khai mạc vào ngày 26-4-1954 tại Giơnevơ.
- **Bằng chứng #1 (`tap_11_trang_0418`):** Ngày 26-4-1954 khai mạc Hội nghị Giơnevơ.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/2 | Bằng chứng xác nhận ngày khai mạc 26-4-1954 nhưng chưa nêu trực tiếp địa điểm "tại thành phố Giơnevơ" (chỉ suy từ tên hội nghị); cần bổ sung quote chứa thông tin địa điểm. |
| `groq:openai/gpt-oss-120b` | `needs_revision` | 1/1/2 | Ngày khai mạc đúng nhưng địa điểm "Giơnevơ" không có trong bằng chứng. |
| `ollama:beam:cloud` | `needs_revision` | 2/1/2 | Đáp án và mốc ngày đúng, nhưng bằng chứng chỉ nêu ngày khai mạc và tên hội nghị, chưa nêu rõ địa điểm 'tại Giơnevơ'. |

### `qa_0440` · `multi_hop_temporal_qa` · Mốc thời gian: `1885 → 2025`
- **Câu hỏi:** Phủ thành Ninh Thuận (nơi Bùi Giảng và Bùi Đáng bàn giao cho Dinh Điền sứ Trà Quý Bình trong phong trào Cần Vương) gắn với tỉnh cũ nào trước năm 2025, và sau Nghị quyết 202/2025/QH15 địa bàn này sáp nhập vào tỉnh nào?
- **Đáp án chuẩn:** Phủ thành Ninh Thuận thuộc tỉnh Ninh Thuận trước năm 2025. Theo Nghị quyết 202/2025/QH15, tỉnh Ninh Thuận hợp nhất với tỉnh Khánh Hòa thành tỉnh Khánh Hòa mới.
- **Bằng chứng #1 (`tap_06_trang_0309`):** Sau đó, Bùi Giảng và Bùi Đáng giao 
lại phù thành Ninh Thuận cho Dinh Điền sứ Trà Quý Bình, rồi rút 
quân về Khánh Hòa, phối hợp với Lê Thành Bính (mới được Lê 
Thành Phương phái vào) tấn công các vùng thuộc phủ Ninh Hòa, 
Tân Định (nay là Vạn Ninh), đập tan những lực lượng chống đối ở 
đây.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Khánh Hòa`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Ninh Thuận và tỉnh Khánh Hòa thành tỉnh mới có tên gọi là Khánh Hòa.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/2 | Đáp án đúng về sáp nhập Ninh Thuận – Khánh Hòa, nhưng bằng chứng 1 chỉ nêu 'phù thành Ninh Thuận' chứ không ghi rõ đối chiếu hành chính thuộc tỉnh Ninh Thuận trước năm 2025 hay bối cảnh phong trào Cần Vương. Cần bổ sung trích dẫn xác định rõ vị trí hiện đại. |
| `groq:openai/gpt-oss-120b` | `needs_revision` | 1/1/2 | Bằng chứng chưa khẳng định rõ tỉnh Ninh Thuận trước 2025. |
| `ollama:beam:cloud` | `needs_revision` | 2/1/2 | Đáp án hợp lý, nhưng bằng chứng chỉ nhắc phủ thành Ninh Thuận mà không trực tiếp nêu tỉnh Ninh Thuận trước năm 2025. |

## Mức 2 — 2/3 LLM gắn cờ (Ưu tiên trung bình – cao)

### `qa_0051` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong giai đoạn 1919–1930, địa bàn Yên Viên — nơi đặt Nhà máy gạch Hưng Ký — thuộc tỉnh nào?
- **Đáp án chuẩn:** Yên Viên (nơi đặt Nhà máy gạch Hưng Ký) thuộc tỉnh Bắc Ninh.
- **Bằng chứng #1 (`tap_08_trang_0541`):** - Ngày 29-9: bãi công của công nhân Nhà máy gạch Hưng Ký ở 
Yên Viên (Bắc Ninh).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án chính xác theo trích dẫn về Yên Viên (Bắc Ninh). Tuy nhiên câu hỏi nêu rõ giai đoạn 1919–1930 nhưng temporal_scope đang để null và trích dẫn chỉ ghi "Ngày 29-9" không có năm, cần bổ sung mốc thời gian. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời chính xác, bằng chứng cho biết Yên Viên (Bắc Ninh) có Nhà máy gạch Hưng Ký. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Nội dung đáp án được trích dẫn hỗ trợ, nhưng temporal_scope đang null dù câu hỏi gắn giai đoạn 1919–1930. |

### `qa_0053` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong giai đoạn 1930–1945, ba làng La Mạc, Hạnh Lâm và Đức Nhuận thuộc huyện nào?
- **Đáp án chuẩn:** Các làng La Mạc, Hạnh Lâm và Đức Nhuận thuộc huyện Thanh Chương.
- **Bằng chứng #1 (`tap_09_trang_0227`):** các làng La Mạc, Hạnh Lâm, Đức Nhuận (Thanh Chương)

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và khớp bằng chứng; tuy nhiên câu hỏi nêu rõ giai đoạn 1930–1945 nhưng temporal_scope đang để null, nên bổ sung from_year=1930, to_year=1945. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án chính xác, bằng chứng đầy đủ. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp; cần bổ sung mốc thời gian 1930–1945 vào temporal_scope. |

### `qa_0055` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong cao trào Xô viết Nghệ Tĩnh (1930–1931), bốn huyện tiêu biểu nào của tỉnh Nghệ An đã thành lập được chính quyền Xô viết?
- **Đáp án chuẩn:** Bốn huyện tiêu biểu của Nghệ An đã lập ra Xô viết là Nam Đàn, Anh Sơn, Nghi Lộc và Hưng Nguyên (cùng một số huyện khác của Nghệ An).
- **Bằng chứng #1 (`tap_09_trang_0239`):** Sau đó, ở các huyện Nam Đàn, Anh 
Sơn, Nghi Lộc, Hưng Nguyên và một số huyện khác của Nghệ An 
đều đã lập ra Xô viết.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Nội dung đáp án đúng và bám sát trích dẫn (đủ bốn huyện và lưu ý còn một số huyện khác). Tuy nhiên câu hỏi gắn mốc năm cụ thể (1930–1931) nhưng temporal_scope lại để null, cần bổ sung 1930–1931. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời đầy đủ, bằng chứng liệt kê 4 huyện và đề cập tới các huyện khác. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Nội dung đáp án được trích dẫn hỗ trợ, nhưng temporal_scope đang null dù câu hỏi gắn mốc 1930–1931. |

### `qa_0056` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Địa danh cồn Ba Thoi (với diện tích 4.347,67 ha vào thời kỳ 1930–1945) thuộc huyện và tỉnh nào?
- **Đáp án chuẩn:** Cồn Ba Thoi thuộc huyện Kim Sơn, tỉnh Ninh Bình.
- **Bằng chứng #1 (`tap_09_trang_0377`):** tổng cộng 4.347,67ha thuộc cồn Ba Thoi, Kim Sơn, Ninh Bình

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án khớp bằng chứng về Kim Sơn, Ninh Bình; tuy nhiên câu hỏi ghi rõ thời kỳ 1930–1945 nhưng temporal_scope chưa được điền. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng, bằng chứng đầy đủ, thời gian không mâu thuẫn. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án khớp bằng chứng; câu hỏi có giai đoạn 1930–1945 nhưng temporal_scope null. |

### `qa_0057` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong thời kỳ vận động Cách mạng tháng Tám (1930–1945), địa bàn Đình Cả và Tràng Xá thuộc tỉnh nào?
- **Đáp án chuẩn:** Đình Cả và Tràng Xá thuộc tỉnh Thái Nguyên.
- **Bằng chứng #1 (`tap_09_trang_0610`):** những đạo quân Đình Cả, Tràng Xá (Thái Nguyên)

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án khớp trực tiếp bằng chứng về tỉnh Thái Nguyên; tuy nhiên câu hỏi nêu rõ mốc 1930–1945 nhưng temporal_scope để null nên cần bổ sung. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời đúng, bằng chứng hỗ trợ đầy đủ. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án khớp bằng chứng; câu hỏi có giai đoạn 1930–1945 nhưng temporal_scope null. |

### `qa_0058` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong cao trào kháng Nhật cứu nước năm 1945, ba địa bàn Tràng Định, Điềm He và Thoát Lãng được quân từ Cao Bằng tiến xuống giải phóng thuộc tỉnh nào?
- **Đáp án chuẩn:** Tràng Định, Điềm He và Thoát Lãng thuộc tỉnh Lạng Sơn.
- **Bằng chứng #1 (`tap_09_trang_0673`):** quân từ Cao Bằng tiến xuống giải phóng Tràng Định, Điềm He, 
Thoát Lãng (Lạng Sơn).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và được quote xác nhận thuộc Lạng Sơn; tuy nhiên câu hỏi gắn mốc cụ thể năm 1945 nhưng temporal_scope đang để null và quote chưa nêu ngữ cảnh "cao trào kháng Nhật cứu nước năm 1945". |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng với bằng chứng, bằng chứng đủ và thời gian 1945 được bao phủ. |
| `ollama:beam:cloud` | `needs_revision` | 1/1/1 | Bằng chứng mới trực tiếp hỗ trợ Thoát Lãng (Lạng Sơn); cần làm rõ Tràng Định, Điềm He và bổ sung mốc năm 1945. |

### `qa_0060` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong giai đoạn chuẩn bị Cách mạng tháng Tám năm 1945, hai chiến khu Trưng Trắc và Phan Đình Phùng thuộc kỳ nào của Việt Nam?
- **Đáp án chuẩn:** Chiến khu Trưng Trắc và chiến khu Phan Đình Phùng thuộc Trung Kỳ.
- **Bằng chứng #1 (`tap_09_trang_0675`):** Trung Kỳ là các chiến khu Trưng Trắc và Phan Đình Phùng

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án khớp trực tiếp bằng chứng về Trung Kỳ; tuy nhiên câu hỏi gắn năm 1945 rõ ràng nhưng temporal_scope đang để null. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng, bằng chứng đầy đủ, thời gian phù hợp. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án khớp bằng chứng; câu hỏi gắn năm 1945 nhưng temporal_scope null, cần cập nhật mốc thời gian. |

### `qa_0067` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong kháng chiến chống Pháp giai đoạn 1951–1954, địa bàn căn cứ Hà Nam gồm những huyện nào?
- **Đáp án chuẩn:** Căn cứ Hà Nam bao gồm ba huyện là Lý Nhân, Bình Lục và Thanh Liêm.
- **Bằng chứng #1 (`tap_11_trang_0253`):** căn cứ Hà Nam (huyện Lý Nhân, Bình Lục, Thanh Liêm)

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và đủ ba huyện theo bằng chứng, nhưng câu hỏi nêu rõ giai đoạn 1951–1954 mà temporal_scope để null nên cần bổ sung from_year/to_year. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng, bằng chứng đầy đủ, thời gian phù hợp. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp; nhưng câu hỏi gắn giai đoạn 1951–1954 mà temporal_scope đang null, cần bổ sung mốc thời gian. |

### `qa_0070` · `historical_place_fact` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trường phổ thông cấp II Bắc Lý (lá cờ đầu của ngành giáo dục miền Bắc giai đoạn 1954–1965) nằm ở huyện và tỉnh nào?
- **Đáp án chuẩn:** Trường phổ thông cấp II Bắc Lý nằm ở huyện Lý Nhân, tỉnh Hà Nam.
- **Bằng chứng #1 (`tap_12_trang_0383`):** trường phổ thông cấp II Bắc Lý (Lý Nhân, Hà Nam).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và khớp bằng chứng; cần bổ sung temporal_scope (from_year=1954, to_year=1965) khớp mốc thời gian trong câu hỏi và có thể mở rộng quote để bao phủ nhận định "lá cờ đầu của ngành giáo dục miền Bắc". |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án khớp với trích dẫn, bằng chứng đầy đủ và phù hợp với giai đoạn 1954‑1965. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp; cần bổ sung mốc thời gian 1954–1965 vào temporal_scope. |

### `qa_0072` · `name_evolution` · Mốc thời gian: `601 → 900`
- **Câu hỏi:** Theo thư tịch Trung Quốc, tên nước Lâm Ấp đã lần lượt trải qua những lần đổi tên nào từ khoảng thế kỷ VII đến mấy thế kỷ sau?
- **Đáp án chuẩn:** Khoảng thế kỷ VII, tên nước Lâm Ấp được đổi thành Hoàn Vương, và mấy thế kỷ sau mới đổi thành Chiêm Thành (Champa).
- **Bằng chứng #1 (`tap_01_trang_0274`):** Theo thư tịch Trung Quốc, khoảng 
thế kỷ VII, tên nước Lâm Ấp đổi thành Hoàn Vương và mấy thế kỳ 
sau mới đổi là "Chiêm Thành" (Champa).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Nội dung đáp án khớp bằng chứng, nhưng mốc thời gian to_year=900 chưa chắc chắn vì tư liệu chỉ ghi mơ hồ "mấy thế kỷ sau" không nêu năm cụ thể; diễn đạt câu hỏi cũng nên sửa cho tự nhiên hơn. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng, bằng chứng hỗ trợ đầy đủ, thời gian hợp lý. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Nội dung đổi tên được chứng minh, nhưng mốc thời gian chỉ nêu khoảng thế kỷ VII và mấy thế kỷ sau, chưa khớp chính xác với khoảng 601–900. |

### `qa_0108` · `name_evolution` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Quê hương Lam Sơn của Lê Lợi (nay là xã Xuân Lam, huyện Thọ Xuân, tỉnh Thanh Hóa) có tên Nôm xưa là gì?
- **Đáp án chuẩn:** Lam Sơn có tên Nôm xưa là Kẻ Cham (nay là xã Xuân Lam, huyện Thọ Xuân, tỉnh Thanh Hóa).
- **Bằng chứng #1 (`tap_03_trang_0551`):** Lê Lợi sinh ngày 10-9-1385 trong một gia đình hào trưởng quê
ởKẻCham, tức Lam Sơn, nay là xã Xuân Lam, huyện ThọXuân,
tỉnh Thanh Hóa.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/2 | Cả câu hỏi và đáp án đều ghi Kẻ Cham là "tên Nôm xưa", nhưng bằng chứng chỉ nêu "quê ở Kẻ Cham, tức Lam Sơn" chứ không chú thích là tên Nôm; nên bỏ cụm "tên Nôm xưa" hoặc bổ sung bằng chứng. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Tên Nôm xưa được xác nhận chính xác, bằng chứng hỗ trợ đầy đủ. |
| `ollama:beam:cloud` | `needs_revision` | 1/1/2 | Bằng chứng xác nhận Kẻ Cham tức Lam Sơn nhưng chưa nêu rõ đây là tên Nôm. |

### `qa_0154` · `administrative_evolution` · Mốc thời gian: `1471 → 1490`
- **Câu hỏi:** Thừa tuyên Quảng Nam sau khi mới thành lập từ năm 1471 có quy mô gồm bao nhiêu phủ, huyện, tổng và xã?
- **Đáp án chuẩn:** Thừa tuyên Quảng Nam mới thành lập từ năm 1471 đã có quy mô gồm 3 phủ, 9 huyện, 68 tổng và 485 xã.
- **Bằng chứng #1 (`tap_04_trang_0033`):** Riêng thừa tuyên Quảng Nam mới thành lập từ năm 1471 cũng đã 
có tới 3 phủ, 9 huyện, 68 tổng, 485 xã*.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Nội dung đáp án (3 phủ, 9 huyện, 68 tổng, 485 xã) khớp trực tiếp với bằng chứng. Tuy nhiên, mốc kết thúc `to_year: 1490` trong `temporal_scope` không được đề cập trong đoạn trích bằng chứng nên cần kiểm tra hoặc điều chỉnh lại phạm vi năm. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Quy mô của thừa tuyên Quảng Nam được trích dẫn đầy đủ. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Số liệu phủ/huyện/tổng/xã được hỗ trợ, nhưng mốc kết thúc 1490 chưa xuất hiện trong trích dẫn; chỉ có 'mới thành lập từ năm 1471'. |

### `qa_0168` · `administrative_evolution` · Mốc thời gian: `1883-08-25`
- **Câu hỏi:** Theo Hiệp ước Harmand ngày 25/8/1883, những tỉnh nào của Trung Kỳ đã bị thực dân Pháp sáp nhập vào lãnh thổ Bắc Kỳ và Nam Kỳ (trước khi giao trả lại về hình thức cho triều đình Huế)?
- **Đáp án chuẩn:** Theo Hiệp ước Harmand (25/8/1883), thực dân Pháp sáp nhập ba tỉnh Thanh Hóa, Nghệ An, Hà Tĩnh ở phía Bắc vào Bắc Kỳ và tỉnh Bình Thuận ở phía Nam vào Nam Kỳ (sau đó mới giao trả lại về hình thức cho triều đình Huế).
- **Bằng chứng #1 (`tap_06_trang_0219`):** về hình thức thì thực dân 
Pháp giao trả lại cho triều đình Huế ba tỉnh Thanh Hoá, Nghệ An, 
Hà Tĩnh ờ phía Bắc và tỉnh Bình Thuận ở phía Nam - những phần 
đất mà Hiệp ước Harmand (25-8-1883) đã sáp nhập vào phần lãnh 
thổ Nam Kỳ và Bắc Kỳ.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/1 | Đáp án đúng về các tỉnh và nội dung lịch sử, nhưng bằng chứng không nêu rõ cụm "Trung Kỳ" hay tách bạch trực tiếp từng nhóm tỉnh sáp nhập vào Bắc Kỳ/Nam Kỳ, đồng thời mốc `to_year: 1884` không xuất hiện trong trích dẫn (chỉ có 25-8-1883). Cần bổ sung đoạn trích đầy đủ hơn để chứng minh cả phần giao trả năm 1884. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án phản ánh chính xác các tỉnh được sáp nhập theo Hiệp ước Harmand, bằng chứng đầy đủ. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Nội dung khớp bằng chứng, nhưng to_year 1884 không được bằng chứng nêu trực tiếp. |

### `qa_0231` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Chùa Pháp Vân ở Giao Châu, nơi thiền sư đến trụ trì vào năm Kiến Sơ thứ hai (580), nay thuộc địa phương nào?
- **Đáp án chuẩn:** Chùa Pháp Vân nay thuộc Thuận Thành, tỉnh Bắc Ninh.
- **Bằng chứng #1 (`tap_01_trang_0335`):** Sáu năm sau, vào niên hiệu Kiến Sơ thứ hai (580), sư đến 
Giao Châu, ngụ tại chùa Pháp Vân (nay là Thuận Thành, Bắc 
Ninh).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 1/2/2 | Địa danh và mốc năm 580 khớp bằng chứng, nhưng câu hỏi diễn đạt chưa thật rõ ("thiền sư" không nêu tên cụ thể) và tư liệu chỉ ghi "ngụ tại" chứ không khẳng định "trụ trì"; nên chỉnh lại diễn đạt câu hỏi. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án chính xác, bằng chứng hỗ trợ đầy đủ, không có lỗi thời gian. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp; nhưng temporal_scope đang null dù câu hỏi nêu năm 580, cần bổ sung mốc thời gian. |

### `qa_0237` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Phủ thành Tống Bình (tức thành Đại La) do Cao Biền xây đắp lại làm trị sở vào cuối thế kỷ IX nay là thành phố nào?
- **Đáp án chuẩn:** Phủ thành Tống Bình (thành Đại La) nay là Hà Nội.
- **Bằng chứng #1 (`tap_02_trang_0022`):** Công việc trước tiên là Cao Biền lo xây đắp lại2 phủ thành Tổng 
Bình (tức thành Đại La - nay là Hà Nội) để làm trị sở vững chác 
cho chính quyền đô hộ mới, sau một thời gian bị quân Nam Chiếu 
chiếm đóng.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đối chiếu đúng và được bằng chứng hỗ trợ trực tiếp (lưu ý lỗi OCR 'Tổng Bình'). Tuy nhiên, mốc 'cuối thế kỷ IX' trong câu hỏi không xuất hiện trực tiếp trong đoạn trích bằng chứng và temporal_scope để trống. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng hoàn toàn và bằng chứng xác nhận Hà Nội là địa danh hiện tại. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Ánh xạ địa danh được bằng chứng hỗ trợ, nhưng mốc 'cuối thế kỷ IX' không xuất hiện trong trích dẫn. |

### `qa_0242` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Địa danh Thần Đầu (sau có tên là Thần Phù) thời Đinh - Tiền Lê nay thuộc địa phận những địa phương nào?
- **Đáp án chuẩn:** Thần Đầu (Thần Phù) nay thuộc địa phận huyện Nga Sơn, tỉnh Thanh Hóa và huyện Yên Mô, tỉnh Ninh Bình.
- **Bằng chứng #1 (`tap_02_trang_0077`):** Thần Đầu sau có tên là Thần Phù, nay thuộc địa phận huyện Nga Sơn, tinh 
Thanh Hoá và Yên Mô, tinh Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và được bằng chứng hỗ trợ trực tiếp (bổ sung hợp lý từ 'huyện' trước Yên Mô). Tuy nhiên, ngữ cảnh 'thời Đinh - Tiền Lê' không xuất hiện trực tiếp trong đoạn trích nên cần bổ sung bằng chứng/ngữ cảnh thời kỳ rõ hơn. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đầy đủ, bằng chứng xác nhận Thần Đầu (Thần Phù) thuộc Nga Sơn (Thanh Hóa) và Yên Mô (Ninh Bình); thời gian không ảnh hưởng. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Ánh xạ được hỗ trợ, nhưng ngữ cảnh 'thời Đinh - Tiền Lê' không xuất hiện trong trích dẫn. |

### `qa_0261` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Trong cuộc tiến công của quân Minh năm 1426 từ thành Đông Quan, bến Cổ Sở (nơi Vương Thông đóng quân) và cầu Yên Quyết (nơi cánh quân Phương Chính, Lý An tiến ra) nay thuộc những khu vực nào của Hà Nội?
- **Đáp án chuẩn:** Bến Cổ Sở (bến Giá) nay thuộc huyện Hoài Đức, Hà Nội; còn cầu Yên Quyết nay thuộc phường Trung Hòa, quận Cầu Giấy, Hà Nội.
- **Bằng chứng #1 (`tap_03_trang_0124`):** - Cánh quân thứnhât do Vương Thông chỉhuy từthành Đông
Quan tiến qua cầu Tây Dương (Câu Giấy), đến đóng quân ởbến Cô
Sở(bến Giá, nay thuộc huyện Hoài Đức, Hà Nội), nhăm án ngữ
con đường bộtừphía tây vê Đông Quan;
- Cánh quân thứhai do Phương Chính, Lý An chỉhuy tiến
từcầu Yên Quyết (nay thuộc phường Trung Hòa, quận Câu Giấy,
1.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/1 | Nội dung đáp án đúng nhưng đoạn trích bằng chứng bị cắt cụt ở cuối ("quận Câu Giấy, 1.", thiếu chữ "Hà Nội") và không thể hiện trực tiếp mốc năm 1426 nêu trong câu hỏi; nên mở rộng quote đầy đủ hơn. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời đầy đủ, bằng chứng hỗ trợ toàn bộ. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Hai ánh xạ địa danh khớp bằng chứng; nhưng temporal_scope đang null dù câu hỏi nêu năm 1426, cần bổ sung mốc thời gian. |

### `qa_0262` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Địa danh Thanh Đàm, nơi các tướng Đinh Lễ, Trương Chiến và Nguyễn Xí bí mật mai phục trong khởi nghĩa Lam Sơn năm 1426, nay là địa phương nào?
- **Đáp án chuẩn:** Thanh Đàm nay là Thanh Trì, Hà Nội.
- **Bằng chứng #1 (`tap_03_trang_0126`):** Thấy khó đương nỗi với đại quân của
quân Minh, các tướng Lý Triện, ĐỗBí cho phá huỷdoanh trại cũ,
lui quân vềgiữnơi hiểm yếu rôi sai người cấp báo với Đinh Lễ,
Trương Chiến và Nguyễn Xí đang chỉhuy đạo tinh binh thứ3 bí
mật mai phục ởThanh Đàm (nay là Thanh Trì, Hà Nội).

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và khớp trực tiếp với bằng chứng về Thanh Đàm (nay là Thanh Trì, Hà Nội). Tuy nhiên, mốc 'năm 1426' và tên 'khởi nghĩa Lam Sơn' trong câu hỏi không được nêu trực tiếp trong đoạn trích. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án chính xác, bằng chứng chứng minh Thanh Đàm hiện là Thanh Trì, Hà Nội; không có vấn đề về thời gian. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Ánh xạ và năm 1426 được trích dẫn hỗ trợ, nhưng exact_date đang null nên mốc thời gian chưa đầy đủ. |

### `qa_0268` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Xã Kiên Cương, huyện Bạch Hạc — nơi có bia chùa Phượng Tường khắc năm 1587 thời Mạc — nay thuộc đô thị nào?
- **Đáp án chuẩn:** Xã Kiên Cương, huyện Bạch Hạc nay thuộc thành phố Việt Trì (tỉnh Phú Thọ).
- **Bằng chứng #1 (`tap_03_trang_0455`):** - Phượng Tưởng tựbi (Bia chùa Phượng Tường, xã Kiên Cương huyện Bạch
Hạc, nay thuộc thành phốViệt Trì, dựng khắc năm Đoan Thái thứ2 - 1587)
do Lực sĩ Nguyễn Ích Diệu ởty Hà Thanh, vệChiêu Vũ khăc bia..

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/2 | Đáp án đúng và mốc năm 1587 khớp bằng chứng, nhưng chi tiết '(tỉnh Phú Thọ)' trong đáp án không xuất hiện trực tiếp trong đoạn trích. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án đúng, bằng chứng xác nhận vị trí hiện tại, không có lỗi thời gian. |
| `ollama:beam:cloud` | `needs_revision` | 2/1/1 | Ánh xạ đúng, nhưng bằng chứng chưa nêu tỉnh Phú Thọ và temporal_scope null dù câu hỏi nêu năm 1587. |

### `qa_0289` · `historical_to_current_mapping` · Mốc thời gian: `Không cố định năm`
- **Câu hỏi:** Huyện Gia Định ở Đàng Ngoài thời Lê - Trịnh (nơi có chùa Phúc Long ở xã Lãng Ngâm được xây năm 1648) nay là huyện nào?
- **Đáp án chuẩn:** Huyện Gia Định xưa ở xứ Kinh Bắc nay là huyện Gia Bình, tỉnh Bắc Ninh.
- **Bằng chứng #1 (`tap_04_trang_0494`):** Ngôi chùa Phúc Long 
ở xã Lãng Ngâm, huyện Gia Định (nay Gia Bình tình Bắc Ninh) 
được xây dựng dưới thời Trịnh Tráng (1648), lâu ngày bị hỏng, đến 
năm 1719, Trịnh Cương đã bắt dân ba huyện Gia Định (nay là huyện 
Gia Bình), Lang Tài và Quế Dương sửa chữa lại, công việc kéo dài 
ưong 6 năm’, làm nhọc sức dân đành bò dở.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/1/2 | Đáp án chính xác và mốc thời gian 1648 khớp bằng chứng, nhưng chi tiết 'xứ Kinh Bắc' trong đáp án không xuất hiện trong đoạn trích. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án chính xác, bằng chứng hỗ trợ toàn diện. |
| `ollama:beam:cloud` | `needs_revision` | 2/1/1 | Ánh xạ đúng, nhưng bằng chứng chưa hỗ trợ trực tiếp 'xứ Kinh Bắc' và temporal_scope null dù câu hỏi nêu năm 1648. |

### `qa_0401` · `multi_hop_temporal_qa` · Mốc thời gian: `1374 → 2025`
- **Câu hỏi:** Quê hương của Đào Sư Tích ở xã Cổ Lễ, huyện Tây Chân xưa trước sắp xếp năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 nay nằm trong tỉnh nào?
- **Đáp án chuẩn:** Xã Cổ Lễ, huyện Tây Chân xưa trước năm 2025 thuộc tỉnh Nam Định. Theo Nghị quyết 202/2025/QH15, tỉnh Nam Định sáp nhập với tỉnh Hà Nam và tỉnh Ninh Bình thành tỉnh Ninh Bình mới.
- **Bằng chứng #1 (`tap_02_trang_0573`):** Đào Sư Tích, con ông Tri thẩm 
hình viện sự Đào Toàn Mân, người xã cổ Lễ, huyện Tây Chân (nay là Thị 
trấn Cổ Lễ, huyện Nam Ninh, tinh Nam Định).
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Ninh Bình`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Hà Nam, tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh mới có tên gọi là Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng về địa giới trước và sau Nghị quyết 202/2025/QH15, được bằng chứng hỗ trợ đầy đủ. Tuy nhiên, mốc thời gian from_year 1374 không xuất hiện trong bằng chứng đính kèm nên cần bổ sung trích dẫn năm hoặc điều chỉnh temporal_scope. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời đúng đầy đủ, bằng chứng hỗ trợ đầy đủ cho cả trước và sau năm 2025. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp về Nam Định/Ninh Bình, nhưng mốc from_year 1374 không xuất hiện trong trích dẫn. |

### `qa_0402` · `multi_hop_temporal_qa` · Mốc thời gian: `1255 → 2025`
- **Câu hỏi:** Điền trang của Trần Nhật Duật (nơi còn lưu truyền điệu hát bài bông do ông sáng tác) trước năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 thuộc tỉnh nào?
- **Đáp án chuẩn:** Điền trang của Trần Nhật Duật trước năm 2025 thuộc xã Phúc Chỉ, huyện Ý Yên, tỉnh Nam Định. Sau Nghị quyết 202/2025/QH15, tỉnh Nam Định sáp nhập với tỉnh Hà Nam và tỉnh Ninh Bình thành tỉnh Ninh Bình mới.
- **Bằng chứng #1 (`tap_02_trang_0583`):** Trần Nhật Duật có 
một điền trang (nay là xã Phúc Chi, huyện Ý Yên, tinh Nam Định), 
tư liệu khảo sát thực tế cho biết, nơi đây còn có điệu hát bài bông 
do ông sáng tác.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Ninh Bình`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Hà Nam, tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh mới có tên gọi là Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng về tỉnh trước và sau sắp xếp năm 2025 và được bằng chứng hỗ trợ. Cần kiểm tra lại chính tả tên xã giữa đáp án ("Phúc Chỉ") và bản OCR trích dẫn ("Phúc Chi"), đồng thời mốc from_year 1255 không có trong bằng chứng đính kèm. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời chính xác, bằng chứng chứng minh vị trí trước và sau Nghị quyết. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp về Nam Định/Ninh Bình, nhưng mốc from_year 1255 không xuất hiện trong trích dẫn. |

### `qa_0407` · `multi_hop_temporal_qa` · Mốc thời gian: `1427 → 2025`
- **Câu hỏi:** Thành Cổ Lộng (một trong những thành trì quân Minh cố thủ trong khởi nghĩa Lam Sơn) trước năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 nằm trên địa bàn tỉnh nào?
- **Đáp án chuẩn:** Thành Cổ Lộng trước năm 2025 thuộc tỉnh Nam Định. Theo Nghị quyết 202/2025/QH15, tỉnh Nam Định hợp nhất với tỉnh Hà Nam và tỉnh Ninh Bình thành tỉnh Ninh Bình mới.
- **Bằng chứng #1 (`tap_03_trang_0131`):** Tuy nhiên, các tướng chỉhuy các thành Tây
Đô, Cô Lộng (nay thuộc Nam Định), Chí Linh (nay thuộc Hải Dương)
vẫn không chịu đâu hàng, nhưng luônởtrong tình trạng bịcô lập sớm
muộn sẽbịnghĩa quân tiêu diệt.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Ninh Bình`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Hà Nam, tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh mới có tên gọi là Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Câu hỏi rõ ràng, đáp án đúng và được bằng chứng chứng minh trực tiếp cho cả hai chặng (Nam Định -> Ninh Bình mới). Tuy nhiên, mốc thời gian from_year 1427 không được nêu trong đoạn trích bằng chứng nên cần bổ sung nguồn cho mốc năm này. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời đầy đủ và đúng, bằng chứng đủ để xác nhận. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng khớp về Nam Định/Ninh Bình, nhưng mốc from_year 1427 không xuất hiện trong trích dẫn. |

### `qa_0431` · `multi_hop_temporal_qa` · Mốc thời gian: `1740 → 2025`
- **Câu hỏi:** Xã Tiên Sơn, huyện Yên Lạc thuộc trấn Sơn Tây (quê hương thủ lĩnh khởi nghĩa Nguyễn Danh Phương) trước sắp xếp năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 trực thuộc tỉnh nào?
- **Đáp án chuẩn:** Xã Tiên Sơn, huyện Yên Lạc (trấn Sơn Tây) trước năm 2025 thuộc huyện Yên Lạc, tỉnh Vĩnh Phúc. Theo Nghị quyết 202/2025/QH15, tỉnh Vĩnh Phúc hợp nhất với tỉnh Hòa Bình và tỉnh Phú Thọ thành tỉnh Phú Thọ mới.
- **Bằng chứng #1 (`tap_04_trang_0286`):** Cuộc nỗi dậy của Nguyễn Danh Phương
Nguyễn Danh Phương còn có tên là Danh Ngũ, quê ở xã Tiên 
Sơn, huyện Yên Lạc, trấn Sơn Tây (nay thuộc huyện Yên Lạc, 
tinh Vĩnh Phúc), ông vốn là một trí thức theo nho học, đã từng 
tham gia cuộc nổi dậy của Đỗ Te ờ vùng Sơn Tây.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Phú Thọ`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Vĩnh Phúc, tỉnh Hòa Bình và tỉnh Phú Thọ thành tỉnh mới có tên gọi là Phú Thọ.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án chính xác và được cả hai bằng chứng hỗ trợ đầy đủ (huyện Yên Lạc, Vĩnh Phúc → Phú Thọ mới). Tuy nhiên, mốc `from_year: 1740` không xuất hiện trong đoạn bằng chứng đính kèm nên cần bổ sung tư liệu xác nhận năm khởi nghĩa Nguyễn Danh Phương. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Đáp án chính xác, bằng chứng đầy đủ cho vị trí trước và sau 2025, thời gian hợp lý. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng về Vĩnh Phúc/Phú Thọ đầy đủ, nhưng mốc from_year 1740 không xuất hiện trong trích dẫn. |

### `qa_0434` · `multi_hop_temporal_qa` · Mốc thời gian: `1787 → 2025`
- **Câu hỏi:** Huyện Chân Định (địa bàn dừng chân trên đường vượt biển từ Thủy Đường về Vị Hoàng cuối thế kỷ XVIII) trước sắp xếp năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 trực thuộc tỉnh nào?
- **Đáp án chuẩn:** Huyện Chân Định trước năm 2025 thuộc tỉnh Nam Định. Theo Nghị quyết 202/2025/QH15, tỉnh Nam Định hợp nhất với tỉnh Hà Nam và tỉnh Ninh Bình thành tỉnh Ninh Bình mới.
- **Bằng chứng #1 (`tap_04_trang_0377`):** Nhà vua từ Thủy Đưòmg (trước thuộc tỉnh Hải Dương, nay là huyện 
Thủy Nguyên, thành phố Hải Phòng) vượt biển đi Chân Định (tên 
huyện, nay thuộc tỉnh Nam Định) rồi đóng ở Vị Hoàng.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Ninh Bình`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Hà Nam, tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh mới có tên gọi là Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án và hai bằng chứng hỗ trợ tốt việc xác định huyện Chân Định thuộc Nam Định và sau năm 2025 thuộc Ninh Bình mới. Tuy nhiên, mốc `from_year: 1787` không xuất hiện trong đoạn trích dẫn (tư liệu chỉ ghi bối cảnh cuối thế kỷ XVIII), cần bổ sung bằng chứng nêu rõ năm hoặc điều chỉnh lại mốc thời gian. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời chính xác, đầy đủ và có bằng chứng chứng minh. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng về Nam Định/Ninh Bình đầy đủ, nhưng mốc from_year 1787 không xuất hiện trong trích dẫn. |

### `qa_0435` · `multi_hop_temporal_qa` · Mốc thời gian: `1789 → 2025`
- **Câu hỏi:** Hệ thống đồn lũy của quân Thanh lập ở phía Nam Thăng Long tại huyện Thanh Liêm (bờ Bắc sông Nguyệt Quyết) và làng Nhật Tảo (làng Nhật Tựu, Kim Bảng) trước năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 thuộc tỉnh nào?
- **Đáp án chuẩn:** Các đồn lũy quân Thanh ở Thanh Liêm và làng Nhật Tảo (Nhật Tựu, Kim Bảng) trước năm 2025 đều thuộc tỉnh Hà Nam. Theo Nghị quyết 202/2025/QH15, tỉnh Hà Nam sáp nhập với tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh Ninh Bình mới.
- **Bằng chứng #1 (`tap_04_trang_0382`):** Quân Thanh lập nhiều đồn lũy liên tiếp ờ phía Nam Thăng 
Long: một đôn à bên hò Băc sông Nguyệt Qiiyêt (Thanh Oiiyêt) 
thuộc huyện Thanh Liêm (nay thuộc tỉnh Hà Nam); một đồn ở làng 
Nhật Tảo, thuộc huyện Duy Tiên (nay là làng Nhật Tựu, huyện 
Kim Bảng, tỉnh Hà Nam); một đồn ở Ngọc Hồi (thuộc huyện 
Thanh Trì, Hà Nội) và các đồn Văn Điển, Yên Quyết*.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Ninh Bình`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Hà Nam, tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh mới có tên gọi là Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án chính xác và được hai bằng chứng hỗ trợ trực tiếp cho cả Thanh Liêm và làng Nhật Tảo (Nhật Tựu, Kim Bảng) thuộc Hà Nam, sau đó sáp nhập vào Ninh Bình. Tuy nhiên, đoạn trích dẫn không nêu năm 1789 cho việc lập đồn lũy của quân Thanh nên `from_year: 1789` chưa được chứng minh trực tiếp trong bằng chứng. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời đúng, đầy đủ và bằng chứng xác thực. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng về Hà Nam/Ninh Bình đầy đủ, nhưng mốc from_year 1789 không xuất hiện trong trích dẫn. |

### `qa_0448` · `multi_hop_temporal_qa` · Mốc thời gian: `1009 → 2025`
- **Câu hỏi:** Cửa biển Đại Nha (sau gọi là cửa Đại Ác, đời Lý đổi thành Đại An rồi cửa Liêu ở xã Quân Liêu) trước năm 2025 thuộc tỉnh nào, và sau Nghị quyết 202/2025/QH15 trực thuộc tỉnh nào?
- **Đáp án chuẩn:** Cửa biển Đại Nha (Đại An / cửa Liêu) trước năm 2025 thuộc huyện Nghĩa Hưng, tỉnh Nam Định. Theo Nghị quyết 202/2025/QH15, tỉnh Nam Định hợp nhất với tỉnh Hà Nam và tỉnh Ninh Bình thành tỉnh Ninh Bình mới.
- **Bằng chứng #1 (`tap_03_trang_0059`):** Cửa Đại An: Tức cửa biến Đại Nha, rôi cửa Đại Ác, đời Lý đôi làm Đại
An, sau là cửa Liêu ởkhoảng xã Quân Liêu, huyện Đại An, nay là huyện
Nghĩa Hưng, Nam Định.
- **Bằng chứng #2 (`Nghị quyết số 202/2025/QH15 ngày 12/6/2025 của Quốc hội | https://congbao.chinhphu.vn/van-ban/nghi-quyet-so-202-2025-qh15-45050.htm | Điều 1 - Ninh Bình`):** Điều 1 Nghị quyết 202/2025/QH15: Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của tỉnh Hà Nam, tỉnh Nam Định và tỉnh Ninh Bình thành tỉnh mới có tên gọi là Ninh Bình.

| Mô hình | Kết luận | Điểm (Đ/BC/TG) | Ghi chú nhận xét |
| :--- | :--- | :---: | :--- |
| `agy:gemini-helium-medium:medium` | `needs_revision` | 2/2/1 | Đáp án đúng và đầy đủ (Nghĩa Hưng, Nam Định → Ninh Bình mới), được cả hai bằng chứng hỗ trợ trực tiếp. Tuy nhiên, bằng chứng chỉ nhắc "đời Lý" mà không nêu mốc 1009, đồng thời địa danh Đại Nha/Đại Ác đã có trước đời Lý nên `from_year: 1009` chưa hoàn toàn khớp với tư liệu. |
| `groq:openai/gpt-oss-120b` | `verified` | 2/2/2 | Câu trả lời chính xác, đầy đủ và được bằng chứng hỗ trợ. |
| `ollama:beam:cloud` | `needs_revision` | 2/2/1 | Đáp án và bằng chứng về Nam Định/Ninh Bình đầy đủ, nhưng mốc from_year 1009 không xuất hiện trong trích dẫn. |

## Mức 3 — 1/3 LLM gắn cờ (Rà nhanh theo ghi chú)

| Mã câu | Nhóm `category` | Model gắn cờ | Điểm (Đ/BC/TG) | Ghi chú của model gắn cờ |
| :--- | :--- | :--- | :---: | :--- |
| `qa_0015` | `historical_place_fact` | `ollama:beam:cloud` | 2/2/1 | Đáp án khớp trích dẫn, nhưng mốc 1428–1789 chưa được bằng chứng nêu trực tiếp. |
| `qa_0048` | `historical_place_fact` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp nhau; cần bổ sung mốc thời gian 1897–1918 vào temporal_scope. |
| `qa_0062` | `historical_place_fact` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp nhau; cần bổ sung mốc thời gian 1945–1950 vào temporal_scope. |
| `qa_0063` | `historical_place_fact` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp nhau; cần bổ sung mốc thời gian 1945–1950 vào temporal_scope. |
| `qa_0064` | `historical_place_fact` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp nhau; cần bổ sung mốc thời gian 1945–1950 vào temporal_scope. |
| `qa_0078` | `name_evolution` | `groq:openai/gpt-oss-120b` | 1/1/2 | Năm 679 trong câu trả lời ghi 'An Nam Đô hộ phủ' nhưng bằng chứng chỉ nêu 'Đô hộ phủ', chưa đủ chứng minh đầy đủ. |
| `qa_0080` | `name_evolution` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án đúng và đủ theo Tân Đường thư, nhưng temporal_scope ghi 756–758 là mốc niên hiệu Chí Đức trong khi bằng chứng nêu việc đổi tên diễn ra 'sau niên hiệu Chí Đức' (sau năm 758). |
| `qa_0102` | `name_evolution` | `agy:gemini-helium-medium:medium` | 2/1/1 | Đáp án về hai châu Thăng - Hoa đúng theo bằng chứng, nhưng bối cảnh 'sáp nhập dưới triều Hồ' trong câu hỏi không xuất hiện trong quote (quote chỉ trích nguồn 'Kỷ nhà Trần'), cần bổ sung bằng chứng xác nhận triều đại/mốc thời gian. |
| `qa_0106` | `name_evolution` | `ollama:beam:cloud` | 1/1/2 | Bằng chứng xác nhận Lèn Hai Vai là tên khác của núi Lưỡng Kiên nhưng chưa nêu rõ đây là tên Nôm. |
| `qa_0117` | `name_evolution` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án đúng và khớp trực tiếp với trích dẫn (đổi từ đạo Trường Đồn thành dinh Trường Đồn, tức tỉnh Định Tường sau này). Tuy nhiên, đoạn trích không nêu rõ bối cảnh thời gian/chủ thể "dưới thời Nguyễn Ánh ở Nam Bộ" như trong câu hỏi, nên cần bổ sung câu ngữ cảnh vào bằng chứng. |
| `qa_0126` | `name_evolution` | `agy:gemini-helium-medium:medium` | 2/1/2 | Nội dung đổi tên Hoàng Giang thành Phước Tích dưới thời vua Gia Long được trích dẫn hỗ trợ trực tiếp. Tuy nhiên, bằng chứng đính kèm không đề cập chi tiết định danh "ngôi làng gốm ở miền Trung" nêu trong câu hỏi, nên cần bổ sung thêm trích dẫn xác nhận. |
| `qa_0133` | `name_evolution` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án chính xác và được bằng chứng hỗ trợ đầy đủ. Tuy nhiên `temporal_scope` khóa `to_year: 1890` chưa khớp hoàn toàn với mốc "sau đổi thành Thái Ninh" (năm 1890 là năm lập tỉnh, việc đổi tên diễn ra về sau). |
| `qa_0136` | `name_evolution` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án chính xác và khớp bằng chứng ("nay là Pasteur"), nhưng đoạn trích không chứa mốc năm 1926 (và địa danh Sài Gòn) nên cần bổ sung bằng chứng nêu rõ năm 1926. |
| `qa_0142` | `administrative_evolution` | `ollama:beam:cloud` | 2/2/1 | Nội dung khớp bằng chứng, nhưng mốc 907–1225 không được bằng chứng nêu trực tiếp. |
| `qa_0160` | `administrative_evolution` | `ollama:beam:cloud` | 1/1/2 | Đáp án đúng phần lớn, nhưng bằng chứng chỉ nêu 'sáp nhập cả đất Nam Quảng Ngãi', không nêu rõ 'vào triều đình Phú Xuân'. |
| `qa_0169` | `administrative_evolution` | `ollama:beam:cloud` | 2/2/1 | Nội dung khớp bằng chứng, nhưng mốc 1885–1900 là suy diễn; bằng chứng chỉ nêu cuối thế kỷ XIX. |
| `qa_0170` | `administrative_evolution` | `agy:gemini-helium-medium:medium` | 2/1/2 | Đáp án bám sát câu trích dẫn, nhưng bằng chứng quá ngắn và có lỗi OCR ("Đạc Quan binh"), chưa đủ chứng minh các dữ kiện tiền đề trong câu hỏi là "đơn vị quản lý quân sự ở miền núi Bắc Kỳ thời Pháp thuộc". Cần bổ sung trích dẫn ngữ cảnh trước/sau trong trang sách để bảo đảm tính tự chứng minh. |
| `qa_0180` | `administrative_evolution` | `groq:openai/gpt-oss-120b` | 1/1/2 | Mục đích hợp nhất Liên khu I và X, nhưng bằng chứng không rõ ràng về Liên khu I, cần làm rõ. |
| `qa_0230` | `historical_to_current_mapping` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án về địa danh Ô Diên khớp trực tiếp với bằng chứng, nhưng câu hỏi nêu thêm tên "Lý Phật Tử" và mốc "thế kỷ VI" không xuất hiện trong đoạn trích (nguồn chỉ ghi khoảng rộng từ khởi thủy đến thế kỷ X). Cần bổ sung đoạn trích chứng minh mốc thời gian và nhân vật. |
| `qa_0234` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp; nhưng temporal_scope đang null dù câu hỏi nêu năm 820, cần bổ sung mốc thời gian. |
| `qa_0236` | `historical_to_current_mapping` | `ollama:beam:cloud` | 1/1/2 | Bằng chứng nêu hai ý kiến thay thế ('hoặc'), không nên gộp 'phần đất thấp của Phù Nam' và 'vùng lưu vực sông Mê Kông và miền Nam Việt Nam' thành một mệnh đề duy nhất. |
| `qa_0240` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp, nhưng temporal_scope đang null dù câu hỏi nêu năm 938; cần bổ sung mốc năm. |
| `qa_0246` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án khớp bằng chứng, nhưng temporal_scope đang null dù câu hỏi nêu năm Quý Mão (1003). |
| `qa_0249` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp, nhưng temporal_scope đang null dù câu hỏi nêu năm 950; cần bổ sung mốc năm. |
| `qa_0250` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp, nhưng temporal_scope đang null dù câu hỏi nêu năm 1108; cần bổ sung mốc năm. |
| `qa_0251` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Ánh xạ và ngày tháng được trích dẫn hỗ trợ, nhưng exact_date đang null nên mốc thời gian chưa đầy đủ. |
| `qa_0260` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án khớp bằng chứng, nhưng temporal_scope đang null dù câu hỏi nêu rõ tháng Giêng năm 1425. |
| `qa_0264` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp; nhưng temporal_scope đang null dù câu hỏi nêu tháng 2-1427, cần bổ sung mốc thời gian. |
| `qa_0266` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Ánh xạ và năm 1517 được trích dẫn hỗ trợ, nhưng exact_date đang null nên mốc thời gian chưa đầy đủ. |
| `qa_0273` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Ánh xạ và năm 1442 được trích dẫn hỗ trợ, nhưng exact_date đang null nên mốc thời gian chưa đầy đủ. |
| `qa_0279` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp; nhưng temporal_scope đang null dù câu hỏi nêu năm 1558, cần bổ sung mốc thời gian. |
| `qa_0282` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp, nhưng temporal_scope đang null dù câu hỏi nêu năm 1730; cần bổ sung mốc năm. |
| `qa_0283` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp; nhưng temporal_scope đang null dù câu hỏi nêu năm 1721, cần bổ sung mốc thời gian. |
| `qa_0292` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp, nhưng temporal_scope đang null dù câu hỏi nêu năm 1776; cần bổ sung mốc năm. |
| `qa_0294` | `historical_to_current_mapping` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp, nhưng temporal_scope đang null dù câu hỏi nêu rõ năm 1810, cần bổ sung exact_date. |
| `qa_0302` | `event_place_reasoning` | `agy:gemini-helium-medium:medium` | 2/1/2 | Đáp án khớp sông Lãnh Kinh và năm 1089, nhưng chi tiết "dưới thời Lý" trong đáp án không xuất hiện trực tiếp trong đoạn trích; nên bổ sung bằng chứng chứa tên triều đại. |
| `qa_0323` | `event_place_reasoning` | `agy:gemini-helium-medium:medium` | 2/1/2 | Mốc thời gian 1841-1842 và đáp án đúng, nhưng trích dẫn bị lỗi OCR ("Hà Ảm" thay vì "Hà Âm") và chỉ là cụm tiêu đề ngắn, chưa nêu rõ thông tin "hai huyện" và "dưới triều Nguyễn". Nên chuẩn hóa trích dẫn/bổ sung bằng chứng đầy đủ hơn. |
| `qa_0330` | `event_place_reasoning` | `agy:gemini-helium-medium:medium` | 2/1/2 | Đáp án và mốc năm 1895 đúng nội dung, nhưng cụm "chính quyền thuộc địa" trong đáp án không xuất hiện trực tiếp trong trích dẫn bằng chứng (bằng chứng viết khuyết chủ ngữ); nên lược bỏ hoặc bổ sung trích dẫn có chủ ngữ. |
| `qa_0340` | `event_place_reasoning` | `agy:gemini-helium-medium:medium` | 2/1/2 | Đáp án và mốc năm 1920 khớp với tiêu đề mục trong trích dẫn, nhưng bằng chứng quá ngắn (chỉ là một dòng đề mục), chưa đủ để xác minh các ngữ cảnh bổ sung trong câu hỏi như "phong trào yêu nước đầu thế kỷ XX" hay đơn vị hành chính "tỉnh ... ở Bắc Kỳ". Nên bổ sung thêm đoạn nội dung chi tiết bên dưới đề mục. |
| `qa_0356` | `event_place_reasoning` | `agy:gemini-helium-medium:medium` | 2/2/1 | Nội dung đáp án khớp đầy đủ với trích dẫn (đã sửa lỗi OCR "Vàm cỏ", "cắt đút"), tuy nhiên bằng chứng ghi "Từ đầu năm 1951 trở đi" nhưng temporal_scope lại giới hạn to_year=1951 thay vì để null. Nên cân nhắc mở rộng to_year hoặc diễn đạt mốc thời gian khớp hơn. |
| `qa_0365` | `event_place_reasoning` | `groq:openai/gpt-oss-120b` | 1/1/2 | Phần lớn nội dung đúng, nhưng loại xe trong câu trả lời không khớp bằng chứng. |
| `qa_0371` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vị trí Bắc Giang/Bắc Ninh đầy đủ, nhưng mốc năm 40 không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0373` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về Khúc Thừa Dụ, Hải Dương và sáp nhập Hải Phòng là đúng; mốc from_year 905 chưa xuất hiện trong trích dẫn. |
| `qa_0374` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về Hòa Bình/Phú Thọ đầy đủ, nhưng mốc from_year 1701 không xuất hiện trong trích dẫn. |
| `qa_0377` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về Trang Xạ Sơn, Hải Dương và sáp nhập Hải Phòng là đúng; mốc from_year 981 chưa được trích dẫn trực tiếp chứng minh. |
| `qa_0378` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vị trí Quảng Nam/Đà Nẵng đầy đủ, nhưng mốc cuối thế kỷ IX (875) không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0381` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về ba châu và sáp nhập Quảng Bình–Quảng Trị đúng; mốc from_year 1069 chưa được quote hỗ trợ trực tiếp. |
| `qa_0382` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/1/1 | Đáp án đúng, nhưng bằng chứng chỉ nêu 'Thành phố Thái Bình' chưa nêu trực tiếp tỉnh Thái Bình; mốc from_year 1009 không xuất hiện trong bằng chứng. |
| `qa_0383` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về địa bàn đầy đủ; mốc from_year 1214 chưa được bằng chứng nêu trực tiếp. |
| `qa_0386` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về địa bàn đầy đủ; mốc from_year 1225 chưa được bằng chứng nêu trực tiếp. |
| `qa_0388` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp về Hà Nam/Ninh Bình, nhưng mốc from_year 1225 không xuất hiện trong trích dẫn. |
| `qa_0389` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 1/1/1 | Trích dẫn chỉ nêu xã Lộc Ngoại, ngoại thành Nam Định, chưa trực tiếp chứng minh 'tỉnh Nam Định'; mốc 1225 cũng không có trong bằng chứng. |
| `qa_0390` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp về Hà Nam/Ninh Bình, nhưng mốc from_year 1225 không xuất hiện trong trích dẫn. |
| `qa_0393` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về địa bàn đầy đủ; mốc from_year 1225 chưa được bằng chứng nêu trực tiếp. |
| `qa_0394` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 1/1/2 | Bằng chứng nêu thành phố Nam Định nhưng chưa trực tiếp nêu tỉnh Nam Định; cần bổ sung trích dẫn cấp tỉnh. |
| `qa_0397` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vị trí Bắc Giang/Bắc Ninh đầy đủ, nhưng mốc năm 1225 không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0399` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vị trí Bắc Giang/Bắc Ninh đầy đủ, nhưng mốc năm 1384 không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0400` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về Nha Nghi/Lệ Thủy và sáp nhập đúng; mốc from_year 1391 trong quote gắn với chức vụ khác, chưa khớp hoàn toàn. |
| `qa_0406` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vị trí Bắc Giang/Bắc Ninh đầy đủ, nhưng mốc năm 1427 không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0408` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vùng Amaravati/Quảng Nam/Đà Nẵng đầy đủ, nhưng mốc thời nhà Hồ (1402) không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0409` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về vị trí Điện Bàn/Quảng Nam/Đà Nẵng đầy đủ, nhưng mốc năm 1471/Lê Thánh Tông không xuất hiện trong trích dẫn; nên bổ sung nguồn hoặc đặt null. |
| `qa_0415` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về địa bàn đầy đủ; mốc from_year 1546 chưa được bằng chứng nêu trực tiếp. |
| `qa_0424` | `multi_hop_temporal_qa` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án chính xác và được hai bằng chứng hỗ trợ đầy đủ (Lập Thạch thuộc Vĩnh Phúc → Phú Thọ mới). Tuy nhiên, `from_year: 1429` là năm mất của Trần Nguyên Hãn trong đoạn trích `(?-1429)` chứ không phải mốc khởi đầu rõ ràng của sự kiện hay địa danh, nên cần chỉnh lại `temporal_scope`. |
| `qa_0426` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về Châu Nam Bố Chính/Bố Trạch và sáp nhập đúng; mốc from_year 1613 chưa xuất hiện trong quote. |
| `qa_0432` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về địa bàn đầy đủ; mốc from_year 1750 chưa được bằng chứng nêu trực tiếp. |
| `qa_0433` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về Truông Mây và sáp nhập Bình Định vào Gia Lai đúng; mốc from_year 1770 chưa khớp trực tiếp với trích dẫn thế kỷ XVIII. |
| `qa_0441` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng về Suối Mây, Phú Yên và sáp nhập Đắk Lắk là đúng; tuy nhiên mốc from_year 1885 chưa xuất hiện trực tiếp trong trích dẫn. |
| `qa_0445` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp về địa danh và sáp nhập 2025; tuy nhiên mốc from_year 1917 chưa xuất hiện trực tiếp trong quote, nên cần điều chỉnh hoặc để null. |
| `qa_0447` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án về Sông Bé, Bình Phước và sáp nhập Đồng Nai là đúng; mốc from_year 1994 chưa được trích dẫn trực tiếp chứng minh. |
| `qa_0450` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án và bằng chứng khớp về Châu Thái Nguyên thuộc Thái Nguyên và sáp nhập với Bắc Kạn. Tuy nhiên mốc from_year 1407 chưa được bằng chứng trực tiếp hỗ trợ, nên cần làm rõ hoặc để null. |
| `qa_0452` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án đúng về Mân Thít thuộc Vĩnh Long và sáp nhập với Bến Tre, Trà Vinh. Mốc from_year 1784 chưa được quote chứng minh trực tiếp. |
| `qa_0455` | `multi_hop_temporal_qa` | `ollama:beam:cloud` | 2/2/1 | Đáp án đúng về Sơn Dương thuộc Tuyên Quang và hợp nhất với Hà Giang. Mốc from_year 1600 chưa xuất hiện trong bằng chứng, cần bổ sung nguồn hoặc điều chỉnh. |
| `qa_0456` | `multi_hop_temporal_qa` | `groq:openai/gpt-oss-120b` | 1/2/2 | Đáp án đúng phần lớn, nhưng có thông tin phụ (Khổng Tử) không có trong bằng chứng. |
| `qa_0497` | `reorganization_2025` | `agy:gemini-helium-medium:medium` | 2/2/1 | Đáp án (01/7/2025) chính xác và được bằng chứng hỗ trợ trực tiếp. Tuy nhiên `exact_date` đang để 2025-06-12 (ngày hiệu lực nghị quyết) chưa khớp hoàn toàn với mốc ngày hoạt động được hỏi (2025-07-01), nên cân nhắc cập nhật. |
