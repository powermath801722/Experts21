# t03-hipaa-fda-exposure

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 650s · turns 1 · cost $6.0890718999999995
- **Specialists consulted:** `reg-regulatory-strategist`, `sec-privacy-governance-officer`, `sec-device-security-architect`, `reg-pccp-specialist`, `red-device-pentester`, `red-adversarial-ml-tester`

## Prompt

> Audit our regulatory and privacy exposure end to end: wrist device (Cortex-M33, TrustZone) with on-device PPG AF detection and optional single-lead ECG; BLE to a phone app; phone syncs events, 30-s strips and hourly summaries to our cloud; partner-clinic clinicians review alerts; monthly retraining on uploaded strips with OTA model updates. Cover device/wellness/CDS boundary and product code, HIPAA vs FTC HBNR vs state law vs GDPR per data flow, waveform de-identification, §524B obligations, a STRIDE pass (firmware, pairing, phone, cloud, OTA/retraining), and the PCCP content so monthly retraining needs no new submission. Produce one exposure register (risk, regulation, component, severity, owner, mitigation, residual risk) and have the device pentester attack the OTA and pairing assumptions.

## Answer

# End-to-end regulatory and privacy exposure audit: wrist PPG-AF device with optional single-lead ECG, BLE to phone, cloud, clinic portal, monthly retraining and OTA

**Bottom line:** The design can be cleared, but four structural problems need fixing before submission.

1. **Intended use.** The PPG-AF and ECG features are devices. They fit two OTC 510(k)s: 21 CFR 870.2790 (QDB) and 870.2345 (QDA). The clinic portal fails CDS criterion 1, so it belongs inside the device boundary as a display-only component. If clinicians start triaging, escalating or promising response times, the product becomes 870.1025 monitoring and alarm, and the PCCP cannot fix that.
2. **No single privacy regime applies.** The same 30-s strip falls under HIPAA in the clinic path, where you are a business associate (BA), and under FTC HBNR, WA MHMDA and GDPR in the consumer path. Retraining on clinic PHI is not a BA function. It needs per-record authorization or consent and an Expert Determination; Safe Harbor cannot de-identify raw waveforms.
3. **The PCCP is feasible, but monthly release is not.** Write it as "a candidate at most every 28 days, release only on pass". Expect real releases every 6–12 weeks.
4. **The red team broke several security and retraining controls.** Rollback protection, the self-test, the default mcumgr OTA command surface, retraining intake, the quantization calibration set and the one-sided rollout monitoring all failed as designed. The fixes are listed below.

None of the controls has been tested. Nothing here is legal advice. Every regime and classification call needs qualified counsel.

## Integrated recommendation

1. **Claims and pathway.**
   - File a Pre-Sub, then two 510(k)s (QDB and QDA) with the PCCP inside them. Predicate lineage is DEN180042 and DEN180044; specific K-numbers still need to be pulled. (REG-1) [S102 M][S99 H][S100 H][S90 H]
   - Use "notification", not "monitoring", "diagnosis" or "alarm". Never state a clinician response time.
   - Hourly summaries stay general wellness only if they contain no AF, rhythm or burden content.
2. **Portal scope.**
   - Phase 1 portal shows device outputs only: no ranking, escalation or SLA.
   - Any prescription monitoring service is a separate Phase 2 submission: 870.1025 or De Novo, Enhanced documentation, and IEC 60601-1-8. (REG-1, REG-2) [S103 M][S94 M][S119 H]
3. **EU.**
   - Plan for MDR Rule 11 Class IIa, with IIb as a contingency.
   - The EU has no PCCP equivalent. Agree a predetermined change protocol with the notified body (MDCG 2020-3), otherwise ship a frozen EU model or a slower cadence. (REG-1, REG-2) [S110 M]
   - Build AI Act Art. 9–15 evidence into the technical file now.
4. **Privacy by data flow.** (SEC-2)
   - Tag every record at ingest with context (CLINIC or CONSUMER), jurisdiction and consent flags, and apply the strictest regime that could apply.
   - Sign BAAs (plus a subcontractor BAA with the cloud host) and Art. 28 DPAs with clinics before go-live.
   - Remove all third-party ad and analytics SDKs and enforce an egress allow-list in CI. This is the top FTC exposure (GoodRx/Premom/BetterHelp line). [S107 M][S108 M][S112 M][S105 H]
5. **Retraining data governance.** (SEC-2, REG-2, RED-1) [S105 H][S130 M]
   - A strip is eligible only with HIPAA §164.508 authorization or Expert Determination (US clinic), separate MHMDA "model improvement" opt-in (US consumer), or Art. 9(2)(a) explicit consent (EU).
   - Never claim raw strips are "de-identified". ECG identification is reported at 100% with 3–6 beats on curated data (M), and a 30-s strip holds about 30–50.
   - Keep a stable keyed pseudonym inside the enclave so patient-level splits hold (non-negotiable #1).
   - **Clinician review labels must never be used as training labels.** They are not blind to the device output, and that use also falls outside BA permitted uses.
6. **PCCP envelope.** (REG-2, refined by RED-1)
   - In scope:
     - M1: retrain weights at a fixed graph hash, arena size and SBOM.
     - M2: threshold, specified as an int8 code range whose dequantised probability is verified to lie in [a, b].
     - M3: PTQ recalibration on a **separately curated, versioned calibration set (not field uploads)**, with a per-tensor scale-drift gate.
   - Everything else needs a new submission: architecture, ops, precision, DSP, SQI, episode logic, alarm routing, new class or population, ECG/PPG role change, SOUP or toolchain changes.
7. **PCCP acceptance criteria.** All are conjunctive, int8 on target, and judged on patient-bootstrap CI bounds against the **original cleared model (v0)**. (REG-2, RED-1; margins pending VAL-1 sign-off)
   - Performance: Se δ 3 pp overall and 5 pp per subgroup; Sp δ 0.5 pp; false notifications per user-day RR ≤1.10; coverage ≥ v0 − 2 pp; intersectional subgroups with a minimum n.
   - Change control: cumulative churn vs v0 ≤10%; bit-exact parity with 0 mismatches.
   - Resources: energy ≤ v0 × 1.05.
   - Robustness and security: a physically plausible perturbation library, an SQI-false-pass bound, a trigger sweep, custodian-held secret canaries, reproducible training, and a membership-inference audit of both the model and its diff from the previous release.
8. **Retraining intake hardening.** (RED-1, RED-2)
   - A device signature proves origin, not that the physiology is real.
   - Add PPG–ECG coupling and liveness screens.
   - Replace per-patient caps with **per-cluster caps** (account, phone, payment, lot).
   - Require ≥50% of each cycle's new data from identity-verified cohort participants with concurrent ECG.
   - Plant seeded gold strips for each adjudicator.
   - Log selection propensity and run ECG-prompted random windows to counter the feedback loop where the model's own positives dominate training.
9. **Rollout.** Randomised staged rollout (5% → 25% → 100%) with **two-sided** sequential stopping. A drop in the notification rate, or a rise in the missed-AF proxy (a user-initiated ECG classified AF with no prior PPG notification), must also halt it, because a suppression backdoor looks like an improvement. (RED-1, REG-2)
10. **OTA and boot.** (SEC-1, with RED-2 fixes)
    - Use separate HSM keys (M-of-N quorum, offline root) for firmware and model images, a manifest carrying the PCCP modification ID, and A/B slots.
    - **Add a per-release monotonic model-version floor in TF-M protected storage**, separate from the rarely bumped OTP epoch counter.
    - **Compile out mcumgr shell, fs, os-reset and img-erase/confirm** in production and assert this in CI.
    - Treat the boot self-test as an **integrity control only**.
    - Enforce `min_fw_version` atomically so a model never runs against an incompatible DSP or runtime ABI.
11. **Pairing and link.** (SEC-1, RED-2) [S133 H][S127 H]
    - LESC Secure-Connections-Only with Numeric Comparison. Use NFC OOB if there is no display, never Just Works.
    - Every GATT characteristic, including SMP/DFU, requires authenticated encryption and rejects writes before encryption (BLESA).
    - App-layer AEAD from device to cloud, with the nonce counter persisted in TF-M storage.
    - Single bond, opened only by a button press.
12. **§524B package.** Every artefact is currently missing: threat model and DFDs, CVSS-scored risk assessment linked to ISO 14971, multi-patient and patchability views, SBOM per release (device, phone and cloud, with VEX), CVD and patch SLA, an independent pentest, and labelling. Build it now. (SEC-1) [S96 H][S97 H]

## Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Monthly cadence vs evidence and EU route | Business: monthly. REG-2: a cycle takes about 5–6 weeks. REG-1: MDR significant change for each update | PCCP says "candidate ≤ every 28 days, ≤1 version in rollout, release on pass". Default to quarterly unless drift is shown. EU gets a frozen model or an agreed change protocol | Regulatory, then clinical validity | M; REG-2, REG-1 |
| Anti-rollback counter economy vs blocking reinstall of a worse model | SEC-1: bump OTP only at epochs (≈126 increments over 7 years would exhaust it). RED-2: any model in the same epoch can be freely reinstalled | Separate TF-M-stored version floor that advances on every release. OTP epoch stays rare. Rollback means re-signing the earlier model as a roll-forward | Safety > feasibility | M until hardware-tested; SEC-1, EMB-2 |
| Self-test as release assurance | SEC-1 and REG-2: confirm the image on the golden-vector self-test. RED-1 and RED-2: the golden vectors are known (self-check only), so a backdoored model passes | Self-test = integrity only. Behavioural assurance comes from off-device secret canaries and the trigger sweep | Safety | M; RED-1, REG-2 |
| Clinic data as training labels | REG-2: partner-clinic data allowed under a BAA. RED-1: labels are not blind to the device output. SEC-2: a BA cannot use them for product improvement | Clinic review is used for post-market surveillance only. Training labels come from blinded adjudicators | Regulatory/legal + clinical validity | L; SEC-2, VAL-2 |
| M3 calibration set source | REG-2: sampled from training data. RED-1: one poisoned window can set the activation ranges and hurt low-perfusion and darker-skin users | Curated, versioned design input plus a scale-drift gate | Clinical validity (subgroup) | L; TML-2 |
| Rollout monitoring | REG-2: stop on rises in false notifications, PPV or coverage. RED-1: suppression reads as improvement | Two-sided bands plus the missed-AF proxy | Safety | M; VAL-1 |
| Cluster-linkage poisoning defence vs data minimisation | RED-1: link account, phone and payment. SEC-2: minimise identifying metadata (non-negotiable #8) | Link in a segregated enclave with a retention limit. Don't export the linkage keys | Safety > privacy, but only with controls. **Flag for human risk acceptance** | M; SEC-2, SEC-1 |
| DP-SGD for privacy and Sybil-resistance vs per-class sensitivity | SEC-2 and RED-1: DP is useful. SEC-2 and RED-1 also note DP disproportionately hurts rare classes and minority subgroups | DP only if it passes every per-class and subgroup NI gate on int8. Phase 1 uses the MIA gate without DP | Safety/validity > privacy | **Unresolved**; TML-3, SEC-2 |
| Liveness and ACC–PP coherence screens vs coverage and fairness | RED-1: add them. They also risk discarding real low-perfusion AF | Re-baseline coverage at v0 and report rejection rate per subgroup | Safety vs validity, needs quantifying | **Unresolved**; SIG-3, CLN-3, VAL-3 |
| AI Act Annex I date | [S111]: 2 Aug 2027. REG-1 web check: Digital Omnibus moves it to 2 Aug 2028 (V) | Plan to 2027 until the Official Journal is checked (the conservative choice) | Regulatory | L; REG-1 |
| Portal commercial value vs display-only scope | Partner clinics want triage. REG-1 and REG-2: that creates monitoring and alarm obligations | Display-only in Phase 1. PRD was not consulted, so this is a business decision for a human | Regulatory > product | M; PRD-2 (gap) |

## Exposure register

Severity is H/M/L from the specialists' qualitative ratings. It has **not** yet been scored with ISO 14971 or CVSS; that is REG-3's next action. Residual ratings assume the mitigation is implemented and verified.

| # | Risk | Regulation | Component | Sev | Owner | Mitigation | Residual |
|---|---|---|---|---|---|---|---|
| **Regulatory / boundary** | | | | | | | |
| 1 | Monthly model shipped without an authorised PCCP or outside its envelope (adulterated/misbranded) | FD&C §515C [S97 H]; PCCP guidance [S90 H] | Retraining, OTA | H | REG-2 | PCCP in the first 510(k). Graph, arena and SBOM identity gate. Release checklist | L–M |
| 2 | Portal scope creep into prescription monitoring (870.1025, IIb, Enhanced documentation, 60601-1-8) | [S99 H][S103 M][S94 M][S110 M] | Clinic portal | H | REG-1 / PRD-2 | Display-only Phase 1. Ban SLAs. Pre-Sub for Phase 2 | M |
| 3 | EU significant change on each retrain | MDR / MDCG 2020-3 (new); AI Act Art. 43(4) | EU SKUs | H | REG-1 | Agreed change protocol with the notified body, or frozen EU model | M–H |
| 4 | Off-label monitoring, diagnosis or AF-burden claims, including in hourly summaries | [S100 H] | App, marketing, clinic materials | M–H | PRD-2 | Banned-terms list, claims matrix, regulatory sign-off | L–M |
| 5 | Predicate mismatch (INT8 TinyML, portal, OTA) leads to NSE or De Novo | 510(k) substantial equivalence [S102 M] | Whole system | M | REG-1 | Pre-Sub, nearest K-numbers, on-target evidence | M |
| 6 | Safety rollback not handled as a correction or MDR report | 21 CFR 806/803 (new) | Post-market | M | REG-3 | Pre-specified reportability decision tree | L |
| 7 | Relying on stale guidance (CDS Jan 29 2026, possible Aug 2025 PCCP revision, AI Act date) | [S99 H][S90 H][S111 V] | Regulatory file | M | REG-1 | Quarterly re-verification log | L |
| **Privacy** | | | | | | | |
| 8 | Health events leak through third-party SDKs | FTC HBNR, §5; MHMDA; CCPA; GDPR + ePrivacy | Phone app (F6) | H | SEC-2 | Ban ad/analytics SDKs, egress allow-list in CI, traffic capture | L |
| 9 | Acting as a BA without BAAs (clinics, cloud host) | HIPAA §164.502(e)/504(e) | Sync, portal (F3/F4) | H | SEC-2 | Clinic onboarding blocked until signed. Context tags | L |
| 10 | Clinic PHI used for retraining without authorization or Expert Determination | HIPAA; §5 | Retraining (F5) | H | SEC-2 / TML-4 | Per-record eligibility filter, BAA de-identification clause, audited corpus composition | M |
| 11 | No EU Art. 9(2) basis for retraining; processor becomes controller | GDPR Arts 6, 9, 28(10), 35 | F5 | H | SEC-2 | Explicit consent, DPIA, Art. 26/28 terms | M |
| 12 | Missing separate MHMDA/NV/CT consents (private right of action in WA) | MHMDA [S108 M] | F3–F5 | H | SEC-2 / PRD-2 | Separate consents to collect, share with clinic, and improve the model | M |
| 13 | Waveforms claimed as "de-identified"; biometric re-identification | HIPAA §164.514 [S105 H]; §5; GDPR Recital 26; NN#8 | F5, labelling | H | SEC-2 | Expert Determination with controlled-environment scope, enclave, no raw export, matching test | M |
| 14 | Multi-patient breach of the waveform store or cross-tenant portal access | HIPAA (60 d), HBNR (60 d), GDPR (72 h) | Cloud (F3–F5) | H | SEC-1 / SEC-2 | KMS, per-tenant keys, row-level security, FIDO2 MFA, authz tests in CI, multi-regime incident runbook | M |
| 15 | Phone backups, logs or lock screen expose strips | HBNR; GDPR | Phone storage (F2) | M | SEC-1 | Keystore, backup exclusion, generic notifications | L |
| 16 | Shipped model or monthly diffs leak membership | GDPR (EDPB Op. 28/2024); FTC; MHMDA | OTA model (F7) | M | SEC-2 / RED-1 | LiRA audit of model and diff (TPR ≤1% at FPR 0.1%), canaries, unlearning policy | M |
| 17 | Retention for the design history file and PCCP reproducibility vs erasure requests | GDPR Art. 17; QMSR [S98 H] | F5 | M | REG-3 / SEC-2 | Retention schedule, separate key, exclusion from future cycles | M |
| 18 | EU→US transfer basis lost (DPF appeal C-703/25 P) | GDPR Ch. V | F3–F5 | M | SEC-2 | EU-region hosting and enclave, SCCs plus transfer impact assessment | L |
| **Security / §524B** | | | | | | | |
| 19 | §524B package incomplete, leading to refuse-to-accept | §524B [S97 H][S96 H] | Submission | H | SEC-1 / REG-3 | Full checklist (SEC-1 §c) | L once done |
| 20 | Signing-key or CI compromise pushes an AF-suppressing model to the whole fleet | §524B; ISO 14971 | OTA / CI | H | SEC-1 | HSM M-of-N, offline root, separate keys, revocation slots, SLSA provenance, staged rollout | M |
| 21 | Same-epoch reinstall of a worse model (epoch-only counter) | [S96 H] | Bootloader | H | SEC-1 / EMB-2 | TF-M version floor | M until hardware-tested |
| 22 | Default mcumgr groups reachable (erase, reset, confirm), so a phone can brick or freeze the device | [S96 H][S127 H] | BLE SMP/DFU | H | EMB-2 | Compile out unused groups, authz token, CI enumeration | L |
| 23 | BLESA write-before-encrypt, Just Works fallback, method confusion | [S133 H] | BLE | H | SEC-1 / EMB-2 | SC-only plus Numeric Comparison, authenticated permissions on every characteristic | L |
| 24 | AEAD nonce reuse after battery pull or factory reset | HIPAA; [S96 H] | Device crypto | H | SEC-1 / EMB-3 | Counter persisted before use, new key epoch on reset | L |
| 25 | SweynTooth-class stack crash stops acquisition | [S127 H]; §524B(b)(2) | BLE stack | H | EMB-2 | Controller isolation, fuzzing, watchdog that keeps acquisition running, patch SLA | M |
| 26 | Glitch bypass of APPROTECT or MCUboot verification on this silicon | [S96 H] | Boot/debug | M | SEC-1 / HWP-1 | Hardened silicon revision, fault-injection hardening profile, no fleet secret | M (unverified) |
| 27 | Factory key-provisioning trust root unproven | §524B [S97 H] | Manufacturing | H | SEC-1 | Secure provisioning line, no escrow, provisioning attestation | M (unverified) |
| 28 | SOUP and SBOM incomplete (device, phone SDKs, training pipeline) | NN#6; IEC 62304 [S114 H] | All | H | SEC-1 / EMB-1 | SBOM per release with end-of-support dates and VEX | L |
| 29 | Silent loss of monitoring (jamming, OS kills app, outage, OTA gap) | IEC 60601-1-8 [S119 H] | BLE, phone, cloud | H | CLN-4 (not consulted) | Technical notifications, "last analysed" status, store-and-forward | M |
| **Retraining integrity / clinical validity** | | | | | | | |
| 30 | Sybil or clean-label physical poisoning (signed but fake physiology) | §515C; §524B; TIR34971 [S117] | Intake | H | TML-4 / REG-2 | Cluster caps, ≥50% verified cohort, coupling and liveness screens | M |
| 31 | Unknown-trigger backdoor passes the gates | §524B [S96 H] | Training, release | H | SEC-1 / RED-1 | Spectral and activation screening, trigger sweep, reproducible training, secret canaries, two-sided rollout | M |
| 32 | M3 calibration poisoning or threshold-code drift | PCCP; IEC 62304 | Quantization | H | TML-2 / EMB-1 | Curated calibration set, scale-drift gate, int8-code threshold, ±1 LSB vectors | L |
| 33 | Feedback loop entrenches subgroup false negatives | [S91 M]; GMLP [S93 M] | Upload policy | H | VAL-3 | Inverse-propensity weighting, ECG-prompted random windows, missed-AF proxy | M |
| 34 | Locked test set worn down by monthly queries; test patient reappears in training | NN#1 | Locked test set | M | VAL-1 / RED-3 | One query per cycle, query ledger, hashed exclusion list including biometric matching | L–M |
| 35 | Small specificity loss collapses PPV (1 pp Sp ≈ −10 pp PPV at 2% prevalence) | [S90 H] | M2 threshold | H | VAL-1 | Sp δ 0.5 pp, false-notification RR gate | M |
| 36 | SQI-bypass signals (taps, tremor) | ISO 14971 | SQI | M | SIG-3 | ACC–PP coherence, SQI-false-pass criterion | M |

## Quantities and budgets

- **Cycle length:** about 5–6 weeks, including a rollout of ≥21 days. (REG-2)
- **Test-set sizing:** ±2.5 pp on Se 0.95 needs about 292 AF-positive patients. 60 per subgroup gives about ±5.5 pp. (REG-2)
- **PPV at 2% prevalence:** Sp 98% gives about 49%; Sp 97% gives about 39%. (REG-2)
- **Rollout power:** 500 users × 14 days = 7,000 patient-days, about 140 baseline false notifications. (REG-2)
- **Sybil arithmetic:** 20 devices bypass the per-patient cap and supply 10% of a cycle's data, at a cost under USD 10k (V). (RED-1)
- **Adjudicator manipulation:** a 3% targeted label flip moves κ only from 0.90 to about 0.84, which still passes. (RED-1)
- **Churn compounding:** up to 46% of decisions can change in a year at ≤5% per cycle, hence the ≤10% cumulative cap against v0. (RED-1)
- **Anti-rollback counter:** about 126 increments over 7 years if bumped on every release, which may exhaust OTP (part-specific, V). (SEC-1)
- **Numeric Comparison:** MITM success about 10⁻⁶ per pairing attempt. (SEC-1)
- **Re-identification:** a 30-s strip holds about 30–50 beats, against 3–6 needed for ECG identification. (SEC-2)
- **Breach clocks:** HIPAA ≤60 days; HBNR ≤60 days; GDPR 72 h. (SEC-2)
- **Proposed patch SLA:** communicate within 30 days and remediate within 60 days for uncontrolled risk (M, verify). (SEC-1)

## Unresolved dissent and open questions

- **DP-SGD vs per-class sensitivity, and liveness screens vs coverage and fairness.** Neither has been quantified (TML-3, SIG-3, VAL-3).
- **Cluster linkage vs minimisation.** This needs a human risk-acceptance decision.
- **Counsel questions:**
  - Can a BA keep a parallel consumer copy of a clinic strip?
  - Does monthly retraining count as HIPAA research?
  - Can GDPR Art. 9(2)(i) cover performance-improving retraining?
  - Does OTA telemetry fall under MHMDA?
  - Can one 510(k) carry both OTC and prescription-only components?
- **To verify (V):**
  - Whether an Aug 2025 revision of the PCCP guidance exists.
  - The exact wording of the Jan 2026 CDS and wellness guidance.
  - The AI Act Omnibus date in the Official Journal.
  - HIPAA Security Rule final (target July 2027).
  - Predicate K-numbers.
- **Design facts still open:**
  - Does the wrist device have a display? This decides Numeric Comparison vs NFC OOB.
  - Exact MCU and silicon revision. RED-2 assumed nRF54L15 from an earlier session; SEC-1 lists candidates.
  - Is ACC an input to the model?
  - How are field PPG strips labelled when there is no concurrent ECG?
- **Unverifiable without hardware:** glitch resistance, nonce persistence, stack-fuzz continuity, provisioning-line security.

## Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Score all 36 rows with ISO 14971 and the CVSS medical rubric, link them to hazards H1–H4, and assemble the §524B package | REG-3 | This register |
| Rewrite the PCCP with RED-1's text in §c (provenance, labels, calibration, threshold, statistical, robustness, privacy and field-monitoring gates) | REG-2 | VAL-1 margins |
| Confirm margins, minimum n for intersectional subgroups, α-spending and two-sided bands | VAL-1 | REG-2 draft |
| Version floor, mcumgr lockdown, nonce persistence, manifest ordering | SEC-1 / EMB-2 | MCU choice |
| Hardware pentest in RED-2's order: SMP surface → OTA negative/rollback matrix → pairing suite → fault injection → fuzzing → nonces → analog injection → cloud IDOR → provisioning | RED-2 | First build |
| Shadow-cycle drills: Sybil cohort, planted backdoor, calibration poisoning, drift chain | RED-1 / TML-4 | Pipeline |
| Eligibility filter, stable pseudonym, Expert Determination, DPIA, BAAs and DPAs | SEC-2 / TML-4 | Counsel |
| Decide portal scope and Phase 2 intent | PRD-2 (not consulted) | REG-1 |
| Technical-alarm design for silent monitoring loss | CLN-4 (not consulted) | SEC-1 |
| Audit the locked-test-set governance and the exclusion list | RED-3 (not consulted) | REG-2 |
| Pre-Sub covering codes, portal boundary, PCCP scope and documentation level | REG-1 | All of the above |

## New sources (not yet in docs/10-sources.md; for a human to review)

- **REG-1:**
  - Digital Omnibus on AI (Annex I date moved to 2 Aug 2028) (V).
  - FDA MDDS guidance, 2022 (M).
  - Secondary analyses of the Jan 2026 CDS and wellness guidance by Covington, Cooley, DLA Piper and others (V).
  - MDCG 2020-3 (M).
  - AI Act Art. 43(4) and Art. 10(5) (M).
- **SEC-2:**
  - HHS RIN 0945-AA22 schedule (V).
  - HBNR final rule 89 FR 47028 (H).
  - EDITH arXiv:2102.08026 and ECGXtractor arXiv:2204.03992 (M).
  - PPG biometrics arXiv:2508.13690 and Sensors 2025;25:7586 (V).
  - Latombe T-553/23 and C-703/25 P (M/V).
  - NYHIPA S.9269 (V).
  - 74 FR 19006 (M).
  - FTC GoodRx, Premom and BetterHelp enforcement actions (M).
  - AHA v. Becerra (M).
  - BIPA and CUBI; NV SB370; CT SB3; CCPA regulations (M/V).
  - EDPB Opinion 28/2024 and Guidelines 01/2025 (M).
  - CJEU C-413/23 P (V).
  - WP216 (M).
  - Zhu 2019; Bagdasaryan 2019; Shokri 2017 (M).
  - ePrivacy Directive Art. 5(3) (M).
- **SEC-1 / RED-2:**
  - FDA postmarket cybersecurity guidance, 2016 (M).
  - Method Confusion, CVE-2020-10134 (H).
  - CVE-2020-26558 (H).
  - BLESA, WOOT 2020 (M).
  - CVE-2020-27211, nRF52 APPROTECT glitch (H).
  - TF-M, MCUboot and Zephyr mcumgr documentation (M).
  - SLSA v1.0 (M).
  - OWASP MASVS v2 (M).
- **REG-2:**
  - Dwork 2015, reusable holdout (M).
  - 21 CFR 803/806 (M).
  - FDA media 187905, possible PCCP revision (V).
- **RED-1** (all V, from recall, not retrieved):
  - BadNets; Chen 2017; Poison Frogs; label-consistent backdoors.
  - Spectral Signatures; Neural Cleanse; Goldwasser 2022; Qu-ANTI-zation.
  - Sybil attack; Ladder.
  - Ensign 2018.
  - LiRA; Secret Sharer; Updates-Leak.
  - Tramèr 2016.
  - McMahan 2018, user-level DP.
  - Madry 2018, PGD.

## Agents consulted

- **REG-1 `reg-regulatory-strategist`:** function-by-function device/wellness/CDS boundary, QDB/QDA pathway and intended-use text, list of claims to avoid, EU MDR and AI Act position, 15 register rows.
- **SEC-2 `sec-privacy-governance-officer`:** a 7-flow × 5-regime matrix, the dual-regime handling of a single strip, why Safe Harbor fails, the Expert Determination plan, the retraining eligibility filter, FL/DP position, 18 register rows.
- **SEC-1 `sec-device-security-architect`:** STRIDE across firmware, BLE, phone, cloud and OTA/retraining; §524B checklist (all artefacts missing); 20 assumptions for the pentester; 18 register rows.
- **REG-2 `reg-pccp-specialist`:** PCCP scope (M1–M3 in, everything else out), a 19-criterion acceptance table, impact assessment, cadence analysis and abort triggers.
- **RED-2 `red-device-pentester`** (challenger): design-level attack on all 20 assumptions. Found the epoch-counter contradiction, the default mcumgr groups, the known golden vector, analog signal injection, the model/firmware ordering race and the provisioning trust root. Gave a pentest order for before submission.
- **RED-1 `red-adversarial-ml-tester`** (challenger): broke the per-patient cap (Sybil), the self-test, the calibration-set sourcing, the one-sided monitoring and the use of clinician labels. Supplied PCCP protocol text and drills.
- **Not consulted (gaps):**
  - REG-3: formal severity scoring.
  - RED-3: audit of the evidence and test set.
  - PRD-2: portal business scope.
  - CLN-4: technical alarms.
  - VAL-1: margin sign-off.

  All five are listed in Next actions.
