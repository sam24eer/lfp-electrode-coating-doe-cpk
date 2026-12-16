"""
Generate a realistic LFP cathode slurry-coating dataset.

2,400 coating runs across an 80-day production window on a single coater.
Response: coat_weight_gsm (areal loading, g/m^2).
Factors: slurry_viscosity_cP, solids_pct, coating_speed_mpm, oven_temp_C.
Spec: 180 +/- 8 gsm (process target 180, LSL 172, USL 188).

A viscosity drift is injected on day 42 (incoming slurry batch change)
to create an out-of-control SPC signal that the plant-wide average hides.
"""
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N = 2400
DAYS = 80
RUNS_PER_DAY = N // DAYS  # 30

rows = []
run_id = 0
for day in range(1, DAYS + 1):
    # Viscosity drift starts day 42; new slurry lot is thicker + noisier
    if day < 42:
        visc_mu, visc_sd = 4200, 100
    else:
        visc_mu, visc_sd = 4360, 140

    for r in range(RUNS_PER_DAY):
        run_id += 1
        shift = ["A", "B", "C"][r % 3]

        slurry_viscosity = RNG.normal(visc_mu, visc_sd)
        solids_pct = RNG.normal(52.0, 0.42)          # %
        coating_speed = RNG.normal(35.0, 1.3)        # m/min
        oven_temp = RNG.normal(125.0, 2.0)           # degrees C

        # Physics-ish response model (coefficients fit to hit target scrap)
        coat_weight = (
            180.0
            + 0.011 * (slurry_viscosity - 4200)      # viscosity drives weight up
            + 1.9 * (solids_pct - 52.0)
            - 0.95 * (coating_speed - 35.0)          # faster = thinner
            - 0.12 * (oven_temp - 125.0)
            # Interaction: speed x temp (dominant per DOE)
            + 0.28 * (coating_speed - 35.0) * (oven_temp - 125.0)
            + RNG.normal(0, 2.7)
        )

        rows.append({
            "run_id": run_id,
            "day": day,
            "shift": shift,
            "slurry_viscosity_cP": round(slurry_viscosity, 1),
            "solids_pct": round(solids_pct, 3),
            "coating_speed_mpm": round(coating_speed, 2),
            "oven_temp_C": round(oven_temp, 2),
            "coat_weight_gsm": round(coat_weight, 2),
        })

df = pd.DataFrame(rows)
LSL, USL = 172.0, 188.0
df["in_spec"] = df["coat_weight_gsm"].between(LSL, USL)
df["scrap"] = ~df["in_spec"]

out = "data/coating_runs.csv"
df.to_csv(out, index=False)
print(f"wrote {out}: {len(df)} rows, scrap rate = {df['scrap'].mean()*100:.2f}%")
