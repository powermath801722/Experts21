---
name: pccp-authoring
description: "Author a Predetermined Change Control Plan (PCCP) for AI-enabled ECG/PPG device software, including TinyML-specific acceptance criteria. Use when planning post-market model updates, retraining, threshold or quantization changes."
metadata:
  id: SK23
  research: "docs 08"
  sources: "S90, S92, S93"
  artefact: "PCCP draft"
---

# Pccp Authoring (SK23)

## Procedure
Follow FDA's final PCCP guidance (Dec 2024) [S90] and the guiding principles [S93].
1. **Description of Modifications**: enumerate specific, bounded changes. Examples: retrain the beat classifier on additional device data; adjust the AF threshold within [a, b]; change the quantization recipe (INT8 → mixed INT8/INT4 on named layers); add an MCU target with a bit-exact runtime.
2. **Modification Protocol**:
   - Data management: sources, inclusion criteria, patient-level separation, representativeness by subgroup, **sequestered test set**.
   - Retraining practices; versioned calibration set.
   - Performance evaluation with **pre-specified acceptance criteria**: per-class and subgroup non-inferiority margins (from `val-biostatistician`), false alarms/day ceiling, coverage floor, **bit-exact on-target parity**, **energy/latency/arena envelope**.
   - Update procedures: signed OTA, staged rollout, rollback, user communication and labeling updates.
   - Cybersecurity of the update path.
3. **Impact Assessment**: benefits and risks of each modification, interactions, mitigations; links to the risk file.
4. State what is out of scope (needs a new submission).

## Checks
- [ ] Every modification has measurable acceptance criteria.
- [ ] The test set cannot be used for tuning.
- [ ] Energy and parity criteria included for TinyML targets.

## Output
PCCP draft (3 sections) plus a modification × acceptance-criteria matrix.

## References
`docs/08` §3.1–3.2.
