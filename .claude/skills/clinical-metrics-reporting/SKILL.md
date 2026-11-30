---
name: clinical-metrics-reporting
description: "Produce standardized clinical performance reports for ECG/PPG algorithms: EC57 beat/episode/duration metrics, false alarms per patient-day, coverage, patient-level bootstrap CIs and calibration. Use for any reported performance number."
metadata:
  id: SK17
  research: "docs 07"
  sources: "S113, S83, S86"
  artefact: "Standardized performance report"
---

# Clinical Metrics Reporting (SK17)

## Procedure
1. Beat level (EC57) [S113]: gross and average Se/+P for V and S (and F), with ±150 ms matching.
2. Episode level (AF, VT): episode Se/+P, **duration** Se/+P, AF-burden error, minimum episode length.
3. Patient level: Se/Sp for "patient has AF ≥ X min".
4. Alarm level: **false alarms per patient-day**, time-to-detection, alarm delay.
5. Coverage: % of wear time analysable (SQI pass).
6. CIs: **patient-level bootstrap** (resample patients; ≥1,000 replicates).
7. Calibration for risk outputs: reliability diagram, ECE. Add decision curves for deterioration scores.
8. Always state the dataset, split manifest hash, precision (INT8 on-target), device and prevalence.
9. Use the reporting checklist that fits: TRIPOD+AI [S83], STARD [S86], DECIDE-AI, CONSORT-AI.

## Checks
- [ ] Per-class, not just overall.
- [ ] On-target quantized results.
- [ ] Coverage and false alarms/day next to sensitivity.
- [ ] CIs from patient-level resampling.

## Output
Performance report with fixed tables: beat, episode, patient, alarm, coverage, subgroups (link to `subgroup-shift-audit`).

## References
`docs/07` §4; `docs/01` §5.
