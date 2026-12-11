import csv
import io
import os
import re
from pathlib import Path

import yfinance as yf
from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, UploadFile
from fastapi.responses import HTMLResponse
from app.db import count_transactions, init_db, insert_transaction, list_transactions

app = FastAPI(title="Capitol Watch", version="0.2.0")

@app.on_event("startup")
def startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return (Path(__file__).parent / "static" / "index.html").read_text(encoding="utf-8")

@app.get("/api/health")
def health():
    return {"status": "ok", "records": count_transactions()}

@app.get("/api/transactions")
def transactions(search: str | None = Query(None, max_length=120), office: str | None = Query(None, max_length=120), ticker: str | None = Query(None, max_length=16), limit: int = Query(100, ge=1, le=500)):
    items = list_transactions(search, office, ticker, limit)
    return {"count": len(items), "items": items}

@app.get("/api/price-history")
def price_history(ticker: str = Query(..., min_length=1, max_length=16), period: str = Query("1y", pattern="^(1mo|3mo|6mo|1y|2y|5y|max)$"), interval: str = Query("1d", pattern="^(5m|15m|30m|60m|1d|1wk|1mo)$")):
    symbol = ticker.strip().upper()
    if not re.fullmatch(r"[A-Z0-9.^=_-]{1,16}", symbol):
        raise HTTPException(status_code=400, detail="Invalid ticker symbol")
    if interval in {"5m", "15m", "30m", "60m"} and period not in {"1mo", "3mo", "6mo"}:
        raise HTTPException(status_code=400, detail="Intraday intervals require a 1mo, 3mo, or 6mo range")
    try:
        frame = yf.Ticker(symbol).history(period=period, interval=interval, auto_adjust=False, actions=False)
        if frame.empty:
            raise HTTPException(status_code=404, detail="No market history returned for this ticker and range")
        points = []
        for stamp, row in frame.iterrows():
            close = row.get("Close")
            if close is None or close != close:
                continue
            points.append({"time": stamp.isoformat(), "timestamp": int(stamp.timestamp()), "close": float(close), "volume": int(row.get("Volume", 0) or 0)})
        return {"ticker": symbol, "period": period, "interval": interval, "provider": "Yahoo Finance via yfinance", "points": points}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Market data provider unavailable: " + str(exc)[:160]) from exc

def check_import_token(authorization: str | None = Header(None)):
    expected = os.getenv("CAPITOL_WATCH_IMPORT_TOKEN")
    if expected and authorization != "Bearer " + expected:
        raise HTTPException(status_code=401, detail="Invalid import token")

@app.post("/api/import", dependencies=[Depends(check_import_token)])
async def import_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Upload a CSV file")
    raw = await file.read()
    if len(raw) > 5_000_000:
        raise HTTPException(status_code=413, detail="CSV must be 5 MB or smaller")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        required = {"official_name", "office", "asset", "transaction_type", "source_name", "source_url"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("Missing required CSV columns")
        inserted = 0
        for row in reader:
            for key in ("amount_min", "amount_max"):
                row[key] = float(row[key]) if row.get(key, "").strip() else None
            for key in ("ticker", "transaction_date", "disclosure_date", "amount_display", "owner", "source_document_id", "notes"):
                row[key] = row.get(key) or None
            if not row.get("source_url", "").startswith(("https://", "http://")):
                raise ValueError("Every source_url must be an http(s) URL")
            inserted += int(insert_transaction(row))
        return {"inserted": inserted, "message": "Duplicate rows were skipped."}
    except (UnicodeDecodeError, csv.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
