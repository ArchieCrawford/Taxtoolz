"""
Service-layer exports.
"""
from __future__ import annotations

from .tax_service import TaxDeductionService
from .pdf_parser import W2PDFParser

__all__ = ["TaxDeductionService", "W2PDFParser"]
