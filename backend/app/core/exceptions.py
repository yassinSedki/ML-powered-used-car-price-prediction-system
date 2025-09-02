"""Custom exceptions for the Used Cars Price Prediction API.

This module defines custom exception classes that provide more specific
error handling and better error messages for different types of failures.
"""

from typing import Any, Dict, Optional, Union
from fastapi import HTTPException, status


class BaseAPIException(HTTPException):
    """Base exception class for API-specific errors."""
    
    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        super().__init__(status_code=status_code, detail=detail)
        self.error_code = error_code or self.__class__.__name__
        self.context = context or {}


class ValidationError(BaseAPIException):
    """Raised when input validation fails."""
    
    def __init__(
        self,
        detail: str = "Input validation failed",
        field: Optional[str] = None,
        value: Optional[Any] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        error_context = context or {}
        if field:
            error_context["field"] = field
        if value is not None:
            error_context["value"] = str(value)
        
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            error_code="VALIDATION_ERROR",
            context=error_context
        )


class ModelNotFoundError(BaseAPIException):
    """Raised when a requested model is not found."""
    
    def __init__(
        self,
        model_id: Optional[str] = None,
        detail: Optional[str] = None
    ):
        if detail is None:
            detail = f"Model not found: {model_id}" if model_id else "Model not found"
        
        context = {"model_id": model_id} if model_id else {}
        
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            error_code="MODEL_NOT_FOUND",
            context=context
        )


class ModelLoadError(BaseAPIException):
    """Raised when model loading fails."""
    
    def __init__(
        self,
        detail: str = "Failed to load model",
        model_path: Optional[str] = None,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if model_path:
            context["model_path"] = model_path
        if original_error:
            context["original_error"] = str(original_error)
        
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code="MODEL_LOAD_ERROR",
            context=context
        )


class PredictionError(BaseAPIException):
    """Raised when prediction fails."""
    
    def __init__(
        self,
        detail: str = "Prediction failed",
        input_data: Optional[Dict[str, Any]] = None,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if input_data:
            context["input_data"] = input_data
        if original_error:
            context["original_error"] = str(original_error)
        
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code="PREDICTION_ERROR",
            context=context
        )


class DataProcessingError(BaseAPIException):
    """Raised when data processing fails."""
    
    def __init__(
        self,
        detail: str = "Data processing failed",
        stage: Optional[str] = None,
        original_error: Optional[Exception] = None
    ):
        context = {}
        if stage:
            context["processing_stage"] = stage
        if original_error:
            context["original_error"] = str(original_error)
        
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code="DATA_PROCESSING_ERROR",
            context=context
        )


class AuthenticationError(BaseAPIException):
    """Raised when authentication fails."""
    
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="AUTHENTICATION_ERROR"
        )


class UnauthorizedError(BaseAPIException):
    """Raised when user is not authorized to access a resource."""
    
    def __init__(self, detail: str = "Unauthorized access"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            error_code="UNAUTHORIZED_ERROR"
        )


class AuthorizationError(BaseAPIException):
    """Raised when authorization fails."""
    
    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            error_code="AUTHORIZATION_ERROR"
        )


class RateLimitError(BaseAPIException):
    """Raised when rate limit is exceeded."""
    
    def __init__(
        self,
        detail: str = "Rate limit exceeded",
        retry_after: Optional[int] = None
    ):
        context = {}
        if retry_after:
            context["retry_after"] = retry_after
        
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=detail,
            error_code="RATE_LIMIT_ERROR",
            context=context
        )


class ServiceUnavailableError(BaseAPIException):
    """Raised when a service is temporarily unavailable."""
    
    def __init__(
        self,
        detail: str = "Service temporarily unavailable",
        service_name: Optional[str] = None
    ):
        context = {}
        if service_name:
            context["service_name"] = service_name
        
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
            error_code="SERVICE_UNAVAILABLE",
            context=context
        )


class ConfigurationError(BaseAPIException):
    """Raised when configuration is invalid or missing."""
    
    def __init__(
        self,
        detail: str = "Configuration error",
        config_key: Optional[str] = None
    ):
        context = {}
        if config_key:
            context["config_key"] = config_key
        
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail,
            error_code="CONFIGURATION_ERROR",
            context=context
        )


class ResourceNotFoundError(BaseAPIException):
    """Raised when a requested resource is not found."""
    
    def __init__(
        self,
        resource_type: str,
        resource_id: Optional[str] = None,
        detail: Optional[str] = None
    ):
        if detail is None:
            detail = f"{resource_type} not found"
            if resource_id:
                detail += f": {resource_id}"
        
        context = {
            "resource_type": resource_type
        }
        if resource_id:
            context["resource_id"] = resource_id
        
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            error_code="RESOURCE_NOT_FOUND",
            context=context
        )


class BusinessLogicError(BaseAPIException):
    """Raised when business logic validation fails."""
    
    def __init__(
        self,
        detail: str,
        rule: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ):
        error_context = context or {}
        if rule:
            error_context["business_rule"] = rule
        
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail,
            error_code="BUSINESS_LOGIC_ERROR",
            context=error_context
        )


class ExternalServiceError(BaseAPIException):
    """Raised when an external service call fails."""
    
    def __init__(
        self,
        service_name: str,
        detail: str = "External service error",
        status_code: int = status.HTTP_502_BAD_GATEWAY,
        original_error: Optional[Exception] = None
    ):
        context = {
            "service_name": service_name
        }
        if original_error:
            context["original_error"] = str(original_error)
        
        super().__init__(
            status_code=status_code,
            detail=f"{service_name}: {detail}",
            error_code="EXTERNAL_SERVICE_ERROR",
            context=context
        )


class TimeoutError(BaseAPIException):
    """Raised when an operation times out."""
    
    def __init__(
        self,
        operation: str,
        timeout_seconds: Optional[float] = None,
        detail: Optional[str] = None
    ):
        if detail is None:
            detail = f"Operation timed out: {operation}"
            if timeout_seconds:
                detail += f" (timeout: {timeout_seconds}s)"
        
        context = {
            "operation": operation
        }
        if timeout_seconds:
            context["timeout_seconds"] = timeout_seconds
        
        super().__init__(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail=detail,
            error_code="TIMEOUT_ERROR",
            context=context
        )


# Utility functions for error handling

def handle_validation_error(
    field: str,
    value: Any,
    expected: str,
    actual: Optional[str] = None
) -> ValidationError:
    """Create a standardized validation error."""
    detail = f"Invalid value for field '{field}': expected {expected}"
    if actual:
        detail += f", got {actual}"
    
    return ValidationError(
        detail=detail,
        field=field,
        value=value
    )


def handle_missing_field_error(field: str) -> ValidationError:
    """Create a standardized missing field error."""
    return ValidationError(
        detail=f"Required field '{field}' is missing",
        field=field
    )


def handle_range_error(
    field: str,
    value: Union[int, float],
    min_value: Optional[Union[int, float]] = None,
    max_value: Optional[Union[int, float]] = None
) -> ValidationError:
    """Create a standardized range validation error."""
    constraints = []
    if min_value is not None:
        constraints.append(f"minimum {min_value}")
    if max_value is not None:
        constraints.append(f"maximum {max_value}")
    
    constraint_text = " and ".join(constraints)
    detail = f"Value for field '{field}' must be within {constraint_text}, got {value}"
    
    return ValidationError(
        detail=detail,
        field=field,
        value=value,
        context={
            "min_value": min_value,
            "max_value": max_value
        }
    )


def handle_enum_error(
    field: str,
    value: Any,
    valid_values: list
) -> ValidationError:
    """Create a standardized enum validation error."""
    valid_values_str = ", ".join(map(str, valid_values))
    detail = f"Invalid value for field '{field}': must be one of [{valid_values_str}], got '{value}'"
    
    return ValidationError(
        detail=detail,
        field=field,
        value=value,
        context={
            "valid_values": valid_values
        }
    )