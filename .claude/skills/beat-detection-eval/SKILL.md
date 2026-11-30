---
name: beat-detection-eval
description: "Run, tune and score ECG R-peak and PPG beat detectors (Pan-Tompkins, Hamilton, WQRS, MSPTD, qppg) with EC57 bxb matching and noise-stress sweeps. Use when choosing or changing a beat detector."
metadata:
  id: SK05
  research: "docs 02"
  sources: "S36, S37, S20, S113"
  artefact: "Detector Se/+P report"
---

# Beat Detection Eval (SK05)

## Procedure
1. ECG baselines: Pan-Tompkins (BPF 5–15 Hz → derivative → squaring → 150 ms MWI → adaptive dual thresholds, 200 ms refractory, search-back) reports Se/+P ≈99.3% on MITDB [S36]. Also run Hamilton-Tompkins [S37] and WQRS [S38].
2. PPG baselines: MSPTD and qppg were top performers in Charlton 2022 [S20]. Add the Elgendi two-moving-average detector as the MCU-cheap option [S39].
3. Score with WFDB `bxb` using a **±150 ms** match window [S113]. Report Se and +P per record and gross.
4. Noise stress: NSTDB `em`, `ma`, `bw` at SNR 24, 18, 12, 6, 0, −6 dB [S03]. Plot Se/+P vs SNR.
5. For PPG, evaluate AF segments separately. Detectors degrade in AF.
6. Measure cycles/sample on target, or estimate them.

## Checks
- [ ] Results reported per record (not only gross).
- [ ] Electrode-motion noise results included.
- [ ] AF-specific PPG results included.

## Output
Detector report: table (detector × database × Se/+P), SNR curves, cost per sample and the chosen detector with rationale.

## References
`docs/02` §2.3, §3.3.
