-- ScamAlert Database Initialization Script
-- Ensures required PostgreSQL extensions are enabled

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS vector;

-- Verify vector extension is active
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM pg_extension WHERE extname = 'vector'
    ) THEN
        RAISE NOTICE 'pgvector extension successfully activated.';
    ELSE
        RAISE EXCEPTION 'pgvector extension could not be activated.';
    END IF;
END $$;
