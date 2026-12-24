PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS benchmark_group (
    group_id    TEXT PRIMARY KEY,
    group_name  TEXT NOT NULL,
    split       TEXT CHECK (split IS NULL OR split IN ('dev', 'test')),
    notes       TEXT
);

CREATE TABLE IF NOT EXISTS qa_question (
    question_id      TEXT PRIMARY KEY,
    group_id         TEXT,
    category         TEXT NOT NULL CHECK (
                         category IN (
                             'historical_place_fact',
                             'name_evolution',
                             'administrative_evolution',
                             'historical_to_current_mapping',
                             'event_place_reasoning',
                             'multi_hop_temporal_qa',
                             'reorganization_2025'
                         )
                     ),
    question         TEXT NOT NULL UNIQUE,
    reference_answer TEXT,
    from_year        INTEGER,
    to_year          INTEGER,
    exact_date       TEXT,
    gold_entities    JSON,
    gold_graph_path  JSON,
    created_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_qa_question_group
        FOREIGN KEY (group_id) REFERENCES benchmark_group (group_id)
        ON UPDATE CASCADE ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS qa_evidence (
    evidence_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    question_id     TEXT NOT NULL,
    evidence_order  INTEGER NOT NULL DEFAULT 1,
    page_id         TEXT,
    external_source TEXT,
    quote           TEXT NOT NULL,
    CONSTRAINT fk_qa_evidence_question
        FOREIGN KEY (question_id) REFERENCES qa_question (question_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_qa_evidence_page
        FOREIGN KEY (page_id) REFERENCES page (page_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT ck_qa_evidence_single_source
        CHECK (
            (page_id IS NOT NULL AND external_source IS NULL)
            OR (page_id IS NULL AND external_source IS NOT NULL)
        )
);

CREATE INDEX IF NOT EXISTS ix_qa_question_group_id ON qa_question (group_id);
CREATE INDEX IF NOT EXISTS ix_qa_question_category ON qa_question (category);
CREATE INDEX IF NOT EXISTS ix_qa_evidence_question_id ON qa_evidence (question_id);
CREATE INDEX IF NOT EXISTS ix_qa_evidence_page_id ON qa_evidence (page_id);
