from core.constant import ServiceIdentity

SERVICE_ID = ServiceIdentity.AUTH_SERVICE.value

ERROR_MESSAGES = {
    # 200
    int(f"200{SERVICE_ID}000"): "Success",
    # 400
    int(f"400{SERVICE_ID}001"): "Email already exists",
    int(f"400{SERVICE_ID}002"): "Username already exists",
    # 401
    # 403
    # 404
    # 500
    int(f"500{SERVICE_ID}001"): "Database error during user creation",
}
