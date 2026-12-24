PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

CREATE TABLE IF NOT EXISTS kg_node (
    node_id      TEXT PRIMARY KEY,
    node_type    TEXT NOT NULL CHECK (
                     node_type IN (
                         'PlaceIdentity',
                         'PlaceState',
                         'PlaceName',
                         'AdministrativeUnit',
                         'AdministrativeChange',
                         'HistoricalEvent',
                         'HistoricalPeriod',
                         'SourceDocument',
                         'EvidencePassage',
                         'MappingAssertion'
                     )
                 ),
    name         TEXT NOT NULL,
    norm_name    TEXT NOT NULL,
    from_year    INTEGER,
    to_year      INTEGER,
    from_date    TEXT,
    to_date      TEXT,
    lat          REAL,
    lon          REAL,
    confidence   REAL,
    source_layer TEXT NOT NULL,
    properties   TEXT NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS kg_edge (
    edge_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id    TEXT NOT NULL,
    relation     TEXT NOT NULL CHECK (
                     relation IN (
                         'hasState',
                         'hasName',
                         'partOf',
                         'validDuring',
                         'occurredAt',
                         'changedBy',
                         'successorOf',
                         'correspondsTo',
                         'supportedBy',
                         'derivedFrom'
                     )
                 ),
    target_id    TEXT NOT NULL,
    from_year    INTEGER,
    to_year      INTEGER,
    from_date    TEXT,
    to_date      TEXT,
    confidence   REAL,
    evidence_id  TEXT,
    properties   TEXT NOT NULL DEFAULT '{}',
    CONSTRAINT fk_kg_edge_source
        FOREIGN KEY (source_id) REFERENCES kg_node (node_id)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_kg_edge_target
        FOREIGN KEY (target_id) REFERENCES kg_node (node_id)
        ON UPDATE CASCADE ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_kg_edge_unique
    ON kg_edge (source_id, relation, target_id, COALESCE(evidence_id, ''));

CREATE INDEX IF NOT EXISTS ix_kg_node_type ON kg_node (node_type);
CREATE INDEX IF NOT EXISTS ix_kg_node_norm_name ON kg_node (norm_name);
CREATE INDEX IF NOT EXISTS ix_kg_node_type_norm ON kg_node (node_type, norm_name);
CREATE INDEX IF NOT EXISTS ix_kg_node_years ON kg_node (from_year, to_year);
CREATE INDEX IF NOT EXISTS ix_kg_node_layer ON kg_node (source_layer);

CREATE INDEX IF NOT EXISTS ix_kg_edge_source_rel ON kg_edge (source_id, relation);
CREATE INDEX IF NOT EXISTS ix_kg_edge_target_rel ON kg_edge (target_id, relation);
CREATE INDEX IF NOT EXISTS ix_kg_edge_relation ON kg_edge (relation);
CREATE INDEX IF NOT EXISTS ix_kg_edge_years ON kg_edge (from_year, to_year);
