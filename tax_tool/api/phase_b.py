"""
Advanced Phase B endpoints covering QBI, NIIT, AMT, and related calculations.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from flask import Blueprint, current_app, jsonify, request

from ..config import PHASE_B_RULES_FILE
from ..errors import DataLoadError, ValidationError

phase_b_bp = Blueprint("phase_b", __name__, url_prefix="/api/phase-b")

_LOGIC_OPERATORS = {
    "*",
    "+",
    "-",
    "/",
    "min",
    "max",
    "if",
    "and",
    "or",
    "==",
    "<=",
    ">=",
    ">",
    "<",
    "var",
    "in",
}


# --------------------------------------------------------------------------- #
# Data helpers
# --------------------------------------------------------------------------- #
def _load_rules_from_disk(path: Path) -> Dict[str, Any]:
    if not path.exists():
        raise DataLoadError(message="Phase B rules file is missing")
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError as exc:
        raise DataLoadError(
            message="Phase B rules file is invalid JSON",
            details={"error": str(exc)},
        )


def _get_rules() -> Dict[str, Any]:
    cache = current_app.config.get("PHASE_B_RULES_CACHE")
    if cache is None:
        cache = _load_rules_from_disk(Path(PHASE_B_RULES_FILE))
        current_app.config["PHASE_B_RULES_CACHE"] = cache
    return cache


def _require_json() -> Dict[str, Any]:
    payload = request.get_json(silent=True)
    if payload is None:
        raise ValidationError(message="Request body must be valid JSON")
    return payload


def _to_number(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


# --------------------------------------------------------------------------- #
# Lightweight JSON logic execution
# --------------------------------------------------------------------------- #
def _evaluate_condition(condition: Any, data: Dict[str, Any]) -> bool:
    if isinstance(condition, dict):
        if "==" in condition:
            left, right = condition["=="]
            return _evaluate_expression(left, data) == _evaluate_expression(right, data)
        if "<=" in condition:
            left, right = condition["<="]
            return _to_number(_evaluate_expression(left, data)) <= _to_number(
                _evaluate_expression(right, data)
            )
        if ">" in condition:
            left, right = condition[">"]
            return _to_number(_evaluate_expression(left, data)) > _to_number(
                _evaluate_expression(right, data)
            )
        if ">=" in condition:
            left, right = condition[">="]
            return _to_number(_evaluate_expression(left, data)) >= _to_number(
                _evaluate_expression(right, data)
            )
        if "and" in condition:
            return all(_evaluate_condition(item, data) for item in condition["and"])
        if "all" in condition:
            return all(_evaluate_condition(item, data) for item in condition["all"])
    return bool(condition)


def _evaluate_expression(expression: Any, data: Dict[str, Any]) -> float:
    if isinstance(expression, (int, float)):
        return float(expression)
    if isinstance(expression, str):
        return expression
    if isinstance(expression, dict):
        if "var" in expression:
            var_name = expression["var"]
            if isinstance(var_name, str):
                return data.get(var_name, 0)
            return _evaluate_expression(var_name, data)
        if "*" in expression:
            factors = expression["*"]
            if not isinstance(factors, list):
                factors = [factors]
            result = 1.0
            for factor in factors:
                result *= _to_number(_evaluate_expression(factor, data))
            return result
        if "mul" in expression:
            factors = expression["mul"]
            if not isinstance(factors, list):
                factors = [factors]
            result = 1.0
            for factor in factors:
                result *= _to_number(_evaluate_expression(factor, data))
            return result
        if "+" in expression:
            args = expression["+"]
            if isinstance(args, list):
                return sum(_to_number(_evaluate_expression(arg, data)) for arg in args)
            return _to_number(_evaluate_expression(args[0], data)) + _to_number(
                _evaluate_expression(args[1], data)
            )
        if "-" in expression:
            args = expression["-"]
            return _to_number(_evaluate_expression(args[0], data)) - _to_number(
                _evaluate_expression(args[1], data)
            )
        if "/" in expression:
            args = expression["/"]
            divisor = _to_number(_evaluate_expression(args[1], data))
            return (
                _to_number(_evaluate_expression(args[0], data)) / divisor
                if divisor != 0
                else 0.0
            )
        if "min" in expression:
            return min(_to_number(_evaluate_expression(arg, data)) for arg in expression["min"])
        if "max" in expression:
            return max(_to_number(_evaluate_expression(arg, data)) for arg in expression["max"])
        if "if" in expression:
            condition, when_true, when_false = expression["if"]
            return _evaluate_expression(
                when_true, data
            ) if _evaluate_condition(condition, data) else _evaluate_expression(
                when_false, data
            )
    return 0.0


def execute_json_logic(rule_logic: Dict[str, Any], data: Dict[str, Any]) -> Any:
    if "if" in rule_logic:
        condition, when_true, when_false = rule_logic["if"]
        return (
            _evaluate_expression(when_true, data)
            if _evaluate_condition(condition, data)
            else _evaluate_expression(when_false, data)
        )
    if "var" in rule_logic:
        variables = rule_logic["var"]
        computed: Dict[str, Any] = {}
        for key, expr in variables.items():
            scope = {**data, **computed}
            computed[key] = _evaluate_expression(expr, scope)
        if "in" in rule_logic:
            merged = {**data, **computed}
            target = rule_logic["in"]
            if isinstance(target, dict) and not set(target).intersection(_LOGIC_OPERATORS):
                return {
                    key: _evaluate_expression(value, merged)
                    for key, value in target.items()
                }
            return _evaluate_expression(target, merged)
        return computed
    return _evaluate_expression(rule_logic, data)


def _find_rules(category: str) -> List[Dict[str, Any]]:
    return [
        rule
        for rule in _get_rules().get("rules", [])
        if rule.get("category") == category
    ]


def _package_rule_result(rule: Dict[str, Any], deduction: Any) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "description": rule.get("description"),
        "references": rule.get("references", []),
    }
    if isinstance(deduction, dict):
        payload.update(deduction)
        payload["deduction"] = deduction.get("result", deduction.get("deduction", 0))
    else:
        payload["deduction"] = deduction
    return payload


def _resolve_threshold(filing_status: str) -> float:
    mapping = {
        "married_filing_jointly": 250_000,
        "married_filing_separately": 125_000,
        "qualifying_surviving_spouse": 250_000,
        "head_of_household": 200_000,
    }
    return mapping.get(filing_status, 200_000)


# --------------------------------------------------------------------------- #
# Endpoint implementations
# --------------------------------------------------------------------------- #
@phase_b_bp.route("/qbi/evaluate", methods=["POST"])
def evaluate_qbi():
    payload = _require_json()

    businesses = payload.get("businesses", [])
    if not isinstance(businesses, list):
        raise ValidationError(message="Businesses must be an array")

    filing_status = payload.get("filing_status", "single")
    taxable_income_pre_capg = float(payload.get("taxable_income_pre_capg", 0))

    totals = {
        "total_qbi": sum(float(b.get("qbi_income", 0)) for b in businesses),
        "sum_w2": sum(float(b.get("w2_wages", 0)) for b in businesses),
        "sum_ubia": sum(float(b.get("ubia_qualified_property", 0)) for b in businesses),
        "has_sstb": any(bool(b.get("is_sstb")) for b in businesses),
    }

    calculation_data = {
        "filing_status": filing_status,
        "taxable_income_pre_capg": taxable_income_pre_capg,
        **totals,
    }

    rules = _find_rules("qbi")
    responses: Dict[str, Any] = {}

    for rule in rules:
        rule_id = rule.get("id")
        if rule_id == "qbi_under_threshold":
            threshold = (
                383_900 if filing_status == "married_filing_jointly" else 191_950
            )
            if taxable_income_pre_capg <= threshold:
                result = execute_json_logic(rule["logic"], calculation_data)
                responses[rule_id] = _package_rule_result(rule, result)
        elif rule_id == "qbi_over_threshold_non_sstb" and not totals["has_sstb"]:
            result = execute_json_logic(rule["logic"], calculation_data)
            responses[rule_id] = _package_rule_result(rule, result)
        elif rule_id == "qbi_sstb_phaseout" and totals["has_sstb"]:
            sstb_qbi = sum(
                float(b.get("qbi_income", 0)) for b in businesses if b.get("is_sstb")
            )
            result = execute_json_logic(rule["logic"], {**calculation_data, "sstb_qbi": sstb_qbi})
            responses[rule_id] = _package_rule_result(rule, result)

    total_deduction = sum(
        value.get("deduction", 0)
        for value in responses.values()
        if isinstance(value.get("deduction"), (int, float))
    )

    return jsonify(
        {
            "qbi_deduction": total_deduction,
            "details": responses,
            "calculation_data": calculation_data,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@phase_b_bp.route("/niit/calculate", methods=["POST"])
def calculate_niit():
    payload = _require_json()

    filing_status = payload.get("filing_status", "single")
    magi = float(payload.get("magi", 0))
    investment_items = payload.get("investment_income", {})
    if not isinstance(investment_items, dict):
        raise ValidationError(message="investment_income must be an object")

    net_investment_income = sum(
        float(investment_items.get(key, 0))
        for key in [
            "interest",
            "dividends",
            "capital_gains",
            "rental_income",
            "royalties",
            "crypto_gains",
        ]
    )

    rules = _find_rules("surtax")
    niit_rule = next((rule for rule in rules if rule.get("id") == "niit_calc"), None)
    if not niit_rule:
        raise DataLoadError(message="NIIT rules not available")

    data = {
        "filing_status": filing_status,
        "magi": magi,
        "net_investment_income": net_investment_income,
    }
    result = execute_json_logic(niit_rule["logic"], data)

    return jsonify(
        {
            "niit": result,
            "net_investment_income": net_investment_income,
            "description": niit_rule.get("description"),
            "references": niit_rule.get("references"),
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@phase_b_bp.route("/amt/estimate", methods=["POST"])
def estimate_amt():
    payload = _require_json()
    alt_income = float(
        payload.get(
            "amti",
            payload.get("alternative_minimum_taxable_income", 0),
        )
    )
    filing_status = payload.get("filing_status", "single")
    regular_tax = float(payload.get("regular_tax", payload.get("regular_tax_liability", 0)))

    amt_rule = next(
        (rule for rule in _find_rules("amt") if rule.get("id") == "amt_basic"),
        None,
    )
    if not amt_rule:
        raise DataLoadError(message="AMT rules not available")

    data = {
        "filing_status": filing_status,
        "amti": alt_income,
        "regular_tax": regular_tax,
    }

    result = execute_json_logic(amt_rule["logic"], data)

    return jsonify(
        {
            "amt_estimate": result,
            "description": amt_rule.get("description"),
            "references": amt_rule.get("references"),
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@phase_b_bp.route("/additional-medicare/calculate", methods=["POST"])
def calculate_additional_medicare():
    payload = _require_json()
    wages = float(payload.get("wages", 0))
    self_employment = float(payload.get("self_employment_income", payload.get("selfEmploymentIncome", 0)))
    filing_status = payload.get("filing_status", "single")

    rules = _find_rules("surtax")
    medicare_rule = next(
        (rule for rule in rules if rule.get("id") == "addl_medicare_tax"),
        None,
    )
    if not medicare_rule:
        raise DataLoadError(message="Additional Medicare rules not available")

    data = {
        "wages": wages,
        "self_employment_income": self_employment,
        "filing_status": filing_status,
    }
    raw_result = execute_json_logic(medicare_rule["logic"], data)
    computed = raw_result.get("*") if isinstance(raw_result, dict) and "*" in raw_result else raw_result

    threshold = _resolve_threshold(filing_status)
    total_subject = wages + self_employment
    excess = max(0.0, total_subject - threshold)

    return jsonify(
        {
            "additional_medicare_tax": _to_number(computed),
            "total_subject_income": total_subject,
            "threshold": threshold,
            "excess_over_threshold": excess,
            "description": medicare_rule.get("description"),
            "references": medicare_rule.get("references"),
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@phase_b_bp.route("/depreciation/first-year", methods=["POST"])
def calculate_first_year_depreciation():
    payload = _require_json()
    business_income = float(payload.get("business_income", payload.get("businessIncome", 0)))
    total_qualifying = float(
        payload.get("total_qualifying_property", payload.get("totalQualifyingProperty", 0))
    )
    assets_payload = payload.get("assets") or []

    if not assets_payload:
        single_asset = {
            "description": payload.get("asset_description", "Qualified Property"),
            "cost": float(payload.get("asset_cost", payload.get("cost", 0))),
            "business_use_pct": float(
                payload.get("business_use_pct", payload.get("business_use_percent", 100))
            ),
            "placed_in_service": payload.get("placed_in_service"),
        }
        assets_payload = [single_asset]

    bases: List[float] = []
    for asset in assets_payload:
        pct = _to_number(asset.get("business_use_pct", 100))
        if pct > 1:
            pct /= 100.0
        bases.append(_to_number(asset.get("cost", 0)) * pct)

    eligible_basis_total = sum(bases)
    if not total_qualifying:
        total_qualifying = sum(_to_number(asset.get("cost", 0)) for asset in assets_payload)

    section_179_limit = 1_290_000
    phaseout_threshold = 2_580_000
    phaseout_reduction = max(0.0, total_qualifying - phaseout_threshold)
    sec179_cap_after_phaseout = max(0.0, section_179_limit - phaseout_reduction)
    section_179_allowed = min(eligible_basis_total, sec179_cap_after_phaseout, business_income)
    bonus_allowed = max(0.0, eligible_basis_total - section_179_allowed)
    macrs_first_year = eligible_basis_total * 0.20
    depreciation_taken = max(section_179_allowed + bonus_allowed, macrs_first_year)

    processed_assets: List[Dict[str, Any]] = []
    remaining_179 = section_179_allowed
    remaining_bonus = bonus_allowed

    for index, asset in enumerate(assets_payload):
        basis = bases[index]
        section_179_amount = round(min(basis, remaining_179), 2)
        remaining_179 -= section_179_amount

        residual_basis = max(0.0, basis - section_179_amount)
        bonus_amount = round(min(residual_basis, remaining_bonus), 2)
        remaining_bonus -= bonus_amount

        macrs_amount = round(basis * 0.20, 2)
        total_deduction = round(max(section_179_amount + bonus_amount, macrs_amount), 2)

        processed_assets.append(
            {
                "asset_description": asset.get("description", f"Asset {index + 1}"),
                "placed_in_service": asset.get("placed_in_service"),
                "basis": round(basis, 2),
                "section_179_deduction": section_179_amount,
                "bonus_depreciation": bonus_amount,
                "macrs_first_year": macrs_amount,
                "total_deduction": total_deduction,
            }
        )

    total_section_179 = round(sum(asset["section_179_deduction"] for asset in processed_assets), 2)
    total_bonus = round(sum(asset["bonus_depreciation"] for asset in processed_assets), 2)
    total_macrs = round(sum(asset["macrs_first_year"] for asset in processed_assets), 2)
    total_first_year = round(sum(asset["total_deduction"] for asset in processed_assets), 2)

    depreciation_rule = next(
        (rule for rule in _find_rules("depreciation") if rule.get("id") == "sec179_and_bonus_simple"),
        None,
    )
    description = depreciation_rule.get("description") if depreciation_rule else "Depreciation summary"
    references = depreciation_rule.get("references") if depreciation_rule else []

    return jsonify(
        {
            "total_first_year_deduction": total_first_year,
            "section_179_deduction": total_section_179,
            "bonus_depreciation": total_bonus,
            "macrs_first_year": total_macrs,
            "eligible_basis": round(eligible_basis_total, 2),
            "sec179_phaseout_applies": total_qualifying > phaseout_threshold,
            "assets": processed_assets,
            "description": description,
            "references": references,
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


@phase_b_bp.route("/capital-gains/rates", methods=["POST"])
def calculate_capital_gains_rates():
    payload = _require_json()
    filing_status = payload.get("filing_status", "single")
    taxable_income = float(payload.get("taxable_income", 0))
    long_term_capital_gains = float(payload.get("long_term_capital_gains", 0))
    qualified_dividends = float(payload.get("qualified_dividends", 0))

    rules = _find_rules("capital_gains")
    capgains_rule = next(
        (rule for rule in rules if rule.get("id") == "capital_gains_rate_coordination"),
        None,
    )
    if not capgains_rule:
        raise DataLoadError(message="Capital gains rules not available")

    data = {
        "filing_status": filing_status,
        "taxable_income": taxable_income,
        "long_term_capital_gains": long_term_capital_gains,
        "qualified_dividends": qualified_dividends,
    }
    result = execute_json_logic(capgains_rule["logic"], data)

    return jsonify(
        {
            "capital_gains_results": result,
            "total_preferred_income": long_term_capital_gains + qualified_dividends,
            "ordinary_income": taxable_income - long_term_capital_gains - qualified_dividends,
            "description": capgains_rule.get("description"),
            "references": capgains_rule.get("references"),
            "timestamp": datetime.utcnow().isoformat(),
        }
    )


def register_phase_b_routes(app):
    """Convenience helper to register the blueprint."""
    app.register_blueprint(phase_b_bp)


__all__ = ["phase_b_bp", "register_phase_b_routes", "execute_json_logic"]
