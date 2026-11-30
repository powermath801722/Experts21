---
name: leakage-audit
description: "Audit ECG/PPG experiments for data leakage: intra-patient splits, window overlap, cross-database duplicates, temporal adjacency, preprocessing fit on full data, calibration-set contamination and test-set tuning. Use before trusting or publishing any result."
metadata:
  id: SK20
  research: "docs 07"
  sources: "S41, S80, S82"
  artefact: "Leakage audit findings"
---

# Leakage Audit (SK20)

## Procedure
Check each item. Ask for the manifest or code, and recompute where possible.

| Leak | Test |
|---|---|
| Intra-patient beats | Subject IDs shared across splits? [S41, S80, S82] |
| Window overlap | Windows created before splitting? |
| Record ↔ patient | Multiple records per patient (PTB-XL) split by record? |
| Cross-DB duplicates | PTB-XL inside CinC 2020/21; MIMIC inside PulseDB/UCI BP |
| Temporal adjacency | ICU segments from the same stay on both sides? |
| Preprocessing fit | Normalization, PCA, SMOTE fitted before the split? |
| Test-set tuning | Epoch, threshold or hyperparameters chosen on test? |
| Label provenance | Label derived from a signal the model also sees? |
| Calibration set | PTQ representative data drawn from test? |
| Site/device confounding | Class correlated with source site or device? |

Flag any reported "99%+" beat-classification accuracy on MITDB as presumptively intra-patient until shown otherwise.

## Output
Audit findings: pass/fail/unknown per row, evidence, and required corrections. Unknown counts as fail for claims.

## References
`docs/07` §1.
