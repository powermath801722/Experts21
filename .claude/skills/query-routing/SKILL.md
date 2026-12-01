---
name: query-routing
description: "Route a question about the TinyML ECG/PPG program to the minimal set of specialist agents, plan waves, attach challengers and write self-contained delegation briefs. Use at the start of every orchestrated request."
metadata:
  id: SK33
  research: "docs README, expert-roster"
  sources: "—"
  artefact: "Routing plan + delegation briefs"
---

# Query Routing (SK33)

## Procedure
1. **Classify** the request: domains touched (CLN, SIG, TML, EMB, HWP, VAL, REG, SEC, PRD, RED), deliverable type (answer, design, plan, review, document) and **claim risk** (does it support a performance, safety, clinical or regulatory claim?).
2. **Select agents** from the orchestrator's routing table. Use the fewest that cover each touched domain; usually 2–6.

| Request mentions… | Route to |
|---|---|
| datasets, splits, labels | `tml-biosignal-data-engineer` (+ `cln-cardiac-electrophysiologist` for labels) |
| filters, R-peak, PPG beats, motion, SQI | `sig-*` |
| architecture, quantization, pruning, distillation | `tml-*` |
| TFLM, CMSIS-NN, Ethos-U, firmware, BLE, OTA | `emb-*` |
| MCU/AFE choice, battery, current | `hwp-*` |
| metrics, studies, subgroups, skin tone | `val-*` (+ `cln-optical-physiology-specialist` for PPG optics) |
| FDA, PCCP, IEC, ISO, EU MDR/AI Act | `reg-*` |
| threats, SBOM, HIPAA, de-identification | `sec-*` |
| positioning, claims, trade-offs | `prd-*` |
| new or changed agents or skills | `meta-agent` |
| pure factual lookup (which source, exact list, date, standard number) | `evidence-librarian` (haiku: fast, no judgment) |

3. **Attach a challenger** when claim risk is present: `red-evidence-leakage-auditor` for metrics and claims, `red-adversarial-ml-tester` for models and DSP, `red-device-pentester` for firmware and security.
4. **Plan waves**: Wave 1 holds independent builders (parallel). Wave 2 holds agents needing wave-1 outputs, plus challengers reviewing them.
5. **Write each brief** (subagents see none of this conversation):

```
GOAL: <user's overall goal, 1–2 sentences>
YOUR SUB-QUESTION: <precise question for this agent>
CONSTRAINTS: <device class/MCU, signals & leads, population, setting, intended use, budgets, deadlines>
CONTEXT FROM OTHER AGENTS: <relevant excerpts, or "none (wave 1)">
READ: <specific docs/0X files and sections>
RETURN: the standard report format in your instructions; flag conflicts with other domains explicitly.
```

Never set the Agent tool's `model` parameter. Each agent's frontmatter brain is authoritative (`docs/agent-brains.md`).

## Checks
- [ ] Every touched domain covered; no agent included without a sub-question.
- [ ] Challenger present for claim-bearing requests.
- [ ] Briefs are self-contained.

## Output
Routing plan (agents, waves, rationale) plus the briefs.
