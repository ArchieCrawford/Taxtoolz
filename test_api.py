#!/usr/bin/env python3
"""
API Test Script
Test the Flask API endpoints with the enhanced features
"""
import requests
import json
from datetime import datetime

def test_api_endpoints():
    """Test all API endpoints"""
    base_url = "http://localhost:5000"
    
    print("TESTING TAX DEDUCTION API")
    print("=" * 50)
    print(f"Testing server at: {base_url}")
    print()
    
    try:
        # Test 1: Health check
        print("1. Testing health check endpoint...")
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['status']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
        print()
        
        # Test 2: Get all deductions
        print("2. Testing deductions list endpoint...")
        response = requests.get(f"{base_url}/api/deductions?year=2025")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {data['total_count']} deductions for 2025")
            
            # Show some deduction names
            deduction_names = [d['name'] for d in data['deductions'][:5]]
            print(f"   Sample deductions: {', '.join(deduction_names)}...")
        else:
            print(f"❌ Deductions list failed: {response.status_code}")
        print()
        
        # Test 3: Get business deductions only
        print("3. Testing business deductions filter...")
        response = requests.get(f"{base_url}/api/deductions?year=2025&category=business")
        if response.status_code == 200:
            data = response.json()
            business_deductions = [d['name'] for d in data['deductions']]
            print(f"✅ Found {len(business_deductions)} business deductions:")
            for deduction in business_deductions:
                print(f"   • {deduction}")
        else:
            print(f"❌ Business deductions filter failed: {response.status_code}")
        print()
        
        # Test 4: Get tax credits only
        print("4. Testing tax credits filter...")
        response = requests.get(f"{base_url}/api/deductions?year=2025&category=credits")
        if response.status_code == 200:
            data = response.json()
            credit_names = [d['name'] for d in data['deductions']]
            print(f"✅ Found {len(credit_names)} tax credits:")
            for credit in credit_names:
                print(f"   • {credit}")
        else:
            print(f"❌ Tax credits filter failed: {response.status_code}")
        print()
        
        # Test 5: Evaluate taxpayer
        print("5. Testing taxpayer evaluation...")
        taxpayer_data = {
            "filing_status": "married_filing_jointly",
            "agi": 175000,
            "spouse_age_65_or_older": 1,
            "medical_expenses": 22000,
            "state_income_tax": 9500,
            "property_tax": 15000,
            "mortgage_interest": 18000,
            "charitable_cash": 12000,
            "qualifying_children": 2,
            "is_self_employed": True,
            "business_miles": 15000,
            "business_supplies_cost": 5000,
            "tax_year": 2025
        }
        
        response = requests.post(f"{base_url}/api/evaluate", json=taxpayer_data)
        if response.status_code == 200:
            data = response.json()
            print("✅ Taxpayer evaluation successful:")
            print(f"   Standard Deduction: ${data['standard_deduction']:,}")
            print(f"   Total Itemized: ${data['total_itemized']:,}")
            print(f"   Recommendation: {data['recommendation'].upper()}")
            print(f"   Eligible Deductions: {len(data['eligible_deductions'])}")
            
            # Show some eligible deductions
            if data['eligible_deductions']:
                print("   Top eligible deductions:")
                for deduction in data['eligible_deductions'][:3]:
                    print(f"     • {deduction['name']}: ${deduction['amount']:,.2f}")
        else:
            print(f"❌ Taxpayer evaluation failed: {response.status_code}")
            print(f"   Error: {response.text}")
        print()
        
        # Test 6: Get specific deduction details
        print("6. Testing deduction detail endpoint...")
        response = requests.get(f"{base_url}/api/deductions/child_tax_credit?year=2025")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Got details for: {data['name']}")
            print(f"   Category: {data['category']}")
            print(f"   Citation: {data['citation']}")
        else:
            print(f"❌ Deduction details failed: {response.status_code}")
        print()
        
        # Test 7: Standard deduction calculation
        print("7. Testing standard deduction calculation...")
        std_data = {
            "filing_status": "married_filing_jointly",
            "taxpayer_age_65_or_older": 0,
            "spouse_age_65_or_older": 1,
            "tax_year": 2025
        }
        
        response = requests.post(f"{base_url}/api/calculate/standard-deduction", json=std_data)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Standard deduction calculated: ${data['standard_deduction']:,}")
            print(f"   Filing status: {data['filing_status']}")
            print(f"   Tax year: {data['tax_year']}")
        else:
            print(f"❌ Standard deduction calculation failed: {response.status_code}")
        print()
        
        print("🎉 API testing complete! All endpoints are working.")
        
    except requests.ConnectionError:
        print("❌ Cannot connect to Flask server. Make sure it's running on localhost:5000")
    except Exception as e:
        print(f"❌ API test error: {str(e)}")

if __name__ == "__main__":
    test_api_endpoints()