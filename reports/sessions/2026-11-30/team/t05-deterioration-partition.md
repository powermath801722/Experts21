# t05-deterioration-partition

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 831s · turns 1 · cost $14.752250199999999
- **Specialists consulted:** `cln-hemodynamics-physiologist`, `cln-alarm-safety-specialist`, `sig-sqi-fusion-engineer`, `cln-optical-physiology-specialist`, `tml-biosignal-ml-architect`, `hwp-power-characterization-engineer`, `emb-firmware-architect`, `sec-device-security-architect`, `sec-privacy-governance-officer`, `reg-pccp-specialist`, `val-clinical-validation-scientist`, `red-adversarial-ml-tester`, `red-evidence-leakage-auditor`, `prd-systems-architect`

## Prompt

> Post-surgical ward patients wear an ECG + PPG patch for 72 h; warn nurses of deterioration (hypotension proxy, shock-index proxy, rising respiratory rate, falling SpO2) 15–60 min early with ≤ 2 actionable-alarm-equivalents per patient-day. Compare (A) all on patch, (B) features on patch + model on hub, (C) raw upload + cloud model on energy, BLE bandwidth, alarm latency and link-loss behaviour, model size, privacy, cyber surface and change governance (PCCP vs new submission). Define labels/features from MIMIC/VitalDB with subject-level splits and the evaluation (lead time, sensitivity, alarms/patient-day, calibration, decision curves). Pick a partition as an ADR and include an adversarial review of SQI and low-perfusion failure modes.

## Answer

# Which compute partition should a 72 h post-surgical ECG + PPG patch use to warn nurses 15–60 min before deterioration within ≤ 2 actionable alarms per patient-day? With labels, evaluation, an ADR and an adversarial review of signal quality and low perfusion

**Bottom line:**
- **Use the hub-primary hybrid.** The patch computes features and signal-quality index (SQI) values. An on-premises ward hub runs the one deterioration model and the alarm logic. The patch also runs a fixed red-flag fallback that alarms only when the hub path is down. The cloud is used for training only, never for inference.
- **No option is good as a pure partition.**
  - **B alone** has no detection during link or hub loss, so it is rejected on safety grounds.
  - **C** puts the WAN and cloud inside the alarm path, holds the most patient data and has the largest cyber exposure.
  - **A** cannot see the context that makes hypotension and shock index detectable (non-invasive BP readings, nurse observations, drugs from the hospital record). Its memory budget also fails to fit at the top of the estimated range.
- **Energy does not decide between them.** A and B draw about 232 µA each. C draws about 274 µA, and only with BLE data-length extension. The real battery threat is the LEDs in low-perfusion patients, at 2.2–4.4 mA, which kills the patch in under 72 h whatever the partition.
- **Not ready for a pivotal study.** The evidence auditor (RED-3) found leakage from cohort definitions that look into the future and dataset conflicts. The adversarial tester (RED-1) found four ways the system can silently miss deterioration, each caused by the deterioration itself. Fix both sets first.
- **You need to sign off one point.** The rule-based fallback was chosen over an ML fallback for regulatory and validation reasons. On safety alone the ML fallback scores slightly higher, so this is a lower priority overriding a higher one.

## Integrated recommendation

1. **Partition (ADR-PRD1-001, option "H-R").** Weighted scores out of 100: H-R 73.8, ML-fallback hybrid 68.6, B 67.6, A 64.4, C with on-premises fallback 53.6. B alone and C without a fallback were ruled out before scoring (PRD-1, CLN-4, SEC-1).
   - **Patch:**
     - Fixed-point DSP, features, SQI and fixed red-flag rules.
     - An on-patch GBDT that runs in shadow mode only and never alarms. It is roughly 124 kB flash, under 2 kB SRAM and under 1 µA (TML-1).
     - Features are buffered through link gaps and backfilled when the link returns.
   - **Hub tier:**
     - Defined as any on-premises compute node meeting a spec, so moving it between hardware is not a change of tier (needs Pre-Sub confirmation, V).
     - Runs a LightGBM or small TCN over 6–24 h of history plus hospital-record inputs, with a validated mode for when those inputs are missing.
     - Owns the alarm logic and supervises loss of monitoring.
   - **Cloud:** development cohort, PCCP retraining and OTA signing only.
   - **Lock the tiers now.** Moving inference between tiers later requires a new submission (REG-2 [S90] H).
   - **Freeze feature schema v1** with every candidate feature from the existing sensors already in it, so later hub-model changes stay inside the PCCP (PRD-1, REG-2).
2. **Safety guardrails are requirements, not options.**
   - N+1 gateways per ward.
   - A signed heartbeat from patch to hub that carries the current alarm state.
   - Loss of monitoring detected within 30 s, raised by the last healthy node upstream of the failure, and never by the failed patch itself.
   - A ward-wide hub-loss alarm sent over a path that does not depend on the hub.
   - Alarms delivered through a distributed alarm system with technical confirmation.

   (CLN-4, EMB-2, SEC-1; [S119] H, clause details V.)
3. **Alarm design.**
   - The 15–60 min warning is a **MEDIUM physiological alarm condition**, not an information signal (CLN-4, V).
   - One actionable-alarm-equivalent (AAE) is one interrupting alarm episode: HIGH and MEDIUM count 1.0, LOW counts 0.5.
   - False alarms and technical alarms both count.
   - Acceptance: point estimate ≤ 1.6 and upper 95% CI ≤ 2.0 on the **locked test set**, not on validation (CLN-4, RED-3 [S33] H).
   - Only the composite head drives alarms. The per-target heads provide the explanation shown with the alarm (TML-1).
4. **Labels, from MIMIC-III matched / CareVue and VitalDB (CLN-2, adjudicated by RED-3).**
   - **T1 hypotension:** arterial-line MAP < 65 mmHg for ≥ 5 min. Sensitivity analyses at ≥ 1 and ≥ 15 min.
   - **T2 shock index:** HR / beat-wise SBP ≥ 1.0, counted only as a new crossing.
   - **T3 respiratory rate:** ≥ 25/min, or ≥ 21/min with a rise of ≥ 6 over the 60-min median. Non-ventilated periods only, from impedance RR. VitalDB is excluded for this target.
   - **T4 SpO₂:** ≤ 91% for ≥ 5 min, censored after FiO₂ escalation.
   - **Composite:** NEWS2 ≥ 7, NEWS2 ≥ 5 with a rise of ≥ 2, vasopressor start, new ventilation, or death.
   - **Framing:** landmark predictions; positive if onset falls in (t+15, t+60] min; 30-min blanking after an event.
   - **Required fixes:**
     - Eligibility must be **time-varying and causal**. Stay-level "ward-like" or vasopressor exclusions condition on the future and inflate results (RED-3 L-01).
     - Report four treatment-label variants: treatment as positive, as IPCW-censored, as negative, and composite-with-rescue (RED-3 §3).
     - Every target shares a signal with the model inputs. HR is in both SI and PAT, the impedance label and EDR share electrodes, SpO₂ comes from the same probe as the PPG, and NEWS2 is built from charted vitals. Each target must therefore beat a current-value-plus-slope persistence baseline, with a paired patient-bootstrap test. T2 must be stratified into SBP-driven and HR-driven events (RED-3 L-06–L-09).
5. **Features** (CLN-2, CLN-3, SIG-3):
   - Heart rate and HRV.
   - PAT (R-peak to PPG foot), trend only, because on the chest it is dominated by the pre-ejection period.
   - **Relative** perfusion index (PI).
   - Respiratory rate fused from EDR, RSA, PPG respiratory modulation and ACC, with ACC and EDR treated as **one** correlated source (RED-1 R8).
   - SpO₂ trend as an input to the composite only.
   - ACC posture and activity.
   - The SQI vector plus a missingness mask that is neutral or monotone (RED-1 R6).
   - **No numeric SpO₂, BP or shock-index output in v1** (CLN-3, RED-3).
6. **Splits.**
   - Split by person: MIMIC `subject_id`, VitalDB patient ID rather than caseid, and PulseDB mapped back to its source (VAL-2).
   - **Never test MIMIC-III against MIMIC-IV.** They share 2008–2012 patients under IDs that cannot be linked.
   - **Drop the MIMIC-IV temporal test.** The waveform database has about 198 patients (RED-3 L-02).
   - Split VitalDB by subject into a pretraining pool and a locked hold-out. Today it is assigned to both roles (RED-3 L-04).
   - Use nested development: grouped CV for model selection, validation for calibration and the alarm-logic grid, and the test set only for acceptance (RED-3 L-13).
   - Distill the patch student only from out-of-fold teacher outputs (RED-3 L-12).
7. **Evaluation.** All metrics are computed on the deployed artefact, with latency, dropout and missing-hospital-record conditions replayed (VAL-2, non-negotiable 2).
   - **Sensitivity:** event-level at 15, 30 and 60 min lead. Matching window [t_e−60, t_e−15]. Late and premature alarms are reported separately. Reported both intention-to-monitor and conditional on coverage.
   - **Alarm burden:** total and false alarms per patient-day, time in alarm, and coverage split into worn, analysable, model-active and transmitted (SIG-3).
   - **PPV** shown across λ = 0.02–0.2 events per patient-day.
   - **Calibration:** calibration-in-the-large, slope, ECE and curves at landmarks.
   - **Decision curves:** p_t 2–30%, compared with NEWS2 resampled to ward cadence and with the persistence baseline.
   - **Uncertainty:** 2,000-replicate patient cluster bootstrap.
   - **Subgroups:** with an "insufficient data" rule below the minimum n. Pigmentation (ITA + Monk scale) only from prospective data.
8. **Study ladder** (VAL-2):
   1. Retrospective (TRIPOD+AI).
   2. Target-device cohort with arterial lines, 50–150 patients.
   3. DECIDE-AI silent mode on the ward, 150–300 patients. This measures ward λ and AAE, and its data become the frozen PCCP acceptance set (RED-3 L-22).
   4. Pivotal, about 200 events per target.
   5. Post-market.

   A ward reference standard for T1 and T2 (frequent or continuous non-invasive BP) must be defined before the pivotal, or the ward claims must be restricted (RED-3 L-18).
9. **SQI and low-perfusion fixes that block the pivotal** (RED-1 must-fix 1–7):
   1. Anchor the PI baseline and stop it ratcheting downward.
   2. Add an explicit "pulse lost, ECG clean, contact intact" state that **alarms**.
   3. Exclude ECG-gated ensemble pulses from the ECG–PPG agreement check and the PI baseline, verified by an optical-occlusion bench test.
   4. Never compute trend features from carried-forward values. Escalate when SQI fails during an adverse trend.
   5. Make the missingness mask neutral or monotone.
   6. Rebuild the coverage watchdog as a sliding fraction with hysteresis, and re-budget it.
   7. Specify fixed-point behaviour for degenerate inputs and add golden vectors at threshold ±1 LSB.

   Also mandatory: a skin thermistor and AFE proximity detection (CLN-3, RED-1).
10. **Energy and hardware** (HWP-2):
    - Cap LED/AGC at ≤ 1.0–1.4 mA.
    - Run red/IR in SpO₂ bursts, for example 30 s every 5 min.
    - Use a 250–300 mAh LiPo, not a coin cell.
    - **Gating design-verification criterion:** ≥ 96 h at the P99 LED profile, measured on the production build including the raw ring buffer.
    - When the AGC hits its ceiling, emit a low-perfusion state. Do not silently drop coverage (SIG-3, RED-1 R12).
11. **Privacy** (SEC-2):
    - Raw ECG is biometric PHI.
    - Raw snippets stay in the hospital: triggered windows around alarms plus 1–5% random audit sampling, encrypted, and crypto-erased unless flagged for adjudication.
    - Expert Determination before any waveform leaves the hospital.
    - MIMIC stays in a credentialed enclave with no third-party API or LLM egress.
    - Verify the VitalDB licence before commercial use.
12. **Cyber** (SEC-1):
    - Code and model signing keys in an HSM with two-person release.
    - Pairing via LE Secure Connections with OOB through QR or NFC; Just Works is forbidden. App-layer AES-CCM on top.
    - Authenticated hub-to-nurse-system integration; unauthenticated MLLP is the cheapest attack.
    - Patch OTA only while the patch is unassigned to a patient.
    - The hub tier is safety-critical: verified boot, read-only rootfs, signed containers.
13. **Regulatory** (REG-2; not legal advice):
    - The likely path is a 510(k) under 21 CFR 870.2210 (Acumen HPI DEN160044, eCART K233253), with De Novo as the fallback (V). Settle it in a Pre-Sub.
    - **Inside the PCCP:** threshold and persistence tuning within ranges, retraining with the same architecture, bounded architecture changes, SQI thresholds, and activating features already in the schema.
    - **New submission:** new targets or sensors, moving tiers, SpO₂ calibration changes, promoting the shadow GBDT to an alarming function.
    - **EU:** MDR Class IIb and AI Act high-risk.

## Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| A vs B vs C | A: EMB-2, SEC-1 (continuity, smallest surface). B: TML-1, REG-2, SEC-2, CLN-2 (context, agility, burden). B only with a fallback: CLN-4 | Hub-primary hybrid (H-R). A can't observe BP context and its SRAM fails at the top of the range. C is a fleet-wide single point of failure | Safety (context and continuity both needed), then regulatory | Hub becomes safety-critical infrastructure, partly passed to the hospital (RA-3) / PRD-1, REG-1 |
| **Rule fallback (H-R) vs ML fallback (H-ML)** | PRD-1 picks H-R on regulatory and validation grounds. On safety criteria H-ML scores 30.4 vs 27.4. RED-1 flags switch chatter and parity risk with two ML models | **Precedence says H-ML by default. H-R is adopted only if a human signs RA-1.** The shadow GBDT plus trigger T1 provide the evidence for a v2 upgrade | Lower tier (regulatory) overriding higher (safety): **human risk acceptance required** | Degraded-mode sensitivity loss, assumed ≤ 2% of patient-time (V) / clinical safety officer + REG-3 |
| Coverage-alarm budget | CLN-4 allocates 0.10 AAE/day. RED-1: one LOW + MEDIUM pair = 1.5 AAE, so the allocation is infeasible | Sliding-fraction watchdog. Core-monitoring loss stays a LOW technical alarm (≤ 30 min unannounced, never suppressed). Per-parameter unavailability becomes a display, not an alarm. CLN-4 re-budgets, which lowers the 0.75 share for early warnings | Safety (technical alarms never suppressed to meet budget) | Fewer early warnings within budget / CLN-4 |
| Alarm-rate acceptance | CLN-4 upper CI ≤ 2.0; VAL-2 ≤ 2.5 | ≤ 2.0 upper CI on the locked test set, point ≤ 1.6 (RED-3) | Evidence validity | Validation optimism / VAL-1 |
| MAP duration | CLN-2 ≥ 5 min; VAL-2 ≥ 1 min | ≥ 5 min primary; ≥ 1 and ≥ 15 min as sensitivity analyses, locked before unblinding (RED-3) | Evidence validity | — |
| Baseline window | TML-1 2–6 h; CLN-2 4–24 h | Causal expanding baseline, anchored with a population prior and no downward ratchet. Report performance by hours since application | Safety (RED-1 R2) | Early post-op baseline poisoning / TML-1, SIG-3 |
| Refractory and cadence | 30 vs 60–120 min; 60 s vs 5 min | Refractory is a frozen grid hyperparameter {30–120}. Alarm metrics use the deployed cadence; discrimination uses 5-min landmarks | Evidence validity | Missed second events reported separately |
| VitalDB role | CLN-2: pretraining only. VAL-2: external test | Split by subject into a pretraining pool and a locked hold-out | Evidence validity | — |
| PPV expectation | VAL-2: about 7% at λ = 0.2 | RED-3: the pivotal sizing implies λ = 0.02–0.08, so PPV about 1–3%. Report the full range | Evidence validity | Alarm budget may be infeasible at ward PPV / VAL-2 |
| Energy as a discriminator | HWP-2: no, ±3% between A and B. PRD-1: the raw ring buffer may add 20–80 µA (V) | Not resolved. Measure the ring-buffer options; ≥ 96 h at P99 gates design (RA-2) | Feasibility vs evidence: human sign-off if the audit window shrinks | Audit power / HWP-2, CLN-3 |
| Alarm vs "notification" wording | CLN-4: MEDIUM alarm, never "informational". RED-3: claim "adjunctive risk notification" | Engineer and verify it as a 60601-1-8 MEDIUM alarm. Claim language stays adjunctive and does not say BP, SpO₂ or shock index | Safety, then regulatory | Final wording / REG-1 (not consulted) |
| Raw retention | SEC-2: −30/+5 min on premises. CLN-3: 30-min ring + 1–5% random. RED-1: random audit snippets | Triggered window plus random audit sampling (independent of SQI) on premises, encrypted, crypto-erased unless flagged | Evidence + privacy | Window size vs energy (Q3) / HWP-2, SEC-2 |

## Quantities and budgets

| Quantity | Value | Source |
|---|---|---|
| Average current, nominal | A ≈ B ≈ 232 µA; C ≈ 274 µA (236–328), only with DLE, CI ≥ 0.5 s and 2M PHY; > 300–400 µA without DLE | HWP-2 (estimate) |
| LED share of current / low-perfusion worst case | ~65% / 2.2–4.4 mA → 23–67 h life | HWP-2 |
| Raw ring-buffer cost (to be measured) | +20–80 µA (V) | PRD-1 |
| BLE payload | A ~2–3 B/s; B 8–95 B/s; C 950–1,950 B/s | HWP-2 |
| Raw volume | ~235–324 MB per 72 h | EMB-2, CLN-2, SEC-2 |
| Transport latency while connected | A 2–12 s; B 3–20 s; C 5–30 s (minutes worst case); persistence of 2–5 min dominates | EMB-2 |
| Loss-of-monitoring detection | ≤ 30 s (A/B); ≤ 60 s (C) | CLN-4 |
| BLE parameters | Connection interval 1 s, peripheral latency 2, supervision timeout 8 s; roaming gap 8–12 s | EMB-2 |
| Patch SRAM on nRF54L15 | A 147–288 kB (does not fit at top); B 100–177 kB | EMB-2 |
| Models | Patch GBDT ~124 kB flash, < 1 µA; TCN-S 10k params / 2.3 M MAC / ~15 kB arena; hub GBDT 1–10 MB; cloud 2–3 M params | TML-1 |
| SQI engine | 55–70 kcycles/s, 6–9 kB RAM, ~3 µA | SIG-3 |
| Coverage (V) | ECG HR 85–92%; chest PPG 40–70%; SpO₂ 30–60%; core subset 70–85% | SIG-3 |
| AAE budget | Design 1.55, cap 2.0; early-warning share 0.75 (to be re-budgeted) | CLN-4, RED-1 |
| Attack-surface score | A 135 / B 153 / C 195; 524B package 1.0× / 1.2× / 2–2.5× | SEC-1 (weights V) |
| Raw vs feature models | VitalDB non-invasive AUROC 0.762, PPG-only 0.694 at 15 min (intra-op, abstract only) | TML-1 (M/V) |
| Study sizes | Silent mode 150–300 patients; pivotal ~200 events/target (800–3,000 patients) | VAL-2 |
| PPV at ward | 7% at λ = 0.2; ~1–3% at λ = 0.02–0.08 | VAL-2, RED-3 |

## Unresolved dissent and open questions

- **RA-1 (needs your sign-off):** accept the rule-based fallback, which is regulatory-preferred, over the ML fallback, which is safety-preferred. Without sign-off, the default is H-ML.
- **RA-2:** if the ring buffer breaks the 96 h requirement, accept a shorter audit window.
- **RA-3:** shift hub uptime and patching obligations to the hospital.
- **Ward event rate λ and degraded-mode exposure** are unknown until silent mode. They drive PPV, whether the alarm budget is feasible, and RA-1.
- **Chest-reflectance PPG and SpO₂:** there is no published evidence in low-perfusion post-op patients (CLN-3, SIG-3).
- **MIMIC configuration:** whether the CareVue subset keeps enough matched waveforms is unverified, because PhysioNet was unreachable (RED-3).
- **Unverified references:** the FDA pulse-oximeter draft text, the 60601-1-8 clauses, the MIMIC DUA 1.5.0 and VitalDB licence, the current AI-PCCP guidance version, and the EU AI Act Omnibus dates (V across agents).
- **Arrhythmia scope:** whether VT/VF/asystole HIGH alarms are in the intended use. This tightens grace periods and makes C non-viable.
- **Possible label leakage:** does the timing of nurse observations in the hospital record leak labels (PRD-1 Q4)?

## Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Sign RA-1/2/3 or reject (reverting to H-ML) | Human: clinical safety officer + reg-quality-risk-engineer | This ADR |
| Pre-Sub covering 870.2210 vs De Novo, rule fallback as a separate function, hub-tier definition, dark-feature PCCP scope | reg-regulatory-strategist, reg-pccp-specialist | ADR |
| Count CareVue matched-waveform subjects; build person-level manifests and hashes; map PulseDB; split VitalDB by subject; causal eligibility code | tml-biosignal-data-engineer | RED-3 L-01–L-05 |
| Four treatment-label variants; ward reference standard; reconcile λ with sample size | val-clinical-validation-scientist, val-biostatistician | Manifests |
| Implement RED-1 must-fix 1–7 plus failure-injection tests on VitalDB and the bench phantom | sig-sqi-fusion-engineer, cln-optical-physiology-specialist | — |
| Re-budget AAE; set red-flag thresholds and de-duplication | cln-alarm-safety-specialist, cln-hemodynamics-physiologist | RED-1 R5 |
| Freeze schema v1 with dark features; hub model with hospital-record-absent mode; frozen shadow GBDT; monotone mask | tml-biosignal-ml-architect | Labels |
| Measure current per state, ring-buffer options and the P99-LED 96 h test | hwp-power-characterization-engineer, hwp-low-power-hardware-engineer | Prototype |
| Degraded-mode state machine, signed heartbeat, multi-gateway bonding, SRAM fit | emb-firmware-architect | ADR G1–G2 |
| Bit-exact CI for DSP, features, SQI and rules; hub runtime pinning | emb-verification-engineer | Schema v1 |
| Pentest of BLE OOB pairing, selective jamming, HL7/MLLP injection, hub lateral movement, patch↔patient rebinding | red-device-pentester (not yet run) | Prototype |
| Enter R1–R17, L-18/20/22 and T1–T17 in the ISO 14971 file | reg-quality-risk-engineer | — |

## New sources (not yet in docs/10-sources.md; for a human to review)

**Regulatory and standards**
- FDA DEN160044 (Acumen HPI, 870.2210 QAQ); K233253 (eCART, QNL); VitalPatch K152139 / K192757 / K183078.
- IEC 60601-1-8 Amd 2:2020; IEC TR 80001-2-5:2014; IEC 80001-1:2021; IHE PCD ACM; HL7 MLLP / FHIR R4.
- FDA MDDS guidance (2019); MDS2 form; FDA HF guidance (2016); FDA 2013 pulse-oximeter 510(k) guidance; FDA 2017 software-change guidance; MDCG 2020-3.
- EU Digital Omnibus on AI (May 2026, V); RAPS FY2027 CDRH agenda.
- The Joint Commission National Performance Goals (2026, V).
- 45 CFR 164.504(e), 164.512(b)(1)(iii), 164.514(e).
- Illinois BIPA / *Mosby v. Ingalls* (2023); Colorado HB24-1130.
- HIPAA Security Rule timeline reporting (V).

**Data and dataset governance**
- PhysioNet: MIMIC LLM guidance (Sept 2025); DUA 1.5.0; MIMIC-III matched subset ODbL licence; MIMIC-III CareVue subset; MIMIC-IV WDB v0.1.0.
- MIT-LCP: "What's new in MIMIC-IV"; CareVue sources.
- Johnson 2023, MIMIC-IV.

**Clinical evidence and methods**
- RCP NEWS2 (2017).
- Salmasi 2017; Turan 2019; Mukkamala 2015/2018; Finnegan 2021; Koch 2019; Leenen 2020; Areia 2021; Breteler 2020.
- Sternal reflectance pulse oximetry, *Biosensors* 2021; sternum hypoxia study (n = 14); JAMA 2025 FDA pulse-ox commentary; 34-oximeter medRxiv preprint.
- Enevoldsen & Vistisen 2022; Lee 2021 (*BJA*); frequency-domain IOH model (*JBHI* 2024); Churpek 2016; Grinsztajn 2022.
- Riley 2020/2024; PROBAST+AI 2025; STARD-AI 2025 (lets the maintainer upgrade [S86]); Vickers 2006; Van Calster 2019; Lenert 2019.
- Welch 2016; adaptive-threshold alarm strategies (2022); *JMIR Perioper Med* 2023.
- Lehmann & Buschek 2020; Karlen 2013; Lima 2002; Allen 2007; Convertino LBNP review.

**Vendor and technical**
- nRF54L15 datasheet and DevZone pages; TI SWRU271I; MCUboot design docs.

## Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| CLN-2 | cln-hemodynamics-physiologist | Label definitions T1–T4 and composite, wearable feature table, domain-gap analysis, feature vs raw data rates |
| CLN-3 | cln-optical-physiology-specialist | Chest SpO₂/PPG limits, low-perfusion discrimination table, pigmentation test plan, no SpO₂ claim in v1 |
| CLN-4 | cln-alarm-safety-specialist | AAE definition, MEDIUM-alarm classification, loss-of-monitoring rules per partition, budget allocation, human-factors plan |
| SIG-3 | sig-sqi-fusion-engineer | Fixed-point SQI engine, gating and carry-forward policy, coverage estimates, low-perfusion and apnoea paths |
| TML-1 | tml-biosignal-ml-architect | Multi-task framing, model sizes per partition, raw-vs-features evidence, cascade proposal |
| HWP-2 | hwp-power-characterization-engineer | Data rates, energy per partition, low-perfusion LED worst case, buffering |
| EMB-2 | emb-firmware-architect | Latency and link-loss behaviour, SRAM and flash fit, OTA, roaming |
| SEC-1 | sec-device-security-architect | STRIDE threats, attack-surface ranking, 524B scope |
| SEC-2 | sec-privacy-governance-officer | HIPAA/BIPA/GDPR framing, retention tiers, MIMIC and VitalDB governance |
| REG-2 | reg-pccp-specialist | Pathway, change-type × partition PCCP map, acceptance criteria |
| VAL-2 | val-clinical-validation-scientist | Split protocol, metric counting rules, CI and subgroup plan, study ladder |
| PRD-1 | prd-systems-architect | ADR-PRD1-001 with weighted matrix, sensitivity analysis, guardrails, risk acceptances |
| RED-1 | red-adversarial-ml-tester | 17 attacks on SQI and low perfusion; verdict: fine for silent mode, 7 fixes block the pivotal |
| RED-3 | red-evidence-leakage-auditor | 23 leakage and claim findings, conflict rulings, claim wording, non-negotiables checklist |

**Gaps:** `red-device-pentester` was not run, so the cyber controls are unchallenged. `cln-cardiac-electrophysiologist` (arrhythmia scope), `reg-regulatory-strategist` (final claim wording) and `val-biostatistician` (margins and minimum subgroup n) were not consulted. Their items are in Next actions.
