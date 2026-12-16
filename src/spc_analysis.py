"""
Statistical Process Control on the coat_weight response.

  - Phase I: control limits set from a stable baseline (days 1-20).
  - Phase II: X-bar / R charts (subgroup = day, n = 30) monitored against those limits
    with Western Electric Rule 1 (point beyond 3-sigma) and Rule 4 (8 in a row on one
    side of the centerline).
  - p-chart of daily scrap proportion.
  - CUSUM change-point on daily means, then a before/after comparison of coat weight
    and slurry viscosity to test whether incoming viscosity explains the shift.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path
from scipy import stats

df = pd.read_csv("data/coating_runs.csv")
Path("outputs").mkdir(exist_ok=True)

LSL, USL = 172.0, 188.0
PHASE1_DAYS = 20

daily = df.groupby("day").agg(
    xbar=("coat_weight_gsm", "mean"),
    rng=("coat_weight_gsm", lambda s: s.max() - s.min()),
    visc=("slurry_viscosity_cP", "mean"),
    scrap=("scrap", "mean"),
)
n = int(df.groupby("day").size().iloc[0])

# Shewhart constants for n=30
A2, D3, D4 = 0.153, 0.459, 1.541

phase1 = daily.loc[:PHASE1_DAYS]
center = phase1.xbar.mean()
r_bar = phase1.rng.mean()
UCL_x, LCL_x = center + A2 * r_bar, center - A2 * r_bar
UCL_r, LCL_r = D4 * r_bar, D3 * r_bar

# Rule 1: beyond 3-sigma
rule1 = daily.index[(daily.xbar > UCL_x) | (daily.xbar < LCL_x)].tolist()

# Rule 4: 8 consecutive points on the same side of the centerline (flag the 8th onward)
side = np.sign(daily.xbar - center)
run = (side != side.shift()).cumsum()
run_len = side.groupby(run).cumcount() + 1
rule4 = daily.index[run_len >= 8].tolist()

# CUSUM change point: where cumulative deviation from the grand mean turns
dev = daily.xbar - daily.xbar.mean()
cusum = dev.cumsum()
change_day = int(cusum.abs().idxmax()) + 1

before = df[df.day < change_day]
after = df[df.day >= change_day]
t_cw = stats.ttest_ind(after.coat_weight_gsm, before.coat_weight_gsm, equal_var=False)
t_visc = stats.ttest_ind(after.slurry_viscosity_cP, before.slurry_viscosity_cP, equal_var=False)
r_visc, p_r = stats.pearsonr(daily.visc, daily.xbar)

# p-chart on daily scrap
p_bar = df["scrap"].mean()
p_sd = np.sqrt(p_bar * (1 - p_bar) / n)
UCL_p, LCL_p = p_bar + 3 * p_sd, max(0.0, p_bar - 3 * p_sd)

# --- Plots ---
fig, axes = plt.subplots(4, 1, figsize=(11, 13))

ax = axes[0]
ax.plot(daily.index, daily.xbar, marker="o", lw=1)
ax.axhline(center, color="green", ls="--", label=f"Phase I center = {center:.2f}")
ax.axhline(UCL_x, color="red", ls=":", label=f"UCL = {UCL_x:.2f}")
ax.axhline(LCL_x, color="red", ls=":", label=f"LCL = {LCL_x:.2f}")
ax.axhline(df.coat_weight_gsm.mean(), color="gray", ls="-.", lw=1,
           label=f"Plant-wide average = {df.coat_weight_gsm.mean():.2f}")
ax.axvspan(1, PHASE1_DAYS, color="gray", alpha=0.08, label="Phase I (limits)")
ax.axvline(change_day, color="black", ls="--", lw=1, label=f"CUSUM change point: day {change_day}")
if rule1:
    ax.scatter(rule1, daily.xbar.loc[rule1], color="red", zorder=5, label=f"Rule 1 ({len(rule1)} days)")
if rule4:
    ax.scatter(rule4, daily.xbar.loc[rule4], facecolors="none", edgecolors="darkorange",
               s=80, zorder=4, label=f"Rule 4 ({len(rule4)} days)")
ax.set_title("X-bar Chart: Daily Mean Coat Weight (gsm)")
ax.set_xlabel("Day"); ax.set_ylabel("Coat weight (gsm)")
ax.legend(loc="upper left", fontsize=8)

ax = axes[1]
ax.plot(daily.index, daily.rng, marker="o", lw=1, color="purple")
ax.axhline(r_bar, color="green", ls="--", label=f"R-bar = {r_bar:.2f}")
ax.axhline(UCL_r, color="red", ls=":", label=f"UCL = {UCL_r:.2f}")
ax.axhline(LCL_r, color="red", ls=":", label=f"LCL = {LCL_r:.2f}")
ax.set_title("R Chart: Within-day Range")
ax.set_xlabel("Day"); ax.set_ylabel("Range (gsm)")
ax.legend(loc="upper left", fontsize=8)

ax = axes[2]
ax.plot(daily.index, daily.scrap, marker="s", lw=1, color="darkorange")
ax.axhline(p_bar, color="green", ls="--", label=f"p-bar = {p_bar*100:.2f}%")
ax.axhline(UCL_p, color="red", ls=":", label=f"UCL = {UCL_p*100:.2f}%")
ax.axhline(LCL_p, color="red", ls=":", label=f"LCL = {LCL_p*100:.2f}%")
ax.set_title("p-Chart: Daily Scrap Proportion")
ax.set_xlabel("Day"); ax.set_ylabel("Scrap rate")
ax.legend(loc="upper left", fontsize=8)

ax = axes[3]
ax.plot(daily.index, daily.visc, marker="o", lw=1, color="teal")
ax.axvline(change_day, color="black", ls="--", lw=1)
ax.set_title(f"Daily Mean Slurry Viscosity (cP) | correlation with coat weight r = {r_visc:.2f}")
ax.set_xlabel("Day"); ax.set_ylabel("Viscosity (cP)")

plt.tight_layout()
plt.savefig("outputs/spc_charts.png", dpi=130)
print("wrote outputs/spc_charts.png")

# --- Baseline Cpk (all data) ---
mu = df.coat_weight_gsm.mean()
sd = df.coat_weight_gsm.std(ddof=1)
cpk_baseline = min((USL - mu) / (3 * sd), (mu - LSL) / (3 * sd))

summary = {
    "n_runs": len(df),
    "scrap_rate_pct": round(df.scrap.mean() * 100, 2),
    "plant_wide_mean_gsm": round(mu, 2),
    "phase1_center_gsm": round(center, 2),
    "UCL_x": round(UCL_x, 2), "LCL_x": round(LCL_x, 2),
    "rule1_days": " ".join(map(str, rule1)),
    "rule4_days_count": len(rule4),
    "cusum_change_day": change_day,
    "mean_gsm_before": round(before.coat_weight_gsm.mean(), 2),
    "mean_gsm_after": round(after.coat_weight_gsm.mean(), 2),
    "mean_visc_before": round(before.slurry_viscosity_cP.mean(), 0),
    "mean_visc_after": round(after.slurry_viscosity_cP.mean(), 0),
    "welch_p_coat_weight": f"{t_cw.pvalue:.1e}",
    "welch_p_viscosity": f"{t_visc.pvalue:.1e}",
    "daily_visc_vs_weight_r": round(r_visc, 2),
    "cpk_baseline": round(cpk_baseline, 2),
}
pd.Series(summary).to_csv("outputs/spc_summary.csv", header=["value"])
for k, v in summary.items():
    print(f"{k}: {v}")
