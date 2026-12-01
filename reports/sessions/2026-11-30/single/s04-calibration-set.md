# s04-calibration-set

- **Asked:** `tml-quantization-engineer` (TML-2 Quantization & Compression Engineer)
- **Mode:** single · `claude -p --agent tml-quantization-engineer`
- **Status:** ok · 120s · turns 9 · cost $0.6101363999999999
- **Specialists consulted:** —

## Prompt

> Design the INT8 post-training-quantization calibration set for a 30-s single-lead AF/VT rhythm CNN: size, class mix, noise and amplitude coverage, provenance rules, and the per-class gates that trigger QAT.

## Answer

## TML-2 Quantization & Compression: report

**Answer:** Use a frozen, versioned set of **1,024 non-overlapping 30-s windows** (128 Hz, 3,840 samples each). Every window comes from training-partition patients only. The mix deliberately over-represents the rare classes and the extreme shapes that set the quantization ranges: about 25% sinus, 25% AF/flutter, 15% VT, 20% "other/ectopy-heavy" and 15% noise. Calibration does not follow prevalence. It also covers NSTDB `em`/`ma`/`bw` noise at 24 to −6 dB, three amplitude levels (0.5/1/2×), and every source device. Every window passes through the bit-exact Python copy of the firmware's causal fixed-point DSP chain and its SQI gate. QAT is triggered when any class loses more than 1 pp sensitivity or more than 0.005 one-vs-rest AUC versus FP32. I add pre-specified PPV, false-alarm/day, episode, calibration and per-SNR gates, because a sensitivity gate alone does not catch alarm-side damage. All gates are judged on a paired, patient-level bootstrap. The size, mix and most gate numbers beyond the two from the docs are my design proposals (V). They need the stability check in Rec 2 before they are locked.

**Recommendations:**

1. **Quantization spec (fixed, not tuned).** Use full-integer TFLite int8 with `supported_ops=[TFLITE_BUILTINS_INT8]` and int8 input and output:
   - weights symmetric per-channel (zero_point 0);
   - activations asymmetric per-tensor;
   - int32 bias with scale = s_in·s_w.

   Conversion must fail loudly if any float op is left in the graph [S64 M, S65 M]. Pin the **input** scale and zero-point from the ADC LSB → filter gain → normalization chain. Do not take them from calibration statistics. Check that the range the calibration data implies matches them. Any change to the analog front-end (AFE) gain counts as a change to the model input (docs/04 §2.2) [S65 M].

2. **Size: 1,024 windows, with a stability test.** The docs give 100–1,000 windows (docs/04 §2). I take the top end because VT and large V beats are rare and they set the ranges. 1,024 × 3,840 = 3.9 M input samples, so a 99.99th percentile still rests on about 390 tail values per tensor. Stability test:
   - Draw three calibration sets of 512 windows each, from patients who do not overlap.
   - Each per-tensor scale must agree within ±5%.
   - The per-class INT8 sensitivity across the three draws must differ by no more than 0.5 pp on the **validation** split.
   - If either check fails, grow the set to 2,048.
   
   [S66 M, S67 M; thresholds V]

3. **Class mix (stratified, not prevalence).** The label space is my assumption (see Quantities); confirm it with the architect. Each class needs at least 20 distinct patients, and no patient may supply more than 8 windows. VT may go to 10 per patient, because few VT patients are available.

   | Stratum | Windows | Must include |
   |---|---|---|
   | Sinus (normal, brady, tachy) | 256 | Low-voltage and high-voltage QRS; HR 40–150 bpm |
   | AF / atrial flutter | 256 | AF with rapid ventricular response, AF with aberrancy or bundle-branch block, AF with PVCs, paroxysmal onset/offset windows (LTAFDB) |
   | VT (and VF if it is in the label space) | 154 | Monomorphic, polymorphic, NSVT runs (≥3 V beats >100 bpm), VF/flutter (CUDB/VFDB), **wide large-amplitude complexes** |
   | Other / ectopy-heavy | 205 | Frequent PVCs, bigeminy, SVT, AV block, pauses ≥3 s |
   | Noise / unreadable | 153 | Real noisy recordings (CinC2017 "Noisy") plus synthetic noise at 0 and −6 dB |

   Large V/F complexes are the main source of clipping when calibration is done on mostly clean sinus data (docs/04 §2.1). Losses after quantization concentrate in minority classes [S69 M]. Sources: MITDB [S01 H], LTAFDB/AFDB/CUDB/VFDB [S02 M], CinC2017 [S06 H], Icentia11k [S09 H] (its labels are only partly human-reviewed, which is acceptable for stratifying calibration but not for claims), and target-device data if any exists.

4. **Noise coverage.**
   - Leave **50% of each non-noise class native**. Ambulatory recordings already carry real noise.
   - Augment the other 50% with NSTDB noise, split evenly across `em`, `ma` and `bw`, at SNR 24, 18, 12 and 6 dB, spread evenly.
   - Put 0 and −6 dB only in the noise stratum.
   - Calibrate on what **actually reaches the model** (after the SQI gate), and record the pass rate per stratum. If the gate is the NN's own noise class, calibrate on the full pre-gate stream instead.

   EC57 sets the SNR grid and identifies `em` as the hardest noise type [S03 M, S113 H].

5. **Amplitude and device coverage.**
   - Apply gain ×0.5, ×1 and ×2 across each stratum.
   - Add about 3% polarity-inverted windows, but only if the electrode-reversal risk is in the intended use. Ask the clinician to confirm.
   - Cover every source device and lead: patch (Icentia), Holter (LTAFDB/MITDB), Lead I (CinC2017/AliveCor).
   - If target-device data exists, it should make up at least 20% of the set.
   - Resample everything to 128 Hz with the single polyphase filter used in training.

   If the model has no per-window normalization and no high-pass at the input, flag a 16×8 input layer for evaluation (docs/04 §1) [S65 M].

6. **Range estimation.**
   - Run PTQ twice: (a) the converter's min/max over the curated set, and (b) percentile 99.99 or MSE ranges [S66 M, S67 M].
   - Pick between them by the per-class delta **on validation**. Never pick on test.
   - Min/max protects VT and V sensitivity but costs resolution for small features.
   - TFLite's stock converter does min/max only. Percentile or MSE needs custom range injection or another toolchain, so check toolchain support (V).
   - Before escalating to QAT, try cross-layer equalization, bias correction and per-layer debugger promotion to 16×8 [S67 M].

7. **Provenance rules.** These go in the calibration-set manifest, which is a design input under change control.
   - (a) Patient IDs must be a subset of the **training** partition of the committed split manifest, identified by its hash. CI checks that the set's patients do not overlap validation, test or external patients, and fails the build if they do.
   - (b) No windows from any held-out external database (for example INCART, SVDB or AFDB if those are reserved).
   - (c) NSTDB noise records are split in time. The first half is for training and calibration augmentation; the second half is for test stress curves. NSTDB's clean source records (MITDB 118 and 119) must sit in the training partition.
   - (d) Each row records: dataset, record, patient ID, start/end sample, label and its source (adjudicated or semi-automatic), noise record, noise offset, SNR, gain, polarity, RNG seed, and the commit of the DSP reference.
   - (e) The set is frozen with a SHA-256 of the tensor file and a semantic version. Any change is a PCCP modification [S90 H].
   - (f) The manifest holds IDs and offsets, not waveforms. Calibration tensors are PHI or biometric data and live in access-controlled storage under the DUA. MIMIC data is never re-hosted [S105 H].
   - (g) Calibration and recipe choices are tuned on validation only. Test is run once.

8. **QAT triggers.** Every gate compares INT8 (TFLite reference kernels) with FP32 on the inter-patient test set and the external database, using a paired patient-level bootstrap with at least 1,000 replicates [S113 H, S83 H]. Any single trigger sends the model to QAT.
   - **G1 (sensitivity):** any class drops more than 1 pp (point estimate) (docs/04 §5).
   - **G2 (AUC):** any one-vs-rest AUC drops more than 0.005 (docs/04 §5).
   - **G3 (PPV):** AF or VT PPV (+P) drops more than 1 pp (V).
   - **G4 (false alarms):** false alarms per patient-day at the locked operating point rise by more than 5% relative or more than 0.1 per day (V).
   - **G5 (episodes):** AF episode or duration sensitivity/PPV drops more than 1 pp. **Any VT episode that FP32 detects and INT8 misses goes to mandatory review** (V).
   - **G6 (calibration):** ECE rises by more than 0.01 (V).
   - **G7 (noise):** sensitivity drops more than 1 pp at any NSTDB SNR of 6 dB or above (V).
   - **G8 (subgroups):** G1 holds within every subgroup (sex, age band, device or dataset) that has at least 20 patients (V).
   - **G9 (VT uncertainty):** the lower bound of the 95% CI on the paired VT sensitivity change is below −3 pp. With few VT patients, the 1 pp point estimate alone is too noisy to rely on (V).
   - **G10 (prediction flips):** more than 1% of windows change their argmax class (an early-warning signal; V).

   If QAT still fails G1–G5, stop and send the problem to the architect. Do not loosen the gates.

**Quantities & assumptions:**
- **Assumed input:** 30 s × 128 Hz = 3,840 samples, which follows the doc's AF recipe (docs/03 §; docs/04 §6). The model is assumed to be a DS-CNN of 20–80k params, 1–5 M MACs, 25–90 kB INT8 flash (docs/04 §6, [M]).
- **Assumed label space:** {Sinus, AF/AFL, VT(±VF), Other, Noise}. A VT window contains at least 3 consecutive V beats above 100 bpm (docs/03).
- **Set volume:** 1,024 windows = 8.5 h of ECG. As float32 the tensor is about 15.7 MB (1,024 × 3,840 × 4 B); as int8 it is about 3.9 MB.
- **VT patient pool:** CUDB has about 35 records and VFDB about 22 (my recollection, M/V; check the PhysioNet pages). After the split, perhaps 25–40 VT patients are in training, so 154 windows need 4–6 windows per patient.
- **Evidence for the PTQ-vs-QAT choice:** published INT8 PTQ loss is −0.7 pp overall accuracy for a 21.9 kB model [S56 H]. That is an *overall* figure and is not evidence that minority classes are safe.

**Cross-domain impacts / conflicts:**
- **SIG:** calibration needs a frozen, bit-exact Python copy of the causal fixed-point filter chain and the SQI gate. Any DSP change invalidates the calibration set.
- **TML-1 (architect):** pinning the input scale constrains the normalization design. If AF is lost through activation resolution, 16×8 on the first layers may be needed, which costs about 2× the SRAM for those activations.
- **EMB:** any 16×8 layers need `_s16` CMSIS-NN kernel coverage at the pinned version, plus a bit-exact parity test.
- **VAL:** paired-bootstrap gate definitions and VT sample-size adequacy (G9) need the biostatistician to confirm them.
- **REG:** the calibration-set hash, recipe and G1–G10 become the PCCP acceptance criteria for "requantization" modifications.
- **SEC:** the calibration tensors are a PHI store.
- **HWP:** none from INT8. Using 16×8 or QAT can change MACs and arena size, so the energy envelope must be re-measured.

**Risks:**
- **High (clinical):** too few VT patients, so VT ranges and VT gates are statistically weak and an INT8 VT miss could pass unnoticed. Mitigated by G5 mandatory review and G9.
- **High (validity):** tuning the calibration set or range method against the test set is test-set leakage. Mitigated by the validation-only tuning rule, 7(g).
- **Medium:** a min/max range set by noise at −6 dB or by VF wastes resolution and degrades AF and sinus +P.
- **Medium:** NSTDB noise reused across calibration and test inflates robustness claims. Mitigated by the time split, 7(c).
- **Medium (regulatory):** an unversioned calibration set breaks the PCCP traceability.
- **Low/Medium:** semi-automatic Icentia labels mis-stratify windows. This affects coverage only, not reported claims.

**New sources:** none.

**Handoffs & open questions:**
- **`tml-biosignal-data-engineer`:** build the manifest from the committed split, and report VT and AF patient counts in the training partition (this decides whether the VT quota is feasible).
- **`cln-cardiac-electrophysiologist`:** confirm the VT, VF and flutter window label definitions and whether polarity inversion belongs in the intended use.
- **`sig-ecg-dsp-engineer`:** supply the bit-exact DSP and SQI reference and the ADC→input scale chain.
- **`val-biostatistician`:** ratify the paired-bootstrap gates G3–G10 and the VT power.
- **`tml-biosignal-ml-architect`:** confirm the label space and the normalization choice.
- **`emb-ml-runtime-engineer`:** run bit-exact on-target parity after conversion.
- **`reg-pccp-specialist`:** encode the manifest hash and gates as PCCP acceptance criteria.
- **`sec-privacy-governance-officer`:** review the storage and DUA terms for the calibration tensors.
- **`red-adversarial-ml-tester`:** attack saturation with out-of-range amplitudes and noise bursts.

Still open:
- Whether the pinned TFLM/converter version supports percentile or MSE range injection.
- Whether target-device data exists.

**Confidence:** Medium. The spec, the class- and noise-complete principle, and G1/G2 come straight from docs/04 and [S64–S67]. The specific sizes, quotas and gates G3–G10 are my engineering proposals (V). They depend on VT patient counts and on the stability test, neither of which has been run yet.
