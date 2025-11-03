-- Tax Deductions Database Schema
-- Designed for PostgreSQL but compatible with SQLite

CREATE TABLE IF NOT EXISTS tax_years (
    id SERIAL PRIMARY KEY,
    year INTEGER NOT NULL UNIQUE,
    description TEXT,
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS jurisdictions (
    id SERIAL PRIMARY KEY,
    code VARCHAR(10) NOT NULL UNIQUE, -- 'federal', 'ga', 'ca', etc.
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS deduction_categories (
    id SERIAL PRIMARY KEY,
    code VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    sort_order INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS deductions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code VARCHAR(100) NOT NULL,
    name VARCHAR(300) NOT NULL,
    description TEXT,
    category_id INTEGER REFERENCES deduction_categories(id),
    tax_year INTEGER REFERENCES tax_years(year),
    jurisdiction_id INTEGER REFERENCES jurisdictions(id),
    
    -- JSON Logic fields
    eligibility_logic JSONB NOT NULL DEFAULT 'true',
    formula JSONB NOT NULL DEFAULT '0',
    
    -- Metadata
    citation TEXT,
    limitations JSONB DEFAULT '[]',
    examples JSONB DEFAULT '[]',
    
    -- Versioning
    version INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Audit fields
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100),
    
    UNIQUE(code, tax_year, jurisdiction_id)
);

CREATE TABLE IF NOT EXISTS tax_parameters (
    id SERIAL PRIMARY KEY,
    tax_year INTEGER REFERENCES tax_years(year),
    jurisdiction_id INTEGER REFERENCES jurisdictions(id),
    parameter_name VARCHAR(100) NOT NULL,
    parameter_value JSONB NOT NULL,
    description TEXT,
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(tax_year, jurisdiction_id, parameter_name)
);

-- Taxpayer evaluation results (for caching and audit)
CREATE TABLE IF NOT EXISTS evaluations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    taxpayer_id VARCHAR(100),
    tax_year INTEGER,
    filing_status VARCHAR(50),
    agi DECIMAL(15,2),
    
    -- Input data (hashed for privacy)
    input_data_hash VARCHAR(64),
    
    -- Results
    standard_deduction DECIMAL(10,2),
    total_itemized DECIMAL(10,2),
    recommendation VARCHAR(20), -- 'standard' or 'itemize'
    tax_benefit DECIMAL(10,2),
    
    -- Eligible deductions (JSON array of deduction results)
    eligible_deductions JSONB DEFAULT '[]',
    ineligible_deductions JSONB DEFAULT '[]',
    
    evaluation_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_evaluations_taxpayer (taxpayer_id),
    INDEX idx_evaluations_tax_year (tax_year)
);

-- Insert initial data
INSERT INTO tax_years (year, description, is_active) VALUES 
(2024, 'Tax Year 2024', TRUE),
(2025, 'Tax Year 2025', TRUE);

INSERT INTO jurisdictions (code, name, description) VALUES 
('federal', 'Federal (IRS)', 'United States Internal Revenue Service'),
('ga', 'Georgia', 'Georgia Department of Revenue'),
('ca', 'California', 'California Franchise Tax Board'),
('ny', 'New York', 'New York State Department of Taxation and Finance');

INSERT INTO deduction_categories (code, name, description, sort_order) VALUES 
('standard', 'Standard Deduction', 'Standard deduction amounts by filing status', 1),
('itemized', 'Itemized Deductions', 'Schedule A itemized deductions', 2),
('above_the_line', 'Above-the-Line Deductions', 'Adjustments to income (Schedule 1)', 3),
('business', 'Business Deductions', 'Self-employed and business deductions', 4),
('credits', 'Tax Credits', 'Dollar-for-dollar tax reduction credits', 5);

-- Create indexes for performance
CREATE INDEX idx_deductions_tax_year ON deductions(tax_year);
CREATE INDEX idx_deductions_category ON deductions(category_id);
CREATE INDEX idx_deductions_jurisdiction ON deductions(jurisdiction_id);
CREATE INDEX idx_deductions_active ON deductions(is_active);
CREATE INDEX idx_tax_parameters_lookup ON tax_parameters(tax_year, jurisdiction_id, parameter_name);

-- Views for easier querying
CREATE VIEW v_deductions_with_details AS
SELECT 
    d.id,
    d.code,
    d.name,
    d.description,
    d.tax_year,
    j.code as jurisdiction_code,
    j.name as jurisdiction_name,
    c.code as category_code,
    c.name as category_name,
    d.eligibility_logic,
    d.formula,
    d.citation,
    d.limitations,
    d.examples,
    d.version,
    d.is_active
FROM deductions d
JOIN jurisdictions j ON d.jurisdiction_id = j.id
JOIN deduction_categories c ON d.category_id = c.id
WHERE d.is_active = TRUE;

CREATE VIEW v_current_tax_parameters AS
SELECT 
    tp.tax_year,
    j.code as jurisdiction_code,
    j.name as jurisdiction_name,
    tp.parameter_name,
    tp.parameter_value,
    tp.description
FROM tax_parameters tp
JOIN jurisdictions j ON tp.jurisdiction_id = j.id
WHERE tp.tax_year IN (SELECT year FROM tax_years WHERE is_active = TRUE);