---
name: adversarial-ml-testing
description: "Red-team ECG/PPG models with adversarial and physically plausible perturbations, quantization-boundary inputs, SQI-bypass signals and training-data poisoning. Use before release, after model or quantization changes, and when assessing robustness claims."
metadata:
  id: SK29
  research: "docs 09"
  sources: "S126, S69"
  artefact: "Robustness test suite"
---

# Adversarial Ml Testing (SK29)

## Procedure
1. Threat realism: distinguish digital attacks (needs signal-path access) from **physically plausible** perturbations (electrode motion, EMG, powerline, baseline, LED/ambient interference). Prioritize the plausible ones.
2. Digital adversarial examples (PGD/FGSM within clinically imperceptible bounds) on the FP32 and **INT8 on-target** models. Han et al. showed imperceptible ECG perturbations flip DNN outputs [S126].
3. Quantization-boundary search: inputs where FP32 and INT8 decisions differ; amplitudes beyond the calibration-set range (saturation).
4. SQI bypass: craft noise that passes the SQI gates but misleads the classifier.
5. Poisoning: simulate label flips or injected samples in PCCP retraining data. Check whether the acceptance criteria catch the regression.
6. Rate findings by clinical hazard (missed VT/AF, false alarms) and exploitability. Report to the artefact owner and `reg-quality-risk-engineer`. Don't patch silently.

## Output
Robustness test suite (scripts, inputs, seeds) plus a findings table: attack, success rate, clinical impact, severity, owner and recommended control.

## References
`docs/09` §4.2, §5; `docs/04` §2.
