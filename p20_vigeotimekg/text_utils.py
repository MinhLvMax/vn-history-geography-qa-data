"""Tiện ích chuẩn hóa tên tiếng Việt, tách tiền tố hành chính và trích xuất khung năm lịch sử."""

from __future__ import annotations

import hashlib
import re
import unicodedata

_ADMIN_PREFIX_RE = re.compile(
    r"^(?:thanh pho|tp\.?|tinh|quan|huyen|thi xa|tx\.?|phuong|xa|thi tran|tt\.?|phu|chau|tran|lo|dao|xu)\s+",
    re.IGNORECASE,
)

_ROMAN_CENTURIES: dict[str, int] = {
    "i": 1,
    "ii": 2,
    "iii": 3,
    "iv": 4,
    "v": 5,
    "vi": 6,
    "vii": 7,
    "viii": 8,
    "ix": 9,
    "x": 10,
    "xi": 11,
    "xii": 12,
    "xiii": 13,
    "xiv": 14,
    "xv": 15,
    "xvi": 16,
    "xvii": 17,
    "xviii": 18,
    "xix": 19,
    "xx": 20,
    "xxi": 21,
}

_DYNASTY_SPANS: list[tuple[str, int, int]] = [
    ("van lang", -700, -258),
    ("au lac", -257, -179),
    ("hai ba trung", 40, 43),
    ("tien ly", 544, 602),
    ("van xuan", 544, 602),
    ("ngo", 939, 965),
    ("dinh", 968, 980),
    ("tien le", 980, 1009),
    ("nha ly", 1009, 1225),
    ("thoi ly", 1009, 1225),
    ("nha tran", 1225, 1400),
    ("thoi tran", 1225, 1400),
    ("nha ho", 1400, 1407),
    ("thoi ho", 1400, 1407),
    ("hau le", 1428, 1789),
    ("le so", 1428, 1527),
    ("thoi le", 1428, 1789),
    ("nha mac", 1527, 1592),
    ("tay son", 1771, 1802),
    ("nha nguyen", 1802, 1945),
    ("thoi nguyen", 1802, 1945),
    ("phap thuoc", 1858, 1945),
    ("can vuong", 1885, 1896),
    ("khang chien chong phap", 1945, 1954),
    ("khang chien chong my", 1954, 1975),
]

VOLUME_PERIOD_SPANS: dict[int, tuple[int | None, int | None]] = {
    1: (-700, 938),
    2: (939, 1400),
    3: (1400, 1592),
    4: (1600, 1802),
    5: (1802, 1858),
    6: (1858, 1896),
    7: (1897, 1918),
    8: (1919, 1930),
    9: (1930, 1945),
    10: (1945, 1950),
    11: (1951, 1954),
    12: (1954, 1965),
    13: (1965, 1975),
    14: (1975, 1986),
    15: (1986, 2000),
}


def normalize_vi(text: str | None) -> str:
    """Chuẩn hóa chuỗi tiếng Việt về chữ thường không dấu, gọn khoảng trắng để đối khớp thực thể.

    Nơi dùng: Dùng cho cột `kg_node.norm_name` và so khớp tên địa danh giữa 2 nguồn dữ liệu.
    """
    if not text:
        return ""
    s = text.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-zA-Z0-9\s]", " ", s).lower()
    return " ".join(s.split())


def strip_admin_prefix(norm_text: str) -> str:
    """Bỏ tiền tố loại đơn vị hành chính (`tinh`, `huyen`, `xa`, `phuong`, `thanh pho`...) ở đầu chuỗi đã chuẩn hóa.

    Nơi dùng: Giúp khớp `"Hà Nội"` với `"Thành phố Hà Nội"` hoặc `"Bắc Giang"` với `"Tỉnh Bắc Giang"`.
    """
    return _ADMIN_PREFIX_RE.sub("", norm_text).strip()


def stable_id(prefix: str, key: str) -> str:
    """Tạo mã định danh ngắn, ổn định (SHA-1 12 ký tự) theo tiền tố `prefix` và khóa `key`.

    Nơi dùng: Sinh `node_id` ổn định cho `HistoricalEvent`, `PlaceName`, `PlaceIdentity` từ sách sử.
    """
    digest = hashlib.sha1(key.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}:{digest}"


def parse_year_from_iso(date_str: str | None) -> int | None:
    """Lấy phần năm nguyên từ chuỗi ngày `YYYY-MM-DD` hoặc `DD/MM/YYYY`.

    Nơi dùng: Gọi trong `admin_builder` và `place_builder` khi chuyển `from_date`/`to_date` sang `from_year`/`to_year`.
    """
    if not date_str:
        return None
    m_iso = re.match(r"^\s*(\d{4})[-/]", date_str)
    if m_iso:
        return int(m_iso.group(1))
    m_dmy = re.search(r"(\d{4})\s*$", date_str)
    if m_dmy:
        return int(m_dmy.group(1))
    return None


def parse_temporal_span(raw_text: str | None) -> tuple[int | None, int | None]:
    """Trích cặp `(from_year, to_year)` từ chuỗi thời gian lịch sử (năm cụ thể, khoảng năm, thế kỷ, triều đại).

    Mục đích: Chuẩn hóa dữ liệu thời gian rải rác trong `DIEN_RA_VAO`, `edge.metadata`, `node.metadata` về số nguyên.
    Nơi dùng: Gọi trong `history_builder` và `place_builder`.
    """
    if not raw_text:
        return None, None
    s = str(raw_text).strip()
    if not s:
        return None, None

    norm = normalize_vi(s)
    is_bc = "tcn" in norm or "truoc cong nguyen" in norm

    # 1. Khoảng năm dạng YYYY-YYYY hoặc YYYY - YYYY
    m_range = re.search(r"\b(\d{3,4})\s*[-–—đến tới]+\s*(\d{3,4})\b", s)
    if m_range:
        y1, y2 = int(m_range.group(1)), int(m_range.group(2))
        if is_bc:
            y1, y2 = -abs(y1), -abs(y2)
        if y1 <= y2 and -3000 <= y1 <= 2100 and -3000 <= y2 <= 2100:
            return y1, y2

    # 2. Danh sách các năm 3-4 chữ số trong chuỗi (bỏ qua ngày/tháng 1-2 chữ số)
    years = [int(y) for y in re.findall(r"(?<!\d)(\d{3,4})(?!\d)", s) if 100 <= int(y) <= 2100]
    if years:
        if is_bc:
            years = [-abs(y) for y in years]
        return min(years), max(years)

    # 3. Thế kỷ (vd: "thế kỷ X", "thế kỷ XIX", "thế kỷ 15")
    m_cent = re.search(r"the ky\s+([ivx]+|\d{1,2})", norm)
    if m_cent:
        tok = m_cent.group(1)
        c_num = int(tok) if tok.isdigit() else _ROMAN_CENTURIES.get(tok)
        if c_num and 1 <= c_num <= 21:
            if is_bc:
                return -(c_num * 100), -((c_num - 1) * 100 + 1)
            return (c_num - 1) * 100 + 1, c_num * 100

    # 4. Tên triều đại / giai đoạn lịch sử phổ biến
    for kw, y1, y2 in _DYNASTY_SPANS:
        if kw in norm:
            return y1, y2

    return None, None
