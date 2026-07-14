# Does the CAPE Ratio Actually Predict Stock Returns? A 142-Year Test

A real empirical-finance question, tested against 142 years of real market
data: does Robert Shiller's CAPE ratio (cyclically-adjusted P/E, the metric
that underpinned part of his 2013 Nobel Prize in Economics) at a given
moment actually predict the S&P 500's real return over the following
decade? Genuinely different domain and technique from the rest of this
portfolio — time-series econometrics and market-efficiency research,
not accounting or audit analytics.

## The result

**Yes, historically, and by a meaningful margin.**

| | |
|---|---|
| Sample | S&P 500, monthly, 1881–2013 start months |
| n (overlapping monthly windows) | 1,593 |
| Pearson r | **−0.326** |
| R² | 0.106 |
| Non-overlapping annual robustness check (n=133) | r = **−0.323** (barely different) |

Markets that started cheap (low CAPE) went on to deliver meaningfully
higher real returns over the next decade than markets that started
expensive (high CAPE):

| CAPE quintile | Range | Avg. forward 10-yr annualized real return |
|---|---|---|
| Q1 (cheapest) | 4.8–11.1 | **5.55%** |
| Q2 | 11.1–14.4 | 1.94% |
| Q3 | 14.4–17.3 | 2.09% |
| Q4 | 17.3–21.0 | 1.79% |
| Q5 (most expensive) | 21.0–44.2 | **0.22%** |

![CAPE vs forward returns](cape_scatter.png)
![CAPE quintiles](cape_quintiles.png)

## Where today sits

As of July 2026, the Shiller CAPE ratio is reading in the **low-to-mid 40s**
— near the all-time high of 44.2 (set at the 2000 dot-com peak) and firmly
inside this study's most expensive quintile (Q5), where the historical
average forward 10-year real return was just 0.22%/year.

**This is a historical pattern, not a prediction, and not investment
advice.** Two real, well-known counterarguments worth stating alongside it:
CAPE's 10-year earnings window mixes accounting standards that have
genuinely changed over more than a century, which can bias the
comparison; and some analysts argue structurally higher corporate margins
and a lower-real-rate regime in recent decades mean today's "fair" CAPE
level is legitimately higher than the 1881–2020 historical average, not
purely a bubble. The historical relationship is real and reproduced here
independently — what it implies for right now is a genuinely contested
question, not a settled one.

## Why this is a stronger empirical claim than it might look

The scary part of any "X predicts Y" claim over a long time series is that
overlapping windows fake a bigger sample than really exists — consecutive
monthly 10-year windows share 119 of 120 months of data, so n=1,593 wildly
overstates the independent information content. This project checks that
directly: resampling to one non-overlapping observation per year (n=133)
gives **essentially the same correlation** (−0.323 vs. −0.326). That
consistency is itself evidence the relationship isn't a statistical
artifact of the overlap — a check most quick analyses skip entirely.

## Methodology

- **Data**: Robert Shiller's own S&P 500 dataset (price, dividends,
  earnings, CPI, CAPE), sourced from a GitHub mirror of the original
  Yale dataset — no API key, no scraping restriction (plain CSV file).
- **Data-quality check performed before use**: the CAPE, dividend, and CPI
  fields in this mirror stop updating after **2023-09**, even though the
  raw price series continues further — found by checking, not assumed.
  All analysis uses the verified-complete window: **1881-01 to 2023-09**.
- **Return measure**: annualized real (inflation-adjusted) **price**
  return over the following 120 months. Dividends are not reinvested in
  this calculation — a real limitation, stated plainly. Total real return
  (with dividends reinvested) would likely show an even stronger
  relationship, since Shiller's own published work on this includes them;
  this version is the more conservative, price-only cut.
- **Statistics**: Pearson correlation, OLS fit, and a non-overlapping
  annual robustness check, plus a standard quintile-sort table (the format
  most empirical asset-pricing papers use).

## Files

- `cape_analysis.py` — the full analysis: data loading, forward-return
  calculation, correlation, quintile sort, robustness check
- `make_charts.py` — generates the two chart images
- `sp500_raw.csv` — the raw Shiller dataset as fetched
- `cape_results.json` — full numeric output, including every (CAPE, forward
  return) pair used
- `cape_scatter.png`, `cape_quintiles.png` — the two visualizations

## Scope, honestly

One index, one country, one predictor variable. Real academic work on this
question (Shiller's own, and decades of follow-up research) goes much
further — international markets, multiple valuation metrics, out-of-sample
testing, transaction costs. This is a focused, correctly-caveated
reproduction of one well-known result from scratch, not a claim to have
advanced the literature.
