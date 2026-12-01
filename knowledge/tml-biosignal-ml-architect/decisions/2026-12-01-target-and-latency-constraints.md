---
title: Fixed constraints for the on-device arrhythmia classifier
doc_type: Architecture decision record
owner: <your name>
added: 2026-12-01
review_by: 2027-06-01
status: V
sources: [S88, S119, reports/sessions/2026-11-30/team/t01-quant-sram-falsealarms.md]
version: 1
supersedes: none
phi: none
---

# Decision: fixed constraints (EDIT to match your project)

**Context:** these constraints are fixed before architecture work starts. Every design must meet them.

| Constraint | Value | Why |
|---|---|---|
| Target MCU | nRF52840, Cortex-M4F at 64 MHz, 256 kB RAM, 1 MB flash | Chosen BLE SoC |
| Precision | Full-integer INT8 (TFLM + CMSIS-NN) | Bit-exact, on-target metrics |
| VT alarm latency | ≤ 10 s from onset | Clinical alarm requirement |
| AF episode definition | ≥ 30 s | Guideline definition [S88] |
| SQI gating | Must never silently suppress a VT/VF alarm | Patient safety |
| Battery | ≥ 7 days continuous on the patch cell | Product requirement |
| False alarms | ≤ 1 false VT alarm per patient-day | Alarm-fatigue budget |

**Consequences:** any model that needs more than about 20 kB of arena or misses the 10 s alarm budget is rejected or escalated for a human decision.
