---
name: rhythm-feature-extraction
description: "Extract RR/IBI rhythm features and physiological trend features (COSEn, NRMSSD, Poincaré, RR ratios, respiratory modulation, PAT, perfusion index). Use for S-beat detection, AF detection, classical baselines or deterioration features."
metadata:
  id: SK08
  research: "docs 02, 03"
  sources: "S49, S50, S51, S53"
  artefact: "Feature library (C + Python)"
---

# Rhythm Feature Extraction (SK08)

## Procedure
1. Beat-level RR features: pre-RR, post-RR, local mean RR (~10 beats), average RR (~5 min) and ratios (pre/local). These are essential for SVEB [S41].
2. AF window statistics (30–128 beats): NRMSSD, turning-point ratio, Shannon entropy of the RR histogram [S51], **COSEn** for short windows [S49], Lorenz/Poincaré-plot features [S50].
3. Respiratory rate from ECG/PPG modulation (RIIV, RIAV, RIFV) with fusion [S52, S53].
4. Hemodynamic trends: HR/HRV, PI = AC/DC (IR), pulse amplitude variability, PAT/PTT (needs ECG+PPG ≥100 Hz), shock-index proxies.
5. Implement identically in C (fixed buffers, no malloc) and Python, and add golden vectors.

## Checks
- [ ] Artifact/ectopic beat handling defined (exclusion or interpolation rules).
- [ ] Window length and minimum beat count documented.
- [ ] C vs Python parity.

## Output
Feature library specification: definitions, windows, units and parity results.

## References
`docs/02` §2.4–2.5, §3.2; `docs/03` §1.
