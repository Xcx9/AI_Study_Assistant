BEGIN;

CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY,
    filename TEXT NOT NULL,
    status TEXT NOT NULL
        CHECK (status IN ('READY', 'PROCESSING', 'FAILED', 'CANCELED')),
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    file_path TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS document_contents (
    document_id UUID PRIMARY KEY
        REFERENCES documents(id) ON DELETE CASCADE,
    raw TEXT NOT NULL,
    pages TEXT[] NOT NULL,
    clean TEXT NOT NULL,
    page_count INTEGER NOT NULL CHECK (page_count >= 0),
    CHECK (page_count = cardinality(pages))
);

COMMIT;
