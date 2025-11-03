"""
Primary REST API routes for the tax tool.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from flask import Blueprint, current_app, jsonify, request

from ..errors import ServiceError, ValidationError
from ..services import TaxDeductionService, W2PDFParser

bp = Blueprint("tax_api", __name__, url_prefix="/api")


def _get_service() -> TaxDeductionService:
    service: Optional[TaxDeductionService] = current_app.config.get("TAX_SERVICE")
    if service is None:
        service = TaxDeductionService()
        current_app.config["TAX_SERVICE"] = service
    return service


@bp.route("/deductions", methods=["GET"])
def list_deductions():
    tax_year = request.args.get("year", default=2025, type=int)
    category = request.args.get("category")

    service = _get_service()
    deductions = service.get_deductions(tax_year, category)

    return jsonify(
        {
            "deductions": deductions,
            "total_count": len(deductions),
            "tax_year": tax_year,
            "category_filter": category,
        }
    )


@bp.route("/deductions/<string:deduction_id>", methods=["GET"])
def deduction_detail(deduction_id: str):
    tax_year = request.args.get("year", default=2025, type=int)
    service = _get_service()
    deduction = service.get_deduction_detail(deduction_id, tax_year)
    return jsonify(deduction)


@bp.route("/evaluate", methods=["POST"])
def evaluate_taxpayer():
    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError(message="Request body must be valid JSON")

    tax_year = int(payload.get("tax_year", 2025))
    service = _get_service()
    results = service.evaluate_taxpayer(payload, tax_year)
    return jsonify(results)


@bp.route("/calculate/standard-deduction", methods=["POST"])
def calculate_standard_deduction():
    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError(message="Request body must be valid JSON")

    service = _get_service()
    tax_year = int(payload.get("tax_year", 2025))
    if "filing_status" not in payload:
        raise ValidationError(message="Filing status is required", details={"field": "filing_status"})

    amount = service.calculate_standard_deduction(payload, tax_year)
    return jsonify(
        {
            "standard_deduction": amount,
            "tax_year": tax_year,
            "filing_status": payload["filing_status"],
        }
    )


@bp.route("/categories", methods=["GET"])
def categories():
    service = _get_service()
    categories_payload = service.get_categories()
    return jsonify({"categories": categories_payload})


@bp.route("/tax-data/<int:tax_year>", methods=["GET"])
def tax_data(tax_year: int):
    jurisdiction = request.args.get("jurisdiction", default="federal")
    service = _get_service()
    tax_payload = service.get_tax_data(tax_year, jurisdiction)
    return jsonify(
        {
            "tax_year": tax_year,
            "jurisdiction": jurisdiction,
            "data": tax_payload,
        }
    )


@bp.route("/meta", methods=["GET"])
def api_meta():
    """Expose basic metadata about the API itself."""
    return jsonify(
        {
            "service": "Tax Deductions API",
            "version": "1.0.0",
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@bp.route("/w2/parse", methods=["POST"])
def parse_w2_pdf():
    """Extract common W-2 values from an uploaded PDF."""
    if "file" not in request.files:
        raise ValidationError(message="Upload must include a W-2 PDF", details={"field": "file"})

    file_storage = request.files["file"]

    if not file_storage or not file_storage.filename:
        raise ValidationError(message="Uploaded file is empty", details={"field": "file"})

    parser = W2PDFParser()
    try:
        parsed = parser.parse(file_storage.stream)
    except ServiceError as exc:
        raise exc
    except Exception as exc:  # pragma: no cover - defensive
        raise ServiceError(message="Failed to process W-2 PDF", details={"error": str(exc)})

    return jsonify({"parsed": parsed})
