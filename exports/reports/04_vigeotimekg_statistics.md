# 04. Thống kê Đồ thị Không–Thời gian ViGeoTimeKG (`00_data/vigeotimekg.db`)

- **Thời điểm khởi tạo:** `2026-12-23 14:50:20` (thời gian chạy: `13.91s`)
- **Tệp CSDL:** `00_data/vigeotimekg.db` (`PRAGMA integrity_check = ok`, `0` lỗi khóa ngoại)
- **Tổng số nút (`kg_node`):** **55,969** (trong đó có tọa độ `lat/lon`: **525** · có mốc năm: **42,672**)
- **Tổng số cạnh (`kg_edge`):** **137,786** (có mốc năm: **129,979**)
- **Liên kết thực thể `Location` từ sách 15 tập:** khớp `PlaceIdentity` anh Dũng: **194** lượt · khớp `AdministrativeUnit`: **16,327** lượt · giữ thành `PlaceIdentity` sách cổ: **6,112** nút duy nhất.

## 1. Phân bố nút theo 10 Class (`main.tex`)

| Class (`node_type`) | Số lượng nút |
| :--- | ---: |
| `AdministrativeUnit` | **14,149** |
| `HistoricalEvent` | **13,376** |
| `EvidencePassage` | **9,144** |
| `PlaceName` | **6,659** |
| `PlaceIdentity` | **6,637** |
| `AdministrativeChange` | **4,266** |
| `PlaceState` | **1,142** |
| `MappingAssertion` | **525** |
| `SourceDocument` | **54** |
| `HistoricalPeriod` | **17** |

## 2. Phân bố cạnh theo 10 Quan hệ (`main.tex`)

| Quan hệ (`relation`) | Số lượng cạnh |
| :--- | ---: |
| `validDuring` | **37,627** |
| `partOf` | **21,823** |
| `supportedBy` | **18,565** |
| `occurredAt` | **18,529** |
| `changedBy` | **12,078** |
| `successorOf` | **10,634** |
| `derivedFrom` | **9,669** |
| `hasName` | **6,665** |
| `hasState` | **1,142** |
| `correspondsTo` | **1,054** |

## 3. Phân bố nút theo lớp nguồn dữ liệu (`source_layer`)

| Nguồn (`source_layer`) | Số lượng nút |
| :--- | ---: |
| `book_kg` | **25,618** |
| `dung_admin` | **18,240** |
| `book_corpus` | **9,082** |
| `dung_crawl` | **2,172** |
| `dung_book` | **857** |
