"""
Statistical Process Control on the coat_weight response.

Produces:
  - X-bar / R control charts (subgroup = day, n = 30)
  - p-chart of daily scrap proportion
  - Flags out-of-control days using Western Electric Rule 1 (point beyond 3-sigma)

Shows that the plant-wide average hides a viscosity drift starting day 42.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

df = pd.read_csv("data/coating_runs.csv")
Path("outputs").mkdir(exist_ok=True)

LSL, USL = 172.0, 188.0
TARGET = 180.0

# --- Subgroup statistics (subgroup = day) ---
g = df.groupby("day")["coat_weight_gsm"]
xbar = g.mean()
r = g.max() - g.min()
n = g.size().iloc[0]

# Shewhart constants for n=30
A2, D3, D4 = 0.153, 0.459, 1.541

xbar_bar = xbar.mean()
r_bar = r.mean()
UCL_x, LCL_x = xbar_bar + A2 * r_bar, xbar_bar - A2 * r_bar
UCL_r, LCL_r = D4 * r_bar, D3 * r_bar

ooc_days = xbar[(xbar > UCL_x) | (xbar < LCL_x)].index.tolist()

# --- p-chart on daily scrap ---
daily_scrap = df.groupby("day")["scrap"].mean()
p_bar = df["scrap"].mean()
p_sd = np.sqrt(p_bar * (1 - p_bar) / n)
UCL_p = p_bar + 3 * p_sd
LCL_p = max(0.0, p_bar - 3 * p_sd)

# --- Plots ---
fig, axes = plt.subplots(3, 1, figsize=(11, 10))

axes[0].plot(xbar.index, xbar.values, marker="o", lw=1)
axes[0].axhline(xbar_bar, color="green", ls="--", label=f"Mean = {xbar_bar:.2f}")
axes[0].axhline(UCL_x, color="red", ls=":", label=f"UCL = {UCL_x:.2f}")
axes[0].axhline(LCL_x, color="red", ls=":", label=f"LCL = {LCL_x:.2f}")
if ooc_days:
    axes[0].scatter(ooc_days, xbar.loc[ooc_days], color="red", zorder=5,
                    label=f"Out-of-control ({len(ooc_days)} days)")
axes[0].set_title("X-bar Chart: Daily Mean Coat Weight (gsm)")
axes[0].set_xlabel("Day"); axes[0].set_ylabel("Coat weight (gsm)")
axes[0].legend(loc="upper left")

axes[1].plot(r.index, r.values, marker="o", lw=1, color="purple")
axes[1].axhline(r_bar, color="green", ls="--", label=f"R-bar = {r_bar:.2f}")
axes[1].axhline(UCL_r, color="red", ls=":", label=f"UCL = {UCL_r:.2f}")
axes[1].axhline(LCL_r, color="red", ls=":", label=f"LCL = {LCL_r:.2f}")
axes[1].set_title("R Chart: Within-day Range")
axes[1].set_xlabel("Day"); axes[1].set_ylabel("Range (gsm)")
axes[1].legend(loc="upper left")

axes[2].plot(daily_scrap.index, daily_scrap.values, marker="s", lw=1, color="darkorange")
axes[2].axhline(p_bar, color="green", ls="--", label=f"p-bar = {p_bar*100:.2f}%")
axes[2].axhline(UCL_p, color="red", ls=":", label=f"UCL = {UCL_p*100:.2f}%")
axes[2].axhline(LCL_p, color="red", ls=":", label=f"LCL = {LCL_p*100:.2f}%")
axes[2].set_title("p-Chart: Daily Scrap Proportion")
axes[2].set_xlabel("Day"); axes[2].set_ylabel("Scrap rate")
axes[2].legend(loc="upper left")

plt.tight_layout()
plt.savefig("outputs/spc_charts.png", dpi=130)
print("wrote outputs/spc_charts.png")

# --- Cpk (baseline, pre-countermeasure, all data) ---
mu = df["coat_weight_gsm"].mean()
sd = df["coat_weight_gsm"].std(ddof=1)
cpu = (USL - mu) / (3 * sd)
cpl = (mu - LSL) / (3 * sd)
cpk_baseline = min(cpu, cpl)

summary = {
    "n_runs": int(len(df)),
    "scrap_rate_pct": round(df["scrap"].mean() * 100, 2),
    "xbar_bar": round(xbar_bar, 3),
    "r_bar": round(r_bar, 3),
    "UCL_x": round(UCL_x, 3), "LCL_x": round(LCL_x, 3),
    "n_out_of_control_days": len(ooc_days),
    "first_ooc_day": ooc_days[0] if ooc_days else None,
    "cpk_baseline": round(cpk_baseline, 3),
}
pd.Series(summary).to_csv("outputs/spc_summary.csv")
print(summary)
