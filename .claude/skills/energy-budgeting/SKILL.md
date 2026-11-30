---
name: energy-budgeting
description: "Model and measure energy for ECG/PPG wearables: µJ per inference, average current per subsystem, duty cycles and battery life with derating. Use when choosing hardware, sampling or radio strategy, or before any battery-life claim."
metadata:
  id: SK16
  research: "docs 06"
  sources: "S76, S79"
  artefact: "Energy budget + lifetime estimate"
---

# Energy Budgeting (SK16)

## Procedure
1. List the states: sleep, AFE (ECG ~tens of µA; PPG dominated by LED current), DSP, NN inference, BLE, flash.
2. Inference energy: `E = (MACs / MAC_per_cycle) / f_clk × I_active × V`. Assume ~0.5–1 int8 MAC/cycle on M4 with CMSIS-NN and measure to confirm.
3. Average power: `P_avg = Σ I_i·V·duty_i + I_sleep·V`. Lifetime: `C·V·derate / P_avg`, with derate 0.5–0.7 for temperature, pulse load (coin cells) and ageing.
4. PPG LED: `I_avg ≈ I_pulse × t_pulse × f_s` per LED. Use AGC, the lowest adequate f_s and ACC-gated bursts.
5. Measure on production builds with PPK2/Joulescope/Otii. Sweep the clock to find the energy-optimal point.
6. Reference example: 7-day ECG patch ≈90–110 µA total with event-driven BLE (`docs/06` §5).

## Checks
- [ ] Every assumption has a datasheet or measurement source.
- [ ] Derating applied.
- [ ] Battery-life figure tied to a specific firmware build and duty profile.

## Output
Energy budget table (state × current × duty × contribution), a µJ/inference table and lifetime with derating.

## References
`docs/06` §1–5; [S76, S79].
