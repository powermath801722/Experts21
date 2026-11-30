---
name: motion-artifact-handling
description: "Suppress or gate motion artifacts in wrist/ambulatory PPG using accelerometer stillness gating, adaptive filtering and spectral tracking. Use for PPG HR, AF or morphology under real-world motion."
metadata:
  id: SK07
  research: "docs 02"
  sources: "S48, S17, S78"
  artefact: "Motion-robust HR/AF front end"
---

# Motion Artifact Handling (SK07)

## Procedure
1. **Gate first, then fix.** For AF/arrhythmia screening, classify only in ACC-quiet windows (the consumer AF studies did this). Report the coverage lost.
2. HR under activity:
   - ACC-referenced NLMS/RLS adaptive filtering (per axis), which is cheap but fails when cadence ≈ HR.
   - Spectral peak tracking with ACC-peak notching (FFT 256–512 points every 2 s via CMSIS-DSP).
   - TROIKA/JOSS-class methods (SPC-2015 MAE ≈2.3 bpm [S48]) as offline references; simplify before using them on MCU.
   - Small CNN/TCN on PPG+ACC (Q-PPG-style [S78]) when the budget allows.
3. Evaluate on SPC-2015 (running) and PPG-DaLiA (daily life, leave-one-subject-out [S17]).
4. Report error **by activity context** (rest, walk, ADL, sleep, exercise).

## Checks
- [ ] Results reported per activity context.
- [ ] Coverage vs accuracy curve for the gating threshold.
- [ ] Subject-disjoint evaluation.

## Output
Motion-handling policy (gate thresholds, filter or model), HR/IBI accuracy by context and coverage figures.

## References
`docs/02` §3.4; `docs/07` §2.3.
