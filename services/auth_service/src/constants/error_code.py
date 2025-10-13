from core.constant import ServiceIdentity

SERVICE_ID = ServiceIdentity.AUTH_SERVICE.value

ERROR_MESSAGES = {
    # 200
    int(f"200{SERVICE_ID}000"): "Success",
    int(f"200{SERVICE_ID}001"): "Login success",
    int(f"200{SERVICE_ID}002"): "User registered successfully",
    # # 400
    int(f"400{SERVICE_ID}001"): "Email already exists",
    int(f"400{SERVICE_ID}002"): "Username already exists",
    # # 401
    int(f"401{SERVICE_ID}001"): "Invalid email or password",
    int(f"401{SERVICE_ID}002"): "Account is not active",
    # 500
    int(f"500{SERVICE_ID}001"): "Failed to create user account",
    int(f"500{SERVICE_ID}002"): "Failed to authenticate user",
    int(f"500{SERVICE_ID}003"): "Database error during user creation",
}
