---
name: privacy-deidentification
description: "Determine privacy-law applicability (HIPAA, FTC Health Breach Notification Rule, state laws, GDPR) and design de-identification and data governance for ECG/PPG waveforms, including federated learning and differential privacy. Use when collecting, sharing or training on biosignal data."
metadata:
  id: SK28
  research: "docs 09"
  sources: "S105, S107, S108, S130, S131"
  artefact: "Privacy impact assessment"
---

# Privacy Deidentification (SK28)

## Procedure
1. Regime:
   - HIPAA if the company is a covered entity or acts as a business associate (e.g., prescribed RPM).
   - Otherwise the FTC HBNR (16 CFR 318, amended 2024) [S107], state laws (WA My Health My Data Act [S108], CA) and GDPR Art. 9 for EU data.
2. De-identification [S105]:
   - Safe Harbor's 18 identifiers include device serials (#13) and **biometrics (#16)**. ECG is a biometric [S130], so raw waveforms rarely qualify under Safe Harbor alone.
   - Prefer **Expert Determination**.
   - Shift dates consistently per patient. Strip device IDs, BLE MACs and firmware IDs from headers. Check metadata k-anonymity.
3. Minimize by default: on-device inference sends events, features and short strips.
4. Governance: DUAs, PhysioNet credentialing (no re-hosting), consent for secondary ML use, retention limits.
5. Federated learning for updates [S132] with secure aggregation and DP-SGD [S131]. Quantify the DP accuracy cost on rare classes.
6. Re-check the HIPAA Security Rule amendment status (NPRM Jan 2025 [S106]).

## Output
Privacy impact assessment: regime, data flows, de-identification method, governance controls and open legal questions for counsel.

## References
`docs/09` §1–3.
