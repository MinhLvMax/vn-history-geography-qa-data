"""Các chỉ số đánh giá tầng Sinh câu trả lời (`Token-F1`, `Temporal Validity`, `Citation P/R`, `LLM-as-a-Judge`)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
import re
from typing import Any

from p10_annotation.repositories import QaEvidence
from p20_vigeotimekg.text_utils import normalize_vi
from p30_experiments.evaluation.retrieval_metrics import is_evidence_match
from p30_experiments.ports import GenerationMode, GeneratorPort, RetrievedEvidence

_CITATION_TAG_RE = re.compile(r"\[[A-Za-z0-9_:\-./]+\]")
_RES_DOC_CODE_RE = re.compile(r"(?:nghị\s+quyết(?:\s+số)?\s+)?\d{2,4}/\d{4}/[A-Za-z0-9\-]+", re.IGNORECASE)
_YEAR_RE = re.compile(r"(?<![\d.,])(\d{3,4})(?![\d.,])")


@dataclass
class GenerationSampleMetrics:
    """Bộ chỉ số đánh giá chất lượng câu trả lời sinh ra trên 1 câu hỏi benchmark."""

    question_id: str
    category: str
    split: str
    exact_match: float
    token_f1: float
    temporal_validity: float
    citation_precision: float
    citation_recall: float
    semantic_correctness: float | None = None
    faithfulness: float | None = None
    unsupported_claim: float | None = None
    latency_ms: float = 0.0


@dataclass
class GenerationAggregateMetrics:
    """Tổng hợp trung bình chỉ số Generation toàn tập và theo 7 nhóm `category`."""

    system_name: str
    scope: str
    count: int
    exact_match: float
    token_f1: float
    temporal_validity: float
    citation_precision: float
    citation_recall: float
    semantic_correctness: float | None
    faithfulness: float | None
    unsupported_claim_rate: float | None
    avg_latency_ms: float
    by_category: dict[str, dict[str, float | None]] = field(default_factory=dict)


def strip_citations(text: str) -> str:
    """Loại bỏ các thẻ trích dẫn `[evidence_id]` trước khi tính `Token-F1` / `Exact Match`.

    Nơi dùng: Gọi nội bộ trong `compute_exact_match()` và `compute_token_f1()`.
    """
    return " ".join(_CITATION_TAG_RE.sub(" ", text or "").split())


def compute_exact_match(prediction: str, reference: str) -> float:
    """Trả về `1.0` nếu câu trả lời khớp hoàn toàn sau chuẩn hóa tiếng Việt không dấu, ngược lại `0.0`.

    Nơi dùng: Gọi trong `evaluate_generation_sample()`.
    """
    p = normalize_vi(strip_citations(prediction))
    r = normalize_vi(reference)
    return 1.0 if p and p == r else 0.0


def compute_token_f1(prediction: str, reference: str) -> float:
    """Tính điểm `Token-F1` trên tập từ tiếng Việt đã chuẩn hóa giữa `prediction` và `reference`.

    Nơi dùng: Gọi trong `evaluate_generation_sample()`.
    """
    pred_toks = normalize_vi(strip_citations(prediction)).split()
    ref_toks = normalize_vi(reference).split()
    if not pred_toks or not ref_toks:
        return 0.0
    common = Counter(pred_toks) & Counter(ref_toks)
    num_same = sum(common.values())
    if num_same == 0:
        return 0.0
    prec = num_same / len(pred_toks)
    rec = num_same / len(ref_toks)
    return round(2 * prec * rec / (prec + rec), 4)


def compute_temporal_validity(
    prediction: str,
    from_year: int | None,
    to_year: int | None,
) -> float:
    """Đánh giá tính nhất quán thời gian của câu trả lời so với khung năm chuẩn `(from_year, to_year)`.

    Mục đích: Trả `1.0` nếu không có mốc năm ràng buộc hoặc câu trả lời nêu đúng năm trong khung chuẩn;
    trả `0.0` nếu câu trả lời nêu năm hoàn toàn nằm ngoài khung lịch sử của câu hỏi.
    Nơi dùng: Gọi trong `evaluate_generation_sample()`.
    """
    if from_year is None and to_year is None:
        return 1.0
    cleaned = _RES_DOC_CODE_RE.sub(lambda m: m.group(0).split("/")[1], strip_citations(prediction))
    pred_years = [int(y) for y in _YEAR_RE.findall(cleaned) if 100 <= int(y) <= 2100]
    if not pred_years:
        return 0.5
    lo = min(y for y in (from_year, to_year) if y is not None)
    hi = max(y for y in (from_year, to_year) if y is not None)
    in_range = sum(1 for y in pred_years if lo - 1 <= y <= hi + 1)
    return round(in_range / len(pred_years), 4)


def compute_citation_precision_recall(
    cited_ids: list[str],
    retrieved_evidences: list[RetrievedEvidence],
    gold_evidences: list[QaEvidence],
) -> tuple[float, float]:
    """Tính `Citation Precision` và `Citation Recall` dựa trên danh sách `[evidence_id]` mà LLM trích dẫn.

    Nơi dùng: Gọi trong `evaluate_generation_sample()`.
    """
    if not gold_evidences:
        return 0.0, 0.0
    if not cited_ids:
        return 0.0, 0.0

    ret_by_id = {ev.evidence_id: ev for ev in retrieved_evidences}
    matched_cited = 0
    covered_gold: set[int] = set()

    for cid in cited_ids:
        rev = ret_by_id.get(cid)
        if rev is None:
            continue
        hits = {g_idx for g_idx, gev in enumerate(gold_evidences) if is_evidence_match(rev, gev)}
        if hits:
            matched_cited += 1
            covered_gold.update(hits)

    prec = round(matched_cited / len(cited_ids), 4)
    rec = round(len(covered_gold) / len(gold_evidences), 4)
    return prec, rec


class LlmAnswerJudge:
    """Bộ chấm LLM-as-a-Judge đo `semantic_correctness`, `faithfulness` và `unsupported_claim` theo `main.tex`."""

    def __init__(self, judge_generator: GeneratorPort) -> None:
        """Nhận một `GeneratorPort` bất kỳ (`Groq`, `Ollama`, `Agy`) làm mô hình giám khảo.

        Nơi dùng: Tùy chọn kích hoạt bằng cờ `--with-judge` trong `run_full_benchmark.py`.
        """
        self._judge = judge_generator

    def judge(
        self,
        question: str,
        reference_answer: str,
        predicted_answer: str,
        evidences: list[RetrievedEvidence],
        graph_paths: list[str] | None = None,
    ) -> dict[str, float | None]:
        """Gọi LLM giám khảo chấm 3 điểm `[0.0, 0.5, 1.0]` dưới dạng JSON cho 1 câu trả lời (kèm `graph_paths` nếu có).

        Nơi dùng: Gọi trong `run_full_benchmark.py` khi bật `--with-judge`.
        """
        ev_parts = [
            f"- [{ev.evidence_id}] {' '.join(ev.text.split())[:1600]}" for ev in evidences[:5]
        ]
        if graph_paths:
            ev_parts.append("Đường đi đồ thị ViGeoTimeKG:\n" + "\n".join(f"  * {p}" for p in graph_paths[:10]))
        ev_text = "\n".join(ev_parts) or "(Không có bằng chứng)"
        prompt = (
            "Bạn là giám khảo đánh giá câu trả lời QA Lịch sử – Địa lý Việt Nam. "
            "Chỉ trả về đúng 1 đối tượng JSON duy nhất theo mẫu:\n"
            '{"semantic_correctness": 1.0, "faithfulness": 1.0, "unsupported_claim": 0.0}\n'
            "Quy ước:\n"
            "- semantic_correctness: 1.0 (đúng đủ ý so với đáp án chuẩn), 0.5 (đúng một phần), 0.0 (sai).\n"
            "- faithfulness: 1.0 (trung thực hoàn toàn với bằng chứng), 0.5 (một phần), 0.0 (bịa/mâu thuẫn bằng chứng).\n"
            "- unsupported_claim: 1.0 (có ít nhất 1 khẳng định không được bằng chứng hỗ trợ), 0.0 (không có).\n\n"
            f"Câu hỏi: {question}\n"
            f"Đáp án chuẩn: {reference_answer}\n"
            f"Bằng chứng truy xuất:\n{ev_text}\n"
            f"Câu trả lời của hệ thống: {predicted_answer}\n"
        )
        ans = self._judge.generate(prompt, retrieval=None, mode=GenerationMode.LLM_ONLY)
        raw = ans.answer.strip()
        m = re.search(r"\{.*\}", raw, flags=re.DOTALL)
        if not m:
            return {"semantic_correctness": None, "faithfulness": None, "unsupported_claim": None}
        try:
            data: dict[str, Any] = json.loads(m.group(0))
            return {
                "semantic_correctness": float(data["semantic_correctness"]),
                "faithfulness": float(data["faithfulness"]),
                "unsupported_claim": float(data["unsupported_claim"]),
            }
        except (KeyError, TypeError, ValueError):
            return {"semantic_correctness": None, "faithfulness": None, "unsupported_claim": None}


def evaluate_generation_sample(
    question_id: str,
    category: str,
    split: str,
    prediction: str,
    reference: str,
    from_year: int | None,
    to_year: int | None,
    cited_ids: list[str],
    retrieved_evidences: list[RetrievedEvidence],
    gold_evidences: list[QaEvidence],
    latency_ms: float = 0.0,
    judge_scores: dict[str, float | None] | None = None,
) -> GenerationSampleMetrics:
    """Tính toàn bộ chỉ số Generation cho 1 câu hỏi benchmark.

    Nơi dùng: Gọi trong `run_full_benchmark.py`.
    """
    c_prec, c_rec = compute_citation_precision_recall(cited_ids, retrieved_evidences, gold_evidences)
    js = judge_scores or {}
    return GenerationSampleMetrics(
        question_id=question_id,
        category=category,
        split=split,
        exact_match=compute_exact_match(prediction, reference),
        token_f1=compute_token_f1(prediction, reference),
        temporal_validity=compute_temporal_validity(prediction, from_year, to_year),
        citation_precision=c_prec,
        citation_recall=c_rec,
        semantic_correctness=js.get("semantic_correctness"),
        faithfulness=js.get("faithfulness"),
        unsupported_claim=js.get("unsupported_claim"),
        latency_ms=latency_ms,
    )


def _mean_optional(values: list[float | None]) -> float | None:
    """Tính trung bình cộng cho danh sách có thể chứa `None`, trả `None` nếu không có giá trị hợp lệ.

    Nơi dùng: Gọi nội bộ trong `aggregate_generation_metrics()`.
    """
    valid = [v for v in values if v is not None]
    return round(sum(valid) / len(valid), 4) if valid else None


def aggregate_generation_metrics(
    system_name: str,
    samples: list[GenerationSampleMetrics],
    scope: str = "test",
) -> GenerationAggregateMetrics:
    """Tổng hợp trung bình các chỉ số Generation toàn tập và theo từng nhóm `category`.

    Nơi dùng: Gọi trong `run_full_benchmark.py` và `report_exporter.py`.
    """
    n = len(samples)
    if n == 0:
        return GenerationAggregateMetrics(
            system_name=system_name,
            scope=scope,
            count=0,
            exact_match=0.0,
            token_f1=0.0,
            temporal_validity=0.0,
            citation_precision=0.0,
            citation_recall=0.0,
            semantic_correctness=None,
            faithfulness=None,
            unsupported_claim_rate=None,
            avg_latency_ms=0.0,
        )

    def _avg(items: list[GenerationSampleMetrics], attr: str) -> float:
        """Tính trung bình 1 trường số thực làm tròn 4 chữ số thập phân."""
        return round(sum(getattr(x, attr) for x in items) / len(items), 4)

    by_cat_groups: dict[str, list[GenerationSampleMetrics]] = {}
    for s in samples:
        by_cat_groups.setdefault(s.category, []).append(s)

    by_category: dict[str, dict[str, float | None]] = {}
    for cat, items in sorted(by_cat_groups.items()):
        by_category[cat] = {
            "count": float(len(items)),
            "token_f1": _avg(items, "token_f1"),
            "temporal_validity": _avg(items, "temporal_validity"),
            "citation_recall": _avg(items, "citation_recall"),
            "semantic_correctness": _mean_optional([x.semantic_correctness for x in items]),
            "faithfulness": _mean_optional([x.faithfulness for x in items]),
        }

    return GenerationAggregateMetrics(
        system_name=system_name,
        scope=scope,
        count=n,
        exact_match=_avg(samples, "exact_match"),
        token_f1=_avg(samples, "token_f1"),
        temporal_validity=_avg(samples, "temporal_validity"),
        citation_precision=_avg(samples, "citation_precision"),
        citation_recall=_avg(samples, "citation_recall"),
        semantic_correctness=_mean_optional([x.semantic_correctness for x in samples]),
        faithfulness=_mean_optional([x.faithfulness for x in samples]),
        unsupported_claim_rate=_mean_optional([x.unsupported_claim for x in samples]),
        avg_latency_ms=round(sum(x.latency_ms for x in samples) / n, 2),
        by_category=by_category,
    )
