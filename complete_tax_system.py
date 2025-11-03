#!/usr/bin/env python3
"""
Complete Tax Deduction System Demo
Demonstrates the full architecture: data loading, rule evaluation, and API usage
"""
import json
import sys
from typing import Dict, List, Any
from datetime import datetime

class CompleteTaxSystem:
    def __init__(self):
        self.consolidated_data = {}
        self.deduction_rules = {}
        self.load_all_data()
    
    def load_all_data(self):
        """Load all tax data and rules"""
        try:
            with open('consolidated_tax_data.json', 'r') as f:
                self.consolidated_data = json.load(f)
            print("✓ Loaded consolidated tax data")
        except FileNotFoundError:
            print("✗ Consolidated tax data not found")
        
        try:
            with open('deduction_rules_library.json', 'r') as f:
                self.deduction_rules = json.load(f)
            print("✓ Loaded deduction rules library")
        except FileNotFoundError:
            print("✗ Deduction rules library not found")
    
    def get_tax_year_data(self, tax_year: int, jurisdiction: str = "federal") -> Dict[str, Any]:
        """Get tax parameters for specific year and jurisdiction"""
        return self.consolidated_data.get("tax_years", {}).get(str(tax_year), {}).get(jurisdiction, {})
    
    def calculate_standard_deduction(self, taxpayer_data: Dict[str, Any], tax_year: int = 2025) -> Dict[str, Any]:
        """Calculate standard deduction with breakdown"""
        tax_data = self.get_tax_year_data(tax_year, "federal")
        filing_status = taxpayer_data.get("filing_status", "single")
        
        base_deduction = tax_data.get("standard_deduction", {}).get(filing_status, 0)
        
        # Calculate additional amounts
        age_65_or_older = taxpayer_data.get("taxpayer_age_65_or_older", 0) + taxpayer_data.get("spouse_age_65_or_older", 0)
        blind = taxpayer_data.get("taxpayer_blind", 0) + taxpayer_data.get("spouse_blind", 0)
        
        additional_data = tax_data.get("additional_standard_deduction", {}).get("age_65_or_blind", {})
        
        if filing_status in ["married_filing_jointly", "married_filing_separately", "qualifying_surviving_spouse"]:
            additional_amount = additional_data.get("married_per_person", 0)
        else:
            additional_amount = additional_data.get("unmarried", 0)
        
        total_additional = (age_65_or_older + blind) * additional_amount
        
        return {
            "base_amount": base_deduction,
            "additional_age": age_65_or_older * additional_amount,
            "additional_blind": blind * additional_amount,
            "total_standard": base_deduction + total_additional,
            "filing_status": filing_status,
            "tax_year": tax_year
        }
    
    def calculate_medical_deduction(self, medical_expenses: float, agi: float) -> Dict[str, Any]:
        """Calculate medical deduction with 7.5% AGI threshold"""
        threshold = agi * 0.075
        deductible = max(0, medical_expenses - threshold)
        
        return {
            "total_expenses": medical_expenses,
            "agi_threshold_7_5_percent": threshold,
            "deductible_amount": deductible,
            "non_deductible_amount": min(medical_expenses, threshold),
            "percentage_deductible": (deductible / medical_expenses * 100) if medical_expenses > 0 else 0
        }
    
    def calculate_salt_deduction(self, state_income_tax: float = 0, local_income_tax: float = 0, 
                               property_tax: float = 0, sales_tax: float = 0) -> Dict[str, Any]:
        """Calculate SALT deduction with $10K cap"""
        income_tax_total = state_income_tax + local_income_tax
        tax_choice = max(income_tax_total, sales_tax)
        
        total_before_cap = tax_choice + property_tax
        cap = 10000
        deductible = min(total_before_cap, cap)
        
        return {
            "state_income_tax": state_income_tax,
            "local_income_tax": local_income_tax,
            "property_tax": property_tax,
            "sales_tax": sales_tax,
            "income_vs_sales_choice": "income_tax" if income_tax_total >= sales_tax else "sales_tax",
            "chosen_amount": tax_choice,
            "total_before_cap": total_before_cap,
            "annual_cap": cap,
            "deductible_amount": deductible,
            "amount_lost_to_cap": max(0, total_before_cap - cap)
        }
    
    def calculate_charitable_deduction(self, cash_contributions: float = 0, 
                                     property_contributions: float = 0, agi: float = 0) -> Dict[str, Any]:
        """Calculate charitable deduction with AGI limits"""
        cash_limit = agi * 0.60 if agi > 0 else float('inf')
        property_limit = agi * 0.30 if agi > 0 else float('inf')
        
        deductible_cash = min(cash_contributions, cash_limit)
        deductible_property = min(property_contributions, property_limit)
        total_deductible = deductible_cash + deductible_property
        
        return {
            "cash_contributions": cash_contributions,
            "property_contributions": property_contributions,
            "agi": agi,
            "cash_limit_60_percent": cash_limit,
            "property_limit_30_percent": property_limit,
            "deductible_cash": deductible_cash,
            "deductible_property": deductible_property,
            "total_deductible": total_deductible,
            "cash_carryover": max(0, cash_contributions - deductible_cash),
            "property_carryover": max(0, property_contributions - deductible_property)
        }
    
    def calculate_mortgage_interest(self, mortgage_interest: float, mortgage_balance: float) -> Dict[str, Any]:
        """Calculate mortgage interest deduction with debt limits"""
        acquisition_limit = 750000  # Post-TCJA limit
        
        if mortgage_balance <= acquisition_limit:
            deductible = mortgage_interest
            limitation_note = "Full deduction allowed"
        else:
            # Prorate interest if balance exceeds limit
            ratio = acquisition_limit / mortgage_balance
            deductible = mortgage_interest * ratio
            limitation_note = f"Limited due to debt over ${acquisition_limit:,}"
        
        return {
            "mortgage_interest": mortgage_interest,
            "mortgage_balance": mortgage_balance,
            "acquisition_debt_limit": acquisition_limit,
            "deductible_amount": deductible,
            "non_deductible_amount": mortgage_interest - deductible,
            "limitation_note": limitation_note
        }
    
    def evaluate_complete_taxpayer(self, taxpayer_data: Dict[str, Any], tax_year: int = 2025) -> Dict[str, Any]:
        """Complete taxpayer evaluation with detailed calculations"""
        
        # Basic info
        agi = taxpayer_data.get("agi", 0)
        filing_status = taxpayer_data.get("filing_status", "single")
        
        # Calculate standard deduction
        standard_calc = self.calculate_standard_deduction(taxpayer_data, tax_year)
        
        # Calculate individual itemized deductions
        itemized_deductions = {}
        total_itemized = 0
        
        # Medical expenses
        if taxpayer_data.get("medical_expenses", 0) > 0:
            medical_calc = self.calculate_medical_deduction(
                taxpayer_data.get("medical_expenses", 0), agi
            )
            itemized_deductions["medical"] = medical_calc
            total_itemized += medical_calc["deductible_amount"]
        
        # SALT deduction
        salt_calc = self.calculate_salt_deduction(
            taxpayer_data.get("state_income_tax", 0),
            taxpayer_data.get("local_income_tax", 0),
            taxpayer_data.get("property_tax", 0),
            taxpayer_data.get("sales_tax", 0)
        )
        itemized_deductions["salt"] = salt_calc
        total_itemized += salt_calc["deductible_amount"]
        
        # Charitable contributions
        if taxpayer_data.get("charitable_cash", 0) > 0 or taxpayer_data.get("charitable_property", 0) > 0:
            charity_calc = self.calculate_charitable_deduction(
                taxpayer_data.get("charitable_cash", 0),
                taxpayer_data.get("charitable_property", 0),
                agi
            )
            itemized_deductions["charitable"] = charity_calc
            total_itemized += charity_calc["total_deductible"]
        
        # Mortgage interest
        if taxpayer_data.get("mortgage_interest", 0) > 0:
            mortgage_calc = self.calculate_mortgage_interest(
                taxpayer_data.get("mortgage_interest", 0),
                taxpayer_data.get("mortgage_balance", 750000)  # Default to limit
            )
            itemized_deductions["mortgage_interest"] = mortgage_calc
            total_itemized += mortgage_calc["deductible_amount"]
        
        # Above-the-line deductions
        above_the_line = {}
        
        # Student loan interest
        if taxpayer_data.get("student_loan_interest", 0) > 0:
            student_interest = min(2500, taxpayer_data.get("student_loan_interest", 0))
            # Apply AGI phase-out
            if filing_status == "married_filing_jointly":
                phaseout_start = 145000
                phaseout_end = 175000
            else:
                phaseout_start = 70000
                phaseout_end = 85000
            
            if agi <= phaseout_start:
                deductible_student_interest = student_interest
            elif agi >= phaseout_end:
                deductible_student_interest = 0
            else:
                phaseout_ratio = (agi - phaseout_start) / (phaseout_end - phaseout_start)
                deductible_student_interest = student_interest * (1 - phaseout_ratio)
            
            above_the_line["student_loan_interest"] = {
                "total_interest": taxpayer_data.get("student_loan_interest", 0),
                "before_phaseout": student_interest,
                "deductible_amount": max(0, deductible_student_interest),
                "phaseout_reduction": student_interest - max(0, deductible_student_interest)
            }
        
        # Make recommendation
        standard_amount = standard_calc["total_standard"]
        should_itemize = total_itemized > standard_amount
        
        # Tax benefit calculation (rough estimate assuming 22% marginal rate)
        estimated_marginal_rate = 0.22
        if should_itemize:
            tax_benefit = (total_itemized - standard_amount) * estimated_marginal_rate
            deduction_choice = "itemize"
            deduction_amount = total_itemized
        else:
            tax_benefit = 0
            deduction_choice = "standard"
            deduction_amount = standard_amount
        
        return {
            "taxpayer_summary": {
                "agi": agi,
                "filing_status": filing_status,
                "tax_year": tax_year
            },
            "standard_deduction": standard_calc,
            "itemized_deductions": itemized_deductions,
            "total_itemized": round(total_itemized, 2),
            "above_the_line_deductions": above_the_line,
            "recommendation": {
                "choice": deduction_choice,
                "deduction_amount": round(deduction_amount, 2),
                "tax_benefit": round(tax_benefit, 2),
                "savings_vs_alternative": round(abs(total_itemized - standard_amount), 2)
            },
            "analysis_timestamp": datetime.now().isoformat()
        }
    
    def generate_detailed_report(self, results: Dict[str, Any]) -> str:
        """Generate a detailed text report"""
        report = []
        
        # Header
        report.append("TAX DEDUCTION ANALYSIS REPORT")
        report.append("=" * 50)
        
        taxpayer = results["taxpayer_summary"]
        report.append(f"Taxpayer AGI: ${taxpayer['agi']:,}")
        report.append(f"Filing Status: {taxpayer['filing_status'].replace('_', ' ').title()}")
        report.append(f"Tax Year: {taxpayer['tax_year']}")
        report.append("")
        
        # Standard deduction breakdown
        std = results["standard_deduction"]
        report.append("STANDARD DEDUCTION BREAKDOWN")
        report.append("-" * 30)
        report.append(f"Base amount: ${std['base_amount']:,}")
        if std['additional_age'] > 0:
            report.append(f"Additional for age 65+: ${std['additional_age']:,}")
        if std['additional_blind'] > 0:
            report.append(f"Additional for blindness: ${std['additional_blind']:,}")
        report.append(f"Total standard deduction: ${std['total_standard']:,}")
        report.append("")
        
        # Itemized deductions
        report.append("ITEMIZED DEDUCTIONS")
        report.append("-" * 20)
        total_itemized = 0
        
        for category, details in results["itemized_deductions"].items():
            deductible = details.get("deductible_amount", details.get("total_deductible", 0))
            total_itemized += deductible
            
            if category == "medical":
                report.append(f"Medical expenses: ${deductible:,.2f}")
                report.append(f"  (${details['total_expenses']:,} - ${details['agi_threshold_7_5_percent']:,.2f} AGI threshold)")
            elif category == "salt":
                report.append(f"State & local taxes: ${deductible:,.2f}")
                if details['amount_lost_to_cap'] > 0:
                    report.append(f"  (Limited by ${details['annual_cap']:,} cap, lost ${details['amount_lost_to_cap']:,.2f})")
            elif category == "charitable":
                report.append(f"Charitable contributions: ${deductible:,.2f}")
                if details['cash_carryover'] > 0 or details['property_carryover'] > 0:
                    report.append(f"  (Carryover available: ${details['cash_carryover'] + details['property_carryover']:,.2f})")
            elif category == "mortgage_interest":
                report.append(f"Mortgage interest: ${deductible:,.2f}")
        
        report.append(f"Total itemized deductions: ${total_itemized:,.2f}")
        report.append("")
        
        # Above-the-line deductions
        if results["above_the_line_deductions"]:
            report.append("ABOVE-THE-LINE DEDUCTIONS")
            report.append("-" * 25)
            for category, details in results["above_the_line_deductions"].items():
                deductible = details.get("deductible_amount", 0)
                report.append(f"Student loan interest: ${deductible:,.2f}")
                if details.get("phaseout_reduction", 0) > 0:
                    report.append(f"  (Reduced by ${details['phaseout_reduction']:,.2f} due to AGI phaseout)")
            report.append("")
        
        # Recommendation
        rec = results["recommendation"]
        report.append("RECOMMENDATION")
        report.append("-" * 14)
        report.append(f"Best choice: {rec['choice'].upper()}")
        report.append(f"Deduction amount: ${rec['deduction_amount']:,.2f}")
        report.append(f"Estimated tax benefit: ${rec['tax_benefit']:,.2f}")
        report.append(f"Advantage over alternative: ${rec['savings_vs_alternative']:,.2f}")
        
        return "\n".join(report)

def create_comprehensive_test_case():
    """Create a comprehensive test case"""
    return {
        "taxpayer_id": "test_001", 
        "filing_status": "married_filing_jointly",
        "agi": 175000,
        "taxpayer_age_65_or_older": 0,
        "spouse_age_65_or_older": 1,  # One spouse over 65
        "taxpayer_blind": 0,
        "spouse_blind": 0,
        
        # Itemized deductions
        "medical_expenses": 22000,  # Should exceed 7.5% threshold
        "state_income_tax": 9500,
        "local_income_tax": 1200,
        "property_tax": 15000,  # Will hit SALT cap
        "sales_tax": 2800,
        
        "mortgage_interest": 18000,
        "mortgage_balance": 650000,  # Under the limit
        
        "charitable_cash": 12000,
        "charitable_property": 3000,
        
        # Above-the-line
        "student_loan_interest": 3500,  # Will be phased out partially
        
        # Other info
        "tax_year": 2025
    }

def main():
    """Run the complete system demonstration"""
    print("COMPLETE TAX DEDUCTION SYSTEM")
    print("=" * 50)
    
    # Initialize system
    system = CompleteTaxSystem()
    
    # Create and evaluate test case
    taxpayer = create_comprehensive_test_case()
    print("Evaluating comprehensive test case...")
    print()
    
    # Run complete evaluation
    results = system.evaluate_complete_taxpayer(taxpayer)
    
    # Generate and display report
    report = system.generate_detailed_report(results)
    print(report)
    
    # Save results to file
    with open("taxpayer_evaluation_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nDetailed results saved to: taxpayer_evaluation_results.json")

if __name__ == "__main__":
    main()