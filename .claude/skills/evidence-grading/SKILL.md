---
name: evidence-grading
description: "Grade and cite evidence for any claim about ECG/PPG TinyML, clinical validation or regulation. Use whenever a recommendation needs a source, a number needs checking, or a regulatory item may be stale."
metadata:
  id: SK01
  research: "docs README, 10"
  sources: "S01–S133"
  artefact: "Graded citation list in the report (never 10-sources.md)"
---

# Evidence Grading (SK01)

## Purpose
Make every claim traceable and honest about how well it is verified.

## Inputs
- The claim(s) to support.
- `docs/10-sources.md`, a **read-only input**. Never edit it, append to it or produce it as an output.
- The research docs `docs/01`–`09`.

## Procedure
1. Look up an existing source in `docs/10-sources.md` and cite it as `[S##]`.
2. Carry its status: **H** (checked against the primary source), **M** (standard reference, re-check figures), **V** (verify before external use).
3. If no source exists, search the literature or the official regulator page. Record a full citation in your report under **New sources**, and do not invent DOIs.
4. Regulatory items (FDA guidance, QMSR, EU AI Act timing, HIPAA rule status) are time-sensitive. Re-check the issuing page, note "supersedes" notices, and give the date checked.
5. Separate the figure from its context: dataset, split protocol, precision (FP32 vs INT8), device and population.

## Checks
- [ ] Every number has a `[S##]` or a New-sources entry.
- [ ] No V-status claim is presented as settled.
- [ ] Intra-patient or FP32-only figures are labeled as such.
- [ ] `docs/10-sources.md` is unchanged.

## Output
A citation list inside your report: `claim → [S##] (H/M/V) → caveat`, plus a **New sources** list (or "none").

## References
`docs/10-sources.md` (status definitions), `docs/README.md` §6.
