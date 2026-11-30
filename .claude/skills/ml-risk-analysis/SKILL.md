---
name: ml-risk-analysis
description: "Perform ISO 14971 / AAMI TIR34971 risk analysis for ML-enabled ECG/PPG devices: hazards, causes, controls and verification for ML-specific failure modes. Use when adding features, changing models, or assessing any finding with safety impact."
metadata:
  id: SK24
  research: "docs 08, 09"
  sources: "S116, S117"
  artefact: "Risk management file entries"
---

# Ml Risk Analysis (SK24)

## Procedure
1. Hazards: missed life-threatening rhythm (VT/VF/asystole/pause); missed AF; false alarms (alarm fatigue, unnecessary workup); delayed alarm; wrong deterioration score; loss of monitoring without notice.
2. ML and system causes:
   - Data: distribution shift (lead, device, skin tone, motion), label noise, leakage-inflated validation.
   - Model: quantization degradation on minority classes, calibration-set clipping, drift after a PCCP update.
   - Signal: SQI failure modes (false pass or false reject).
   - Connectivity and power: BLE link loss, battery depletion.
   - Security: compromised firmware or model, adversarial inputs, poisoning. Link to the security risk assessment (exploitability-based, separate scale).
3. Rate severity × probability (ISO 14971:2019 [S116]). Apply controls in priority order: inherent safety by design → protective measures → information for safety.
4. Map each control to its verification evidence (parity, subgroup tests, alarm tests).
5. Record residual risk and the benefit-risk statement [S117].

## Output
Risk-file entries in an FMEA-style table: hazard × cause × severity × probability × control × verification × residual risk.

## References
`docs/08` §4; `docs/09` §5.
