-- ScriptDrop: optional incidents table (not required for Vercel serverless MVP)
-- Run: psql $DATABASE_URL -f migrations/001_create_incidents.sql
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE TABLE IF NOT EXISTS incidents (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    timestamp             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    event_type            TEXT NOT NULL,
    severity              TEXT NOT NULL,
    ip_address            TEXT,
    user_agent            TEXT,
    http_method           TEXT,
    full_request_path     TEXT,
    request_body_snapshot JSONB,
    matched_rule          TEXT,
    payload_sample        TEXT,
    resolution            TEXT,
    notes                 TEXT
);
CREATE INDEX IF NOT EXISTS idx_incidents_ts ON incidents(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_incidents_event ON incidents(event_type);
