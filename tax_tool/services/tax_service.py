"""
Service layer for loading tax rule data and executing core calculations.
"""
from __future__ import annotations

import json
import logging
import uuid
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from ..config import CONSOLIDATED_DATA_FILE, DEDUCTION_RULES_FILE
from ..errors import (
    DataLoadError,
    NotFoundError,
    ServiceError,
    TaxToolError,
    ValidationError,
)

logger = logging.getLogger(__name__)


class TaxDeductionService:
    """Provide tax deduction calculations backed by JSON rule files."""

    def __init__(
        self,
        consolidated_path: Path | str = CONSOLIDATED_DATA_FILE,
        deduction_rules_path: Path | str = DEDUCTION_RULES_FILE,
    ):
        self.consolidated_path = Path(consolidated_path)
        self.deduction_rules_path = Path(deduction_rules_path)
        self._consolidated_data: Dict[str, Any] = {}
        self._deduction_rules: Dict[str, Any] = {}
        self.reload()

    # ------------------------------------------------------------------ #
    # Data loading helpers
    # ------------------------------------------------------------------ #
    def reload(self) -> None:
        """Reload JSON data from disk."""
        self._consolidated_data = self._load_json(self.consolidated_path)
        self._deduction_rules = self._load_json(self.deduction_rules_path)

    @staticmethod
    def _load_json(path: Path) -> Dict[str, Any]:
        if not path.exists():
            logger.warning("Data file missing: %s", path)
            return {}

        try:
            with path.open("r", encoding="utf-8") as handle:
                return json.load(handle)
        except json.JSONDecodeError as exc:
            raise DataLoadError(
                message=f"Failed to parse {path.name}",
                details={"error": str(exc)},
            )

    # ------------------------------------------------------------------ #
    # Validation utilities
    # ------------------------------------------------------------------ #
    @staticmethod
    def _require_fields(payload: Dict[str, Any], fields: Iterable[str]) -> None:
        missing = [field for field in fields if field not in payload]
        if missing:
            raise ValidationError(
                message="Missing required fields",
                details={"fields": missing},
            )

    def _get_deductions_section(self) -> Dict[str, Any]:
        deductions = self._deduction_rules.get("deductions")
        if not isinstance(deductions, dict):
            raise DataLoadError(message="Deduction rules are unavailable")
        return deductions

    # ------------------------------------------------------------------ #
    # Public API
    # ------------------------------------------------------------------ #
    def calculate_standard_deduction(
        self, taxpayer_data: Dict[str, Any], tax_year: int
    ) -> float:
        tax_data = self.get_tax_data(tax_year, jurisdiction="federal")
        filing_status = taxpayer_data.get("filing_status", "single")

        standard_section = tax_data.get("standard_deduction", {})
        base_deduction = float(standard_section.get(filing_status, 0))

        addl_section = (
            tax_data.get("additional_standard_deduction", {})
            .get("age_65_or_blind", {})
        )

        age_65_or_older = float(
            taxpayer_data.get("taxpayer_age_65_or_older", 0)
            + taxpayer_data.get("spouse_age_65_or_older", 0)
        )
        blind = float(
            taxpayer_data.get("taxpayer_blind", 0)
            + taxpayer_data.get("spouse_blind", 0)
        )

        if filing_status in {
            "married_filing_jointly",
            "married_filing_separately",
            "qualifying_surviving_spouse",
        }:
            additional_amount = float(addl_section.get("married_per_person", 0))
        else:
            additional_amount = float(addl_section.get("unmarried", 0))

        total_additional = (age_65_or_older + blind) * additional_amount
        return round(base_deduction + total_additional, 2)

    def get_deductions(
        self, tax_year: int, category: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        deductions = []
        for deduction_id, rule_data in self._get_deductions_section().items():
            if rule_data.get("tax_year") != tax_year:
                continue
            if category and rule_data.get("category") != category:
                continue

            deductions.append(
                {
                    "id": deduction_id,
                    "name": rule_data.get("name"),
                    "category": rule_data.get("category"),
                    "description": rule_data.get("description"),
                    "citation": rule_data.get("citation"),
                    "limitations": rule_data.get("limitations", []),
                    "examples": rule_data.get("examples", []),
                }
            )

        return deductions

    def get_deduction_detail(self, deduction_id: str, tax_year: int) -> Dict[str, Any]:
        rule_data = self._get_deductions_section().get(deduction_id)
        if not rule_data or rule_data.get("tax_year") != tax_year:
            raise NotFoundError(message="Deduction not found")

        result = dict(rule_data)
        result["id"] = deduction_id
        return result

    def evaluate_taxpayer(
        self, taxpayer_data: Dict[str, Any], tax_year: int
    ) -> Dict[str, Any]:
        self._require_fields(taxpayer_data, ["filing_status", "agi"])

        try:
            standard_deduction = self.calculate_standard_deduction(
                taxpayer_data, tax_year
            )
        except NotFoundError:
            raise
        except TaxToolError as exc:
            # Re-raise to allow the error handler to format it
            raise exc
        except Exception as exc:
            raise ServiceError(message="Unable to calculate standard deduction") from exc

        results: Dict[str, Any] = {
            "taxpayer_id": taxpayer_data.get("taxpayer_id", str(uuid.uuid4())),
            "tax_year": tax_year,
            "filing_status": taxpayer_data.get("filing_status"),
            "agi": float(taxpayer_data.get("agi", 0)),
            "eligible_deductions": [],
            "ineligible_deductions": [],
            "standard_deduction": standard_deduction,
            "total_itemized": 0.0,
            "recommendation": "standard",
        }

        enhanced_data = dict(taxpayer_data)
        enhanced_data.update({"tax_year": tax_year, "itemizing": True})

        total_itemized = 0.0
        for deduction_id, rule_data in self._get_deductions_section().items():
            if rule_data.get("tax_year") != tax_year:
                continue

            eligibility_rule = rule_data.get("eligibility_logic", True)
            try:
                is_eligible = self._evaluate_rule(eligibility_rule, enhanced_data)
            except Exception as exc:  # pragma: no cover - fallback safety
                logger.exception("Rule evaluation failed for %s", deduction_id)
                raise ServiceError(
                    message=f"Failed to evaluate eligibility for {deduction_id}"
                ) from exc

            if is_eligible:
                amount = self._calculate_formula(rule_data.get("formula", 0), enhanced_data)

                deduction_result = {
                    "id": deduction_id,
                    "name": rule_data.get("name"),
                    "category": rule_data.get("category"),
                    "amount": round(amount, 2),
                    "description": rule_data.get("description"),
                    "citation": rule_data.get("citation"),
                    "limitations": rule_data.get("limitations", []),
                }

                results["eligible_deductions"].append(deduction_result)

                if rule_data.get("category") == "itemized":
                    total_itemized += amount
            else:
                results["ineligible_deductions"].append(
                    {
                        "id": deduction_id,
                        "name": rule_data.get("name"),
                        "reason": "Did not meet eligibility criteria",
                    }
                )

        total_itemized = round(total_itemized, 2)
        results["total_itemized"] = total_itemized

        if total_itemized > standard_deduction:
            results["recommendation"] = "itemize"
            results["tax_benefit"] = round(total_itemized - standard_deduction, 2)
        else:
            results["tax_benefit"] = 0.0

        return results

    def get_categories(self) -> Dict[str, Any]:
        categories = self._deduction_rules.get("rule_categories")
        if categories is None:
            raise DataLoadError(message="Deduction categories are unavailable")
        return categories

    def get_tax_data(self, tax_year: int, jurisdiction: str) -> Dict[str, Any]:
        years = self._consolidated_data.get("tax_years")
        if not isinstance(years, dict):
            raise DataLoadError(message="Consolidated tax data is unavailable")

        tax_data = years.get(str(tax_year), {}).get(jurisdiction)
        if tax_data is None:
            raise NotFoundError(message="Tax data not found for the requested year")
        return tax_data

    # ------------------------------------------------------------------ #
    # Internal rule/formula helpers
    # ------------------------------------------------------------------ #
    def _evaluate_rule(self, rule: Any, data: Dict[str, Any]) -> bool:
        if isinstance(rule, bool):
            return rule

        if isinstance(rule, dict):
            if "var" in rule and rule["var"] == "itemizing":
                return bool(data.get("itemizing", True))
            if "and" in rule:
                return all(self._evaluate_rule(item, data) for item in rule["and"])
            if ">" in rule and len(rule[">"]) == 2:
                left = self._resolve_value(rule[">"][0], data)
                right = self._resolve_value(rule[">"][1], data)
                return float(left) > float(right)

        return True

    def _calculate_formula(self, formula: Any, data: Dict[str, Any]) -> float:
        if isinstance(formula, (int, float)):
            return float(formula)

        if isinstance(formula, dict):
            if "var" in formula:
                return float(data.get(formula["var"], 0))
            if "min" in formula:
                return min(self._calculate_formula(item, data) for item in formula["min"])
            if "max" in formula:
                return max(self._calculate_formula(item, data) for item in formula["max"])
            if "*" in formula:
                values = [self._calculate_formula(item, data) for item in formula["*"]]
                result = 1.0
                for value in values:
                    result *= value
                return result
            if "+" in formula:
                return sum(self._calculate_formula(item, data) for item in formula["+"])
            if "-" in formula and len(formula["-"]) == 2:
                left, right = formula["-"]
                return self._calculate_formula(left, data) - self._calculate_formula(
                    right, data
                )
            if "/" in formula and len(formula["/"]) == 2:
                numerator, denominator = formula["/"]
                denom_value = self._calculate_formula(denominator, data)
                if denom_value == 0:
                    return 0.0
                return self._calculate_formula(numerator, data) / denom_value

        return 0.0

    @staticmethod
    def _resolve_value(value: Any, data: Dict[str, Any]) -> float:
        if isinstance(value, dict) and "var" in value:
            return float(data.get(value["var"], 0))
        if isinstance(value, (int, float)):
            return float(value)
        return 0.0


# Re-export common exceptions for convenience
__all__ = ["TaxDeductionService"]
