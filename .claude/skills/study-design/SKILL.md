---
name: study-design
description: "Design clinical validation studies for ECG/PPG algorithms along the evidence ladder (retrospective, target-device, silent mode, pivotal, post-market), including endpoints, reference standards, sample size and reporting guidelines. Use when planning evidence for a claim."
metadata:
  id: SK21
  research: "docs 07"
  sources: "S83, S84, S85, S86"
  artefact: "Validation protocol + SAP"
---

# Study Design (SK21)

## Procedure
1. Place the claim on the ladder:
   - (1) retrospective inter-patient + external DB
   - (2) retrospective target-device data
   - (3) prospective silent/shadow mode
   - (4) prospective pivotal
   - (5) post-market real-world monitoring
2. Reference standard: adjudication by ≥2 cardiologists blinded to the algorithm, with a tie-breaker and κ reported. Concurrent ECG (patch/Holter) for PPG-AF.
3. Pre-specify primary and secondary endpoints (beat, episode, patient, alarm level), success criteria and non-inferiority margins.
4. Sample size per subgroup, including skin-pigmentation strata where optical claims exist.
5. Intended-use conditions: setting, population, wear time, activity. Capture coverage.
6. Reporting guideline: TRIPOD+AI [S83], STARD [S86], DECIDE-AI [S84], CONSORT-AI/SPIRIT-AI [S85].

## Checks
- [ ] Endpoints match the intended claim.
- [ ] The test set is locked and sequestered.
- [ ] Analysis plan written before unblinding.

## Output
Validation protocol plus a statistical analysis plan outline.

## References
`docs/07` §5–6.
