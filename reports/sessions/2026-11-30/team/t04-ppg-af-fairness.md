# t04-ppg-af-fairness

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 1741s · turns 1 · cost $19.116132599999997
- **Specialists consulted:** `cln-optical-physiology-specialist`, `sig-ppg-motion-engineer`, `sig-sqi-fusion-engineer`, `tml-biosignal-ml-architect`, `hwp-low-power-hardware-engineer`, `hwp-power-characterization-engineer`, `cln-cardiac-electrophysiologist`, `val-biostatistician`, `val-biostatistician`, `val-fairness-shift-analyst`, `val-clinical-validation-scientist`, `reg-regulatory-strategist`, `prd-clinical-product-strategist`, `red-evidence-leakage-auditor`

## Prompt

> Wrist PPG AF screening notification (green + IR, 3-axis ACC, Cortex-M4F), OTC, adults 50+. Constraints: ≥ 7 days battery; notification PPV ≥ 0.80 at intended-use prevalence; no disparate performance across objectively measured skin pigmentation. Decide sampling rate, LED duty/AGC, stillness gating, SQI gates, IBI-feature model vs small CNN, and persistence rules; for each design point quantify battery days, coverage (overall, per pigmentation stratum, per activity), Se/Sp/PPV and LED energy/day. Then design the stratified validation and the labeling claims the evidence would support; have the evidence auditor check every claim.

## Answer

# Wrist-PPG AF notification (OTC, 50+): design decisions, quantities per design point, stratified validation and supportable labeling claims

**Bottom line:** Build **DP-C′**: continuous 25 Hz green PPG with sub-sample interpolation, LEDs dimmed during motion, the full AGC range only during accelerometer-still periods, IR as a fallback channel, and an IBI-feature GBDT. Notify only after **≥30 AF-positive analysable minutes**. Every agent agrees that DP-D (continuous 100 Hz green + IR with a CNN) fails the 7-day battery requirement in the darkest skin stratum. DP-A (opportunistic, still-window only) wins on battery but loses on sensitivity, on the pigmentation gap and on PPV in the 50–64 band. **No number below is a measurement.** Every quantity is a hand-calculated engineering estimate (status V): useful for choosing between designs and sizing studies, not for labeling. The evidence auditor found two dataset leaks in the plan and an error in my own interim battery figure. It also found that **PPV ≥0.80 cannot be demonstrated for ages 50–64**. The labeling the evidence can support is therefore narrower than the brief: an "irregular rhythm notification", PPV claimed only for 65+ and per age band, a pigmentation claim limited to coverage parity, and a battery claim stated at the AGC ceiling.

## Integrated recommendation

1. **Architecture: DP-C′ as lead, DP-A as fallback, DP-B and DP-D rejected.**
   - DP-C′ detects a 1 h AF episode with probability about 0.98, against about 0.81 / 0.73 (light / dark skin) for DP-A. It also has higher subject-level sensitivity (0.85 vs 0.80 at 90 days) and is immune to random window errors (SIG-3, VAL-1).
   - DP-D: 5.8–7.4 days derated in the dark stratum (HWP-1, HWP-2) [S79] (M).
   - DP-B: 50 Hz roughly doubles LED energy with no demonstrated gain, and a raw-PPG CNN carries amplitude shortcuts that track pigmentation (TML-1, HWP-1).
2. **Sampling: 25 Hz green with mandatory interpolation.** The fiducial is the maximum-slope point, found by 4× polyphase upsampling and a parabolic fit. Without interpolation, about 28 ms of RMSSD noise mimics irregular rhythm. Move to 50 Hz only if an ablation shows more than 1 percentage point gain in specificity on ectopy (SIG-2, CLN-3, TML-1) [S20] (H).
3. **Optics and AGC.**
   - Parts: a MAX86141-class AFE, two green LEDs in parallel plus one IR, a BMA400-class accelerometer, an nRF52840 (M4F) and a 200 mAh cell (HWP-1).
   - AGC adjusts gain first, then pulse width, then LED current, aiming for a DC level of 40–75% of full scale. It is **frozen inside each 60 s window**.
   - The ceiling is about 15× the reference current, and only during still periods.
   - At the ceiling, or with low perfusion index, ambient light or a tattoo, the device tries IR and otherwise **abstains with a reason code**. It never classifies a low-SNR window.
   - An off-wrist guard is required.
   - (CLN-3, HWP-1, HWP-2) [S101] (H for method). A 15× green ceiling needs an IEC 62471 photobiological check (REG-1, RED-3).
4. **Stillness gate.**
   - Enter still when dynamic RMS (0.3–10 Hz) stays below 10 mg for 10 s with less than 5° rotation. Stay still while below 20 mg. Abort above 50 mg or when the tremor flag (3–12 Hz) is set.
   - Add a PPG–accelerometer coherence rejector and a vibration veto for driving.
   - No adaptive motion cancellation in v1 (SIG-2) [S25, S27] (H/M).
5. **SQI gates, all noise-normalised, combined with AND.** G0 hardware/contact/AGC, G1 stillness, G2 SNR ≥10 against the window's own noise, G3 skewness, G4 agreement between two beat detectors (qppg + MSPTDfast, F1 ≥0.90), G5 upstroke template r ≥0.86, G6 physiological feasibility, G7 ≥30 valid IBIs.
   - **Rhythm-dependent quality rules are banned:** IBI-ratio, ±20%-neighbour and RMSSD-based rules all reject AF preferentially.
   - The gates must pass a test that AF windows are not rejected more often than sinus windows: odds-ratio upper bound ≤1.25 and no rhythm × skin-stratum interaction (SIG-3) [S45, S46] (H/M).
6. **Model: IBI-feature GBDT only in v1.** At most 100 trees of depth ≤4, with ectopy features (short–long pairs, bigeminy index, Lorenz-plot clusters).
   - This keeps TFLM and CMSIS-NN out of the SOUP and matches the tachogram-based predicate.
   - An INT8 DS-CNN veto (about 9k parameters, 0.32 M MAC, at 25 Hz) is a future PCCP modification (M1) (TML-1, REG-1) [S102, S90] (M/H).
   - One global threshold, frozen on development and silent-mode data. Per-skin-tone thresholds are not deployable on an OTC device (VAL-1, RED-3).
7. **Persistence (DP-C′).**
   - A run opens when ≥8 of the last 10 analysable windows are positive.
   - Notify at ≥30 AF-positive analysable minutes with ≥80% of the run positive.
   - The run closes after 3 negatives or a 15-minute gap. Re-notify at most once every 7 days (CLN-1).
   - **Acceptance criterion: a sustained false-run hazard below about 4.8e-4 per persistently irregular subject-day (pooled), or below 1.1e-3 for 65+.** This is measured by replaying the exact firmware logic on concurrent ECG, and it replaces "per-window FP ≤10%" (VAL-1, RED-3).
8. **Validation ladder** (VAL-2, with RED-3's corrections):
   - Stage 0: optical feasibility, about 120 subjects, objective ITA, go/no-go.
   - Stage 1: retrospective development, with **holdouts that were never used for training**.
   - Stage 2: silent mode, about 350 subjects, **DP-C′ production firmware on target**.
   - Stage 3: pivotal, two cohorts.
   - Stage 4: post-market sentinel monitoring.
9. **Pivotal endpoints.**
   - **Primary PPV:** concurrent-ECG PPV of the *first* notification per age band, 14-day horizon, lower 95% bound ≥0.80. This needs about 108 first notifications per age band claimed (VAL-1).
   - **Primary sensitivity:** end-to-end subject sensitivity for AF ≥60 min (non-analysable time stays in the denominator), lower bound ≥0.75, from undiagnosed or paroxysmal AF (VAL-1, VAL-3, RED-3).
   - **TP rule:** a notification counts as correct only if ≥50% of its run windows overlap adjudicated AF (VAL-2).
   - **Reference standard:** a ≥14-day patch, read by two blinded cardiologists with an EP tiebreak, κ ≥0.80, absolute clock error ≤2 s (CLN-1, RED-3) [S88] (M).
   - **Reporting:** STARD 2015, TRIPOD+AI and DECIDE-AI items [S83, S84, S86].
10. **Pigmentation validation** (VAL-3, VAL-1, CLN-3).
    - Measure ITA° with a spectrophotometer at the wrist under the sensor, plus Monk. Never use Fitzpatrick.
    - Four strata: S-I ≥41°, S-II 10–41°, S-III −30–10°, S-IV <−30°. S-III + S-IV ≥25% of enrolment; S-IV ≥10%.
    - The primary fairness family must pass as a whole: coverage ratio, end-to-end sensitivity difference, false-positive ratio and false-positive-prone fraction, standardised PPV, and battery life in every stratum.
    - Contrasts are g-computation standardised, never adjusted for mediators, and **never use Bayesian borrowing**.
    - If too few AF-positive S-IV subjects are recruited, a pre-specified tier rule decides what can be claimed: Tier A ≥100, Tier B 50–99, Tier C <50.
    - [S101, S30] (H).
11. **Regulatory path.** 21 CFR 870.2790, **product code QDB** (not QDA). Traditional 510(k) with DEN180042 as the predicate and K212372 as a reference. Hold a **Pre-Submission first**, because the dedicated hardware brings in IEC 60601-1/-1-2/-1-11, ISO 10993, IEC 62133-2, IEC 62471, §524B and IEC 62304 Class B (REG-1) [S102, S119, S114] (M/H). Not legal advice; confirm with counsel.
12. **Labeling** (PRD-2, REG-1, verdicts from RED-3):

    | Claim | Status |
    |---|---|
    | "Irregular rhythm notification suggestive of AF" | Supportable with conditions |
    | "Screening" (any user-facing text) | **Not supportable** |
    | PPV per age band, 65–74 and ≥75, with π, horizon and TP rule stated | Supportable with conditions |
    | **PPV ≥0.80 for ages 50–64** | **Not supportable** |
    | **Pooled 50+ PPV** | **Not supportable** |
    | Sensitivity by wall-clock episode duration, nothing claimed under 30 min | Supportable with conditions |
    | Measured coverage statement | Mandatory |
    | "Pre-specified coverage parity across ITA strata was met" | Supportable with conditions |
    | **"Works equally on all skin tones"** | **Not supportable** |
    | Battery ≥7 days in the tested ITA range, measured at the AGC ceiling | Supportable with conditions |
    | **Atrial flutter detection** | **Not supportable** |
    | **AF burden or minutes, or a "persistent" tier** | **Not supportable** |
    | "Rhythm checks unavailable" message and "no notification ≠ no AF" | Mandatory |

## Quantities per design point (all V estimates; ranking inputs only, not performance)

| | DP-A (opportunistic, 25 Hz, IBI) | DP-B (opportunistic, 50 Hz, CNN) | DP-C (continuous 25 Hz) | **DP-C′ (lead)** | DP-D (continuous 100 Hz green+IR, CNN) |
|---|---|---|---|---|---|
| Battery days derated, light / dark 3× (HWP-1 200 mAh ×0.70 ; HWP-2 180 mAh ×0.585) | 234 / 192 ; 157 / 137 | 207 / 150 ; 142 / 113 | 67 / 32 ; 54 / 34 | Not tabulated by HWP | 15 / **7.4** ; 14 / **7.2** |
| Battery at the 15× AGC ceiling, dark (RED-3 recompute) | ≫7 d | ≫7 d | **7.8–10.2 d** (fails with 5 °C derating) | **13.6–16.8 d** | fails |
| LED energy/day, light / dark 3× (HWP-1 ; HWP-2) | 0.85 / 2.55 J ; 0.63 / 1.9 J | 1.7 / 5.1 J ; 1.27 / 3.8 J | 15 / 45 J ; 8 / 24 J | ≈55% of DP-C (CLN-3), light skin only (RED-3) | 92 / 221 J ; 64 / 160 J |
| Coverage, share of worn day (SIG-2 ; SIG-3) | 4.2% ; 6.5% | ≈ same as DP-A | 34% ; 31.5% | ≤ DP-C, not estimated | 36% ; 33% |
| Coverage by activity, light (SIG-3): sleep / sedentary / ADL / walking | 8.9 / 7.5 / 3.1 / 0.5% | 9.0 / 7.7 / 3.2 / 0.5% | 59.5 / 28.0 / 5.2 / 0.5% | n/a | 63 / 30 / 5.6 / 0.6% |
| Coverage ratio, dark vs light (SIG-3 ; SIG-2) | 0.92 ; 0.85 | 0.93 | 0.88 ; 0.84 (**fails the 0.90 point**) | **unestimated** | 0.95 |
| P(detect 1 h episode), light / dark (SIG-3) | 0.81 / 0.73 | 0.82 / 0.76 | ≈0.98 / 0.97 | ≈DP-C | ≈0.98 |
| Per-window Se, AF vs sinus / Sp sinus / Sp frequent ectopy (TML-1; FP32, off-target literature) | 0.90–0.96 / 0.97–0.99 / **0.70–0.90** | 0.92–0.97 / 0.97–0.99 / 0.80–0.93 | as DP-A | as DP-A (0.85–0.95 with the future CNN veto) | 0.93–0.98 / 0.98–0.995 / 0.85–0.95 |
| Subject Se at 30 / 90 days (VAL-1) | 0.70 / 0.80 | — | — | 0.75 / 0.85 | — |
| PPV, 90-day horizon (VAL-1) | 50–64: **cannot reach 0.80 for any q**; 65–74: 0.84 at q=0.05 | — | — | λ2=1e-3/day: 50–64 **0.58**, 65–74 0.82, ≥75 0.88, pooled 0.69 | — |

Context for the PPV row. Design prevalence (CLN-1) is 0.5% at 50–64, 2% at 65–74, 4% at ≥75, and about 1% pooled. To reach PPV ≥0.80, the false-notification probability over 90 days must stay ≤0.107%, 0.434% and 0.885% for those three bands, which is about 0.72 per 1,000 user-months pooled (VAL-1). Steady-state PPV after prevalent AF has been notified is about 0.6 (VAL-1).

## Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Lead architecture | DP-A has the best battery (HWP); DP-C′ has better coverage, Se_p and pigmentation gap (SIG-3, VAL-1, VAL-3) | DP-C′. Battery is not binding for A, B or C | Clinical validity (3) over product (6) | DP-C′ coverage parity unestimated; Phase 0 must show it (CLN-3, SIG-3) |
| DP-D | Upper bound on accuracy (TML-1) vs battery failure in dark skin (HWP-1, HWP-2) | Rejected | Equal battery life across strata = essential performance + fairness | — |
| My interim "26–34 d" battery figure | Orchestrator digest vs RED-3 | **Corrected:** DP-C′ is 13.6–16.8 d at the ceiling. It still passes, with about 2× margin, not 4× | Clinical validity of evidence | Ceiling bench test at 5 °C with an end-of-life cell (HWP-2) |
| Optical multiplier | CLN-3 4.5× (2–10×) vs HWP-1/2 3× | Size everything at the AGC ceiling, which makes the multiplier irrelevant to the battery claim | Safety / validity | Phase 0 measures the real value (CLN-3) |
| PPV acceptance criterion | CLN-1 per-window FP ≤10% vs VAL-1 false-run hazard λ2 | Use VAL-1's λ2, which RED-3 also endorses | Clinical validity | λ2 unmeasured; it is the top evidence gap |
| TP rule | CLN-1 ≥3 windows vs VAL-2 ≥50% of run windows | ≥50% primary, ≥3 as a sensitivity analysis | Clinical validity | — |
| Intended-use cohort size | CLN-1 >20k; VAL-2 4k; VAL-1 8.5–10k | About 8,500–10,000, age-stratified. 4,000 rejected: at the target error rate it expects about 7 false notifications against a limit of 2 | Clinical validity | Cost and time (VAL-2 puts the pivotal at $10–18M, V) |
| AF-positive subjects per stratum | CLN-3 50; VAL-3 ≥100 (S-I, S-IV); VAL-1 ≥120 all strata | ≥100 is the minimum and 120 is preferred; 50 is underpowered (power about 0.56) | Clinical validity | **Human decision on budget** |
| Pigmentation sensitivity endpoint | VAL-1 PG2 counts analysable windows only vs VAL-3 F2 end-to-end | End-to-end (F2) is primary, because abstention can hide disparity | Clinical validity | Margin of −0.05 vs −0.15 is a **human decision** |
| Coverage-ratio point criterion | CLN-3 ≥0.85; SIG-3, VAL-2, VAL-3 ≥0.90; VAL-1 lower bound only | Lower bound ≥0.80 is required; the point criterion is a **human decision** | — | DP-C already fails 0.90 on current estimates |
| PPV definition | REG-1: align to K212372 (concurrent, already-notified users) vs the user's constraint (intended-use prevalence) | First-notification intended-use PPV is primary; predicate-style PPV is a secondary for substantial-equivalence comparison | Regulatory (2) is satisfied by reporting both | **Human and counsel decision** |
| Age in the IFU | REG-1 50+ IFU; PRD-2 65+; VAL-1, VAL-2 and RED-3 say 50–64 is not demonstrable | Recommend 65+ for v1. A 50+ IFU would breach the user's own PPV constraint for 50–64. Expansion needs a new submission, not a PCCP (REG-1) [S90] | Regulatory + validity | **Human decision** |
| Documentation level | REG-1 Basic vs team default Enhanced | Prepare Enhanced artefacts and ask at Pre-Sub | Regulatory | Counsel |
| Tremor prevalence | SIG-2 ~6% vs VAL-3 4.6% | 4.6% at ≥65 (Louis & Ferreira; RED-3 verified, M) | Evidence | — |

## Leakage and evidence findings (RED-3, must be fixed)

| # | Finding | Status |
|---|---|---|
| L1 | **AFDB and MITDB are in both the pre-training set and the "external" holdouts** | Critical: re-declare the holdouts |
| L2 | MIMIC PERform AF was used to choose the beat detectors and is also an external holdout. It is also ICU fingertip data | Use for robustness only |
| L3 | No identity registry across Phase 0 / development / silent / pivotal; known-AF clinic patients are likely to re-enrol | Needs a registry |
| L4 | TML-1's per-ITA threshold selection | Banned; one global threshold |
| L5 | Bayes transport of PPV from the ectopy-enriched non-AF cohort | 90-day PPV must be labeled as modelled |
| L6 | Spectrum bias from known AF in Cohort A | Separate Se analysis for paroxysmal, undiagnosed AF |
| L13 | Silent mode emulated DP-A offline, not on target | Silent mode must run DP-C′ production firmware |
| L14 | Parity check covered decisions only, not features | Needs bit-exact feature and score parity |

The auditor scored the non-negotiables against the current plan as follows. Patient-level splits (L1, L3) and on-target metrics fail. Parity, PCCP mapping and PHI handling are partial. SOUP pinning is unknown.

Precedent corrections:
- Apple: notification PPV 0.84, tachogram PPV 0.71. My original brief had these reversed.
- Huawei: 91.6% is a signal-level PPV. Person-level confirmation was 87%, so docs/01 overstates it and needs a maintainer note.
- DEN180042: its primary endpoint missed. The 78.9% figure is a secondary result (V).
- K230292 is a weak QDB reference.

## Unresolved dissent and open questions

- **Human decisions:**
  - 65+ vs a 50+ IFU with 50–64 PPV disclosed.
  - PPV definition and horizon.
  - Coverage-ratio point criterion (0.85 vs 0.90).
  - F2 margin.
  - AF-positive subjects per stratum (100 vs 120).
  - Budget for a pivotal of about 10k subjects.
  - Whether the user's "PPV ≥0.80" constraint applies per age band or pooled. PRD-2 assumes per band.
- The EU AI Act Annex I date is disputed: 2 Aug 2028 (REG-1, V) vs 2027 ([S111]).
- The true false-run hazard λ2 and the prevalence of persistently irregular non-AF users govern every PPV number, and neither has been measured.
- Every agent did its arithmetic by hand because shell access was denied. VAL-1 asks for a Monte Carlo re-run of both persistence state machines.

## Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Phase-0 optical feasibility: multiplier, ceiling hits, 25 Hz beat F1 in AF, coverage per activity and ITA | CLN-3, SIG-2, SIG-3 | ITA SOP |
| Measure λ2 and persistently-irregular prevalence by age band on concurrent ECG, using firmware replay | VAL-1, CLN-1 | Silent-mode data |
| Re-declare holdouts; commit patient- and site-disjoint manifests; cross-phase identity registry | TML-4, VAL-2 | — |
| DP-C′ battery bench at 15× ceiling, 5 °C, end-of-life cell; IEC 62471 at ceiling | HWP-2, HWP-3 | Prototype |
| Bit-exact DSP, feature and GBDT parity in CI; pin SOUP | EMB-1, EMB-3 | Firmware |
| Monte Carlo of the DP-C′ and DP-A rule state machines | VAL-1 | Shell access |
| Pre-Sub package: hardware scope, PPV definition, two-cohort design, ITA strata, PCCP M1/M2 | REG-1, REG-2 | Decisions above |
| Raw-PPG research stream governance; Optical Pigmentation Index treated as a race proxy | SEC-2 | — |

## New sources (not yet in docs/10-sources.md; for a human to review)

- Zaunseder S et al., "SNR is more important than sampling rate…", *BSPC* 2022 / arXiv 2202.13651 (M)
- Charlton PH et al., MSPTDfast, *Physiol Meas* 2025, doi:10.1088/1361-6579/adb89e (M)
- Ajmal et al., Monte Carlo of skin tone and obesity in wrist PPG, *Biomed Opt Express* 2021;12:7445 (V)
- Jacques SL, *Phys Med Biol* 2013;58:R37 (M)
- Chardon A et al., ITA typology, *Int J Cosmet Sci* 1991 (M)
- Fallow BA et al., *J Clin Monit Comput* 2013 (V)
- Louis & Ferreira, *Mov Disord* 2010 (M)
- Jones E et al., "Selective classification can magnify disparities", ICLR 2021 (M)
- Sounderajah V et al., STARD-AI, *Nat Med* 2025 (H per VAL-2; RED-3 marks V)
- ARTESiA (*NEJM* 2024), NOAH-AFNET 6 (*NEJM* 2023), McIntyre meta-analysis (*Circulation* 2024), LOOP (*Lancet* 2021), ESC 2024 AF guideline (M/V)
- Poh 2018 (*Heart*) and Tison 2018 (*JAMA Cardiol*) (M)
- 21 CFR 870.2790 / QDB classification; K212372; K213971; K230292 (M/V)
- USPSTF AF screening, *JAMA* 2022 (M)
- IEC 62471 (M)
- Maintainer notes: upgrade [S27] to H; correct the Huawei figure in docs/01; check the [S99] date, the [S111] date and [S90] reissue status.

## Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| CLN-3 | Optical physiology | Wavelength roles, pigmentation multiplier, AGC and abstention, ITA protocol, Phase 0 |
| SIG-2 | PPG and motion | 25 Hz with interpolation, detectors, stillness gate, windows per activity |
| SIG-3 | SQI and fusion | Gate stack, ban on rhythm-dependent rules, coverage metrics, parity test |
| TML-1 | ML architect | IBI-GBDT v1 plus CNN cascade, per-window ranges, compute |
| HWP-1 | Low-power hardware | Parts, AGC, current breakdowns, battery per design point |
| HWP-2 | Power characterization | Derated battery model, sensitivity analysis, measurement plan |
| CLN-1 | Electrophysiologist | Target condition, persistence rules, prevalence, reference standard |
| VAL-1 | Biostatistician | PPV and horizon math, λ2 criterion, sample sizes, PCCP margins. The first run failed on a rate limit and was re-run |
| VAL-2 | Clinical validation | Study ladder, pivotal synopsis, reporting standards, leakage controls |
| VAL-3 | Fairness and shift | Primary fairness family, tiers, subgroups, post-market drift |
| REG-1 | Regulatory strategist | QDB / 510(k) path, claim boundaries, draft IFU, EU position |
| PRD-2 | Product strategist | Claim-to-evidence matrix, 65+ launch, labeling wording |
| RED-3 | Evidence auditor | Audit of every quantity and claim; leakage findings L1–L17; corrections to precedents and to my battery figure |
