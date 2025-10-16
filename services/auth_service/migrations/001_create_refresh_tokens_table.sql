-- Migration: Create refresh_tokens table
-- Date: 2025-10-13
-- Description: Create refresh_tokens table for server-side session management

-- Create refresh_tokens table
CREATE TABLE IF NOT EXISTS refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(255) UNIQUE NOT NULL,
    device_info VARCHAR(512) NOT NULL,
    ip_address VARCHAR(45),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_used_at TIMESTAMPTZ,
    is_revoked BOOLEAN NOT NULL DEFAULT FALSE
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS ix_refresh_tokens_user_id ON refresh_tokens(user_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_refresh_tokens_token_hash ON refresh_tokens(token_hash);
CREATE INDEX IF NOT EXISTS ix_refresh_tokens_expires_at ON refresh_tokens(expires_at);

-- Add comments for documentation
COMMENT ON TABLE refresh_tokens IS 'Stores refresh tokens for user session management with device tracking';
COMMENT ON COLUMN refresh_tokens.id IS 'Primary key UUID';
COMMENT ON COLUMN refresh_tokens.user_id IS 'Foreign key to users table';
COMMENT ON COLUMN refresh_tokens.token_hash IS 'Bcrypt hashed refresh token for secure storage';
COMMENT ON COLUMN refresh_tokens.device_info IS 'User-Agent string for device identification';
COMMENT ON COLUMN refresh_tokens.ip_address IS 'IPv4 or IPv6 address where token was created';
COMMENT ON COLUMN refresh_tokens.expires_at IS 'Token expiration timestamp (7 days from creation)';
COMMENT ON COLUMN refresh_tokens.created_at IS 'Token creation timestamp';
COMMENT ON COLUMN refresh_tokens.last_used_at IS 'Last time token was used for refresh (updated on token refresh)';
COMMENT ON COLUMN refresh_tokens.is_revoked IS 'Whether token has been manually revoked (logout)';
