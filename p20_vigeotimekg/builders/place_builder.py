"""Builder tầng Địa danh GIS & Phả hệ 2025: nạp 525 địa danh (sách + di tích), tọa độ và ánh xạ 2025 từ `dung_data`."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any

from config import DUNG_DATA_DIR

from p20_vigeotimekg.builders.admin_builder import AdminLayerResult
from p20_vigeotimekg.database import KgDatabase
from p20_vigeotimekg.models import KgEdge, KgNode, NodeType, RelationType
from p20_vigeotimekg.text_utils import VOLUME_PERIOD_SPANS, normalize_vi, parse_temporal_span, stable_id


@dataclass
class PlaceLayerResult:
    """Kết quả thống kê và chỉ mục tra cứu nhanh 525 `PlaceIdentity` tinh hoa của anh Dũng."""

    place_ids: set[str]
    name_to_place_id: dict[str, str]
    node_count: int
    edge_count: int


def _load_json(path: Path) -> Any:
    """Đọc tệp JSON UTF-8 từ đường dẫn `path`.

    Nơi dùng: Gọi nội bộ trong `build_place_layer()`.
    """
    return json.loads(path.read_text(encoding="utf-8"))


def _extract_volume_from_ma_dong(ma_dong: str) -> int | None:
    """Tách số tập sách (`1..15`) từ mã dòng dạng `T01_p0027_c2_01`.

    Nơi dùng: Gọi nội bộ trong `build_place_layer()` để nối bằng chứng sách vào `src:book:vol_XX`.
    """
    m = re.match(r"^T(\d{2})_", ma_dong)
    return int(m.group(1)) if m else None


def build_place_layer(
    db: KgDatabase,
    admin_res: AdminLayerResult,
    dung_data_dir: Path = DUNG_DATA_DIR,
) -> PlaceLayerResult:
    """Nạp 525 địa danh (`92` sách + `433` di tích), tọa độ GIS, phả hệ pháp lý và ánh xạ 2025 vào `vigeotimekg.db`.

    Mục đích: Tạo các nút `PlaceIdentity`, `PlaceState`, `PlaceName`, `MappingAssertion`, `EvidencePassage`,
    `AdministrativeChange` (phả hệ lịch sử) và các cạnh `hasState`, `hasName`, `partOf`, `validDuring`,
    `changedBy`, `correspondsTo`, `supportedBy`, `derivedFrom`.
    Nơi dùng: Gọi thứ hai trong `entrypoint/build_vigeotimekg.py` (ngay sau `build_admin_layer`).
    """
    book_places_raw: list[dict[str, Any]] = _load_json(dung_data_dir / "book" / "places.json")
    book_anchors_raw: list[dict[str, Any]] = _load_json(dung_data_dir / "book" / "anchors-2025-pre.json")
    crawl_places_raw: list[dict[str, Any]] = _load_json(dung_data_dir / "crawl" / "places.json")
    resolutions_raw: dict[str, Any] = _load_json(dung_data_dir / "admin" / "place-resolutions-2025.json")
    geoms_raw: dict[str, Any] = _load_json(dung_data_dir / "geo" / "place-geoms.json")

    book_places = {str(x["ma_dong"]): x for x in book_places_raw}
    book_anchors = {str(x["ma_dong"]): x for x in book_anchors_raw}
    crawl_places = {str(x["ma_ban_ghi"]): x for x in crawl_places_raw}
    geoms_by_pid = {str(x["place_id"]): x for x in geoms_raw.get("items", [])}

    nodes: list[KgNode] = [
        KgNode(
            node_id="src:dung_crawl_heritage",
            node_type=NodeType.SOURCE_DOCUMENT,
            name="Kho di tích quốc gia & địa danh tổng hợp (dung_data/crawl)",
            norm_name=normalize_vi("Kho di tích quốc gia địa danh tổng hợp"),
            confidence=0.9,
            source_layer="dung_crawl",
            properties={"kind": "heritage_gazetteer"},
        )
    ]
    # Tạo sẵn 15 SourceDocument + 15 HistoricalPeriod cho 15 tập Lịch sử Việt Nam (dùng chung với history_builder)
    for vol, (y1, y2) in VOLUME_PERIOD_SPANS.items():
        nodes.append(
            KgNode(
                node_id=f"src:book:vol_{vol:02d}",
                node_type=NodeType.SOURCE_DOCUMENT,
                name=f"Lịch sử Việt Nam — Tập {vol:02d}",
                norm_name=normalize_vi(f"Lịch sử Việt Nam Tập {vol:02d}"),
                from_year=y1,
                to_year=y2,
                confidence=1.0,
                source_layer="book_corpus",
                properties={"volume": vol},
            )
        )
        nodes.append(
            KgNode(
                node_id=f"period:vol_{vol:02d}",
                node_type=NodeType.HISTORICAL_PERIOD,
                name=f"Giai đoạn Tập {vol:02d} ({y1}–{y2})",
                norm_name=normalize_vi(f"Giai đoạn Tập {vol:02d} {y1} {y2}"),
                from_year=y1,
                to_year=y2,
                confidence=1.0,
                source_layer="book_corpus",
                properties={"volume": vol},
            )
        )

    edges: list[KgEdge] = []
    place_ids: set[str] = set()
    name_to_place_id: dict[str, str] = {}

    for item in resolutions_raw.get("items", []):
        raw_pid = str(item["place_id"])
        source = str(item.get("source") or "crawl")
        name = str(item.get("ten_dia_danh") or raw_pid)
        norm = normalize_vi(name)
        pid_node = f"place:{raw_pid}"
        place_ids.add(pid_node)

        geom = geoms_by_pid.get(raw_pid)
        pt = (geom or {}).get("point") or {}
        lat = float(pt["lat"]) if pt.get("lat") is not None else None
        lon = float(pt["lon"]) if pt.get("lon") is not None else None

        b_place = book_places.get(raw_pid)
        b_anchor = book_anchors.get(raw_pid)
        c_place = crawl_places.get(raw_pid)

        place_type = (b_place or {}).get("loai_dia_danh") or (c_place or {}).get("loai_dia_danh")
        source_layer = "dung_book" if source == "book" else "dung_crawl"

        nodes.append(
            KgNode(
                node_id=pid_node,
                node_type=NodeType.PLACE_IDENTITY,
                name=name,
                norm_name=norm,
                lat=lat,
                lon=lon,
                confidence=1.0 if item.get("reviewed_by_critic") else 0.85,
                source_layer=source_layer,
                properties={
                    "raw_place_id": raw_pid,
                    "place_type": place_type,
                    "resolution_class": item.get("resolution_class"),
                    "geom_method": (geom or {}).get("method"),
                    "geom_error_m": (geom or {}).get("error_m"),
                    "hang_di_tich": (c_place or {}).get("hang_di_tich"),
                },
            )
        )
        if norm and norm not in name_to_place_id:
            name_to_place_id[norm] = pid_node

        # PlaceName cho tên chính và tên khác (nếu có)
        aliases: list[str] = [name]
        if c_place and c_place.get("ten_khac"):
            raw_aliases = c_place["ten_khac"]
            if isinstance(raw_aliases, list):
                aliases.extend(str(a).strip() for a in raw_aliases if str(a).strip())
            elif isinstance(raw_aliases, str) and raw_aliases.strip():
                aliases.extend(x.strip() for x in re.split(r"[;,/]", raw_aliases) if x.strip())

        for alias in dict.fromkeys(aliases):
            anorm = normalize_vi(alias)
            if not anorm:
                continue
            pname_id = stable_id("pname", anorm)
            nodes.append(
                KgNode(
                    node_id=pname_id,
                    node_type=NodeType.PLACE_NAME,
                    name=alias,
                    norm_name=anorm,
                    confidence=1.0,
                    source_layer=source_layer,
                )
            )
            edges.append(
                KgEdge(
                    source_id=pid_node,
                    relation=RelationType.HAS_NAME,
                    target_id=pname_id,
                    confidence=1.0,
                )
            )
            if anorm not in name_to_place_id:
                name_to_place_id[anorm] = pid_node

        # EvidencePassage cho địa danh trích từ sách (nguon_dan)
        ev_node_id: str | None = None
        if b_place and b_place.get("nguon_dan"):
            ev_node_id = f"ev:dung:{raw_pid}"
            vol = _extract_volume_from_ma_dong(raw_pid)
            vy1, vy2 = VOLUME_PERIOD_SPANS.get(vol, (None, None)) if vol else (None, None)
            nodes.append(
                KgNode(
                    node_id=ev_node_id,
                    node_type=NodeType.EVIDENCE_PASSAGE,
                    name=f"Trích dẫn sách về {name} ({raw_pid})",
                    norm_name=normalize_vi(f"{name} {raw_pid}"),
                    from_year=vy1,
                    to_year=vy2,
                    confidence=1.0,
                    source_layer="dung_book",
                    properties={
                        "text": b_place["nguon_dan"],
                        "trang_pdf": b_place.get("trang_pdf"),
                        "trang_in": b_place.get("trang_in"),
                        "dia_chi_theo_sach": b_place.get("dia_chi_theo_sach"),
                    },
                )
            )
            if vol and 1 <= vol <= 15:
                edges.append(
                    KgEdge(
                        source_id=ev_node_id,
                        relation=RelationType.DERIVED_FROM,
                        target_id=f"src:book:vol_{vol:02d}",
                        from_year=vy1,
                        to_year=vy2,
                        confidence=1.0,
                    )
                )

        # PlaceState 1: Trạng thái theo sách gốc (nếu là địa danh sách)
        book_state_id: str | None = None
        if b_place:
            book_state_id = f"ps:{raw_pid}:book"
            vol = _extract_volume_from_ma_dong(raw_pid)
            vy1, vy2 = VOLUME_PERIOD_SPANS.get(vol, (None, None)) if vol else (None, None)
            nodes.append(
                KgNode(
                    node_id=book_state_id,
                    node_type=NodeType.PLACE_STATE,
                    name=f"{name} (theo sách gốc)",
                    norm_name=norm,
                    from_year=vy1,
                    to_year=vy2,
                    confidence=1.0,
                    source_layer="dung_book",
                    properties={
                        "regime": "historical_book",
                        "dia_chi_theo_sach": b_place.get("dia_chi_theo_sach"),
                    },
                )
            )
            edges.append(
                KgEdge(
                    source_id=pid_node,
                    relation=RelationType.HAS_STATE,
                    target_id=book_state_id,
                    from_year=vy1,
                    to_year=vy2,
                    confidence=1.0,
                )
            )
            if ev_node_id:
                edges.append(
                    KgEdge(
                        source_id=book_state_id,
                        relation=RelationType.SUPPORTED_BY,
                        target_id=ev_node_id,
                        confidence=1.0,
                    )
                )

        # PlaceState 2: Trạng thái trước 01/07/2025
        pre_unit_ids = [str(u) for u in (item.get("pre_unit_ids") or []) if str(u) in admin_res.unit_ids]
        pre_state_id: str | None = None
        if pre_unit_ids or b_anchor:
            pre_state_id = f"ps:{raw_pid}:pre25"
            nodes.append(
                KgNode(
                    node_id=pre_state_id,
                    node_type=NodeType.PLACE_STATE,
                    name=f"{name} (trước 01/07/2025)",
                    norm_name=norm,
                    to_year=2025,
                    to_date="2025-06-30",
                    confidence=0.95,
                    source_layer=source_layer,
                    properties={
                        "regime": "pre_2025_07",
                        "pre_status": item.get("pre_status"),
                    },
                )
            )
            edges.append(
                KgEdge(
                    source_id=pid_node,
                    relation=RelationType.HAS_STATE,
                    target_id=pre_state_id,
                    to_year=2025,
                    to_date="2025-06-30",
                    confidence=0.95,
                )
            )
            edges.append(
                KgEdge(
                    source_id=pre_state_id,
                    relation=RelationType.VALID_DURING,
                    target_id="period:pre_2025_07",
                    to_year=2025,
                    to_date="2025-06-30",
                    confidence=1.0,
                )
            )
            for p_uid in pre_unit_ids:
                edges.append(
                    KgEdge(
                        source_id=pre_state_id,
                        relation=RelationType.PART_OF,
                        target_id=p_uid,
                        to_year=2025,
                        to_date="2025-06-30",
                        confidence=0.95,
                    )
                )

            # Phả hệ lịch sử 1962–2021 từ `anchors-2025-pre.json`
            if b_anchor:
                for l_idx, lin in enumerate(b_anchor.get("historical_lineage") or [], start=1):
                    lin_id = f"chg:lineage:{raw_pid}:{l_idx:02d}"
                    date_txt = str(lin.get("date_or_period") or "")
                    ly1, ly2 = parse_temporal_span(date_txt)
                    chg_desc = str(lin.get("change") or "")
                    nodes.append(
                        KgNode(
                            node_id=lin_id,
                            node_type=NodeType.ADMINISTRATIVE_CHANGE,
                            name=f"Biến động {name} ({date_txt})",
                            norm_name=normalize_vi(f"{name} {date_txt}"),
                            from_year=ly1,
                            to_year=ly2,
                            confidence=0.95,
                            source_layer="dung_book",
                            properties={
                                "date_or_period": date_txt,
                                "change": chg_desc,
                                "legal_basis": lin.get("legal_basis"),
                            },
                        )
                    )
                    edges.append(
                        KgEdge(
                            source_id=pre_state_id,
                            relation=RelationType.CHANGED_BY,
                            target_id=lin_id,
                            from_year=ly1,
                            to_year=ly2,
                            confidence=0.95,
                        )
                    )

        # PlaceState 3: Trạng thái sau 01/07/2025 + MappingAssertion
        targets = item.get("targets") or []
        valid_targets = [t for t in targets if t.get("unit_id") in admin_res.unit_ids]
        post_state_id: str | None = None
        if valid_targets:
            post_state_id = f"ps:{raw_pid}:post25"
            avg_conf = round(
                sum(float(t.get("confidence") or 0.9) for t in valid_targets) / len(valid_targets),
                3,
            )
            nodes.append(
                KgNode(
                    node_id=post_state_id,
                    node_type=NodeType.PLACE_STATE,
                    name=f"{name} (sau 01/07/2025)",
                    norm_name=norm,
                    from_year=2025,
                    from_date="2025-07-01",
                    confidence=avg_conf,
                    source_layer=source_layer,
                    properties={
                        "regime": "post_2025_07",
                        "resolution_class": item.get("resolution_class"),
                    },
                )
            )
            edges.append(
                KgEdge(
                    source_id=pid_node,
                    relation=RelationType.HAS_STATE,
                    target_id=post_state_id,
                    from_year=2025,
                    from_date="2025-07-01",
                    confidence=avg_conf,
                )
            )
            edges.append(
                KgEdge(
                    source_id=post_state_id,
                    relation=RelationType.VALID_DURING,
                    target_id="period:post_2025_07",
                    from_year=2025,
                    from_date="2025-07-01",
                    confidence=1.0,
                )
            )

            anchor_origin = pre_state_id or book_state_id or pid_node
            for t in valid_targets:
                t_uid = str(t["unit_id"])
                t_conf = float(t.get("confidence") or 0.9)
                edges.append(
                    KgEdge(
                        source_id=post_state_id,
                        relation=RelationType.PART_OF,
                        target_id=t_uid,
                        from_year=2025,
                        from_date="2025-07-01",
                        confidence=t_conf,
                    )
                )
                edges.append(
                    KgEdge(
                        source_id=anchor_origin,
                        relation=RelationType.CORRESPONDS_TO,
                        target_id=t_uid,
                        from_year=2025,
                        from_date="2025-07-01",
                        confidence=t_conf,
                        properties={
                            "method": t.get("method"),
                            "legal_basis": t.get("legal_basis"),
                            "boundary_margin_m": t.get("boundary_margin_m"),
                        },
                    )
                )
                for chg_id in t.get("via_change_ids") or []:
                    if str(chg_id) in admin_res.change_ids:
                        edges.append(
                            KgEdge(
                                source_id=post_state_id,
                                relation=RelationType.CHANGED_BY,
                                target_id=str(chg_id),
                                from_year=2025,
                                from_date="2025-07-01",
                                confidence=t_conf,
                            )
                        )

            # Nút MappingAssertion chuẩn theo `main.tex`
            ma_id = f"ma:{raw_pid}"
            nodes.append(
                KgNode(
                    node_id=ma_id,
                    node_type=NodeType.MAPPING_ASSERTION,
                    name=f"Ánh xạ 2025: {name} -> {', '.join(str(t.get('name')) for t in valid_targets)}",
                    norm_name=norm,
                    from_year=2025,
                    from_date="2025-07-01",
                    confidence=avg_conf,
                    source_layer=source_layer,
                    properties={
                        "resolution_class": item.get("resolution_class"),
                        "reviewed_by_critic": bool(item.get("reviewed_by_critic")),
                        "gis_check": item.get("gis_check"),
                    },
                )
            )
            edges.append(
                KgEdge(
                    source_id=ma_id,
                    relation=RelationType.DERIVED_FROM,
                    target_id=pid_node,
                    confidence=avg_conf,
                )
            )
            for t in valid_targets:
                edges.append(
                    KgEdge(
                        source_id=ma_id,
                        relation=RelationType.CORRESPONDS_TO,
                        target_id=str(t["unit_id"]),
                        from_year=2025,
                        from_date="2025-07-01",
                        confidence=float(t.get("confidence") or 0.9),
                    )
                )
            if ev_node_id:
                edges.append(
                    KgEdge(
                        source_id=ma_id,
                        relation=RelationType.SUPPORTED_BY,
                        target_id=ev_node_id,
                        confidence=1.0,
                    )
                )
            elif source == "crawl":
                edges.append(
                    KgEdge(
                        source_id=ma_id,
                        relation=RelationType.SUPPORTED_BY,
                        target_id="src:dung_crawl_heritage",
                        confidence=0.9,
                    )
                )

    db.upsert_nodes(nodes)
    db.insert_edges(edges)

    return PlaceLayerResult(
        place_ids=place_ids,
        name_to_place_id=name_to_place_id,
        node_count=len(nodes),
        edge_count=len(edges),
    )
