---
name: standards-traceability
description: "Build traceability from requirements to IEC 62304, IEC 60601-1/-1-8/-1-11/-2-27/-2-47, ISO 80601-2-61, ANSI/AAMI EC57, ISO 13485 clauses and verification evidence. Use when preparing design-history, submission or audit evidence."
metadata:
  id: SK25
  research: "docs 08"
  sources: "S113, S114, S118, S119, S120"
  artefact: "Traceability matrix"
---

# Standards Traceability (SK25)

## Procedure
1. Identify the applicable standards from the device type (`docs/08` §4):
   - IEC 62304 software lifecycle and safety class [S114].
   - IEC 60601-1 plus collaterals: -1-2 EMC, -1-8 alarms, -1-11 home use [S119].
   - Particulars: -2-27 monitoring, -2-47 ambulatory, -2-25 diagnostic [S120]; ISO 80601-2-61 for SpO₂ [S121].
   - EC57 algorithm testing [S113]; ISO 13485 / QMSR design controls [S118, S98]; IEC 62366-1; IEC 81001-5-1.
2. For each requirement, record: ID → source (user need, risk control, standard clause) → design element → verification test → result/evidence location.
3. Flag gaps (clause without a requirement, requirement without a test).
4. Keep the IEC 62304 software safety class rationale and SOUP list linked.

## Output
Traceability matrix (CSV or markdown table) plus a gap list.

## References
`docs/08` §3.5, §4.
