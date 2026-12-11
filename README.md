# Capitol Watch

A civic-research dashboard for publicly reported financial disclosures and historical market prices.

**Live dashboard:** https://capitol-watch.capitol-watch.workers.dev

## Current deployment

The Cloudflare Worker serves the dashboard, historical price chart, and House filing index. Cloudflare D1 stores filing metadata.

- Interactive Plotly stock chart with hover date/time, price, and volume.
- Historical market prices from Yahoo Finance (availability and rate limits can change).
- House Clerk Periodic Transaction Report (PTR) filing-index collection, scheduled every six hours.
- Original House Clerk PDF links retained for each filing.
- Filing-index records are deduplicated by the Clerk's document ID.

## Automated collection scope and limitations

The scheduled collector currently scans the official House Clerk yearly ZIP indexes for the current year and the prior two years. It imports records marked as Periodic Transaction Reports (PTRs), including filer name, state/district, filing date, document ID, and official PDF URL.

**This first collection stage discovers PTR filings; it does not yet extract the stock-by-stock transaction rows from each PDF.** The dashboard labels these as filings rather than completed trade records. E-filed PDFs can contain selectable text; paper scans may require OCR and human review. No ticker, transaction date, trade direction, or amount is invented from an index row.

Senate eFD reports require a separate workflow and acceptance of the Senate public-access terms. Executive-branch disclosure availability varies: OGE posts some senior officials' reports, while many others must be requested from the employing agency using the applicable public-access process. Therefore this deployment is not yet comprehensive across all branches.

## Run locally (Python prototype)

Requires Python 3.11+.

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

## Data interpretation

Market chart values are market prices for the selected bar, not an official's actual execution price. A filing date is not the same as a transaction date or execution time. Disclosed amounts are ranges and must remain ranges. A filing is not proof of wrongdoing or a conflict of interest.

## Official sources

- House Clerk public disclosure index: https://disclosures-clerk.house.gov/
- House financial disclosure guidance: https://ethics.house.gov/financial-disclosure/
- Senate public disclosure information: https://www.senate.gov/legislative/Public_Disclosure/financial-disclosure.htm
- OGE public disclosure resources: https://www.oge.gov/web/OGE.nsf/publicresources_disclosure-faq

## Disclaimer

For civic research and transparency. Public disclosures can be incomplete, delayed, amended, or ambiguous. Capitol Watch does not determine whether any law was violated and does not provide investment recommendations.
