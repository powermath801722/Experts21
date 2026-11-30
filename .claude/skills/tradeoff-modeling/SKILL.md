---
name: tradeoff-modeling
description: "Quantify cross-domain trade-offs for ECG/PPG TinyML systems (energy vs coverage vs PPV vs latency vs memory vs sensitivity) and record decisions as architecture decision records. Use whenever two domains' recommendations compete."
metadata:
  id: SK31
  research: "docs README, 06, 07"
  sources: "S25, S27, S33"
  artefact: "Architecture decision records"
---

# Tradeoff Modeling (SK31)

## Procedure
1. State the decision and the options (≥2, including the status quo).
2. For each option, quantify on common axes. Mark each number as measured or estimated, and give its owner:

| Axis | Unit | Typical source |
|---|---|---|
| Sensitivity (life-threatening, AF) | % | VAL report |
| False alarms | per patient-day | VAL/CLN |
| Coverage | % wear time analysable | SIG-3 |
| PPV at intended prevalence | % | VAL-1 |
| Energy | µA avg / days battery | HWP-2 |
| Latency / alarm delay | s | EMB/CLN |
| Flash / SRAM | kB | EMB-1 |
| Regulatory impact | within PCCP / new submission | REG-2 |
| Security / privacy impact | risk delta | SEC |

3. Eliminate options that violate a non-negotiable or a hard budget.
4. Apply precedence: safety > regulatory > clinical validity > security/privacy > feasibility > product value. A lower tier overrides a higher one only by explicit, human-approved risk acceptance.
5. Write the ADR: context, options, quantified comparison, decision, consequences, owners, revisit trigger.

Anchors: event-driven BLE often cuts radio energy 5–20× (`docs/06` §4). Motion gating raises PPV but lowers coverage [S25, S27]. Alarm fatigue evidence [S33].

## Output
Architecture decision record plus the quantified comparison table.

## References
`docs/README.md` §2; `docs/06`; `docs/07`.
