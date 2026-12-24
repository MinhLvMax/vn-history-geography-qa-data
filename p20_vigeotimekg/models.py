"""Các Enum và Entity cốt lõi của đồ thị không–thời gian ViGeoTimeKG (10 class & 10 quan hệ theo `main.tex`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class NodeType(StrEnum):
    """10 lớp nút chuẩn hóa theo mục *Graph schema* trong bài báo `main.tex`."""

    PLACE_IDENTITY = "PlaceIdentity"
    PLACE_STATE = "PlaceState"
    PLACE_NAME = "PlaceName"
    ADMINISTRATIVE_UNIT = "AdministrativeUnit"
    ADMINISTRATIVE_CHANGE = "AdministrativeChange"
    HISTORICAL_EVENT = "HistoricalEvent"
    HISTORICAL_PERIOD = "HistoricalPeriod"
    SOURCE_DOCUMENT = "SourceDocument"
    EVIDENCE_PASSAGE = "EvidencePassage"
    MAPPING_ASSERTION = "MappingAssertion"


class RelationType(StrEnum):
    """10 loại quan hệ chuẩn hóa theo mục *Graph schema* trong bài báo `main.tex`."""

    HAS_STATE = "hasState"
    HAS_NAME = "hasName"
    PART_OF = "partOf"
    VALID_DURING = "validDuring"
    OCCURRED_AT = "occurredAt"
    CHANGED_BY = "changedBy"
    SUCCESSOR_OF = "successorOf"
    CORRESPONDS_TO = "correspondsTo"
    SUPPORTED_BY = "supportedBy"
    DERIVED_FROM = "derivedFrom"


@dataclass
class KgNode:
    """Một nút (thực thể) trong bảng `kg_node` của `vigeotimekg.db`."""

    node_id: str
    node_type: NodeType
    name: str
    norm_name: str
    source_layer: str
    from_year: int | None = None
    to_year: int | None = None
    from_date: str | None = None
    to_date: str | None = None
    lat: float | None = None
    lon: float | None = None
    confidence: float | None = None
    properties: dict[str, Any] = field(default_factory=dict)


@dataclass
class KgEdge:
    """Một cạnh có hướng trong bảng `kg_edge` của `vigeotimekg.db`."""

    source_id: str
    relation: RelationType
    target_id: str
    from_year: int | None = None
    to_year: int | None = None
    from_date: str | None = None
    to_date: str | None = None
    confidence: float | None = None
    evidence_id: str | None = None
    properties: dict[str, Any] = field(default_factory=dict)
