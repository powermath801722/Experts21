---
name: patient-split-manifest
description: "Build or verify patient-level train/validation/test split manifests and cross-database de-duplication for ECG/PPG datasets. Use before any training run, evaluation or reported metric."
metadata:
  id: SK02
  research: "docs 01, 07"
  sources: "S41, S04, S12"
  artefact: "Committed split manifests + leakage report"
---

# Patient Split Manifest (SK02)

## Purpose
Prevent the single most common source of inflated ECG/PPG results: patient leakage.

## Inputs
Dataset list, record/subject identifiers, any existing split files.

## Procedure
1. **MIT-BIH**: use de Chazal DS1 (train) / DS2 (test). Exclude the paced records 102, 104, 107 and 217. [S41]
   - DS1: 101 106 108 109 112 114 115 116 118 119 122 124 201 203 205 207 208 209 215 220 223 230
   - DS2: 100 103 105 111 113 117 121 123 200 202 210 212 213 214 219 221 222 228 231 232 233 234
2. **PTB-XL**: use `strat_fold` (patient-level). Fold 9 is validation and fold 10 is test. [S04]
3. **MIMIC / VitalDB / PulseDB**: split by `subject_id` (not stay or segment). Use PulseDB's subject-disjoint test sets for BP claims. [S12, S16]
4. **CinC 2020/2021**: drop records duplicated from PTB-XL and INCART. De-duplicate by source ID and by signal hash.
5. Hold out at least one **whole external database** (e.g., INCART/SVDB for MITDB-trained models; Chapman or Georgia for PTB-XL).
6. Build the validation set from training patients only. Draw quantization calibration data from training only.
7. Write manifests as CSV (`dataset, record_id, subject_id, split`), commit them, and record a hash.

## Checks
- [ ] Zero subject IDs shared across splits (assert in code).
- [ ] Zero duplicate signal hashes across splits.
- [ ] Windows were created **after** splitting.
- [ ] External test DB untouched during development.

## Output
Committed manifest files plus a leakage report: counts per split, overlaps found (must be 0) and the hash.

## References
`docs/01` §1.1, §5; `docs/07` §1.
