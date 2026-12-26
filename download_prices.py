"""Download 12 months of daily prices from Yahoo Finance for the companies in the S&P report.

Usage:  python download_prices.py
Reads:  data/SPGlobal_Report.csv
Writes: data/yahoo_price_history.csv  (Date, ticker, yahoo_symbol, Open, High, Low, Close, Adj Close, Volume)

All symbols are requested together with one yfinance call (no account or API key needed). Yahoo Finance is an
unofficial source: coverage and terms can change, so check its terms before redistributing the data.
"""
from pathlib import Path

import pandas as pd
import yfinance as yf

DATA = Path("data")
START, END = "2025-11-21", "2026-11-20"           # both days included
OUT = DATA / "yahoo_price_history.csv"
FIELDS = ["Open", "High", "Low", "Close", "Adj Close", "Volume"]

# exchange suffix that Yahoo adds to a ticker ("" for the US exchanges)
SUFFIX = {"NASDAQGS": "", "NYSE": "", "TSE": ".T", "SEHK": ".HK", "KOSE": ".KS", "LSE": ".L", "ENXTPA": ".PA",
          "BME": ".MC", "TWSE": ".TW", "XTRA": ".DE", "SWX": ".SW", "ENXTAM": ".AS", "TSX": ".TO", "ASX": ".AX",
          "SHSE": ".SS", "SZSE": ".SZ", "SASE": ".SR", "ADX": ".AE"}

# where the standard translation is wrong, candidates are tried in order
FIXES = {("SWX", "ROP"): ["ROG.SW", "RO.SW"],      # the supplied Roche ticker (ROP) is Roper Technologies' US ticker
         ("ADX", "IHC"): ["IHC.AE", "IHC.AD"]}


def yahoo_symbols(exchange, ticker):
    """Candidate Yahoo symbols for an S&P exchange and ticker, best first."""
    if (exchange, ticker) in FIXES:
        return FIXES[(exchange, ticker)]
    if exchange == "SEHK":
        ticker = ticker.zfill(4)                  # Hong Kong: 939 -> 0939
    if exchange == "KOSE":
        ticker = ticker.lstrip("A")               # Korea: A000660 -> 000660
    if exchange in ("NASDAQ", "NASDAQGS", "NYSE"):
        ticker = ticker.replace(".", "-")         # US share classes: BRK.A -> BRK-A
    return [ticker + SUFFIX[exchange]]


def fetch(symbols):
    """One yfinance call for all symbols; returns {symbol: DataFrame} for the symbols that returned data."""
    raw = yf.download(symbols, start=START, end=(pd.Timestamp(END) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"),
                      auto_adjust=False, group_by="ticker", progress=False, threads=True)
    found = {}
    for s in symbols:
        if s in raw.columns.get_level_values(0):
            frame = raw[s].dropna(subset=["Close"])
            if len(frame):
                found[s] = frame[FIELDS]
    return found


def main():
    sp = pd.read_csv(DATA / "SPGlobal_Report.csv", encoding="cp1252")
    parts = sp["SP_EXCHANGE_TICKER"].str.split(":", n=1, expand=True)
    candidates = {t: yahoo_symbols(e, t) for e, t in zip(parts[0], parts[1])}
    candidates["NASDAQ"] = ["^NDX"]               # NASDAQ-100 benchmark

    # round 1: the first candidate of every company in a single call
    found = fetch([c[0] for c in candidates.values()])
    result = {label: (c[0], found[c[0]]) for label, c in candidates.items() if c[0] in found}

    # round 2: only the companies that failed, with their alternative symbols
    retry = {label: c[1:] for label, c in candidates.items() if label not in result and len(c) > 1}
    if retry:
        found = fetch([s for symbols in retry.values() for s in symbols])
        for label, symbols in retry.items():
            for s in symbols:
                if s in found:
                    result[label] = (s, found[s])
                    break

    missing = sorted(set(candidates) - set(result))
    if missing:
        print("no data for:", missing)
    frames = [f.assign(ticker=label, yahoo_symbol=sym).rename_axis("Date").reset_index()
              for label, (sym, f) in result.items()]
    out = pd.concat(frames)[["Date", "ticker", "yahoo_symbol"] + FIELDS]
    out["Date"] = pd.to_datetime(out["Date"]).dt.tz_localize(None).dt.normalize()
    out.sort_values(["ticker", "Date"]).to_csv(OUT, index=False)
    print(f"saved {len(result)} of {len(candidates)} series to {OUT}")


if __name__ == "__main__":
    main()
