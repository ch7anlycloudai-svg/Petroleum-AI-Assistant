-- MySQL schema for Petroleum AI Assistant
-- Run this on your MySQL server to create the database.
-- SQLite is used automatically for local development (no setup needed).

CREATE DATABASE IF NOT EXISTS petroleum_ai
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE petroleum_ai;

-- ─── Sessions ───────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS sessions (
    id          VARCHAR(64) PRIMARY KEY,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_active DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─── Chat Messages ──────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS chat_messages (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    session_id          VARCHAR(64) NOT NULL,
    role                VARCHAR(16) NOT NULL,
    content             TEXT NOT NULL,
    structured_response JSON,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
);

-- ─── Uploaded Files ─────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS uploaded_files (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    session_id    VARCHAR(64) NOT NULL,
    original_name VARCHAR(255) NOT NULL,
    stored_name   VARCHAR(255) NOT NULL,
    file_type     VARCHAR(10) NOT NULL,
    file_size     INT NOT NULL,
    uploaded_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES sessions(id) ON DELETE CASCADE
);

-- ─── Indexes ────────────────────────────────────────────────────────────────

CREATE INDEX idx_messages_session ON chat_messages(session_id);
CREATE INDEX idx_files_session    ON uploaded_files(session_id);
CREATE INDEX idx_sessions_active  ON sessions(last_active);
