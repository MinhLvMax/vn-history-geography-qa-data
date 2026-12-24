"""Builder tầng Lịch sử 15 tập: nạp 9,052 trang sách, sự kiện lịch sử và liên kết địa danh từ `vn_history_geography.db`."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import sqlite3
from typing import Any

from config import DB_PATH

from p20_vigeotimekg.builders.admin_builder import AdminLayerResult
from p20_vigeotimekg.builders.place_builder import PlaceLayerResult
from p20_vigeotimekg.database import KgDatabase
from p20_vigeotimekg.models import KgEdge, KgNode, NodeType, RelationType
from p20_vigeotimekg.text_utils import (
    VOLUME_PERIOD_SPANS,
    normalize_vi,
    parse_temporal_span,
    stable_id,
    strip_admin_prefix,
)

_TIME_META_KEYS: tuple[str, ...] = ("time", "year", "period", "thoi_gian", "date", "reign")


@dataclass
class HistoryLayerResult:
    """Kết quả thống kê sau khi nạp tầng lịch sử 15 tập và liên kết với tầng địa danh/hành chính."""

    evidence_pages: int
    events_created: int
    linked_to_dung_place: int
    linked_to_dung_admin: int
    created_book_place: int
    edges_created: int


def _extract_time_from_meta(meta: dict[str, Any] | None) -> tuple[int | None, int | None]:
    """Đọc các khóa thời gian (`time`, `year`, `period`, `thoi_gian`, `date`, `reign`) từ `metadata` nút/cạnh.

    Nơi dùng: Gọi nội bộ trong `build_history_layer()` để không bỏ sót năm nằm trong thuộc tính cạnh/nút.
    """
    if not isinstance(meta, dict):
        return None, None
    for key in _TIME_META_KEYS:
        val = meta.get(key)
        if val:
            y1, y2 = parse_temporal_span(str(val))
            if y1 is not None or y2 is not None:
                return y1, y2
    return None, None


def _resolve_location_id(
    raw_name: str,
    admin_res: AdminLayerResult,
    place_res: PlaceLayerResult,
    book_places_created: dict[str, KgNode],
    extra_nodes: list[KgNode],
    extra_edges: list[KgEdge],
    meta: dict[str, Any] | None,
    counters: dict[str, int],
) -> str | None:
    """Liên kết một tên `Location` từ sách sử theo 3 tầng: PlaceIdentity anh Dũng → AdministrativeUnit → PlaceIdentity sách.

    Nơi dùng: Gọi cho mọi thực thể loại `Location` trong các cạnh `DIEN_RA_TAI` và `THUOC_VE`.
    """
    norm = normalize_vi(raw_name)
    if not norm or len(norm) < 2:
        return None

    # Tầng 1: Khớp trực tiếp 525 PlaceIdentity tinh hoa của anh Dũng
    if norm in place_res.name_to_place_id:
        counters["linked_place"] += 1
        return place_res.name_to_place_id[norm]

    # Tầng 2: Khớp 14,149 AdministrativeUnit (ưu tiên tỉnh > huyện > xã, ưu tiên pre_2025_07)
    stripped = strip_admin_prefix(norm)
    for key in (norm, stripped):
        if key and key in admin_res.name_to_units:
            counters["linked_admin"] += 1
            return admin_res.name_to_units[key][0]["unit_id"]

    # Tầng 3: Giữ lại thành nút PlaceIdentity từ sách sử 15 tập (không mất địa danh cổ)
    pid = stable_id("place:book", norm)
    if pid not in book_places_created:
        node = KgNode(
            node_id=pid,
            node_type=NodeType.PLACE_IDENTITY,
            name=raw_name.strip(),
            norm_name=norm,
            confidence=0.8,
            source_layer="book_kg",
        )
        book_places_created[pid] = node
        extra_nodes.append(node)
        counters["new_book_place"] += 1

        pname_id = stable_id("pname", norm)
        extra_nodes.append(
            KgNode(
                node_id=pname_id,
                node_type=NodeType.PLACE_NAME,
                name=raw_name.strip(),
                norm_name=norm,
                confidence=0.8,
                source_layer="book_kg",
            )
        )
        extra_edges.append(
            KgEdge(source_id=pid, relation=RelationType.HAS_NAME, target_id=pname_id, confidence=0.8)
        )

    # Nếu nút trong graph_extraction có thuộc tính `alias`, gắn thêm `PlaceName`
    if isinstance(meta, dict) and meta.get("alias"):
        alias_str = str(meta["alias"]).strip()
        anorm = normalize_vi(alias_str)
        if anorm and anorm != norm:
            ap_id = stable_id("pname", anorm)
            extra_nodes.append(
                KgNode(
                    node_id=ap_id,
                    node_type=NodeType.PLACE_NAME,
                    name=alias_str,
                    norm_name=anorm,
                    confidence=0.75,
                    source_layer="book_kg",
                )
            )
            extra_edges.append(
                KgEdge(source_id=pid, relation=RelationType.HAS_NAME, target_id=ap_id, confidence=0.75)
            )
    return pid


def build_history_layer(
    db: KgDatabase,
    admin_res: AdminLayerResult,
    place_res: PlaceLayerResult,
    source_db_path: Path = DB_PATH,
) -> HistoryLayerResult:
    """Đọc 9,052 trang & 112,764 cạnh `graph_extraction` từ `vn_history_geography.db` rồi nạp vào `vigeotimekg.db`.

    Mục đích: Tạo `EvidencePassage` (9,052 trang), `HistoricalEvent`, `PlaceIdentity` lịch sử từ sách,
    và các cạnh `occurredAt`, `validDuring`, `partOf`, `hasName`, `supportedBy`, `derivedFrom`.
    Nơi dùng: Gọi thứ ba trong `entrypoint/build_vigeotimekg.py` (sau `admin_builder` và `place_builder`).
    """
    src_conn = sqlite3.connect(f"file:{source_db_path.as_posix()}?mode=ro", uri=True)
    src_conn.row_factory = sqlite3.Row

    nodes: list[KgNode] = []
    edges: list[KgEdge] = []
    book_places_created: dict[str, KgNode] = {}
    events_created: set[str] = set()
    counters = {"linked_place": 0, "linked_admin": 0, "new_book_place": 0}
    evidence_pages = 0

    try:
        rows = src_conn.execute(
            "SELECT page_id, page_metadata, text, graph_extraction FROM page ORDER BY page_id"
        ).fetchall()
    finally:
        src_conn.close()

    for row in rows:
        page_id = str(row["page_id"])
        ev_id = f"ev:page:{page_id}"
        evidence_pages += 1

        meta: dict[str, Any] = {}
        if row["page_metadata"]:
            try:
                meta = json.loads(row["page_metadata"])
            except (TypeError, ValueError):
                meta = {}
        vol = int(meta.get("volume") or 0)
        page_num = meta.get("page_number")
        vy1, vy2 = VOLUME_PERIOD_SPANS.get(vol, (None, None))

        nodes.append(
            KgNode(
                node_id=ev_id,
                node_type=NodeType.EVIDENCE_PASSAGE,
                name=f"Tập {vol:02d}, trang {page_num} ({page_id})" if vol else page_id,
                norm_name=normalize_vi(page_id),
                from_year=vy1,
                to_year=vy2,
                confidence=1.0,
                source_layer="book_corpus",
                properties={
                    "page_id": page_id,
                    "volume": vol,
                    "page_number": page_num,
                    "period": meta.get("period"),
                    "text_length": len(row["text"] or ""),
                },
            )
        )
        if 1 <= vol <= 15:
            edges.append(
                KgEdge(
                    source_id=ev_id,
                    relation=RelationType.DERIVED_FROM,
                    target_id=f"src:book:vol_{vol:02d}",
                    from_year=vy1,
                    to_year=vy2,
                    confidence=1.0,
                )
            )
            edges.append(
                KgEdge(
                    source_id=ev_id,
                    relation=RelationType.VALID_DURING,
                    target_id=f"period:vol_{vol:02d}",
                    from_year=vy1,
                    to_year=vy2,
                    confidence=1.0,
                )
            )

        raw_ge = row["graph_extraction"]
        if not raw_ge:
            continue
        try:
            ge = json.loads(raw_ge)
        except (TypeError, ValueError):
            continue
        rels = ge.get("relations") or []
        if not rels:
            continue

        # Lượt 1 trên trang: gom mốc năm từ các cạnh `DIEN_RA_VAO` của từng sự kiện
        event_time_on_page: dict[str, tuple[int | None, int | None]] = {}
        for r in rels:
            if r.get("relation_name") != "DIEN_RA_VAO":
                continue
            dom = r.get("domain") or {}
            rng = r.get("range") or {}
            ev_name = (dom.get("name") or "").strip()
            t_name = (rng.get("name") or "").strip()
            if not ev_name or not t_name:
                continue
            y1, y2 = parse_temporal_span(t_name)
            if y1 is None and y2 is None:
                y1, y2 = _extract_time_from_meta(r.get("metadata"))
            if y1 is not None or y2 is not None:
                event_time_on_page[normalize_vi(ev_name)] = (y1, y2)

        # Lượt 2 trên trang: chuyển `DIEN_RA_TAI` -> `occurredAt` và `THUOC_VE` (Location->Location) -> `partOf`
        for r in rels:
            rname = r.get("relation_name")
            dom = r.get("domain") or {}
            rng = r.get("range") or {}
            rmeta = r.get("metadata") if isinstance(r.get("metadata"), dict) else {}
            ev_quote = str(r.get("evidence") or "")[:400]

            if rname == "DIEN_RA_TAI" and dom.get("type") == "Event" and rng.get("type") == "Location":
                ev_name = str(dom.get("name") or "").strip()
                loc_name = str(rng.get("name") or "").strip()
                ev_norm = normalize_vi(ev_name)
                if not ev_norm or len(ev_norm) < 2:
                    continue

                loc_id = _resolve_location_id(
                    raw_name=loc_name,
                    admin_res=admin_res,
                    place_res=place_res,
                    book_places_created=book_places_created,
                    extra_nodes=nodes,
                    extra_edges=edges,
                    meta=rng.get("metadata"),
                    counters=counters,
                )
                if not loc_id:
                    continue

                # Trích xuất năm theo 4 tầng ưu tiên: DIEN_RA_VAO -> edge.metadata -> node.metadata -> tập sách
                ey1, ey2 = event_time_on_page.get(ev_norm, (None, None))
                time_source = "dien_ra_vao" if (ey1 is not None or ey2 is not None) else ""
                if ey1 is None and ey2 is None:
                    ey1, ey2 = _extract_time_from_meta(rmeta)
                    if ey1 is not None or ey2 is not None:
                        time_source = "edge_metadata"
                if ey1 is None and ey2 is None:
                    ey1, ey2 = _extract_time_from_meta(dom.get("metadata"))
                    if ey1 is not None or ey2 is not None:
                        time_source = "node_metadata"
                if ey1 is None and ey2 is None:
                    ey1, ey2 = vy1, vy2
                    time_source = "volume_fallback"

                evt_id = stable_id("evt", f"{ev_norm}|{ey1}|{ey2}")
                if evt_id not in events_created:
                    events_created.add(evt_id)
                    nodes.append(
                        KgNode(
                            node_id=evt_id,
                            node_type=NodeType.HISTORICAL_EVENT,
                            name=ev_name,
                            norm_name=ev_norm,
                            from_year=ey1,
                            to_year=ey2,
                            confidence=0.85,
                            source_layer="book_kg",
                            properties={
                                "description": dom.get("description"),
                                "time_source": time_source,
                            },
                        )
                    )
                    if 1 <= vol <= 15:
                        edges.append(
                            KgEdge(
                                source_id=evt_id,
                                relation=RelationType.VALID_DURING,
                                target_id=f"period:vol_{vol:02d}",
                                from_year=ey1,
                                to_year=ey2,
                                confidence=0.85,
                            )
                        )

                edges.append(
                    KgEdge(
                        source_id=evt_id,
                        relation=RelationType.OCCURRED_AT,
                        target_id=loc_id,
                        from_year=ey1,
                        to_year=ey2,
                        confidence=0.85,
                        evidence_id=ev_id,
                        properties={"quote": ev_quote},
                    )
                )
                edges.append(
                    KgEdge(
                        source_id=evt_id,
                        relation=RelationType.SUPPORTED_BY,
                        target_id=ev_id,
                        from_year=ey1,
                        to_year=ey2,
                        confidence=0.85,
                        evidence_id=ev_id,
                    )
                )

            elif rname == "THUOC_VE" and dom.get("type") == "Location" and rng.get("type") == "Location":
                src_loc = _resolve_location_id(
                    raw_name=str(dom.get("name") or ""),
                    admin_res=admin_res,
                    place_res=place_res,
                    book_places_created=book_places_created,
                    extra_nodes=nodes,
                    extra_edges=edges,
                    meta=dom.get("metadata"),
                    counters=counters,
                )
                dst_loc = _resolve_location_id(
                    raw_name=str(rng.get("name") or ""),
                    admin_res=admin_res,
                    place_res=place_res,
                    book_places_created=book_places_created,
                    extra_nodes=nodes,
                    extra_edges=edges,
                    meta=rng.get("metadata"),
                    counters=counters,
                )
                if src_loc and dst_loc and src_loc != dst_loc:
                    ry1, ry2 = _extract_time_from_meta(rmeta)
                    if ry1 is None and ry2 is None:
                        ry1, ry2 = vy1, vy2
                    edges.append(
                        KgEdge(
                            source_id=src_loc,
                            relation=RelationType.PART_OF,
                            target_id=dst_loc,
                            from_year=ry1,
                            to_year=ry2,
                            confidence=0.8,
                            evidence_id=ev_id,
                            properties={"quote": ev_quote},
                        )
                    )

    db.upsert_nodes(nodes)
    db.insert_edges(edges)

    return HistoryLayerResult(
        evidence_pages=evidence_pages,
        events_created=len(events_created),
        linked_to_dung_place=counters["linked_place"],
        linked_to_dung_admin=counters["linked_admin"],
        created_book_place=counters["new_book_place"],
        edges_created=len(edges),
    )
