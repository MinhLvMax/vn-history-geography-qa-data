PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS chunk (
    id         TEXT PRIMARY KEY,
    text       TEXT NOT NULL,
    embed      BLOB,
    metadata   TEXT NOT NULL DEFAULT '{}',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
