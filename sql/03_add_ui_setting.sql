PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS ui_setting (
    setting_key   TEXT PRIMARY KEY,
    setting_value TEXT NOT NULL,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
