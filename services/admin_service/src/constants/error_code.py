from core.constant import ServiceIdentity

SERVICE_ID = ServiceIdentity.API_GATEWAY.value

ERROR_MESSAGES = {
    int(f"200{SERVICE_ID}000"): "Success",
    int(f"400{SERVICE_ID}001"): "Bad Request",
}
