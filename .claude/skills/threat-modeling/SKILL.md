---
name: threat-modeling
description: "Threat-model ECG/PPG wearable systems (device → BLE → phone → cloud → training/OTA pipeline) with STRIDE, attack trees and the medical CVSS rubric, producing FDA 524B-ready architecture views. Use when designing or changing system architecture, connectivity, updates or data flows."
metadata:
  id: SK27
  research: "docs 09"
  sources: "S96, S128, S129"
  artefact: "Threat model"
---

# Threat Modeling (SK27)

## Procedure
1. Draw data-flow diagrams: sensor/MCU, BLE GATT, phone app, cloud ingestion, clinician portal, training/PCCP pipeline, OTA server. Mark trust boundaries.
2. Apply STRIDE per element (`docs/09` §4.2). Cover at minimum:
   - BLE MITM / "Just Works" pairing.
   - BLE stack DoS (SweynTooth-class [S127]).
   - Malicious OTA or model tampering.
   - Model extraction.
   - Adversarial input tampering [S126].
   - Data poisoning of retraining.
   - PHI disclosure in the app or cloud.
   - Alarm-path DoS (jamming).
   - Time tampering.
3. Build attack trees for safety-critical goals (suppress a VT alarm; inject false AF).
4. Score with exploitability-based CVSS using the MITRE medical rubric [S129]. Link to safety hazards.
5. Map mitigations: LESC with numeric comparison/OOB, app-layer AEAD with device-unique keys, MCUboot signing plus anti-rollback, TrustZone-M/TF-M, debug lock, flash encryption, signed model manifest, sequestered test set, certificate pinning, monitoring.
6. Produce the FDA views [S96]: global system, multi-patient harm, updatability/patchability, security use cases.

## Output
Threat model document: DFDs, STRIDE table, attack trees, scored risks and the mitigation mapping.

## References
`docs/09` §4; [S128].
