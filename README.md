# NSE Moving Average Scanner (free-hosting starter)

A small Streamlit website that lists NSE equity symbols whose latest available daily close is above SMA 30, SMA 50, SMA 150 and SMA 200.

## Data and limitations

- The updater reads the NSE public equity list and requests daily historical prices from Yahoo Finance through `yfinance`.
- Yahoo Finance access through `yfinance` is unofficial. It can be delayed, incomplete, rate-limited, or change without notice. This is not an exchange-certified data feed and should not be used as the sole basis for trading.
- The scheduled GitHub Action runs on weekdays at 18:30 India time. GitHub's schedule can be delayed, and a run can fail. The website shows the last successful update time.
- Only symbols with at least 200 daily observations and available price data can be evaluated. The results file contains qualifying stocks only.

## Publish for free

1. Create a GitHub account and a **public** repository, for example `nse-ma-scanner`.
2. Upload all files and folders from this project to the repository (keep `.github/workflows/daily-scan.yml`).
3. Open **Actions** in the repository, enable workflows if prompted, select **Update NSE daily scan**, and click **Run workflow** once.
4. Wait for the run to finish. It should create `data/scanner_results.csv` and `data/last_updated.txt`.
5. Open Streamlit Community Cloud at https://share.streamlit.io/ and sign in with GitHub.
6. Create an app from your repository, select `app.py` as the main file, and deploy.
7. Your public website URL will be provided by Streamlit. It reads the latest committed scan-results CSV from the repository.

## Run locally

```bash
pip install -r requirements.txt
python update_data.py
streamlit run app.py
```

## Filters

The scan uses the latest available daily close and simple moving averages (SMA):

- Close > SMA 30
- Close > SMA 50
- Close > SMA 150
- Close > SMA 200

This is a technical screening tool, not a buy/sell recommendation.
