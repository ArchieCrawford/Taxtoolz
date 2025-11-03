"""
Error types and Flask error-handler registration.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from flask import current_app, jsonify


@dataclass
class TaxToolError(Exception):
    """Base error type for API responses."""

    message: str
    status_code: int = 400
    error_code: str = "tax_tool_error"
    details: Dict[str, Any] | None = None

    def to_dict(self) -> Dict[str, Any]:
        payload = {"error": self.error_code, "message": self.message}
        if self.details:
            payload["details"] = self.details
        return payload


class ValidationError(TaxToolError):
    """Input validation error."""

    status_code = 400
    error_code = "validation_error"


class NotFoundError(TaxToolError):
    """Requested resource was not found."""

    status_code = 404
    error_code = "not_found"


class DataLoadError(TaxToolError):
    """Server-side issue when loading static data."""

    status_code = 500
    error_code = "data_load_error"


class ServiceError(TaxToolError):
    """Generic server-side failure."""

    status_code = 500
    error_code = "service_error"


def _build_response(error: TaxToolError):
    response = jsonify(error.to_dict())
    response.status_code = error.status_code
    return response


def register_error_handlers(app):
    """Attach JSON error handlers to the Flask application."""

    @app.errorhandler(TaxToolError)
    def handle_tax_tool_error(exc: TaxToolError):
        if current_app:
            current_app.logger.warning("Handled error: %s", exc)
        return _build_response(exc)

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc: Exception):
        if current_app:
            current_app.logger.exception("Unhandled error: %s", exc)
        generic_error = ServiceError(message="Internal server error")
        return _build_response(generic_error)
