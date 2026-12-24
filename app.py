import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime

st.set_page_config(page_title="NSE Moving Average Scanner", page_icon="📈", layout="wide")
DATA = Path(__file__).parent / "data" / "scanner_results.csv"
META = Path(__file__).parent / "data" / "last_updated.txt"

st.title("NSE Moving Average Scanner")
st.caption("Daily end-of-day screening · NSE-listed equity universe · Free-data prototype")

if not DATA.exists():
    st.warning("No scan results yet. Run the GitHub Actions workflow once, or run `python update_data.py` locally.")
    st.stop()

try:
    df = pd.read_csv(DATA)
except Exception as e:
    st.error(f"Could not read scan results: {e}")
    st.stop()

if df.empty:
    st.info("No stocks currently meet all four moving-average conditions.")
    st.stop()

updated = META.read_text().strip() if META.exists() else "Not recorded"
st.caption(f"Last successful data update: {updated} · Source: Yahoo Finance via yfinance (unofficial)")

c1, c2, c3 = st.columns(3)
c1.metric("Stocks passing all filters", f"{len(df):,}")
c2.metric("Universe scanned", f"{df['Symbol'].nunique():,}" if 'Symbol' in df else "—")
c3.metric("Timeframe", "Daily")

st.subheader("Screening rules")
st.write("Latest daily close is above each of SMA 30, SMA 50, SMA 150 and SMA 200.")

query = st.text_input("Search symbol or company", placeholder="e.g. RELIANCE")
if query:
    df = df[df.apply(lambda r: query.lower() in str(r.get('Symbol','')).lower() or query.lower() in str(r.get('Company','')).lower(), axis=1)]

sort_by = st.selectbox("Sort results", ["% above SMA 200", "Symbol", "Close"], index=0)
if sort_by == "% above SMA 200":
    df = df.sort_values("Above SMA 200 (%)", ascending=False)
elif sort_by == "Close":
    df = df.sort_values("Close", ascending=False)
else:
    df = df.sort_values("Symbol")

show_cols = [c for c in ["Symbol", "Company", "Close", "SMA 30", "SMA 50", "SMA 150", "SMA 200", "Above SMA 200 (%)"] if c in df.columns]
st.dataframe(df[show_cols].round(2), use_container_width=True, hide_index=True)
st.download_button("Download results as CSV", df[show_cols].to_csv(index=False).encode("utf-8"), "nse_ma_scan_results.csv", "text/csv")
st.caption("Data may be delayed, incomplete or unavailable. This is a screening tool, not investment advice or a buy/sell recommendation.")
