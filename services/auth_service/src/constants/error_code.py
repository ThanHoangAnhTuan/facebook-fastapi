from core.constant import ServiceIdentity

SERVICE_ID = ServiceIdentity.AUTH_SERVICE.value

ERROR_MESSAGES = {
    # 200 - Success responses
    int(f"200{SERVICE_ID}000"): "Success",
    int(f"200{SERVICE_ID}001"): "Login success",
    int(f"200{SERVICE_ID}002"): "User registered successfully",
    int(f"200{SERVICE_ID}003"): "Logout successful",
    int(f"200{SERVICE_ID}004"): "Active sessions retrieved successfully",
    int(f"200{SERVICE_ID}005"): "Logged out from all devices successfully",
    int(f"200{SERVICE_ID}006"): "Access token refreshed successfully",
    int(f"200{SERVICE_ID}007"): "Session revoked successfully",
    int(f"200{SERVICE_ID}008"): "Password reset email sent successfully",
    int(f"200{SERVICE_ID}009"): "Password reset successfully",
    int(f"200{SERVICE_ID}010"): "Password changed successfully",
    int(f"200{SERVICE_ID}011"): "Password verified successfully",
    int(f"200{SERVICE_ID}012"): "Email verification sent successfully",
    int(f"200{SERVICE_ID}013"): "Email verified successfully",
    int(f"200{SERVICE_ID}014"): "Verification status retrieved successfully",
    int(f"200{SERVICE_ID}015"): "Phone verification sent successfully",
    int(f"200{SERVICE_ID}016"): "Phone verified successfully",
    # 400 - Bad Request
    int(f"400{SERVICE_ID}001"): "Email already exists",
    int(f"400{SERVICE_ID}002"): "Username already exists",
    int(f"400{SERVICE_ID}003"): "Invalid or expired password reset token",
    int(f"400{SERVICE_ID}004"): "Invalid or expired email verification token",
    int(f"400{SERVICE_ID}005"): "Email already verified",
    int(f"400{SERVICE_ID}006"): "Invalid or expired phone verification code",
    int(f"400{SERVICE_ID}007"): "Current password is incorrect",
    # 401 - Unauthorized
    # SECURITY: Use generic message (40103001) for ALL authentication failures
    # to prevent user enumeration. Only use specific messages AFTER successful
    # password verification for authorization failures.
    int(f"401{SERVICE_ID}001"): "Invalid email or password",  # Generic auth failure
    int(f"401{SERVICE_ID}003"): "Invalid or expired access token",
    int(f"401{SERVICE_ID}004"): "Invalid or expired refresh token",
    int(f"401{SERVICE_ID}005"): "Refresh token has been revoked",
    int(f"401{SERVICE_ID}006"): "Email verification required",  # After auth succeeds
    int(f"401{SERVICE_ID}007"): "Account has been disabled",  # After auth succeeds
    int(
        f"401{SERVICE_ID}008"
    ): "Account temporarily locked due to multiple failed login attempts",  # After auth succeeds
    # 404 - Not Found
    int(f"404{SERVICE_ID}001"): "Session not found or already revoked",
    int(f"404{SERVICE_ID}002"): "User not found",
    int(f"404{SERVICE_ID}003"): "Email not found",
    # 429 - Too Many Requests
    int(
        f"429{SERVICE_ID}001"
    ): "Rate limit exceeded. Please try again later",  # Middleware rate limiting
    int(
        f"429{SERVICE_ID}002"
    ): "Too many password reset requests. Please try again later",
    int(
        f"429{SERVICE_ID}003"
    ): "Too many verification email requests. Please try again later",
    int(
        f"429{SERVICE_ID}004"
    ): "Too many phone verification requests. Please try again later",
    # 500 - Internal Server Error
    int(f"500{SERVICE_ID}001"): "Failed to create user account",
    int(f"500{SERVICE_ID}002"): "Failed to authenticate user",
    int(f"500{SERVICE_ID}003"): "Database error during user creation",
    int(f"500{SERVICE_ID}004"): "Failed to process logout request",
    int(f"500{SERVICE_ID}005"): "Failed to refresh access token",
    int(f"500{SERVICE_ID}006"): "Failed to retrieve active sessions",
    int(f"500{SERVICE_ID}007"): "Failed to logout from all devices",
    int(f"500{SERVICE_ID}008"): "Failed to revoke session",
    int(f"500{SERVICE_ID}009"): "Failed to send password reset email",
    int(f"500{SERVICE_ID}010"): "Failed to reset password",
    int(f"500{SERVICE_ID}011"): "Failed to change password",
    int(f"500{SERVICE_ID}012"): "Failed to send verification email",
    int(f"500{SERVICE_ID}013"): "Failed to verify email",
    int(f"500{SERVICE_ID}014"): "Failed to send phone verification",
    int(f"500{SERVICE_ID}015"): "Failed to verify phone",
    int(f"500{SERVICE_ID}016"): "Service unhealthy",
}
