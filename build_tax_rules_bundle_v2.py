#!/usr/bin/env python3
import os, json, sys, time, zipfile, hashlib

try:
    import requests
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

MANIFEST = {
  "base_dir": "tax_rules_data",
  "federal": {
    "files": [
      {
        "filename": "IRS_Publication_17_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-pdf/p17.pdf"
      },
      {
        "filename": "IRS_Publication_501_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-pdf/p501.pdf"
      },
      {
        "filename": "IRS_Schedule_A_Instructions_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-prior/i1040sca--2024.pdf"
      },
      {
        "filename": "IRS_Inflation_Adjustments_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-drop/rp-23-34.pdf"
      },
      {
        "filename": "IRS_Inflation_Adjustments_2025.pdf",
        "url": "https://www.irs.gov/pub/irs-drop/rp-24-40.pdf"
      },
      {
        "filename": "IRS_Publication_463_2024.html",
        "url": "https://www.irs.gov/publications/p463"
      },
      {
        "filename": "IRS_Publication_502_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-pdf/p502.pdf"
      },
      {
        "filename": "IRS_Publication_936_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-pdf/p936.pdf"
      },
      {
        "filename": "IRS_Publication_969_2024.html",
        "url": "https://www.irs.gov/publications/p969"
      },
      {
        "filename": "IRS_Notice_2024_08_Standard_Mileage_Rates.pdf",
        "url": "https://www.irs.gov/pub/irs-drop/n-24-08.pdf"
      },
      {
        "filename": "IRS_Notice_2023_75_Retirement_COLA_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-drop/n-23-75.pdf"
      },
      {
        "filename": "IRS_RevProc_2023_23_HSA_2024.pdf",
        "url": "https://www.irs.gov/pub/irs-drop/rp-23-23.pdf"
      },
      {
        "filename": "IRS_Business_Expense_Topics.html",
        "url": "https://www.irs.gov/forms-pubs/guide-to-business-expense-resources"
      }
    ]
  },
  "georgia": {
    "files": [
      {
        "filename": "GA_Standard_Deductions_2024.html",
        "url": "https://dor.georgia.gov/georgia-standard-deductions-increases"
      },
      {
        "filename": "GA_Income_Tax_Form_500_2024.pdf",
        "url": "https://dor.georgia.gov/document/form/2024-500-individual-income-tax-return/download"
      },
      {
        "filename": "GA_Tax_Credits_2024.html",
        "url": "https://dor.georgia.gov/taxes/tax-credits"
      }
    ]
  }
}

def sha256sum(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def get(url, dest, retries=3, timeout=60):
    for attempt in range(1, retries+1):
        try:
            r = requests.get(url, timeout=timeout, allow_redirects=True)
            r.raise_for_status()
            with open(dest, "wb") as f:
                f.write(r.content)
            return True, None
        except Exception as e:
            if attempt == retries:
                return False, str(e)
            time.sleep(1.5 * attempt)

def main():
    base = MANIFEST["base_dir"]
    fed = os.path.join(base, "federal")
    ga = os.path.join(base, "georgia")
    os.makedirs(fed, exist_ok=True)
    os.makedirs(ga, exist_ok=True)

    results = {"downloaded": [], "errors": []}

    for item in MANIFEST["federal"]["files"]:
        dst = os.path.join(fed, item["filename"])
        ok, err = get(item["url"], dst)
        if ok:
            results["downloaded"].append({"path": dst, "url": item["url"], "sha256": sha256sum(dst)})
        else:
            results["errors"].append({"url": item["url"], "error": err})

    for item in MANIFEST["georgia"]["files"]:
        dst = os.path.join(ga, item["filename"])
        ok, err = get(item["url"], dst)
        if ok:
            results["downloaded"].append({"path": dst, "url": item["url"], "sha256": sha256sum(dst)})
        else:
            results["errors"].append({"url": item["url"], "error": err})

    with open(os.path.join(base, "download_report_v2.json"), "w") as f:
        json.dump(results, f, indent=2)

    # re-zip
    zip_path = "tax_rules_federal_ga_2024_v2.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(base):
            for name in files:
                full = os.path.join(root, name)
                arc = os.path.relpath(full, base)
                zf.write(full, arcname=os.path.join("tax_rules_data", arc))
    print("Built", zip_path)

if __name__ == "__main__":
    main()
