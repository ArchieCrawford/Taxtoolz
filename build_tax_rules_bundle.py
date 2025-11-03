#!/usr/bin/env python3
"""
Build a complete offline bundle of Federal & Georgia tax-rule PDFs/HTML for Tax Year 2024.

Usage:
  python build_tax_rules_bundle.py

Creates:
  tax_rules_data/
    federal/  (PDFs + README)
    georgia/  (PDFs/HTML + README)
    tax_rules_federal_ga_2024.zip
"""
import os, hashlib, json, zipfile, pathlib, sys, time
from urllib.parse import urlparse

try:
    import requests
except ImportError:
    print("Installing requests...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

MANIFEST = {
  "base_dir": "tax_rules_data",
  "federal": {
    "files": [
      {
        "filename": "IRS_Publication_17_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-pdf/p17.pdf",
        "source": "IRS Publication 17 (2024)"
      },
      {
        "filename": "IRS_Publication_501_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-pdf/p501.pdf",
        "source": "IRS Publication 501 (2024)"
      },
      {
        "filename": "IRS_Schedule_A_Instructions_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-prior/i1040sca--2024.pdf",
        "source": "Instructions for Schedule A (2024)"
      },
      {
        "filename": "IRS_Inflation_Adjustments_2024.pdf",
        "url": "https://www.novoco.com/public-media/documents/irs-revenue-procedure-2023-34-inflation-adjustments-11082023.pdf",
        "source": "Rev. Proc. 2023-34 (official text)"
      },
      {
        "filename": "IRS_Inflation_Adjustments_2025.pdf",
        "url": "https://www.irs.gov/pub/irs-drop/rp-24-40.pdf",
        "source": "Rev. Proc. 2024-40"
      },
      {
        "filename": "IRS_Publication_463_2024.html",
        "url": "https://www.irs.gov/publications/p463",
        "source": "Publication 463 (2024) \u2013 HTML"
      }
    ],
    "readme": "README.md"
  },
  "georgia": {
    "files": [
      {
        "filename": "GA_Standard_Deductions_2024.html",
        "url": "https://dor.georgia.gov/georgia-standard-deductions-increases",
        "source": "Georgia DOR \u2013 Standard Deductions Increases (2024)"
      },
      {
        "filename": "GA_Income_Tax_Form_500_2024.pdf",
        "url": "https://dor.georgia.gov/document/form/2024-500-individual-income-tax-return/download",
        "source": "Georgia Form 500 (2024)"
      },
      {
        "filename": "GA_Tax_Credits_2024.html",
        "url": "https://dor.georgia.gov/taxes/tax-credits",
        "source": "Georgia DOR \u2013 Tax Credits"
      }
    ],
    "readme": "README.md"
  }
}

FEDERAL_README = """# Federal (IRS) – Tax Year 2024

This folder contains official references you can cite in your app.
- Publication 17 (2024): overall individual guidance.
- Publication 501 (2024): dependents, standard deduction, filing.
- Instructions for Schedule A (2024): itemized deductions.
- Rev. Proc. 2023-34: inflation-adjusted items for 2024.
- Rev. Proc. 2024-40: inflation-adjusted items for 2025 (context for future).
- Publication 463 (2024): travel, gift, and car expenses (HTML).

Verify the latest versions at IRS.gov before publishing numbers.
"""

GEORGIA_README = """# Georgia (DOR) – Tax Year 2024

This folder contains official Georgia Department of Revenue references.
- 2024 Standard Deductions increases (HTML page).
- 2024 Form 500 (PDF).
- State tax credits overview (HTML).

Always cross-check the current IT-511 instruction booklet for details/changes.
"""

def sha256sum(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def safe_get(url, dest_path, retries=3, timeout=60):
    for attempt in range(1, retries+1):
        try:
            r = requests.get(url, timeout=timeout, allow_redirects=True)
            r.raise_for_status()
            with open(dest_path, "wb") as f:
                f.write(r.content)
            return True, None
        except Exception as e:
            if attempt == retries:
                return False, str(e)
            time.sleep(1.5 * attempt)

def main():
    base_dir = MANIFEST["base_dir"]
    os.makedirs(base_dir, exist_ok=True)

    results = {"downloaded": [], "errors": []}

    # Federal
    fed_dir = os.path.join(base_dir, "federal")
    os.makedirs(fed_dir, exist_ok=True)
    for item in MANIFEST["federal"]["files"]:
        dest = os.path.join(fed_dir, item["filename"])
        ok, err = safe_get(item["url"], dest)
        if ok:
            results["downloaded"].append({
                "path": dest, "url": item["url"], "sha256": sha256sum(dest)
            })
        else:
            results["errors"].append({"url": item["url"], "error": err})

    with open(os.path.join(fed_dir, MANIFEST["federal"]["readme"]), "w", encoding="utf-8") as f:
        f.write(FEDERAL_README)

    # Georgia
    ga_dir = os.path.join(base_dir, "georgia")
    os.makedirs(ga_dir, exist_ok=True)
    for item in MANIFEST["georgia"]["files"]:
        dest = os.path.join(ga_dir, item["filename"])
        ok, err = safe_get(item["url"], dest)
        if ok:
            results["downloaded"].append({
                "path": dest, "url": item["url"], "sha256": sha256sum(dest)
            })
        else:
            results["errors"].append({"url": item["url"], "error": err})

    with open(os.path.join(ga_dir, MANIFEST["georgia"]["readme"]), "w", encoding="utf-8") as f:
        f.write(GEORGIA_README)

    # Write manifest + results
    with open(os.path.join(base_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(MANIFEST, f, indent=2)
    with open(os.path.join(base_dir, "download_report.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Zip it
    zip_path = "tax_rules_federal_ga_2024.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(base_dir):
            for name in files:
                full = os.path.join(root, name)
                arc = os.path.relpath(full, base_dir)
                zf.write(full, arcname=os.path.join("tax_rules_data", arc))

    # Print summary
    print("Bundle created:", zip_path)
    print("Downloaded:", len(results["downloaded"]), "files")
    if results["errors"]:
        print("Errors:")
        for e in results["errors"]:
            print(" -", e["url"], "=>", e["error"])
    else:
        print("No download errors.")

if __name__ == "__main__":
    main()
