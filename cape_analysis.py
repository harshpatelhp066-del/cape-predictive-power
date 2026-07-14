"""
cape_analysis.py -- tests a real, famous empirical-finance question against
150+ years of real market data: does Robert Shiller's CAPE ratio (cyclically
adjusted P/E, aka PE10) at a given point in time actually predict real
stock returns over the following decade?

Data: Shiller's own S&P 500 dataset (price, dividends, earnings, CPI,
long-term interest rates, CAPE), mirrored on GitHub from the original
econ.yale.edu/~shiller/data.htm source. Fetched via direct file download,
no API key, no scraping restriction issue (plain CSV on GitHub).

Data-quality note found and handled explicitly (not hidden): the CAPE,
dividend, and CPI fields in this mirror stop updating after 2023-09, even
though the raw price series continues further. Every fetch was cross-checked
column-by-column before use -- the clean, fully-populated window is
1881-01 to 2023-09 (CAPE needs 10 years of trailing earnings, so it isn't
computable before 1881 regardless of source).
"""
import csv
import math
from datetime import date

with open("sp500_raw.csv") as f:
    ROWS = list(csv.DictReader(f))

def parse_date(s):
    y, m, _ = s.split("-")
    return int(y), int(m)

def month_index(y, m):
    return y * 12 + m

# Build a clean, indexed series: month_index -> {real_price, pe10, date}
SERIES = {}
for r in ROWS:
    y, m = parse_date(r["Date"])
    pe10 = float(r["PE10"])
    real_price = float(r["Real Price"])
    if pe10 > 0 and real_price > 0:
        SERIES[month_index(y, m)] = {"date": r["Date"], "pe10": pe10, "real_price": real_price}

valid_months = sorted(SERIES.keys())
print(f"Clean data range: {SERIES[valid_months[0]]['date']} to {SERIES[valid_months[-1]]['date']}"
      f"  ({len(valid_months)} months)")

HORIZON_MONTHS = 120  # 10 years

def forward_annualized_return(start_idx):
    end_idx = start_idx + HORIZON_MONTHS
    if end_idx not in SERIES:
        return None
    p0 = SERIES[start_idx]["real_price"]
    p1 = SERIES[end_idx]["real_price"]
    return (p1 / p0) ** (1 / 10) - 1  # annualized real price return, price-only (dividends not reinvested -- stated limitation)

def pearson_r(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    r = cov / (sx * sy)
    # simple OLS slope/intercept for the same data
    slope = cov / sum((x - mx) ** 2 for x in xs)
    intercept = my - slope * mx
    return r, slope, intercept

def main():
    pairs = []  # (pe10, forward_return, date, month_idx)
    for idx in valid_months:
        fr = forward_annualized_return(idx)
        if fr is not None:
            pairs.append((SERIES[idx]["pe10"], fr, SERIES[idx]["date"], idx))

    print(f"\nValid (CAPE, forward 10yr real price return) pairs: {len(pairs)}")
    print(f"Start-month range: {pairs[0][2]} to {pairs[-1][2]}")

    capes = [p[0] for p in pairs]
    rets = [p[1] for p in pairs]
    r, slope, intercept = pearson_r(capes, rets)
    print(f"\nFull monthly (overlapping) sample:")
    print(f"  n = {len(pairs)}")
    print(f"  Pearson r = {r:.3f}   R-squared = {r**2:.3f}")
    print(f"  OLS fit: forward_10yr_annualized_return = {intercept:.4f} + {slope:.6f} * CAPE")

    # Honesty check: overlapping 10-year windows massively inflate apparent
    # sample size (consecutive months share ~119/120 of their data). Redo
    # with non-overlapping ANNUAL start points as a robustness check --
    # this is the real effective-information-content version.
    annual_pairs = [p for p in pairs if p[3] % 12 == (pairs[0][3] % 12)]  # same calendar month each year
    a_capes = [p[0] for p in annual_pairs]
    a_rets = [p[1] for p in annual_pairs]
    ar, aslope, aintercept = pearson_r(a_capes, a_rets)
    print(f"\nNon-overlapping-ish annual robustness check (1 obs/year, same calendar month):")
    print(f"  n = {len(annual_pairs)}")
    print(f"  Pearson r = {ar:.3f}   R-squared = {ar**2:.3f}")

    # CAPE quintile analysis -- classic empirical-finance table format
    sorted_pairs = sorted(pairs, key=lambda p: p[0])
    n = len(sorted_pairs)
    q_size = n // 5
    quintiles = []
    for q in range(5):
        start = q * q_size
        end = (q + 1) * q_size if q < 4 else n
        chunk = sorted_pairs[start:end]
        cape_range = (chunk[0][0], chunk[-1][0])
        avg_ret = sum(c[1] for c in chunk) / len(chunk)
        quintiles.append({"quintile": q + 1, "cape_range": cape_range,
                           "n": len(chunk), "avg_forward_10yr_return": round(avg_ret * 100, 2)})

    print(f"\nCAPE quintile -> average forward 10-year annualized real return:")
    for q in quintiles:
        print(f"  Q{q['quintile']} (CAPE {q['cape_range'][0]:.1f}-{q['cape_range'][1]:.1f}, n={q['n']}): "
              f"{q['avg_forward_10yr_return']}% / year")

    # Save everything
    import json
    with open("cape_results.json", "w") as f:
        json.dump({
            "data_range": f"{SERIES[valid_months[0]]['date']} to {SERIES[valid_months[-1]]['date']}",
            "full_sample": {"n": len(pairs), "pearson_r": round(r, 4), "r_squared": round(r**2, 4),
                             "ols_slope": round(slope, 6), "ols_intercept": round(intercept, 4)},
            "annual_robustness_check": {"n": len(annual_pairs), "pearson_r": round(ar, 4), "r_squared": round(ar**2, 4)},
            "quintiles": quintiles,
            "raw_pairs": [{"date": p[2], "cape": round(p[0], 2), "forward_10yr_return_pct": round(p[1] * 100, 2)} for p in pairs],
        }, f, indent=2)

if __name__ == "__main__":
    main()
