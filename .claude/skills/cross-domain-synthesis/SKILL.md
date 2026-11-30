---
name: cross-domain-synthesis
description: "Merge multiple specialist reports into one unified answer for the TinyML ECG/PPG program: detect conflicts, resolve them by explicit precedence, preserve dissent and attribute every claim. Use after specialist reports return in an orchestrated request."
metadata:
  id: SK34
  research: "docs README, 07, 08"
  sources: "S90, S33"
  artefact: "Unified response + conflict log"
---

# Cross Domain Synthesis (SK34)

## Procedure
1. **Normalize**: extract from each report the recommendations, quantities, cross-domain impacts, risks, new sources and confidence.
2. **Detect conflicts**: the same decision variable with incompatible values (e.g., sample rate, model size, alarm threshold, sampling duty), a recommendation that breaks another domain's budget, or a violated non-negotiable.
3. **Known conflict patterns and default resolutions:**

| Conflict | Default resolution |
|---|---|
| Alarm sensitivity vs false alarms/day | Keep life-threatening sensitivity floors. Cut false alarms via SQI, persistence and multimodal agreement, not thresholds alone |
| Battery life vs coverage (PPG sampling/LED duty) | Gate on stillness for AF; state coverage in claims; battery life of a monitor is essential performance |
| INT4/pruning for flash vs minority-class sensitivity | Mixed precision; keep first/last layers INT8; QAT; accept only within PCCP margins |
| Raw-data upload for retraining vs privacy | On-device features/strips, Expert Determination, FL+DP |
| Fast time-to-market vs evidence ladder | Narrow the intended use (notification) instead of skipping validation stages |
| NPU acceleration vs SOUP/operator risk | Require 100% NPU placement or document CPU fallback, pinned in the SBOM |

4. **Resolve** with precedence: patient safety → regulatory/legal → clinical validity → security/privacy → feasibility → product value. Use `tradeoff-modeling` numbers. A higher tier is overridden only by explicit human risk acceptance, which you flag.
5. **Attribute**: every integrated recommendation names its source agents (codes) and citations [S##] (H/M/V).
6. **Preserve dissent**: unresolved disagreements are listed with each side and what evidence would settle them.
7. **Check non-negotiables** on the merged result. Reject or flag violations.
8. Collect *New sources* from reports into one list for human review. Never write them into `docs/10-sources.md`.

## Output
The orchestrator's unified response format, with the conflict log table (conflict, positions, resolution, precedence rule, residual risk/owner) and an "Agents consulted" section.
