---
name: sbom-soup-management
description: "Manage SOUP/OTS components and the SBOM for ECG/PPG firmware and ML toolchain: version pinning, known anomalies and vulnerability monitoring. Use when adding or upgrading any third-party component (TFLM, CMSIS-NN, RTOS, BLE stack, MCUboot, Vela)."
metadata:
  id: SK26
  research: "docs 05, 08, 09"
  sources: "S95, S96, S97, S114"
  artefact: "SBOM + SOUP list"
---

# Sbom Soup Management (SK26)

## Procedure
1. Inventory every third-party component in firmware and toolchain: TFLM (commit), CMSIS-NN, CMSIS-DSP, RTOS (Zephyr/FreeRTOS), BLE stack/SoftDevice, MCUboot, TF-M, crypto library, Vela/compiler versions, phone SDKs.
2. For each: version/commit, supplier, licence, purpose, requirements on it, known anomalies (issue tracker), and the safety-relevance justification (IEC 62304 §8.1.2 [S114]; FDA OTS guidance [S95]).
3. Generate an SBOM (SPDX or CycloneDX) for each release (required for 524B cyber devices [S96, S97]).
4. Subscribe to vulnerability feeds (vendor PSIRT, NVD, GitHub advisories). Define a triage SLA and the patch path (signed OTA).
5. Any version change triggers `bit-exact-parity` and the regression suite.

## Output
SOUP list plus an SBOM file reference, the anomaly log and a vulnerability-monitoring plan.

## References
`docs/05` §4; `docs/08` §3.3–3.4; `docs/09` §4.
