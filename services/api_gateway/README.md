# API Gateway Parameter Validation Component

A comprehensive, production-ready parameter validation system for FastAPI-based API Gateway, implementing security protections, schema validation, and performance optimizations as specified in the Facebook clone microservices architecture.

## Overview

The Parameter Validation component provides:

- **Comprehensive Request Validation**: Headers, query parameters, path parameters, request body
- **Security Protection**: XSS, SQL injection, command injection, path traversal prevention
- **Schema-Based Validation**: Pydantic models with custom validation rules
- **Performance Optimization**: Caching, async validation, early termination
- **Flexible Configuration**: Multiple validation levels and security settings
- **FastAPI Integration**: Dependencies and middleware for easy integration

## Architecture

```
Parameter Validation Component
├── README.md                 # This comprehensive documentation
├── src/components/           # Core validation components
│   ├── validator.py              # Main validation engine
│   ├── validation_config.py      # Configuration models
│   ├── validation_schemas.py     # Schema management system
│   ├── security_filters.py       # Security threat detection
│   └── validation_dependency.py  # FastAPI dependencies
└── docs/components/          # Additional documentation
    └── IMPLEMENTATION_SUMMARY.md # Implementation summary
```

## Features

### Security Protections

- **XSS Protection**: Script tag filtering, event handler detection, javascript: URL blocking
- **SQL Injection Prevention**: Pattern matching for SQL injection attempts
- **Command Injection Protection**: Shell command and separator detection
- **Path Traversal Prevention**: Directory traversal attempt detection
- **LDAP Injection Protection**: LDAP query manipulation detection
- **Input Sanitization**: HTML encoding, Unicode normalization, control character removal

### Validation Capabilities

- **Type Validation**: String, integer, float, boolean, email, URL, UUID validation
- **Size Limits**: Payload size, string length, array length, object depth limits
- **Pattern Matching**: Regex pattern validation with caching
- **File Upload Validation**: File type, size, and security validation
- **Content Type Validation**: MIME type restrictions and validation

### Performance Optimizations

- **Schema Caching**: LRU cache for validation schemas with TTL management
- **Early Termination**: Stop validation on first critical error
- **Async Validation**: Non-blocking validation for large payloads
- **Connection Pooling**: Efficient resource utilization
- **Rate Limiting**: Validation rate limiting to prevent abuse

## Quick Start

### Basic Usage

```python
from fastapi import FastAPI, Request
from components import ValidateStrict, ValidateNormal, ValidationResult

app = FastAPI()

@app.post("/api/v1/users")
async def create_user(
    request: Request,
    validation_result: ValidationResult = ValidateStrict
):
    # Validation is automatically performed
    # Access sanitized data if needed
    sanitized_data = validation_result.sanitized_data

    return {"message": "User created successfully"}
```

### Custom Configuration

```python
from components import ValidationConfig, ValidationDependency, get_validation_dependency

# Create custom configuration
config = ValidationConfig(
    max_payload_size=1_000_000,  # 1MB
    security_level="high",
    validation_level="strict",
    enable_xss_protection=True,
    enable_sql_injection_protection=True
)

@app.post("/api/v1/sensitive-operation")
async def sensitive_operation(
    request: Request,
    validation_result: ValidationResult = Depends(ValidationDependency(config))
):
    return {"message": "Operation completed"}
```

### Schema-Based Validation

```python
from components import ValidationSchemas, EndpointSchema, ValidationRule, FieldType

# Define endpoint schema
schema = EndpointSchema(
    endpoint_path="/api/v1/users",
    http_methods=["POST"],
    body_schema={
        "type": "object",
        "required": ["email", "password"],
        "properties": {
            "email": {"type": "string", "format": "email"},
            "password": {"type": "string", "minLength": 8}
        }
    },
    query_params=[
        ValidationRule(
            field_name="invite_code",
            field_type=FieldType.STRING,
            required=False,
            pattern="^[A-Z0-9]{6,20}$"
        )
    ]
)
```

## Configuration

### Validation Levels

- **STRICT**: Maximum validation with all security checks enabled
- **NORMAL**: Standard validation for typical operations
- **LENIENT**: Minimal validation for public endpoints

### Security Levels

- **HIGH**: All security protections enabled, strict pattern matching
- **MEDIUM**: Most protections enabled, balanced performance
- **LOW**: Basic protections only, optimized for performance

### Configuration Options

```python
class ValidationConfig:
    # Size limits
    max_payload_size: int = 10_000_000  # 10MB
    max_query_params: int = 100
    max_header_size: int = 8192  # 8KB
    max_url_length: int = 2048
    max_form_fields: int = 50

    # Security settings
    enable_xss_protection: bool = True
    enable_sql_injection_protection: bool = True
    enable_command_injection_protection: bool = True
    enable_path_traversal_protection: bool = True

    # Content restrictions
    allowed_content_types: List[str] = [
        "application/json",
        "application/x-www-form-urlencoded",
        "multipart/form-data"
    ]

    # File upload settings
    max_file_size: int = 50_000_000  # 50MB
    max_files_per_request: int = 10
    allowed_file_types: List[str] = [
        "image/jpeg", "image/png", "application/pdf"
    ]

    # Performance settings
    cache_validation_schemas: bool = True
    schema_cache_ttl: int = 300  # 5 minutes
    enable_early_termination: bool = True
    async_validation_threshold: int = 1_000_000  # 1MB
```

## Examples

This section provides comprehensive examples demonstrating various ways to integrate and use the Parameter Validation component in your FastAPI applications.

### Example 1: Predefined Validation Dependencies

Use the built-in validation dependencies for common scenarios:

```python
from fastapi import FastAPI, Request
from components import ValidateStrict, ValidateNormal, ValidateLenient, ValidationResult

app = FastAPI(title="API Gateway with Parameter Validation")

@app.post("/api/v1/users/register")
async def register_user(
    request: Request,
    validation_result: ValidationResult = ValidateStrict  # Strict validation for user registration
):
    """
    Example endpoint using strict validation for user registration

    This endpoint requires the highest level of security validation
    including all XSS, SQL injection, and other threat detection.
    """
    # Validation is automatically performed by the dependency
    # If we reach this point, validation was successful

    # Access sanitized data if needed
    sanitized_data = validation_result.sanitized_data

    return {
        "message": "User registration validated successfully",
        "validation_time_ms": validation_result.validation_time_ms,
        "fields_validated": validation_result.fields_validated
    }

@app.get("/api/v1/posts")
async def get_posts(
    request: Request,
    validation_result: ValidationResult = ValidateNormal  # Normal validation for data retrieval
):
    """Example endpoint using normal validation for post retrieval"""
    return {
        "message": "Posts retrieved successfully",
        "validation_time_ms": validation_result.validation_time_ms
    }

@app.get("/api/v1/public/health")
async def health_check(
    request: Request,
    validation_result: ValidationResult = ValidateLenient  # Lenient validation for health checks
):
    """Example endpoint using lenient validation for health checks"""
    return {
        "status": "healthy",
        "validation_time_ms": validation_result.validation_time_ms
    }
```

### Example 2: Custom Validation Configuration

Create custom validation configurations for specific endpoints:

```python
from components import ValidationConfig, ValidationDependency, get_validation_dependency

@app.post("/api/v1/files/upload")
async def upload_file(
    request: Request,
    validation_result: ValidationResult = Depends(
        get_validation_dependency(
            security_level="high",
            validation_level="strict"
        )
    )
):
    """Example endpoint with custom validation configuration for file uploads"""
    return {
        "message": "File upload validated successfully",
        "threats_detected": len(validation_result.threats_detected),
        "validation_time_ms": validation_result.validation_time_ms
    }

# Define custom configuration class
class CustomValidationConfig(ValidationConfig):
    """Custom validation configuration for sensitive operations"""
    max_payload_size: int = 1_000_000  # 1MB limit for sensitive operations
    enable_xss_protection: bool = True
    enable_sql_injection_protection: bool = True
    validation_level: str = "strict"
    security_level: str = "high"

@app.put("/api/v1/users/{user_id}/profile")
async def update_user_profile(
    user_id: str,
    request: Request,
    validation_result: ValidationResult = Depends(
        ValidationDependency(CustomValidationConfig())
    )
):
    """Example endpoint with completely custom validation configuration"""
    return {
        "message": f"User {user_id} profile updated successfully",
        "validation_result": {
            "is_valid": validation_result.is_valid,
            "errors": validation_result.errors,
            "warnings": validation_result.warnings,
            "threats_detected": [t.value for t in validation_result.threats_detected],
            "validation_time_ms": validation_result.validation_time_ms,
            "fields_validated": validation_result.fields_validated
        }
    }
```

### Example 3: Manual Validation

For complex scenarios where you need more control over the validation process:

```python
from components import ValidationConfig, RequestValidator
from fastapi import HTTPException

@app.post("/api/v1/complex/operation")
async def complex_operation(request: Request):
    """Example of manual validation for complex scenarios"""
    # Create custom validator
    config = ValidationConfig(
        max_payload_size=5_000_000,  # 5MB
        security_level="high",
        validation_level="strict",
        enable_xss_protection=True,
        enable_sql_injection_protection=True,
        max_query_params=50
    )

    validator = RequestValidator(config)

    # Perform validation
    result = await validator.validate_request(request)

    # Handle validation result
    if not result.is_valid:
        # Create detailed error response
        error_details = {
            "validation_errors": result.errors,
            "security_threats": [t.value for t in result.threats_detected],
            "validation_time_ms": result.validation_time_ms
        }

        raise HTTPException(
            status_code=400,
            detail="Request validation failed",
            headers={"X-Validation-Errors": str(len(result.errors))}
        )

    # Proceed with business logic
    return {
        "message": "Complex operation completed successfully",
        "validation_stats": {
            "validation_time_ms": result.validation_time_ms,
            "fields_validated": result.fields_validated,
            "sanitized_data_available": result.sanitized_data is not None
        }
    }
```

### Example 4: Middleware-Style Validation

Apply validation to all requests using middleware:

```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.middleware("http")
async def validation_middleware(request: Request, call_next):
    """
    Example middleware that applies validation to all requests

    This demonstrates how to use the validator as middleware rather than
    as a dependency on individual routes.
    """
    # Skip validation for certain paths
    skip_paths = ["/docs", "/openapi.json", "/health"]
    if request.url.path in skip_paths:
        return await call_next(request)

    # Apply validation
    config = ValidationConfig(
        validation_level="normal",
        security_level="medium",
        enable_xss_protection=True,
        enable_sql_injection_protection=True
    )

    validator = RequestValidator(config)

    try:
        result = await validator.validate_request(request)

        if not result.is_valid:
            # Return validation error response
            return JSONResponse(
                status_code=400,
                content={
                    "error": "Request validation failed",
                    "validation_errors": result.errors,
                    "validation_time_ms": result.validation_time_ms
                }
            )

        # Add validation result to request state for access in route handlers
        request.state.validation_result = result

        # Continue processing
        response = await call_next(request)

        # Add validation metrics to response headers
        response.headers["X-Validation-Time"] = str(result.validation_time_ms)
        response.headers["X-Fields-Validated"] = str(result.fields_validated)

        return response

    except Exception as e:
        # Handle validation errors
        return JSONResponse(
            status_code=500,
            content={
                "error": f"Validation error: {str(e)}",
                "status_code": 500
            }
        )
```

### Example 5: Schema-Based Validation Setup

Set up validation schemas for different endpoints:

```python
from components import ValidationSchemas, EndpointSchema, ValidationRule, FieldType

async def setup_validation_schemas():
    """Example of how to set up validation schemas for different endpoints"""
    schemas = ValidationSchemas()

    # User registration schema
    user_registration_schema = EndpointSchema(
        endpoint_path="/api/v1/users/register",
        http_methods=["POST"],
        body_schema={
            "type": "object",
            "required": ["email", "username", "password"],
            "properties": {
                "email": {"type": "string", "format": "email"},
                "username": {"type": "string", "minLength": 3, "maxLength": 50},
                "password": {"type": "string", "minLength": 8}
            }
        },
        query_params=[
            ValidationRule(
                field_name="invite_code",
                field_type=FieldType.STRING,
                required=False,
                max_length=20,
                pattern="^[A-Z0-9]{6,20}$"
            )
        ],
        rate_limit=100,  # 100 requests per minute
        cacheable=False
    )

    # File upload schema
    file_upload_schema = EndpointSchema(
        endpoint_path="/api/v1/files/upload",
        http_methods=["POST"],
        file_upload=True,
        max_file_size=50_000_000,  # 50MB
        allowed_file_types=["image/jpeg", "image/png", "application/pdf"],
        rate_limit=10  # 10 uploads per minute
    )

    # Add schemas to the validation system
    schemas.add_schema("user_registration", user_registration_schema)
    schemas.add_schema("file_upload", file_upload_schema)

    return schemas

# Usage in endpoint
@app.post("/api/v1/users/register")
async def register_user_with_schema(
    request: Request,
    validation_result: ValidationResult = ValidateStrict
):
    """User registration with predefined schema validation"""
    # Schema validation is automatically applied based on endpoint path
    return {"message": "User registered with schema validation"}
```

### Example 6: Performance Monitoring

Monitor validation performance and retrieve statistics:

```python
@app.get("/api/v1/admin/validation/stats")
async def get_validation_stats():
    """Example endpoint to retrieve validation performance statistics"""
    validator = RequestValidator()
    stats = validator.get_performance_stats()

    return {
        "validation_statistics": stats,
        "timestamp": "2024-01-15T10:30:00Z"
    }

# Example response:
{
    "validation_statistics": {
        "total_validations": 1000,
        "average_validation_time_ms": 12.5,
        "total_validation_time_ms": 12500.0,
        "cache_stats": {
            "cache_size": 45,
            "schemas_loaded": 12,
            "cache_ttl": 300
        }
    },
    "timestamp": "2024-01-15T10:30:00Z"
}
```

### Example 7: Custom Error Handling

Implement custom exception handlers for validation errors:

```python
from pydantic import ValidationError
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(ValidationError)
async def validation_exception_handler(request: Request, exc: ValidationError):
    """Custom exception handler for validation errors"""
    return JSONResponse(
        status_code=400,
        content={
            "error": "Request validation failed",
            "details": str(exc),
            "error_code": 40000001,
            "timestamp": "2024-01-15T10:30:00Z",
            "path": request.url.path,
            "method": request.method
        }
    )
```

### Example 8: Testing Validation

Example test cases for validation functionality:

```python
import pytest
from fastapi.testclient import TestClient
from components import RequestValidator, ValidationConfig

@pytest.mark.asyncio
async def test_xss_protection():
    """Test XSS protection functionality"""
    validator = RequestValidator(ValidationConfig(enable_xss_protection=True))

    # Mock request with XSS payload
    request = MockRequest(
        json={"comment": "<script>alert('xss')</script>"}
    )

    result = await validator.validate_request(request)

    assert not result.is_valid
    assert any("xss" in str(threat) for threat in result.threats_detected)

def test_validation_dependency():
    """Test validation dependency integration"""
    client = TestClient(app)

    # Test with invalid payload
    response = client.post(
        "/api/v1/users",
        json={"email": "invalid-email"}
    )

    assert response.status_code == 400
    assert "validation_errors" in response.json()
```

### Example 9: Security Threat Detection

Example of how the component detects and handles security threats:

```python
from components import SecurityFilters, SecurityThreatType

# Example of threat detection
filters = SecurityFilters(security_level="high")

# Test different types of threats
test_inputs = [
    "<script>alert('xss')</script>",  # XSS
    "'; DROP TABLE users; --",        # SQL Injection
    "$(rm -rf /)",                    # Command Injection
    "../../../etc/passwd"             # Path Traversal
]

for user_input in test_inputs:
    threats = filters.scan_for_threats(user_input)

    if SecurityThreatType.XSS in threats:
        print(f"XSS detected in: {user_input}")
    if SecurityThreatType.SQL_INJECTION in threats:
        print(f"SQL Injection detected in: {user_input}")
    if SecurityThreatType.COMMAND_INJECTION in threats:
        print(f"Command Injection detected in: {user_input}")
    if SecurityThreatType.PATH_TRAVERSAL in threats:
        print(f"Path Traversal detected in: {user_input}")

# Example of input sanitization
sanitized = filters.sanitize_string(
    value="<script>alert('xss')</script>Hello",
    strip_html=True
)
# Result: "&lt;script&gt;alert('xss')&lt;/script&gt;Hello"
```

### Example 10: Complete Application Setup

Here's how to set up a complete FastAPI application with the Parameter Validation component:

```python
from fastapi import FastAPI, Request, Depends
from components import (
    ValidateStrict, ValidateNormal, ValidateLenient,
    ValidationResult, ValidationConfig, ValidationDependency
)

# Initialize FastAPI app
app = FastAPI(
    title="API Gateway with Parameter Validation",
    description="Example application demonstrating parameter validation",
    version="1.0.0"
)

# Global validation configuration
global_config = ValidationConfig(
    max_payload_size=10_000_000,  # 10MB
    security_level="high",
    validation_level="normal",
    enable_xss_protection=True,
    enable_sql_injection_protection=True,
    cache_validation_schemas=True
)

# Apply validation to all routes (optional)
@app.middleware("http")
async def global_validation_middleware(request: Request, call_next):
    """Global validation middleware"""
    # Skip for documentation and health endpoints
    if request.url.path in ["/docs", "/openapi.json", "/health"]:
        return await call_next(request)

    # Add validation timestamp
    request.state.validation_start = time.time()
    response = await call_next(request)

    # Add performance headers
    if hasattr(request.state, 'validation_result'):
        result = request.state.validation_result
        response.headers["X-Validation-Time"] = str(result.validation_time_ms)

    return response

# Example endpoints with different validation levels
@app.post("/api/v1/auth/login")
async def login(validation_result: ValidationResult = ValidateStrict):
    """Login endpoint with strict validation"""
    return {"message": "Login successful", "token": "jwt_token_here"}

@app.get("/api/v1/posts")
async def get_posts(validation_result: ValidationResult = ValidateNormal):
    """Get posts with normal validation"""
    return {"posts": [], "total": 0}

@app.get("/health")
async def health_check(validation_result: ValidationResult = ValidateLenient):
    """Health check with minimal validation"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
```

## Error Handling

### Validation Errors

The component uses standardized error codes following the API Gateway pattern:

- **40000001**: Request validation failed
- **42900001**: Validation rate limit exceeded
- **50000001**: Internal validation error

### Error Response Format

```json
{
  "success": false,
  "error": {
    "code": 40000001,
    "message": "Request validation failed",
    "detail": "Invalid email format in user registration",
    "timestamp": "2024-01-15T10:30:00Z",
    "trace_id": "abc123def456"
  },
  "context": {
    "validation_errors": [
      {
        "field": "body.email",
        "error": "Invalid email format",
        "value": "invalid-email"
      }
    ],
    "security_threats": ["xss"],
    "validation_time_ms": 15.5
  }
}
```

## Security Features

### Threat Detection

```python
from components import SecurityFilters, SecurityThreatType

filters = SecurityFilters(security_level="high")

# Scan for threats
threats = filters.scan_for_threats(user_input)

if SecurityThreatType.XSS in threats:
    # Handle XSS threat
    pass
```

### Input Sanitization

```python
# Automatic sanitization
sanitized = filters.sanitize_string(
    value="<script>alert('xss')</script>Hello",
    strip_html=True
)
# Result: "&lt;script&gt;alert('xss')&lt;/script&gt;Hello"
```

## Performance Monitoring

### Performance Statistics

```python
# Get validation performance metrics
stats = validator.get_performance_stats()

{
    "total_validations": 1000,
    "average_validation_time_ms": 12.5,
    "total_validation_time_ms": 12500.0,
    "cache_stats": {
        "cache_size": 45,
        "schemas_loaded": 12,
        "cache_ttl": 300
    }
}
```

### Performance Targets

Based on API Gateway documentation requirements:

- **Validation Time**: < 1ms per stage
- **Gateway Processing Overhead**: < 5ms total
- **Memory Usage**: < 100MB per instance
- **Cache Hit Rate**: > 90% for schema lookups

## Integration Examples

### As FastAPI Dependency

```python
from fastapi import Depends
from components import ValidateStrict, ValidationResult

@app.post("/api/v1/posts")
async def create_post(
    validation_result: ValidationResult = ValidateStrict
):
    # Validation automatically performed
    return {"status": "success"}
```

### As Middleware

```python
@app.middleware("http")
async def validation_middleware(request: Request, call_next):
    # Apply validation to all requests
    validator = RequestValidator()
    result = await validator.validate_request(request)

    if not result.is_valid:
        return JSONResponse(
            status_code=400,
            content={"error": "Validation failed", "details": result.errors}
        )

    # Store result for route handlers
    request.state.validation_result = result
    return await call_next(request)
```

### Manual Validation

```python
async def custom_validation_logic(request: Request):
    config = ValidationConfig(security_level="high")
    validator = RequestValidator(config)

    result = await validator.validate_request(request)

    if not result.is_valid:
        # Handle validation errors
        raise HTTPException(
            status_code=400,
            detail="Validation failed",
            headers={"X-Validation-Errors": str(len(result.errors))}
        )

    return result
```

## Testing

### Unit Tests

```python
import pytest
from components import RequestValidator, ValidationConfig

@pytest.mark.asyncio
async def test_xss_protection():
    validator = RequestValidator(ValidationConfig(enable_xss_protection=True))

    # Mock request with XSS payload
    request = MockRequest(
        json={"comment": "<script>alert('xss')</script>"}
    )

    result = await validator.validate_request(request)

    assert not result.is_valid
    assert any("xss" in str(threat) for threat in result.threats_detected)
```

### Integration Tests

```python
from fastapi.testclient import TestClient

def test_validation_dependency():
    client = TestClient(app)

    # Test with invalid payload
    response = client.post(
        "/api/v1/users",
        json={"email": "invalid-email"}
    )

    assert response.status_code == 400
    assert "validation_errors" in response.json()
```

## Best Practices

### 1. Choose Appropriate Validation Level

- Use **STRICT** validation for authentication, user registration, financial operations
- Use **NORMAL** validation for standard CRUD operations
- Use **LENIENT** validation for public endpoints, health checks

### 2. Configure Security Based on Sensitivity

- Enable all security protections for user-generated content
- Use file type validation for upload endpoints
- Implement rate limiting for validation-heavy endpoints

### 3. Monitor Performance

- Track validation metrics using the built-in performance monitoring
- Adjust cache TTL based on schema update frequency
- Use async validation for large payloads

### 4. Handle Errors Gracefully

- Provide clear, actionable error messages
- Log security threats for monitoring and analysis
- Use appropriate HTTP status codes (400 for validation, 429 for rate limiting)

### 5. Schema Management

- Keep validation schemas in version control
- Use endpoint-specific schemas for fine-grained control
- Cache schemas appropriately to balance performance and freshness

## Dependencies

The component requires the following Python packages:

```toml
[tool.poetry.dependencies]
python = "^3.11"
fastapi = "^0.104.0"
pydantic = "^2.4.0"
email-validator = "^2.1.0"
```

## Migration Guide

### From Basic FastAPI Validation

```python
# Before: Basic Pydantic validation
@app.post("/users")
async def create_user(user: UserCreate):
    return user

# After: Comprehensive validation
@app.post("/users")
async def create_user(
    user: UserCreate,
    validation_result: ValidationResult = ValidateStrict
):
    # Additional security and validation automatically applied
    return user
```

### From Manual Security Checks

```python
# Before: Manual security validation
@app.post("/posts")
async def create_post(request: Request):
    body = await request.body()
    if "<script>" in body.decode():
        raise HTTPException(400, "Invalid content")
    return {"status": "ok"}

# After: Automated security validation
@app.post("/posts")
async def create_post(
    validation_result: ValidationResult = ValidateStrict
):
    # All security checks automatically performed
    return {"status": "ok"}
```

## Contributing

When contributing to the Parameter Validation component:

1. Follow the existing code style and documentation format
2. Add comprehensive type hints and docstrings
3. Include unit tests for new functionality
4. Update this README for any new features
5. Ensure performance targets are maintained

## License

This component is part of the Facebook Clone API Gateway and follows the project's licensing terms.
