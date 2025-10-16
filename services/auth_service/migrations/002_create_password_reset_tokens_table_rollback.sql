-- Rollback: Drop password_reset_tokens table and indexes
-- This migration reverses 002_create_password_reset_tokens_table.sql

-- Drop indexes
DROP INDEX IF EXISTS ix_password_reset_tokens_expires_at;
DROP INDEX IF EXISTS ix_password_reset_tokens_token;
DROP INDEX IF EXISTS ix_password_reset_tokens_user_id;

-- Drop table
DROP TABLE IF EXISTS password_reset_tokens;
