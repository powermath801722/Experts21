---
name: subgroup-shift-audit
description: "Audit ECG/PPG model performance across subgroups and domain shifts: objective skin pigmentation, sex, age, BMI, device/lead, activity context, comorbidities, plus post-market drift. Use for fairness claims, labeling, PCCP acceptance criteria or new deployments."
metadata:
  id: SK18
  research: "docs 07"
  sources: "S30, S31, S101"
  artefact: "Subgroup/fairness report"
---

# Subgroup Shift Audit (SK18)

## Procedure
1. Define subgroups up front: sex; age bands; **objective skin pigmentation** (e.g., ITA via spectrophotometry, plus the Monk scale, not Fitzpatrick alone [S101]); BMI; device/lead (MLII vs Lead I vs patch); activity context; pacing, BBB, frequent ectopy.
2. Set minimum n per subgroup. Below it, report "insufficient data" rather than a point estimate.
3. Report Se/Sp/PPV (or MAE) with patient-level CIs and **coverage per subgroup** (SQI gating can hide failures).
4. Interpret against the evidence: SpO₂ bias by pigmentation is established [S30]. Wearable HR error tracked motion more than skin tone [S31]. Test each claim.
5. Domain-shift tests: train on one device or lead and test on another; synthetic lead transforms; activity strata.
6. Post-market drift monitors: input statistics, SQI pass rate, alarm rate, subgroup alarm-rate ratios, with thresholds and owners.

## Checks
- [ ] Every subgroup row has n, CI and coverage.
- [ ] Disparities beyond the pre-set margin are flagged to the PCCP and claims owners.

## Output
Subgroup/fairness report and a drift-monitoring specification.

## References
`docs/07` §2; `docs/08` §3.
