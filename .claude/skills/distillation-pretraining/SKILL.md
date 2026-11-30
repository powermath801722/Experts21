---
name: distillation-pretraining
description: "Pre-train large ECG/PPG teacher models with self-supervision and distil them into tiny MCU students with class-balanced and lead-wise knowledge distillation. Use when a small model underperforms or large unlabeled corpora are available."
metadata:
  id: SK11
  research: "docs 03, 04"
  sources: "S09, S22, S61, S68"
  artefact: "Teacher + student checkpoints"
---

# Distillation Pretraining (SK11)

## Procedure
1. Teacher pre-training: contrastive (CLOCS-style [S61]) or masked reconstruction on Icentia11k [S09], CODE-15% [S22] and PTB-XL. Split by patient.
2. Fine-tune the teacher on the labeled task. Record its inter-patient and external metrics.
3. Distil [S68]: soft targets with temperature T (2–8), **class-balanced weighting** for S/F/V, optional feature (FitNets) loss.
4. Lead-wise KD: 12-lead teacher → single-lead (Lead I / patch) student on paired data.
5. Optionally combine KD with QAT (teacher FP32, student fake-quant).
6. Calibrate the student (temperature scaling on validation patients) and measure ECE.

## Checks
- [ ] Student vs teacher per-class and subgroup gaps reported.
- [ ] Student calibration (ECE) reported.
- [ ] Weight licences of any external foundation model checked.

## Output
Teacher and student checkpoints with model cards and a distillation ablation table.

## References
`docs/03` §2.6; `docs/04` §4.
