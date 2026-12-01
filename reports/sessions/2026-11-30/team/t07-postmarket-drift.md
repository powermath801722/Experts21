# t07-postmarket-drift

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 350s · turns 2 · cost $4.0223227999999995
- **Specialists consulted:** `val-fairness-shift-analyst`, `val-biostatistician`, `emb-firmware-architect`, `sig-sqi-fusion-engineer`, `cln-cardiac-electrophysiologist`, `reg-quality-risk-engineer`, `reg-pccp-specialist`, `prd-clinical-product-strategist`, `red-device-pentester`, `red-adversarial-ml-tester`, `red-evidence-leakage-auditor`

## Prompt

> Post-market signal: at one partner clinic, AF notification rate rose 30% in six weeks after a phone-app update, while other clinics are flat. Investigate as a team: possible causes (population shift, BLE/data-path change, firmware/model version skew, SQI behaviour, adversarial or data-integrity issues), the analyses to run, whether this triggers complaint handling/MDR-style reporting, what the PCCP allows us to change, and the communication plan. Give a prioritized action plan with owners.

## Answer

# AF notification rate up 30% at one clinic after the phone-app update: causes, analyses, reportability, PCCP scope and communications

**Bottom line:** The rise is not yet distinguishable from noise. With realistic overdispersion, one clinic over six weeks gives z≈1.7 (p≈0.08). Across about 40 monitored clinics, there is an ~87% chance that one crosses p<0.05 by chance (VAL-1, checked by RED-3). The cause has to be found by deterministic checks, not by significance tests. The leading hypotheses are all in the phone-app or data path:
- duplicate or replayed events from store-and-forward,
- one AF episode split into several notifications,
- a changed or bypassed phone-side confirm model, for example a different runtime or fp16 hardware path on the clinic's phone models,
- the update interacting with that clinic's mix of phones, OS versions or hub.

A real change in the clinic's patients and an attack are both less likely (EMB-2, RED-1, RED-2, VAL-3). The single most decisive test is to compare each device's own stored episode log with what the app and cloud delivered. Treat the clinic report as a **complaint and open a CAPA now**. Whether it must be reported to FDA or EU authorities depends on the root cause. The reporting clock may have started at the clinic's first contact, so record that date today (REG-3). The containment must **never suppress a genuine notification**, and **SQI thresholds must not be tightened** as a fix. Missing true AF ranks above false-alarm burden (CLN-1, SIG-3, EMB-2).

## Integrated recommendation (prioritized)

**Days 0–2: contain, preserve evidence, start the formal process**
1. **Open a complaint record and a CAPA.** Record the date the clinic first contacted us; that date may start the reporting clock. Ask the clinic directly about harms: any anticoagulation started, cardioversion, ED visit, or AF that was missed after a notification. *Owner: QA/RA (REG-3).* [S98, S118] (H). The CFR and EU clause numbers are from memory (V), so counsel must verify them.
2. **Contain without suppressing anything** (EMB-2, approved through CLN-1):
   - Pause the staged rollout of the new app build fleet-wide.
   - Do not force a rollback until every phone's store-and-forward queue has been flushed and acknowledged; a premature rollback could drop buffered events.
   - On the server, tag duplicate notifications using an identity key (serial, boot_count, event_seq, or the device episode ID). Tag only; never drop. The first notification of every episode is always delivered.
   - If the confirm model is bypassed, deliver the notification marked "unconfirmed".
   - Freeze firmware/model updates to that clinic.
   - Make no threshold or SQI changes.
3. **Legal hold and chain of custody** (RED-2, REG-3):
   - Copy logs, build artifacts, the SBOM for both app versions and the clinic's phone-management inventory to write-once storage with SHA-256 hashes.
   - **Do not sync or pair returned devices before they are imaged.** Syncing flushes store-and-forward and destroys the ground truth.
   - Work from metadata first. Waveforms are PHI, so only BAA-covered clinicians review strips [S105, S130] (H/M).
4. **Interim clinical guidance to the index clinic,** framed as reinforcing the existing labeling:
   - A notification is not a diagnosis.
   - Confirm AF on a 12-lead ECG or a patch/Holter, physician-reviewed and ≥30 s, before starting anticoagulation or rhythm therapy.
   - Do not dismiss notifications.
   - Report suspected duplicates.

   *Owner: Medical Affairs + RA (CLN-1, PRD-2).* [S88] (M)
5. **Lock the statistical analysis plan before anyone is unblinded.** It must fix:
   - estimands, the model and thresholds below, and the control clinics and phone/OS strata,
   - the episode key and the rule that episodes are dated by onset, not delivery,
   - the adjudication protocol, the patch sub-study and the quarantine manifests.

   *Owner: VAL-1, audited by RED-3.* The hypothesis came from the same six weeks of data, so those weeks are descriptive only.

**Days 2–7: deterministic root-cause checks (no statistics needed)**

6. **Break the rise into its parts:** device episodes per patient-day × confirm-pass rate × notifications per unique episode × analysable hours (EMB-2, RED-1, SIG-3, VAL-3).
   - If device episodes are flat and notifications rose, the problem is in the data path.
   - Any notifications-per-unique-episode ratio above 1.00 is a defect and triggers an immediate software CAPA.
7. **Compare the two app builds' code and configuration:** acknowledgement and dedup logic, episode merging, timestamps and clock sync, BLE MTU and reassembly, notification policy, the confirm model's hash, runtime and hardware path, phone-side SQI gating, and clinic configuration history. *Owner: the mobile app engineering team (no specialist on this team covers it), with EMB-2 and SIG-3.*
8. **Cross-tabulate by version and platform:** app build × firmware/model hash × confirm-model version × phone model/OS × hub vs personal phone × hardware lot, across **all** clinics, not just this one (VAL-3, EMB-2, RED-2).
   - Check enrolled serial numbers against the device history record to catch test, demo or loaner devices (RED-2).
9. **Replay on the clinic's actual phone models:**
   - Feed reference signals ("golden vectors") through the old build, the new build and a reference CPU path.
   - Pass criteria: preprocessing matches bit for bit, and decisions agree ≥99.9% **on a set enriched with near-threshold cases**.
   - Also measure how much score mass sits near the threshold before and after the update (RED-1, tightened by RED-3).
   - Confirm the INT8 model on the sensor is bit-exact (EMB-1/EMB-3 handoff).
10. **Security checks** (RED-2):
    - Does the app or cloud accept replayed events, and are events cryptographically bound to the device?
    - Verify the app signing certificate and build hash against the release manifest.
    - Read the rollback-protection counters on returned units, under written authorization.
    - If replay is accepted or events are not device-bound, it is a vulnerability and goes to coordinated disclosure even with no sign of exploitation [S96, S97] (H).

**Days 5–14+: clinical and statistical confirmation**

11. **Blinded adjudication across four groups** (index and control clinic, before and after the update) (CLN-1, VAL-1, RED-3):
    - Two EPs plus a tie-breaker; report agreement (κ).
    - Include 10% decoy strips. Flag duplicates from metadata before blinding.
    - PPG-only episodes go in a separate stratum and never count as confirmed AF.
    - Render every strip through one cloud renderer, so the app version cannot reveal which period it came from.
    - Interim look at about **170 per group**; cap at about **650 per group**, with group-sequential stopping rules.
12. **Patch sub-study for sensitivity.** Give a concurrent ECG patch to randomly selected patients at the index and control clinics. Notification-only review cannot detect missed AF, and "other clinics flat" could hide falling sensitivity combined with rising false positives (RED-3, VAL-1, CLN-1).
13. **Main rate model** (VAL-1, reconciled by RED-3):
    - Negative-binomial mixed model with a patient random effect, using unique episodes per analysable patient-day, dated by onset.
    - Difference-in-differences against the other clinics, with "post" defined by each patient's own app-install time, plus pre-update trend checks.
    - Report rates per worn day and per analysable day.
    - Then run case-mix standardization (VAL-3), drift monitoring on SQI and score distributions (VAL-3, SIG-3), and the subgroup table with patient-level bootstrap CIs (minimum 20 patients and 200 patient-days per cell).
14. **Request clinic information** through the privacy officer, minimum necessary (CLN-1, PRD-2):
    - Enrolment counts and indications by week, and referral source.
    - Post-op, post-ablation and cardioversion cohorts, and medication changes.
    - Device and phone mix, and any new strap or electrode lots or exercise programmes.

**After root cause**

15. **Fix route depends on the cause** (REG-2):
    - **Bug fix or rollback that restores the cleared behaviour:** handled through design-change control and a documented 510(k) software-change assessment (likely a letter to file). It is not a PCCP modification.
    - **Global threshold change within the authorized range, or a global retrain:** goes through the PCCP protocol.
    - **Site-specific threshold or model, episode or notification logic, or SQI changes:** outside a typical PCCP, so a new submission or a notified-body assessment.
    - **Acceptance criteria for any fix:**
      - end-to-end replay including reconnect and duplicate cases, with notifications equal to unique device episodes (corrected by RED-3);
      - per-class and subgroup non-inferiority, a false-alarm ceiling and a coverage floor;
      - bit-exact parity and the energy envelope;
      - signed staged rollout with a tested rollback.
16. **Quarantine the incident data:** exclude this clinic's post-update data, and all four adjudication groups, from training, calibration and the locked test set. Keep it as a sealed "incident challenge set" used only for verification. Never use device outputs as labels. Cap any one site at ≤5% of a retraining batch (V threshold) and run leave-one-site-out checks (RED-1, REG-2, RED-3).
17. **Process CAPA.** The phone app is **device software under IEC 62304**, not off-the-shelf software (SOUP). Find out whether the update went through change control with end-to-end regression tests; if not, open a separate process CAPA. Re-check the Class B rationale: if ECG confirmation is not a documented risk control outside the software, the app should be Class C (REG-3).

**Reportability** (REG-3; clocks are V, so counsel must verify):

| Root cause | US reporting | EU reporting |
|---|---|---|
| Sensitivity regression, dropped or mislabeled episodes, version skew, or SQI letting bad segments through | Likely a **30-day MDR** | Likely a serious incident (15 days) |
| Duplicates or false positives only, with sensitivity and stored records verified intact | Probably not an MDR, with a documented rationale | Art. 88 trend report if statistically significant |
| Any patient harm | Report regardless of cause | Report regardless of cause |
| A real population change | Not reportable; record the rationale | Not reportable; record the rationale |

- A rollback or patch made to reduce a risk to health is a **21 CFR 806 correction**: report within 10 working days, or keep a record if it is not risk-reducing.
- In the EU, an FSCA requires notifying the authority before acting.
- The decision is made by the designated vigilance owner and the EU person responsible for regulatory compliance (PRRC), and reviewed by counsel.

**Communications** (PRD-2, corrected by RED-3):
- **Until root cause is known, say only what we have observed.** Do not say "the algorithm is fine", "it's your population", or quote any PPV figure.
- **Correction:** the "labeled PPV 0.84" figure is retracted. It comes from the Apple Heart Study [S25] (H), not from our device. Baseline PPV must be measured from the pre-update groups.
- **Sequence:**
  1. Internal incident bridge (days 0–1).
  2. Clinic clinical lead by phone, then a letter (days 1–3).
  3. Clinic IT through a secure ticket.
  4. Patients only through the clinic's own script.
  5. Interim findings with CIs around weeks 2–3.
  6. Root cause and closure through the CAPA.
- Regulators are contacted only as RA decides.
- Pause sales claims that cite PPV.
- **Escalate to a customer letter or Field Safety Notice** (RA decides) if any of these occur:
  - the cause is a software or data-path defect, or the same build runs at other sites;
  - adjudicated PPV falls below baseline − 0.10;
  - any sign of missed AF or a coverage drop;
  - any patient harm;
  - a security or integrity cause;
  - the fix falls outside the PCCP.

## Trade-offs and conflict resolutions
| Conflict | Positions | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Rollback vs keep the build | REG-3: keep the prior build ready / EMB-2: no forced rollback before queues flush | Pause the rollout now. Roll back only after queues are flushed and acknowledged, and file it as an 806 correction if applicable | 1 Safety (no dropped events) | Buffered events lost; EMB-2 / app team |
| Tighten SQI to cut false positives | Tempting fix / SIG-3: AF itself lowers SQI | **Rejected.** SQI changes only with re-verified sensitivity, a count of true AF episodes newly rejected, and a PCCP/510(k) route | 1 Safety | Missed AF; SIG-3, REG-2 |
| Adjudication sample size | CLN-1/VAL-3 ~100; VAL-1 170; RED-3: closure impossible at that size | 170 per group as the interim look, up to ~650; below the closure bar the result is "indeterminate", not "closed" | 3 Evidence validity | Slow conclusion; VAL-1 |
| Duplicate threshold | VAL-1 1.02; VAL-3 1.05 | With a unique key, any ratio above 1.00 is a defect; 1.02 is the alert level | 3 | — |
| False-alarm rate-ratio threshold | VAL-1 1.25; VAL-3 1.15 | CAPA if point estimate ≥1.15 with lower bound >1; close only if upper bound <1.15; otherwise extend sampling | 3 | — |
| Before-update cohort as the key discriminator | VAL-3 / RED-3: confounded, since new enrollees only ever get the new app | Supporting analysis only | 3 | — |
| Deduplication key | VAL-1: onset time / EMB-2: (serial, boot_count, event_seq) | Use EMB-2's key; date episodes by onset with the device clock validated | 3 | Telemetry may lack the key (EMB-2 gap) |
| Baseline PPV 0.84 | PRD-2 / VAL-1 assumed it / RED-3: borrowed from another device | Measure it from the pre-update groups; retract the claim from communications | 2/3 | — |
| PCCP acceptance wording | REG-2: notifications = adjudicated count / RED-3 | Notifications = unique device episodes | 3 | — |
| Interim guidance scope | CLN-1: consider all sites / PRD-2: other sites only if not site-specific | Index clinic now. All-site labeling reminder **decided by RA within 7 days**, defaulting to yes if any data-path defect is confirmed | 1 Safety vs 6 Product | **Human decision flagged** |

## Quantities and budgets
- Significance of the single-clinic signal under stated assumptions (200 patients × 42 days, 0.05 notifications/patient-day, NB k=0.5): z≈1.73, p≈0.08. Detecting it reliably needs ≥880 baseline episodes, or ≥1,670 with Bonferroni across 40 clinics (VAL-1).
- Chance that one of 40 clinics crosses p<0.05 by chance: ≈0.87 (VAL-1, checked by RED-3).
- PPV scenarios if baseline were 0.84: all extra notifications false gives 0.646; all true AF gives 0.877. **These are scenarios, not observations** (VAL-1, RED-3).
- PPV CI half-width: about ±0.11 at 170 per group with design effect 1.6; about ±0.05 at about 650 per group (RED-3).
- Same +30% rise with opposite PPV movement (Se 0.95, Sp 0.98, 2% prevalence): prevalence going from 2% to 3.25% raises PPV from 49% to 62%; specificity falling from 98% to 96.8% lowers PPV to 38% (VAL-1, doc 07 §2.4).
- A coverage rise from 40% to 52% alone gives ×1.30 (SIG-3).
- Phone replay agreement ≥99.9% on a near-threshold-enriched set (RED-1/RED-3). Immediate software CAPA if coverage drops ≥5 percentage points (VAL-1).

## Unresolved dissent and open questions
- **Not yet known:** whether telemetry carries event_seq/boot_count and the device episode ID, whether per-window confirm scores are logged, whether the clinic uses a shared hub or managed phones, the scope of our actual authorized PCCP, and whether a clinic-level configuration exists.
- **The 30% figure itself is unverified:** we don't know what the clinic counted (portal events or notifications patients received).
- **Software safety class:** Class B vs C is unresolved, pending the risk-control rationale.
- **Unverified thresholds:** the PSI cut-offs, the 5% site cap and all regulatory clocks are unverified (V).
- **Possible fleet-wide flaw:** if replay acceptance is confirmed, the same flaw may be exploitable fleet-wide (RED-2).
- **Gaps in this review:** no mobile-app engineering specialist exists on the team. `reg-regulatory-strategist`, `emb-verification-engineer`, `sec-device-security-architect`, `sec-privacy-governance-officer` and `cln-alarm-safety-specialist` were named as handoffs but were not consulted in this pass.

## Next actions
| # | Action | Owner | Depends on | Due |
|---|---|---|---|---|
| 1 | Complaint + CAPA; record the awareness date; ask the clinic about harms | REG-3 / QA-RA | — | D0 |
| 2 | Pause rollout; tag-only dedup; freeze OTA; no threshold or SQI changes | App team + EMB-2; sign-off by CLN-4 | — | D0–1 |
| 3 | Legal hold; write-once log export; do not sync returned devices | REG-3, RED-2 | — | D0–1 |
| 4 | Interim guidance letter to the index clinic | Medical Affairs, PRD-2, RA | 1 | D1–3 |
| 5 | Lock the analysis plan, thresholds and quarantine manifests | VAL-1, audited by RED-3 | — | D2 |
| 6 | Device log vs cloud comparison and decomposition | Data eng + EMB-2, VAL-3 | 3 | D2 |
| 7 | Code and configuration diff of the two app builds; version cross-tab | App team, EMB-2, SIG-3, VAL-3 | 6 | D3–6 |
| 8 | Phone-model replay; score mass near threshold; sensor bit-exact check | EMB-1, EMB-3, RED-1, TML-2 | 7 | D3–7 |
| 9 | Replay/binding/signature security checks (authorized) | RED-2, SEC-1 | 3 | D3–7 |
| 10 | Blinded adjudication + patch sub-study | CLN-1, VAL-2, SEC-2 (PHI) | 5 | D5–14+ |
| 11 | Mixed-model difference-in-differences, case-mix and subgroup analyses | VAL-1, VAL-3 | 5, 6 | D5–12 |
| 12 | MDR/806/EU vigilance determination; all-site guidance decision | REG-1 + REG-3 + counsel | 6–11 | ≤D7 provisional; final at root cause |
| 13 | Fix routing (design change vs PCCP vs submission) and acceptance testing | REG-2, EMB-3 | root cause | after D14 |
| 14 | Ongoing per-clinic × version × OS monitoring and funnel plots | VAL-1, VAL-3 | 5 | continuous |
| 15 | Consider adding a mobile-app/companion-software specialist to the team | meta-agent | — | backlog |

## New sources (not yet in docs/10-sources.md; for a human to review)
- 21 CFR Parts 803 (803.50, 803.53), 806 (806.10, 806.20) and 820.35 (REG-3, REG-2, PRD-2, RED-2). M/V
- FDA, *Deciding When to Submit a 510(k) for a Software Change to an Existing Device* (2017). M
- FDA, *Medical Device Reporting for Manufacturers* (2016). V
- FDA, *Postmarket Management of Cybersecurity in Medical Devices* (2016). M; check whether it has been superseded.
- EU MDR 2017/745 Arts 2(64)–(65), 15, 83–89 and Annex IX §4.10; MDCG 2023-3 Rev.1; MDCG 2020-3; MDCG 2025-6; MEDDEV 2.12/1 rev.8. M/V
- EU AI Act 2024/1689 Art 3(23) and 43(4). M
- ISO/IEC 29147:2018 and 30111:2019. M
- Van Gelder IC et al., 2024 ESC AF Guidelines, *Eur Heart J* 2024;45:3314. V
- Page 1954 (CUSUM); Spiegelhalter 2005 (funnel plots); Wagner 2002 (interrupted time series); Benjamini–Hochberg 1995. M
- MCUboot documentation, https://docs.mcuboot.com. V

## Agents consulted
- **VAL-3 `val-fairness-shift-analyst`:** decomposition, difference-in-differences, case-mix and drift tests, subgroup plan.
- **VAL-1 `val-biostatistician`:** significance and multiplicity maths, mixed-model design, adjudication sample size, decision tiers.
- **SIG-3 `sig-sqi-fusion-engineer`:** SQI and coverage hypotheses, analysed-hour decomposition, warning against tightening SQI.
- **EMB-2 `emb-firmware-architect`:** ranked data-path and version-skew failure modes, telemetry gaps, containment that never suppresses.
- **CLN-1 `cln-cardiac-electrophysiologist`:** adjudication protocol, clinical explanations, harm pathways, interim guidance.
- **REG-3 `reg-quality-risk-engineer`:** complaint and CAPA, reporting decision tree, risk-file and IEC 62304 actions, records to hold.
- **REG-2 `reg-pccp-specialist`:** which fixes fall inside or outside the PCCP, assessment of the app update, retraining guards, EU notes.
- **PRD-2 `prd-clinical-product-strategist`:** stakeholder and communication plan, escalation triggers, labeling implications.
- **RED-2 `red-device-pentester`** (challenger): security and integrity hypotheses ranked against benign causes, cybersecurity-event criteria, chain of custody.
- **RED-1 `red-adversarial-ml-tester`** (challenger): phone runtime and threshold mechanisms, replay tests, data-quarantine and poisoning drill.
- **RED-3 `red-evidence-leakage-auditor`** (wave 2): adopt-with-fixes verdict; 13 findings including the borrowed PPV, an unreachable closure rule, invisible sensitivity and leakage; reconciled thresholds and the list of items to lock before unblinding.

Not legal advice. Qualified regulatory counsel must verify all regulatory clocks and determinations before anything is filed.
