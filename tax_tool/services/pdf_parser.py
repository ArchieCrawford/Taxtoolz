"""
Utility helpers for extracting structured data from PDF-based tax forms.
"""
from __future__ import annotations

import io
import re
from typing import Any, Dict, Tuple

try:
    import pdfplumber  # type: ignore
except ModuleNotFoundError as exc:  # pragma: no cover - handled at runtime
    pdfplumber = None  # Allows graceful error messaging later

from ..errors import ServiceError


class W2PDFParser:
    """Extract common Form W-2 box values from a PDF document."""

    _BOX_PATTERNS: Dict[str, Tuple[re.Pattern[str], str]] = {
        "employee_ssn": (
            re.compile(r"Employee['’`s\s]*social security number[:\s]*([\w-]+)", re.IGNORECASE),
            "employee_ssn",
        ),
        "employer_identification_number": (
            re.compile(r"Employer identification number\s*\(EIN\)[:\s]*([\w-]+)", re.IGNORECASE),
            "employer_identification_number",
        ),
        "employer_name": (
            re.compile(r"Employer(?:'s)? name.*?\n([^\n]+)", re.IGNORECASE),
            "employer_name",
        ),
        "wages": (
            re.compile(r"Wages, tips, other compensation[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "wages",
        ),
        "federal_income_tax_withheld": (
            re.compile(r"Federal income tax withheld[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "federal_income_tax_withheld",
        ),
        "social_security_wages": (
            re.compile(r"Social security wages[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "social_security_wages",
        ),
        "medicare_wages": (
            re.compile(r"Medicare wages and tips[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "medicare_wages",
        ),
        "social_security_tax_withheld": (
            re.compile(r"Social security tax withheld[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "social_security_tax_withheld",
        ),
        "medicare_tax_withheld": (
            re.compile(r"Medicare tax withheld[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "medicare_tax_withheld",
        ),
        "state_wages": (
            re.compile(r"State wages, tips, etc[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "state_wages",
        ),
        "state_income_tax": (
            re.compile(r"State income tax[:\s]*\$?([\d,]+\.\d{2})", re.IGNORECASE),
            "state_income_tax",
        ),
    }

    def _ensure_pdfplumber(self) -> None:
        if pdfplumber is None:  # pragma: no cover - runtime guard
            raise ServiceError(
                message=(
                    "PDF parsing requires the optional dependency 'pdfplumber'. "
                    "Install it via `pip install pdfplumber`."
                )
            )

    @staticmethod
    def _parse_amount(value: str) -> float:
        try:
            cleaned = value.replace(",", "")
            return float(cleaned)
        except (ValueError, AttributeError):
            return 0.0

    def parse_text(self, text: str) -> Dict[str, Any]:
        """Parse already-extracted text and return a structured payload."""
        normalized = text or ""
        payload: Dict[str, Any] = {"raw_text_length": len(normalized)}

        for _, (pattern, key) in self._BOX_PATTERNS.items():
            match = pattern.search(normalized)
            if not match:
                continue

            raw_value = match.group(1).strip()
            if key in {"employer_name", "employee_ssn", "employer_identification_number"}:
                payload[key] = raw_value
            else:
                payload[key] = self._parse_amount(raw_value)

        return payload

    def parse(self, file_like) -> Dict[str, Any]:
        """
        Read a PDF-like object and extract W-2 values.

        Parameters
        ----------
        file_like:
            Any file-like object containing W-2 PDF bytes.
        """
        self._ensure_pdfplumber()

        page_count = 0
        try:
            buffer = io.BytesIO(file_like.read()) if hasattr(file_like, "read") else io.BytesIO(file_like)
            buffer.seek(0)
            with pdfplumber.open(buffer) as pdf:  # type: ignore[arg-type]
                extracted_text = "\n".join(page.extract_text() or "" for page in pdf.pages)
                page_count = len(pdf.pages)
        except Exception as exc:  # pragma: no cover - pdfplumber raises various errors
            raise ServiceError(message="Unable to extract text from provided PDF", details={"error": str(exc)})

        if not extracted_text.strip():
            raise ServiceError(message="PDF did not contain any extractable text")

        parsed_payload = self.parse_text(extracted_text)
        parsed_payload["pages"] = page_count
        return parsed_payload


__all__ = ["W2PDFParser"]
