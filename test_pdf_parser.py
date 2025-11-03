#!/usr/bin/env python3
"""
Lightweight tests for the W-2 PDF parser utilities.
"""
from tax_tool.services.pdf_parser import W2PDFParser


def test_parse_text_extracts_common_boxes():
    sample_text = """
    Form W-2 Wage and Tax Statement
    Employer identification number (EIN) 12-3456789
    Employer's name, address, and ZIP code
    Example Employer Inc.
    Employee's social security number 123-45-6789
    Wages, tips, other compensation 55,123.45
    Federal income tax withheld 6,543.21
    Social security wages 55,123.45
    Social security tax withheld 3,417.65
    Medicare wages and tips 55,123.45
    Medicare tax withheld 798.29
    State wages, tips, etc 52,000.00
    State income tax 2,500.00
    """

    parser = W2PDFParser()
    parsed = parser.parse_text(sample_text)

    assert parsed["employer_identification_number"] == "12-3456789"
    assert parsed["employee_ssn"] == "123-45-6789"
    assert parsed["employer_name"] == "Example Employer Inc."
    assert parsed["wages"] == 55123.45
    assert parsed["federal_income_tax_withheld"] == 6543.21
    assert parsed["social_security_wages"] == 55123.45
    assert parsed["medicare_wages"] == 55123.45
    assert parsed["social_security_tax_withheld"] == 3417.65
    assert parsed["medicare_tax_withheld"] == 798.29
    assert parsed["state_wages"] == 52000.00
    assert parsed["state_income_tax"] == 2500.00
