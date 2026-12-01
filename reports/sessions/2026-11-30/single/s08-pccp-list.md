# s08-pccp-list

- **Asked:** `reg-pccp-specialist` (REG-2 PCCP & AI-Lifecycle Specialist)
- **Mode:** single · `claude -p --agent reg-pccp-specialist`
- **Status:** ok · 158s · turns 16 · cost $0.7360882
- **Specialists consulted:** —

## Prompt

> Draft the Description of Modifications and acceptance criteria for a PCCP covering (a) periodic retraining of the AF model on new device data and (b) AF threshold adjustment within a bounded range, for an INT8 model on Cortex-M4F.

## Answer

## REG-2 PCCP & AI-Lifecycle Specialist: report

**Answer:** This is a draft Description of Modifications for two changes: **M1**, periodic retraining of the AF rhythm model on new device data, and **M2**, adjusting the AF decision threshold within a range validated before submission. It also covers the Modification Protocol and Impact Assessment essentials and a modification × acceptance-criteria matrix. Both modifications are drafted as **manual, global** changes (manufacturer-executed, applied to all devices). Neither may change the graph topology, op set, DSP/SQI front end, input quantization, SOUP versions, MCU, episode logic or intended use. Every candidate release must pass every criterion on the **INT8 model running on the target**, evaluated on a **sequestered, patient-separated test set**. The criteria are: per-class and per-subgroup non-inferiority against the *originally cleared* model, a false-alarms-per-patient-day ceiling, a coverage floor, **zero-mismatch bit-exact parity**, and limits on energy, latency and memory. A release that fails any criterion, or a change outside these bounds, goes to a new submission [S90][S97]. The numeric margins below are proposals that `val-biostatistician` must confirm. They are not settled values.

---

### Draft PCCP. Section 1: Description of Modifications

**Device context (assumed, since the brief doesn't specify):** a single-lead ECG wearable. The AF rhythm classifier is a DS-CNN on 30 s windows at about 128 Hz, with full-integer INT8 per the TFLite spec. It runs on TFLM + CMSIS-NN on a Cortex-M4F at 64 MHz (nRF52840-class). Outputs are {AF/flutter, non-AF, noise}, followed by fixed multi-window persistence episode logic and the SQI gate. If the device is PPG-based, the same structure applies, but skin-pigmentation strata become primary rather than secondary.

| ID | Modification | What may change | Locked (a change here is out of scope) | Trigger / cadence | Implementation |
|---|---|---|---|---|---|
| **M1** | Retrain the AF model on additional data from the cleared device | Weights and biases. Internal per-tensor/per-channel quantization scales and zero-points (from re-running the *locked* quantization recipe). Training-set composition (additions only, under §2.1). Hyperparameters within pre-specified ranges | Graph topology, layer count, op set (hash-checked), tensor shapes, input tensor scale/zero-point and the ADC→DSP→input scaling chain, quantization scheme (INT8 per the TFLite spec, locked PTQ/QAT recipe version), output classes, DSP/SQI, persistence logic, TFLM commit, CMSIS-NN version, compiler flags, MCU and clock, intended use and population | Scheduled at most once every 6 months, or triggered by a post-market drift monitor (§2.6) | Manual, global, delivered by signed OTA |
| **M2** | Adjust the AF decision threshold T within [a, b] | The scalar T, stored as an int8 output-domain integer q_T in the signed model manifest | Range bounds [a, b], persistence window count, SQI thresholds, alarm/notification priority, any per-patient, per-site or adaptive threshold | Performed after any M1 retrain (mandatory re-selection), or alone to rebalance false alarms/day against Se from post-market evidence | Manual, global, delivered by signed OTA |

**Range rule for M2.** The cleared range [a, b] is only legitimate if the premarket pivotal data show that **every** T in [a, b], evaluated on the target in steps of ≤ 1 int8 LSB of the output score, meets all of the absolute floors in §2.4. An illustrative starting point is T0 = 0.50 with [a, b] = [0.40, 0.65] in the dequantized domain. `val-biostatistician` fixes the actual values from the operating-characteristic curve. Under M1, re-selecting T after a retrain must stay inside [a, b] *and* re-pass every criterion. If the retrained model's score distribution would need a T outside [a, b], the release is out of scope.

**Explicitly out of scope (each needs a new submission):** any change to architecture or ops; a quantization scheme change (e.g., to mixed INT8/INT4 or 16×8); a TFLM, CMSIS-NN, RTOS or compiler version change; a new MCU or hardware revision; a new lead or electrode configuration; AFE gain or filter changes, which are model-input changes [docs/04 §2.2]; changes to persistence or episode logic; new rhythm classes; new indications or populations (e.g., paediatric or paced patients if they aren't indicated); on-device learning or per-patient thresholds; relaxing any acceptance criterion; releasing after any failed criterion.

### Section 2: Modification Protocol (essentials)

**2.1 Data management**
- **Sources:** recordings from the cleared device family, collected under consent/DUA in the intended-use setting. Waveforms are handled as identifiable PHI/biometric data (non-negotiable 8).
- **Reference standard:** episodes adjudicated by ≥ 2 cardiologists blinded to algorithm output, with a tie-breaker and Cohen's κ reported. Semi-automatic labels are allowed for pre-training only [docs/07 §6].
- **Patient-level separation:** split manifests (train / tune / test) by patient ID, committed with hashes. The sequestered-test ID list is a **permanent blocklist** for training and tuning. Cross-source deduplication is done on subject hash plus device serial [docs/07 §1.2].
- **Sequestered test set:**
  - Custody: held by a data steward independent of development, with access logged.
  - Use: evaluated only on frozen release candidates, after the threshold has been selected on *tune* patients.
  - Reuse budget: refreshed with prospectively collected new patients after **3 evaluations**, whether those passed or failed.
  - Size: minimum n per subgroup (§2.4). If the set falls short of this, nothing can be released until it is refreshed.
  - Supplementary regression check: AFDB/LTAFDB under EC57 [S02][S113].
- **Calibration (PTQ) set:** drawn from training patients only. It must include every class, noise level and amplitude range, uses percentile/MSE range estimation, and is versioned by hash [docs/04 §2.1].

**2.2 Retraining practices (M1)**
- Locked training recipe version: loss, class balancing, augmentation family and hyperparameter search ranges.
- Seeds and environment pinned.
- The INT8 artefact produced by the locked converter is the only artefact evaluated. FP32 results are for comparison only (non-negotiable 2).
- Data intake controls against poisoning: provenance, adjudication and anomaly screening, cross-referenced to SEC.

**2.3 Threshold selection (M2)**
- T is selected on *tune* patients only, by a pre-specified rule: maximise episode Se subject to the false-alarms/day ceiling, restricted to [a, b].
- The threshold comparison is implemented in the int8 domain. It is part of the parity suite, so the Python decision equals the firmware decision.

**2.4 Acceptance criteria**

All criteria are measured on the target with the INT8 model, on the sequestered test set, with 95% CIs from a patient-level bootstrap with ≥ 1,000 replicates. The comparator is **both** the originally cleared model (the anchor, which prevents bio-creep) and the currently deployed version. Every criterion must pass (intersection–union, so no alpha adjustment). The margins are **proposals pending `val-biostatistician`**.

| # | Criterion | Proposed pass rule |
|---|---|---|
| C1 | Episode AF Se (EC57) | Lower CI bound of Δ vs anchor ≥ −3 pp, **and** absolute ≥ the cleared labelled claim |
| C2 | Duration Se and +P; AF-burden error | Δ lower bound ≥ −3 pp; burden error not worse by > 2 pp absolute |
| C3 | Patient-level Se/Sp (AF ≥ 30 s) | Δ lower bound ≥ −3 pp (Se) and −2 pp (Sp) |
| C4 | Per-class Se/+P (AF, non-AF, noise), including the **ectopy-rich non-AF** and **atrial flutter** strata | Δ lower bound ≥ −3 pp per class. No class point estimate worse by > 1 pp |
| C5 | False alarms per patient-day | Upper CI bound ≤ 1.10 × anchor, **and** ≤ an absolute ceiling (set by CLN/VAL) |
| C6 | Analysable coverage | Drop ≤ 2 pp absolute overall and within every activity stratum |
| C7 | Subgroups: sex; age bands <65 / 65–74 / ≥75; objective pigmentation (ITA bands plus Monk scale); BMI; activity (rest / sleep / ambulatory); hardware revision and placement; BBB; frequent PAC/PVC | For each subgroup with n ≥ n_min: point estimate Δ ≥ −2 pp and lower CI bound ≥ −5 pp on Se and Sp. The worst-to-best subgroup gap may not widen by > 3 pp vs anchor. Coverage and false alarms/day are reported for every subgroup. Any subgroup below n_min blocks release |
| C8 | PPV at the intended-use prevalence | Reported. Not worse than anchor by > 3 pp (computed) |
| C9 | Calibration (ECE of the AF score) | Not worse by > 0.02 (secondary) |
| C10 | **Bit-exact parity** | **0 mismatches** in int8 output tensors *and* final AF decisions between the TFLite reference kernels (`BUILTIN_REF`) on a PC and the target on hardware-in-the-loop, over the golden-vector suite plus a full test-set replay. The DSP golden vectors are re-run too. A non-zero tolerance is **not** allowed under this PCCP |
| C11 | Graph/op identity | Op-set and topology hash equals the cleared hash. Input quantization parameters unchanged |
| C12 | Energy | Measured µJ/inference at 64 MHz and 3.0 V ≤ baseline × 1.03. Average current of the AF pipeline ≤ cleared budget. Derated battery life ≥ labelled wear duration |
| C13 | Latency and alarm delay | Worst-case inference ≤ baseline × 1.05. End-to-end AF alarm-condition delay ≤ the cleared spec |
| C14 | Memory | Flash ≤ the cleared model slot within A/B OTA. Arena ≤ the cleared arena. Stack high-water margin ≥ 20% |
| C15 | Security and traceability | Signed manifest containing: model hash, q_T, recipe hash, calibration-set hash, split-manifest hash, SOUP versions. SBOM unchanged or updated |

**2.5 Update procedure**
- **Signing and boot:** images signed with MCUboot, A/B slots, keys held in an HSM. Secure-boot verification of both the model and the manifest [S96].
- **Staged rollout:** internal → 5% → 25% → 100% of devices. Each stage lasts ≥ 2 weeks and has a gate based on false alarms/day, SQI pass rate and subgroup alarm-rate ratios.
- **Rollback:** issued as a *forward* re-release of the last authorised weights and threshold under a new version number, so it stays compatible with anti-rollback counters. Rollback is pre-specified to trigger if any gate exceeds its threshold.
- **User communication:** release notes, and a labelling/model-card update showing the current version's per-subgroup performance. The IFU describes the PCCP [S90][S93].
- **Records:** IEC 62304 maintenance record and a risk-file update for every release [S114][S116].

**2.6 Post-market monitoring (the M1 trigger):** input statistics, SQI pass rate, alarm rate per patient-day and subgroup alarm-rate ratios, each with a threshold and a named owner (SK18). A breach starts an M1 investigation. It doesn't automatically start retraining.

### Section 3: Impact Assessment (summary; FMEA rows go to REG-3)

| Modification | Benefit | Principal risks | Controls | Residual |
|---|---|---|---|---|
| M1 | Better target-device performance; corrects drift | Minority-rhythm and subgroup degradation (flutter, ectopy, BBB); quantization loss concentrated in minority classes [docs/04 §2]; overfitting to the test set; poisoning; bio-creep across releases | C1–C9 vs the anchor; test reuse budget; calibration-set rules; parity check C10; intake controls | Medium → Low |
| M2 | Rebalance false alarms/day against Se for the deployed prevalence | Lower Se means missed AF and delayed anticoagulation (stroke). Higher false alarms bring alarm fatigue, anxiety and unnecessary workup [S33]. PPV is prevalence-sensitive [docs/07 §2.4] | Pre-validated [a, b]; C5 ceiling; C1 floor; selection on tune patients only | Low |
| **M1 × M2** | — | A retrain shifts the score distribution, so a previously "safe" T can move the operating point. Retraining also changes noise-class behaviour and therefore coverage (C6) | M2 re-selection is **mandatory** after M1. The *combined* release is the evaluated unit. T must stay in [a, b] | Low |
| Either × energy/parity | — | Essentially none, because MACs are fixed. Still verified, because battery life is essential performance | C10, C12–C14 run on every release | Low |

### Modification acceptance matrix

| Criterion | M1 alone | M2 alone | M1 + M2 |
|---|---|---|---|
| C1–C4 per-class / episode / patient non-inferiority | ● | ● | ● |
| C5 false alarms per patient-day | ● | ● | ● |
| C6 coverage | ● | ○ (logged; no change expected) | ● |
| C7 subgroup non-inferiority and gap | ● | ● | ● |
| C8 PPV at prevalence / C9 ECE | ● / ● | ● / — | ● / ● |
| C10 bit-exact parity (outputs + decisions) | ● | ● (threshold compare path) | ● |
| C11 op/graph/input-quant identity | ● | ● (unchanged-hash check) | ● |
| C12–C14 energy / latency / memory | ● | ○ (smoke test) | ● |
| C15 signed manifest, SBOM, traceability | ● | ● | ● |
| T ∈ [a, b] | — | ● | ● |

● = must pass; ○ = run and record.

---

**Recommendations:**
1. Write M1 and M2 as **manual, global** modifications, each with explicit "may change" and "locked" lists, and keep everything else out of scope. Basis: the final PCCP guidance requires specific, bounded modifications, and changes outside the PCCP need a new submission [S90][S97] (H). Re-verify the guidance text with counsel, because this is not legal advice.
2. Compare every release with the **originally cleared model** as well as the deployed one, so that successive retrains can't drift downward [S90][S93] (M). The anchor rule is my design proposal; the guidance doesn't state it in those words.
3. Make the **INT8 on-target** result on the sequestered test set the only evaluated artefact, and require **zero** parity mismatches including the threshold-decision path. CMSIS-NN kernels are designed to be bit-exact with the TFLM reference kernels [S74] (H, repo); the requirement implements non-negotiables 2 and 5 [docs/04 §2.3].
4. Validate the whole range [a, b] before submission, and require threshold re-selection after any retrain, evaluated as a combined release [S90] (H); interaction analysis per [S90][S117] (M).
5. Pre-specify per-subgroup non-inferiority with a minimum n, report coverage per subgroup, and block release when a subgroup is too small. This aligns with the demographic and subgroup content of the AI lifecycle draft [S91] (M; still a *draft*, so check its status) and with objective pigmentation measurement [S101] (H). For ECG AF, a pigmentation effect is **not established**. The stratification is a precaution, not a known bias [S31] (H).
6. Report false alarms per patient-day and coverage as co-primary gates alongside Se [S33][S119][S113] (H).
7. Lock and hash the calibration set, the quantization recipe and the split manifests in the signed manifest [docs/04 §2.1] [S64] (M), and deliver updates via signed MCUboot A/B OTA with forward-version rollback [S96] (H).
8. Map the plan to GMLP principles in the submission: representative data, independent train and test sets, clinically relevant testing, and monitoring of deployed models [S93] (M).

**Quantities & assumptions:**
- **Target:** Cortex-M4F at 64 MHz, 3.0 V, nRF52840-class (assumed) [S79] (M).
- **Rhythm CNN:** about 3 M MAC per 30 s window, about 67 ms per inference, about 8 µA average [docs/06 §5].
- **Energy per inference:** 0.067 s × 3.5 mA × 3 V ≈ **0.70 mJ** (derived). The C12 tolerance of +3% covers PPK2 measurement repeatability only (assumption). It is not headroom, because the MAC count is fixed.
- **System current:** about 90–110 µA. Battery derating 30–50% [docs/06 §5].
- **Subgroup minimum n:** for Se ≈ 0.95 with a 95% CI half-width of 5 pp, n ≈ 1.96² × 0.95 × 0.05 / 0.05² ≈ **73 AF-positive patients per subgroup**, before the clustering design effect (derived). `val-biostatistician` should inflate this for within-patient correlation.
- **PPV example:** 95% Se / 98% Sp at 2% prevalence gives PPV ≈ 49% [docs/07 §2.4].
- **AF episode definition:** ≥ 30 s on ECG [S88] (M).
- **Proposed values that need VAL sign-off:** margins of −3 pp (overall), −5 pp (subgroup lower bound), false-alarm ratio 1.10, coverage −2 pp, ECE +0.02; retraining cadence of at most once per 6 months; test-set reuse budget of 3; rollout stages of 2 weeks.

**Cross-domain impacts / conflicts:**
- **VAL:** needs a sequestered, patient-separated, subgroup-powered test set (≥ ~73 AF+ patients per stratum) plus a refresh programme. This drives prospective collection cost.
- **EMB:** the parity CI must cover the full test-set replay on hardware-in-the-loop and the int8 threshold comparison. Firmware needs a q_T field in the signed manifest.
- **HWP:** a PPK2 energy run is required on every release. No current increase is allowed.
- **TML:** may not change architecture, ops, input quantization or the quantization scheme under this PCCP. Any change of that kind needs a separate modification, such as a future M3 for INT4 or M4 for a new MCU.
- **SEC:** needs an HSM signing flow, a defence against anti-rollback conflicts, and data-intake poisoning controls.
- **PRD:** labelling and the model card must be updated for each release. Under staged rollout, different users run different versions for a while.

**Risks:**
- **High, clinical:** missed AF after a retrain in a minority rhythm or subgroup that is under-represented in the test set. Mitigated by C4, C7 and the block when a subgroup is too small.
- **Medium, regulatory:** the margins, cadence or anchor rule may not match FDA expectations. A Q-Sub (Pre-Submission) on the PCCP is advisable. The lifecycle guidance is still a draft (V for current status).
- **Medium, technical:** a SOUP CVE that forces a TFLM or CMSIS-NN bump falls outside this PCCP. That would block urgent model and security co-releases unless a SOUP-update modification is added.
- **Medium, evidence:** leakage if the patient blocklist isn't enforced across device-serial or subject-hash collisions.
- **Low, energy and parity:** expected to pass, because topology is frozen.

**New sources:** none.

**Handoffs & open questions:**
- **`val-biostatistician`:** confirm the margins, n_min with the design effect, the bootstrap specification and the derivation of [a, b] from the pivotal operating-characteristic curve.
- **`val-fairness-shift-analyst`:** confirm the subgroup list, the ITA bands for ECG vs PPG, and the drift-monitor thresholds.
- **`emb-verification-engineer`:** the hardware-in-the-loop parity job, including threshold compare and full-test replay.
- **`tml-quantization-engineer`:** the locked recipe hash and calibration-set specification.
- **`hwp-power-characterization-engineer`:** baseline µJ/inference and repeatability, to validate the 3% tolerance.
- **`reg-quality-risk-engineer`:** FMEA rows from §3.
- **`sec-device-security-architect`:** forward-rollback vs anti-rollback, and HSM signing.
- **`reg-regulatory-strategist`:** product code (870.1025 vs 870.2345), Q-Sub strategy, and whether to add a SOUP-update modification.
- **`red-evidence-leakage-auditor`:** challenge the test-set reuse budget and the blocklist.
- **Open question for the clinical owner:** should persistence or episode-window count be added as a bounded M2b?

**Confidence:** medium. The structure follows the final PCCP guidance [S90] (H) and the team's non-negotiables. The numeric margins, cadence and n_min are reasoned proposals, not validated values, and the device context (ECG, nRF52840-class, product code) was assumed.
