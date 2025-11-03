# Tax Tool API

This project provides a data-driven tax deduction engine and a Flask API for evaluating deductions, credits, and Phase B calculations (QBI, NIIT, AMT, etc.).

## Project Layout
- `tax_tool/` – application package with the Flask app factory, error handlers, and services.
  - `api/routes.py` – REST endpoints for the core deduction engine.
  - `api/phase_b.py` – advanced calculation endpoints with lightweight JSON-logic support.
  - `services/tax_service.py` – business logic wrapper around the consolidated tax rules.
  - `services/pdf_parser.py` – W-2 PDF extraction helpers.
  - `config.py` – default paths and configuration constants.
- `tax_api_server.py` – development entrypoint that starts the Flask server.
- `phase_b_api.py` – compatibility shim forwarding to the new `tax_tool.api.phase_b` module.
- JSON data files – consolidated rule definitions consumed by the service layer.

## Getting Started
1. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   pip install -r requirements.txt
   ```
2. Launch the API locally:
   ```bash
   python tax_api_server.py
   ```
3. (Optional) Serve the calculator UI from a simple static server:
   ```bash
   python -m http.server 8000
   ```
4. Open the calculator at `http://localhost:8000/tax_calculator.html` (or adjust `window.API_BASE_URL` to point to a different API host if needed).

## Key Endpoints
- `GET /api/deductions?year=2025&category=itemized`
- `GET /api/deductions/<deduction_id>?year=2025`
- `POST /api/evaluate`
- `POST /api/calculate/standard-deduction`
- `GET /api/tax-data/<tax_year>?jurisdiction=federal`
- `POST /api/phase-b/qbi/evaluate`
- `POST /api/phase-b/niit/calculate`
- `POST /api/phase-b/amt/estimate`
- `POST /api/phase-b/additional-medicare/calculate`
- `POST /api/phase-b/depreciation/first-year`
- `POST /api/phase-b/capital-gains/rates`
- `POST /api/w2/parse`

## Error Handling
All endpoints return JSON-formatted errors with a consistent structure:
```json
{
  "error": "validation_error",
  "message": "Missing required fields",
  "details": {
    "fields": ["filing_status", "agi"]
  }
}
```

Unexpected exceptions are logged and surfaced as `service_error` responses with HTTP status `500`.

## Testing Quick Checks
You can run lightweight smoke checks without starting the server:
```bash
python -c "from tax_tool import create_app; app=create_app(); print(app.test_client().get('/').json)"
```

For end-to-end validation, start the server and use the existing scripts:
```bash
python tax_api_server.py &
python test_api.py
python test_phase_b_api.py
python test_pdf_parser.py
```

## Notes
- All configuration paths default to the repository root; override them by passing a custom `TaxDeductionService` into `create_app`.
- The legacy `phase_b_api.py` import path remains available for compatibility with existing tooling.
- W-2 PDF extraction requires the optional dependency `pdfplumber`, already listed in `requirements.txt`.
- The web calculator assumes the API is running at `http://localhost:5000`; override this by defining `window.API_BASE_URL` before loading the page.
