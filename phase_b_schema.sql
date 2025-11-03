-- Phase B Database Schema Extensions
-- Additional tables for QBI, NIIT, AMT, and Depreciation calculations

-- QBI Business Information
CREATE TABLE IF NOT EXISTS qbi_businesses (
    id INTEGER PRIMARY KEY,
    taxpayer_id INTEGER,
    entity_type TEXT CHECK (entity_type IN ('sole_prop', 'partnership', 's_corp')),
    business_name TEXT,
    is_sstb BOOLEAN DEFAULT FALSE,           -- specified service trade or business
    qbi_income REAL DEFAULT 0,               -- net qualified business income (loss negative)
    w2_wages REAL DEFAULT 0,                 -- allocable W-2 wages
    ubia_qualified_property REAL DEFAULT 0,  -- unadjusted basis in qualified property
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Investment Income Details for NIIT
CREATE TABLE IF NOT EXISTS investment_income (
    id INTEGER PRIMARY KEY,
    taxpayer_id INTEGER,
    income_type TEXT CHECK (income_type IN ('interest', 'dividends', 'capital_gains', 'rental_income', 'royalties', 'crypto_gains')),
    amount REAL DEFAULT 0,
    is_passive BOOLEAN DEFAULT TRUE,
    tax_year INTEGER,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- AMT Preference Items and Adjustments
CREATE TABLE IF NOT EXISTS amt_adjustments (
    id INTEGER PRIMARY KEY,
    taxpayer_id INTEGER,
    adjustment_type TEXT CHECK (adjustment_type IN (
        'state_local_tax_deduction',
        'miscellaneous_itemized_deductions', 
        'tax_exempt_interest_private_activity_bonds',
        'depreciation_differences',
        'incentive_stock_options',
        'percentage_depletion'
    )),
    amount REAL DEFAULT 0,
    description TEXT,
    tax_year INTEGER,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Depreciation Assets
CREATE TABLE IF NOT EXISTS depreciation_assets (
    id INTEGER PRIMARY KEY,
    taxpayer_id INTEGER,
    description TEXT NOT NULL,
    cost REAL NOT NULL,
    business_use_pct REAL CHECK (business_use_pct >= 0 AND business_use_pct <= 1),
    class_life TEXT CHECK (class_life IN ('3yr', '5yr', '7yr', '10yr', '15yr', '20yr', '27.5yr', '39yr')),
    placed_in_service DATE NOT NULL,
    method TEXT CHECK (method IN ('macrs_gds', 'macrs_ads', 'straight_line')) DEFAULT 'macrs_gds',
    convention TEXT CHECK (convention IN ('half_year', 'mid_quarter', 'mid_month')) DEFAULT 'half_year',
    sec179_elected REAL DEFAULT 0,
    bonus_elected REAL DEFAULT 0,
    accumulated_depreciation REAL DEFAULT 0,
    is_listed_property BOOLEAN DEFAULT FALSE,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Medicare Wages and Self-Employment
CREATE TABLE IF NOT EXISTS medicare_income (
    id INTEGER PRIMARY KEY,
    taxpayer_id INTEGER,
    income_type TEXT CHECK (income_type IN ('wages', 'self_employment')),
    amount REAL DEFAULT 0,
    employer_withheld_medicare REAL DEFAULT 0,  -- for tracking under/over withholding
    tax_year INTEGER,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Phase B Calculation Results Cache
CREATE TABLE IF NOT EXISTS phase_b_calculations (
    id INTEGER PRIMARY KEY,
    taxpayer_id INTEGER,
    calculation_type TEXT CHECK (calculation_type IN ('qbi', 'niit', 'amt', 'additional_medicare', 'depreciation')),
    result_data TEXT,  -- JSON blob with calculation details
    tax_year INTEGER,
    calculated_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(taxpayer_id, calculation_type, tax_year)
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_qbi_businesses_taxpayer ON qbi_businesses(taxpayer_id);
CREATE INDEX IF NOT EXISTS idx_investment_income_taxpayer ON investment_income(taxpayer_id, tax_year);
CREATE INDEX IF NOT EXISTS idx_amt_adjustments_taxpayer ON amt_adjustments(taxpayer_id, tax_year);
CREATE INDEX IF NOT EXISTS idx_depreciation_assets_taxpayer ON depreciation_assets(taxpayer_id);
CREATE INDEX IF NOT EXISTS idx_medicare_income_taxpayer ON medicare_income(taxpayer_id, tax_year);
CREATE INDEX IF NOT EXISTS idx_phase_b_calculations_taxpayer ON phase_b_calculations(taxpayer_id, tax_year);

-- Sample data for testing Phase B scenarios
INSERT OR REPLACE INTO qbi_businesses (taxpayer_id, entity_type, business_name, is_sstb, qbi_income, w2_wages, ubia_qualified_property) VALUES
(1, 'sole_prop', 'Tech Consulting LLC', FALSE, 150000, 80000, 200000),
(1, 's_corp', 'Medical Practice PC', TRUE, 300000, 180000, 500000);

INSERT OR REPLACE INTO investment_income (taxpayer_id, income_type, amount, is_passive, tax_year) VALUES
(1, 'interest', 12000, TRUE, 2025),
(1, 'dividends', 8000, TRUE, 2025),
(1, 'capital_gains', 45000, TRUE, 2025),
(1, 'crypto_gains', 25000, TRUE, 2025);

INSERT OR REPLACE INTO amt_adjustments (taxpayer_id, adjustment_type, amount, tax_year) VALUES
(1, 'state_local_tax_deduction', 18000, 2025),
(1, 'miscellaneous_itemized_deductions', 5000, 2025);

INSERT OR REPLACE INTO depreciation_assets (taxpayer_id, description, cost, business_use_pct, class_life, placed_in_service) VALUES
(1, 'Office Equipment', 50000, 1.0, '5yr', '2025-01-15'),
(1, 'Company Vehicle', 75000, 0.8, '5yr', '2025-03-01'),
(1, 'Manufacturing Equipment', 250000, 1.0, '7yr', '2025-06-01');

INSERT OR REPLACE INTO medicare_income (taxpayer_id, income_type, amount, tax_year) VALUES
(1, 'wages', 180000, 2025),
(1, 'self_employment', 150000, 2025);