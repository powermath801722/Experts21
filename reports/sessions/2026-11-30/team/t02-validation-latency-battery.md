# t02-validation-latency-battery

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 692s · turns 2 · cost $5.8816353999999995
- **Specialists consulted:** `val-clinical-validation-scientist`, `cln-cardiac-electrophysiologist`, `tml-biosignal-data-engineer`, `val-biostatistician`, `val-fairness-shift-analyst`, `sig-sqi-fusion-engineer`, `hwp-power-characterization-engineer`, `red-evidence-leakage-auditor`

## Prompt

> Design the validation protocol for a 14-day 2-lead ECG patch that alarms on VT/VF within 10 s and notifies AF episodes ≥ 30 s, with ≥ 14 days battery on 220 mAh, INT8 on-target. Cover the full evidence ladder with exact patient-level split manifests and external holdout, endpoints at beat/episode/duration/patient/alarm level, adjudication, sample size per subgroup, coverage and false-alarms/day reporting. Quantify how the latency target (persistence, SQI) and battery target (inference cadence, BLE policy) constrain what can be claimed. Have the leakage auditor attack the protocol.

## Answer

# Validation protocol for a 14-day, 2-lead ECG patch: VT/VF alarm within 10 s, AF notification for episodes ≥30 s, ≥14 days on 220 mAh, INT8 on-target

**Bottom line:** The protocol has six stages: public retrospective data, retrospective patch data, bench/hardware-in-the-loop, silent mode, a pivotal study with three cohorts, and post-market. Every claim-bearing number comes from the locked INT8 build running on the patch, with patient-level splits and patient-level CIs. The leakage auditor (RED-3) found **8 critical flaws** in the first draft, and the integrated design below fixes them:

- VT/VF sensitivity must be scored against a recorder that is independent of the patch.
- The episode length a VT/VF must reach to count must equal the length the device can actually alarm on.
- "10 s" must be defined in IEC 60601-1-8 terms, not as an internal timestamp.
- Each co-primary endpoint must be sized for about 93% power so that all of them together reach about 80%.
- The test-set reuse limit must be counted over the device's lifetime, not per release.
- The battery claim must rest on measurements of the signed production build.

**What latency allows you to claim:** VT ≥120 bpm and VF lasting about 5 s or more, alarmed at the patch. Delivery to a phone or clinician cannot be claimed.

**What battery allows:** a 1 s hop with a held BLE connection fits at about 183 µA (≈33 days, modelled). Raw streaming, or a VT/VF model of about 3 M MACs, pushes the 14-day claim to the edge or past it.

**Not yet verified:** the VT/VF enriched-cohort size and the exact sample-size numbers have not been run. Bash was denied to VAL-1, RED-3 and me.

## Integrated recommendation

**1. Evidence ladder (VAL-2, with fixes from RED-3)**

| Stage | Data | What it may claim |
|---|---|---|
| **R1** public retrospective | Development: MITDB DS1 plus subject 201/202. Internal test: **DS2-clean** (DS2 without 202; canonical DS2 is also reported, flagged as leaky). EC57 tables on the AHA DB plus DS2-clean only [S113 H, S41 H]. NSTDB used for development only, never reported as performance (RED-3 F10) | Algorithm capability, gap between FP32 and INT8 |
| **R2** archived patch data | Archived 2-lead patch recordings, adjudicated | How much performance shifts on patch hardware |
| **B** bench/HIL | Digital and analog playback through the AFE. Golden-vector parity diff = 0. IEC 60601-2-27/-47 tests [S120 H]. Latency measured with an **external annunciation sensor** (F7) | Parity, latency, energy |
| **S** silent mode | Inpatient telemetry plus ambulatory AF patients. **Parameter manifest hashed and locked before S starts**; data from S is never used to retune (F18). SAP signed before the pivotal study | Failure modes, inputs to sample size (ICC, k, π) |
| **P** pivotal | Cohort A: consecutive intended-use patients, ambulatory, multi-site. Cohort B: patients enriched for paroxysmal AF. Cohort C: patients enriched for VT/VF (EP lab and monitored inpatients; ICD stored EGMs **excluded from P1**, F4) | The claims |
| **PM** post-market | Real-world use | Drift monitoring, input to the PCCP |

Cohort names follow VAL-1's scheme, which resolves a naming clash (RED-3 ix). Reporting guidelines: TRIPOD+AI [S83 H] for R1/R2, DECIDE-AI [S84 M] for S, STARD [S86 M] plus STARD-AI (new source) for P.

**2. Reference standard and adjudication (CLN-1, with RED-3 F1/F2)**
- Two blinded board-certified cardiologists, at least one an electrophysiologist, read independently. A third EP breaks ties.
- Agreement: κ ≥0.80 per 10 s epoch. Onset tolerance ±1 s for VT/VF and ±5 s for AF.
- **P1 (VT/VF sensitivity) is computed only on time covered by an independent recorder.** That is 100% of Cohort C, plus a Holter subset in Cohort A worn on days 1–2 **and** days 12–14. This merges CLN-1's "≥48 h" with VAL-3's wear-day design. Sensitivity read from the patch's own full-disclosure recording is a labelled secondary.
- Alarm strips, scanner candidates and a random ≥5% sample of non-alarm hours are shown to readers **mixed together and unlabelled**. The false-negative rate is corrected for verification bias using the random audit (Begg–Greenes/IPW).
- Clocks are re-aligned to R-peaks every hour to within 50 ms; uncorrected drift would be about 24 s over 14 days (CLN-1).
- Re-adjudication after unblinding covers discordant events plus an equal number of random concordant events, blinded.

**3. Rhythm definitions (CLN-1/SIG-3/VAL-2, resolved under conflict 1)**
- **Must-alarm** episodes are VT ≥120 bpm lasting ≥6 s and VF/VFL/polymorphic VT lasting ≥5 s. Sensitivity is reported in duration bins: <5, 5–10, 10–30 and ≥30 s.
- **Valid-optional:** NSVT, SVT with aberrancy, and wide-complex tachycardia of undetermined origin. Alarms on these are counted in the total alarm burden per day (F3).
- AF means ≥30 s. The same merge rule (gaps <10 s merged) and the same 15–30 s grey zone apply **equally to device output and reference** (F14).
- Flutter is a separate class.
- Pause, asystole and AV block are logged and adjudicated but do not alarm. This is a labelling limitation.

**4. Split manifests and external holdout (TML-4, with RED-3 F6/F11/F12)**
- Splits use `group_id`: connected components over subject links, source-ID crosswalks (including teacher pre-training corpora and CinC 2020/21 copies), SHA-256 of int16 at native rate and at 250 Hz, and near-duplicate matching (xcorr ≥0.99).
- CI asserts **0** shared group, hash or near-duplicate cluster across splits. An overlap that hasn't been checked counts as a failure.
- A hashed subject key spans R2, S, site A and the pivotal study, so no patient appears in more than one stage.
- **External holdout, used once, whole databases:** AFDB (AF), SDDB (VT/VF), INCART and SVDB (ectopy false positives), **CUDB** (VF; moved from development under conflict 5), and **prospective held-out sites**. Chapman/Ningbo/Georgia are reserved for the 10 s AF stratum only and **excluded from episode endpoints** (F11).
- Development only: PTQ calibration set, SQI thresholds, persistence parameters and the lead transform, each hashed into the manifest.
- Governance:
  - A **lifetime** run ledger for each partition.
  - Each PCCP modification is tested on a **newly sequestered prospective holdout** [S90 H].
  - Exceeding the run budget fails CI.
  - Every result row carries the flatbuffer SHA, the firmware SHA and the parity run ID (F17).

**5. Endpoint hierarchy (VAL-1/VAL-2/SIG-3, resolved under conflicts 3, 4 and 13)**
- **VT/VF family.** All co-primaries must pass (intersection-union test, α 0.025 one-sided). Each is sized for about **93% power**.
  - **(a) Timely sensitivity:** detected within 10 s, measured end-to-end on independent-reference time. Misses count as failures. Target point ≥0.95, lower bound ≥0.90.
  - **(b) False VT/VF alarms:** all physiological alarms per **worn** patient-day. Upper bound ≤0.2/day.
  - **(c) Zero SQI-suppressed true VT/VF.**
  - Secondaries:
    - CLN-1's distribution criteria: median ≤0.1/day and 95th-percentile patient ≤1/day.
    - p95 latency, with misses censored (F9).
    - Duration-binned sensitivity.
    - Results per source, with no pooled claim.
    - Phone-delivery latency while connected.
    - Percentage of time connected.
    - Zero sustained VT/VF unalarmed by 30 s, reported with a 3/n upper bound (F23).
- **AF family.** Co-primaries:
  - AF episode Se (lower bound ≥0.85);
  - AF episode +P **observed in Cohort A only** (point 0.85, lower bound ≥0.80; F15);
  - patient-level Sp (lower bound ≥0.90).
  - Fixed-sequence secondaries: patient Se (lower bound ≥0.90), AF duration Se/+P, burden MAE ≤2 percentage points, false AF notifications ≤0.5/day.
  - PPV at an assumed π is labelled "modelled".
- **Coverage** (a gated secondary): median analysable time on either lead ≥90%. Reported across three denominators (prescribed, worn, analysable), by wear-day and by activity. Sensitivity is always given twice: on analysable time and end-to-end (SIG-3).
- **INT8 versus FP32:** results must be bit-exact. FP32→INT8 Δ ≥ −1 percentage point per class. No VT/VF episode may be missed by INT8 that FP32 caught. The false-alarm ratio's upper bound must be ≤1.10. The FP32-vs-INT8 non-inferiority test runs on development data, never on test data (VAL-1, F17).

**6. Sample size (VAL-1, checked by hand by RED-3; not executed)**

| Endpoint | VAL-1 | RED-3 by-hand check |
|---|---|---|
| AF patient Se 0.95 vs goal 0.90, 90% power | ≈300 AF+ | ≈304 |
| VT/VF Se 0.98 vs goal 0.90 | 80 independent episodes | **70** (exact); ×DEFF 1.6 ≈ 112 episodes / ~38 patients |
| VT/VF Se with a realistic expected 0.95 and the joint-power correction | — | **≈238 independent episodes**; VAL-1's "≥50 VT/VF patients" is **optimistic** |
| Episodes needed if none are missed, for lower bound 0.90 / 0.95 | 36 / 72 | 36 / 72 |

- Enrolment (VAL-1): about **1,240 (A) + 355 (B) + 70 (C) ≈ 1,665**. Cohort C must be re-sized upward. Without enrichment, about 3,700 would be needed.
- Clustering:
  - Estimate ICC during silent mode.
  - Cap the number of episodes counted per patient, or also report patient-averaged Se, to handle VT storms (F16).
  - Clopper–Pearson on effective n is the pre-specified primary method whenever there are no misses or fewer than 30 clusters (F20).

**7. Subgroups (VAL-3 and VAL-1, merged under conflict 7)**
- Sample-size tiers, in patients with events:

| Patients with events | How the subgroup is reported |
|---|---|
| <10 | "Insufficient data" |
| 10–37 | Descriptive, exact CI |
| ≥38 | Estimation, CI half-width ≤0.07 |
| ≥80 | Formal non-inferiority test, δ 5 percentage points |

- Holm correction across sex and three age bands.
- Gated on false alarms per day and coverage (cheap, because these depend on patient-days):
  - age ≥75;
  - BMI ≥30;
  - QRS ≥120 ms or BBB, for VT false alarms;
  - activity context;
  - wear days 10–14.
- VT/VF sensitivity by subgroup is descriptive only.
- Labelling may say "no disparity" **only** if a non-inferiority test passes (F21).
- Wear completion is reported by Kaplan–Meier, along with coverage per *prescribed* day (F22).
- Inputs from every source go through the patch AFE model and the bit-exact DSP before any shift analysis.

**8. Battery validation (HWP-2, with RED-3 F8)**
- Bench: 3 cell lots × 10 units, tested at 5, 25 and 40 °C on aged cells. Five replay profiles: nominal, 24 h AF plus NSVT, alarm-heavy, 50% link loss, and noise.
- Pass criterion: the one-sided 95/95 lower tolerance bound must be **≥336 h plus 24 h of reserve** after the low-battery alarm.
- Tests run **only on the signed production build hash used in the pivotal study**.
- In the study: per-patient Kaplan–Meier of time to 14 days. Battery death counts as lost coverage and as a miss.
- Golden-vector parity must hold at minimum voltage (Vmin).

## How latency and battery constrain the claims

| Constraint | Quantified effect | Claim consequence |
|---|---|---|
| Window/hop/persistence (SIG-3) | 4 s window, 1 s hop, 3-of-4 persistence: detection median 5.5 s, max 6.0 s, 7.0 s if one window is missed, worst case to the phone 10.0 s. A 5 s window with 2.5 s hop and 2-of-3 persistence reaches **11.1 s** with one miss. A 10 s window with 5 s hop reaches 16.6 s | Only a hop of about 1 s holds the 10 s worst case. "10 s" = onset to high-priority signal generated at the patch |
| Shortest alarmable episode | f·W + (k−1)H ≈ **4.4 s** (f = 0.6, V; must be measured with an onset sweep) | The claim covers VT/VF of about 5 s or more, **not** "sustained ≥30 s VT" semantics. Artefact longer than about 4–6 s cannot be rejected by persistence alone, so false alarms per day must be *measured*; independence-based arithmetic is invalid |
| SQI versus VF | bSQI, kSQI and template correlation all fall during VF [S44 M] | The VT/VF path can be vetoed only by a hardware fault, or by motion plus lead disagreement plus basSQI together. A veto is never silent: it raises an "unanalysable" technical alarm. In end-to-end Se, VT/VF during unanalysable time counts as a miss |
| Energy at cadence (HWP-2) | 1 s hop plus a 1 s BLE connection interval: **183 µA → 32.7 days** at 0.65 derating. A ~3 M MAC model (≈0.70 mJ, consistent with SIG-3's 0.75 mJ): 339 µA → 17.6 days, **13.5 days at 0.5 derating (fail)**. Raw streaming: 376 µA → 15.9 / 12.2 days. ADS1292R-class AFE: 16.1 days | VT/VF model compute ≤1.5 M MAC/s. No streaming |
| BLE policy | A 10 s end-to-end alarm needs a **held connection** (1 s interval with peripheral latency costs about 3–7 µA). Connecting on demand cannot meet 10 s | Phone-delivery latency is a secondary endpoint, valid only while connected. Report % time connected per patient-day. Link loss raises a technical alarm [S119 H]. Alarms stored and forwarded later keep their original timestamp and a "late" flag |
| Full disclosure | 1.2 GB over 14 days needs ≥4 Gbit power-gated NAND (CLN-1, HWP-2) | The reference substrate costs flash and energy. The pivotal build may differ from the commercial build, so the battery claim is tied to the build hash (F8) |

**Claim template (SIG-3, edited for F3/F7):**
> "Alarms on VT ≥120 bpm ≥6 s and VF ≥5 s. End-to-end episode Se [x]% (95% CI), [y]% during analysable time. Onset to patch high-priority signal: median [z] s, p95 [w] s, timely Se@10 s [v]%. [F] false alarms per worn patient-day. Analysable on either lead [C]% of worn time. Phone delivery ≤[P] s while connected ([L]% of wear). Not claimed: shorter or slower VT, VT/VF during unanalysable time, clinician delivery. Se established in monitored/induced VT/VF populations; false-alarm rate in ambulatory use."

## Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| 1. VT/VF eligibility | VAL-2: VT ≥6 s / VF ≥3 s. CLN-1: VT ≥10 s / VF ≥5 s. SIG-3: shortest alarmable ≈4.4–5.5 s. RED-3 F3: eligibility must equal claim | VT ≥120 bpm ≥6 s, VF ≥5 s, with duration-binned Se. The broader denominator is the harder test and matches device physics | 1 Safety, then 3 Evidence validity | CLN-1 must sign off; this departs from CLN-1's 10 s |
| 2. False-alarm target | VAL-2: upper bound ≤0.2/day. CLN-1: median ≤0.1 and p95 patient ≤1. VAL-1: illustrative 0.05 | Co-primary is upper bound ≤0.2 per worn day; CLN-1's distribution criteria are secondaries. All targets are V proposals | 1 Safety (alarm fatigue) | No ambulatory standard exists. Needs a Pre-Sub. Owner: CLN-4, which was **not consulted** |
| 3. AF primary level | VAL-2: episode Se/+P. VAL-1: patient Se/Sp | Episode Se, episode +P (Cohort A) and patient Sp are co-primaries, since the claim is per episode; patient Se is the first secondary | 2 Regulatory: claim must match evidence | VAL-1 must size the episode-level co-primaries (gap) |
| 4. Meaning of "10 s" | SIG-3/CLN-1: device declaration. HWP-2: end-to-end. RED-3 F7: IEC alarm-signal generation | Onset to high-priority signal generated at the patch, measured with an external sensor. Phone delivery is secondary | 2 Regulatory [S119 H], then 1 Safety | VF patients can't respond to a local alarm, so it only reaches bystanders (HWP-2). Product decision for a human |
| 5. Role of LTAFDB/VFDB/CUDB | VAL-2: external. TML-4: development plus 30% internal | CUDB is held out whole as external VF data. LTAFDB and VFDB stay in development (with 30% internal test). SDDB and AFDB are external | 3 Evidence validity over 5 Feasibility | Less VT/VF training data. TML-4 to confirm volume |
| 6. Coverage target | VAL-2: median ≥90%. VAL-1: ≥85% | Median ≥90% on either lead, gated | 3 Evidence validity | Unmeasured on patch |
| 7. Subgroup minimum n | VAL-3: 10/30. VAL-1: 20/38/80 | Tiered: <10 / 10–37 / ≥38 / ≥80 | 3 Evidence validity | — |
| 8. Independence of reference | CLN-1: patch full disclosure. VAL-3 and RED-3 F1: not independent | P1 only on independent-recorder time | 3 Evidence validity, then 1 Safety | Adds Holter cost and burden |
| 9. Joint power | VAL-1: 80% per endpoint. RED-3 F5: ≈51% jointly | About 93% per co-primary, or simulated joint power | 3 Evidence validity | Cohort C grows. Owner: VAL-1 |
| 10. Energy per inference | SIG-3: 0.75 mJ. HWP-2: ≈0.24 mJ at 1 M MAC | HWP-2 owns the model. SIG-3's figure corresponds to HWP-2's 3 M MAC case. Cap the VT/VF model at ≤1.5 M MAC/s; measure | 5 Feasibility under 1 Safety (battery) | Nothing measured yet. Owner: HWP-2 |
| 11. Derating | HWP-2: 0.65 design point. Brief: 0.80–0.85 | 0.65, plus a 0.5 worst-case check | 1 Safety (battery for continuous monitoring) | Cell chemistry unknown (coin cell vs pouch). Owner: HWP-1 |
| 12. Test-set reuse | TML-4: ≤5 runs per release, retire after 2× overrun. RED-3 F6: unlimited across releases | Lifetime ledger; a fresh prospective holdout for each PCCP modification | 2 Regulatory, then 3 Evidence validity | Ongoing data-collection cost |

No lower tier has overridden a higher one. However, two items need **explicit human risk-acceptance** before the SAP is locked:
- Whether Cohort C (EP lab, monitored, induced episodes) may stand in for sensitivity to spontaneous ambulatory VT/VF.
- Whether paced and ICD patients are included and powered, or excluded in the IFU.

## Quantities and budgets

| Quantity | Value | Agent |
|---|---|---|
| Battery average-current budget | 655 µA nominal; 557 / 524 / **426** / 327 µA at 0.85 / 0.80 / 0.65 / 0.50 derating | HWP-2 |
| Recommended configuration | 4 s window, 1 s hop, 3-of-4 persistence, 1 s BLE interval: 183 µA, 32.7 days (modelled) | HWP-2, SIG-3 |
| Compute ceiling | ≈4.1 M MAC/s; design target ≤1.5 M MAC/s; 0.234 nJ/MAC on M4/M33 (M) | HWP-2 |
| Latency, recommended configuration | Median 5.5 s, max 6.0 s / 7.0 s; to phone ≤10.0 s; 86,400 inferences/day | SIG-3 |
| Shortest alarmable VT | ≈4.4 s (f = 0.6, V) | SIG-3 |
| Full disclosure storage | 1 kB/s; 86 MB/day; 1.2 GB over 14 days | CLN-1, HWP-2 |
| Clock drift if not re-aligned | ≈24 s over 14 days at ±20 ppm | CLN-1 |
| PPV of a patient-level AF notification (Se .95 / Sp .98) | 71% at π = 5%; 95% at π = 30% | VAL-1, RED-3 |
| VT/VF alarm PPV (r = 0.001/patient-day) | 1.9% at 0.05 false alarms/day; 9% at 0.01; 50% at 0.001 | VAL-1 |
| Enrolment | ≈1,665 (A 1,240 / B 355 / C 70, C to be increased); ≈3,700 without enrichment | VAL-1, RED-3 |
| VT/VF episodes needed | 112 (exact, optimistic) up to ≈238 independent (realistic, joint power) | RED-3 |
| Battery bench test | ≥30 units; 95/95 lower bound ≥360 h | HWP-2, RED-3 |

## Unresolved dissent and open questions
- **Sample-size numbers have not been executed.** VAL-1, RED-3 and I were all denied Bash. Running VAL-1's script (with the 93%-power and episode-level co-primary additions) is required before the SAP is locked.
- **VT/VF cohort size:** RED-3 calls "≥50 VT/VF patients" optimistic. VAL-1 hasn't responded.
- **Representativeness of Cohort C** (induced, monitored, sedated patients) versus ambulatory VT/VF: VAL-2 and RED-3 both rate this a high risk. It needs an FDA Pre-Sub.
- **Paced, ICD and BBB patients:** include and power them, or exclude them in the IFU? VAL-3 and CLN-1 flagged this; it is undecided.
- **Ambiguous BLE delay budget:** SIG-3 gives the 1 s-hop design 5.5–7.0 s at the device, while HWP-2 gives 8–9 s end-to-end. These are different endpoints but need a single number.
- **Unverified dataset facts:** AFDB/LTAFDB and VFDB/MITDB/CUDB overlap, Icentia11k's CC BY-NC-SA licence for commercial use, and record counts. PhysioNet was unreachable.
- **Unsourced targets:** every numeric acceptance target is a V-status team proposal, not a predicate or guidance value.
- **Gaps in the panel:** CLN-4 (alarm safety), REG-1/REG-2 (Pre-Sub, PCCP wording) and HWP-1 (cell chemistry, AFE choice) were not consulted. Their sign-off is needed before the protocol is final.

## Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Run exact Clopper–Pearson and negative-binomial sizing at 93% power for each co-primary, including AF episode endpoints, and re-size Cohort C | VAL-1 | Bash access |
| Approve the VT ≥6 s / VF ≥5 s eligibility rule and the false-alarm targets | CLN-1, CLN-4 | Conflicts 1 and 2 |
| Write the source-ID crosswalk and near-duplicate CI assertion across all corpora, plus the cross-study subject key and lifetime ledger | TML-4 | PhysioNet access |
| Measure energy per inference, BLE, NAND and AFE currents; reconcile the energy-per-inference conflict | HWP-2, HWP-1 | Hardware selection |
| Run the onset-sweep test to measure f; bench-test latency with an external annunciation sensor | SIG-3, EMB-3 | Stage B build |
| Prepare the Pre-Sub on enriched-cohort sensitivity, 10 s wording and targets; map endpoints into PCCP acceptance criteria | REG-1, REG-2 | This protocol |
| Decide on paced/ICD patients and the intended-use π | PRD-2, REG-1 | Pre-Sub |
| Re-audit the locked SAP | RED-3 | All of the above |

## New sources (not yet in docs/10-sources.md; for a human to review)
- Sounderajah V, et al. STARD-AI. *Nat Med.* 2025;31:3283–3289, doi:10.1038/s41591-025-03953-8 (H, checked by VAL-2; resolves the V status in [S86]).
- Al-Khatib SM, et al. 2017 AHA/ACC/HRS ventricular arrhythmia guideline (M); Zeppenfeld K, et al. 2022 ESC VA guideline (M); Healey JS, et al. ASSERT, *NEJM* 2012 (M). Reported by CLN-1.
- Nolle FM, et al. CREI-GARD (CUDB), *Comput Cardiol* 1986 (M/V); Greenwald SD, MIT MS thesis 1986 (VFDB/SDDB) (M/V). Reported by VAL-2, SIG-3 and TML-4.
- Moody & Mark 1983 (AFDB) (V); Petrutiu et al., *Europace* 2007 (LTAFDB) (V). Reported by TML-4.
- Clopper & Pearson 1934; Wilson 1927; Hanley & Lippman-Hand, *JAMA* 1983; Donner & Klar 2000; Mancl & DeRouen 2001; Field & Welsh 2007; Zhu & Lakkis 2014; FDA diagnostic-statistics guidance 2007 (all M). Reported by VAL-1.
- To retrieve (V): ANSI/AAMI EC38 status relative to IEC 60601-2-47; the Nordic nRF54L15 power tables; Apple's BLE accessory guidelines; cell pulse-discharge curves.

## Agents consulted
- **VAL-2** (`val-clinical-validation-scientist`): the six-stage ladder, the endpoint hierarchy, the scarce-VT/VF source strategy and the reporting guidelines.
- **CLN-1** (`cln-cardiac-electrophysiologist`): three-tier VT/VF truth, AF rules, the adjudication protocol, clinical targets and database label gaps.
- **TML-4** (`tml-biosignal-data-engineer`): `group_id` manifest schema, the database-to-role assignment, the external holdout and governance.
- **VAL-1** (`val-biostatistician`): CI methods, sample sizes, enrolment, multiplicity and non-inferiority margins.
- **VAL-3** (`val-fairness-shift-analyst`): the subgroup table, shift tests, wear-day drift and post-market triggers.
- **SIG-3** (`sig-sqi-fusion-engineer`): latency budget per configuration, the SQI-vs-VF veto policy, coverage denominators and the claim template.
- **HWP-2** (`hwp-power-characterization-engineer`): the battery model, cadence and BLE configurations, claim constraints and the battery validation protocol.
- **RED-3** (`red-evidence-leakage-auditor`), wave 2: attacked the protocol and returned 24 findings (8 critical), 21 internal conflicts, a by-hand sample-size check and per-claim verdicts.
