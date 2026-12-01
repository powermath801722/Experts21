---
title: Beat classification baselines (inter-patient MIT-BIH DS1→DS2)
doc_type: Baseline comparison
owner: <your name>
added: 2026-12-01
review_by: 2027-06-01
status: M
sources: [S41, S55]
version: 1
supersedes: none
phi: none
---

# Beat classification baselines

Published **inter-patient** results (MIT-BIH, de Chazal DS1 → DS2). Use them as the bar to beat, not as our results.

| Model | Params | N Se | S Se / +P | V Se / +P | Source |
|---|---|---|---|---|---|
| de Chazal 2004 (LDA, morphology + RR) | n/a | ≈87% | ≈76% / ≈38% | ≈78% / ≈82% | [S41] |
| Farag 2023 matched-filter CNN | 1,267 | — | 85.3% / — | 96.3% / — | [S55] |
| **Our model (EDIT)** | | | | | INT8 on target, per-class, patient-bootstrap CI |

Rules for our row: inter-patient split only (manifest hash), INT8 measured on target, per-class Se/+P with CIs, plus false alarms per patient-day and coverage.
