"""Global error handlers for the Used Cars Price Prediction API.

This module provides centralized error handling middleware and exception handlers
to ensure consistent error responses across the entire application.
"""

import logging
import traceback
from typing import Any, Dict, Optional, Union
from datetime import datetime

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from pydantic import ValidationError as PydanticValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from .exceptions import BaseAPIException, ValidationError
from .config import get_settings

# Configure logger
logger = logging.getLogger(__name__)
settings = get_settings()


class ErrorResponse:
    """Standardized error response format."""
    
    def __init__(
        self,
        error_code: str,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        timestamp: Optional[str] = None,
        request_id: Optional[str] = None,
        path: Optional[str] = None
    ):
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        self.timestamp = timestamp or datetime.utcnow().isoformat()
        self.request_id = request_id
        self.path = path
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON response."""
        response = {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "timestamp": self.timestamp
            }
        }
        
        if self.details:
            response["error"]["details"] = self.details
        
        if self.request_id:
            response["error"]["request_id"] = self.request_id
        
        if self.path:
            response["error"]["path"] = self.path
        
        # Add debug info in development
        if settings.DEBUG:
            response["error"]["debug"] = True
        
        return response


def get_request_id(request: Request) -> Optional[str]:
    """Extract request ID from headers or generate one."""
    # Try to get from headers first
    request_id = request.headers.get("X-Request-ID")
    if not request_id:
        request_id = request.headers.get("X-Correlation-ID")
    
    # Generate one if not provided
    if not request_id:
        import uuid
        request_id = str(uuid.uuid4())[:8]
    
    return request_id


def log_error(
    error: Exception,
    request: Request,
    request_id: Optional[str] = None,
    extra_context: Optional[Dict[str, Any]] = None
):
    """Log error with context information."""
    context = {
        "request_id": request_id,
        "method": request.method,
        "url": str(request.url),
        "user_agent": request.headers.get("User-Agent"),
        "client_ip": request.client.host if request.client else None,
    }
    
    if extra_context:
        context.update(extra_context)
    
    # Log different levels based on error type
    if isinstance(error, (ValidationError, RequestValidationError)):
        logger.warning(
            f"Validation error: {str(error)}",
            extra={"context": context}
        )
    elif isinstance(error, BaseAPIException):
        if error.status_code >= 500:
            logger.error(
                f"API error: {str(error)}",
                extra={"context": context},
                exc_info=True
            )
        else:
            logger.info(
                f"API error: {str(error)}",
                extra={"context": context}
            )
    else:
        logger.error(
            f"Unexpected error: {str(error)}",
            extra={"context": context},
            exc_info=True
        )


async def custom_http_exception_handler(
    request: Request,
    exc: HTTPException
) -> JSONResponse:
    """Handle HTTP exceptions."""
    request_id = get_request_id(request)
    
    # Log the error
    log_error(exc, request, request_id)
    
    # Create standardized response
    if isinstance(exc, BaseAPIException):
        error_response = ErrorResponse(
            error_code=exc.error_code,
            message=exc.detail,
            details=exc.context,
            request_id=request_id,
            path=request.url.path
        )
    else:
        error_response = ErrorResponse(
            error_code="HTTP_ERROR",
            message=exc.detail,
            request_id=request_id,
            path=request.url.path
        )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.to_dict()
    )


async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """Handle request validation errors."""
    request_id = get_request_id(request)
    
    # Log the error
    log_error(exc, request, request_id)
    
    # Format validation errors
    errors = []
    for error in exc.errors():
        field = '.'.join(str(loc) for loc in error['loc'][1:])  # Skip 'body'
        message = error['msg']
        error_type = error['type']
        
        errors.append({
            "field": field,
            "message": message,
            "type": error_type,
            "input": error.get('input')
        })
    
    error_response = ErrorResponse(
        error_code="VALIDATION_ERROR",
        message="Request validation failed",
        details={
            "validation_errors": errors,
            "error_count": len(errors)
        },
        request_id=request_id,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.to_dict()
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """Handle unexpected exceptions."""
    request_id = get_request_id(request)
    
    # Log the error with full traceback
    log_error(exc, request, request_id, {
        "exception_type": type(exc).__name__,
        "traceback": traceback.format_exc() if settings.DEBUG else None
    })
    
    # Create error response
    if settings.DEBUG:
        # Include more details in debug mode
        error_response = ErrorResponse(
            error_code="INTERNAL_ERROR",
            message=f"Internal server error: {str(exc)}",
            details={
                "exception_type": type(exc).__name__,
                "traceback": traceback.format_exc().split('\n')
            },
            request_id=request_id,
            path=request.url.path
        )
    else:
        # Generic message in production
        error_response = ErrorResponse(
            error_code="INTERNAL_ERROR",
            message="An unexpected error occurred. Please try again later.",
            details={"exception_type": type(exc).__name__},
            request_id=request_id,
            path=request.url.path
        )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.to_dict()
    )


async def not_found_handler(
    request: Request,
    exc: StarletteHTTPException
) -> JSONResponse:
    """Handle 404 Not Found errors."""
    request_id = get_request_id(request)
    
    error_response = ErrorResponse(
        error_code="NOT_FOUND",
        message=f"Endpoint not found: {request.method} {request.url.path}",
        details={
            "method": request.method,
            "available_methods": ["GET", "POST"]  # Could be dynamic
        },
        request_id=request_id,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=error_response.to_dict()
    )


async def method_not_allowed_handler(
    request: Request,
    exc: StarletteHTTPException
) -> JSONResponse:
    """Handle 405 Method Not Allowed errors."""
    request_id = get_request_id(request)
    
    error_response = ErrorResponse(
        error_code="METHOD_NOT_ALLOWED",
        message=f"Method {request.method} not allowed for {request.url.path}",
        details={
            "method": request.method,
            "allowed_methods": exc.headers.get("Allow", "").split(", ") if exc.headers else []
        },
        request_id=request_id,
        path=request.url.path
    )
    
    return JSONResponse(
        status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
        content=error_response.to_dict(),
        headers=exc.headers
    )


def setup_error_handlers(app: FastAPI) -> None:
    """Set up all error handlers for the FastAPI application.
    
    Args:
        app: FastAPI application instance
    """
    # Custom API exceptions
    app.add_exception_handler(BaseAPIException, custom_http_exception_handler)
    
    # Standard HTTP exceptions
    app.add_exception_handler(HTTPException, custom_http_exception_handler)
    
    # Validation errors
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(PydanticValidationError, validation_exception_handler)
    
    # Starlette HTTP exceptions
    app.add_exception_handler(404, not_found_handler)
    app.add_exception_handler(405, method_not_allowed_handler)
    
    # Catch-all for unexpected exceptions
    app.add_exception_handler(Exception, general_exception_handler)
    
    logger.info("Error handlers configured successfully")


# Middleware for adding request ID to all responses
class RequestIDMiddleware:
    """Middleware to add request ID to all responses."""
    
    def __init__(self, app):
        self.app = app
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            # Extract or generate request ID
            headers = dict(scope.get("headers", []))
            request_id = None
            
            for name, value in headers.items():
                if name == b"x-request-id" or name == b"x-correlation-id":
                    request_id = value.decode()
                    break
            
            if not request_id:
                import uuid
                request_id = str(uuid.uuid4())[:8]
            
            # Store request ID in scope for access in handlers
            scope["request_id"] = request_id
            
            # Wrap send to add request ID header to response
            async def send_wrapper(message):
                if message["type"] == "http.response.start":
                    headers = list(message.get("headers", []))
                    headers.append((b"x-request-id", request_id.encode()))
                    message["headers"] = headers
                await send(message)
            
            await self.app(scope, receive, send_wrapper)
        else:
            await self.app(scope, receive, send)


# Health check for error handling system
def get_error_handler_health() -> Dict[str, Any]:
    """Get health status of error handling system.
    
    Returns:
        Health status dictionary
    """
    return {
        "status": "healthy",
        "handlers_configured": True,
        "logging_enabled": logger.isEnabledFor(logging.INFO),
        "debug_mode": settings.DEBUG,
        "timestamp": datetime.utcnow().isoformat()
    }


# Utility function to create custom error responses
def create_error_response(
    error_code: str,
    message: str,
    status_code: int = status.HTTP_400_BAD_REQUEST,
    details: Optional[Dict[str, Any]] = None,
    request_id: Optional[str] = None
) -> JSONResponse:
    """Create a standardized error response.
    
    Args:
        error_code: Error code identifier
        message: Human-readable error message
        status_code: HTTP status code
        details: Additional error details
        request_id: Request ID for tracking
        
    Returns:
        JSONResponse with standardized error format
    """
    error_response = ErrorResponse(
        error_code=error_code,
        message=message,
        details=details,
        request_id=request_id
    )
    
    return JSONResponse(
        status_code=status_code,
        content=error_response.to_dict()
    )