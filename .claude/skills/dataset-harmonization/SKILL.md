---
name: dataset-harmonization
description: "Harmonize ECG/PPG corpora into one model-ready format: resampling, label mapping to AAMI EC57 / SCP-ECG, WFDB I/O, units and lead naming. Use when combining datasets or preparing training data."
metadata:
  id: SK03
  research: "docs 01, 02"
  sources: "S01, S04, S09, S113"
  artefact: "Versioned harmonized corpus"
---

# Dataset Harmonization (SK03)

## Purpose
Make heterogeneous databases (MITDB 360 Hz, AFDB 250 Hz, LTAFDB 128 Hz, CinC17 300 Hz, PTB-XL 500/100 Hz, Icentia 250 Hz, MIMIC 125 Hz, VitalDB 500 Hz) comparable.

## Procedure
1. Read with `wfdb` (PhysioNet) or native loaders. Convert to physical units (mV for ECG, normalized AC/DC for PPG).
2. Resample every source to the model rate with **one** polyphase anti-aliasing filter (`scipy.signal.resample_poly`), and record the filter coefficients.
3. Map beat labels to AAMI classes: N{N,L,R,e,j}, S{A,a,J,S}, V{V,E}, F{F}, Q{/,f,Q}. Map rhythms to guideline definitions (AF episode ≥30 s). [S113, S88]
4. Map 12-lead diagnostic labels through SCP-ECG statements and the PTB-XL superclasses (NORM, MI, STTC, CD, HYP). [S04]
5. Normalize lead names (MLII, V1, I, II…) and record the lead type of each sample.
6. Apply the **deployed** DSP chain (see `causal-fixed-point-dsp`) to produce model inputs, never `filtfilt`.
7. Write a datasheet covering sources, licences, label mapping, rates, exclusions and counts per class/subject.

## Checks
- [ ] Every label maps to exactly one target class or is explicitly dropped, with a count.
- [ ] Class distributions per split are reported.
- [ ] Licence and DUA terms are recorded, and credentialed data is not re-hosted.

## Output
Versioned harmonized corpus (path + hash) and its datasheet.

## References
`docs/01` §1–3; `docs/02` §2.4.
