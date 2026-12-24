"""Adapter truy xuất Đồ thị Tĩnh (`StaticKgRetriever`) — Baseline #5 (không lọc thời gian & không mở rộng 2025)."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import sqlite3
import sys
import time
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from config import VIGEOTIMEKG_DB_PATH
from p20_vigeotimekg.text_utils import normalize_vi
from p30_experiments.ports import RetrievalResult, RetrievedEvidence, RetrieverPort
from p30_experiments.retrievers.bm25_retriever import Bm25Retriever
from p30_experiments.retrievers.corpus_store import CorpusStore


class StaticKgRetriever(RetrieverPort):
    """Truy xuất đồ thị sự kiện–địa danh tĩnh (1-hop, không dùng $S_{temp}$ và không mở rộng biến động 2025)."""

    def __init__(
        self,
        corpus: CorpusStore | None = None,
        bm25_retriever: Bm25Retriever | None = None,
        kg_db_path: Path = VIGEOTIMEKG_DB_PATH,
        w_sem: float = 0.65,
        w_graph: float = 0.35,
        retriever_name: str = "static_kg_rag",
    ) -> None:
        """Nạp chỉ mục đồ thị tĩnh (chỉ tầng sách sử `occurredAt`, `partOf`, `supportedBy`) từ `vigeotimekg.db`.

        Mục đích: Làm baseline đối chứng trực tiếp với `ViGeoTimeKgRetriever` (chứng minh vai trò của tầng thời gian & 2025).
        Nơi dùng: Baseline #5 (`Static KG-RAG`) trong `main.tex`.
        """
        self._corpus = corpus or CorpusStore()
        self._bm25 = bm25_retriever or Bm25Retriever(corpus=self._corpus)
        self._kg_db_path = Path(kg_db_path)
        self._w_sem = w_sem
        self._w_graph = w_graph
        self._name = retriever_name

        self._name_to_node_ids: dict[str, list[str]] = defaultdict(list)
        self._node_names: dict[str, str] = {}
        self._node_to_pages: dict[str, set[str]] = defaultdict(set)
        self._static_neighbors: dict[str, list[tuple[str, str, str | None]]] = defaultdict(list)
        self._load_static_graph()

    @property
    def name(self) -> str:
        """Tên định danh chế độ truy xuất Static KG-RAG."""
        return self._name

    def _load_static_graph(self) -> None:
        """Đọc các nút địa danh/sự kiện tĩnh và cạnh `occurredAt`/`partOf`/`supportedBy` từ `vigeotimekg.db`.

        Nơi dùng: Gọi một lần trong `__init__()`.
        """
        conn = sqlite3.connect(f"file:{self._kg_db_path.as_posix()}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            for r in conn.execute(
                """
                SELECT node_id, node_type, name, norm_name
                FROM kg_node
                WHERE node_type IN ('PlaceIdentity', 'PlaceName', 'HistoricalEvent')
                   OR (node_type = 'AdministrativeUnit' AND node_id LIKE 'au:pre25:%')
                """
            ):
                nid = str(r["node_id"])
                self._node_names[nid] = str(r["name"])
                norm = str(r["norm_name"] or "")
                if norm and len(norm) >= 3:
                    self._name_to_node_ids[norm].append(nid)

            for r in conn.execute(
                """
                SELECT source_id, relation, target_id, evidence_id
                FROM kg_edge
                WHERE relation IN ('occurredAt', 'partOf', 'supportedBy')
                """
            ):
                src, rel, dst = str(r["source_id"]), str(r["relation"]), str(r["target_id"])
                ev_id = str(r["evidence_id"]) if r["evidence_id"] else None
                if rel == "supportedBy" and dst.startswith("ev:page:"):
                    pid = dst.replace("ev:page:", "", 1)
                    self._node_to_pages[src].add(pid)
                else:
                    self._static_neighbors[src].append((rel, dst, ev_id))
                    self._static_neighbors[dst].append((f"inv_{rel}", src, ev_id))
                    if ev_id and ev_id.startswith("ev:page:"):
                        pid = ev_id.replace("ev:page:", "", 1)
                        self._node_to_pages[src].add(pid)
                        self._node_to_pages[dst].add(pid)
        finally:
            conn.close()

    def _match_query_nodes(self, query: str) -> list[str]:
        """Tìm các nút trong đồ thị tĩnh có tên xuất hiện trực tiếp (n-gram 2..5 từ) trong câu hỏi `query`.

        Nơi dùng: Gọi nội bộ trong `retrieve()`.
        """
        tokens = normalize_vi(query).split()
        matched: list[str] = []
        seen: set[str] = set()
        for n in (5, 4, 3, 2):
            for i in range(len(tokens) - n + 1):
                phrase = " ".join(tokens[i : i + n])
                for nid in self._name_to_node_ids.get(phrase, [])[:3]:
                    if nid not in seen:
                        seen.add(nid)
                        matched.append(nid)
        return matched[:10]

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        from_year: int | None = None,
        to_year: int | None = None,
    ) -> RetrievalResult:
        """Kết hợp BM25 cơ bản với láng giềng 1-hop trên đồ thị tĩnh (không dùng thời gian & biến động 2025).

        Nơi dùng: Chạy baseline `static_kg_rag` trong pipeline đánh giá thực nghiệm.
        """
        t0 = time.perf_counter()
        bm25_res = self._bm25.retrieve(query, top_k=max(top_k * 5, 25))
        sem_scores: dict[str, float] = {
            ev.evidence_id: float(ev.score_breakdown.get("s_sem", 0.0)) for ev in bm25_res.evidences
        }
        ev_candidates: dict[str, Any] = {ev.evidence_id: ev for ev in bm25_res.evidences}

        seed_nodes = self._match_query_nodes(query)
        graph_boost: dict[str, float] = {}
        graph_paths: list[str] = []

        for nid in seed_nodes:
            for pid in list(self._node_to_pages.get(nid, set()))[:10]:
                graph_boost[pid] = max(graph_boost.get(pid, 0.0), 0.7)
            for rel, nb, ev_id in self._static_neighbors.get(nid, [])[:8]:
                if ev_id and ev_id.startswith("ev:page:"):
                    pid = ev_id.replace("ev:page:", "", 1)
                    graph_boost[pid] = max(graph_boost.get(pid, 0.0), 1.0)
                if len(graph_paths) < 8 and nid in self._node_names and nb in self._node_names:
                    graph_paths.append(f"{self._node_names[nid]} -> {rel} -> {self._node_names[nb]}")

        # Hợp nhất ứng viên từ BM25 và từ 1-hop đồ thị tĩnh
        all_ids = set(sem_scores.keys()) | set(graph_boost.keys())
        scored: list[tuple[str, float, dict[str, float]]] = []
        for doc_id in all_ids:
            if doc_id not in self._corpus.by_id:
                continue
            s_sem = sem_scores.get(doc_id, 0.0)
            s_graph = graph_boost.get(doc_id, 0.0)
            total = self._w_sem * s_sem + self._w_graph * s_graph
            scored.append((doc_id, round(total, 4), {"s_sem": round(s_sem, 4), "s_graph": round(s_graph, 4)}))

        scored.sort(key=lambda x: x[1], reverse=True)
        evidences: list[RetrievedEvidence] = []
        for doc_id, total, bd in scored[:top_k]:
            doc = self._corpus.by_id[doc_id]
            evidences.append(
                RetrievedEvidence(
                    evidence_id=doc.doc_id,
                    source_kind=doc.source_kind,
                    text=doc.text,
                    score=total,
                    page_id=doc.page_id,
                    external_source=doc.external_source,
                    from_year=doc.from_year,
                    to_year=doc.to_year,
                    score_breakdown=bd,
                    metadata=dict(doc.metadata),
                )
            )

        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return RetrievalResult(
            retriever_name=self.name,
            query=query,
            evidences=evidences,
            graph_paths=graph_paths,
            linked_place_ids=seed_nodes,
            latency_ms=elapsed_ms,
        )


def main() -> None:
    """Chạy kiểm thử nóng `StaticKgRetriever` trực tiếp trong terminal (nhập câu hỏi để xem Top-5 & đường đồ thị).

    Nơi dùng: Bấm Run ▶ trực tiếp trên tệp `static_kg_retriever.py` để test nhanh.
    """
    print("Đang nạp đồ thị tĩnh StaticKgRetriever...")
    retriever = StaticKgRetriever()
    print("Sẵn sàng. Gõ câu hỏi (gõ 'q' để thoát):")
    while True:
        query = input("\n[StaticKG] Câu hỏi > ").strip()
        if not query or query.lower() in ("q", "quit", "exit"):
            break
        res = retriever.retrieve(query, top_k=5)
        print(f"Thời gian: {res.latency_ms} ms | Nút khớp: {res.linked_place_ids[:5]}")
        if res.graph_paths:
            print("Đường đồ thị:", " | ".join(res.graph_paths[:4]))
        for idx, ev in enumerate(res.evidences, start=1):
            snippet = " ".join(ev.text.split())[:180]
            print(f"  {idx}. [{ev.evidence_id}] ({ev.source_kind}) score={ev.score} {ev.score_breakdown} | {snippet}...")


if __name__ == "__main__":
    main()
