"""Custom exceptions for the application."""
from typing import Any, Optional


class AppException(Exception):
    """Base exception class for application."""

    def __init__(self, message: str, status_code: int = 500, details: Optional[Any] = None):
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class NotFoundException(AppException):
    """Exception raised when a resource is not found."""

    def __init__(self, message: str = "Resource not found", details: Optional[Any] = None):
        super().__init__(message=message, status_code=404, details=details)


class ValidationException(AppException):
    """Exception raised for validation errors."""

    def __init__(self, message: str = "Validation error", details: Optional[Any] = None):
        super().__init__(message=message, status_code=422, details=details)


class UnauthorizedException(AppException):
    """Exception raised for authentication errors."""

    def __init__(self, message: str = "Unauthorized", details: Optional[Any] = None):
        super().__init__(message=message, status_code=401, details=details)


class ForbiddenException(AppException):
    """Exception raised for authorization errors."""

    def __init__(self, message: str = "Forbidden", details: Optional[Any] = None):
        super().__init__(message=message, status_code=403, details=details)


class ConflictException(AppException):
    """Exception raised for resource conflicts."""

    def __init__(self, message: str = "Resource conflict", details: Optional[Any] = None):
        super().__init__(message=message, status_code=409, details=details)
