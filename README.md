# Capitol Watch

A civic-research dashboard for publicly reported financial transactions by U.S. government officials.

**Important:** A reported transaction is not evidence of insider trading or wrongdoing. The project records what a disclosure says and links to its original source.

## First release
- FastAPI service and SQLite storage.
- Source-attributed transaction records.
- CSV import, search filters, and a basic dashboard.
- A source-adapter policy for adding verified official sources.

## Run locally
Requires Python 3.11+.

    python -m venv .venv
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000 and API docs at http://127.0.0.1:8000/docs.

## CSV import
Run: python -m app.import_csv path/to/disclosures.csv

Required columns: official_name, office, asset, transaction_type, source_name, source_url.
Optional columns: ticker, transaction_date, disclosure_date, amount_min, amount_max, amount_display, owner, source_document_id, notes.

Dates should use YYYY-MM-DD. Preserve the filing's amount range and wording; do not invent an exact amount. Leave ticker blank if the source does not identify one. Every record must retain its original source URL.

## Coverage roadmap
1. House periodic transaction reports and annual disclosures.
2. Senate periodic transaction reports and annual disclosures.
3. Executive-branch disclosures published by OGE and agency ethics offices.
4. Other senior-official records where public release is available.

Coverage is not uniform. Filing rules, formats, and public availability differ. The dashboard must not imply complete coverage.

## Data integrity
- Keep transaction date separate from disclosure date.
- Preserve reported amount ranges.
- Record owner category when available.
- Preserve original filings and amendments.
- Mark uncertain extraction for human review.
- Do not label a disclosure proof of a conflict or illegal activity.

## Configuration
CAPITOL_WATCH_DB sets the SQLite path (default data/capitol_watch.sqlite3).
CAPITOL_WATCH_IMPORT_TOKEN optionally protects the CSV import endpoint.

## Disclaimer
For civic research and transparency. Public disclosures can be incomplete, delayed, amended, or ambiguous. Capitol Watch does not determine whether any law was violated and does not provide investment recommendations.
