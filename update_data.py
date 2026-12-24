"""Build daily NSE moving-average scan results using free, unofficial Yahoo Finance data."""
from pathlib import Path
from datetime import datetime, timezone
import io
import time
import requests
import pandas as pd
import yfinance as yf

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(exist_ok=True)
NSE_LIST_URL = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"


def get_universe():
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(NSE_LIST_URL, headers=headers, timeout=30)
    r.raise_for_status()
    raw = pd.read_csv(io.BytesIO(r.content))
    raw.columns = [str(c).strip() for c in raw.columns]
    symbol_col = "SYMBOL"
    name_col = "NAME OF COMPANY"
    if symbol_col not in raw.columns:
        raise RuntimeError(f"Unexpected NSE symbol-list columns: {list(raw.columns)}")
    # Exclude ETFs, preference shares and non-equity series; retain ordinary EQ series.
    if " SERIES" in raw.columns:
        raw = raw[raw[" SERIES"].astype(str).str.strip().eq("EQ")]
    elif "SERIES" in raw.columns:
        raw = raw[raw["SERIES"].astype(str).str.strip().eq("EQ")]
    raw[symbol_col] = raw[symbol_col].astype(str).str.strip()
    names = dict(zip(raw[symbol_col], raw[name_col].astype(str))) if name_col in raw.columns else {}
    return sorted(set(raw[symbol_col].dropna())), names


def main():
    symbols, names = get_universe()
    tickers = [s + ".NS" for s in symbols]
    frames = []
    # Download in batches to reduce request size and avoid one giant request.
    for start in range(0, len(tickers), 80):
        batch = tickers[start:start + 80]
        try:
            hist = yf.download(batch, period="1y", interval="1d", auto_adjust=True,
                               group_by="ticker", progress=False, threads=True)
        except Exception as exc:
            print(f"Batch {start} failed: {exc}")
            continue
        for ticker in batch:
            try:
                if isinstance(hist.columns, pd.MultiIndex):
                    if ticker not in hist.columns.get_level_values(0):
                        continue
                    close = hist[ticker]["Close"].dropna()
                else:
                    close = hist["Close"].dropna()
                if len(close) < 200:
                    continue
                latest = float(close.iloc[-1])
                mas = {n: float(close.rolling(n).mean().iloc[-1]) for n in (30, 50, 150, 200)}
                if all(latest > value for value in mas.values()):
                    sym = ticker.removesuffix(".NS")
                    frames.append({
                        "Symbol": sym,
                        "Company": names.get(sym, ""),
                        "Close": latest,
                        "SMA 30": mas[30],
                        "SMA 50": mas[50],
                        "SMA 150": mas[150],
                        "SMA 200": mas[200],
                        "Above SMA 200 (%)": (latest / mas[200] - 1) * 100,
                    })
            except Exception as exc:
                print(f"Skipping {ticker}: {exc}")
        time.sleep(1)

    result = pd.DataFrame(frames, columns=["Symbol", "Company", "Close", "SMA 30", "SMA 50", "SMA 150", "SMA 200", "Above SMA 200 (%)"])
    result.to_csv(DATA_DIR / "scanner_results.csv", index=False)
    (DATA_DIR / "last_updated.txt").write_text(datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M %Z"))
    print(f"Saved {len(result)} qualifying symbols from {len(symbols)} NSE EQ symbols")

if __name__ == "__main__":
    main()
