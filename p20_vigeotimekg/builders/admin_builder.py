"""Builder tầng Hành chính 2025: nạp ĐVHC trước/sau 01/07/2025, biến động sáp nhập và văn bản pháp lý từ `dung_data`."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from config import DUNG_DATA_DIR

from p20_vigeotimekg.database import KgDatabase
from p20_vigeotimekg.models import KgEdge, KgNode, NodeType, RelationType
from p20_vigeotimekg.text_utils import normalize_vi, parse_year_from_iso, strip_admin_prefix

LEVEL_PRIORITY: dict[str, int] = {
    "provincial": 0,
    "district": 1,
    "commune": 2,
}


@dataclass
class AdminLayerResult:
    """Kết quả thống kê và chỉ mục tra cứu nhanh `AdministrativeUnit` trả về sau khi nạp tầng hành chính."""

    unit_ids: set[str]
    change_ids: set[str]
    legal_source_ids: set[str]
    name_to_units: dict[str, list[dict[str, Any]]]
    node_count: int
    edge_count: int


def _load_json(path: Path) -> Any:
    """Đọc tệp JSON UTF-8 từ đường dẫn `path`.

    Nơi dùng: Gọi nội bộ trong `build_admin_layer()`.
    """
    return json.loads(path.read_text(encoding="utf-8"))


def build_admin_layer(
    db: KgDatabase,
    dung_data_dir: Path = DUNG_DATA_DIR,
) -> AdminLayerResult:
    """Nạp toàn bộ tầng Hành chính Việt Nam 2025 (pre/post units, changes, legal sources) vào `vigeotimekg.db`.

    Mục đích: Tạo xương sống `AdministrativeUnit` (14,149), `AdministrativeChange` (4,051), `SourceDocument` (38)
    cùng các cạnh `partOf`, `validDuring`, `changedBy`, `successorOf`, `supportedBy`.
    Nơi dùng: Gọi đầu tiên trong `entrypoint/build_vigeotimekg.py`.
    """
    admin_dir = dung_data_dir / "admin"
    legal_docs: list[dict[str, Any]] = _load_json(admin_dir / "legal-sources-2025.json")
    units_pre: list[dict[str, Any]] = _load_json(admin_dir / "units-2025-pre.json")
    units_post: list[dict[str, Any]] = _load_json(admin_dir / "units-2025-post.json")
    changes_2025: list[dict[str, Any]] = _load_json(admin_dir / "changes-2025-07.json")

    nodes: list[KgNode] = [
        KgNode(
            node_id="period:pre_2025_07",
            node_type=NodeType.HISTORICAL_PERIOD,
            name="Thời kỳ hành chính 3 cấp trước 01/07/2025",
            norm_name=normalize_vi("Thời kỳ hành chính 3 cấp trước 01/07/2025"),
            to_year=2025,
            to_date="2025-06-30",
            confidence=1.0,
            source_layer="dung_admin",
            properties={"regime": "pre_2025_07"},
        ),
        KgNode(
            node_id="period:post_2025_07",
            node_type=NodeType.HISTORICAL_PERIOD,
            name="Thời kỳ hành chính 2 cấp sau 01/07/2025",
            norm_name=normalize_vi("Thời kỳ hành chính 2 cấp sau 01/07/2025"),
            from_year=2025,
            from_date="2025-07-01",
            confidence=1.0,
            source_layer="dung_admin",
            properties={"regime": "post_2025_07"},
        ),
    ]
    edges: list[KgEdge] = []

    legal_source_ids: set[str] = set()
    for doc in legal_docs:
        doc_id = str(doc["id"])
        legal_source_ids.add(doc_id)
        eff_date = doc.get("effective_date")
        eff_year = parse_year_from_iso(eff_date) or parse_year_from_iso(doc.get("issued_date"))
        nodes.append(
            KgNode(
                node_id=doc_id,
                node_type=NodeType.SOURCE_DOCUMENT,
                name=str(doc.get("title") or doc.get("doc_number") or doc_id),
                norm_name=normalize_vi(doc.get("title") or doc.get("doc_number") or doc_id),
                from_year=eff_year,
                to_year=eff_year,
                from_date=eff_date,
                confidence=1.0,
                source_layer="dung_admin",
                properties={
                    "doc_number": doc.get("doc_number"),
                    "issuer": doc.get("issuer"),
                    "issued_date": doc.get("issued_date"),
                    "scope_province_name": doc.get("scope_province_name"),
                    "url": doc.get("url"),
                },
            )
        )

    unit_ids: set[str] = set()
    name_to_units: dict[str, list[dict[str, Any]]] = defaultdict(list)

    all_units = units_pre + units_post
    for u in all_units:
        uid = str(u["id"])
        unit_ids.add(uid)
        name = str(u["name"])
        norm = str(u.get("norm") or normalize_vi(name))
        regime = str(u.get("regime") or ("pre_2025_07" if uid.startswith("au:pre25:") else "post_2025_07"))
        level = str(u.get("level") or "")
        from_date = u.get("from_date")
        to_date = u.get("to_date")
        nodes.append(
            KgNode(
                node_id=uid,
                node_type=NodeType.ADMINISTRATIVE_UNIT,
                name=name,
                norm_name=norm,
                from_year=parse_year_from_iso(from_date),
                to_year=parse_year_from_iso(to_date),
                from_date=from_date,
                to_date=to_date,
                confidence=1.0,
                source_layer="dung_admin",
                properties={
                    "gso_code": u.get("gso_code"),
                    "level": level,
                    "unit_type": u.get("unit_type"),
                    "regime": regime,
                    "province_name": u.get("province_name"),
                    "province_gso_code": u.get("province_gso_code"),
                    "is_current": bool(u.get("is_current")),
                },
            )
        )

        # Chỉ mục tra cứu theo cả tên đầy đủ và tên bỏ tiền tố (tỉnh/huyện/xã)
        entry = {"unit_id": uid, "level": level, "regime": regime, "priority": LEVEL_PRIORITY.get(level, 9)}
        name_to_units[norm].append(entry)
        stripped = strip_admin_prefix(norm)
        if stripped and stripped != norm:
            name_to_units[stripped].append(entry)

    # Sắp xếp chỉ mục: ưu tiên cấp cao hơn (provincial > district > commune) và pre_2025_07 cho sách sử
    for entries in name_to_units.values():
        entries.sort(key=lambda e: (e["priority"], 0 if e["regime"] == "pre_2025_07" else 1, e["unit_id"]))

    # Tạo cạnh `partOf` (cây phân cấp hành chính) và `validDuring`
    for u in all_units:
        uid = str(u["id"])
        parent_id = u.get("parent_id")
        regime = str(u.get("regime") or ("pre_2025_07" if uid.startswith("au:pre25:") else "post_2025_07"))
        period_id = "period:pre_2025_07" if regime == "pre_2025_07" else "period:post_2025_07"
        from_date = u.get("from_date")
        to_date = u.get("to_date")
        edges.append(
            KgEdge(
                source_id=uid,
                relation=RelationType.VALID_DURING,
                target_id=period_id,
                from_year=parse_year_from_iso(from_date),
                to_year=parse_year_from_iso(to_date),
                from_date=from_date,
                to_date=to_date,
                confidence=1.0,
            )
        )
        if parent_id and str(parent_id) in unit_ids:
            edges.append(
                KgEdge(
                    source_id=uid,
                    relation=RelationType.PART_OF,
                    target_id=str(parent_id),
                    from_year=parse_year_from_iso(from_date),
                    to_year=parse_year_from_iso(to_date),
                    from_date=from_date,
                    to_date=to_date,
                    confidence=1.0,
                )
            )

    # Nạp 4,051 sự kiện biến động hành chính 01/07/2025
    change_ids: set[str] = set()
    for chg in changes_2025:
        cid = str(chg["id"])
        change_ids.add(cid)
        chg_date = chg.get("date") or "2025-07-01"
        chg_year = int(chg.get("year") or 2025)
        kind = str(chg.get("kind") or "change")
        legal_basis = chg.get("legal_basis")
        legal_src_id = chg.get("legal_source_id")
        from_units = chg.get("from_units") or []
        to_units = chg.get("to_units") or []

        from_names = [str(x.get("name") or "") for x in from_units if x.get("name")]
        to_names = [str(x.get("name") or "") for x in to_units if x.get("name")]
        label = f"{kind} ({chg_date}): {', '.join(from_names[:3])} -> {', '.join(to_names[:2])}"
        nodes.append(
            KgNode(
                node_id=cid,
                node_type=NodeType.ADMINISTRATIVE_CHANGE,
                name=label,
                norm_name=normalize_vi(label),
                from_year=chg_year,
                to_year=chg_year,
                from_date=chg_date,
                confidence=1.0,
                source_layer="dung_admin",
                properties={
                    "level": chg.get("level"),
                    "kind": kind,
                    "unchanged_boundary": bool(chg.get("unchanged_boundary")),
                    "legal_basis": legal_basis,
                    "note": chg.get("note"),
                },
            )
        )

        if legal_src_id and str(legal_src_id) in legal_source_ids:
            edges.append(
                KgEdge(
                    source_id=cid,
                    relation=RelationType.SUPPORTED_BY,
                    target_id=str(legal_src_id),
                    from_year=chg_year,
                    to_year=chg_year,
                    from_date=chg_date,
                    confidence=1.0,
                )
            )

        valid_from_ids = [str(x["unit_id"]) for x in from_units if x.get("unit_id") in unit_ids]
        valid_to_ids = [str(x["unit_id"]) for x in to_units if x.get("unit_id") in unit_ids]

        for f_uid in valid_from_ids:
            edges.append(
                KgEdge(
                    source_id=f_uid,
                    relation=RelationType.CHANGED_BY,
                    target_id=cid,
                    from_year=chg_year,
                    to_year=chg_year,
                    from_date=chg_date,
                    confidence=1.0,
                )
            )
        for t_uid in valid_to_ids:
            for f_uid in valid_from_ids:
                edges.append(
                    KgEdge(
                        source_id=t_uid,
                        relation=RelationType.SUCCESSOR_OF,
                        target_id=f_uid,
                        from_year=chg_year,
                        to_year=chg_year,
                        from_date=chg_date,
                        confidence=1.0,
                        evidence_id=cid,
                        properties={
                            "kind": kind,
                            "unchanged_boundary": bool(chg.get("unchanged_boundary")),
                            "legal_basis": legal_basis,
                        },
                    )
                )

    db.upsert_nodes(nodes)
    db.insert_edges(edges)

    return AdminLayerResult(
        unit_ids=unit_ids,
        change_ids=change_ids,
        legal_source_ids=legal_source_ids,
        name_to_units=dict(name_to_units),
        node_count=len(nodes),
        edge_count=len(edges),
    )
