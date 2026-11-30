---
name: sqi-engine
description: "Compute, fuse and threshold ECG/PPG signal-quality indices to gate inference and report analysable coverage. Use when deciding whether a window is classifiable, reducing false alarms, or reporting coverage."
metadata:
  id: SK06
  research: "docs 02, 07"
  sources: "S42, S43, S45, S46"
  artefact: "SQI gate + coverage stats"
---

# Sqi Engine (SK06)

## Procedure
1. ECG SQIs [S42, S43, S44]:
   - bSQI: fraction of beats matched by two detectors within 150 ms over 10 s.
   - kSQI: kurtosis (clean ECG ≫ 5). sSQI: skewness.
   - pSQI: power 5–15 Hz / 5–40 Hz. basSQI: power 0–1 Hz / 0–40 Hz.
   - Template correlation to a running median beat. Flatline, saturation and lead-off flags.
2. PPG SQIs: skewness SQI (best in Elgendi 2016 [S45]), template correlation plus physiological feasibility (Orphanidou [S46]), perfusion index, clipping, ambient light, ACC magnitude.
3. Combine with rules or a tiny classifier (tree/MLP). Choose thresholds on **validation patients**.
4. Define behaviour: gate (no classification), abstain ("unclassifiable"), or down-weight in fusion.
5. Multimodal fusion: ECG/PPG HR agreement for false-alarm suppression (CinC 2015 approach [S21]).
6. Log SQI values with every alarm.

## Checks
- [ ] Coverage (% of wear time passing SQI) reported overall **and per subgroup / activity context**.
- [ ] True VT/VF/asystole episodes not suppressed by gating (count any that are).
- [ ] Thresholds are not tuned on test data.

## Output
SQI specification (definitions, thresholds, logic), coverage statistics and the false-alarm reduction achieved.

## References
`docs/02` §4; `docs/07` §3.
