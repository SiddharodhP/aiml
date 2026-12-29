-- =====================================================================
-- SmartFind AIML extension to the DBMS schema (run AFTER SmartFind_DBMS_Schema.sql).
-- Adds image embeddings, captions, predicted category, hidden-detail Q/A and the
-- ownership-check log. Idempotent: safe to run more than once.
-- The app replaces vector(512)/vector(768) with the real model dimensions:
--   CLIP ViT-B/32 = 512, SigLIP base = 768, DINOv2-small descriptor (CLS + GeM) = 768.
-- =====================================================================
CREATE EXTENSION IF NOT EXISTS vector;

ALTER TABLE item ADD COLUMN IF NOT EXISTS clip_embedding        vector(512);
ALTER TABLE item ADD COLUMN IF NOT EXISTS dino_embedding        vector(768);
ALTER TABLE item ADD COLUMN IF NOT EXISTS caption               TEXT;
ALTER TABLE item ADD COLUMN IF NOT EXISTS predicted_category_id INT REFERENCES category(category_id);
ALTER TABLE item ADD COLUMN IF NOT EXISTS hidden_question       TEXT;   -- never shown in the public listing
ALTER TABLE item ADD COLUMN IF NOT EXISTS hidden_answer         TEXT;
ALTER TABLE item ADD COLUMN IF NOT EXISTS colour_probs          TEXT;   -- JSON list, CLIP colour probabilities

ALTER TABLE item_image ADD COLUMN IF NOT EXISTS is_public BOOLEAN NOT NULL DEFAULT TRUE;  -- FALSE = unblurred original

CREATE TABLE IF NOT EXISTS ownership_check (
    check_id     SERIAL      PRIMARY KEY,
    claim_id     INT         NOT NULL REFERENCES claim(claim_id) ON DELETE CASCADE,
    question     TEXT        NOT NULL,
    answer_given TEXT        NOT NULL,
    score        REAL        NOT NULL CHECK (score BETWEEN 0 AND 1),
    passed       BOOLEAN     NOT NULL,
    checked_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_item_clip ON item USING hnsw (clip_embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_item_dino ON item USING hnsw (dino_embedding vector_cosine_ops);
