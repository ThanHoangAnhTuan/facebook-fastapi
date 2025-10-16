## 1. POST /api/auth/register

**Các bước thực hiện:**

```
1. Rate Limiting
   - 5 requests/IP/hour

2. Validate Input
   - Email format hợp lệ, lowercase, trim
   - Username: 3-30 ký tự, chỉ chữ, số, underscore
   - Password: >= 8 ký tự, có chữ hoa, thường, số, ký tự đặc biệt
   - Phone: Format hợp lệ (nếu có)
   - Required fields không rỗng

3. Check Duplicates
   - Email đã tồn tại? → 409 Conflict
   - Username đã tồn tại? → 409 Conflict
   - Phone đã tồn tại? → 409 Conflict

4. Create User (Transaction)
   - Begin transaction
   - Hash password với bcrypt
   - INSERT user: email, username, password_hash, email_verified = false
   - Generate verification token (random 32-64 bytes)
   - Hash và INSERT token: user_id, token_hash, type, expires_at (24h)
   - Commit transaction

5. Send Verification Email (async, outside transaction)
   - Queue email job
   - Link: /verify-email?token=xxx
   - Log nếu gửi failed (user có thể resend sau)

6. Log Activity
   - Ghi log đăng ký với IP, user_agent, timestamp

7. Response
   - 201 Created
   - Body: { user_id, email, username, message: "Please verify your email" }
   - KHÔNG trả về tokens (chưa verify)

```

---

## 2. POST /api/auth/login

**Các bước thực hiện:**

```

1. Rate Limiting
   - 5 failed attempts/15 phút/IP
   - 3 failed attempts/account → lock 15 phút

2. Validate Input
   - Email/username và password không rỗng
   - Sanitize input

3. Find User
   - Tìm user bằng email hoặc username
   - Case-insensitive search cho email

4. Verify Password
   - User không tồn tại → 401 "Invalid credentials"
   - Compare hash với database
   - Sai password → 401 "Invalid credentials" (không nói cụ thể)
   - Tăng failed_attempts counter
   - Log failed login với IP

5. Check Account Status
   - Account locked? → 403 "Account locked. Try again after X minutes"
   - Email chưa verify? → 403 "Please verify email first" (hoặc cho login limited)
   - Account deactivated? → 403 "Account deactivated"

6. Check 2FA
   - 2FA enabled?
     → Generate temp_token (5 phút)
     → Send 2FA code
     → Response: { requires_2fa: true, temp_token }
     → User phải call /2fa/verify
   - 2FA disabled → continue

7. Generate Tokens
   - Access token: JWT, expire 15-30 phút
   - Refresh token: crypto.randomBytes(64), expire 7-30 ngày

8. Create Session (Transaction)
   - Begin transaction
   - INSERT refresh_token:
     - token_hash
     - user_id
     - device_id, device_name (từ request)
     - user_agent, ip_address
     - created_at, last_used_at
     - expires_at
   - Commit transaction

9. Update User
   - SET last_login_at = NOW()
   - SET last_login_ip = current_ip
   - SET failed_attempts = 0

10. Security Logging
    - Log successful login
    - Nếu device mới (first time device_id) → gửi email notification
    - Nếu IP/location change lớn → cảnh báo suspicious activity

11. Response
    - 200 OK
    - Body: {
        access_token,
        refresh_token,
        expires_in: 1800,
        user: { id, email, username, ... }
      }

```

---

## 3. POST /api/auth/logout

**Các bước thực hiện:**

```

1. Authenticate
   - Extract access token from Authorization header
   - Verify JWT signature
   - Check expiry
   - Extract user_id, device_id from payload

2. Revoke Refresh Token
   - Find refresh token: WHERE user_id = X AND device_id = Y AND used_at IS NULL
   - UPDATE SET used_at = NOW(), revoked_by = 'user'
   - Hoặc DELETE từ database

3. Blacklist Access Token
   - Nếu cần revoke AT ngay lập tức:
   - Redis SET blacklist:{token_jti} = 1
   - TTL = thời gian còn lại của token

4. Log Activity
   - Ghi log logout: user_id, device_id, IP, timestamp

5. Response
   - 200 OK
   - Body: { message: "Logged out successfully" }

```

---

## 4. POST /api/auth/logout-all

**Các bước thực hiện:**

```

1. Authenticate
   - Verify access token
   - Extract user_id

2. Revoke All Sessions
   - UPDATE refresh_tokens
     SET used_at = NOW(), revoked_by = 'user_logout_all'
     WHERE user_id = X AND used_at IS NULL
   - Giữ lại current session (AND device_id != current_device_id)

3. Blacklist All Tokens
   - Redis SET user_logout_all:{user_id} = timestamp
   - TTL = max access token lifetime (30 phút)
   - Middleware check: nếu token issued_at < timestamp → reject

4. Send Security Notification
   - Email: "All devices have been logged out"
   - Include:
     - Timestamp
     - Device that initiated logout
     - List of logged out devices
     - IP address

5. Log Activity
   - Ghi log logout_all: user_id, initiated_by_device, sessions_count, timestamp

6. Response
   - 200 OK
   - Body: {
       message: "All sessions terminated",
       terminated_sessions_count: 5
     }

```

---

## 5. POST /api/auth/refresh

**Các bước thực hiện:**

```

1. Validate Refresh Token
   - Extract refresh_token from request body
   - Hash token
   - Find in database: WHERE token_hash = X
   - Token không tồn tại → 401 "Invalid refresh token"
   - Token expired (expires_at < NOW) → 401 "Refresh token expired"

2. Security Checks
   - Compare request IP với session IP
   - Large distance change? (VN → US trong 5 phút) → Log suspicious
   - User agent completely different? → Log suspicious
   - Optional: Require re-authentication nếu too suspicious

3. Mark Old Token as Used
   - UPDATE refresh_tokens
     SET used_at = NOW()
     WHERE id = current_token_id

4. Generate New Tokens
   - New access token: JWT với same payload
   - New refresh token: crypto.randomBytes(64)

5. Save New Refresh Token (Transaction)
   - Begin transaction
   - INSERT refresh_tokens:
     - token_hash = hash(new_refresh_token)
     - user_id (same)
     - device_id (same)
     - user_agent, ip_address (current)
     - created_at, last_used_at = NOW()
     - expires_at = NOW() + 30 days
     - replaced_by_token_id = link to old token (optional)
   - UPDATE old token: SET replaced_by_token_id = new_token_id
   - Commit transaction

6. Update Session Metadata
   - Update last_used_at = NOW()
   - Optional: Update IP if changed

7. Response
   - 200 OK
   - Body: {
       access_token: "new_jwt...",
       refresh_token: "new_refresh...",
       expires_in: 1800
     }

```

---

## 6. POST /api/auth/send-verify-email

**Các bước thực hiện:**

```

1. Authenticate
   - Verify access token
   - Extract user_id, email

2. Check Status
   - Query user: email_verified field
   - Nếu email_verified = true → 400 "Email already verified"

3. Rate Limiting
   - Check Redis: verify_email_requests:{user_id}
   - Count > 3 trong 1 giờ → 429 "Too many requests. Try again later"
   - Increment counter, set TTL = 3600s nếu first request

4. Generate Verification Token
   - Option A (JWT) (Ưu tiên):
     - Payload: { user_id, email, type: 'email_verify', exp: 24h }
     - Sign với secret
   - Option B (Random):
     - crypto.randomBytes(32).toString('hex')
   - Hash token

5. Invalidate Old Tokens
   - DELETE FROM verification_tokens
     WHERE user_id = X AND type = 'email_verification' AND used_at IS NULL

6. Save New Token
   - INSERT verification_tokens:
     - user_id
     - token_hash
     - type = 'email_verification'
     - expires_at = NOW() + 24 hours
     - created_at = NOW()

7. Send Email (async)
   - Queue email job (Celery, Bull, SQS, etc.)
   - Template: Verification email
   - Link: <https://yourapp.com/verify-email?token={token}>
   - Include expiry notice: "Valid for 24 hours"
   - Log nếu queue failed (user có thể resend)

8. Log Activity
   - Ghi log verification_email_sent: user_id, email, timestamp

9. Response
   - 200 OK
   - Body: {
       message: "Verification email sent to {email}",
       expires_in: 86400
    }

```

---

## 7. POST /api/auth/verify-email

**Các bước thực hiện:**

```

1. Validate Token Input
   - Token từ query param hoặc body
   - Token format hợp lệ (length, characters)

2. Find Token
   - Hash input token
   - Query: WHERE token_hash = X AND type = 'email_verification'
   - Token không tồn tại → 400 "Invalid verification link"

3. Check Token Status
   - expires_at < NOW? → 400 "Verification link expired"
   - used_at IS NOT NULL? → 400 "Verification link already used"

4. Find User
   - Get user_id từ token record
   - Query user
   - User không tồn tại → 400 "Invalid verification link"

5. Update User (Transaction)
   - Begin transaction
   - UPDATE users SET:
     - email_verified = true
     - email_verified_at = NOW()
   - UPDATE verification_tokens SET:
     - used_at = NOW()
   - Commit transaction

6. Trigger Post-Verification Events
   - Send welcome email (queue)
   - Grant verified_user role/permissions
   - Unlock features that require verification

7. Optional - Auto Login
   - Generate access_token + refresh_token
   - Create session
   - Return tokens trong response

8. Log Activity
   - Ghi log email_verified: user_id, timestamp

9. Response
   - 200 OK
   - Body: {
       message: "Email verified successfully",
       access_token: "..." (if auto login),
       refresh_token: "..." (if auto login)
     }

```

---

## 8. POST /api/auth/resend-verification

**Các bước thực hiện:**

```

1. Identify User
   - Option A: Có Authorization header → Extract user từ access token
   - Option B: Không có header → Get email từ request body

2. Rate Limiting
   - Key: resend_verification:{email_or_user_id}
   - Limit: 3 requests/hour
   - Exceeded → 429 "Please wait X minutes before requesting again"

3. Validate Input
   - Nếu không có token: email required, format hợp lệ
   - type: "email" hoặc "phone"

4. Find User
   - Query user by email hoặc user_id
   - User không tồn tại?
     → VẪN return 200 (security - không leak info)
     → Message: "If your email exists, verification has been sent"

5. Check Status
   - email_verified = true? → 400 "Email already verified"

6. Check Cooldown
   - Query last verification request timestamp
   - Last request < 60 seconds? → 429 "Please wait 60 seconds"

7. Invalidate Old Tokens
   - DELETE FROM verification_tokens
     WHERE user_id = X AND type = 'email_verification'

8. Generate New Token
   - Random token (32-64 bytes) hoặc JWT
   - Hash và save
   - Expire: 24 hours

9. Send Email/SMS (async)
   - Queue message
   - Same template như send-verify-email

10. Log Activity
    - Ghi log verification_resent: user_id, email, timestamp

11. Response
    - 200 OK (always)
    - Body: {
        message: "If your email exists, verification has been sent",
        expires_in: 86400
      }

```

---

## 9. POST /api/auth/send-verify-phone

**Các bước thực hiện:**

```

1. Authenticate
   - Verify access token
   - Extract user_id

2. Check Status
   - Query user: phone_verified field
   - phone_verified = true? → 400 "Phone already verified"

3. Rate Limiting
   - User limit: 3 requests/user/hour
   - Phone limit: 5 requests/phone/day (prevent abuse)

4. Validate Phone
   - Format: E.164 (+84xxxxxxxxx)
   - Parse và validate với libphonenumber
   - Phone thuộc user khác? → 409 "Phone already in use"

5. Generate Verification Code
   - Random 6-digit: Math.floor(100000 + Math.random() * 900000)
   - Hoặc crypto-based cho security tốt hơn

6. Save Code
   - DELETE old codes: WHERE user_id = X AND type = 'phone_verification'
   - INSERT phone_verification_codes:
     - user_id
     - phone_number
     - code_hash = hash(code)
     - attempts = 0
     - expires_at = NOW() + 10 minutes
     - created_at = NOW()

7. Send SMS (async)
   - Provider: Twilio, AWS SNS, etc.
   - Template: "Your verification code is: {code}. Valid for 10 minutes."
   - Queue SMS job
   - Log nếu gửi failed

8. Log Activity
   - Ghi log phone_verification_sent: user_id, phone (masked), timestamp

9. Response
   - 200 OK
   - Body: {
       message: "Verification code sent to {masked_phone}",
       phone: "+84*****1234",
       expires_in: 600
     }

```

---

## 10. POST /api/auth/verify-phone

**Các bước thực hiện:**

```

1. Authenticate
   - Verify access token
   - Extract user_id

2. Validate Input
   - code: required, 6 digits
   - phone: required

3. Rate Limiting
   - Max 5 attempts per user per hour
   - Prevent brute force

4. Find Verification Record
   - Query: WHERE user_id = X AND phone_number = Y
   - Record không tồn tại → 400 "No verification request found"

5. Check Expiry
   - expires_at < NOW? → 400 "Verification code expired"

6. Check Attempts
   - attempts >= 5? → 400 "Too many failed attempts. Request new code"

7. Verify Code
   - Hash input code
   - Compare với code_hash
   - Sai:
     - Increment attempts: UPDATE SET attempts = attempts + 1
     - Remaining = 5 - attempts
     - Return 401 "Invalid code. {remaining} attempts left"

8. Update User (Transaction)
   - Begin transaction
   - UPDATE users SET:
     - phone_verified = true
     - phone_verified_at = NOW()
     - phone = verified_phone (update phone nếu changed)
   - UPDATE phone_verification_codes SET:
     - used_at = NOW()
   - Commit transaction

9. Clean Up
   - DELETE old verification records của user

10. Log Activity
    - Ghi log phone_verified: user_id, phone, timestamp

11. Response
    - 200 OK
    - Body: { message: "Phone verified successfully" }

```

---

## 11. POST /api/auth/forgot-password

**Các bước thực hiện:**

```

1. Rate Limiting
   - Email limit: 3 requests/email/hour
   - IP limit: 10 requests/IP/hour

2. Validate Email
   - Email format hợp lệ
   - Lowercase, trim whitespace

3. Find User
   - Query user by email
   - User không tồn tại?
     → VẪN return 200 (security - không leak user existence)

4. Check Cooldown
   - Query last password reset request
   - Last request < 5 phút?
     → Ignore silently (không gửi email)
     → But still return 200

5. Generate Reset Token
   - crypto.randomBytes(32).toString('hex')
   - Token dài hơn verification token (security)

6. Save Token (Transaction)
   - Begin transaction
   - DELETE old reset tokens: WHERE user_id = X AND type = 'password_reset'
   - INSERT password_reset_tokens:
     * user_id
     * token_hash = hash(token)
     * type = 'password_reset'
     * expires_at = NOW() + 1 hour (ngắn hơn email verification)
     * created_at = NOW()
   - Commit transaction

7. Send Email (async)
   - Queue email job
   - Template: Password reset email
   - Link: https://yourapp.com/reset-password?token={token}
   - Emphasize: "Valid for 1 hour only"
   - Security notice: "Didn't request this? Ignore this email. Your password is still secure."
   - Log nếu gửi failed

8. Log Activity
   - Ghi log password_reset_requested: email, IP, user_agent, timestamp
   - Critical security event

9. Response
   - 200 OK (ALWAYS, kể cả email không tồn tại)
   - Body: {
       message: "If your email exists in our system, you will receive password reset instructions"
     }
```

---

## 12. POST /api/auth/reset-password

**Các bước thực hiện:**

```
1. Validate Token
   - Token từ query param hoặc body
   - Hash token
   - Query: WHERE token_hash = X AND type = 'password_reset'
   - Token không tồn tại → 400 "Invalid or expired reset link"

2. Check Token Status
   - expires_at < NOW? → 400 "Reset link expired. Please request a new one"
   - used_at IS NOT NULL? → 400 "Reset link already used"

3. Validate New Password
   - password: required
   - confirm_password: required, must match
   - Length >= 8 characters
   - Contains: uppercase, lowercase, number, special character
   - Not in common passwords list (top 10k)
   - Optional: Check HaveIBeenPwned API

4. Find User
   - Get user_id từ token record
   - Query user
   - User không tồn tại → 400 "Invalid reset link"

5. Optional - Check Password History
   - Query last 3 password hashes
   - New password trùng với cũ? → 400 "Cannot reuse recent passwords"

6. Update Password (Transaction)
   - Begin transaction
   - Hash new password: bcrypt.hash(password, 10)
   - UPDATE users SET:
     * password = new_hash
     * password_changed_at = NOW()
   - UPDATE password_reset_tokens SET:
     * used_at = NOW()
   - Optional: INSERT password_history (user_id, password_hash, changed_at)
   - Commit transaction

7. Revoke All Sessions (Security measure)
   - UPDATE refresh_tokens
     SET used_at = NOW(), revoked_by = 'password_reset'
     WHERE user_id = X
   - Force user re-login everywhere

8. Send Confirmation Email
   - Queue email: "Password changed successfully"
   - Include:
     * Timestamp
     * IP address
     * Device/browser
     * Warning: "Didn't make this change? Contact support immediately"
   - Optional: SMS notification

9. Log Activity
   - Ghi log password_reset_completed
   - Critical security event: user_id, IP, user_agent, timestamp

10. Response
    - 200 OK
    - Body: {
        message: "Password reset successfully. Please login with your new password",
        sessions_revoked: true
      }
```

---

## 13. POST /api/auth/change-password

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Rate Limiting
   - 5 attempts/user/hour

3. Validate Input
   - old_password: required
   - new_password: required
   - confirm_password: required
   - new_password === confirm_password

4. Find User
   - Query user with password field

5. Verify Old Password
   - bcrypt.compare(old_password, user.password_hash)
   - Sai → Increment failed_password_change_attempts
   - Return 401 "Current password is incorrect"

6. Validate New Password
   - Same checks như reset-password
   - Length >= 8
   - Complexity requirements
   - Not in common passwords
   - new_password !== old_password → 400 "New password must be different"

7. Optional - Check Password History
   - New password không trùng 3 passwords gần nhất

8. Update Password (Transaction)
   - Begin transaction
   - Hash new password
   - UPDATE users SET:
     * password = new_hash
     * password_changed_at = NOW()
     * failed_password_change_attempts = 0
   - Optional: INSERT password_history
   - Commit transaction

9. Optional - Revoke Other Sessions
   - Logout các device KHÁC (không phải current)
   - UPDATE refresh_tokens
     SET used_at = NOW()
     WHERE user_id = X AND device_id != current_device_id
   - User phải login lại ở device khác

10. Send Notification
    - Email: "Password changed successfully"
    - Include: timestamp, device, IP
    - Security warning
    - Optional: SMS

11. Log Activity
    - Ghi log password_changed: user_id, IP, timestamp

12. Response
    - 200 OK
    - Body: {
        message: "Password changed successfully",
        other_sessions_revoked: true,
        revoked_sessions_count: 3
      }
```

---

## 14. POST /api/auth/set-password

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Check User Status
   - Query user
   - password IS NOT NULL? → 400 "Password already set. Use change-password instead"

3. Rate Limiting
   - 5 attempts/user/hour

4. Validate New Password
   - password: required
   - confirm_password: required, must match
   - Length >= 8
   - Complexity: uppercase, lowercase, number, special char
   - Not in common passwords list
   - Check strength score (zxcvbn or similar)

5. Hash Password
   - bcrypt.hash(password, 12)

6. Update User (Transaction)
   - Begin transaction
   - UPDATE users SET:
     * password = password_hash
     * password_set_at = NOW()
   - Commit transaction

7. Keep Existing Sessions
   - KHÔNG revoke sessions (khác với change/reset)
   - User vẫn login ở tất cả devices

8. Send Notification
   - Email: "Password has been set for your account"
   - Mention: "You can now login with email/password in addition to {oauth_provider}"
   - Include: timestamp, device, IP

9. Log Activity
   - Ghi log password_set
   - Include: user_id, previous_auth_method (OAuth provider), timestamp

10. Response
    - 200 OK
    - Body: {
        message: "Password set successfully. You can now login with email and password"
      }
```

---

## 15. POST /api/auth/verify-password

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Rate Limiting
   - 5 attempts/user/15 phút
   - Lock nếu >= 5 failed attempts

3. Validate Input
   - password: required, không rỗng

4. Find User
   - Query user with password field

5. Verify Password
   - bcrypt.compare(password, user.password_hash)
   - Nếu SAI:
     * Increment failed_verification_attempts
     * Log failed attempt: user_id, IP, timestamp
     * Remaining = 5 - attempts
     * Return 401 {
         error: "Incorrect password",
         remaining_attempts: remaining,
         locked_until: null (or timestamp if locked)
       }

6. Generate Verification Token (nếu ĐÚNG)
   - Option A (JWT) (ưu tiên):
     * Payload: { user_id, verified_at, purpose: 'password_verified' }
     * Expire: 5-10 phút
   - Option B (Random string):
     * crypto.randomBytes(32).toString('hex')

7. Store Verification in Redis
   - Key: password_verified:{user_id}:{token}
   - Value: JSON.stringify({ user_id, verified_at, ip_address })
   - TTL: 600 seconds (10 phút)

8. Reset Failed Attempts
   - UPDATE users SET failed_verification_attempts = 0

9. Log Activity
   - Ghi log password_verification_success: user_id, IP, timestamp

10. Response
    - 200 OK
    - Body: {
        verified: true,
        verification_token: "xxx...",
        expires_in: 600
      }

Note: Verification token sẽ được dùng trong header X-Password-Verification cho các API nhạy cảm
```

---

## 16. POST /api/auth/2fa/enable

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Check Status
   - Query user: two_factor_enabled field
   - two_factor_enabled = true? → 400 "2FA already enabled"

3. Require Password Verification
   - Check header: X-Password-Verification
   - Extract verification_token
   - Redis GET password_verified:{user_id}:{token}
   - Token không tồn tại hoặc expired? → 403 "Password verification required"

4. Generate TOTP Secret
   - Use library: speakeasy, otplib, @node-otp/core
   - speakeasy.generateSecret({
       length: 32,
       name: 'YourApp',
       issuer: 'YourApp'
     })
   - Get secret.base32

5. Generate QR Code
   - Format: otpauth://totp/YourApp:{email}?secret={secret}&issuer=YourApp
   - Generate QR code image/URL:
     * Option A: qrcode library (data URL)
     * Option B: Return URL, client generates QR

6. Generate Backup Codes
   - Count: 10 codes
   - Each code: 8-10 characters alphanumeric
   - Format: XXXX-XXXX or XXXXXXXX
   - Use crypto.randomBytes for generation
   - Hash each code before storage

7. Store Temporarily (NOT enabled yet)
   - Option A (Redis):
     * Key: pending_2fa:{user_id}
     * Value: JSON { secret, backup_codes_hashed }
     * TTL: 10 minutes
   - Option B (Database):
     * Table: pending_2fa_setups
     * user_id, secret_encrypted, backup_codes_json, created_at

8. Response
   - 200 OK
   - Body: {
       secret: "JBSWY3DPEHPK3PXP",
       qr_code_url: "data:image/png;base64,...",
       backup_codes: [
         "ABCD-1234",
         "EFGH-5678",
         ...
       ],
       message: "Scan QR code with authenticator app and verify to complete setup"
     }

Note: 2FA chưa được enable, phải call /2fa/verify để hoàn tất
```

---

## 17. POST /api/auth/2fa/verify

### Context 1: Hoàn tất setup 2FA (sau /2fa/enable)

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Validate Input
   - code: required, 6 digits

3. Find Pending Setup
   - Redis GET pending_2fa:{user_id}
   - Hoặc query pending_2fa_setups table
   - Record không tồn tại hoặc expired? → 400 "2FA setup expired. Please restart"

4. Verify TOTP Code
   - Use library: speakeasy.totp.verify({
       secret: pending_secret,
       encoding: 'base32',
       token: code,
       window: 1  // Allow ±30s time drift
     })
   - Code sai? → 401 "Invalid code. Please try again"

5. Enable 2FA (Transaction)
   - Begin transaction
   - Encrypt secret: encrypt(pending_secret)
   - UPDATE users SET:
     * two_factor_enabled = true
     * two_factor_secret = encrypted_secret
     * two_factor_enabled_at = NOW()
   - INSERT backup_codes:
     * Multiple rows, each: user_id, code_hash, created_at, used_at = NULL
   - Commit transaction

6. Clean Up Pending Setup
   - Redis DEL pending_2fa:{user_id}
   - Hoặc DELETE FROM pending_2fa_setups

7. Send Notification
   - Email: "2FA enabled successfully"
   - Include backup codes (last time showing unhashed)
   - Warning: "Save these codes securely"

8. Log Activity
   - Ghi log 2fa_enabled: user_id, timestamp
   - Critical security event

9. Response
   - 200 OK
   - Body: {
       message: "2FA enabled successfully",
       backup_codes: ["ABCD-1234", ...] // Show one more time
     }
```

### Context 2: Verify 2FA khi login

```
1. Validate Input
   - temp_token: required (từ login response)
   - code: required, 6 digits

2. Verify Temp Token
   - Redis GET 2fa_temp_token:{temp_token}
   - Value: { user_id, created_at }
   - Token không tồn tại → 401 "Invalid or expired session"
   - Token > 5 phút → 401 "Session expired. Please login again"

3. Find User
   - Query user with 2FA info: two_factor_enabled, two_factor_secret

4. Verify TOTP Code
   - Decrypt secret
   - speakeasy.totp.verify({
       secret: decrypted_secret,
       token: code,
       window: 1
     })

5. Check Backup Code (nếu TOTP fail)
   - Query backup_codes: WHERE user_id = X AND used_at IS NULL
   - Loop qua codes:
     * Hash input code
     * Compare với code_hash
     * Match found?
       → Mark as used: UPDATE SET used_at = NOW()
       → Continue login

6. Rate Limiting Check
   - Max 5 attempts per temp_token
   - Increment: Redis INCR 2fa_attempts:{temp_token}
   - >= 5 → 429 "Too many attempts. Please login again"

7. Generate Login Tokens (nếu verified)
   - Access token
   - Refresh token
   - Create session như login bình thường

8. Update User
   - UPDATE users SET:
     * last_login_at = NOW()
     * last_login_ip = current_ip
     * two_factor_last_used = NOW()

9. Clean Up
   - Redis DEL 2fa_temp_token:{temp_token}
   - Redis DEL 2fa_attempts:{temp_token}

10. Log Activity
    - Ghi log 2fa_login_success
    - Include: backup_code_used (true/false)

11. Response
    - 200 OK
    - Body: {
        access_token: "...",
        refresh_token: "...",
        user: {...},
        backup_code_used: false
      }
```

---

## 18. POST /api/auth/2fa/disable

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Check Status
   - Query user: two_factor_enabled
   - two_factor_enabled = false? → 400 "2FA is not enabled"

3. Require Password Verification
   - Check header: X-Password-Verification
   - Verify token trong Redis
   - Invalid/expired? → 403 "Password verification required"

4. Require 2FA Code (double confirmation)
   - Input: code (6 digits)
   - Decrypt user's 2FA secret
   - Verify TOTP code
   - Sai → 401 "Invalid 2FA code"

5. Disable 2FA (Transaction)
   - Begin transaction
   - UPDATE users SET:
     * two_factor_enabled = false
     * two_factor_secret = NULL
     * two_factor_disabled_at = NOW()
   - DELETE FROM backup_codes WHERE user_id = X
   - Commit transaction

6. Send Security Alert
   - Email: "2FA has been disabled"
   - Include:
     * Timestamp
     * IP address
     * Device
   - Warning: "Your account is now less secure. Enable 2FA again for better protection"
   - Link: Re-enable 2FA

7. Optional - Revoke Sessions
   - Force re-login trên all devices (security measure)
   - UPDATE refresh_tokens SET used_at = NOW() WHERE user_id = X

8. Log Activity
   - Ghi log 2fa_disabled
   - CRITICAL security event: user_id, IP, device, timestamp

9. Response
   - 200 OK
   - Body: {
       message: "2FA disabled successfully",
       warning: "Your account security has been reduced. Consider re-enabling 2FA"
     }
```

---

## 19. GET /api/auth/2fa/backup-codes

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Check 2FA Status
   - Query user: two_factor_enabled
   - two_factor_enabled = false? → 400 "2FA is not enabled"

3. Require Password Verification
   - Check header: X-Password-Verification
   - Verify token
   - Invalid? → 403 "Password verification required"

4. Rate Limiting
   - 3 requests/user/day (regenerating codes is sensitive)
   - Redis: backup_codes_regenerate:{user_id}
   - Count >= 3 → 429 "Limit reached. Try again tomorrow"

5. Invalidate Old Backup Codes (Transaction)
   - Begin transaction
   - Option A: Soft delete
     * UPDATE backup_codes SET revoked_at = NOW() WHERE user_id = X
   - Option B: Hard delete
     * DELETE FROM backup_codes WHERE user_id = X
   - Commit transaction

6. Generate New Backup Codes
   - Count: 10 codes
   - Each code: 8-10 characters
   - Format: XXXX-XXXX
   - Generation:
     * crypto.randomBytes(4).toString('hex').toUpperCase()
     * Add hyphen in middle
   - Hash each code

7. Store New Codes (Transaction)
   - Begin transaction
   - INSERT multiple rows into backup_codes:
     * user_id
     * code_hash
     * created_at
     * used_at = NULL
   - Commit transaction

8. Send Email Notification
   - "New backup codes generated"
   - Warning: "Old backup codes are now invalid"
   - Include: timestamp, device, IP
   - Security notice

9. Log Activity
   - Ghi log backup_codes_regenerated
   - CRITICAL: user_id, timestamp

10. Response
    - 200 OK
    - Body: {
        backup_codes: [
          "ABCD-1234",
          "EFGH-5678",
          ...
        ],
        message: "Save these codes in a secure place",
        warning: "These codes will not be shown again. Old codes are now invalid",
        generated_at: "2025-10-15T10:30:00Z"
      }
```

---

## 20. GET /api/auth/sessions

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id, current_device_id

2. Query Active Sessions
   - SQL:
     SELECT 
       id,
       device_id,
       device_name,
       device_type,
       user_agent,
       ip_address,
       created_at,
       last_used_at,
       expires_at
     FROM refresh_tokens
     WHERE user_id = :user_id
       AND used_at IS NULL
       AND expires_at > NOW()
     ORDER BY last_used_at DESC

3. Enrich Session Data
   - For each session:
   
   A. Parse User Agent:
     * Use library: ua-parser-js, express-useragent
     * Extract:
       - browser: "Chrome 118"
       - os: "Windows 10"
       - device_type: "desktop", "mobile", "tablet"
     * Generate device_name:
       - "iPhone 13 Pro" (if mobile)
       - "Chrome on Windows" (if desktop)
       - "Safari on macOS"
   
   B. GeoIP Lookup:
     * Use: MaxMind GeoIP2, IP2Location
     * ip_address → { city, country, region }
     * Format: "Ho Chi Minh City, Vietnam"
     * Cache results để improve performance
   
   C. Format Timestamps:
     * last_used_at → relative time
       - "2 minutes ago"
       - "3 hours ago"
       - "2 days ago"
     * created_at → full date: "Oct 15, 2025"
   
   D. Identify Current Session:
     * Compare device_id với current_device_id
     * Hoặc compare IP + user_agent
     * Set is_current = true

4. Sort Sessions
   - Current session first
   - Remaining by last_used_at DESC

5. Count Total
   - Total active sessions

6. Response
   - 200 OK
   - Body: {
       sessions: [
         {
           id: "uuid-1",
           device_name: "iPhone 13 Pro",
           device_type: "mobile",
           browser: "Safari 17.1",
           os: "iOS 17.1",
           location: "Ho Chi Minh City, Vietnam",
           ip_address: "123.45.67.89",
           last_active: "2 minutes ago",
           created_at: "2025-10-15T10:30:00Z",
           is_current: true
         },
         {
           id: "uuid-2",
           device_name: "MacBook Pro",
           device_type: "desktop",
           browser: "Chrome 118",
           os: "macOS 14.0",
           location: "Hanoi, Vietnam",
           ip_address: "123.45.67.90",
           last_active: "3 hours ago",
           created_at: "2025-10-10T08:00:00Z",
           is_current: false
         }
       ],
       total: 2
     }
```

---

## 21. DELETE /api/auth/sessions/:id

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id, current_session_id

2. Validate Session ID
   - session_id từ URL param
   - Format UUID hợp lệ?
   - Sanitize input (prevent injection)

3. Check Ownership
   - Query:
     SELECT * FROM refresh_tokens
     WHERE id = :session_id AND user_id = :user_id
   - Session không tồn tại → 404 "Session not found"
   - Session thuộc user khác → 404 "Session not found" (security)

4. Check Current Session
   - session_id === current_session_id?
   - Nếu TRUE → 400 "Cannot revoke current session. Use logout endpoint instead"

5. Get Session Info (before deletion)
   - Store: device_name, ip_address, location
   - Để gửi notification

6. Revoke Session (Transaction)
   - Begin transaction
   - Option A: Soft delete
     * UPDATE refresh_tokens SET:
       - used_at = NOW()
       - revoked_by = 'user'
       - revoked_at = NOW()
   - Option B: Hard delete
     * DELETE FROM refresh_tokens WHERE id = :session_id
   - Commit transaction

7. Optional - Blacklist Access Tokens
   - Nếu muốn revoke AT ngay lập tức:
   - Redis SET blacklist:session:{session_id} = 1
   - TTL = remaining token lifetime

8. Send Notification
   - Email: "Device logged out"
   - Content:
     * Device: "MacBook Pro in Hanoi"
     * Timestamp
     * Action by: Current device info
   - Warning: "Wasn't you? Secure your account immediately"

9. Log Activity
   - Ghi log session_revoked
   - Details: user_id, revoked_session_id, device_info, timestamp

10. Response
    - 200 OK
    - Body: {
        message: "Session terminated successfully",
        device: {
          name: "MacBook Pro",
          location: "Hanoi, Vietnam",
          last_active: "3 hours ago"
        }
      }
```

---

## 22. GET /api/auth/oauth/:provider

**Các bước thực hiện:**

```
1. Validate Provider
   - provider từ URL param
   - Supported providers: google, facebook, apple, github, microsoft, twitter
   - Provider không supported? → 400 "Unsupported OAuth provider"

2. Get Provider Config
   - Config từ environment variables hoặc database:
     * client_id
     * client_secret (không trả về client)
     * authorization_endpoint
     * scopes (openid, email, profile)
     * redirect_uri (callback URL)

3. Generate State Token (CSRF protection)
   - Random string: crypto.randomBytes(32).toString('hex')
   - Encode extra data (optional):
     * state_data = { state, timestamp, provider, redirect_uri }
     * Encrypt hoặc JWT sign

4. Store State in Redis
   - Key: oauth_state:{state}
   - Value: JSON { 
       user_ip: request.ip,
       user_agent: request.headers['user-agent'],
       timestamp: Date.now(),
       redirect_uri: client_redirect_uri (if provided)
     }
   - TTL: 600 seconds (10 phút)

5. Build Authorization URL
   - Google example:
     https://accounts.google.com/o/oauth2/v2/auth?
       client_id={CLIENT_ID}&
       redirect_uri={CALLBACK_URL}&
       response_type=code&
       scope=openid email profile&
       state={STATE_TOKEN}&
       access_type=offline&
       prompt=consent

   - Facebook example:
     https://www.facebook.com/v18.0/dialog/oauth?
       client_id={CLIENT_ID}&
       redirect_uri={CALLBACK_URL}&
       state={STATE_TOKEN}&
       scope=email,public_profile

   - GitHub example:
     https://github.com/login/oauth/authorize?
       client_id={CLIENT_ID}&
       redirect_uri={CALLBACK_URL}&
       state={STATE_TOKEN}&
       scope=user:email

6. Log Activity
   - Ghi log oauth_initiated: provider, state, IP, timestamp

7. Response
   - Option A (Redirect):
     * 302 Redirect
     * Location: authorization_url
   
   - Option B (Return URL - for SPA):
     * 200 OK
     * Body: {
         authorization_url: "https://...",
         state: "xxx",
         provider: "google"
       }
     * Client sẽ tự redirect
```

---

## 23. GET /api/auth/oauth/:provider/callback

**Các bước thực hiện:**

```
1. Validate Provider
   - provider từ URL param
   - Provider supported không?

2. Extract Query Params
   - code: Authorization code từ provider
   - state: CSRF token
   - error: Nếu user deny permission
   - error_description: Error details

3. Check Error from Provider
   - Query params có "error"?
   - Common errors:
     * access_denied: User từ chối
     * server_error: Provider error
   - Redirect về login page với error message:
     * /login?error=oauth_denied&provider=google

4. Verify State Token (CSRF protection)
   - Redis GET oauth_state:{state}
   - State không tồn tại → 400 "Invalid or expired OAuth state"
   - Expired (> 10 phút) → 400 "OAuth session expired"

5. Verify Request Origin (optional)
   - Compare stored IP/user_agent với current request
   - Mismatch → Log suspicious, có thể reject

6. Delete State Token
   - Redis DEL oauth_state:{state}
   - One-time use only

7. Exchange Code for Access Token
   - POST đến provider's token endpoint
   
   Google:
   POST https://oauth2.googleapis.com/token
   Content-Type: application/x-www-form-urlencoded
   Body: {
     code: "xxx",
     client_id: "xxx",
     client_secret: "xxx",
     redirect_uri: "xxx",
     grant_type: "authorization_code"
   }
   
   Response: {
     access_token: "ya29.xxx",
     refresh_token: "1//xxx",
     id_token: "eyJhbGc...",
     expires_in: 3600,
     token_type: "Bearer"
   }

8. Get User Info from Provider
   - Call provider's userinfo API với access_token
   
   Google:
   GET https://www.googleapis.com/oauth2/v3/userinfo
   Authorization: Bearer {access_token}
   
   Response: {
     sub: "115990321234567890",
     email: "user@gmail.com",
     email_verified: true,
     name: "John Doe",
     picture: "https://...",
     given_name: "John",
     family_name: "Doe"
   }
   
   Facebook:
   GET https://graph.facebook.com/me?fields=id,name,email,picture
   
   GitHub:
   GET https://api.github.com/user

9. Find or Create User
   
   A. Check existing social account:
   - Query social_accounts:
     WHERE provider = X AND provider_user_id = Y
   - Found → Get user_id, proceed to login
   
   B. Check existing user by email:
   - Query users: WHERE email = provider_email
   - Found:
     * User exists but not linked
     * Link provider account
     * Proceed to login
   
   C. Create new user (Transaction):
   - Begin transaction
   - Generate username từ email (username before @)
   - Check username uniqueness, add numbers if needed
   - INSERT users:
     * email
     * username
     * email_verified = true (OAuth provider verified)
     * password = NULL (OAuth user)
     * avatar_url (từ provider)
     * first_name, last_name (từ provider)
     * created_at = NOW()
   - INSERT social_accounts:
     * user_id
     * provider
     * provider_user_id
     * provider_email
     * access_token (encrypted)
     * refresh_token (encrypted, if provided)
     * profile_url
     * avatar_url
     * linked_at = NOW()
   - Commit transaction

10. Generate Login Tokens
    - Access token: JWT với payload { user_id, email, roles, ... }
    - Refresh token: crypto.randomBytes(64)

11. Create Session
    - Extract device info từ request
    - INSERT refresh_tokens:
      * token_hash
      * user_id
      * device_id, device_name
      * user_agent, ip_address
      * created_at, last_used_at
      * expires_at = NOW() + 30 days

12. Update User
    - UPDATE users SET:
      * last_login_at = NOW()
      * last_login_ip = current_ip
    - Nếu avatar_url NULL → update từ provider

13. Log Activity
    - Ghi log oauth_login_success
    - Details: provider, new_user (true/false), user_id, IP, timestamp

14. Redirect to Frontend
    - Get redirect_uri từ state data (nếu có)
    - Build URL:
      Option A: Query params
      https://yourapp.com/auth/callback?
        access_token={TOKEN}&
        refresh_token={TOKEN}&
        new_user=true
      
      Option B: Hash fragment (more secure) (ưu tiên)
      https://yourapp.com/auth/callback#
        access_token={TOKEN}&
        refresh_token={TOKEN}
      
      Option C: Set secure httpOnly cookies
      Set-Cookie: access_token=...; HttpOnly; Secure; SameSite=Strict
      Set-Cookie: refresh_token=...; HttpOnly; Secure; SameSite=Strict
      Redirect: https://yourapp.com/dashboard

15. Response
    - 302 Redirect
    - Location: redirect_url_with_tokens
```

---

## 24. POST /api/auth/social/link

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id (user đã login)

2. Validate Input
   - provider: required (google, facebook, apple, github, etc.)
   - code: required (Authorization code từ OAuth flow)
   - redirect_uri: required (Callback URL đã dùng)

3. Validate Provider
   - Provider có supported không?
   - Config exists? (client_id, client_secret)

4. Exchange Code for Access Token
   - POST đến provider's token endpoint
   - Same như OAuth callback flow
   - Body: { code, client_id, client_secret, redirect_uri, grant_type }
   - Get: access_token, refresh_token (optional), id_token

5. Get Provider User Info
   - Call provider API với access_token
   - Google: GET /oauth2/v3/userinfo
   - Facebook: GET /me?fields=id,name,email,picture
   - Extract:
     * provider_user_id (sub, id)
     * provider_email
     * name
     * picture/avatar

6. Check Duplicate Provider Account
   - Query social_accounts:
     WHERE provider = X AND provider_user_id = Y
   - Found?
     * Check user_id của record
     * Same user → 409 "Provider account already linked to your account"
     * Different user → 409 "This {provider} account is already linked to another user"

7. Check User's Existing Link
   - Query: WHERE user_id = X AND provider = Y
   - Found → 400 "{provider} account already linked. Unlink first if you want to change."

8. Verify Email Match (Optional warning)
   - Compare user.email với provider_email
   - Khác nhau?
     * Log warning
     * Optional: Require user confirmation
     * Có thể continue nhưng notify user

9. Link Account (Transaction)
   - Begin transaction
   - INSERT social_accounts:
     * user_id
     * provider
     * provider_user_id
     * provider_email
     * access_token (encrypted với AES)
     * refresh_token (encrypted, if exists)
     * token_expires_at
     * profile_url
     * avatar_url
     * linked_at = NOW()
   - Commit transaction

10. Update User Avatar (Optional)
    - Nếu user.avatar_url IS NULL:
      * UPDATE users SET avatar_url = provider_avatar

11. Send Notification
    - Email: "{provider} account linked successfully"
    - Content:
      * Provider account: provider_email
      * Linked at: timestamp
      * Device: device_name
      * IP: ip_address
    - Security notice: "Wasn't you? Secure your account"

12. Log Activity
    - Ghi log social_account_linked
    - Details: user_id, provider, provider_email, timestamp

13. Response
    - 200 OK
    - Body: {
        message: "{provider} account linked successfully",
        linked_account: {
          provider: "google",
          provider_email: "user@gmail.com",
          avatar_url: "https://...",
          linked_at: "2025-10-15T10:30:00Z"
        }
      }
```

---

## 25. DELETE /api/auth/social/unlink/:provider

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Validate Provider
   - provider từ URL param
   - Provider supported không?
   - Lowercase, sanitize

3. Find Linked Account
   - Query social_accounts:
     WHERE user_id = X AND provider = Y
   - Not found → 404 "{provider} account not linked"

4. Check Safety - Last Login Method
   - Query user login methods:
     SELECT 
       (CASE WHEN password IS NOT NULL THEN 1 ELSE 0 END) as has_password,
       COUNT(sa.id) as social_accounts_count
     FROM users u
     LEFT JOIN social_accounts sa ON u.id = sa.user_id
     WHERE u.id = :user_id
   
   - Condition check:
     * has_password = 0 (no password)
     * social_accounts_count = 1 (only this provider)
     * → 400 "Cannot unlink last login method. Please set a password first"

5. Require Password Verification
   - Check header: X-Password-Verification
   - Extract verification_token
   - Redis GET password_verified:{user_id}:{token}
   - Not found/expired → 403 "Password verification required"

6. Optional - Revoke Provider Access Token
   - Call provider's token revoke endpoint
   - Revoke stored access_token để app không access provider data
   
   Google:
   POST https://oauth2.googleapis.com/revoke
   Content-Type: application/x-www-form-urlencoded
   Body: token={access_token}
   
   Facebook:
   DELETE https://graph.facebook.com/v18.0/{user_id}/permissions
   
   - Handle gracefully nếu API fails (log error, continue)

7. Delete Link (Transaction)
   - Begin transaction
   - DELETE FROM social_accounts
     WHERE user_id = X AND provider = Y
   - Commit transaction

8. Send Notification
   - Email: "{provider} account disconnected"
   - Content:
     * Provider email: provider_email
     * Disconnected at: timestamp
     * Device: device_name
     * IP: ip_address
   - Warning: "Wasn't you? Secure your account immediately"

9. Log Activity
   - Ghi log social_account_unlinked
   - CRITICAL security event
   - Details: user_id, provider, provider_email, timestamp

10. Response
    - 200 OK
    - Body: {
        message: "{provider} account unlinked successfully",
        remaining_login_methods: {
          has_password: true,
          linked_providers: ["facebook", "github"]
        }
      }
```

---

## 26. GET /api/auth/login-history

**Các bước thực hiện:**

```
1. Authenticate
   - Verify access token
   - Extract user_id

2. Parse Query Parameters
   - page: default 1, min 1
   - limit: default 50, max 100, min 10
   - status: "success" | "failed" | "all" (default "all")
   - from_date: ISO date string (optional)
   - to_date: ISO date string (optional)
   - device_type: "mobile" | "desktop" | "tablet" (optional)

3. Validate & Sanitize Params
   - Parse dates, validate format
   - Sanitize để prevent injection
   - Calculate offset: (page - 1) * limit

4. Build Query Filters
   - Base: WHERE user_id = :user_id
   - Status filter:
     * status = 'success' → AND status = 'success'
     * status = 'failed' → AND status = 'failed'
     * status = 'all' → no filter
   - Date range:
     * from_date → AND created_at >= :from_date
     * to_date → AND created_at <= :to_date
   - Device type:
     * device_type → AND device_type = :device_type

5. Query Login History
   - SQL:
     SELECT 
       id,
       user_id,
       login_type, -- 'password', 'oauth_google', 'oauth_facebook', '2fa'
       status, -- 'success', 'failed'
       failure_reason, -- 'invalid_password', 'account_locked', '2fa_failed', etc.
       ip_address,
       user_agent,
       device_type, -- 'mobile', 'desktop', 'tablet'
       browser,
       os,
       location_city,
       location_country,
       latitude,
       longitude,
       created_at
     FROM login_history
     WHERE user_id = :user_id
       AND (:status IS NULL OR :status = 'all' OR status = :status)
       AND (:from_date IS NULL OR created_at >= :from_date)
       AND (:to_date IS NULL OR created_at <= :to_date)
       AND (:device_type IS NULL OR device_type = :device_type)
     ORDER BY created_at DESC
     LIMIT :limit OFFSET :offset

6. Enrich Data for Each Record
   
   A. Parse User Agent (nếu chưa có):
     * Library: ua-parser-js
     * Extract: browser, os, device_type
     * Cache parsed results
   
   B. GeoIP Lookup (nếu chưa có location):
     * MaxMind GeoIP2: ip → city, country, lat, long
     * Cache lookup results
     * Store: location_city, location_country
   
   C. Format Timestamps:
     * created_at → relative time
       - "2 minutes ago"
       - "3 hours ago"
       - "Yesterday at 10:30 AM"
       - "Oct 14, 2025"
   
   D. Detect Anomalies:
     * New location (distance > 500km from last login)
     * New device (device_id first time seen)
     * Failed attempts clusters (>3 trong 10 phút)
     * Unusual login time (3 AM nếu thường login 9-5 PM)
     * Mark: is_suspicious = true

7. Count Total Records
   - Same filters nhưng COUNT(*):
     SELECT COUNT(*) as total
     FROM login_history
     WHERE ... (same filters)

8. Calculate Statistics (Optional)
   - Query aggregations:
     SELECT 
       COUNT(*) as total_logins,
       SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successful_logins,
       SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed_attempts,
       COUNT(DISTINCT device_id) as unique_devices,
       COUNT(DISTINCT location_city) as unique_locations,
       COUNT(DISTINCT DATE(created_at)) as active_days
     FROM login_history
     WHERE user_id = :user_id
       AND created_at >= NOW() - INTERVAL '30 days'

9. Response
   - 200 OK
   - Body: {
       history: [
         {
           id: "uuid-1",
           login_type: "password",
           status: "success",
           device: "iPhone 13 Pro",
           device_type: "mobile",
           browser: "Safari 17.1",
           os: "iOS 17.1",
           location: "Ho Chi Minh City, Vietnam",
           coordinates: { lat: 10.8231, lng: 106.6297 },
           ip_address: "123.45.67.89",
           timestamp: "2025-10-15T10:30:00Z",
           relative_time: "2 hours ago",
           is_suspicious: false
         },
         {
           id: "uuid-2",
           login_type: "password",
           status: "failed",
           failure_reason: "invalid_password",
           device: "Chrome on Windows",
           device_type: "desktop",
           browser: "Chrome 118",
           os: "Windows 10",
           location: "Unknown",
           ip_address: "123.45.67.100",
           timestamp: "2025-10-15T09:15:00Z",
           relative_time: "3 hours ago",
           is_suspicious: true
         },
         {
           id: "uuid-3",
           login_type: "oauth_google",
           status: "success",
           device: "MacBook Pro",
           location: "Hanoi, Vietnam",
           timestamp: "2025-10-14T14:20:00Z",
           relative_time: "Yesterday",
           is_suspicious: false
         }
       ],
       pagination: {
         page: 1,
         limit: 50,
         total: 156,
         total_pages: 4,
         has_more: true,
         has_previous: false
       },
       statistics: {
         total_logins: 150,
         successful_logins: 144,
         failed_attempts: 6,
         unique_devices: 3,
         unique_locations: 2,
         active_days: 28
       }
     }
```
