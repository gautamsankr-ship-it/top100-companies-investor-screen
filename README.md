# The World's 100 Largest Companies: an Investor's Screen

A Python analysis of the 100 largest listed companies in the world by market capitalisation, written from an investor's point of view. It screens the companies three ways: for **long-term value**, for **expensive growth shares**, and for **short-term trading**, and tests the results against the NASDAQ-100.

**Notebook:** [`top100_investor_screen.ipynb`](top100_investor_screen.ipynb) (outputs and charts are saved in the notebook, so it can be read on GitHub without running anything)

> This is a data-analysis project, not investment advice. The screens describe the past and are not forecasts.

## The questions

| Lens | Question | Screen |
|---|---|---|
| Long-term value | Which large companies are cheap, easy to trade and priced well below their recent high? | P/E below the median, liquidity above the median, ROE above 10%, price at least 20% below its 12-month high |
| Expensive shares | Which companies have the highest P/E ratios, and what is the market paying for? | The ten highest P/E ratios |
| Short-term trading | Which liquid shares move the most? | Liquidity above the median, volatility in the top quarter, ranked by the strongest one-month rise |

The measures are P/E (market cap / net income), liquidity (average daily shares x price), distance below the 12-month high (used as the "lowest price" test, because share prices in different currencies cannot be compared) and annualised volatility. The benchmark is the NASDAQ-100.

## Key findings

* **Technology is 34 of the 100 companies and 46% of their combined market value. 64 are US-listed (77% of the value).** Median P/E is 22.9, and the mean is 88 because of a few extreme values, so the median is the threshold.
* **Value:** 41 companies have a P/E below the median, 16 of those are also liquid, and 13 are also at least 20% below their 12-month high. SoftBank (P/E 6.1), SK hynix (8.9) and Samsung Electronics (12.8) combine the lowest P/E ratios with deep discounts. Four of the 13 are memory-chip makers, and all 13 have fallen over the last three months, so cheap has not meant recovering.
* **Hong Kong data gap:** five of the ten lowest P/E ratios (four Chinese banks and PetroChina) have no average volume in the file, so they cannot pass a liquidity test. That is a data limit, not a valuation result.
* **Expensive:** CrowdStrike (P/E about 4,100) and Palo Alto Networks (about 1,000) lead the ten highest. Their very high multiples come from very small current profit (ROE under 2%), not from large profit. Eight of the ten rose over the year.
* **Trading:** 21 shares are both liquid and highly volatile, and 19 are technology companies. The ten with the strongest months gained between 72% and 154% in their best month, yet 19 of the 21 are down over the last three months, and the median is 58% below its 12-month high.
* **Against the market:** 16 companies are cheap and liquid, and 9 of them beat the NASDAQ-100 (+3.3%). SK hynix, Kioxia and Sandisk appear in all three lenses, which is mostly one industry's year.

![Value screen](images/06_value_screen.png)
![Trading screen](images/07_trading_screen.png)
![Cheap and liquid against the market](images/09_benchmark.png)

## Method

1. Load the S&P Global company report and clean it on a copy: remove repeated columns (each proven identical first), split the name from the exchange ticker, convert text numbers (commas, brackets for negatives, `NM`), and check period-end dates and missing values.
2. Build the measures (P/E with an EPS-based cross-check, liquidity), group the 40 S&P industries into nine sectors, and derive the listing country from the exchange.
3. Join daily Yahoo Finance prices on the ticker with a left, one-to-one join, then calculate volatility, distance from the high and recent returns.
4. Apply the three screens, compare with the NASDAQ-100, and list which companies appear in more than one lens.

## Limitations

The S&P snapshot date is not stated and company statements end on 12 different dates. Currency and units are assumed. Screens use fundamentals from one snapshot with prices from the year before it ends, so this is not a back-test. Sector groups are my own judgement. Yahoo Finance is an unofficial source, one company (International Holding Company) is not available there, and two (SpaceX, CXMT) have a short history. The supplied ticker for Roche (`ROP`) is Roper Technologies' US ticker and is corrected only for the price download.

## Data and reproducing the analysis

The raw data files are **not included** in this repository, because the S&P Global data is licensed and Yahoo Finance's terms restrict redistribution. To run the notebook:

1. Put the S&P Global company report in `data/SPGlobal_Report.csv` (cp1252-encoded CSV with the columns used in the notebook).
2. Run `python download_prices.py` to create `data/yahoo_price_history.csv`. It uses `yfinance` (no account or API key) and requests all symbols in one call; it covers 21 Nov 2025 to 20 Nov 2026.
The notebook reads the saved CSV and never calls Yahoo, so results are reproducible. Yahoo restates adjusted prices when dividends are paid, so a fresh download will differ slightly from the file used here, and the figures in the notebook and README would shift with it.

3. Install the requirements and open the notebook:

```bash
pip install -r requirements.txt
jupyter notebook top100_investor_screen.ipynb
```

## Refreshing the data

1. Open `download_prices.py` and set `START` and `END` to the window you want.
2. Run `python download_prices.py`. It overwrites `data/yahoo_price_history.csv`.
3. Restart the notebook and run all cells.

The S&P Global file has no free API, so replace `data/SPGlobal_Report.csv` with a new export too, or prices and financials will be from different dates. The price window and its chart labels are written in the notebook, and the findings text in the notebook and this README is typed by hand, so edit both after a refresh.

## Files

| File | Purpose |
|---|---|
| `top100_investor_screen.ipynb` | The full analysis, with outputs |
| `download_prices.py` | Downloads the Yahoo Finance price history |
| `images/` | Charts saved by the notebook |
| `requirements.txt` | Python packages |

## Author

**Shankar Gautam** · [LinkedIn](https://www.linkedin.com/in/shankar-gautam-39b270170/)

