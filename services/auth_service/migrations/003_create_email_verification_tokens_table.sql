-- Migration: Create email_verification_tokens table for email verification functionality
-- Author: Auth Service
-- Date: 2025-10-14
-- Description: Creates email_verification_tokens table with indexes for efficient token lookup and expiration cleanup

-- Create email_verification_tokens table
CREATE TABLE IF NOT EXISTS email_verification_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(255) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_used BOOLEAN NOT NULL DEFAULT FALSE,
    used_at TIMESTAMP WITH TIME ZONE
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS ix_email_verification_tokens_user_id ON email_verification_tokens(user_id);
CREATE UNIQUE INDEX IF NOT EXISTS ix_email_verification_tokens_token ON email_verification_tokens(token);
CREATE INDEX IF NOT EXISTS ix_email_verification_tokens_expires_at ON email_verification_tokens(expires_at);

-- Add comments for documentation
COMMENT ON TABLE email_verification_tokens IS 'Stores email verification tokens for secure email verification';
COMMENT ON COLUMN email_verification_tokens.id IS 'Unique identifier for the email verification token';
COMMENT ON COLUMN email_verification_tokens.user_id IS 'Foreign key to users table';
COMMENT ON COLUMN email_verification_tokens.token IS 'Unique email verification token string (sent via email)';
COMMENT ON COLUMN email_verification_tokens.email IS 'Email address being verified';
COMMENT ON COLUMN email_verification_tokens.expires_at IS 'Token expiration timestamp (typically 24 hours)';
COMMENT ON COLUMN email_verification_tokens.created_at IS 'Token creation timestamp';
COMMENT ON COLUMN email_verification_tokens.is_used IS 'Whether token has been used for email verification';
COMMENT ON COLUMN email_verification_tokens.used_at IS 'Timestamp when token was used (NULL if unused)';
