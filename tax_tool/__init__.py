"""
Flask application factory for the consolidated tax tool API.
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Dict, Optional

from flask import Flask, jsonify
from flask_cors import CORS

from .api.phase_b import register_phase_b_routes
from .api.routes import bp as api_blueprint
from .config import DEFAULT_FLASK_CONFIG
from .errors import register_error_handlers
from .services.tax_service import TaxDeductionService


def create_app(
    config: Optional[Dict[str, object]] = None,
    service: Optional[TaxDeductionService] = None,
) -> Flask:
    """Application factory used for production and testing."""
    app = Flask(__name__)
    app.config.from_mapping(DEFAULT_FLASK_CONFIG)
    if config:
        app.config.from_mapping(config)

    CORS(app)
    app.logger.setLevel(logging.INFO)

    app.config["TAX_SERVICE"] = service or TaxDeductionService()

    register_error_handlers(app)
    app.register_blueprint(api_blueprint)
    register_phase_b_routes(app)

    @app.route("/", methods=["GET"])
    def health_check():
        return jsonify(
            {
                "status": "healthy",
                "service": "Tax Deductions API",
                "version": "1.0.0",
                "timestamp": datetime.utcnow().isoformat(),
            }
        )

    @app.route("/favicon.ico", methods=["GET"])
    def favicon():
        return ("", 204)

    return app


__all__ = ["create_app", "TaxDeductionService"]
