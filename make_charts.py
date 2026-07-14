import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

with open("cape_results.json") as f:
    R = json.load(f)

pairs = R["raw_pairs"]
capes = [p["cape"] for p in pairs]
rets = [p["forward_10yr_return_pct"] for p in pairs]

slope = R["full_sample"]["ols_slope"] * 100  # to pct
intercept = R["full_sample"]["ols_intercept"] * 100

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 11,
    "axes.edgecolor": "#33302A", "axes.labelcolor": "#1F1B16",
    "text.color": "#1F1B16", "xtick.color": "#33302A", "ytick.color": "#33302A",
    "axes.facecolor": "#FBF9F4", "figure.facecolor": "#FBF9F4",
})

# --- Scatter plot with OLS line ---
fig, ax = plt.subplots(figsize=(9, 5.5), dpi=150)
ax.scatter(capes, rets, s=10, alpha=0.35, color="#2C6E63", edgecolors="none")
xs = [min(capes), max(capes)]
ax.plot(xs, [slope * x + intercept for x in xs], color="#9C3B2C", linewidth=2.2,
        label=f"OLS fit (r = {R['full_sample']['pearson_r']:.3f}, R\u00b2 = {R['full_sample']['r_squared']:.3f})")
ax.axhline(0, color="#88816F", linewidth=0.8, linestyle=":")
ax.set_xlabel("CAPE ratio (Shiller P/E10) at start month")
ax.set_ylabel("Forward 10-year annualized real return (%)")
ax.set_title("Does the CAPE ratio predict the next decade's real returns?\n"
              "S&P 500, monthly, 1881\u20132013 start months (n=1,593), price return only", fontsize=12)
ax.legend(loc="upper right", frameon=False)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
plt.tight_layout()
plt.savefig("cape_scatter.png", facecolor="#FBF9F4")
plt.close()

# --- Quintile bar chart ---
q = R["quintiles"]
labels = [f"Q{d['quintile']}\nCAPE {d['cape_range'][0]:.0f}\u2013{d['cape_range'][1]:.0f}" for d in q]
vals = [d["avg_forward_10yr_return"] for d in q]
colors = ["#2C6E63", "#4C8A7C", "#AD7C2E", "#B8874A", "#9C3B2C"]

fig, ax = plt.subplots(figsize=(8, 5), dpi=150)
bars = ax.bar(labels, vals, color=colors, width=0.6)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width()/2, v + (0.1 if v >= 0 else -0.25), f"{v}%",
            ha="center", fontsize=10, fontweight="bold")
ax.set_ylabel("Avg. forward 10-year annualized real return (%)")
ax.set_title("Cheap markets outperformed expensive ones, on average\n"
              "S&P 500 forward 10-year real returns by starting CAPE quintile", fontsize=12)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.axhline(0, color="#33302A", linewidth=0.8)
plt.tight_layout()
plt.savefig("cape_quintiles.png", facecolor="#FBF9F4")
plt.close()

print("Saved cape_scatter.png and cape_quintiles.png")
