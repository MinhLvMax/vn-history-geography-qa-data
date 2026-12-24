PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS qa_annotation (
    annotation_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id          TEXT NOT NULL,
    annotator_type       TEXT NOT NULL CHECK (annotator_type IN ('human', 'llm')),
    annotator_id         TEXT NOT NULL,
    role                 TEXT NOT NULL DEFAULT 'annotator' CHECK (
                             role IN ('annotator', 'adjudicator', 'llm_judge')
                         ),
    status               TEXT NOT NULL CHECK (
                             status IN ('verified', 'rejected', 'needs_revision', 'adjudication_required')
                         ),
    correctness          INTEGER CHECK (correctness IS NULL OR correctness IN (0, 1, 2)),
    evidence_sufficiency INTEGER CHECK (evidence_sufficiency IS NULL OR evidence_sufficiency IN (0, 1, 2)),
    temporal_correctness INTEGER CHECK (temporal_correctness IS NULL OR temporal_correctness IN (0, 1, 2)),
    notes                TEXT,
    created_at           DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_qa_annotation_question
        FOREIGN KEY (question_id) REFERENCES qa_question (question_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT uq_qa_annotation_unique_rater
        UNIQUE (question_id, annotator_type, annotator_id, role)
);

CREATE INDEX IF NOT EXISTS ix_qa_annotation_question_id ON qa_annotation (question_id);
CREATE INDEX IF NOT EXISTS ix_qa_annotation_rater ON qa_annotation (annotator_type, annotator_id);
CREATE INDEX IF NOT EXISTS ix_qa_annotation_status ON qa_annotation (status);
