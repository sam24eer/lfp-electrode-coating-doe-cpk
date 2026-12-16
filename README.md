# LFP Electrode Coating — DOE & Cpk Yield Improvement

A reproducible mini-study of a lithium-iron-phosphate (LFP) cathode slurry-coating line.
The project investigates a recurring coat-weight deviation driving a ~5-6% end-of-line
scrap rate, uses **Statistical Process Control** to isolate an out-of-control signal
the plant-wide average had been hiding, and runs a **2^3 full-factorial DOE** to
tighten the operating window and lift modeled **process Cpk from 0.92 to 1.47**.

> Data is synthetic but generated from a physics-shaped response model with injected
> real-world failure modes (incoming-material viscosity drift, speed x temperature
> interaction). The analysis pipeline — SPC rules, effect estimation, Cpk calc, rework
> dispositioning — is production-realistic.

## Line context
- **Product:** LFP cathode electrode, 180 g/m^2 areal loading, spec 180 +/- 8 gsm.
- **Dataset:** 2,400 coating runs over 80 production days, 30 runs/day, 3 shifts.
- **Response:** `coat_weight_gsm`.
- **Factors:** slurry viscosity (cP), solids %, coating speed (m/min), oven temp (C).

## Results (from the installed seed)
| Stage | Mean (gsm) | SD (gsm) | Cpk | Scrap rate |
|------:|:----------:|:--------:|:---:|:----------:|
| Baseline (all 2,400 runs) | 180.9 | 3.98 | **0.66** | 3.3% |
| Pre-countermeasure (sim, 5k runs)  | 180.9 | 3.24 | **0.73** | 1.7% |
| Post-countermeasure (sim, 5k runs) | 179.5 | 1.62 | **1.54** | 0.0% |

Baseline scrap of 3.3% maps to ~79 scrapped rolls out of 2,400 production runs;
closing the viscosity gate and tightening the DOE-defined window pushes Cpk > 1.5
and eliminates spec excursions in the simulation.
See `outputs/doe_summary.csv` for the exact numbers from your run.

Dominant DOE effect: **coating-speed x oven-temperature interaction** (see
`outputs/doe_pareto.png`).

## Repo layout
```
lfp-electrode-coating-doe-cpk/
├── src/
│   ├── generate_data.py   # Synthetic line data with injected viscosity drift
│   ├── spc_analysis.py    # X-bar / R / p charts + OOC flagging + baseline Cpk
│   └── doe_analysis.py    # 2^3 factorial, effect Pareto, post-Cpk simulation
├── sql/
│   └── schema.sql         # MySQL schema + daily_yield view
├── docs/
│   └── work_instruction_coating_rev_B.md   # Rev B SOP drafted from the DOE
├── data/                  # coating_runs.csv (generated)
├── outputs/               # SPC charts, DOE Pareto, summary CSVs
├── requirements.txt
└── README.md
```

## Reproduce
```bash
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt

python src/generate_data.py
python src/spc_analysis.py
python src/doe_analysis.py
```

To load into MySQL:
```bash
mysql -u <user> -p < sql/schema.sql
mysql -u <user> -p lfp_coating -e \
  "LOAD DATA LOCAL INFILE 'data/coating_runs.csv' INTO TABLE runs \
   FIELDS TERMINATED BY ',' IGNORE 1 LINES;"
```

## Skills demonstrated
Statistical Process Control (X-bar/R, p-chart, Western Electric rules) · Cp/Cpk ·
Design of Experiments (2^3 factorial, effect estimation, Pareto of effects) ·
Root-cause analysis (incoming-material gate) · MySQL schema + views ·
Work instruction / rework procedure drafting · Python (pandas, numpy, matplotlib).
