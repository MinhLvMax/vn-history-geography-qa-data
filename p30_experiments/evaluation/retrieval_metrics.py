"""Các chỉ số đánh giá tầng Truy xuất (`Recall@k`, `MRR`, `nDCG@k`, `Evidence Recall`) cho 7 nhóm QA."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
import re
from typing import Any

from p10_annotation.repositories import QaEvidence
from p20_vigeotimekg.text_utils import normalize_vi, strip_admin_prefix
from p30_experiments.ports import RetrievedEvidence


@dataclass
class RetrievalSampleMetrics:
    """Bộ chỉ số truy xuất đo trên 1 câu hỏi benchmark."""

    question_id: str
    category: str
    split: str
    recall_at_1: float
    recall_at_3: float
    recall_at_5: float
    recall_at_10: float
    mrr: float
    ndcg_at_5: float
    ndcg_at_10: float
    evidence_recall_at_5: float
    evidence_recall_at_10: float
    latency_ms: float
    gold_count: int
    hit_count_at_5: int


@dataclass
class RetrievalAggregateMetrics:
    """Trung bình các chỉ số truy xuất trên toàn tập hoặc trên một nhóm `category`."""

    retriever_name: str
    scope: str
    count: int
    recall_at_1: float
    recall_at_3: float
    recall_at_5: float
    recall_at_10: float
    mrr: float
    ndcg_at_5: float
    ndcg_at_10: float
    evidence_recall_at_5: float
    evidence_recall_at_10: float
    avg_latency_ms: float
    by_category: dict[str, dict[str, float]] = field(default_factory=dict)


def _extract_2025_province_target(gold_ev: QaEvidence) -> str:
    """Rút tên tỉnh mục tiêu đã chuẩn hóa từ `external_source` (vd `'... | Điều 1 - Bắc Ninh'`) của bằng chứng 2025.

    Nơi dùng: Gọi nội bộ trong `is_evidence_match()` để đối khớp công bằng điều khoản NQ 202/2025.
    """
    src = gold_ev.external_source or ""
    m = re.search(r"Điều\s*\d+\s*[-–—]\s*([^|]+)$", src, flags=re.IGNORECASE)
    if m:
        return strip_admin_prefix(normalize_vi(m.group(1)))
    if "|" in src:
        tail = src.split("|")[-1]
        return strip_admin_prefix(normalize_vi(tail))
    return ""


def is_evidence_match(retrieved: RetrievedEvidence, gold: QaEvidence) -> bool:
    """Kiểm tra một bằng chứng truy xuất `retrieved` có khớp đúng bằng chứng chuẩn `gold` hay không.

    Mục đích: Hỗ trợ đối khớp chính xác cả `page_id` (sách 15 tập) lẫn điều khoản tỉnh trong Nghị quyết 202/2025.
    Nơi dùng: Gọi trong `evaluate_retrieval_sample()` và `generation_metrics.evaluate_citations()`.
    """
    if gold.page_id:
        if retrieved.page_id == gold.page_id:
            return True
        page_ids = retrieved.metadata.get("page_ids") or []
        return gold.page_id in page_ids

    # Bằng chứng nguồn ngoài (Nghị quyết 202/2025/QH15)
    if retrieved.source_kind != "legal_2025":
        return False
    gold_prov = _extract_2025_province_target(gold)
    to_provs = [
        strip_admin_prefix(normalize_vi(str(p)))
        for p in (retrieved.metadata.get("to_provinces") or [])
    ]
    from_provs = [
        strip_admin_prefix(normalize_vi(str(p)))
        for p in (retrieved.metadata.get("from_provinces") or [])
    ]

    if gold_prov:
        if gold_prov in to_provs or gold_prov in from_provs:
            return True
        if any(gold_prov in p or p in gold_prov for p in to_provs if p):
            return True

    # Fallback cho các câu tổng hợp NQ 202/2025 không chỉ riêng 1 tỉnh (vd "tổng số 34 tỉnh")
    gold_src_norm = normalize_vi(gold.external_source or "")
    if "tong hop" in gold_src_norm or "dieu 1" not in gold_src_norm:
        return "202 2025" in normalize_vi(retrieved.text)
    return False


def _dcg(relevances: list[int], k: int) -> float:
    """Tính Discounted Cumulative Gain (DCG@k) cho danh sách độ liên quan nhị phân `relevances`.

    Nơi dùng: Gọi nội bộ trong `evaluate_retrieval_sample()`.
    """
    total = 0.0
    for idx, rel in enumerate(relevances[:k], start=1):
        if rel:
            total += rel / math.log2(idx + 1)
    return total


def evaluate_retrieval_sample(
    question_id: str,
    category: str,
    split: str,
    retrieved_evidences: list[RetrievedEvidence],
    gold_evidences: list[QaEvidence],
    latency_ms: float = 0.0,
) -> RetrievalSampleMetrics:
    """Tính toàn bộ chỉ số truy xuất (`Recall@1/3/5/10`, `MRR`, `nDCG@5/10`, `Evidence Recall@5/10`) cho 1 câu hỏi.

    Mục đích: Đo cả khả năng tìm trúng ít nhất 1 bằng chứng (`Recall@k`) lẫn tìm đủ mọi bằng chứng đa chặng (`Evidence Recall`).
    Nơi dùng: Gọi trong `run_retrieval_eval.py` và `run_full_benchmark.py`.
    """
    n_gold = len(gold_evidences)
    if n_gold == 0:
        return RetrievalSampleMetrics(
            question_id=question_id,
            category=category,
            split=split,
            recall_at_1=0.0,
            recall_at_3=0.0,
            recall_at_5=0.0,
            recall_at_10=0.0,
            mrr=0.0,
            ndcg_at_5=0.0,
            ndcg_at_10=0.0,
            evidence_recall_at_5=0.0,
            evidence_recall_at_10=0.0,
            latency_ms=latency_ms,
            gold_count=0,
            hit_count_at_5=0,
        )

    # Với mỗi kết quả truy xuất, xác định nó khớp với tập chỉ số bằng chứng chuẩn nào (không tính trùng 1 gold 2 lần)
    matched_gold_at_rank: list[set[int]] = []
    rel_flags: list[int] = []
    seen_gold: set[int] = set()
    first_hit_rank: int | None = None

    for rank, rev in enumerate(retrieved_evidences[:10], start=1):
        hits_here = {
            g_idx for g_idx, gev in enumerate(gold_evidences) if is_evidence_match(rev, gev)
        }
        new_hits = hits_here - seen_gold
        matched_gold_at_rank.append(new_hits)
        if hits_here and first_hit_rank is None:
            first_hit_rank = rank
        rel_flags.append(1 if new_hits else 0)
        seen_gold.update(new_hits)

    def _gold_hit_count(k: int) -> int:
        """Đếm tổng số bằng chứng chuẩn duy nhất được tìm trúng trong Top-k."""
        covered: set[int] = set()
        for s in matched_gold_at_rank[:k]:
            covered.update(s)
        return len(covered)

    h1 = _gold_hit_count(1)
    h3 = _gold_hit_count(3)
    h5 = _gold_hit_count(5)
    h10 = _gold_hit_count(10)

    ideal_rel = [1] * min(n_gold, 10)
    idcg_5 = _dcg(ideal_rel, 5)
    idcg_10 = _dcg(ideal_rel, 10)

    return RetrievalSampleMetrics(
        question_id=question_id,
        category=category,
        split=split,
        recall_at_1=1.0 if h1 > 0 else 0.0,
        recall_at_3=1.0 if h3 > 0 else 0.0,
        recall_at_5=1.0 if h5 > 0 else 0.0,
        recall_at_10=1.0 if h10 > 0 else 0.0,
        mrr=(1.0 / first_hit_rank) if first_hit_rank is not None else 0.0,
        ndcg_at_5=(_dcg(rel_flags, 5) / idcg_5) if idcg_5 > 0 else 0.0,
        ndcg_at_10=(_dcg(rel_flags, 10) / idcg_10) if idcg_10 > 0 else 0.0,
        evidence_recall_at_5=h5 / n_gold,
        evidence_recall_at_10=h10 / n_gold,
        latency_ms=latency_ms,
        gold_count=n_gold,
        hit_count_at_5=h5,
    )


def aggregate_retrieval_metrics(
    retriever_name: str,
    samples: list[RetrievalSampleMetrics],
    scope: str = "test",
) -> RetrievalAggregateMetrics:
    """Tính trung bình toàn tập và phân rã theo 7 nhóm `category` cho danh sách `RetrievalSampleMetrics`.

    Nơi dùng: Gọi trong `run_retrieval_eval.py` và `report_exporter.py`.
    """
    n = len(samples)
    if n == 0:
        return RetrievalAggregateMetrics(
            retriever_name=retriever_name,
            scope=scope,
            count=0,
            recall_at_1=0.0,
            recall_at_3=0.0,
            recall_at_5=0.0,
            recall_at_10=0.0,
            mrr=0.0,
            ndcg_at_5=0.0,
            ndcg_at_10=0.0,
            evidence_recall_at_5=0.0,
            evidence_recall_at_10=0.0,
            avg_latency_ms=0.0,
        )

    def _avg(items: list[RetrievalSampleMetrics], attr: str) -> float:
        """Tính trung bình 1 trường số thực làm tròn 4 chữ số thập phân."""
        return round(sum(getattr(x, attr) for x in items) / len(items), 4)

    by_cat_groups: dict[str, list[RetrievalSampleMetrics]] = {}
    for s in samples:
        by_cat_groups.setdefault(s.category, []).append(s)

    by_category: dict[str, dict[str, float]] = {}
    for cat, items in sorted(by_cat_groups.items()):
        by_category[cat] = {
            "count": float(len(items)),
            "recall_at_5": _avg(items, "recall_at_5"),
            "recall_at_10": _avg(items, "recall_at_10"),
            "mrr": _avg(items, "mrr"),
            "ndcg_at_5": _avg(items, "ndcg_at_5"),
            "evidence_recall_at_5": _avg(items, "evidence_recall_at_5"),
            "evidence_recall_at_10": _avg(items, "evidence_recall_at_10"),
        }

    return RetrievalAggregateMetrics(
        retriever_name=retriever_name,
        scope=scope,
        count=n,
        recall_at_1=_avg(samples, "recall_at_1"),
        recall_at_3=_avg(samples, "recall_at_3"),
        recall_at_5=_avg(samples, "recall_at_5"),
        recall_at_10=_avg(samples, "recall_at_10"),
        mrr=_avg(samples, "mrr"),
        ndcg_at_5=_avg(samples, "ndcg_at_5"),
        ndcg_at_10=_avg(samples, "ndcg_at_10"),
        evidence_recall_at_5=_avg(samples, "evidence_recall_at_5"),
        evidence_recall_at_10=_avg(samples, "evidence_recall_at_10"),
        avg_latency_ms=round(sum(x.latency_ms for x in samples) / n, 2),
        by_category=by_category,
    )
