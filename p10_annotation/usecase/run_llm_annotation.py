"""Usecase chạy chấm duyệt tự động hàng loạt bằng LLM (gom lô, giãn nhịp, retry và checkpoint)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import time
from typing import Callable

from p10_annotation.ports import LlmAnnotationError, LlmAnnotationPort, LlmRateLimitError
from p10_annotation.repositories import (
    AnnotationRole,
    AnnotatorType,
    PageRepository,
    QaAnnotation,
    QaAnnotationRepository,
    QaCategory,
    QaEvidenceRepository,
    QaQuestion,
    QaQuestionRepository,
)


@dataclass
class LlmAnnotationRunResult:
    """Báo cáo tổng kết sau một lượt chạy chấm duyệt tự động bằng LLM."""

    annotator_id: str
    total_targeted: int
    saved_count: int
    failed_question_ids: list[str] = field(default_factory=list)
    stopped_by_rate_limit: bool = False
    status_counts: dict[str, int] = field(default_factory=dict)


class RunLlmAnnotationUseCase:
    """Điều phối chạy LLM chấm duyệt theo lô với pacing, exponential backoff và tự resume."""

    def __init__(
        self,
        llm_port: LlmAnnotationPort,
        question_repo: QaQuestionRepository,
        evidence_repo: QaEvidenceRepository,
        page_repo: PageRepository,
        annotation_repo: QaAnnotationRepository,
    ) -> None:
        """Nhận Port LLM và các repository cần thiết. Dùng khi chạy script chấm hàng loạt bằng AI."""
        self._llm_port = llm_port
        self._question_repo = question_repo
        self._evidence_repo = evidence_repo
        self._page_repo = page_repo
        self._annotation_repo = annotation_repo

    def execute(
        self,
        batch_size: int = 10,
        min_interval_sec: float = 3.0,
        max_retries: int = 3,
        category: QaCategory | str | None = None,
        limit: int | None = None,
        on_batch_done: Callable[[int, int, list[QaAnnotation]], None] | None = None,
    ) -> LlmAnnotationRunResult:
        """Lấy các câu chưa chấm, gom thành từng lô `batch_size`, gọi LLM, lưu ngay vào SQLite sau mỗi lô.

        Mục đích: Chấm nhanh 500 câu mà hạn chế tối đa rate limit và không mất dữ liệu nếu dừng giữa chừng.
        Nơi dùng: Gọi từ script chạy batch (vd `run_agy_annotation.py`) hoặc CLI.
        """
        pending = self._question_repo.list_unannotated(
            annotator_id=self._llm_port.annotator_id,
            annotator_type=AnnotatorType.LLM,
            role=AnnotationRole.LLM_JUDGE,
            category=category,
            limit=limit,
        )
        # Sắp xếp gom theo (category, group_id) để các câu liên quan đi chung lô
        pending.sort(key=lambda q: (str(q.category), q.group_id or "", q.question_id))

        total_targeted = len(pending)
        saved_count = 0
        failed_ids: list[str] = []
        status_counter: Counter[str] = Counter()
        stopped_by_rate_limit = False

        batches = [pending[i : i + batch_size] for i in range(0, len(pending), batch_size)]
        last_call_ts: float | None = None

        for batch_idx, batch in enumerate(batches, start=1):
            # Giãn nhịp chủ động giữa các lô để tránh chạm RPM
            if last_call_ts is not None and min_interval_sec > 0:
                elapsed = time.monotonic() - last_call_ts
                if elapsed < min_interval_sec:
                    time.sleep(min_interval_sec - elapsed)

            evidences_by_q = {
                q.question_id: self._evidence_repo.list_by_question(q.question_id) for q in batch
            }
            page_ids = sorted(
                {
                    ev.page_id
                    for evs in evidences_by_q.values()
                    for ev in evs
                    if ev.is_book_evidence and ev.page_id
                }
            )
            pages_by_id = {p.page_id: p for p in self._page_repo.get_many(page_ids)}

            batch_annotations: list[QaAnnotation] | None = None
            for attempt in range(max_retries + 1):
                last_call_ts = time.monotonic()
                try:
                    batch_annotations = self._llm_port.judge_batch(
                        questions=batch,
                        evidences_by_question=evidences_by_q,
                        pages_by_id=pages_by_id,
                    )
                    break
                except LlmRateLimitError as exc:
                    if attempt >= max_retries:
                        stopped_by_rate_limit = True
                        break
                    wait_sec = exc.retry_after if exc.retry_after is not None else (5.0 * (2**attempt))
                    time.sleep(min(wait_sec, 120.0))
                except LlmAnnotationError:
                    if attempt >= max_retries:
                        break
                    time.sleep(2.0 * (attempt + 1))

            if stopped_by_rate_limit:
                # Ghi nhận các câu chưa kịp chấm từ lô này trở đi rồi dừng an toàn để lần sau resume
                for rem_batch in batches[batch_idx - 1 :]:
                    failed_ids.extend(q.question_id for q in rem_batch)
                break

            if not batch_annotations:
                failed_ids.extend(q.question_id for q in batch)
                continue

            returned_ids: set[str] = set()
            saved_in_batch: list[QaAnnotation] = []
            for ann in batch_annotations:
                saved = self._annotation_repo.upsert(ann)
                saved_in_batch.append(saved)
                returned_ids.add(saved.question_id)
                saved_count += 1
                status_counter[str(saved.status)] += 1

            for q in batch:
                if q.question_id not in returned_ids:
                    failed_ids.append(q.question_id)

            if on_batch_done:
                on_batch_done(batch_idx, len(batches), saved_in_batch)

        return LlmAnnotationRunResult(
            annotator_id=self._llm_port.annotator_id,
            total_targeted=total_targeted,
            saved_count=saved_count,
            failed_question_ids=failed_ids,
            stopped_by_rate_limit=stopped_by_rate_limit,
            status_counts=dict(status_counter),
        )
