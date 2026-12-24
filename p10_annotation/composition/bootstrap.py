"""Composition Root (Bootstrap): khởi tạo CSDL, Repositories, UseCases và lắp vào UI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from config import DB_PATH

from p10_annotation.database import SqliteDatabase
from p10_annotation.ports import LlmAnnotationPort
from p10_annotation.repositories import (
    BenchmarkGroupRepository,
    PageRepository,
    QaAnnotationRepository,
    QaEvidenceRepository,
    QaQuestionRepository,
    UiSettingRepository,
)
from p10_annotation.ui import AnnotationOverviewUI, AnnotationUI, ConflictReviewUI
from p10_annotation.usecase import (
    DeleteAnnotationUseCase,
    DeleteEvidenceUseCase,
    GetQuestionDetailUseCase,
    ListAnnotationQueueUseCase,
    ListAnnotationsOverviewUseCase,
    LoadUiSettingsUseCase,
    RunLlmAnnotationUseCase,
    SaveAnnotationUseCase,
    SaveEvidenceUseCase,
    SaveUiSettingsUseCase,
    UpdateQuestionUseCase,
)

from p10_annotation.composition.llm_annotator_factory import build_llm_annotator


def build_llm_annotation_usecase(
    llm_port: LlmAnnotationPort,
    db_path: str | Path = DB_PATH,
) -> RunLlmAnnotationUseCase:
    """Lắp một lõi `llm_port` bất kỳ cùng các Repository SQLite vào đúng 1 `RunLlmAnnotationUseCase`.

    Mục đích: Giữ đúng 1 UseCase chấm tự động duy nhất, chỉ thay lõi `LlmAnnotationPort` bên trong.
    Nơi dùng: Gọi từ script CLI hoặc kiểm thử khi đã khởi tạo sẵn annotator từ `llm_annotator_factory.py`.
    """
    db = SqliteDatabase(db_path)
    return RunLlmAnnotationUseCase(
        llm_port=llm_port,
        question_repo=QaQuestionRepository(db),
        evidence_repo=QaEvidenceRepository(db),
        page_repo=PageRepository(db),
        annotation_repo=QaAnnotationRepository(db),
    )


def build_annotation_ui(db_path: str | Path = DB_PATH) -> AnnotationUI:
    """Khởi tạo SQLite, các Repository, UseCase và lắp ráp thành đối tượng `AnnotationUI` hoàn chỉnh.

    Mục đích: Tập trung toàn bộ việc kết nối phụ thuộc (Dependency Injection) tại một nơi duy nhất.
    Nơi dùng: Gọi tại `entrypoint/run_annotation_ui.py` khi khởi chạy giao diện Streamlit.
    """
    db = SqliteDatabase(db_path)
    page_repo = PageRepository(db)
    group_repo = BenchmarkGroupRepository(db)
    question_repo = QaQuestionRepository(db)
    evidence_repo = QaEvidenceRepository(db)
    annotation_repo = QaAnnotationRepository(db)
    ui_setting_repo = UiSettingRepository(db)

    def _create_llm_usecase(**adapter_kwargs: Any) -> RunLlmAnnotationUseCase:
        """Tạo lõi `LlmAnnotationPort` qua `build_llm_annotator` rồi nhét vào `RunLlmAnnotationUseCase`."""
        llm_port = build_llm_annotator(**adapter_kwargs)
        return RunLlmAnnotationUseCase(
            llm_port=llm_port,
            question_repo=question_repo,
            evidence_repo=evidence_repo,
            page_repo=page_repo,
            annotation_repo=annotation_repo,
        )

    return AnnotationUI(
        list_queue_uc=ListAnnotationQueueUseCase(question_repo, group_repo, annotation_repo),
        get_detail_uc=GetQuestionDetailUseCase(
            question_repo, group_repo, evidence_repo, page_repo, annotation_repo
        ),
        save_annotation_uc=SaveAnnotationUseCase(annotation_repo),
        delete_annotation_uc=DeleteAnnotationUseCase(annotation_repo),
        update_question_uc=UpdateQuestionUseCase(question_repo),
        save_evidence_uc=SaveEvidenceUseCase(evidence_repo, page_repo),
        delete_evidence_uc=DeleteEvidenceUseCase(evidence_repo),
        load_ui_settings_uc=LoadUiSettingsUseCase(ui_setting_repo),
        save_ui_settings_uc=SaveUiSettingsUseCase(ui_setting_repo),
        overview_ui=AnnotationOverviewUI(
            list_overview_uc=ListAnnotationsOverviewUseCase(annotation_repo, question_repo)
        ),
        llm_usecase_factory=_create_llm_usecase,
        db_label=db.db_path.name,
    )


def build_conflict_review_ui(db_path: str | Path = DB_PATH) -> ConflictReviewUI:
    """Lắp ráp giao diện dùng 1 lần đối chiếu Trước/Sau cho danh sách câu xung đột đã đóng băng.

    Mục đích: Phục vụ duyệt nhanh các câu xung đột LLM sau khi chỉnh sửa hàng loạt mà không làm phức tạp giao diện chính.
    Nơi dùng: Gọi tại `entrypoint/run_conflict_review_ui.py`.
    """
    db = SqliteDatabase(db_path)
    page_repo = PageRepository(db)
    group_repo = BenchmarkGroupRepository(db)
    question_repo = QaQuestionRepository(db)
    evidence_repo = QaEvidenceRepository(db)
    annotation_repo = QaAnnotationRepository(db)
    ui_setting_repo = UiSettingRepository(db)

    return ConflictReviewUI(
        get_detail_uc=GetQuestionDetailUseCase(
            question_repo, group_repo, evidence_repo, page_repo, annotation_repo
        ),
        update_question_uc=UpdateQuestionUseCase(question_repo),
        save_evidence_uc=SaveEvidenceUseCase(evidence_repo, page_repo),
        delete_evidence_uc=DeleteEvidenceUseCase(evidence_repo),
        save_annotation_uc=SaveAnnotationUseCase(annotation_repo),
        load_ui_settings_uc=LoadUiSettingsUseCase(ui_setting_repo),
        save_ui_settings_uc=SaveUiSettingsUseCase(ui_setting_repo),
        page_repo=page_repo,
    )
