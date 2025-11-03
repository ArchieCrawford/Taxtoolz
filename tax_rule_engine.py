#!/usr/bin/env python3
"""
Tax Rule Engine with JSON Logic
Processes deduction eligibility and calculations using data-driven rules
"""
import json
from json_logic import jsonLogic
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
import uuid

class TaxRuleEngine:
    def __init__(self, consolidated_data_path: str = "consolidated_tax_data.json"):
        self.consolidated_data = {}
        self.deduction_rules = {}
        self.load_consolidated_data(consolidated_data_path)
    
    def load_consolidated_data(self, path: str):
        """Load consolidated tax data"""
        try:
            with open(path, 'r') as f:
                self.consolidated_data = json.load(f)
        except FileNotFoundError:
            print(f"Warning: {path} not found. Using empty data.")
            self.consolidated_data = {}
    
    def load_deduction_rules(self, rules_path: str):
        """Load deduction rules from JSON file"""
        try:
            with open(rules_path, 'r') as f:
                self.deduction_rules = json.load(f)
        except FileNotFoundError:
            print(f"Warning: {rules_path} not found. Using empty rules.")
            self.deduction_rules = {}
    
    def evaluate_rule(self, rule: Dict[str, Any], taxpayer_data: Dict[str, Any]) -> bool:
        """
        Evaluate a JSON Logic rule against taxpayer data
        
        Args:
            rule: JSON Logic rule structure
            taxpayer_data: Dictionary of taxpayer facts
            
        Returns:
            Boolean result of rule evaluation
        """
        try:
            return jsonLogic(rule, taxpayer_data)
        except Exception as e:
            print(f"Rule evaluation error: {e}")
            return False
    
    def calculate_formula(self, formula: Union[Dict, float, int], taxpayer_data: Dict[str, Any]) -> float:
        """
        Calculate a formula using JSON Logic or direct values
        
        Args:
            formula: JSON Logic formula or numeric value
            taxpayer_data: Dictionary of taxpayer facts
            
        Returns:
            Calculated numeric result
        """
        try:
            if isinstance(formula, (int, float)):
                return float(formula)
            elif isinstance(formula, dict):
                result = jsonLogic(formula, taxpayer_data)
                return float(result) if result is not None else 0.0
            else:
                return 0.0
        except Exception as e:
            print(f"Formula calculation error: {e}")
            return 0.0
    
    def get_tax_year_data(self, tax_year: int, jurisdiction: str = "federal") -> Dict[str, Any]:
        """Get tax data for specific year and jurisdiction"""
        return self.consolidated_data.get("tax_years", {}).get(str(tax_year), {}).get(jurisdiction, {})
    
    def evaluate_taxpayer(self, taxpayer_data: Dict[str, Any], tax_year: int = 2025) -> Dict[str, Any]:
        """
        Evaluate all applicable deductions for a taxpayer
        
        Args:
            taxpayer_data: Complete taxpayer information
            tax_year: Tax year to evaluate
            
        Returns:
            Dictionary with eligible deductions and calculations
        """
        results = {
            "taxpayer_id": taxpayer_data.get("taxpayer_id", str(uuid.uuid4())),
            "tax_year": tax_year,
            "filing_status": taxpayer_data.get("filing_status"),
            "agi": taxpayer_data.get("agi", 0),
            "eligible_deductions": [],
            "ineligible_deductions": [],
            "standard_deduction": self.calculate_standard_deduction(taxpayer_data, tax_year),
            "total_itemized": 0,
            "recommendation": "standard"
        }
        
        # Get tax year data for calculations
        tax_data = self.get_tax_year_data(tax_year)
        enhanced_data = {**taxpayer_data, **tax_data, "tax_year": tax_year}
        
        # Evaluate each deduction rule
        for deduction_id, rule_data in self.deduction_rules.get("deductions", {}).items():
            if rule_data.get("tax_year") != tax_year:
                continue
                
            eligibility_rule = rule_data.get("eligibility_logic", True)
            is_eligible = self.evaluate_rule(eligibility_rule, enhanced_data)
            
            if is_eligible:
                formula = rule_data.get("formula", 0)
                calculated_amount = self.calculate_formula(formula, enhanced_data)
                
                deduction_result = {
                    "id": deduction_id,
                    "name": rule_data.get("name"),
                    "category": rule_data.get("category"),
                    "amount": calculated_amount,
                    "description": rule_data.get("description"),
                    "citation": rule_data.get("citation"),
                    "limitations": rule_data.get("limitations", [])
                }
                
                results["eligible_deductions"].append(deduction_result)
                
                if rule_data.get("category") == "itemized":
                    results["total_itemized"] += calculated_amount
            else:
                results["ineligible_deductions"].append({
                    "id": deduction_id,
                    "name": rule_data.get("name"),
                    "reason": "Did not meet eligibility criteria"
                })
        
        # Make itemize vs standard recommendation
        if results["total_itemized"] > results["standard_deduction"]:
            results["recommendation"] = "itemize"
            results["tax_benefit"] = results["total_itemized"] - results["standard_deduction"]
        else:
            results["recommendation"] = "standard"
            results["tax_benefit"] = 0
        
        return results
    
    def calculate_standard_deduction(self, taxpayer_data: Dict[str, Any], tax_year: int = 2025) -> float:
        """Calculate standard deduction including additional amounts"""
        tax_data = self.get_tax_year_data(tax_year, "federal")
        filing_status = taxpayer_data.get("filing_status", "single")
        
        base_deduction = tax_data.get("standard_deduction", {}).get(filing_status, 0)
        
        # Add additional deductions for age/blindness
        age_65_or_older = taxpayer_data.get("taxpayer_age_65_or_older", 0) + taxpayer_data.get("spouse_age_65_or_older", 0)
        blind = taxpayer_data.get("taxpayer_blind", 0) + taxpayer_data.get("spouse_blind", 0)
        
        additional_data = tax_data.get("additional_standard_deduction", {}).get("age_65_or_blind", {})
        
        if filing_status in ["married_filing_jointly", "married_filing_separately", "qualifying_surviving_spouse"]:
            additional_amount = additional_data.get("married_per_person", 0)
        else:
            additional_amount = additional_data.get("unmarried", 0)
        
        total_additional = (age_65_or_older + blind) * additional_amount
        
        return base_deduction + total_additional
    
    def generate_explanation(self, deduction_result: Dict[str, Any], taxpayer_data: Dict[str, Any]) -> str:
        """Generate human-readable explanation for deduction eligibility"""
        if deduction_result["id"] in self.deduction_rules.get("deductions", {}):
            rule_data = self.deduction_rules["deductions"][deduction_result["id"]]
            
            explanation = f"**{rule_data.get('name')}**\n"
            explanation += f"Amount: ${deduction_result['amount']:,.2f}\n"
            explanation += f"Description: {rule_data.get('description', 'N/A')}\n"
            
            if rule_data.get("citation"):
                explanation += f"Citation: {rule_data['citation']}\n"
            
            if rule_data.get("limitations"):
                explanation += f"Limitations: {', '.join(rule_data['limitations'])}\n"
            
            return explanation
        
        return "No detailed explanation available."

# Test function
def create_sample_taxpayer() -> Dict[str, Any]:
    """Create sample taxpayer data for testing"""
    return {
        "taxpayer_id": "sample_001",
        "filing_status": "married_filing_jointly",
        "agi": 150000,
        "taxpayer_age_65_or_older": 0,
        "spouse_age_65_or_older": 1,
        "taxpayer_blind": 0,
        "spouse_blind": 0,
        "medical_expenses": 18000,
        "state_income_tax": 8500,
        "local_income_tax": 500,
        "property_tax": 12000,
        "sales_tax": 2000,
        "mortgage_interest": 15000,
        "charitable_cash": 8000,
        "charitable_property": 2000,
        "home_office_expenses": 3000,
        "has_home_office": True,
        "is_self_employed": True
    }

if __name__ == "__main__":
    # Initialize engine
    engine = TaxRuleEngine()
    
    # Create sample taxpayer
    taxpayer = create_sample_taxpayer()
    
    print("Tax Rule Engine Test")
    print("=" * 40)
    print(f"Taxpayer AGI: ${taxpayer['agi']:,}")
    print(f"Filing Status: {taxpayer['filing_status']}")
    
    # Calculate standard deduction
    standard = engine.calculate_standard_deduction(taxpayer, 2025)
    print(f"Standard Deduction (2025): ${standard:,}")
    
    print("\nRule engine ready for deduction rules!")