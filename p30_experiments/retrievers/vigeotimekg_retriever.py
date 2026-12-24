"""Adapter truy xuất ViGeoTimeKG (`ViGeoTimeKgRetriever`) triển khai đầy đủ 3 thuật toán trong `main.tex`.

Gồm:
  1. Liên kết địa danh lịch sử–hiện đại $L(m, p_j)$ (Eq. 5).
  2. Mở rộng đồ thị đa bước theo ý định câu hỏi (*Query-Aware Multi-Step Expansion*, Sec. 4.3),
     bao gồm bắc cầu từ thực thể trong trang sách sang tầng sáp nhập 2025 (`successorOf` / `correspondsTo`).
  3. Xếp hạng bằng chứng 5 thành phần $R(x|q) = w_s S_{sem} + w_t S_{temp} + w_g S_{graph} + w_a S_{admin} + w_p S_{prov}$ (Eq. 6–7).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sqlite3
import sys
import time
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import VIGEOTIMEKG_DB_PATH
from p20_vigeotimekg.text_utils import normalize_vi, parse_temporal_span, strip_admin_prefix
from p30_experiments.ports import RetrievalResult, RetrievedEvidence, RetrieverPort
from p30_experiments.retrievers.bm25_retriever import Bm25Retriever
from p30_experiments.retrievers.corpus_store import CorpusStore
from p30_experiments.retrievers.reranker import CrossEncoderReranker

_KEYWORDS_2025: tuple[str, ...] = (
    "2025",
    "202/2025",
    "sap nhap",
    "hop nhat",
    "nay thuoc",
    "hien nay",
    "hien tai",
    "sau sap xep",
    "tinh moi",
    "don vi hanh chinh moi",
    "nghi quyet 202",
)
_KEYWORDS_NAME_EVO: tuple[str, ...] = (
    "ten nom",
    "ten cu",
    "doi ten",
    "phien am",
    "con goi la",
    "ten goi",
)


@dataclass
class RankingWeights:
    """Bộ 5 trọng số của công thức $R(x|q)$ trong `main.tex` (đã tinh chỉnh grid search trên tập `dev`, N=104)."""

    w_sem: float = 0.60
    w_temp: float = 0.10
    w_graph: float = 0.15
    w_admin: float = 0.08
    w_prov: float = 0.07


def compute_temporal_compatibility(
    ev_from: int | None,
    ev_to: int | None,
    q_from: int | None,
    q_to: int | None,
    decay_sigma: float = 50.0,
) -> float:
    """Tính độ tương thích thời gian $S_{temp}(x, \\tau_q) \\in [0, 1]$ theo công thức Interval IoU (Eq. 7) kèm suy giảm khoảng cách.

    Nơi dùng: Gọi trong `ViGeoTimeKgRetriever.retrieve()` để tính thành phần $S_{temp}$ cho từng bằng chứng ứng viên.
    """
    if q_from is None and q_to is None:
        return 0.5
    if ev_from is None and ev_to is None:
        return 0.3

    qf = q_from if q_from is not None else q_to
    qt = q_to if q_to is not None else q_from
    ef = ev_from if ev_from is not None else ev_to
    et = ev_to if ev_to is not None else ev_from
    assert qf is not None and qt is not None and ef is not None and et is not None

    if qf > qt:
        qf, qt = qt, qf
    if ef > et:
        ef, et = et, ef

    # Trường hợp câu hỏi là 1 năm điểm (qf == qt)
    if qf == qt:
        if ef <= qf <= et:
            return 1.0
        dist = min(abs(qf - ef), abs(qf - et))
        return round(math.exp(-dist / decay_sigma), 4)

    # Trường hợp câu hỏi là khoảng năm [qf, qt]: dùng Interval IoU
    inter_start = max(qf, ef)
    inter_end = min(qt, et)
    if inter_end >= inter_start:
        inter_len = (inter_end - inter_start) + 1.0
        union_len = (max(qt, et) - min(qf, ef)) + 1.0
        return round(inter_len / (union_len + 1e-6), 4)

    dist = min(abs(qf - et), abs(ef - qt))
    return round(0.4 * math.exp(-dist / decay_sigma), 4)


class ViGeoTimeKgRetriever(RetrieverPort):
    """Bộ truy xuất không–thời gian đầy đủ **ViGeoTimeKG** theo đúng kiến trúc 6 bước trong `main.tex`."""

    def __init__(
        self,
        corpus: CorpusStore | None = None,
        bm25_retriever: Bm25Retriever | None = None,
        dense_retriever: RetrieverPort | None = None,
        reranker: CrossEncoderReranker | None = None,
        rerank_candidates: int = 15,
        kg_db_path: Path = VIGEOTIMEKG_DB_PATH,
        weights: RankingWeights | None = None,
        use_multi_step_2025: bool = True,
        use_graph_expansion: bool = True,
        retriever_name: str = "vigeotimekg",
    ) -> None:
        """Nạp toàn bộ chỉ mục đồ thị `vigeotimekg.db` vào bộ nhớ để chạy truy xuất không–thời gian siêu nhanh.

        Mục đích: Triển khai đầy đủ `ViGeoTimeKG` và hỗ trợ bật/tắt từng thành phần (`weights`, `use_multi_step_2025`, `use_graph_expansion`, `reranker`)
        để chạy nghiên cứu Ablation Study trong `main.tex`.
        Nơi dùng: Chế độ chính (`vigeotimekg_full` & các cấu hình ablation) trong `p30_experiments/`.
        """
        self._corpus = corpus or CorpusStore()
        self._bm25 = bm25_retriever or Bm25Retriever(corpus=self._corpus)
        self._dense = dense_retriever
        self._reranker = reranker
        self._rerank_candidates = rerank_candidates
        self._kg_db_path = Path(kg_db_path)
        self._weights = weights or RankingWeights()
        self._use_multi_step_2025 = use_multi_step_2025
        self._use_graph_expansion = use_graph_expansion
        self._name = retriever_name

        self._nodes: dict[str, dict[str, Any]] = {}
        self._out_edges: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self._in_edges: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self._name_to_nodes: dict[str, list[str]] = defaultdict(list)
        self._pre_prov_norm_to_id: dict[str, str] = {}
        self._pre_prov_to_change_doc: dict[str, tuple[str, str]] = {}
        self._load_graph()

    @property
    def name(self) -> str:
        """Tên định danh chế độ truy xuất ViGeoTimeKG."""
        return self._name

    def _load_graph(self) -> None:
        """Nạp bảng `kg_node` và `kg_edge` từ `00_data/vigeotimekg.db` và dựng các chỉ mục tra cứu nhanh.

        Nơi dùng: Gọi một lần trong `__init__()`.
        """
        conn = sqlite3.connect(f"file:{self._kg_db_path.as_posix()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            for r in conn.execute("SELECT * FROM kg_node"):
                nid = str(r["node_id"])
                props = json.loads(r["properties"]) if r["properties"] else {}
                nd = {
                    "node_id": nid,
                    "node_type": str(r["node_type"]),
                    "name": str(r["name"]),
                    "norm_name": str(r["norm_name"]),
                    "from_year": r["from_year"],
                    "to_year": r["to_year"],
                    "lat": r["lat"],
                    "lon": r["lon"],
                    "confidence": float(r["confidence"]) if r["confidence"] is not None else 0.85,
                    "source_layer": str(r["source_layer"]),
                    "properties": props,
                }
                self._nodes[nid] = nd
                ntype = nd["node_type"]
                norm = nd["norm_name"]
                if ntype in ("PlaceIdentity", "PlaceName", "AdministrativeUnit") and norm and len(norm) >= 2:
                    self._name_to_nodes[norm].append(nid)
                    stripped = strip_admin_prefix(norm)
                    if stripped and stripped != norm and len(stripped) >= 3:
                        self._name_to_nodes[stripped].append(nid)
                if ntype == "AdministrativeUnit" and nid.startswith("au:pre25:p:"):
                    stripped = strip_admin_prefix(norm)
                    if stripped:
                        self._pre_prov_norm_to_id[stripped] = nid

            for r in conn.execute("SELECT * FROM kg_edge"):
                edge = {
                    "source_id": str(r["source_id"]),
                    "relation": str(r["relation"]),
                    "target_id": str(r["target_id"]),
                    "from_year": r["from_year"],
                    "to_year": r["to_year"],
                    "confidence": float(r["confidence"]) if r["confidence"] is not None else 0.9,
                    "evidence_id": str(r["evidence_id"]) if r["evidence_id"] else None,
                    "properties": json.loads(r["properties"]) if r["properties"] else {},
                }
                self._out_edges[edge["source_id"]].append(edge)
                self._in_edges[edge["target_id"]].append(edge)

                # Chỉ mục trực tiếp: tỉnh pre25 -> (tỉnh post25, mã change_id trong CorpusStore)
                if (
                    edge["relation"] == "successorOf"
                    and edge["target_id"].startswith("au:pre25:p:")
                    and edge["source_id"].startswith("au:post25:p:")
                    and edge["evidence_id"]
                ):
                    self._pre_prov_to_change_doc[edge["target_id"]] = (
                        edge["source_id"],
                        edge["evidence_id"],
                    )
        finally:
            conn.close()

    def _link_places_from_query(
        self,
        query: str,
        q_from: int | None,
        q_to: int | None,
    ) -> list[tuple[str, float]]:
        """Liên kết thực thể địa danh từ câu hỏi $q$ vào nút đồ thị theo công thức $L(m, p_j)$ (Eq. 5).

        Nơi dùng: Gọi ở Bước 2 của `retrieve()`.
        """
        q_norm = normalize_vi(query)
        tokens = q_norm.split()
        candidates: dict[str, float] = {}

        for n in (5, 4, 3, 2):
            for i in range(len(tokens) - n + 1):
                phrase = " ".join(tokens[i : i + n])
                if phrase not in self._name_to_nodes:
                    continue
                for nid in self._name_to_nodes[phrase][:6]:
                    nd = self._nodes[nid]
                    # Nếu là PlaceName thì nhảy ngược về PlaceIdentity sở hữu nó
                    target_nid = nid
                    if nd["node_type"] == "PlaceName":
                        owners = [e["source_id"] for e in self._in_edges.get(nid, []) if e["relation"] == "hasName"]
                        if owners:
                            target_nid = owners[0]
                            nd = self._nodes[target_nid]

                    s_name = min(1.0, 0.55 + 0.12 * n)
                    s_time = compute_temporal_compatibility(nd["from_year"], nd["to_year"], q_from, q_to)
                    s_admin = 1.0 if nd["node_type"] == "AdministrativeUnit" else 0.7
                    s_spatial = 1.0 if (nd["lat"] is not None and nd["lon"] is not None) else 0.5
                    s_prov = nd["confidence"]
                    score = 0.40 * s_name + 0.20 * s_time + 0.15 * s_admin + 0.10 * s_spatial + 0.15 * s_prov
                    if score > candidates.get(target_nid, 0.0):
                        candidates[target_nid] = round(score, 4)

        ranked = sorted(candidates.items(), key=lambda x: x[1], reverse=True)
        return ranked[:8]

    def _detect_provinces_in_text(self, text: str) -> list[str]:
        """Quét nhanh các tỉnh trước 2025 (`au:pre25:p:...`) xuất hiện trong đoạn văn bản (để phát hiện cầu nối ẩn).

        Nơi dùng: Gọi trong bước mở rộng đa chặng 2025 của `retrieve()`.
        """
        norm_txt = f" {normalize_vi(text)} "
        found: list[str] = []
        for prov_norm, prov_uid in self._pre_prov_norm_to_id.items():
            if len(prov_norm) >= 4 and f" {prov_norm} " in norm_txt:
                found.append(prov_uid)
        return found

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        from_year: int | None = None,
        to_year: int | None = None,
    ) -> RetrievalResult:
        """Thực thi pipeline truy xuất ViGeoTimeKG (Hiểu câu hỏi → Place Linking → Mở rộng đa bước → Xếp hạng $R(x|q)$).

        Nơi dùng: Chạy chế độ chính `vigeotimekg` và các biến thể Ablation trong bộ đánh giá thực nghiệm.
        """
        t0 = time.perf_counter()
        q_norm = normalize_vi(query)

        # Bước 1: Phát hiện phạm vi thời gian \tau_q & ý định câu hỏi
        det_from, det_to = parse_temporal_span(query)
        q_from = from_year if from_year is not None else det_from
        q_to = to_year if to_year is not None else det_to

        needs_2025 = any(kw in q_norm for kw in _KEYWORDS_2025) or (q_to is not None and q_to >= 2025)
        needs_name_evo = any(kw in q_norm for kw in _KEYWORDS_NAME_EVO)

        # Bước 2: Place Linking L(m, p_j)
        linked = self._link_places_from_query(query, q_from, q_to)
        linked_ids = [nid for nid, _ in linked]

        # Bước 3: Lấy ứng viên ngữ nghĩa tách kênh (trang sách lịch sử riêng + NQ 202/2025 riêng để tránh nhiễu độ dài)
        cand_k = max(top_k * 5, 25)
        book_evs = self._bm25.retrieve_by_kind(query, source_kind="book", top_k=cand_k)
        legal_evs = self._bm25.retrieve_by_kind(query, source_kind="legal_2025", top_k=10) if needs_2025 else []

        sem_scores: dict[str, float] = {}
        if self._dense is not None:
            rrf_raw: dict[str, float] = {}
            rrf_k = 60.0
            for rank, ev in enumerate(book_evs, start=1):
                rrf_raw[ev.evidence_id] = rrf_raw.get(ev.evidence_id, 0.0) + 1.0 / (rrf_k + rank)
            dense_res = self._dense.retrieve(query, top_k=cand_k)
            for rank, ev in enumerate(dense_res.evidences, start=1):
                if ev.source_kind == "legal_2025" and not needs_2025:
                    continue
                rrf_raw[ev.evidence_id] = rrf_raw.get(ev.evidence_id, 0.0) + 1.0 / (rrf_k + rank)
            max_rrf = max(rrf_raw.values()) if rrf_raw else 1.0
            for eid, val in rrf_raw.items():
                sem_scores[eid] = round(val / max_rrf, 4)
        else:
            for ev in book_evs:
                sem_scores[ev.evidence_id] = float(ev.score_breakdown.get("s_sem", 0.0))

        for ev in legal_evs:
            # Hạ nhẹ điểm từ khóa thuần của văn bản 2025 để ưu tiên điều khoản khớp đúng nút cầu nối đồ thị
            sem_scores[ev.evidence_id] = max(
                sem_scores.get(ev.evidence_id, 0.0),
                round(0.55 * float(ev.score_breakdown.get("s_sem", 0.0)), 4),
            )

        # Bước 4: Mở rộng đồ thị đa bước theo ý định câu hỏi (Query-Aware Multi-Step Expansion)
        graph_scores: dict[str, float] = {}
        admin_scores: dict[str, float] = {}
        graph_paths: list[str] = []
        bridge_pre_provs: list[str] = []

        for nid, link_sc in (linked if self._use_graph_expansion else []):
            nd = self._nodes[nid]
            # 4a. Thu thập bằng chứng trực tiếp và 1-hop sự kiện/trạng thái
            for e in self._out_edges.get(nid, []):
                rel, dst = e["relation"], e["target_id"]
                if rel == "hasState":
                    for se in self._out_edges.get(dst, []):
                        if se["relation"] == "correspondsTo" and se["target_id"] in self._nodes:
                            t_nd = self._nodes[se["target_id"]]
                            if len(graph_paths) < 10:
                                graph_paths.append(f"{nd['name']} -> correspondsTo -> {t_nd['name']}")
                        if se["relation"] == "partOf" and se["target_id"].startswith("au:pre25:p:"):
                            bridge_pre_provs.append(se["target_id"])
                elif rel == "hasName" and needs_name_evo and dst in self._nodes:
                    if len(graph_paths) < 10:
                        graph_paths.append(f"{nd['name']} -> hasName -> {self._nodes[dst]['name']}")
                elif rel == "partOf" and dst.startswith("au:pre25:p:"):
                    bridge_pre_provs.append(dst)
                    if e["evidence_id"] and e["evidence_id"].startswith("ev:page:"):
                        pid = e["evidence_id"].replace("ev:page:", "", 1)
                        graph_scores[pid] = max(graph_scores.get(pid, 0.0), 0.9 * link_sc)

            for e in self._in_edges.get(nid, []):
                if e["relation"] == "occurredAt" and e["evidence_id"] and e["evidence_id"].startswith("ev:page:"):
                    pid = e["evidence_id"].replace("ev:page:", "", 1)
                    e_temp = compute_temporal_compatibility(e["from_year"], e["to_year"], q_from, q_to)
                    graph_scores[pid] = max(graph_scores.get(pid, 0.0), round(0.75 + 0.25 * e_temp, 4))

            if nid.startswith("au:pre25:p:"):
                bridge_pre_provs.append(nid)

        # 4b. Phát hiện "thực thể cầu nối ẩn" (bridge province) từ Top-3 trang sách khi câu hỏi liên quan 2025
        if self._use_multi_step_2025 and needs_2025:
            for bev in book_evs[:3]:
                for p_uid in self._detect_provinces_in_text(bev.text):
                    if p_uid not in bridge_pre_provs:
                        bridge_pre_provs.append(p_uid)

            # Đi bước 2 trên đồ thị: pre25 province <-[successorOf (2025)]- post25 province -> kéo điều khoản NQ 202/2025
            for p_uid in dict.fromkeys(bridge_pre_provs):
                if p_uid not in self._pre_prov_to_change_doc:
                    continue
                post_uid, chg_doc_id = self._pre_prov_to_change_doc[p_uid]
                if chg_doc_id in self._corpus.by_id:
                    graph_scores[chg_doc_id] = max(graph_scores.get(chg_doc_id, 0.0), 1.0)
                    admin_scores[chg_doc_id] = 1.0
                    p_name = self._nodes[p_uid]["name"]
                    post_name = self._nodes[post_uid]["name"]
                    path_str = f"{p_name} (pre25) -> successorOf (2025) -> {post_name} (post25)"
                    if path_str not in graph_paths and len(graph_paths) < 12:
                        graph_paths.append(path_str)

        # Bước 5: Xếp hạng tổng hợp R(x|q) = w_s*S_sem + w_t*S_temp + w_g*S_graph + w_a*S_admin + w_p*S_prov
        w = self._weights
        candidate_ids = set(sem_scores.keys()) | set(graph_scores.keys())
        ranked_items: list[tuple[str, float, dict[str, float]]] = []

        for doc_id in candidate_ids:
            doc = self._corpus.by_id.get(doc_id)
            if doc is None:
                continue
            s_sem = sem_scores.get(doc_id, 0.0)
            s_temp = compute_temporal_compatibility(doc.from_year, doc.to_year, q_from, q_to)
            s_graph = graph_scores.get(doc_id, 0.0)
            s_admin = admin_scores.get(doc_id, 0.0)
            if s_admin == 0.0 and doc.source_kind == "legal_2025" and needs_2025:
                s_admin = 0.7
            s_prov = doc.provenance_score

            r_total = (
                w.w_sem * s_sem
                + w.w_temp * s_temp
                + w.w_graph * s_graph
                + w.w_admin * s_admin
                + w.w_prov * s_prov
            )
            ranked_items.append(
                (
                    doc_id,
                    round(r_total, 4),
                    {
                        "s_sem": round(s_sem, 4),
                        "s_temp": round(s_temp, 4),
                        "s_graph": round(s_graph, 4),
                        "s_admin": round(s_admin, 4),
                        "s_prov": round(s_prov, 4),
                        "r_total": round(r_total, 4),
                    },
                )
            )

        ranked_items.sort(key=lambda x: x[1], reverse=True)
        pool_limit = max(top_k, self._rerank_candidates) if self._reranker is not None else top_k
        evidences: list[RetrievedEvidence] = []
        for doc_id, r_total, bd in ranked_items[:pool_limit]:
            doc = self._corpus.by_id[doc_id]
            evidences.append(
                RetrievedEvidence(
                    evidence_id=doc.doc_id,
                    source_kind=doc.source_kind,
                    text=doc.text,
                    score=r_total,
                    page_id=doc.page_id,
                    external_source=doc.external_source,
                    from_year=doc.from_year,
                    to_year=doc.to_year,
                    score_breakdown=bd,
                    metadata=dict(doc.metadata),
                )
            )

        if self._reranker is not None and evidences:
            ce_scores = self._reranker.score_evidences(query=query, evidences=evidences, normalize=True)
            blended: list[tuple[float, RetrievedEvidence]] = []
            for ev in evidences:
                ce_s = ce_scores.get(ev.evidence_id, 0.5)
                final_s = round(0.55 * ev.score + 0.45 * ce_s, 4)
                bd = dict(ev.score_breakdown)
                bd["s_rerank_norm"] = round(ce_s, 4)
                bd["r_final"] = final_s
                blended.append(
                    (
                        final_s,
                        RetrievedEvidence(
                            evidence_id=ev.evidence_id,
                            source_kind=ev.source_kind,
                            text=ev.text,
                            score=final_s,
                            page_id=ev.page_id,
                            external_source=ev.external_source,
                            from_year=ev.from_year,
                            to_year=ev.to_year,
                            score_breakdown=bd,
                            metadata=dict(ev.metadata),
                        ),
                    )
                )
            blended.sort(key=lambda item: item[0], reverse=True)
            evidences = [ev for _, ev in blended[:top_k]]
        else:
            evidences = evidences[:top_k]

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return RetrievalResult(
            retriever_name=self.name,
            query=query,
            evidences=evidences,
            graph_paths=graph_paths,
            detected_from_year=q_from,
            detected_to_year=q_to,
            linked_place_ids=linked_ids,
            latency_ms=elapsed_ms,
        )


def main() -> None:
    """Chạy kiểm thử nóng `ViGeoTimeKgRetriever` trực tiếp trong terminal (xem Top-5, đường đồ thị và điểm 5 thành phần).

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `vigeotimekg_retriever.py` để test nhanh.
    """
    print("Đang nạp ViGeoTimeKgRetriever (55,969 nút · 137,786 cạnh)...")
    retriever = ViGeoTimeKgRetriever()
    print("Sẵn sàng. Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[ViGeoTimeKG] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        res = retriever.retrieve(query, top_k=5)
        print(
            f"Thời gian: {res.latency_ms} ms | Mốc năm: {res.detected_from_year}->{res.detected_to_year} | "
            f"Nút liên kết: {res.linked_place_ids[:5]}"
        )
        if res.graph_paths:
            print("Đường đồ thị:")
            for p in res.graph_paths[:6]:
                print(f"  - {p}")
        for idx, ev in enumerate(res.evidences, start=1):
            snippet = " ".join(ev.text.split())[:180]
            print(f"  {idx}. [{ev.evidence_id}] ({ev.source_kind}) R={ev.score} {ev.score_breakdown} | {snippet}...")


if __name__ == "__main__":
    main()
