#!/usr/bin/env python3
"""
Tax Deductions Database Builder and Query Tool
Builds a comprehensive database of tax deductions from structured data
"""
import json
import os
import csv
from datetime import datetime
from typing import Dict, List, Any, Optional

class TaxDeductionsDB:
    def __init__(self, data_dir: str = "tax_rules_data"):
        self.data_dir = data_dir
        self.federal_data = {}
        self.state_data = {}
        self.deduction_categories = {}
        
    def load_data(self):
        """Load all tax data from JSON files"""
        # Load federal data
        federal_file = os.path.join(self.data_dir, "federal", "federal_2024.json")
        if os.path.exists(federal_file):
            with open(federal_file, 'r') as f:
                self.federal_data = json.load(f)
        
        # Load Georgia state data
        ga_file = os.path.join(self.data_dir, "georgia", "georgia_2024.json")
        if os.path.exists(ga_file):
            with open(ga_file, 'r') as f:
                self.state_data['georgia'] = json.load(f)
        
        # Load deduction categories
        deduction_file = "deduction_categories.json"
        if os.path.exists(deduction_file):
            with open(deduction_file, 'r') as f:
                self.deduction_categories = json.load(f)
    
    def calculate_standard_deduction(self, filing_status: str, age_65_or_older: int = 0, 
                                   blind: int = 0, jurisdiction: str = "federal") -> int:
        """
        Calculate standard deduction including additional amounts for age/blindness
        
        Args:
            filing_status: Filing status key
            age_65_or_older: Number of taxpayers 65 or older (0, 1, or 2)
            blind: Number of blind taxpayers (0, 1, or 2)
            jurisdiction: "federal" or state name
        """
        if jurisdiction == "federal":
            data = self.federal_data
        else:
            data = self.state_data.get(jurisdiction, {})
        
        if not data:
            return 0
            
        base_deduction = data.get("standard_deduction", {}).get(filing_status, 0)
        
        # Federal additional deductions for age/blindness
        if jurisdiction == "federal" and "additional_standard_deduction_age_or_blind" in data:
            additional = data["additional_standard_deduction_age_or_blind"]
            
            if filing_status in ["married_filing_jointly_or_qss", "married_filing_separately"]:
                additional_amount = additional.get("married_or_qss_per_spouse", 0)
            else:
                additional_amount = additional.get("unmarried_or_not_qss", 0)
            
            # Add additional amounts
            base_deduction += (age_65_or_older + blind) * additional_amount
        
        return base_deduction
    
    def should_itemize(self, itemized_total: float, filing_status: str, 
                      age_65_or_older: int = 0, blind: int = 0, 
                      jurisdiction: str = "federal") -> Dict[str, Any]:
        """
        Determine if taxpayer should itemize vs take standard deduction
        """
        standard = self.calculate_standard_deduction(filing_status, age_65_or_older, 
                                                   blind, jurisdiction)
        
        return {
            "should_itemize": itemized_total > standard,
            "standard_deduction": standard,
            "itemized_total": itemized_total,
            "savings_from_itemizing": max(0, itemized_total - standard),
            "recommendation": "itemize" if itemized_total > standard else "standard"
        }
    
    def get_deduction_info(self, category: str) -> Dict[str, Any]:
        """Get detailed information about a deduction category"""
        return self.deduction_categories.get("deduction_categories", {}).get(category, {})
    
    def calculate_medical_deduction(self, medical_expenses: float, agi: float) -> Dict[str, Any]:
        """Calculate deductible medical expenses (over 7.5% AGI threshold)"""
        threshold = agi * 0.075
        deductible = max(0, medical_expenses - threshold)
        
        return {
            "total_expenses": medical_expenses,
            "agi": agi,
            "threshold_7_5_percent": threshold,
            "deductible_amount": deductible,
            "non_deductible_amount": min(medical_expenses, threshold)
        }
    
    def calculate_salt_deduction(self, state_income_tax: float = 0, 
                               local_income_tax: float = 0,
                               property_tax: float = 0, 
                               sales_tax: float = 0) -> Dict[str, Any]:
        """Calculate state and local tax deduction (capped at $10,000)"""
        # Choose between income tax or sales tax (whichever is higher)
        income_tax_total = state_income_tax + local_income_tax
        tax_choice = max(income_tax_total, sales_tax)
        
        total_salt = tax_choice + property_tax
        cap = 10000
        deductible = min(total_salt, cap)
        
        return {
            "state_income_tax": state_income_tax,
            "local_income_tax": local_income_tax,
            "property_tax": property_tax,
            "sales_tax": sales_tax,
            "income_vs_sales_choice": "income_tax" if income_tax_total >= sales_tax else "sales_tax",
            "total_before_cap": total_salt,
            "annual_cap": cap,
            "deductible_amount": deductible,
            "amount_over_cap": max(0, total_salt - cap)
        }
    
    def calculate_charitable_deduction(self, cash_contributions: float = 0,
                                     property_contributions: float = 0,
                                     agi: float = 0) -> Dict[str, Any]:
        """Calculate charitable contribution deduction with AGI limits"""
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
    
    def export_to_csv(self, filename: str = "tax_deductions_summary.csv"):
        """Export deduction categories to CSV for analysis"""
        categories = self.deduction_categories.get("deduction_categories", {})
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['category', 'description', 'status', 'limitations', 'examples']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for category, details in categories.items():
                examples = '; '.join(details.get('examples', []))
                writer.writerow({
                    'category': category,
                    'description': details.get('description', ''),
                    'status': details.get('status', 'available'),
                    'limitations': details.get('limitations', details.get('note', '')),
                    'examples': examples
                })
    
    def generate_summary_report(self) -> str:
        """Generate a comprehensive summary report"""
        report = []
        report.append("TAX DEDUCTIONS DATABASE SUMMARY")
        report.append("=" * 50)
        report.append(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")
        
        # Standard deductions
        report.append("STANDARD DEDUCTIONS (2024)")
        report.append("-" * 30)
        if self.federal_data:
            for status, amount in self.federal_data.get("standard_deduction", {}).items():
                report.append(f"Federal - {status}: ${amount:,}")
        
        if 'georgia' in self.state_data:
            report.append("")
            for status, amount in self.state_data['georgia'].get("standard_deduction", {}).items():
                report.append(f"Georgia - {status}: ${amount:,}")
        
        # Deduction categories
        report.append("")
        report.append("ITEMIZED DEDUCTION CATEGORIES")
        report.append("-" * 35)
        categories = self.deduction_categories.get("deduction_categories", {})
        for category, details in categories.items():
            status = details.get('status', 'available')
            report.append(f"{category.replace('_', ' ').title()}: {status}")
            if 'annual_cap' in details:
                report.append(f"  Cap: ${details['annual_cap']:,}")
            if 'limitations' in details:
                report.append(f"  Limitations: {details['limitations']}")
        
        return "\n".join(report)

# Example usage and testing
def main():
    # Initialize the database
    db = TaxDeductionsDB()
    db.load_data()
    
    # Example calculations
    print("Tax Deductions Database Loaded")
    print("=" * 40)
    
    # Standard deduction calculation
    filing_status = "married_filing_jointly_or_qss"
    standard = db.calculate_standard_deduction(filing_status, age_65_or_older=1, blind=0)
    print(f"Standard deduction for {filing_status} (1 spouse over 65): ${standard:,}")
    
    # Medical deduction example
    medical_calc = db.calculate_medical_deduction(medical_expenses=15000, agi=100000)
    print(f"\nMedical deduction: ${medical_calc['deductible_amount']:,.2f}")
    
    # SALT deduction example
    salt_calc = db.calculate_salt_deduction(
        state_income_tax=8000, 
        property_tax=5000
    )
    print(f"SALT deduction: ${salt_calc['deductible_amount']:,.2f}")
    
    # Itemize vs standard decision
    itemized_total = medical_calc['deductible_amount'] + salt_calc['deductible_amount'] + 15000  # + other deductions
    decision = db.should_itemize(itemized_total, filing_status, age_65_or_older=1)
    print(f"\nRecommendation: {decision['recommendation'].upper()}")
    print(f"Standard: ${decision['standard_deduction']:,}")
    print(f"Itemized: ${decision['itemized_total']:,.2f}")
    
    # Export summary
    db.export_to_csv()
    print(f"\nSummary exported to tax_deductions_summary.csv")
    
    # Generate full report
    with open("tax_deductions_report.txt", "w") as f:
        f.write(db.generate_summary_report())
    print("Full report saved to tax_deductions_report.txt")

if __name__ == "__main__":
    main()