-- Rollback Migration: Drop refresh_tokens table
-- Date: 2025-10-13
-- Description: Rollback script to remove refresh_tokens table

-- Drop indexes
DROP INDEX IF EXISTS ix_refresh_tokens_expires_at;
DROP INDEX IF EXISTS ix_refresh_tokens_token_hash;
DROP INDEX IF EXISTS ix_refresh_tokens_user_id;

-- Drop table
DROP TABLE IF EXISTS refresh_tokens;
