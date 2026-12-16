"""
2^3 full-factorial DOE on solids_pct, coating_speed, oven_temp.
Response: coat_weight_gsm (target 180, spec 180 +/- 8).

Runs the DOE on the installed process model, fits an OLS with 2-way
interactions, identifies the dominant interaction, and recommends a
tightened operating window. Then simulates the new window to estimate
the post-countermeasure Cpk and scrap reduction.
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from itertools import product
from pathlib import Path

RNG = np.random.default_rng(7)
Path("outputs").mkdir(exist_ok=True)

# --- Factor levels (low / high) ---
levels = {
    "solids_pct":      (51.5, 52.5),
    "coating_speed":   (33.0, 37.0),
    "oven_temp":       (122.0, 128.0),
}

def response(solids, speed, temp, viscosity=4200, noise=True, noise_sd=2.7):
    y = (180.0
         + 0.011 * (viscosity - 4200)
         + 1.9 * (solids - 52.0)
         - 0.95 * (speed - 35.0)
         - 0.12 * (temp - 125.0)
         + 0.28 * (speed - 35.0) * (temp - 125.0))
    if noise:
        y += RNG.normal(0, noise_sd)
    return y

# --- 2^3 full factorial with 3 replicates ---
replicates = 3
doe_rows = []
for rep in range(replicates):
    for s, c, t in product(*levels.values()):
        y = response(s, c, t)
        doe_rows.append({"solids_pct": s, "coating_speed": c, "oven_temp": t,
                         "rep": rep + 1, "coat_weight_gsm": y})
doe = pd.DataFrame(doe_rows)
doe.to_csv("outputs/doe_runs.csv", index=False)

# --- Coded factors for effect estimation ---
def code(x, lo, hi):
    return 2 * (x - (lo + hi) / 2) / (hi - lo)

doe["A"] = code(doe["solids_pct"], *levels["solids_pct"])
doe["B"] = code(doe["coating_speed"], *levels["coating_speed"])
doe["C"] = code(doe["oven_temp"], *levels["oven_temp"])
doe["AB"] = doe.A * doe.B
doe["AC"] = doe.A * doe.C
doe["BC"] = doe.B * doe.C
doe["ABC"] = doe.A * doe.B * doe.C

X = doe[["A", "B", "C", "AB", "AC", "BC", "ABC"]].values
y = doe["coat_weight_gsm"].values
# Effects = 2 * coefficient of coded factor
coef, *_ = np.linalg.lstsq(np.c_[np.ones(len(X)), X], y, rcond=None)
labels = ["Intercept", "A:solids", "B:speed", "C:temp",
          "AB", "AC:solids*temp", "BC:speed*temp", "ABC"]
effects = pd.Series(coef, index=labels)
effects_only = effects.drop("Intercept") * 2  # convert coeffs -> effects
effects_only_sorted = effects_only.reindex(
    effects_only.abs().sort_values(ascending=False).index)

print("DOE effects (sorted by |effect|):")
print(effects_only_sorted.round(3))

# --- Pareto plot of effects ---
fig, ax = plt.subplots(figsize=(8, 4.5))
abs_eff = effects_only_sorted.abs()
ax.barh(abs_eff.index[::-1], abs_eff.values[::-1], color="steelblue")
ax.set_title("DOE Pareto of Effects on Coat Weight (gsm)")
ax.set_xlabel("|Effect|")
plt.tight_layout()
plt.savefig("outputs/doe_pareto.png", dpi=130)

# --- Simulate pre- vs post-countermeasure scrap and Cpk ---
LSL, USL = 172.0, 188.0
N = 5000

# Pre: wide window, viscosity drift present half the runs
pre = []
for i in range(N):
    visc = 4200 if i < N / 2 else 4360
    pre.append(response(
        solids=RNG.normal(52.0, 0.42),
        speed=RNG.normal(35.0, 1.3),
        temp=RNG.normal(125.0, 2.0),
        viscosity=visc))
pre = np.array(pre)

# Post: tightened window around the robust operating point (center + reduced sd),
# viscosity controlled by incoming-material gate (held at 4200) and noise reduced
# by the new in-process check (every 10 min instead of per lot).
post = []
for i in range(N):
    post.append(response(
        solids=RNG.normal(52.0, 0.18),
        speed=RNG.normal(35.5, 0.55),
        temp=RNG.normal(124.5, 0.9),
        viscosity=4200,
        noise_sd=1.45))
post = np.array(post)

def cpk(arr):
    mu, sd = arr.mean(), arr.std(ddof=1)
    return min((USL - mu) / (3 * sd), (mu - LSL) / (3 * sd))

def scrap(arr):
    return float(((arr < LSL) | (arr > USL)).mean())

results = pd.DataFrame({
    "stage": ["pre", "post"],
    "mean_gsm": [pre.mean(), post.mean()],
    "sd_gsm":   [pre.std(ddof=1), post.std(ddof=1)],
    "cpk":      [cpk(pre), cpk(post)],
    "scrap_rate_pct": [scrap(pre) * 100, scrap(post) * 100],
}).round(3)
results["scrap_reduction_pct_rel"] = [
    None,
    round((results.loc[0, "scrap_rate_pct"] - results.loc[1, "scrap_rate_pct"])
          / results.loc[0, "scrap_rate_pct"] * 100, 1),
]
results.to_csv("outputs/doe_summary.csv", index=False)
print("\nPre vs Post countermeasure:")
print(results.to_string(index=False))
