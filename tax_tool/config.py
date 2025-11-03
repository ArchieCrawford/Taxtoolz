"""
Configuration and filesystem helpers for the tax tool package.
"""
from __future__ import annotations

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR

# Default data files colocated with the repository root
CONSOLIDATED_DATA_FILE = DATA_DIR / "consolidated_tax_data.json"
DEDUCTION_RULES_FILE = DATA_DIR / "deduction_rules_library.json"
PHASE_B_RULES_FILE = DATA_DIR / "phase_b_rules_corrected.json"

# SQLite default database location
DATABASE_FILE = DATA_DIR / "tax_deductions.db"

# Flask configuration defaults
DEFAULT_FLASK_CONFIG = {
    "JSON_SORT_KEYS": False,
    "JSONIFY_PRETTYPRINT_REGULAR": False,
}
