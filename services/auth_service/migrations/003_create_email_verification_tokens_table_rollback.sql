-- Rollback: Drop email_verification_tokens table and indexes
-- This migration reverses 003_create_email_verification_tokens_table.sql

-- Drop indexes
DROP INDEX IF EXISTS ix_email_verification_tokens_expires_at;
DROP INDEX IF EXISTS ix_email_verification_tokens_token;
DROP INDEX IF EXISTS ix_email_verification_tokens_user_id;

-- Drop table
DROP TABLE IF EXISTS email_verification_tokens;
