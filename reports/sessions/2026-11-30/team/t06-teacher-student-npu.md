# t06-teacher-student-npu

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 832s · turns 1 · cost $10.9136893
- **Specialists consulted:** `tml-distillation-scientist`, `tml-quantization-engineer`, `emb-ml-runtime-engineer`, `hwp-power-characterization-engineer`, `emb-verification-engineer`, `sec-device-security-architect`, `reg-pccp-specialist`, `red-evidence-leakage-auditor`, `prd-systems-architect`, `cln-cardiac-electrophysiologist`

## Prompt

> We have a 12-lead ResNet teacher (PTB-XL + CODE-15%) and need a single-lead (Lead I) wearable student for AF and conduction abnormalities. Choose between a Cortex-M4F (nRF54L15) running INT8 on CPU and an Alif Ensemble (M55 + Ethos-U55) running on the NPU: distillation plan, student size, operator coverage on Vela, latency/energy, bit-exact verification, SOUP/SBOM implications and how each choice constrains later PCCP updates. Recommend one, with a quantified trade-off table.

## Answer

# Lead-I student from a 12-lead teacher: nRF54L15 on the CPU or Alif M55 + Ethos-U55 on the NPU?

**Bottom line:** Build it on the **nRF54L15 with an INT8 CPU student of about 40k parameters (TFLM + CMSIS-NN)**, and design the model so it could later move to the Ethos-U55 without changes. This is provisional until two things exist: target-device data and the NPU-student ablation. Two of your premises are wrong. The nRF54L15 is a **Cortex-M33 at 128 MHz**, not an M4F. The **Ensemble E1C has no BLE radio**, so a single-chip Alif design means the **Balletto B1**.

With the small student, both chips meet the ≥7-day target, and the battery difference between them is smaller than the modelling error. The nRF54L15 then wins or ties on everything else:
- The bit-exact check is simpler.
- The SBOM is smaller, and its vulnerability feeds are actually published.
- Verification takes roughly 1.5–1.9× less effort.
- More kinds of later model update fit inside the change plan (PCCP), the pre-approved envelope for model updates.

The larger NPU student (~42 M MAC) **fails the 7-day target on the nRF54L15** in the pessimistic case (~4.6 d). It is only worth having if a pre-registered ablation (A8) shows a real gain on a conduction class when measured as INT8 on the target. Before any of this ships, three things must be fixed: possible patient overlap between the teacher and the test set; an unresolved choice between a wrist device and a continuous chest patch; and the fact that an RR-gated CNN never analyses regular-rhythm conduction abnormalities.

## Integrated recommendation

1. **Target: nRF54L15 (Cortex-M33 @128 MHz, 1.5 MB RRAM, 256 KB RAM) running the S-CPU student in INT8 on TFLM + CMSIS-NN.** Never use the E1C plus a separate radio chip: Balletto B1 beats it on every axis. *(PRD-1 decision record; agreed by TML-2, EMB-1, EMB-3, HWP-2, SEC-1, REG-2)* [S72, S74 (H), S79 (M)]

2. **Distillation plan** *(TML-3, amended by CLN-1 and RED-3)* [S68, S61, S04, S22]
   1. **Teacher first.** Retrain the 12-lead teacher (T12) from scratch on the student's training patients only: PTB-XL folds 1–8 plus CODE-15% training patients, split by patient_id. Any published CODE model saw all of CODE-15%, because CODE-15% is a subset of CODE. *(RED-3 C1, Critical)*
   2. **Lead-I teacher-assistant (T1).** Initialise T1 from T12 and train it with lead dropout ramping from 0.3 to 1.0. Losses: BCE plus a cross-lead cosine loss to T12's penultimate layer. CLOCS pretraining is optional and may only use training patients.
   3. **Student loss:** α·class-balanced BCE + (1−α)·T²·per-class binary KL (T=4, α=0.5) + attention transfer. Class weights use the effective-number formula, capped at 10. CODE labels it lacks are masked.
   4. **QAT and calibration.** Continue the KD loss inside QAT. Fit per-class temperatures on the **INT8 bit-exact logits**, and apply them as fixed-point post-processing outside the model, so they can be refit under PCCP without changing the model.
   5. **Validation split.** Split validation patients into **Val-A** (early stopping, thresholds, A8) and **Val-B** (temperature, ECE gate). Lock the test set. *(RED-3 H3)*
   6. **Input pipeline.** Lead I, 10 s at 250 Hz, passed through the deployed causal DSP chain. Strip CODE's zero padding and probe that pad length alone cannot predict the class (AUROC ≈ 0.5). Do not use polarity-flip augmentation; this only holds if there is an upstream polarity / wear-side check. *(RED-3 H1, CLN-1)*
   7. **Ablations A0–A9** are a deliverable. The ones that matter are A8 (S-NPU vs S-CPU) and A9 (16×8 vs int8 input, which affects 1°AVB P waves).

3. **Label set** *(CLN-1 adjudication, which overrides TML-3 where they differ)*

   | Output | Claim level |
   |---|---|
   | **AF** | Only notification-grade CNN output. Episode = ≥3 consecutive positive 10 s windows (≥30 s) [S88, S102] |
   | **Complete LBBB** | Secondary, clinician-facing |
   | **"RBBB pattern"** | Informational. The defining V1 sign is invisible in Lead I |
   | **1°AVB** | Informational and exploratory. Gated on P-wave quality, awake rest only, ≥3 windows over ≥2 h, masked during AF |
   | **Noise / unclassifiable** | Technical output; counts toward coverage |
   | **Paced (new head)** | Paced is never a negative for LBBB. Ask about pacemaker/ICD at onboarding |
   | **"Abnormal rhythm, unclassified"** (AFL/SVT) | Informational message. **Never a silent abstention** |

   - Labels are multi-label, so AF can co-occur with BBB.
   - Drop: LAFB/LPFB/axis/bifascicular, IRBBB/ILBBB/IVCD, WPW, and 2°/3° AVB as CNN classes.
   - Put the paced head and the bradycardia rules in the **initial** label set. Adding them later would be a label-set expansion, which needs a new submission. *(REG-2)*

4. **Always-on rhythm rules** run beat-by-beat, independent of the CNN. 2°/3° AV block cannot rely on a ≥3 s pause rule, because complete heart block with a regular escape rhythm may never pause. *(CLN-1; priorities to be set by `cln-alarm-safety-specialist`)* [S119]
   - **R1:** pause ≥3 s.
   - **R2:** heart rate <40 bpm for ≥60 s while awake, or <30 bpm at any time.
   - **R3:** dropped-beat pattern, i.e. an RR of about 2× the previous one.
   - **R4:** wide-QRS tachycardia is **never** reported as BBB.
   - **R5:** wide-QRS escape rhythm.
   - **Regular tachycardia ≥150 bpm** triggers the CNN immediately.

5. **Detection schedule: run the CNN on every analysable 10 s window, with no RR gate.** This costs about 8 µA (central estimate, V). It closes the safety gap where a regular-rhythm conduction abnormality is never analysed, and it means the battery claim is already a worst-case-duty claim. *(PRD-1, HWP-2, CLN-1)*

6. **Students and budgets** *(TML-3, EMB-1, PRD-1)*

   | Student | Params | MAC | Arena | Flash | Use |
   |---|---|---|---|---|---|
   | S-CPU | ~38k | ~2.5 M | 31–36 kB | 45–50 kB | Ships |
   | S-NPU | ~204k | ~42 M | 60–120 kB | — | Exists only as the A8 comparator |

   - **PCCP envelope on the nRF54L15:** ≤5 M MAC per window (hard limit 10 M); arena ≤64 kB; model flash ≤256 kB per slot; 10 s hop.
   - Regenerate MAC and parameter counts from the actual .tflite. RED-3 could not reproduce 2.47 M from the spec and got about 1.5–3.5 M.
   - If A8 is positive, first try a mid-sized student (≤5–10 M MAC) on the nRF54L15. Only then consider B1.

7. **"NPU-clean" design rules on the nRF54L15**, which keep the Balletto B1 option open at almost no cost *(EMB-1, PRD-1; Vela SUPPORTED_OPS v3.10/5.0, H)* [S75]
   - Native 2D tensors with H=1 and time on W. No Keras Conv1D.
   - Stride ≤3. Use the CONV_2D dilation attribute; no SPACE_TO_BATCH.
   - depth_multiplier = 1. ADD on same-shape tensors only. Fused ReLU, no HardSwish.
   - Global pool as **AVERAGE_POOL_2D with VALID padding**, not MEAN (MEAN has a Vela rounding history), with T_final ≤256.
   - Head is FC → int8 logits, with no Softmax/Logistic in the graph.
   - Zero QUANTIZE/DEQUANTIZE ops. Input and output are int8.
   - **Nightly Vela shadow-compile in CI**, asserting a single ethos-u op and an empty CPU-op list. On the nRF54L15 path, Vela is a tool, not shipped SOUP.

8. **Quantization** *(TML-2)* [S64–S67]
   - **Scheme:** int8 per-channel weights and per-tensor activations, `TFLITE_BUILTINS_INT8` only. Start with PTQ and move to KD-QAT if any class loses >1 pp sensitivity or >0.005 AUC.
   - **Calibration set:** about 1,000 windows from training patients, at least 50 per class, using the NSTDB first halves only, with no padded windows.
   - **FP32→INT8 gates (proposed, V):**
     - ΔSe ≤1 pp, with the CI lower bound ≥−2.5 pp;
     - ΔAUC ≤0.005; ΔECE ≤0.01; Δ+P ≤1 pp;
     - flipped-decision count reported;
     - Δ false alarms per day ≤+5%.
   - **INT4:** not used. **16×8:** only on the first layer if A9 shows it helps; this is supported by CMSIS-NN but restricted on Vela.

9. **Bit-exact verification**, 4 stages *(EMB-3, EMB-1)* [S74, S114]
   - **Stage 0:** host TFLM reference kernels at the pinned commit, cross-checked with `BUILTIN_REF`.
   - **Stage 1:** M33 FVP/QEMU before merge.
   - **Stage 2:** HIL on the hash-locked release binary. **Requires 0 mismatches**; this is the release evidence.
   - **Stage 3:** analog injection with EC57 tolerance.
   - **Add DSP golden vectors.** Right now non-negotiable #5 is only covered for the neural network. *(RED-3 H6)*
   - Pin the TFLM/CMSIS-NN rounding flags to the same setting on host and target.
   - On the nRF54L15, "bit-exact" is **designed intent (M) until HIL shows 0 mismatches**.
   - On the Alif path, parity would need Corstone-300 FVP plus mandatory HIL on silicon to catch M55 cache-coherency bugs. Vela's rounding-fix history means a ±1 LSB tolerance is possible.

10. **SOUP/SBOM and security** *(SEC-1, EMB-3)* [S95, S96, S97, S127]
    - **SBOM on the nRF54L15 path:** about 14 components in one `west.yml`, with 2–3 binary blobs (SoftDevice Controller/MPSL, Oberon). Active vulnerability feeds: Zephyr CVE/GHSA and Nordic PSIRT.
    - **Secure boot:** MCUboot with keys in KMU/CRACEN, TF-M, and APPROTECT + SECUREAPPROTECT. Choose **either** NSIB **or** MCUboot hardware downgrade protection; not both.
    - **Model updates:** ship the model as its own signed MCUboot image or as a signed manifest. The manifest carries the hash, a monotonic version, the PCCP modification ID and the runtime ABI. A golden self-test must pass before the update is confirmed. A clinical rollback is a forward-numbered re-release.
    - **What the Alif path would add:** binary Secure Enclave firmware, SETOOLS, the Ceva BLE stack, the Ethos-U driver and Vela. No public Alif or Ceva advisory feed was found (V). The Vela command stream programs a DMA bus master, so it would have to be signed like code.

11. **PCCP** *(REG-2; not legal advice, flag for counsel)* [S90 (H), S91 draft, S93]
    - **Allowed modifications on the nRF54L15:**
      - M1: retrain with a fixed architecture.
      - M2: thresholds within a pre-set range, outside the model.
      - M3: recalibration / QAT / int16.
      - M4: architecture changes inside the frozen op set (counsel to confirm).
      - M5a: TFLM / CMSIS-NN version bumps.
    - **On the Alif path,** a Vela or driver bump regenerates the deployed artifact. It is outside the PCCP envelope by default. Int16 and INT4 are restricted.
    - **Acceptance criteria for every change, all measured on target:**
      - 0 bit-exact mismatches;
      - per-class and subgroup non-inferiority with patient-bootstrap CIs;
      - false alarms per day plus coverage;
      - resource envelope: µJ and I_avg each ≤+10%, pessimistic battery life ≥10.5 d.
    - The test set must be a **sequestered target-device set**. PTB-XL/CODE Lead I is not adequate.
    - Moving from the nRF54L15 to the Alif later is expected to need a **new submission** (V).

## Quantified trade-off table

All figures are **V (modelled, not measured)** unless tagged otherwise. Ranges follow RED-3's relabelling. S-CPU ≈ 40k params / ~2.5 M MAC; S-NPU ≈ 204k params / ~42 M MAC; one inference per 10 s.

| Dimension | nRF54L15 · S-CPU (**recommended**) | nRF54L15 · S-NPU | Balletto B1 · S-CPU | Balletto B1 · S-NPU | E1C + companion radio | Source |
|---|---|---|---|---|---|---|
| Latency per inference | 20–160 ms | 0.3–0.8 s | 0.5–4 ms | ~2–17 ms | as B1 | TML-3, EMB-1 |
| Energy per inference | 0.15–0.4 mJ (central ~0.25) | 2.6–6.9 mJ | 0.016–0.09 mJ | 0.12–0.63 mJ | as B1 | HWP-2 → PRD-1 |
| Average current, central | ~76 µA | ~209 µA | ~71 µA | ~78 µA | 77–84 µA | PRD-1 |
| Battery, central (150 mAh × 0.6) | ~49 d | ~18 d | ~53 d | ~48 d | 45–49 d | PRD-1 |
| Battery, pessimistic (100 mAh × 0.5); pass line 10.5 d | **~15 d ✔** | **~4.6 d ✘** | ~15 d ✔ | ~13 d ✔ | 12–14 d ✔ | PRD-1 |
| Arena vs 64 kB ceiling | 31–36 kB ✔ | 60–120 kB ✘ | not binding | not binding | not binding | TML-3, EMB-1, REG-2 |
| Operator-coverage risk | none (~9 CMSIS-NN ops) | none | low if 100% NPU-mapped | low | low | EMB-1 (H for the op rules) |
| Bit-exact confidence | High by design; 0 mismatches expected | High | Medium (possible ±1 LSB; conflicts with NN#5) | Medium | Medium, plus the inter-chip HCI link | TML-2, EMB-1, EMB-3 |
| SOUP items / feed gaps | ~14, active feeds | ~14 | ~18–20, no public Alif/Ceva PSIRT | same | ~24+, plaintext PHI on the HCI link | SEC-1, EMB-3 |
| Verification effort | 1× (≈13 pw) | ~1× | ~1.5–1.9× | ~1.5–1.9× | ~1.9× + 3–4 pw | EMB-3 (point values V) |
| PCCP modifications in scope | M1–M5a | outside the envelope from day 0 | M1–M4, int8 only; Vela bump out | same | same, plus companion firmware | REG-2 |
| Compute headroom | ~2–4× | negative | 50–300× | ~1–7× | as B1 | REG-2, PRD-1 |
| BOM / complexity | single SoC, lowest | same | single SoC, higher (no price data) | same | 2 chips, 2 firmware images | SEC-1, EMB-1 |
| Clinical performance | **TBD on target, INT8** | TBD | same model as column 1 | +0.5–2 AUROC points on conduction classes (FP32 expectation, unsourced) | — | TML-3, RED-3 H4 |
| Weighted score (PRD-1, 1–5) | **4.54** | 3.14 (eliminated) | 3.48 | 3.36 | 2.46–2.58 | PRD-1 |

How the scores were used:
- The decision rule is **strict precedence order**, not the weighted score. The weighted score was only a cross-check.
- Even if A8 turns out positive, the weighted score stays at 4.39 vs 3.58. A proven conduction gain is the only thing that overrides it, because it counts as a safety and essential-performance gain.

## Trade-off and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Which core the nRF54L15 has | Brief says M4F; all agents say M33 | M33 @128 MHz; throughput is still M4-class | Fact correction | None |
| Alif radio | docs/06 says "E1C/B1 with BLE"; SEC-1, EMB-1, HWP-2 say E1C has no radio | Path B means Balletto B1; E1C + companion is dominated | Security (PHI on HCI) and feasibility | Docs maintainer to fix docs/06 §2 |
| Small-student MAC count | TML-3 2.47 M; EMB-1 3–10 M; HWP-2 1–5 M | Design at the TML-3 value, budget 5 M, hard limit 10 M; regenerate from the .tflite | Evidence validity | TML-3 |
| Size of the "large" student | HWP-2 modelled 20 M; S-NPU is 42.1 M | Rescaled: S-NPU on the nRF54L15 gives 4.6 d pessimistic → eliminated | **Safety (battery life is essential performance)** | HWP-2 to re-run at 42 M |
| RR-gated cascade vs conduction detection | Synthesis-matrix cascade; HWP-2 safety flag; CLN-1 ≤5 min forced run | CNN on every analysable window (~8 µA) plus always-on rules R1–R5 | **Safety** | CLN-4 to set alarm priorities |
| 2°/3° AVB handled by pause rule only | TML-3 proposed; CLN-1 rejects | Add the rate / dropped-beat / wide-QRS rules; never report an AV-block grade | **Safety** | CLN-1, CLN-4 |
| Wrist vs patch | TML-3 "wrist/patch"; CLN-1: wrist Lead I is spot-check only, and a patch is not Lead I; HWP-2 modelled continuous wear | **Unresolved; needs a human product decision** (see below) | Safety / clinical validity | PRD-2 |
| NPU ±1 LSB tolerance | TML-2, REG-2 might accept it with 0 flipped decisions; RED-3 says it breaks NN#5 | Not accepted without explicit human risk acceptance. One more reason for the nRF54L15 | Regulatory / evidence | REG-3 |
| NSTDB noise halves | TML-2 splits by halves; TML-3 augments without that restriction | One noise manifest: first halves for training and calibration, second halves for test; add device motion noise | Evidence validity | TML-4 |
| Inference cadence | EMB-1 assumed 1 per 30 s; HWP-2 assumed 10 s | 10 s windows with a 10 s hop, worst-case duty. A 5 s hop puts S-CPU right at the 0.5 MMAC/s crossover | Safety (worst-case battery claim) | HWP-2 |
| Global pooling op | EMB-1 allows MEAN; TML-2, PRD-1 prefer AVERAGE_POOL | AVERAGE_POOL_2D VALID (MEAN has a Vela rounding history) | Evidence (parity) | EMB-1 |
| Headroom vs regulatory simplicity | REG-2: only Alif keeps growth >2–4× inside the PCCP | nRF54L15 now, with revisit triggers T1–T7; migrating is a new submission | Regulatory > product value | REG-1 / counsel |
| Golden set described as "no PHI" | EMB-3; RED-3 says it violates NN#8 | Treat public waveforms as identifiable biometrics: licence tracking, no redistribution in CI artifacts | Regulatory / privacy | SEC-2 |
| Arena ceiling | ~100 kB usable (docs/06) vs REG-2 64 kB | 64 kB PCCP ceiling, leaving room for BLE, TF-M and buffers | Feasibility | EMB-2 |

## Quantities and budgets

| Quantity | Value | Agent / grade |
|---|---|---|
| nRF54L15 | M33 @128 MHz, FPU/DSP/TrustZone, 1.5 MB RRAM, 256 KB RAM, ~700 KB per OTA slot | TML-2, EMB-1, SEC-1 (H) |
| Balletto B1 | M55 @160 MHz + U55-128 + BLE 5.3 | SEC-1, EMB-1 (V) |
| S-CPU | 38,014 params, 2.47 M MAC, arena 31–36 kB, flash 45–50 kB | TML-3 (V; spec v0) |
| S-NPU | 204,246 params, 42.1 M MAC, arena 60–120 kB | TML-3, EMB-1 (V) |
| Energy per MAC | nRF54L15 ~100 pJ (61–164) + 2 µJ overhead; U55 ~5.8 pJ (2.5–13.5) + ~25 µJ overhead | HWP-2 (V) |
| NPU crossover | >20% battery gain above ~0.5–1.4 MMAC/s; S-CPU runs at 0.25 MMAC/s | HWP-2, RED-3 (V) |
| AFE regulator swing | ±25 µA, larger than the CPU-vs-NPU difference for S-CPU (MAX30003 is 85 µW, not 85 µA) | HWP-2 (M/V) |
| Forced 5-min CNN cost | ≈0.3–0.9 µA; always-on CNN ≈8 µA | CLN-1, PRD-1 (V) |
| Verification effort | ≈13 vs ≈21 person-weeks; anomaly review 1 vs 2–3 d/month | EMB-3 (V) |
| Test-set sizing | ~100 positive patients per class → Se 90% with 95% CI ≈ 82.6–94.5% | CLN-1 |
| CODE-15% | ~345,779 exams / 233,770 patients (~1.48 exams per patient) | RED-3 (M) |
| Expected INT8 deltas | AF 0–1 pp; P-wave and morphology classes 1–3 pp under PTQ | TML-2 (V) |

**Non-negotiables, plan as written** *(RED-3)*:

| # | Status |
|---|---|
| 1 | FAIL |
| 2 | FAIL now; the design passes |
| 3 | FAIL |
| 4 | FAIL |
| 5 | PARTIAL (DSP parity missing) |
| 6 | PARTIAL |
| 7 | PARTIAL |
| 8 | FAIL |

The actions below close each of these.

## Unresolved dissent and open questions

- **Form factor (blocks everything; human decision).** CLN-1 points out that a wrist device records Lead I only when the user touches it, so it is a spot check. Continuous monitoring implies a chest patch, and a patch is not Lead I. That invalidates the Lead-I BBB morphology and the battery models. Decide this before the label set or the battery claim is frozen.
- **Clinical sufficiency of S-CPU.** RED-3 notes that the agents agreeing on the nRF54L15 is partly circular: the student was sized to fit it. The recommendation reverses if any of these happen:
  - (a) A8 on Val-A, INT8, shows a lower 95% CI >0 in AUPRC for any conduction class;
  - (b) the deployed load exceeds ~0.5–1.4 MMAC/s;
  - (c) measured energy per MAC exceeds about 2× the estimate;
  - (d) the arena exceeds 64 kB with the full stack;
  - (e) the roadmap adds PPG, more leads or a second model;
  - (f) the product turns out to be a patch.
- **Alif evidence gaps are absences, not confirmations** (V). Unconfirmed: an Alif PSIRT, per-image anti-rollback, in-field Secure Enclave OTA, and TF-M/MCUboot support on Balletto.
- **Regulatory questions for counsel.** Is M4 (architecture within an op-set envelope) acceptable to FDA? Is a bit-identical Vela/toolchain bump a PCCP item or a letter-to-file? Does the "Aug 2025" PCCP guidance revision exist? The AI lifecycle guidance [S91] is still a draft.
- **Proposed thresholds needing statistical sign-off (V):** the ΔECE/ΔFA gates, κ floors ≥0.80 (AF) and ≥0.70 (BBB), the 60-minute ceiling for BBB/1°AVB analysis, and a 5 s pause threshold during AF.
- **IEC 62304 class.** EMB-3 assumes Class C. REG-3 to confirm.

## Next actions

| Action | Owner | Depends on |
|---|---|---|
| Decide wrist spot-check vs continuous patch; fix the claim level (notification vs monitoring) | `prd-clinical-product-strategist` + human | — |
| Global patient manifest: CODE-15% split by patient_id, signal-hash dedup against the CODE test set, one noise manifest, Val-A/Val-B, named external hold-out (e.g. Chapman/Georgia) | `tml-biosignal-data-engineer` | — |
| Retrain T12 on training patients only; T1 → S-CPU KD-QAT; pre-register A8/A9 on Val-A INT8 outputs; padding-shortcut probe | `tml-distillation-scientist` | manifest |
| Add the paced head and multi-label AF+BBB; produce label-mapping counts; audit CODE LBBB records for pacing | `tml-distillation-scientist`, `cln-cardiac-electrophysiologist` | manifest |
| Specify R1–R5 alarm priorities, delays and false-alarm budgets | `cln-alarm-safety-specialist` | form factor |
| NPU-clean lint plus nightly Vela shadow compile; arena measurement; CMSIS-NN dilation check | `emb-ml-runtime-engineer` | S-CPU .tflite |
| 4-stage parity CI including DSP golden vectors; HIL rig; SOUP pinning | `emb-verification-engineer`, `sig-ecg-dsp-engineer` | — |
| Measure µJ/inference and I_avg on the production build (PPK2/Joulescope); decide the AFE regulator topology; re-run the model at 42 M MAC | `hwp-power-characterization-engineer`, `hwp-low-power-hardware-engineer` | firmware build |
| Secure boot (choose NSIB or MCUboot downgrade protection), model-image slot, signed manifest | `emb-firmware-architect`, `sec-device-security-architect` | — |
| Target-device study with concurrent 12-lead + Holter, ≥2 blinded EPs, subgroup list and minimum n, false alarms/day and coverage | `val-clinical-validation-scientist`, `val-biostatistician` | form factor |
| PCCP draft: M1–M5a, nRF54L15 envelope, on-target acceptance criteria; counsel questions | `reg-pccp-specialist`, `reg-regulatory-strategist` | budgets |
| Log C1–C3 as open risks; rule on the NN#5 tolerance; confirm the 62304 class | `reg-quality-risk-engineer` | — |
| Licence review: Icentia11k (possibly non-commercial), CODE-15%; golden-set PHI handling | `sec-privacy-governance-officer` | — |

## New sources (not yet in docs/10-sources.md; for a human to review)

- Nordic nRF54L15 datasheet, key features (refines S79): https://docs.nordicsemi.com/r/bundle/ps_nrf54l15/page/keyfeatures_html5.html (H). Product page and DevZone power blog (M). DevZone TX-current measurement thread (V).
- Nordic NCS docs: KMU/CRACEN, downgrade protection (NSIB/MCUboot), TF-M, `west ncs-sbom`; Nordic PSIRT; PSA Certified nRF54L15 Level 1 listing (M/V).
- Arm Vela SUPPORTED_OPS.md (v3.10.0/v5.0.0, NXP mirror), TESTING.md, OPTIONS.md, CHANGELOG; commits MLBEDSW-7578 and MLBEDSW-3550; ethos-u-vela on PyPI (5.3.0) (H/V by item).
- Arm ethos-u-core-driver repo and issue #2 (cache callbacks); CMSIS-NN revision history / Keil pack v8.0.0 (V); Arm pruning/clustering blog; Arm ML Developers Guide 109267; Corstone-300 FVP cycle-count forum thread.
- Alif: Ensemble E1C/E3 and Balletto pages; BLE battery-life and KWS NPU articles; Security Toolkit guide AQSG0002; CNX Software E1C (2024) and B1/E1C StartKit (2026-09-15); Zephyr Alif board pages; EE Journal on the Ceva BLE IP (V).
- Fanariotis et al., NPU energy on MCUs, arXiv:2509.17533 (M, preprint).
- Zephyr vulnerabilities pages 2025/2026 (M).
- Ribeiro AH et al., CODE-15% on Zenodo 4916206 (M).
- Saglietto A et al., Front Cardiovasc Med 2024;11:1327179 (12-lead vs single-lead CNN) (V). An et al., Sensors 2024;24:7896 (V). MVKT-ECG arXiv:2301.12178 (V). LiteHeart arXiv:2511.02851 (V). Sepahvand & Abdali-Mohammadi, Inf Sci 2022 (V).
- Surawicz et al., AHA/ACCF/HRS Part III, Circulation 2009;119:e235 (M). Kusumoto et al., 2018 ACC/AHA/HRS bradycardia guideline (M). Strauss et al., Am J Cardiol 2011 (M). Glikson et al., 2021 ESC pacing guideline (M).
- FDA, *Deciding When to Submit a 510(k) for a Software Change*, 2017 (M). RAPS, CDRH FY2027 guidance agenda, 2026-10-02 (V).
- Classic ML references cited from memory (M): Cui 2019 class-balanced loss; Zagoruyko 2017 attention transfer; Mirzadeh 2020 teacher assistant; Guo 2017 calibration.

## Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| TML-3 | `tml-distillation-scientist` | 12-lead → Lead I distillation via teacher-assistant, KD loss, label set, S-CPU / S-NPU specs, ablations A0–A9 |
| TML-2 | `tml-quantization-engineer` | INT8 scheme, calibration set, per-class gates, 16×8/INT4 position, parity sources on each target |
| EMB-1 | `emb-ml-runtime-engineer` | Vela operator constraints and NPU-clean rules, arena/flash/latency estimates, parity procedure, SOUP pins |
| HWP-2 | `hwp-power-characterization-engineer` | Energy per MAC, average-current budget, battery life, NPU crossover, cascade safety finding, measurement protocol |
| EMB-3 | `emb-verification-engineer` | 4-stage parity CI, FVP limits, Class C assumption, SOUP counts, effort estimates |
| SEC-1 | `sec-device-security-architect` | SBOM deltas, vulnerability-feed gaps, secure boot / model-update design, NPU command stream as code, E1C has no radio |
| REG-2 | `reg-pccp-specialist` | Modification matrix M1–M5b, on-target acceptance criteria, Vela freeze manifest, headroom analysis |
| CLN-1 | `cln-cardiac-electrophysiologist` | Label-set adjudication, paced head, rules R1–R5, CNN interval limits, wrist-vs-patch conflict, adjudication protocol |
| PRD-1 | `prd-systems-architect` | Decision record: 6-configuration trade-off table, elimination and precedence logic, weighted score, revisit triggers T1–T7 |
| RED-3 | `red-evidence-leakage-auditor` | Critical leakage findings (teacher overlap, CODE split, no target data), false-precision relabelling, non-negotiable scorecard, reversal criteria |
