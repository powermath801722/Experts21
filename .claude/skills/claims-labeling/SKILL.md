---
name: claims-labeling
description: "Draft and check intended use, indications, performance claims and limitations for ECG/PPG devices so every claim matches the evidence, population, prevalence and coverage. Use when writing labeling, marketing claims or reviewing claim/evidence fit."
metadata:
  id: SK32
  research: "docs 08, 07"
  sources: "S90, S91, S101"
  artefact: "Labeling & claims matrix"
---

# Claims Labeling (SK32)

## Procedure
1. Intended use: user (patient, clinician), setting (home, ward, ICU), population, function (notification vs detection vs diagnosis vs alarm), and whether results are confirmed by ECG or a clinician.
2. Claim → evidence matrix: each claim cites the study, metric, CI, population, device and coverage that support it.
3. Performance by subgroup in labeling where required. Pulse-oximetry pigmentation labeling follows the Jan 2025 draft [S101].
4. Mandatory limitations:
   - Motion (analyses only during stillness).
   - Low perfusion, tattoos, pacemakers / paced rhythm, BBB, paediatrics (if not studied).
   - Analysable coverage.
   - Not for continuous monitoring (if a notification feature only).
5. Describe the PCCP in labeling if one is authorized [S90]. Include transparency information (model card style) [S91].
6. Reject claims stated without prevalence for PPV, or without coverage.

## Output
Claims/labeling matrix (claim, evidence, status, required qualifier) plus draft labeling text.

## References
`docs/08` §6; `docs/07` §2, §4.
