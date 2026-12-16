# Work Instruction WI-COAT-002, Rev B — LFP Cathode Slurry Coating

**Owner:** Process Engineering  **Effective:** 2026-11-01  **Supersedes:** Rev A (2026-07-15)

## 1. Purpose
Standard operating procedure for coating LFP cathode slurry onto aluminum current collector
foil on Coater Line 2. Rev B tightens the operating window based on the DOE completed
2026-10, which identified the speed x oven-temperature interaction as the dominant
driver of coat-weight variation.

## 2. Scope
All production lots of cathode electrode P/N CAT-LFP-21. Does not cover R&D trials.

## 3. Required PPE
Safety glasses, bump cap, nitrile gloves, clean-room suit, N95, safety shoes.

## 4. Pre-Start Checks (per shift)
1. Confirm incoming slurry viscosity is within 4,100 - 4,300 cP at 25 C.
   **If outside this range, HOLD the lot and notify the Process Engineer.**
2. Verify coater tension setpoint is 45 N.
3. Verify oven zone 1-3 setpoints are 124.5 +/- 1.0 C.
4. Run first-article inspection: measure coat weight at 5 cross-web locations.

## 5. Running Parameters (Rev B window)
| Parameter          | Target | LSL   | USL   |
|--------------------|--------|-------|-------|
| Solids %           | 52.0   | 51.6  | 52.4  |
| Coating speed      | 35.5   | 34.5  | 36.5  |
| Oven temperature   | 124.5  | 122.5 | 126.5 |
| **Coat weight**    | 180    | 172   | 188   |

## 6. In-Process Checks
- Measure coat weight every 10 min (minimum 3 cross-web points).
- Log reading in `runs` table (MES form LFP-COAT-RUN).
- If 1 point beyond 3-sigma OR 2 of 3 consecutive beyond 2-sigma, STOP the line and
  escalate per Section 8.

## 7. Rework Procedure
Non-conforming coated web with coat weight between 168 and 172 gsm (light) or 188
and 192 gsm (heavy) may be rerouted to the recoat / overcoat station per
Rework Instruction WI-REW-004. Coat weight outside those bounds is scrap.

## 8. Escalation
1. Technician stops the line and tags the roll "HOLD".
2. Notify Shift Lead within 5 minutes.
3. Shift Lead opens an NCR in MES; Process Engineer dispositions within 1 hour.

## 9. Change History
- **Rev B (2026-11-01):** Tightened solids, speed, oven-temp windows per DOE;
  added incoming-viscosity gate at 4,100 - 4,300 cP.
- **Rev A (2026-07-15):** Initial release.
