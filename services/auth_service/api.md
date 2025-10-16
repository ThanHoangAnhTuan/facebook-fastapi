# Authentication Service API Documentation

**Version:** 1.0.0
**Base URL:** `https://api.example.com/api/v1`
**Protocol:** HTTPS only
**Content-Type:** application/json
**Authentication:** JWT Bearer Token (where required)

---

## Table of Contents

1. [Getting Started](#getting-started)
2. [Authentication](#authentication)
3. [Error Handling](#error-handling)
4. [Rate Limiting](#rate-limiting)
5. [Security Best Practices](#security-best-practices)
6. [Input Validation](#input-validation)
7. [Data Models](#data-models)
8. [API Endpoints](#api-endpoints)
   - [Authentication](#auth-endpoints)
   - [Email Verification](#verification-endpoints)
   - [Password Management](#password-endpoints)
   - [Two-Factor Authentication](#2fa-endpoints)
   - [Session Management](#session-endpoints)
   - [OAuth & Social Login](#oauth-endpoints)
   - [Permissions](#permission-endpoints)
   - [Security & Utilities](#security-utilities-endpoints)
9. [OAuth 2.0 Flows](#oauth-20-flows)
10. [Two-Factor Authentication Flows](#two-factor-authentication-flows)
11. [API Usage Examples](#api-usage-examples)
12. [Testing and Troubleshooting](#testing-and-troubleshooting)
13. [Versioning and Idempotency](#versioning-and-idempotency)
14. [Changelog](#changelog)
15. [Support](#support)

---

## Getting Started

This API provides comprehensive authentication and authorization services for the Facebook Clone application. It supports:

- Email/username-based registration and login
- Email and phone verification
- JWT-based token authentication with refresh token rotation
- Two-factor authentication (2FA) with TOTP
- OAuth 2.0 social login (Google, Facebook, Apple, GitHub)
- Session management across multiple devices
- Password reset and change functionality
- Fine-grained permission system
- Security audit logging

### Quick Start

1. **Register a new user**: `POST /api/v1/auth/register`
2. **Verify email**: `POST /api/v1/auth/verify-email`
3. **Login**: `POST /api/v1/auth/login`
4. **Use access token**: Include `Authorization: Bearer <token>` header in protected endpoints
5. **Refresh token**: `POST /api/v1/auth/refresh` before access token expires

---

## Authentication

All protected endpoints require a valid JWT access token in the `Authorization` header:

```
Authorization: Bearer <access_token>
```

### Token Lifetime
- **Access Token**: 15 minutes
- **Refresh Token**: 7 days

### Token Refresh
Before your access token expires, use the refresh endpoint to get new tokens. The old refresh token will be invalidated (token rotation).

---

## Error Handling

### Error Response Format

All error responses follow this structure:

```json
{
  "error_code": 40103001,
  "status_code": 401,
  "message": "Invalid credentials",
  "details": null,
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Error Code Format

Error codes follow the pattern: `[HTTP_CODE][SERVICE_ID][ERROR_SEQ]`

- **HTTP_CODE**: Standard HTTP status code (3 digits)
- **SERVICE_ID**: `03` for Auth Service
- **ERROR_SEQ**: Sequential error number (3 digits)

**Example**: `40103001` = 401 HTTP code, Service 03 (Auth), Error sequence 001

### Complete Error Code Reference

| Error Code | HTTP Status | Message | Description | Client Action |
|------------|-------------|---------|-------------|---------------|
| 20003000 | 200 | Success | Generic success | Continue |
| 20003001 | 200 | Login successful | User authenticated | Store tokens |
| 20003002 | 201 | User registered successfully | Registration complete | Verify email |
| 40003001 | 400 | Email already exists | Duplicate email | Use different email |
| 40003002 | 400 | Username already exists | Duplicate username | Use different username |
| 40003003 | 400 | Phone already exists | Duplicate phone | Use different phone |
| 40003004 | 400 | Already verified | Email already verified | Continue to login |
| 40003005 | 400 | Invalid token | Token is invalid or expired | Request new token |
| 40003006 | 400 | Cannot unlink last login method | User must have at least one auth method | Add password or keep OAuth |
| 40103001 | 401 | Invalid credentials | Username/password incorrect | Check credentials |
| 40103002 | 401 | Email verification required | Unverified account | Verify email first |
| 40103003 | 401 | Invalid or expired access token | Token invalid | Refresh token |
| 40103004 | 401 | Invalid or expired refresh token | Refresh failed | Re-login |
| 40103005 | 401 | Refresh token revoked | Token already used | Re-login (possible attack) |
| 40103006 | 401 | Account locked | Too many failed attempts | Wait 15 min or reset password |
| 40103007 | 401 | Account disabled | Suspended account | Contact support |
| 40103008 | 401 | Current password incorrect | Wrong password | Check password |
| 40303001 | 403 | Insufficient permissions | Missing required permission | Contact admin |
| 40903001 | 409 | Provider account already linked | OAuth account linked to another user | Use different account |
| 42203001 | 422 | Validation failed | Input validation error | Fix validation errors |
| 42903001 | 429 | Rate limit exceeded | Too many requests | Wait and retry |
| 50003001 | 500 | Internal server error | Server error | Retry or contact support |

### Validation Error Format

When validation fails (422), the `details` field contains field-specific errors:

```json
{
  "error_code": 42203001,
  "status_code": 422,
  "message": "Validation failed",
  "details": {
    "errors": [
      {
        "field": "email",
        "message": "Invalid email format",
        "code": "invalid_format"
      },
      {
        "field": "password",
        "message": "Password must contain at least one uppercase letter",
        "code": "password_strength"
      }
    ]
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

---

## Rate Limiting

Rate limits are applied per user (authenticated requests) or per IP address (unauthenticated requests).

### Rate Limit Policy

| Endpoint | Limit | Window |
|----------|-------|--------|
| POST /api/v1/auth/register | 5 requests | per IP per hour |
| POST /api/v1/auth/login | 10 requests | per IP per 15 minutes |
| POST /api/v1/auth/forgot-password | 3 requests | per email per hour |
| POST /api/v1/auth/verify-email | 5 requests | per user per hour |
| POST /api/v1/auth/send-verify-email | 3 requests | per user per hour |
| POST /api/v1/auth/refresh | 60 requests | per user per minute |
| POST /api/v1/auth/change-password | 5 requests | per user per hour |
| POST /api/v1/auth/verify-password | 5 requests | per user per 15 minutes |

### Rate Limit Headers

All responses include rate limit information:

```
X-RateLimit-Limit: 10
X-RateLimit-Remaining: 9
X-RateLimit-Reset: 1697458200
```

### Rate Limit Exceeded Response

When rate limit is exceeded, you'll receive a 429 status:

```json
{
  "error_code": 42903001,
  "status_code": 429,
  "message": "Rate limit exceeded. Please try again later",
  "details": {
    "retry_after": 3600
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

**Response Headers**:
```
Retry-After: 3600
```

---

## Security Best Practices

### Security Headers

All API responses include security headers:

```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000; includeSubDomains
Content-Security-Policy: default-src 'self'
```

### Account Lockout Policy

- **Trigger**: 5 consecutive failed login attempts
- **Lockout Duration**: 15 minutes (automatic unlock)
- **Manual Unlock**: Use password reset flow or contact support
- **Notification**: Security email sent to user

### Token Management

- **Access Token Lifetime**: 15 minutes
- **Refresh Token Lifetime**: 7 days
- **Token Rotation**: New refresh token issued on each refresh (old token invalidated)
- **Reuse Detection**: Automatic logout-all on suspicious refresh token reuse
- **Blacklist**: Tokens immediately invalidated on logout

### Password Policies

- **Minimum Length**: 8 characters
- **Maximum Length**: 128 characters
- **Required Characters**:
  - At least 1 uppercase letter (A-Z)
  - At least 1 lowercase letter (a-z)
  - At least 1 digit (0-9)
  - At least 1 special character (!@#$%^&*(),.?":{}|<>)
- **Password History**: Cannot reuse last 3 passwords
- **Breach Detection**: Passwords checked against haveibeenpwned database
- **Hashing**: Bcrypt with cost factor 12

### Session Security

- **Session Fingerprinting**: IP address + User-Agent + Device ID
- **Anomaly Detection**: Warnings on IP/location changes
- **Concurrent Sessions**: Maximum 5 active devices per user
- **Suspicious Activity**: Automatic logout-all and email notification

### CORS Policy

Allowed origins configured per environment:

```
Access-Control-Allow-Origin: https://app.example.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS
Access-Control-Allow-Headers: Authorization, Content-Type
Access-Control-Max-Age: 86400
```

---

## Input Validation

### Data Type Validation

All fields are validated for correct data type:

- **String fields**: UTF-8 encoded
- **Integer fields**: 32-bit signed integers
- **Boolean fields**: `true` or `false`
- **DateTime fields**: ISO 8601 format (e.g., `2025-10-15T10:30:00Z`)
- **UUID fields**: RFC 4122 format

### Field Constraints

#### Email
- **Format**: RFC 5322 compliant
- **Max Length**: 255 characters
- **Normalization**: Converted to lowercase
- **Example**: `user@example.com`

#### Username
- **Length**: 3-30 characters
- **Allowed Characters**: a-z, A-Z, 0-9, underscore (_)
- **Pattern**: `^[a-zA-Z0-9_]{3,30}$`
- **Normalization**: Converted to lowercase
- **Case Sensitivity**: Case-insensitive comparison
- **Reserved**: admin, root, system, null, undefined
- **Example**: `johndoe123`

#### Password
- **Length**: 8-128 characters
- **Required Characters**:
  - At least 1 uppercase letter (A-Z)
  - At least 1 lowercase letter (a-z)
  - At least 1 digit (0-9)
  - At least 1 special character (!@#$%^&*(),.?":{}|<>)
- **Forbidden Patterns**:
  - Common passwords (password123, qwerty)
  - Sequential characters (abc123, 123abc)
  - Repeated characters (aaaa, 1111)
- **Breach Check**: Checked against haveibeenpwned database
- **Storage**: Bcrypt hash with cost factor 12
- **Example**: `SecurePass123!`

#### Phone Number
- **Format**: E.164 international format
- **Pattern**: `^\+[1-9]\d{1,14}$`
- **Example**: `+12025551234`

### Input Sanitization

All user inputs are sanitized to prevent security vulnerabilities:

- HTML tags stripped from all text fields
- SQL injection prevention via parameterized queries
- XSS prevention via output encoding
- Path traversal prevention (no `../` sequences)
- Command injection prevention (no shell metacharacters)

### Unicode Handling

- **Encoding**: UTF-8 required
- **Normalization**: NFC (Canonical Decomposition + Canonical Composition)
- **Emoji**: Allowed in display name and bio, not in username
- **Right-to-left Characters**: Allowed but sanitized to prevent visual spoofing
- **Zero-width Characters**: Stripped

---

## Data Models

### User Object

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "username": "johndoe123",
  "is_active": true,
  "is_verified": true,
  "two_factor_enabled": false,
  "created_at": "2025-10-15T10:00:00Z",
  "updated_at": "2025-10-15T10:00:00Z",
  "last_login_at": "2025-10-15T12:00:00Z"
}
```

**Field Descriptions**:
- `id`: User's unique identifier (UUID v4)
- `email`: User's email address (lowercase, max 255 chars)
- `username`: User's username (lowercase, 3-30 chars)
- `is_active`: Whether account is active (false if suspended)
- `is_verified`: Whether email has been verified
- `two_factor_enabled`: Whether 2FA is enabled
- `created_at`: Account creation timestamp (UTC)
- `updated_at`: Last account update timestamp (UTC)
- `last_login_at`: Last successful login timestamp (UTC, null if never logged in)

**Security Note**: Password hash, failed login attempts, and other sensitive fields are never returned in API responses.

---

### Token Object

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 900
}
```

**Field Descriptions**:
- `access_token`: JWT access token for API authentication (15 min lifetime)
- `refresh_token`: JWT refresh token for getting new access tokens (7 day lifetime)
- `token_type`: Always `bearer`
- `expires_in`: Access token expiration time in seconds (900)

**JWT Claims (Access Token)**:
```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "roles": ["user"],
  "iat": 1697456400,
  "exp": 1697458200,
  "jti": "unique_token_id"
}
```

---

### Session Object

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440001",
  "device_info": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
  "ip_address": "192.168.1.100",
  "last_used_at": "2025-10-15T12:00:00Z",
  "created_at": "2025-10-15T10:00:00Z",
  "is_current": true
}
```

**Field Descriptions**:
- `id`: Session/refresh token unique identifier
- `device_info`: User-Agent string from client
- `ip_address`: IP address where session was created
- `last_used_at`: Timestamp of last token refresh
- `created_at`: Session creation timestamp
- `is_current`: Whether this is the current session (based on request token)

---

### API Response Object

```json
{
  "error_code": 0,
  "status_code": 200,
  "message": "Success",
  "data": {
    "user": {...}
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc123",
    "page": 1,
    "per_page": 20,
    "total": 100,
    "total_pages": 5
  },
  "links": {
    "self": "/api/v1/auth/sessions?page=1",
    "next": "/api/v1/auth/sessions?page=2",
    "prev": null,
    "first": "/api/v1/auth/sessions?page=1",
    "last": "/api/v1/auth/sessions?page=5"
  }
}
```

**Field Descriptions**:
- `error_code`: `0` for success, error code for failures
- `status_code`: HTTP status code
- `message`: Human-readable message
- `data`: Response data (structure varies by endpoint)
- `meta`: Metadata (timestamp, request ID, pagination info)
- `links`: HATEOAS links for pagination (optional)

---

## API Endpoints

### Auth Endpoints

#### POST /api/v1/auth/register

Register a new user account with email verification.

**Authentication**: None required
**Rate Limiting**: 5 requests per IP per hour
**Idempotency**: Supported via `Idempotency-Key` header

**Request Headers**:
```
Content-Type: application/json
Idempotency-Key: <uuid> (optional but recommended)
```

**Request Body**:
```json
{
  "email": "user@example.com",
  "username": "johndoe123",
  "password": "SecurePass123!"
}
```

**Request Schema**:
- `email` (string, required): Valid email address (max 255 chars)
- `username` (string, required): 3-30 chars, alphanumeric + underscore
- `password` (string, required): 8-128 chars, must include uppercase, lowercase, digit, and special character

**Success Response (201 Created)**:
```json
{
  "error_code": 20003002,
  "status_code": 201,
  "message": "User registered successfully",
  "data": {
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "message": "Registration successful. Please check your email to verify your account."
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

**Response Headers**:
```
Content-Type: application/json; charset=utf-8
X-RateLimit-Limit: 5
X-RateLimit-Remaining: 4
X-RateLimit-Reset: 1697458200
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003001 | Email already exists | Email is already registered |
| 400 | 40003002 | Username already exists | Username is already taken |
| 400 | 40003003 | Phone already exists | Phone is already registered |
| 422 | 42203001 | Validation failed | Input validation error |
| 429 | 42903001 | Rate limit exceeded | Too many registration attempts |

**Error Example (422 Validation)**:
```json
{
  "error_code": 42203001,
  "status_code": 422,
  "message": "Validation failed",
  "details": {
    "errors": [
      {
        "field": "password",
        "message": "Password must contain at least one uppercase letter",
        "code": "password_strength"
      }
    ]
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

**Implementation Details**:
- Password hashed with bcrypt (cost factor 12)
- Email verification token generated (24-hour expiry)
- Verification email sent asynchronously
- Account created with `is_verified=false`
- CAPTCHA required after 3 failed attempts from same IP

**Security Notes**:
- Email existence check performed after validation to prevent timing attacks
- Password checked against haveibeenpwned breach database
- All inputs sanitized to prevent XSS and SQL injection

**Related Endpoints**:
- [POST /api/v1/auth/verify-email](#post-apiv1authverify-email) - Verify email address
- [POST /api/v1/auth/resend-verify-email](#post-apiv1authresend-verify-email) - Resend verification email

---

#### POST /api/v1/auth/login

Authenticate user with email/username and password.

**Authentication**: None required
**Rate Limiting**: 10 requests per IP per 15 minutes

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "identifier": "user@example.com",
  "password": "SecurePass123!"
}
```

**Request Schema**:
- `identifier` (string, required): Email or username
- `password` (string, required): User's password

**Success Response (200 OK)**:
```json
{
  "error_code": 20003001,
  "status_code": 200,
  "message": "Login successful",
  "data": {
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "user@example.com",
      "username": "johndoe123",
      "is_active": true,
      "is_verified": true,
      "two_factor_enabled": false,
      "created_at": "2025-10-15T10:00:00Z",
      "updated_at": "2025-10-15T10:00:00Z",
      "last_login_at": "2025-10-15T12:00:00Z"
    },
    "tokens": {
      "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "token_type": "bearer",
      "expires_in": 900
    }
  },
  "meta": {
    "timestamp": "2025-10-15T12:00:00Z",
    "request_id": "req_abc456"
  }
}
```

**2FA Required Response (200 OK)**:

If user has 2FA enabled, you'll receive a temporary token instead of access tokens:

```json
{
  "error_code": 20003022,
  "status_code": 200,
  "message": "2FA verification required",
  "data": {
    "requires_2fa": true,
    "temp_token": "temp_abc123xyz",
    "expires_in": 300
  },
  "meta": {
    "timestamp": "2025-10-15T12:00:00Z",
    "request_id": "req_abc456"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103001 | Invalid credentials | Username/password incorrect (generic message) |
| 401 | 40103002 | Email verification required | User must verify email before login |
| 401 | 40103006 | Account locked | Too many failed login attempts (15 min lockout) |
| 401 | 40103007 | Account disabled | Account has been suspended |
| 429 | 42903001 | Rate limit exceeded | Too many login attempts |

**Implementation Details**:
- Failed attempts increment counter (locks account after 5 failures)
- Successful login resets failed_attempts counter
- Updates last_login_at and last_login_ip fields
- Creates new session with device fingerprint
- New device detected triggers security notification email

**Security Notes**:
- Generic error message used for invalid credentials (doesn't reveal if email/username exists)
- Account locked for 15 minutes after 5 failed attempts
- Security event logged for all login attempts (success and failure)
- Session fingerprinting includes: IP, User-Agent, Device ID

**Related Endpoints**:
- [POST /api/v1/auth/2fa/verify-login](#post-apiv1auth2faverify-login) - Complete 2FA login
- [POST /api/v1/auth/logout](#post-apiv1authlogout) - Logout current session
- [POST /api/v1/auth/refresh](#post-apiv1authrefresh) - Refresh access token

---

#### POST /api/v1/auth/logout

Logout from current device (revokes current session's refresh token).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 10 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**: None required

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Logout successful",
  "data": null,
  "meta": {
    "timestamp": "2025-10-15T13:00:00Z",
    "request_id": "req_abc789"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many logout attempts |

**Implementation Details**:
- Revokes current refresh token (marks as used in database)
- Adds access token to Redis blacklist (TTL = remaining token lifetime)
- Updates session last_used_at timestamp
- Logs security event

**Security Notes**:
- Access token immediately blacklisted (cannot be reused)
- Refresh token marked as used (cannot refresh)
- Other active sessions remain valid
- Security event logged with IP and device info

**Related Endpoints**:
- [POST /api/v1/auth/logout-all](#post-apiv1authlogout-all) - Logout from all devices
- [GET /api/v1/auth/sessions](#get-apiv1authsessions) - View all active sessions

---

#### POST /api/v1/auth/logout-all

Logout from all devices (revokes all user's refresh tokens).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 3 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**: None required

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Logged out from all devices successfully",
  "data": {
    "sessions_revoked": 5
  },
  "meta": {
    "timestamp": "2025-10-15T13:00:00Z",
    "request_id": "req_abc790"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many logout-all attempts |

**Implementation Details**:
- Revokes ALL refresh tokens for user (marks as used in database)
- Adds user to blacklist (rejects all tokens issued before this timestamp)
- Sends security notification email
- Logs security event with high severity

**Security Notes**:
- Immediate effect (all tokens invalid within seconds via distributed cache)
- Security notification sent to user's email
- Recommended after password change or suspicious activity
- User must login again on all devices

**Related Endpoints**:
- [POST /api/v1/auth/logout](#post-apiv1authlogout) - Logout from current device only
- [GET /api/v1/auth/sessions](#get-apiv1authsessions) - View all active sessions before logout

---

#### POST /api/v1/auth/refresh

Refresh access token using refresh token (implements token rotation).

**Authentication**: None required (uses refresh token)
**Rate Limiting**: 60 requests per user per minute

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Request Schema**:
- `refresh_token` (string, required): Valid refresh token from login

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Token refreshed successfully",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 900
  },
  "meta": {
    "timestamp": "2025-10-15T12:15:00Z",
    "request_id": "req_abc791"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103004 | Invalid or expired refresh token | Refresh token invalid or expired |
| 401 | 40103005 | Refresh token revoked | Token already used (possible attack detected) |
| 429 | 42903001 | Rate limit exceeded | Too many refresh attempts |

**Implementation Details**:
- Validates refresh token exists in database
- Checks token not expired (7 day lifetime)
- Checks token not already used
- **Token Reuse Detection**:
  - If token used < 30s ago: Allow (race condition tolerance)
  - If token used > 30s ago: **SECURITY BREACH** - Revoke all sessions, send email alert
- Marks old refresh token as used
- Generates new access token (15 min expiry)
- Generates new refresh token (7 day expiry) - **Token Rotation**
- Links new token to old token (for audit trail)
- Updates session last_used_at timestamp

**Security Notes**:
- Token rotation prevents refresh token theft
- Reuse detection identifies stolen tokens
- All sessions revoked if attack detected
- IP and User-Agent changes logged and monitored
- Anomaly detection for unusual geolocation changes

**Related Endpoints**:
- [POST /api/v1/auth/login](#post-apiv1authlogin) - Initial login to get tokens
- [POST /api/v1/auth/logout](#post-apiv1authlogout) - Logout current session

---

### Verification Endpoints

#### POST /api/v1/auth/send-verify-email

Send email verification link/code to user's email address.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 3 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**: None required

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Verification email sent successfully",
  "data": {
    "email": "user@example.com",
    "expires_in": 86400
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc792"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003004 | Already verified | Email already verified |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many verification email requests |

**Implementation Details**:
- Generates secure random token (24-hour expiry)
- Hashes token before storing in database
- Queues email for async sending
- Email contains verification link: `/verify-email?token=xxx`
- Logs activity for audit trail

**Related Endpoints**:
- [POST /api/v1/auth/verify-email](#post-apiv1authverify-email) - Verify email with token
- [POST /api/v1/auth/resend-verify-email](#post-apiv1authresend-verify-email) - Resend verification

---

#### POST /api/v1/auth/verify-email

Verify user's email address using verification token.

**Authentication**: None required
**Rate Limiting**: 5 requests per hour

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "token": "email_verification_token_from_email"
}
```

**Request Schema**:
- `token` (string, required): Email verification token from email link

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Email verified successfully",
  "data": {
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "verified": true
  },
  "meta": {
    "timestamp": "2025-10-15T11:00:00Z",
    "request_id": "req_abc793"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003005 | Invalid token | Token is invalid or expired |
| 400 | 40003004 | Already verified | Email already verified |
| 429 | 42903001 | Rate limit exceeded | Too many verification attempts |

**Implementation Details**:
- Validates token exists and not expired (24-hour lifetime)
- Validates token not already used
- Updates user: `email_verified = true`, `email_verified_at = now`
- Marks token as used (prevents reuse)
- Sends welcome email
- Grants additional permissions for verified users
- Logs verification event

**Security Notes**:
- Token can only be used once
- Token expires after 24 hours
- Token is hashed in database

**Related Endpoints**:
- [POST /api/v1/auth/send-verify-email](#post-apiv1authsend-verify-email) - Request new verification email

---

#### POST /api/v1/auth/resend-verify-email

Resend email verification (alias for send-verify-email).

See [POST /api/v1/auth/send-verify-email](#post-apiv1authsend-verify-email) for details.

---

#### POST /api/v1/auth/send-verify-phone

Send SMS verification code to user's phone number.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 3 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "phone": "+12025551234"
}
```

**Request Schema**:
- `phone` (string, required): Phone number in E.164 format

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Verification code sent successfully",
  "data": {
    "phone": "+12025551234",
    "expires_in": 600
  },
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc794"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003004 | Already verified | Phone already verified |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 422 | 42203001 | Validation failed | Invalid phone format |
| 429 | 42903001 | Rate limit exceeded | Too many SMS requests |

**Implementation Details**:
- Generates 6-digit random code
- Code expires after 10 minutes
- Hashes code before storing in database
- Sends SMS via Twilio/AWS SNS (async)
- Logs activity

**Related Endpoints**:
- [POST /api/v1/auth/verify-phone](#post-apiv1authverify-phone) - Verify phone with code

---

#### POST /api/v1/auth/verify-phone

Verify user's phone number using SMS verification code.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 5 requests per 15 minutes

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "code": "123456"
}
```

**Request Schema**:
- `code` (string, required): 6-digit verification code from SMS

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Phone verified successfully",
  "data": {
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "phone": "+12025551234",
    "verified": true
  },
  "meta": {
    "timestamp": "2025-10-15T10:35:00Z",
    "request_id": "req_abc795"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003005 | Invalid code | Code is incorrect or expired |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 401 | 40103006 | Account locked | Too many failed attempts (5 max) |
| 429 | 42903001 | Rate limit exceeded | Too many verification attempts |

**Implementation Details**:
- Validates code correct and not expired (10 min lifetime)
- Maximum 5 attempts per code (locks after 5 failures)
- Updates user: `phone_verified = true`, `phone_verified_at = now`
- Marks code as used
- Logs verification event

---

#### POST /api/v1/auth/resend-verify-phone

Resend phone verification code (alias for send-verify-phone).

See [POST /api/v1/auth/send-verify-phone](#post-apiv1authsend-verify-phone) for details.

---

### Password Endpoints

#### POST /api/v1/auth/forgot-password

Request password reset link/token (for forgot password flow).

**Authentication**: None required
**Rate Limiting**: 3 requests per email per hour

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "email": "user@example.com"
}
```

**Request Schema**:
- `email` (string, required): User's email address

**Success Response (200 OK)**:

**IMPORTANT**: Always returns 200 OK, even if email doesn't exist (security - prevents user enumeration).

```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "If the email exists, a password reset link has been sent",
  "data": null,
  "meta": {
    "timestamp": "2025-10-15T10:30:00Z",
    "request_id": "req_abc796"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 422 | 42203001 | Validation failed | Invalid email format |
| 429 | 42903001 | Rate limit exceeded | Too many reset requests |

**Implementation Details**:
- Generates secure random token (32-64 bytes)
- Token expires after 1 hour
- Hashes token before storing in database
- Queues password reset email (async)
- Email contains reset link: `/reset-password?token=xxx`
- Logs password reset request with IP address

**Security Notes**:
- Always returns 200 OK (doesn't reveal if email exists)
- Generic success message used
- Rate limited per email address
- Reset token single-use only
- Logs security event for audit trail

**Related Endpoints**:
- [POST /api/v1/auth/reset-password](#post-apiv1authreset-password) - Reset password with token

---

#### POST /api/v1/auth/reset-password

Reset password using password reset token.

**Authentication**: None required
**Rate Limiting**: 5 requests per hour

**Request Headers**:
```
Content-Type: application/json
```

**Request Body**:
```json
{
  "token": "password_reset_token_from_email",
  "new_password": "NewSecurePass456!"
}
```

**Request Schema**:
- `token` (string, required): Password reset token from email
- `new_password` (string, required): New password (must meet password policy)

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Password reset successfully",
  "data": {
    "message": "Your password has been reset. Please login with your new password."
  },
  "meta": {
    "timestamp": "2025-10-15T11:00:00Z",
    "request_id": "req_abc797"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003005 | Invalid token | Token is invalid or expired |
| 422 | 42203001 | Validation failed | Password doesn't meet requirements |
| 429 | 42903001 | Rate limit exceeded | Too many reset attempts |

**Implementation Details**:
- Validates token exists and not expired (1-hour lifetime)
- Validates token not already used
- Validates new password meets strength requirements
- Optional: Checks password not same as last 3 passwords
- Hashes new password with bcrypt (cost 12)
- Updates user password
- Marks token as used
- **Revokes all sessions** (logout from all devices)
- Sends password change confirmation email
- Logs password reset event

**Security Notes**:
- Token single-use only
- All sessions revoked (forces re-login on all devices)
- Security notification sent to email
- Password checked against haveibeenpwned database

**Related Endpoints**:
- [POST /api/v1/auth/forgot-password](#post-apiv1authforgot-password) - Request password reset
- [POST /api/v1/auth/login](#post-apiv1authlogin) - Login with new password

---

#### POST /api/v1/auth/change-password

Change password for authenticated user.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 5 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "old_password": "OldPass123!",
  "new_password": "NewPass456!"
}
```

**Request Schema**:
- `old_password` (string, required): Current password
- `new_password` (string, required): New password (must meet password policy)

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Password changed successfully",
  "data": {
    "sessions_revoked": 4
  },
  "meta": {
    "timestamp": "2025-10-15T11:30:00Z",
    "request_id": "req_abc798"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103008 | Current password incorrect | Old password is wrong |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 422 | 42203001 | Validation failed | New password doesn't meet requirements |
| 429 | 42903001 | Rate limit exceeded | Too many change attempts |

**Implementation Details**:
- Verifies old password is correct
- Validates new password meets strength requirements
- Validates new password different from old password
- Optional: Validates new password not in last 3 passwords (password history)
- Hashes new password with bcrypt (cost 12)
- Updates user password
- Optional: Revokes other sessions (keeps current session)
- Sends password change confirmation email
- Logs password change event

**Security Notes**:
- Requires current password (prevents unauthorized changes)
- Optional: Revoke other sessions (logout other devices)
- Current session remains valid
- Security notification sent to email

**Related Endpoints**:
- [POST /api/v1/auth/verify-password](#post-apiv1authverify-password) - Verify password before sensitive actions

---

#### POST /api/v1/auth/verify-password

Verify user's password before performing sensitive actions (e.g., changing email, enabling 2FA).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 5 requests per user per 15 minutes

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "password": "CurrentPass123!"
}
```

**Request Schema**:
- `password` (string, required): User's current password

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Password verified successfully",
  "data": {
    "verified": true,
    "verification_token": "verify_abc123xyz",
    "expires_in": 300
  },
  "meta": {
    "timestamp": "2025-10-15T12:00:00Z",
    "request_id": "req_abc799"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103008 | Incorrect password | Password is wrong |
| 401 | 40103006 | Account locked | Too many failed attempts (5 max in 15 min) |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many verification attempts |

**Implementation Details**:
- Verifies password hash matches
- On failure: Increments failed_attempts counter
- On failure: Locks account after 5 failures (15 min lockout)
- On success: Generates short-lived verification token (5-10 min expiry)
- Verification token stored in Redis: `password_verified:{user_id}:{token}`
- On success: Resets failed_attempts counter
- Logs password verification event

**Security Notes**:
- Verification token short-lived (5-10 minutes)
- Account locked after 5 failed attempts
- Use verification token for subsequent sensitive operations
- Logs all verification attempts

**Usage Example**:
```
1. POST /api/v1/auth/verify-password → Get verification_token
2. POST /api/v1/auth/2fa/enable with verification_token → Enable 2FA
```

---

#### POST /api/v1/auth/set-password

Set password for OAuth-only users (users who registered via social login).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 5 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "password": "NewPass123!"
}
```

**Request Schema**:
- `password` (string, required): New password (must meet password policy)

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Password set successfully",
  "data": {
    "message": "You can now login with your email and password"
  },
  "meta": {
    "timestamp": "2025-10-15T12:30:00Z",
    "request_id": "req_abc800"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003001 | Password already set | User already has a password |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 422 | 42203001 | Validation failed | Password doesn't meet requirements |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Checks user doesn't already have password
- Validates password meets strength requirements
- Hashes password with bcrypt (cost 12)
- Updates user password field
- Sends notification email
- Logs event

**Security Notes**:
- Allows OAuth users to add password authentication
- Enables multiple login methods (OAuth + password)

---

### 2FA Endpoints

#### POST /api/v1/auth/2fa/enable

Enable two-factor authentication (TOTP) for user account.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 5 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "password": "CurrentPass123!"
}
```

**Request Schema**:
- `password` (string, required): User's current password (for verification)

**Success Response (200 OK)**:
```json
{
  "error_code": 20003020,
  "status_code": 200,
  "message": "2FA setup initiated",
  "data": {
    "secret": "JBSWY3DPEHPK3PXP",
    "qr_code_url": "otpauth://totp/FacebookClone:user@example.com?secret=JBSWY3DPEHPK3PXP&issuer=FacebookClone",
    "backup_codes": [
      "12345678",
      "23456789",
      "34567890",
      "45678901",
      "56789012",
      "67890123",
      "78901234",
      "89012345",
      "90123456",
      "01234567"
    ],
    "requires_verification": true
  },
  "meta": {
    "timestamp": "2025-10-15T13:00:00Z",
    "request_id": "req_abc801"
  }
}
```

**Response Headers**:
```
Content-Type: application/json; charset=utf-8
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003004 | 2FA already enabled | User already has 2FA active |
| 401 | 40103008 | Current password incorrect | Password verification failed |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Verifies user's password before setup
- Generates TOTP secret (base32 encoded)
- Generates QR code URL for authenticator apps
- Generates 10 backup codes (8 characters each)
- Hashes and stores backup codes in database
- 2FA not yet active (requires verification)
- Logs 2FA setup initiation

**Security Notes**:
- Requires password verification
- Secret shown only once (user must save)
- Backup codes shown only once (user must save)
- QR code contains: protocol (otpauth), type (totp), label (email), secret, issuer

**Next Step**:
User must scan QR code with authenticator app (Google Authenticator, Authy, etc.) and verify with code.

**Related Endpoints**:
- [POST /api/v1/auth/2fa/verify](#post-apiv1auth2faverify) - Verify and activate 2FA
- [POST /api/v1/auth/2fa/disable](#post-apiv1auth2fadisable) - Disable 2FA

---

#### POST /api/v1/auth/2fa/verify

Verify TOTP code to activate 2FA or complete 2FA login.

**Authentication**: Depends on context
**Rate Limiting**: 10 requests per 15 minutes

**Context 1: Activating 2FA (Requires Bearer Token)**

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "code": "123456"
}
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003021,
  "status_code": 200,
  "message": "2FA enabled successfully",
  "data": {
    "two_factor_enabled": true
  },
  "meta": {
    "timestamp": "2025-10-15T13:05:00Z",
    "request_id": "req_abc802"
  }
}
```

**Context 2: Completing 2FA Login (Uses Temp Token)**

See [Two-Factor Authentication Flows](#two-factor-authentication-flows) section for complete flow.

**Request Body**:
```json
{
  "temp_token": "temp_abc123xyz",
  "code": "123456"
}
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003001,
  "status_code": 200,
  "message": "Login successful",
  "data": {
    "user": {...},
    "tokens": {
      "access_token": "...",
      "refresh_token": "...",
      "token_type": "bearer",
      "expires_in": 900
    }
  },
  "meta": {
    "timestamp": "2025-10-15T13:05:00Z",
    "request_id": "req_abc803"
  }
}
```

**Request Schema**:
- `code` (string, required): 6-digit TOTP code from authenticator app
- `temp_token` (string, required for login): Temporary token from login endpoint

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003005 | Invalid code | Code is incorrect or expired |
| 401 | 40103003 | Invalid or expired access token | Token is invalid (activation) |
| 401 | 40103004 | Invalid or expired temp token | Temp token invalid (login) |
| 429 | 42903001 | Rate limit exceeded | Too many verification attempts |

**Implementation Details**:
- Validates TOTP code (time-based, window ±1)
- Prevents replay attacks (tracks used codes)
- For activation: Sets `two_factor_enabled = true`, saves secret
- For login: Generates access/refresh tokens, creates session
- Logs 2FA verification event

**Security Notes**:
- TOTP window ±1 (allows for time drift)
- Code can only be used once (replay protection)
- Temp token expires after 5 minutes

---

#### POST /api/v1/auth/2fa/verify-login

Alias for POST /api/v1/auth/2fa/verify (when completing 2FA login).

See [POST /api/v1/auth/2fa/verify](#post-apiv1auth2faverify) Context 2 for details.

---

#### POST /api/v1/auth/2fa/disable

Disable two-factor authentication for user account.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 5 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "password": "CurrentPass123!",
  "code": "123456"
}
```

**Request Schema**:
- `password` (string, required): User's current password
- `code` (string, required): Current 2FA code or backup code

**Success Response (200 OK)**:
```json
{
  "error_code": 20003023,
  "status_code": 200,
  "message": "2FA disabled successfully",
  "data": {
    "two_factor_enabled": false,
    "sessions_revoked": 5
  },
  "meta": {
    "timestamp": "2025-10-15T14:00:00Z",
    "request_id": "req_abc804"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003005 | Invalid code | 2FA code incorrect |
| 401 | 40103008 | Current password incorrect | Password verification failed |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Requires both password and 2FA code (double verification)
- Verifies password correct
- Verifies 2FA code or backup code correct
- Sets `two_factor_enabled = false`
- Deletes TOTP secret from database
- Deletes all backup codes
- **Revokes all sessions** (logout from all devices)
- Sends security warning email
- Logs 2FA disable event (high severity)

**Security Notes**:
- Requires password + 2FA code (prevents unauthorized disable)
- All sessions revoked (forces re-login)
- Security notification sent
- High-severity security event logged

---

#### POST /api/v1/auth/2fa/backup-codes/regenerate

Generate new backup codes (revokes old codes).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 3 requests per user per day

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "password": "CurrentPass123!"
}
```

**Request Schema**:
- `password` (string, required): User's current password (for verification)

**Success Response (200 OK)**:
```json
{
  "error_code": 20003024,
  "status_code": 200,
  "message": "Backup codes regenerated successfully",
  "data": {
    "backup_codes": [
      "newcode01",
      "newcode02",
      "newcode03",
      "newcode04",
      "newcode05",
      "newcode06",
      "newcode07",
      "newcode08",
      "newcode09",
      "newcode10"
    ]
  },
  "meta": {
    "timestamp": "2025-10-15T14:30:00Z",
    "request_id": "req_abc805"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003006 | 2FA not enabled | User doesn't have 2FA active |
| 401 | 40103008 | Current password incorrect | Password verification failed |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Requires password verification
- Checks 2FA is enabled
- Generates 10 new backup codes
- **Immediately revokes all old backup codes**
- Hashes and stores new codes
- Logs backup code regeneration

**Security Notes**:
- Old codes immediately invalid
- Codes shown only once (user must save)
- Requires password verification
- Rate limited to prevent abuse

---

### Session Endpoints

#### GET /api/v1/auth/sessions

Get list of active sessions (logged-in devices) for current user.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 60 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `page` (integer, optional): Page number (default: 1, min: 1)
- `per_page` (integer, optional): Items per page (default: 20, min: 1, max: 100)
- `sort` (string, optional): Sort field:direction (default: `last_used_at:desc`)
  - Allowed values: `last_used_at:desc`, `last_used_at:asc`, `created_at:desc`, `created_at:asc`

**Request Example**:
```
GET /api/v1/auth/sessions?page=1&per_page=10&sort=last_used_at:desc
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003004,
  "status_code": 200,
  "message": "Active sessions retrieved successfully",
  "data": {
    "sessions": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "device_info": "Chrome on Windows",
        "ip_address": "192.168.1.100",
        "location": {
          "city": "New York",
          "country": "US"
        },
        "last_used_at": "2025-10-15T14:00:00Z",
        "created_at": "2025-10-15T10:00:00Z",
        "is_current": true
      },
      {
        "id": "550e8400-e29b-41d4-a716-446655440002",
        "device_info": "Safari on iPhone",
        "ip_address": "192.168.1.101",
        "location": {
          "city": "New York",
          "country": "US"
        },
        "last_used_at": "2025-10-14T20:00:00Z",
        "created_at": "2025-10-14T18:00:00Z",
        "is_current": false
      }
    ]
  },
  "meta": {
    "page": 1,
    "per_page": 10,
    "total_items": 2,
    "total_pages": 1,
    "has_next": false,
    "has_prev": false,
    "timestamp": "2025-10-15T14:30:00Z",
    "request_id": "req_abc806"
  },
  "links": {
    "self": "/api/v1/auth/sessions?page=1&per_page=10",
    "first": "/api/v1/auth/sessions?page=1&per_page=10",
    "last": "/api/v1/auth/sessions?page=1&per_page=10",
    "next": null,
    "prev": null
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 422 | 42203001 | Validation failed | Invalid query parameters |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Queries all active (non-revoked, non-expired) refresh tokens for user
- Parses User-Agent to extract device name, browser, OS
- Performs GeoIP lookup for location (city, country)
- Marks current session based on request token
- Sorts by last_used_at descending by default
- Supports pagination

**Related Endpoints**:
- [DELETE /api/v1/auth/sessions/:id](#delete-apiv1authsessionsid) - Logout specific device
- [POST /api/v1/auth/logout-all](#post-apiv1authlogout-all) - Logout all devices

---

#### DELETE /api/v1/auth/sessions/:id

Logout from a specific device (revoke specific session).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 10 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
```

**Path Parameters**:
- `id` (string, required): Session ID (from GET /sessions)

**Request Example**:
```
DELETE /api/v1/auth/sessions/550e8400-e29b-41d4-a716-446655440002
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Session revoked successfully",
  "data": {
    "session_id": "550e8400-e29b-41d4-a716-446655440002"
  },
  "meta": {
    "timestamp": "2025-10-15T15:00:00Z",
    "request_id": "req_abc807"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003007 | Cannot revoke current session | Use /logout for current session |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 404 | 40403001 | Session not found | Session doesn't exist or doesn't belong to user |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Validates session belongs to current user
- Prevents revoking current session (must use /logout)
- Revokes refresh token (marks as used)
- Optional: Sends email notification ("Device X was logged out")
- Logs session revocation event

**Security Notes**:
- Cannot revoke current session (use /logout instead)
- Optional email notification
- Immediate effect (token invalid within seconds)

**Related Endpoints**:
- [GET /api/v1/auth/sessions](#get-apiv1authsessions) - List all sessions
- [POST /api/v1/auth/logout](#post-apiv1authlogout) - Logout current session

---

### OAuth Endpoints

#### GET /api/v1/auth/oauth/:provider

Initiate OAuth flow (redirect to provider authorization page).

**Authentication**: None required
**Rate Limiting**: 60 requests per IP per minute

**Path Parameters**:
- `provider` (string, required): OAuth provider
  - Allowed values: `google`, `facebook`, `apple`, `github`

**Query Parameters**: None

**Request Example**:
```
GET /api/v1/auth/oauth/google
```

**Success Response (302 Redirect)**:

Redirects to provider's authorization page:

```
Location: https://accounts.google.com/o/oauth2/v2/auth?
  client_id=<client_id>
  &redirect_uri=https://api.example.com/api/v1/auth/oauth/google/callback
  &response_type=code
  &scope=email profile
  &state=<random_state>
  &code_challenge=<code_challenge>
  &code_challenge_method=S256
```

**Alternative Response (200 OK)**: Returns authorization URL for client-side redirect

```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Authorization URL generated",
  "data": {
    "authorization_url": "https://accounts.google.com/o/oauth2/v2/auth?..."
  },
  "meta": {
    "timestamp": "2025-10-15T15:30:00Z",
    "request_id": "req_abc808"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003008 | Invalid provider | Provider not supported |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Validates provider is supported (google, facebook, apple, github)
- Generates random state parameter (CSRF protection)
- Stores state in Redis (10-minute TTL)
- Generates PKCE code_challenge and code_verifier
- Builds authorization URL with client_id, redirect_uri, scope, state, PKCE
- Redirects user to provider's authorization page

**Security Notes**:
- State parameter prevents CSRF attacks
- PKCE (Proof Key for Code Exchange) prevents authorization code interception
- State stored in Redis with short TTL

**Related Endpoints**:
- [GET /api/v1/auth/oauth/:provider/callback](#get-apiv1authoauthprovidercallback) - OAuth callback handler

---

#### GET /api/v1/auth/oauth/:provider/callback

Handle OAuth callback from provider (exchange code for tokens).

**Authentication**: None required
**Rate Limiting**: 60 requests per IP per minute

**Path Parameters**:
- `provider` (string, required): OAuth provider (google, facebook, apple, github)

**Query Parameters**:
- `code` (string, required): Authorization code from provider
- `state` (string, required): State parameter (CSRF protection)

**Request Example**:
```
GET /api/v1/auth/oauth/google/callback?code=4/0AX4XfWh...&state=abc123xyz
```

**Success Response (302 Redirect)**: Redirects to client app with tokens

```
Location: https://app.example.com/auth/callback?
  access_token=<access_token>
  &refresh_token=<refresh_token>
  &expires_in=900
```

**Alternative Response (200 OK)**: Returns tokens directly

```json
{
  "error_code": 20003001,
  "status_code": 200,
  "message": "Login successful",
  "data": {
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "user@gmail.com",
      "username": "user_gmail_com",
      "is_active": true,
      "is_verified": true,
      "two_factor_enabled": false,
      "created_at": "2025-10-15T15:30:00Z",
      "updated_at": "2025-10-15T15:30:00Z",
      "last_login_at": "2025-10-15T15:30:00Z"
    },
    "tokens": {
      "access_token": "...",
      "refresh_token": "...",
      "token_type": "bearer",
      "expires_in": 900
    }
  },
  "meta": {
    "timestamp": "2025-10-15T15:30:00Z",
    "request_id": "req_abc809"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003005 | Invalid state | State parameter invalid or expired |
| 400 | 40003009 | Authorization failed | User denied permission or code invalid |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
1. Validates state parameter exists in Redis
2. Exchanges authorization code for access token (POST to provider's token endpoint)
3. Fetches user info from provider (email, name, profile picture)
4. Finds or creates user:
   - If email exists: Links OAuth provider to existing account
   - If email doesn't exist: Creates new user account, sets `is_verified=true`
5. Links social account (stores provider_id, provider_user_id)
6. Generates JWT access/refresh tokens
7. Creates session
8. Redirects to client app with tokens

**Security Notes**:
- State validation prevents CSRF
- PKCE prevents authorization code interception
- OAuth access tokens not stored (only used to fetch user info)
- Email automatically verified (trusted provider)

**Related Endpoints**:
- [GET /api/v1/auth/oauth/:provider](#get-apiv1authoauthprovider) - Initiate OAuth flow
- [POST /api/v1/auth/social/link](#post-apiv1authsociallink) - Link additional OAuth account

---

#### POST /api/v1/auth/social/link

Link additional OAuth provider to existing account.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 10 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "provider": "google",
  "code": "4/0AX4XfWh..."
}
```

**Request Schema**:
- `provider` (string, required): OAuth provider (google, facebook, apple, github)
- `code` (string, required): Authorization code from OAuth flow

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Provider linked successfully",
  "data": {
    "provider": "google",
    "email": "user@gmail.com"
  },
  "meta": {
    "timestamp": "2025-10-15T16:00:00Z",
    "request_id": "req_abc810"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 409 | 40903001 | Provider account already linked | OAuth account already linked to another user |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- User must be already logged in
- Exchanges OAuth code for access token
- Fetches user info from provider
- Checks provider account not already linked to another user
- Links provider to current user account
- Logs social link event

**Security Notes**:
- Prevents duplicate OAuth account linking
- Allows multiple OAuth providers per user
- Enables multiple login methods

**Related Endpoints**:
- [DELETE /api/v1/auth/social/unlink/:provider](#delete-apiv1authsocialunlinkprovider) - Unlink OAuth provider

---

#### DELETE /api/v1/auth/social/unlink/:provider

Unlink OAuth provider from account.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 10 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
```

**Path Parameters**:
- `provider` (string, required): OAuth provider to unlink (google, facebook, apple, github)

**Request Example**:
```
DELETE /api/v1/auth/social/unlink/google
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Provider unlinked successfully",
  "data": {
    "provider": "google"
  },
  "meta": {
    "timestamp": "2025-10-15T16:30:00Z",
    "request_id": "req_abc811"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 400 | 40003006 | Cannot unlink last login method | User must have password or another OAuth provider |
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 404 | 40403002 | Provider not linked | Provider not linked to user account |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Checks user has at least one other login method (password or another OAuth)
- Prevents unlinking last authentication method
- Deletes OAuth provider link from database
- Logs social unlink event

**Security Notes**:
- Prevents account lockout (requires at least one auth method)
- User must have password OR another linked OAuth provider

---

### Permission Endpoints

#### GET /api/v1/auth/permissions

Get all permissions for current user.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 60 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Permissions retrieved successfully",
  "data": {
    "permissions": [
      "post:create",
      "post:read",
      "post:update",
      "post:delete",
      "comment:create",
      "comment:read"
    ]
  },
  "meta": {
    "timestamp": "2025-10-15T17:00:00Z",
    "request_id": "req_abc812"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Fetches all permissions assigned to user's roles
- Returns flat array of permission strings
- Format: `resource:action` (e.g., `post:create`)

---

#### POST /api/v1/auth/permissions/check

Check if user has specific permission(s).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 120 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request Body**:
```json
{
  "permission": "post:create"
}
```

**Request Schema**:
- `permission` (string, required): Permission to check (format: `resource:action`)
- `permissions` (array, optional): Multiple permissions to check (alternative to single permission)

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Permission check completed",
  "data": {
    "permission": "post:create",
    "has_permission": true
  },
  "meta": {
    "timestamp": "2025-10-15T17:30:00Z",
    "request_id": "req_abc813"
  }
}
```

**Multiple Permissions Response**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Permission check completed",
  "data": {
    "permissions": {
      "post:create": true,
      "post:delete": false,
      "admin:access": false
    }
  },
  "meta": {
    "timestamp": "2025-10-15T17:30:00Z",
    "request_id": "req_abc814"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 422 | 42203001 | Validation failed | Invalid permission format |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Checks if user's roles include specified permission(s)
- Returns boolean for single permission
- Returns object with permission: boolean for multiple permissions
- Fast lookup using cached user permissions

---

### Security Utilities Endpoints

#### GET /api/v1/auth/login-history

Get login history for current user (successful and failed attempts).

**Authentication**: Required (Bearer token)
**Rate Limiting**: 30 requests per user per hour

**Request Headers**:
```
Authorization: Bearer <access_token>
```

**Query Parameters**:
- `page` (integer, optional): Page number (default: 1)
- `per_page` (integer, optional): Items per page (default: 20, max: 50)
- `status` (string, optional): Filter by status (`success`, `failed`, or omit for all)

**Request Example**:
```
GET /api/v1/auth/login-history?page=1&per_page=20&status=success
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "Login history retrieved successfully",
  "data": {
    "history": [
      {
        "timestamp": "2025-10-15T12:00:00Z",
        "ip_address": "192.168.1.100",
        "location": {
          "city": "New York",
          "country": "US"
        },
        "device_info": "Chrome on Windows",
        "status": "success",
        "reason": null
      },
      {
        "timestamp": "2025-10-15T11:00:00Z",
        "ip_address": "192.168.1.101",
        "location": {
          "city": "Los Angeles",
          "country": "US"
        },
        "device_info": "Safari on iPhone",
        "status": "failed",
        "reason": "Invalid credentials"
      }
    ]
  },
  "meta": {
    "page": 1,
    "per_page": 20,
    "total_items": 45,
    "total_pages": 3,
    "has_next": true,
    "has_prev": false,
    "timestamp": "2025-10-15T18:00:00Z",
    "request_id": "req_abc815"
  },
  "links": {
    "self": "/api/v1/auth/login-history?page=1&per_page=20",
    "first": "/api/v1/auth/login-history?page=1&per_page=20",
    "next": "/api/v1/auth/login-history?page=2&per_page=20",
    "prev": null,
    "last": "/api/v1/auth/login-history?page=3&per_page=20"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 422 | 42203001 | Validation failed | Invalid query parameters |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Fetches login audit logs for user (last 90 days)
- Includes successful and failed login attempts
- Performs GeoIP lookup for location
- Parses User-Agent for device info
- Sorts by timestamp descending
- Supports pagination and filtering by status

---

#### GET /api/v1/auth/me

Get current user's profile information from access token.

**Authentication**: Required (Bearer token)
**Rate Limiting**: 120 requests per user per minute

**Request Headers**:
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK)**:
```json
{
  "error_code": 20003000,
  "status_code": 200,
  "message": "User profile retrieved successfully",
  "data": {
    "user": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "email": "user@example.com",
      "username": "johndoe123",
      "is_active": true,
      "is_verified": true,
      "two_factor_enabled": false,
      "roles": ["user"],
      "created_at": "2025-10-15T10:00:00Z",
      "updated_at": "2025-10-15T10:00:00Z",
      "last_login_at": "2025-10-15T12:00:00Z"
    }
  },
  "meta": {
    "timestamp": "2025-10-15T18:30:00Z",
    "request_id": "req_abc816"
  }
}
```

**Error Responses**:

| Status | Error Code | Message | Description |
|--------|------------|---------|-------------|
| 401 | 40103003 | Invalid or expired access token | Token is invalid |
| 429 | 42903001 | Rate limit exceeded | Too many requests |

**Implementation Details**:
- Extracts user ID from JWT payload
- Fetches user from database
- Excludes sensitive fields (password, security settings)
- Optional: Checks token version (force re-login if user.token_version > token.version)

**Security Notes**:
- Never returns password hash or sensitive security fields
- Can be used to validate token and get current user
- Supports token version checking for forced logout scenarios

---

## OAuth 2.0 Flows

### Authorization Code Flow with PKCE

This is the recommended OAuth flow for all client types (web, mobile, SPA).

#### Step 1: Generate PKCE Parameters (Client-Side)

```javascript
// Generate code_verifier (43-128 characters)
const code_verifier = generateRandomString(64);

// Generate code_challenge (SHA256 hash of verifier, base64-url encoded)
const code_challenge = base64UrlEncode(sha256(code_verifier));
const code_challenge_method = 'S256';
```

#### Step 2: Authorization Request

**Request**:
```
GET /api/v1/auth/oauth/google
```

**Server redirects to**:
```
https://accounts.google.com/o/oauth2/v2/auth?
  client_id=<client_id>
  &redirect_uri=https://api.example.com/api/v1/auth/oauth/google/callback
  &response_type=code
  &scope=email profile
  &state=<random_state>
  &code_challenge=<code_challenge>
  &code_challenge_method=S256
```

#### Step 3: User Authorization

User authenticates with provider and grants permissions.

#### Step 4: Callback

Provider redirects to callback URL:
```
GET /api/v1/auth/oauth/google/callback?
  code=<authorization_code>
  &state=<state>
```

#### Step 5: Token Exchange (Server-Side)

Server exchanges code for tokens:

```bash
POST https://oauth2.googleapis.com/token
Content-Type: application/x-www-form-urlencoded

code=<authorization_code>
&client_id=<client_id>
&client_secret=<client_secret>
&redirect_uri=<redirect_uri>
&grant_type=authorization_code
&code_verifier=<code_verifier>
```

#### Step 6: Get User Info

Server fetches user profile:
```bash
GET https://www.googleapis.com/oauth2/v2/userinfo
Authorization: Bearer <provider_access_token>
```

#### Step 7: Create or Link User

Server logic:
1. Find user by email
2. If exists: Link OAuth provider
3. If not exists: Create new user, set `is_verified=true`

#### Step 8: Generate App Tokens

Server generates JWT tokens for the app.

#### Step 9: Return to Client

Server redirects to client app with tokens:
```
https://app.example.com/auth/callback?
  access_token=<access_token>
  &refresh_token=<refresh_token>
  &expires_in=900
```

### Provider-Specific Scopes

#### Google
- **Scopes**: `email profile`
- **User Info Endpoint**: `https://www.googleapis.com/oauth2/v2/userinfo`
- **Fields**: id, email, verified_email, name, picture

#### Facebook
- **Scopes**: `email public_profile`
- **User Info Endpoint**: `https://graph.facebook.com/me?fields=id,email,name,picture`
- **Fields**: id, email, name, picture

#### Apple
- **Scopes**: `email name`
- **User Info**: Provided in ID token (JWT)
- **Fields**: email, name (first_name, last_name)

#### GitHub
- **Scopes**: `user:email read:user`
- **User Info Endpoint**: `https://api.github.com/user`
- **Fields**: id, email, name, avatar_url

---

## Two-Factor Authentication Flows

### Setup 2FA Flow

#### Step 1: Enable 2FA

**Request**:
```bash
POST /api/v1/auth/2fa/enable
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "password": "CurrentPass123!"
}
```

**Response**:
```json
{
  "error_code": 20003020,
  "status_code": 200,
  "message": "2FA setup initiated",
  "data": {
    "secret": "JBSWY3DPEHPK3PXP",
    "qr_code_url": "otpauth://totp/FacebookClone:user@example.com?secret=JBSWY3DPEHPK3PXP&issuer=FacebookClone",
    "backup_codes": ["12345678", "23456789", ...],
    "requires_verification": true
  }
}
```

#### Step 2: Scan QR Code

User scans QR code with authenticator app (Google Authenticator, Authy, 1Password, etc.).

#### Step 3: Verify and Activate

**Request**:
```bash
POST /api/v1/auth/2fa/verify
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "code": "123456"
}
```

**Response**:
```json
{
  "error_code": 20003021,
  "status_code": 200,
  "message": "2FA enabled successfully",
  "data": {
    "two_factor_enabled": true
  }
}
```

### Login with 2FA Flow

#### Step 1: Initial Login

**Request**:
```bash
POST /api/v1/auth/login
Content-Type: application/json

{
  "identifier": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response** (2FA Required):
```json
{
  "error_code": 20003022,
  "status_code": 200,
  "message": "2FA verification required",
  "data": {
    "requires_2fa": true,
    "temp_token": "temp_abc123xyz",
    "expires_in": 300
  }
}
```

#### Step 2: Submit 2FA Code

**Request**:
```bash
POST /api/v1/auth/2fa/verify-login
Content-Type: application/json

{
  "temp_token": "temp_abc123xyz",
  "code": "123456"
}
```

**Response**:
```json
{
  "error_code": 20003001,
  "status_code": 200,
  "message": "Login successful",
  "data": {
    "user": {...},
    "tokens": {
      "access_token": "...",
      "refresh_token": "...",
      "token_type": "bearer",
      "expires_in": 900
    }
  }
}
```

### Using Backup Codes

If user cannot access authenticator app:

**Request**:
```bash
POST /api/v1/auth/2fa/verify-login
Content-Type: application/json

{
  "temp_token": "temp_abc123xyz",
  "backup_code": "12345678"
}
```

**Note**: Backup code can only be used once. Generate new codes after using one.

---

## API Usage Examples

### Complete Registration Flow (cURL)

#### 1. Register User

```bash
curl -X POST https://api.example.com/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "email": "newuser@example.com",
    "username": "newuser123",
    "password": "SecurePass123!"
  }'
```

#### 2. Verify Email

```bash
curl -X POST https://api.example.com/api/v1/auth/verify-email \
  -H "Content-Type: application/json" \
  -d '{
    "token": "email_verification_token_from_email"
  }'
```

#### 3. Login

```bash
curl -X POST https://api.example.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "identifier": "newuser@example.com",
    "password": "SecurePass123!"
  }' | jq '.'
```

#### 4. Access Protected Endpoint

```bash
# Extract and use token
ACCESS_TOKEN=$(curl -s -X POST https://api.example.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"identifier": "newuser@example.com", "password": "SecurePass123!"}' \
  | jq -r '.data.tokens.access_token')

curl -X GET https://api.example.com/api/v1/auth/sessions \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq '.'
```

### JavaScript/TypeScript Examples

#### Registration

```typescript
async function registerUser(email: string, username: string, password: string) {
  const response = await fetch('https://api.example.com/api/v1/auth/register', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Idempotency-Key': crypto.randomUUID()
    },
    body: JSON.stringify({ email, username, password })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.message);
  }

  return response.json();
}
```

#### Login with Token Storage

```typescript
async function login(identifier: string, password: string) {
  const response = await fetch('https://api.example.com/api/v1/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ identifier, password })
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.message);
  }

  const data = await response.json();

  // Store tokens securely (httpOnly cookies recommended in production)
  localStorage.setItem('access_token', data.data.tokens.access_token);
  localStorage.setItem('refresh_token', data.data.tokens.refresh_token);

  return data.data.user;
}
```

#### Authenticated Request with Auto-Refresh

```typescript
async function fetchWithAuth(url: string, options: RequestInit = {}) {
  let accessToken = localStorage.getItem('access_token');

  // Add authorization header
  options.headers = {
    ...options.headers,
    'Authorization': `Bearer ${accessToken}`
  };

  let response = await fetch(url, options);

  // If 401, try to refresh token
  if (response.status === 401) {
    const newTokens = await refreshToken();

    // Retry with new token
    options.headers['Authorization'] = `Bearer ${newTokens.access_token}`;
    response = await fetch(url, options);
  }

  return response.json();
}

async function refreshToken() {
  const refreshToken = localStorage.getItem('refresh_token');

  const response = await fetch('https://api.example.com/api/v1/auth/refresh', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ refresh_token: refreshToken })
  });

  if (!response.ok) {
    // Refresh failed, redirect to login
    window.location.href = '/login';
    throw new Error('Session expired');
  }

  const data = await response.json();

  // Update stored tokens
  localStorage.setItem('access_token', data.data.access_token);
  localStorage.setItem('refresh_token', data.data.refresh_token);

  return data.data;
}
```

### Python Examples

```python
import requests
from typing import Dict, Any
import uuid

class AuthClient:
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.access_token = None
        self.refresh_token = None

    def register(self, email: str, username: str, password: str) -> Dict[str, Any]:
        response = requests.post(
            f'{self.base_url}/api/v1/auth/register',
            json={
                'email': email,
                'username': username,
                'password': password
            },
            headers={
                'Idempotency-Key': str(uuid.uuid4())
            }
        )
        response.raise_for_status()
        return response.json()

    def login(self, identifier: str, password: str) -> Dict[str, Any]:
        response = requests.post(
            f'{self.base_url}/api/v1/auth/login',
            json={
                'identifier': identifier,
                'password': password
            }
        )
        response.raise_for_status()

        data = response.json()
        self.access_token = data['data']['tokens']['access_token']
        self.refresh_token = data['data']['tokens']['refresh_token']

        return data['data']['user']

    def get_sessions(self) -> Dict[str, Any]:
        response = requests.get(
            f'{self.base_url}/api/v1/auth/sessions',
            headers={
                'Authorization': f'Bearer {self.access_token}'
            }
        )

        # Auto-refresh on 401
        if response.status_code == 401:
            self._refresh_token()
            response = requests.get(
                f'{self.base_url}/api/v1/auth/sessions',
                headers={
                    'Authorization': f'Bearer {self.access_token}'
                }
            )

        response.raise_for_status()
        return response.json()

    def _refresh_token(self):
        response = requests.post(
            f'{self.base_url}/api/v1/auth/refresh',
            json={
                'refresh_token': self.refresh_token
            }
        )
        response.raise_for_status()

        data = response.json()
        self.access_token = data['data']['access_token']
        self.refresh_token = data['data']['refresh_token']

# Usage
client = AuthClient('https://api.example.com')
client.register('user@example.com', 'username', 'Password123!')
user = client.login('user@example.com', 'Password123!')
sessions = client.get_sessions()
```

---

## Testing and Troubleshooting

### Common Issues

#### Issue: 401 Unauthorized

**Symptoms**:
```json
{
  "error_code": 40103003,
  "message": "Invalid or expired access token"
}
```

**Possible Causes**:
1. Token expired (15 min lifetime)
2. Token blacklisted (after logout)
3. Malformed Authorization header

**Solutions**:
1. Refresh token using `/api/v1/auth/refresh`
2. Check Authorization header format: `Bearer <token>`
3. Check token expiration (decode JWT and check `exp` claim)

**Debug**:
```bash
# Decode JWT (without verification)
echo "<token>" | cut -d. -f2 | base64 -d | jq '.'
```

#### Issue: 429 Rate Limit Exceeded

**Symptoms**:
```json
{
  "error_code": 42903001,
  "message": "Rate limit exceeded. Please try again later",
  "details": {
    "retry_after": 3600
  }
}
```

**Solutions**:
1. Implement exponential backoff
2. Check `Retry-After` header
3. Reduce request frequency
4. Cache responses client-side

**Example Exponential Backoff**:
```typescript
async function requestWithRetry(url: string, options: RequestInit, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    const response = await fetch(url, options);

    if (response.status !== 429) {
      return response;
    }

    const retryAfter = response.headers.get('Retry-After') || (2 ** i);
    await sleep(retryAfter * 1000);
  }

  throw new Error('Max retries exceeded');
}
```

#### Issue: Token Refresh Returns 401

**Symptoms**:
Refresh token rejected with 401

**Possible Causes**:
1. Refresh token expired (7 days)
2. Refresh token revoked (logout)
3. Token reuse detected (security violation)

**Solutions**:
1. Redirect user to login page
2. Clear stored tokens
3. Show session expired message

---

## Versioning and Idempotency

### API Versioning

**Current Version**: v1
**URL Format**: `/api/v{version}/...`

#### Versioning Policy

- **Major Version** (v1 → v2): Breaking changes, new URL path
- **Minor Changes**: Backward compatible, same version
- **Deprecation Period**: 12 months minimum

#### Backward Compatibility

New fields may be added to responses without version change. Clients should ignore unknown fields.

#### Deprecation Headers

Deprecated endpoints include:

```
Deprecation: true
Sunset: Sat, 31 Dec 2025 23:59:59 GMT
Link: <https://api.example.com/api/v2/auth/login>; rel="successor-version"
```

### Idempotency

#### Supported Endpoints

The following endpoints support idempotency keys:
- POST /api/v1/auth/register
- POST /api/v1/auth/logout-all
- POST /api/v1/auth/reset-password
- POST /api/v1/auth/verify-email

#### Usage

Include `Idempotency-Key` header with a unique value (UUID recommended):

```bash
POST /api/v1/auth/register
Content-Type: application/json
Idempotency-Key: 550e8400-e29b-41d4-a716-446655440000

{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "SecurePass123!"
}
```

#### Behavior

- **First Request**: Processes normally, stores result
- **Duplicate Requests** (same key): Returns stored result (HTTP 200, not 201)
- **Cache Duration**: 24 hours
- **Different Body** (same key): Returns 422 Conflict

---

## Changelog

### Version 1.0.0 (2025-10-15)

#### Initial Release

**Authentication**:
- User registration with email verification
- Email/username login with JWT tokens
- Token refresh with rotation
- Single device logout
- All devices logout
- Active sessions management

**Verification**:
- Email verification
- Phone verification
- Resend verification

**Password Management**:
- Forgot password flow
- Password reset
- Password change
- Password verification for sensitive actions
- Set password for OAuth users

**Two-Factor Authentication**:
- 2FA enable/disable
- TOTP verification
- Backup codes generation
- 2FA login flow

**OAuth & Social Login**:
- Google, Facebook, Apple, GitHub
- OAuth account linking
- OAuth account unlinking

**Security Features**:
- Rate limiting (per IP and per user)
- Account lockout policy
- Token blacklisting
- Session fingerprinting
- Anomaly detection
- Security audit logging
- Password breach detection
- CORS support

---

## Support

### Documentation

- **API Documentation**: https://api.example.com/docs
- **Status Page**: https://status.example.com

### Support Channels

- **Email**: support@example.com
- **Slack Community**: https://slack.example.com
- **GitHub Issues**: https://github.com/example/auth-service/issues

### Security Issues

**DO NOT** report security issues publicly.

- **Email**: security@example.com
- **PGP Key**: https://example.com/security.asc

### Rate Limits and Quotas

For increased rate limits, contact: enterprise@example.com

---

## Legal

### Terms of Service
https://example.com/terms

### Privacy Policy
https://example.com/privacy

### Compliance

- GDPR compliant
- SOC 2 Type II certified
- ISO 27001 certified

### Data Retention

- **User Data**: Indefinite (until account deletion)
- **Login History**: 90 days
- **Audit Logs**: 7 years
- **Deleted Accounts**: 30-day soft delete, then permanent deletion

---

**Note**: This API communicates with other microservices via Kubernetes and Service Mesh.
