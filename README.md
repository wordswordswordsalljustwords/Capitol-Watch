# Capitol Watch

A civic-research dashboard for publicly reported financial transactions by U.S. government officials.

**Important:** A reported transaction is not evidence of insider trading or wrongdoing. Disclosures generally do not provide an exact execution time or price. Capitol Watch keeps filing data separate from market-price history.

## Features
- Searchable, source-attributed disclosure records.
- Interactive stock-price charts with hover date/time and price.
- Daily, weekly, monthly, and intraday intervals where market-data history supports them.
- Markers for reported transaction dates and trading volume.
- CSV import for normalized public disclosure data.

## Run locally
Requires Python 3.11+.

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs.

## Chart interpretation
Historical bars come from Yahoo Finance via yfinance. Availability, intraday lookback, symbol coverage, and rate limits can change. Hover values show the closing/last price for that market-data bar—not an official's actual execution price. A disclosure marker represents the reported transaction date only, unless a filing explicitly supplies a time.

## CSV import
Required columns: `official_name,office,asset,transaction_type,source_name,source_url`.
Optional columns: `ticker,transaction_date,disclosure_date,amount_min,amount_max,amount_display,owner,source_document_id,notes`.

Use ISO dates (`YYYY-MM-DD`). Preserve the filing's amount range and wording; do not invent an exact amount. Leave ticker blank if the source does not identify one. Keep original source URLs.

## Coverage roadmap
House periodic transaction reports and annual disclosures; Senate reports; OGE public financial disclosure resources; and agency ethics-office disclosures where public release is available. Coverage and publication formats differ. Do not imply complete government-wide coverage.

## Data integrity
- Keep transaction date separate from disclosure date.
- Preserve reported amount ranges and original filings.
- Record owner category when available.
- Preserve amendments as separate source events.
- Mark uncertain extraction for human review.
- Do not label a disclosure proof of a conflict or illegal activity.

## Configuration
- `CAPITOL_WATCH_DB`: SQLite path (default `data/capitol_watch.sqlite3`).
- `CAPITOL_WATCH_IMPORT_TOKEN`: optional bearer token for the CSV import endpoint.

## Disclaimer
For civic research and transparency. Public disclosures can be incomplete, delayed, amended, or ambiguous. The project does not determine whether any law was violated and does not provide investment recommendations.
