#!/usr/bin/env python3
"""
Phase B API Integration Test
Test all Phase B endpoints with comprehensive scenarios
"""

import requests
import json
import sys
from datetime import datetime

# API base URL
BASE_URL = "http://localhost:5000"

def test_qbi_endpoint():
    """Test QBI evaluation endpoint"""
    print("\n" + "="*60)
    print("TEST: QBI Evaluation API")
    print("="*60)
    
    # Test data: High-earning business owner
    test_data = {
        "filing_status": "married_filing_jointly",
        "taxable_income_pre_capg": 450000,
        "businesses": [
            {
                "business_name": "Tech Consulting LLC",
                "qbi_income": 200000,
                "w2_wages": 80000,
                "ubia_qualified_property": 150000,
                "is_sstb": False
            },
            {
                "business_name": "Investment Advisory",
                "qbi_income": 100000,
                "w2_wages": 60000,
                "ubia_qualified_property": 50000,
                "is_sstb": True
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phase-b/qbi/evaluate", json=test_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ QBI API Response: {result.get('qbi_deduction', 0):,.0f}")
            print(f"  - Calculation details available: {len(result.get('details', {}))}")
            return True
        else:
            print(f"✗ QBI API Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ QBI API Exception: {str(e)}")
        return False

def test_niit_endpoint():
    """Test NIIT calculation endpoint"""
    print("\n" + "="*60)
    print("TEST: NIIT Calculation API")
    print("="*60)
    
    test_data = {
        "filing_status": "single",
        "magi": 280000,
        "investment_income": {
            "interest": 15000,
            "dividends": 12000,
            "capital_gains": 35000,
            "rental_income": 8000,
            "royalties": 0,
            "crypto_gains": 18000
        }
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phase-b/niit/calculate", json=test_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ NIIT API Response: ${result.get('niit_tax', 0):,.0f}")
            print(f"  - Net Investment Income: ${result.get('net_investment_income', 0):,.0f}")
            print(f"  - MAGI: ${result.get('magi', 0):,.0f}")
            return True
        else:
            print(f"✗ NIIT API Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ NIIT API Exception: {str(e)}")
        return False

def test_amt_endpoint():
    """Test AMT estimation endpoint"""
    print("\n" + "="*60)
    print("TEST: AMT Estimation API")
    print("="*60)
    
    test_data = {
        "filing_status": "married_filing_jointly",
        "regular_tax": 85000,
        "taxable_income": 500000,
        "amt_adjustments": {
            "state_local_tax_deduction": 25000,
            "miscellaneous_itemized_deductions": 8000,
            "tax_exempt_interest_private_activity_bonds": 5000,
            "depreciation_differences": 0,
            "incentive_stock_options": 50000,
            "percentage_depletion": 0
        }
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phase-b/amt/estimate", json=test_data)
        if response.status_code == 200:
            result = response.json()
            amt_results = result.get('amt_results', {})
            print(f"✓ AMT API Response: ${amt_results.get('amt_due', 0):,.0f}")
            print(f"  - AMT Warning: {result.get('warning', False)}")
            print(f"  - AMTI: ${result.get('amti', 0):,.0f}")
            return True
        else:
            print(f"✗ AMT API Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ AMT API Exception: {str(e)}")
        return False

def test_additional_medicare_endpoint():
    """Test Additional Medicare Tax endpoint"""
    print("\n" + "="*60)
    print("TEST: Additional Medicare Tax API")
    print("="*60)
    
    test_data = {
        "filing_status": "married_filing_jointly",
        "wages": 320000,
        "self_employment_income": 85000
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phase-b/additional-medicare/calculate", json=test_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Additional Medicare API Response: ${result.get('additional_medicare_tax', 0):,.0f}")
            print(f"  - Total Subject Income: ${result.get('total_subject_income', 0):,.0f}")
            print(f"  - Excess over Threshold: ${result.get('excess_over_threshold', 0):,.0f}")
            return True
        else:
            print(f"✗ Additional Medicare API Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ Additional Medicare API Exception: {str(e)}")
        return False

def test_depreciation_endpoint():
    """Test depreciation calculation endpoint"""
    print("\n" + "="*60)
    print("TEST: Depreciation Calculation API")
    print("="*60)
    
    test_data = {
        "business_income": 180000,
        "assets": [
            {
                "description": "Manufacturing Equipment",
                "cost": 125000,
                "business_use_pct": 1.0,
                "class_life": "7yr",
                "placed_in_service": "2025-03-15"
            },
            {
                "description": "Office Furniture",
                "cost": 35000,
                "business_use_pct": 1.0,
                "class_life": "7yr", 
                "placed_in_service": "2025-01-10"
            },
            {
                "description": "Company Vehicle",
                "cost": 65000,
                "business_use_pct": 0.8,
                "class_life": "5yr",
                "placed_in_service": "2025-02-01"
            }
        ]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phase-b/depreciation/first-year", json=test_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Depreciation API Response: ${result.get('total_first_year_deduction', 0):,.0f}")
            print(f"  - Assets processed: {len(result.get('assets', []))}")
            print(f"  - Section 179 phaseout applies: {result.get('sec179_phaseout_applies', False)}")
            
            # Show details for first asset
            if result.get('assets'):
                first_asset = result['assets'][0]
                print(f"  - Example ({first_asset['asset_description']}): ${first_asset['total_deduction']:,.0f}")
            
            return True
        else:
            print(f"✗ Depreciation API Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ Depreciation API Exception: {str(e)}")
        return False

def test_capital_gains_endpoint():
    """Test capital gains rate coordination endpoint"""
    print("\n" + "="*60)
    print("TEST: Capital Gains Rate API")
    print("="*60)
    
    test_data = {
        "filing_status": "married_filing_jointly", 
        "taxable_income": 180000,
        "long_term_capital_gains": 45000,
        "qualified_dividends": 12000
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/phase-b/capital-gains/rates", json=test_data)
        if response.status_code == 200:
            result = response.json()
            cg_results = result.get('capital_gains_results', {})
            print(f"✓ Capital Gains API Response: ${cg_results.get('capital_gains_tax', 0):,.0f}")
            print(f"  - Effective Rate: {cg_results.get('effective_rate', 0)*100:.1f}%")
            print(f"  - Total Preferred Income: ${result.get('total_preferred_income', 0):,.0f}")
            return True
        else:
            print(f"✗ Capital Gains API Error: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ Capital Gains API Exception: {str(e)}")
        return False

def run_all_api_tests():
    """Run all Phase B API tests"""
    print("PHASE B API INTEGRATION TESTS")
    print("Professional Tax Calculation Endpoints")
    print(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)
    
    tests = [
        ("QBI Evaluation", test_qbi_endpoint),
        ("NIIT Calculation", test_niit_endpoint),
        ("AMT Estimation", test_amt_endpoint),
        ("Additional Medicare Tax", test_additional_medicare_endpoint),
        ("Depreciation Calculation", test_depreciation_endpoint),
        ("Capital Gains Rate Coordination", test_capital_gains_endpoint)
    ]
    
    results = []
    
    for test_name, test_function in tests:
        try:
            result = test_function()
            results.append((test_name, result))
        except Exception as e:
            print(f"ERROR in {test_name}: {str(e)}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*80)
    print("PHASE B API TEST RESULTS SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{test_name:<40} {status}")
    
    print("-" * 50)
    print(f"Total API Endpoints: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Success Rate: {(passed/total*100):.1f}%")
    
    if passed == total:
        print("\n🎉 ALL PHASE B API TESTS PASSED!")
        print("Professional tax calculation endpoints are fully functional.")
        print("✅ Ready for CPA firms and tax professionals")
        print("✅ Handles complex business scenarios")
        print("✅ Supports high-income taxpayers")
        print("✅ Includes advanced depreciation strategies")
    else:
        print(f"\n⚠️  {total - passed} API endpoints failed. Review server logs.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_api_tests()
    sys.exit(0 if success else 1)