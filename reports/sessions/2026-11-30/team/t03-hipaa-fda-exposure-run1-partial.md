# t03-hipaa-fda-exposure

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 817s · turns 1 · cost $6.779699999999999
- **Specialists consulted:** `reg-regulatory-strategist`, `sec-privacy-governance-officer`, `sec-device-security-architect`, `reg-pccp-specialist`, `red-device-pentester`, `red-adversarial-ml-tester`, `red-evidence-leakage-auditor`, `reg-quality-risk-engineer`

## Prompt

> Audit our regulatory and privacy exposure end to end: wrist device (Cortex-M33, TrustZone) with on-device PPG AF detection and optional single-lead ECG; BLE to a phone app; phone syncs events, 30-s strips and hourly summaries to our cloud; partner-clinic clinicians review alerts; monthly retraining on uploaded strips with OTA model updates. Cover device/wellness/CDS boundary and product code, HIPAA vs FTC HBNR vs state law vs GDPR per data flow, waveform de-identification, §524B obligations, a STRIDE pass (firmware, pairing, phone, cloud, OTA/retraining), and the PCCP content so monthly retraining needs no new submission. Produce one exposure register (risk, regulation, component, severity, owner, mitigation, residual risk) and have the device pentester attack the OTA and pairing assumptions.

## Answer

# Update: REG-3's consolidated risk file and register

REG-3 (quality and risk engineer) finished after my earlier answer. Its 34-row register **replaces my interim 37-row register** as the single exposure register. Assigning severities is REG-3's job and it used one consistent scale throughout. The red-team gap has not changed: **RED-2 (the OTA and pairing pentest), RED-1 and RED-3 have still produced nothing.** They hit the usage limit, which resets at 03:00 UTC.

**What changes from my earlier answer:**
- **Severity scale.** Each risk is graded on two axes, patient harm (ISO 14971 S × P) and regulatory/legal consequence, and takes the higher grade. For security rows, likelihood is exploitability rather than probability, and each security row must link to a hazard (H1–H4).
- **Severity regrades:**
  - An incomplete 524B package goes from Critical (my rating) to **High**, because a refuse-to-accept decision can be recovered from.
  - Cross-tenant breach goes to **Critical**: one breach would expose more than 500 records across several clinics.
  - A release outside the PCCP stays **Critical**.
  - Poisoning (High) is now separate from a signing-key compromise (Critical).
  - Missing subgroup performance in labeling goes up to **High**.
- **IEC 62304.** REG-3 agrees with **Class B and Basic documentation**, with one partial dissent. It wants Class C-level rigour applied voluntarily to boot, OTA, signature verification and notification dispatch, and to the OTA/signing service. The training pipeline is not classed under 62304; it is validated as a QMS tool (ISO 13485 §4.1.6/§7.5.6).
- **New hazard H4: wrong-patient or forged records in the portal.** The portal should reject any record that isn't signed by the device or whose key doesn't match the patient. Any wrong-patient event triggers a CAPA.
- **QMS hooks.** Every release is handled as a §7.3.9 design change with a written PCCP in-scope determination. Every rollback or model pull gets a **written 21 CFR 806 decision**. Complaints are coded by ML failure mode.

## Conflict log additions

| Conflict | Positions | Resolution | Rule | Owner |
|---|---|---|---|---|
| Silence/link-loss handling | SEC-1 wanted a clinician alarm. REG-1 wanted a portal with no alarms. REG-3 wants technical *notifications* plus a "last analysed" status. | REG-3's version **matches my earlier resolution**. Adopted. | Regulatory (2) | CLN-4 must validate the thresholds (IEC 62366-1) |
| When to bump the anti-rollback counter | REG-3 (R18) and SEC-1: bump only for security epochs; size the counter for ≥5 years (~45 releases plus patches). My earlier resolution: a model withdrawn for safety or performance must also bump it. | **Keep the safety rule.** A model pulled for clinical reasons must not be re-installable even though its signature is valid. Re-size the counter to cover security and safety epochs. | Patient safety (1) | SEC-1 / EMB-2. RED-2 has **not tested** this. |
| Random non-event uploads to fix selection bias vs minimisation | REG-2 and REG-3 want random non-event windows. SEC-2/README non-negotiable #8 favour minimising raw waveforms. | Allow a capped sample rate with a separate opt-in consent. | Clinical validity (3) over privacy (4), with privacy kept by consent and cap | SEC-2 / VAL-2 |
| Class B sufficiency | REG-1: Class B. REG-3: Class B plus voluntary C rigour on SW2/SW6. | Adopt REG-3's version. It changes neither the class nor the documentation level. | Safety (1) | REG-3. Risk: if FDA or a notified body won't credit the external controls, Class C must be retrofitted. |

## Single exposure register (REG-3 consolidation, with orchestrator amendments)

Severity codes: S = harm, R = regulatory, E = exploitability, →H# = linked hazard. **Untested** means a red-team challenge is still outstanding.

| ID | Risk | Regulation | Component | Severity | Owner | Mitigation | Residual |
|---|---|---|---|---|---|---|---|
| R01 | Claims drift to monitoring, AF burden or alarms (including "always-on" wording) | 510(k)/870.1025; 62304 C; 60601-1-8; MDR IIb | Labeling, app, portal | **Critical** [S4·R4] | REG-1 | Locked claims matrix; marketing QA gate; "checks", not "monitoring"; Q-Sub | Med |
| R02 | Wellness summaries leak disease wording | General Wellness 2026 [S100] | App, summaries | High [R3] | REG-1 / PRD-2 | Lint UI strings; segregate the wellness module | Low |
| R03 | Portal left out of the device, or later adds triage | CDS 2026 [S99]; 870.1025 | Portal | High | REG-1 | Portal in scope as Class B; feature gate banning risk sorting | Low |
| R04 | Software rigour mis-scoped (Basic docs / Class B) | [S94]; [S114] | All software | Med (High if R01/R03 occur) | REG-3 | Two rationales; voluntary C rigour on SW2/SW6 | Low |
| R05 | EU MDR class; AI Act timing | [S110]; [S111] V | System | Med | REG-1 | Plan for IIa; AI Act gap map; quarterly re-check | Med |
| R06 | Out-of-scope change shipped as PCCP, or no PCCP at all | §515C; [S90] | Training → OTA | **Critical** [fleet] | REG-2 | In-scope record; HSM signs only if the acceptance hash matches; CI graph/op hash | Low |
| R07 | Locked test set reused or contaminated (26% FWER over 12 uses) | [S90]; [S93] | Data governance | High | REG-2 / VAL-1 | Pass/fail only; K = 4; Bonferroni; rotation; access log | Med |
| R08 | Unrepresentative retraining data, verification bias, biocreep | [S117]; [S91] | Training | High | REG-2 / VAL-2 | Anchor to M0; capped, consented random non-event sample; representativeness criterion | Med |
| R09 | Subgroup gap or hidden regression; labeling omits it | [S91]; [S101] | Model, labeling | High | VAL-3 | Per-subgroup non-inferiority with CIs; objective pigmentation; subgroup labeling | Med |
| R10 | Training-data poisoning or label manipulation | [S96]; [S124] | Upload → training | High [E:M→H1/H2] | SEC-1 / RED-1 | Device-signed strips only; caps; two-person review; backdoor scans | Med — **untested** |
| R11 | Model/firmware/runtime skew; validated in FP32, deployed in INT8 | README §4 #2, #5; [S114] | SW1/SW2 | High | EMB-1 / EMB-3 | Manifest binding; on-target parity CI | Low |
| R12 | **H1** missed AF notification | [S116]; [S117]; [S102] | SW1 | High [S4] | REG-3 / CLN-4 | Rule+CNN ensemble, persistence, signed model, coverage indicator, PCCP subgroup gates, labeling | Med |
| R13 | **H2** false AF notification or notification burden | [S116] | SW1, app | High [S3] | CLN-4 | Stillness gate, persistence, ECG confirmation, false-positive per user-day criterion | Med |
| R14 | **H3** silent loss of function (link, DoS, battery, OS kill, cloud, coverage collapse) | [S116]; 60601-1-11 [S119] | SW2, app, cloud | High | EMB-2 / HWP-2 | "Last analysed" status; technical notifications; heartbeat gaps; energy gate | Med |
| R15 | **H4** wrong-patient or forged records in the portal (including from rooted phones) | [S116]; [S96] | SW3–SW5 | High [E:M→H4] | SEC-1 / EMB-3 | Device-signed records bound at enrollment; reject mismatches; show identity per strip | Low–Med — **untested** |
| R16 | Fleet traceability gaps | 13485 §7.5.9; 806 | Cloud, firmware log | Med | EMB-2 / REG-3 | Model version, SQI and output logged per event; UDI→version map | Low |
| R17 | Signing key, CI or OTA server compromised → fleet-wide AF suppression | 524B [S97]; [S96] | SW6 | **Critical** [fleet·E:M→H1] | SEC-1 | HSM M-of-N; CI isolation; staged rollout/canary; key rotation | Med — **untested** |
| R18 | Rollback attack; counter exhaustion | [S96] | SW2 | High [E:M→H1/H3] | SEC-1 / EMB-2 | HW counter bumped on **security and safety-withdrawal** epochs (amended); capacity sized; rollback by roll-forward | Low — **untested** |
| R19 | BLE pairing MITM or event injection (Just Works fallback) | [S133]; [S96] | BLE | High [E:L–M→H2/H4] | SEC-1 | LESC SC-only; pairing window; app-layer mutual auth | Low — **untested** |
| R20 | BLE stack zero-day (SweynTooth class) | [S127]; 524B | SW2 SOUP | High [E:M→H3] | SEC-1 / RED-2 | Patchable stack; fuzzing; PSIRT; patch SLA | Med — **untested** |
| R21 | SOUP unpinned or SBOM incomplete | 62304 §8.1.2; [S95]; 524B | All | High | EMB-3 / SEC-1 | SPDX/CycloneDX per release; version change → parity | Low |
| R22 | 524B premarket package incomplete | [S97]; [S96] | Submission | High [R3] | SEC-1 / REG-1 | Architecture views, threat model, pen test, SBOM, vulnerability plan | Low |
| R23 | No CVD, patch SLA or EOL policy | [S97]; [S123] | Organisation | High (R4 if exploited) | SEC-1 | CVD page; triage SLA; EOL; CAPA link | Med |
| R24 | Flash or model extraction → IP loss, adversarial crafting | [S126] | Device | Med [E:L] | SEC-1 | Readback lock; encryption; assume extraction; no fleet secrets | Med — **untested** |
| R25 | Third-party SDK discloses health status | FTC HBNR [S107]; §5 | App | **Critical** [R4] | SEC-2 | Remove ad/analytics SDKs; event allow-list; CI egress test | Low |
| R26 | Clinic PHI used for retraining without BAA/authorization; DTC/clinic commingling | HIPAA [S105] | Cloud, training | **Critical** [R4] | SEC-2 | Regime tag per record; BAA Expert Determination clause; separate consent | Med |
| R27 | Waveforms wrongly treated as Safe Harbor de-identified; ECG biometric use | [S105]; [S130] | Datasets | High | SEC-2 | Expert Determination; date shift; surrogate IDs; no ECG-as-ID | Med |
| R28 | State consumer-health consent failures (WA, NV, CT, CA) | [S108] | App, cloud | High | SEC-2 | Opt-in per purpose; deletion within 45 days including backups | Med |
| R29 | GDPR Art. 9 basis, DPIA, transfers; AI Act data governance | [S112]; [S111] | EU flows | High | SEC-2 | DPIA; SCC/DPF; controller/processor split | Med |
| R30 | Cloud or portal breach, including cross-tenant | HIPAA SR [S106] V; GDPR | SW4/SW5 | **Critical** [R4·E:M→H4] | SEC-1 / SEC-2 | Tenant isolation tests; MFA; least privilege; monitoring | Med |
| R31 | Local PHI exposure (BLE, device flash, phone storage/logs) | HBNR; HIPAA | Device, app | High [E:M] | SEC-1 | AEAD; keystore; no PHI in logs or on the lock screen | Low — **untested** |
| R32 | Consent withdrawal vs immutable manifests | GDPR Art. 17; HIPAA revocation | Training | Med | SEC-2 / REG-2 | Forward-only exclusion; research-consented locked set | Low–Med |
| R33 | Membership inference on weights; OTA metadata leakage | [S112] | Model, OTA | Med/Low | SEC-2 / RED-1 | Proposed C13 canary audit; DP evaluation; minimal metadata | Low — **untested** |
| R34 | QMS release chain broken (no 7.3.9 record, no 806 decision, complaints not ML-coded) | QMSR [S98]; 21 CFR 803/806 | QMS | High | REG-3 | Hook table; release checklist enforced in CI | Low |

**Residual ≥ High:** none after controls. Per REG-3, ISO 14971 benefit-risk sign-off at management review is still required for the Critical inherent rows (R01, R06, R17, R25, R26, R30).

## Next actions (revised)

| Action | Owner | Depends on |
|---|---|---|
| **Re-run the OTA/pairing pentest** against A-OTA/A-BLE-1…10, the counter rule (R18), TOFU onboarding and phone change (R19), and rooted-phone forging (R15) | RED-2 | Limit reset (03:00 UTC) |
| Re-run the poisoning/backdoor, feedback-loop and membership-inference attacks (R10, R33) | RED-1 | Limit reset |
| Re-run the leakage and claims audit (split identity across accounts, the C7 loophole, host-INT8-as-on-target, Basic documentation level) | RED-3 | Limit reset |
| Re-grade the red-team rows on REG-3's scale and merge them | REG-3 | Red-team reports |
| Map C1–C12 to hazard IDs; add a representativeness criterion and C13 | REG-2 | — |
| Exploitability (E) ratings per row; counter capacity on the chosen MCU | SEC-1 / EMB-2 | MCU decision (PRD-1) |
| Technical-notification thresholds and usability validation | CLN-4 | — |
| Does the OTC notifier have 60601-1 essential performance? (affects H3) | HWP-3 | — |
| Margins, floors, n_min, π | VAL-1 | — |
| Counsel review of every privacy and pathway item | Human | — |

**Additional new sources from REG-3** (for human review, not yet added to docs/10-sources.md):
- 21 CFR 803/806 on eCFR (M).
- 45 CFR §§164.400–414 (M).
- FDA postmarket cybersecurity guidance (2016) (M).
- Johner Institute and VDE material on IEC 62304 Edition 2, which is expected in 2027 and would replace classes A/B/C (V).

**Agents consulted:** REG-1, REG-2, SEC-1, SEC-2 and REG-3 completed. **RED-1, RED-2 and RED-3 failed on the usage limit with no output.** This is not legal advice.
