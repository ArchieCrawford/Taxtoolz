#!/usr/bin/env python3
"""
Enhanced Tax System Test
Test the complete system with business deductions and tax credits
"""
import json
from complete_tax_system import CompleteTaxSystem

def create_enhanced_test_case():
    """Create test case with business deductions and tax credits"""
    return {
        "taxpayer_id": "enhanced_test_001",
        "filing_status": "married_filing_jointly", 
        "agi": 175000,
        "taxpayer_age_65_or_older": 0,
        "spouse_age_65_or_older": 1,
        "taxpayer_blind": 0,
        "spouse_blind": 0,
        
        # Itemized deductions
        "medical_expenses": 22000,
        "state_income_tax": 9500,
        "local_income_tax": 1200,
        "property_tax": 15000,
        "sales_tax": 2800,
        "mortgage_interest": 18000,
        "mortgage_balance": 650000,
        "charitable_cash": 12000,
        "charitable_property": 3000,
        
        # Above-the-line deductions
        "student_loan_interest": 3500,
        
        # Business deductions (self-employed)
        "is_self_employed": True,
        "business_income": 75000,
        "business_miles": 15000,
        "business_supplies_cost": 5000,
        "business_travel_expenses": 3000,
        "business_phone_internet": 2400,
        "professional_services_cost": 2000,
        "business_insurance_premiums": 1200,
        "business_meal_expenses": 1800,
        "use_standard_mileage": True,
        
        # Tax credits
        "qualifying_children": 2,
        "earned_income": 175000,
        "qualified_education_expenses": 8000,
        "academic_years_completed": 2,
        "investment_income": 2500,
        
        "tax_year": 2025
    }

def calculate_business_deductions(taxpayer_data):
    """Calculate total business deductions"""
    if not taxpayer_data.get("is_self_employed"):
        return 0
    
    business_deductions = 0
    
    # Vehicle expenses (standard mileage)
    if taxpayer_data.get("use_standard_mileage", True):
        mileage_deduction = taxpayer_data.get("business_miles", 0) * 0.70
        business_deductions += mileage_deduction
        print(f"  Vehicle (standard mileage): ${mileage_deduction:,.2f}")
    
    # Other business expenses
    business_expenses = [
        ("Supplies & Equipment", taxpayer_data.get("business_supplies_cost", 0)),
        ("Travel Expenses", taxpayer_data.get("business_travel_expenses", 0)),
        ("Phone & Internet", taxpayer_data.get("business_phone_internet", 0)),
        ("Professional Services", taxpayer_data.get("professional_services_cost", 0)),
        ("Business Insurance", taxpayer_data.get("business_insurance_premiums", 0)),
        ("Business Meals (50%)", taxpayer_data.get("business_meal_expenses", 0) * 0.50)
    ]
    
    for expense_name, amount in business_expenses:
        if amount > 0:
            business_deductions += amount
            print(f"  {expense_name}: ${amount:,.2f}")
    
    return business_deductions

def calculate_tax_credits(taxpayer_data):
    """Calculate total tax credits"""
    total_credits = 0
    filing_status = taxpayer_data.get("filing_status")
    agi = taxpayer_data.get("agi", 0)
    
    print("\nTAX CREDITS CALCULATION")
    print("-" * 25)
    
    # Child Tax Credit
    qualifying_children = taxpayer_data.get("qualifying_children", 0)
    if qualifying_children > 0:
        phaseout_start = 400000 if filing_status == "married_filing_jointly" else 200000
        child_credit = qualifying_children * 2000
        
        if agi > phaseout_start:
            phaseout_amount = max(0, ((agi - phaseout_start) // 1000)) * 50
            child_credit = max(0, child_credit - phaseout_amount)
            print(f"Child Tax Credit: ${child_credit:,.2f} (after phaseout)")
        else:
            print(f"Child Tax Credit: ${child_credit:,.2f}")
        
        total_credits += child_credit
    
    # American Opportunity Credit
    education_expenses = taxpayer_data.get("qualified_education_expenses", 0)
    academic_years = taxpayer_data.get("academic_years_completed", 5)
    
    if education_expenses > 0 and academic_years <= 4:
        phaseout_start = 160000 if filing_status == "married_filing_jointly" else 80000
        phaseout_end = 180000 if filing_status == "married_filing_jointly" else 90000
        
        # Calculate credit: 100% of first $2,000 + 25% of next $2,000
        aoc_credit = min(2000, education_expenses) + (0.25 * max(0, min(4000, education_expenses) - 2000))
        
        if agi > phaseout_start:
            if agi >= phaseout_end:
                aoc_credit = 0
            else:
                phaseout_ratio = (agi - phaseout_start) / (phaseout_end - phaseout_start)
                aoc_credit *= (1 - phaseout_ratio)
        
        if aoc_credit > 0:
            print(f"American Opportunity Credit: ${aoc_credit:,.2f}")
            total_credits += aoc_credit
    
    # Earned Income Tax Credit (simplified)
    earned_income = taxpayer_data.get("earned_income", 0)
    investment_income = taxpayer_data.get("investment_income", 0)
    
    if earned_income > 0 and investment_income < 11600:
        # Simplified EITC calculation
        if qualifying_children == 0 and agi < 18380:
            eitc = min(600, earned_income * 0.0765)
        elif qualifying_children == 1 and agi < 48440:
            eitc = min(4213, earned_income * 0.34)
        elif qualifying_children == 2 and agi < 54884:
            eitc = min(6960, earned_income * 0.40)
        elif qualifying_children >= 3 and agi < 59478:
            eitc = min(7830, earned_income * 0.45)
        else:
            eitc = 0
        
        if eitc > 0:
            print(f"Earned Income Tax Credit: ${eitc:,.2f}")
            total_credits += eitc
    
    return total_credits

def main():
    """Run enhanced system test"""
    print("ENHANCED TAX SYSTEM TEST")
    print("=" * 50)
    print("Testing business deductions and tax credits")
    print()
    
    # Create test case
    taxpayer = create_enhanced_test_case()
    
    print("TAXPAYER PROFILE")
    print("-" * 16)
    print(f"Filing Status: {taxpayer['filing_status'].replace('_', ' ').title()}")
    print(f"AGI: ${taxpayer['agi']:,}")
    print(f"Self-Employed: {taxpayer['is_self_employed']}")
    print(f"Children: {taxpayer['qualifying_children']}")
    print()
    
    # Initialize system
    system = CompleteTaxSystem()
    
    # Calculate standard deduction
    standard_calc = system.calculate_standard_deduction(taxpayer, 2025)
    print("STANDARD DEDUCTION")
    print("-" * 18)
    print(f"Base: ${standard_calc['base_amount']:,}")
    print(f"Additional (age): ${standard_calc['additional_age']:,}")
    print(f"Total: ${standard_calc['total_standard']:,}")
    print()
    
    # Calculate business deductions
    print("BUSINESS DEDUCTIONS (Schedule C)")
    print("-" * 32)
    business_total = calculate_business_deductions(taxpayer)
    print(f"Total business deductions: ${business_total:,.2f}")
    print()
    
    # Calculate itemized deductions
    print("ITEMIZED DEDUCTIONS")
    print("-" * 19)
    
    # Medical
    medical_calc = system.calculate_medical_deduction(
        taxpayer["medical_expenses"], taxpayer["agi"]
    )
    print(f"Medical: ${medical_calc['deductible_amount']:,.2f}")
    
    # SALT
    salt_calc = system.calculate_salt_deduction(
        taxpayer["state_income_tax"], taxpayer["local_income_tax"],
        taxpayer["property_tax"], taxpayer["sales_tax"]
    )
    print(f"SALT: ${salt_calc['deductible_amount']:,.2f}")
    
    # Charitable
    charity_calc = system.calculate_charitable_deduction(
        taxpayer["charitable_cash"], taxpayer["charitable_property"], taxpayer["agi"]
    )
    print(f"Charitable: ${charity_calc['total_deductible']:,.2f}")
    
    # Mortgage
    mortgage_calc = system.calculate_mortgage_interest(
        taxpayer["mortgage_interest"], taxpayer["mortgage_balance"]
    )
    print(f"Mortgage interest: ${mortgage_calc['deductible_amount']:,.2f}")
    
    total_itemized = (medical_calc['deductible_amount'] + 
                     salt_calc['deductible_amount'] + 
                     charity_calc['total_deductible'] + 
                     mortgage_calc['deductible_amount'])
    
    print(f"Total itemized: ${total_itemized:,.2f}")
    print()
    
    # Calculate tax credits
    total_credits = calculate_tax_credits(taxpayer)
    print(f"Total tax credits: ${total_credits:,.2f}")
    print()
    
    # Final recommendation
    print("FINAL ANALYSIS")
    print("-" * 14)
    standard_amount = standard_calc['total_standard']
    
    if total_itemized > standard_amount:
        print("✅ RECOMMENDATION: ITEMIZE DEDUCTIONS")
        deduction_benefit = total_itemized - standard_amount
        print(f"Deduction amount: ${total_itemized:,.2f}")
        print(f"Advantage over standard: ${deduction_benefit:,.2f}")
    else:
        print("✅ RECOMMENDATION: TAKE STANDARD DEDUCTION")
        print(f"Standard deduction: ${standard_amount:,.2f}")
        print(f"Itemized would be: ${total_itemized:,.2f}")
    
    # Estimated tax savings
    estimated_marginal_rate = 0.24  # Assume 24% bracket for this income level
    deduction_savings = max(total_itemized, standard_amount) * estimated_marginal_rate
    credit_savings = total_credits  # Credits are dollar-for-dollar
    business_savings = business_total * estimated_marginal_rate
    
    print()
    print("ESTIMATED TAX IMPACT (24% marginal rate)")
    print("-" * 40)
    print(f"Deduction tax savings: ${deduction_savings:,.2f}")
    print(f"Business deduction savings: ${business_savings:,.2f}")
    print(f"Tax credit savings: ${credit_savings:,.2f}")
    print(f"Total estimated savings: ${deduction_savings + business_savings + credit_savings:,.2f}")

if __name__ == "__main__":
    main()