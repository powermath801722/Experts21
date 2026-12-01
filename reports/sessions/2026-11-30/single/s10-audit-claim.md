# s10-audit-claim

- **Asked:** `red-evidence-leakage-auditor` (RED-3 Clinical-Evidence & Leakage Auditor)
- **Mode:** single · `claude -p --agent red-evidence-leakage-auditor`
- **Status:** ok · 55s · turns 6 · cost $0.3402784
- **Specialists consulted:** —

## Prompt

> A vendor claims '99.3% arrhythmia classification accuracy on MIT-BIH with 5-fold cross-validation, INT8 on an M4'. Audit this claim against our non-negotiables and say what evidence would be needed to trust it.

## Answer

## RED-3 Clinical-Evidence & Leakage Auditor: report

**Answer:** The claim does not pass the audit. As stated, "99.3% accuracy, MIT-BIH, 5-fold CV, INT8 on an M4" fails or is unverifiable on 5 of our 8 non-negotiables (#1, #2, #3, #4, #5) and says nothing about the other three (#6, #7, #8). The main problem is "5-fold CV on MIT-BIH". Unless the vendor shows otherwise, that almost always means beats or windows were randomly split across folds, so near-duplicate beats from the same patient sit in both train and test. That design is known to produce 98–99.9% accuracy, and the same methods fall sharply under the de Chazal inter-patient DS1→DS2 protocol [S41][S80][S81][S82] (H/M). Overall accuracy also hides class failure, because N is about 90% of beats. A model that misses most SVEB beats can still score about 96–97% (see the arithmetic below). Until the evidence below is supplied, treat the number as marketing, not evidence.

**Recommendations:**

| # | Non-negotiable | Verdict | Finding | Correction / evidence required |
|---|---|---|---|---|
| 1 | No intra-patient splits; split IDs committed | **FAIL (presumed)** | "5-fold CV" on 48 records from 47 subjects. No fold ID lists. Random beat/window CV is the standard way MITDB numbers get inflated [S41][S82] (H/M). Even record-wise CV leaks, because records 201 and 202 come from the same subject (M, from PhysioNet MITDB record notes [S01]). | Provide fold manifests as record-ID lists. Re-run on **DS1 train → DS2 test** [S41] (H), with patient-disjoint validation patients carved out of DS1. Also test on at least one whole external DB, e.g. INCART or SVDB [S02] (M). Declare windowing done *after* the patient split. |
| 2 | Quantized on-target metrics are the metrics | **UNVERIFIED** | "INT8 on an M4" could mean an FP32 score plus a statement that the model also runs on an M4. It's unclear whether the 99.3% was measured on the device, in a host TFLite interpreter, or in FP32. The PTQ calibration set may overlap the test folds. | Report FP32, host-INT8 and **on-target INT8** results side by side on DS2. Give the TFLM/CMSIS-NN commit hashes [S72][S74] (M/H), and show the calibration set came from DS1 only. |
| 3 | Per-class / per-subgroup with patient-level bootstrap CIs | **FAIL** | They report one accuracy figure, with no per-class Se/+P, no CI and no subgroups. | Give EC57 gross and average **Se/+P for S and V** (and N, F) [S113] (H), with 95% CIs from bootstrapping over patients, not beats. Add a confusion matrix. Report by sex and age band, while noting that MITDB (47 subjects, 1975–79) can't support subgroup claims. |
| 4 | False alarms/patient-day + coverage | **FAIL** | Neither is reported. MITDB practice excludes the paced records (102, 104, 107, 217) and often Q beats and noisy segments, so the analysable fraction is undisclosed. | Report false alarms per patient-day at the locked operating point, the excluded records and beats, and the SQI-gated coverage %. Add NSTDB robustness at 24/18/12/6/0/−6 dB [S03] (M). Alarm burden matters here: 88.8% of ICU arrhythmia alarms were false in [S33] (H). |
| 5 | Bit-exact DSP/NN parity | **UNVERIFIED** | No parity evidence between the Python reference and the M4 firmware, including the filters and R-peak detector. | Provide a CI parity log covering DSP and NN outputs on DS2 inputs, plus the beat-detection method. Were annotated R-peaks used as an oracle? If so, accuracy is overstated, because the device has to detect beats itself. |
| 6–8 | SOUP/SBOM, PCCP, PHI | **NOT ADDRESSED** | A benchmark claim doesn't cover these, but they're needed before integration. | Provide an SBOM with pinned TFLM/CMSIS-NN/RTOS versions, and describe how the vendor will deliver model updates under our PCCP [S93] (M). |

1. Refuse acceptance until the vendor provides DS1→DS2 manifests and per-class on-target results with patient-bootstrap CIs [S41][S113] (H).
2. Require that test-set tuning be ruled out. Ask for a declaration of which data chose the epoch, threshold and hyperparameters, and which data were used for normalization, SMOTE and PTQ calibration (doc 07 §1.2) [S82] (M).
3. Benchmark against realistic inter-patient anchors, not 99%. De Chazal reported S Se ≈ 76% / +P ≈ 38% [S41] (M figures). A 1,267-parameter CNN reached 98.2% accuracy with SVEB Se 85.3% and VEB Se 96.3% on DS2 [S55] (H). High *accuracy* is therefore achievable even inter-patient, which is exactly why accuracy alone can't tell us anything.
4. Ask for reporting against TRIPOD+AI / STARD [S83] (H), [S86] (M).
5. Don't put "MIT-BIH accuracy" in any claim or label. MLII Holter data from the 1970s isn't our target lead or device, so a target-device retrospective study and then a prospective shadow study are needed (doc 07 §5).

**Quantities & assumptions:**
- MITDB has 48 records from 47 subjects at 360 Hz with about 110k annotated beats, and 4 paced records are excluded [S01] (H). The 201/202 same-subject fact is M; re-check it against the PhysioNet record notes.
- Beat class mix for the 44 non-paced records is approximately N ≈ 89%, S ≈ 2.7%, V ≈ 7%, F ≈ 0.8% (M, common secondary figures, consistent with doc 01's "N ~90%"). Derived from that mix:
  - Predicting N for everything scores about 89%.
  - A model that gets N, V and F right but misses every S beat scores about 97%.
  - At 99.3% accuracy, the 0.7% error is about 700 of roughly 100k beats. That is enough to hide about 25% of all S beats being missed.
- PPV depends on prevalence: at 95% Se / 98% Sp and 2% prevalence, PPV ≈ 49% (doc 07 §2.4). Any deployed false-alarm rate has to be re-estimated at the intended-use prevalence.
- I'm assuming "5-fold CV" means random beat-level folds, because the vendor gave no split description. If they show patient-wise folds, finding #1 drops to "leakage via 201/202 plus no held-out test and no external DB", which is still not acceptable for a claim.

**Cross-domain impacts / conflicts:**
- VAL: the re-evaluation needs the vendor model or weights and our harness, roughly a DS2 + INCART + NSTDB run per model version.
- TML/EMB: on-target evaluation needs vendor firmware access or a bit-exact simulator. If the vendor refuses, the model can't be integrated.
- PRD: expect inter-patient S-class performance well below 99%. Product claims should be about S/V Se and +P plus false alarms per day, not accuracy.
- REG: vendor data feeds design-input and SOUP/OTS documentation.

**Risks:**
- **High (clinical):** missed SVEB/AF precursors, or a flood of false alarms, if the inflated number drives the operating point.
- **High (regulatory):** a misleading performance claim in labeling or submissions.
- **Medium (technical):** INT8 degradation on minority classes is hidden by an FP32 or host-only score.
- **Medium:** lead/device domain shift from MLII to patch or watch.

**New sources:** none.

**Handoffs & open questions:**
- **`val-clinical-validation-scientist`:** specify and run the DS1→DS2 + external-DB re-evaluation protocol. **`val-biostatistician`:** patient-bootstrap CIs.
- **`tml-biosignal-data-engineer`:** build and verify our own manifests, including the 201/202 handling.
- **`emb-ml-runtime-engineer`:** on-target INT8 and parity check.
- **`prd-clinical-product-strategist`:** keep vendor accuracy out of claims.
- **`reg-quality-risk-engineer`:** log this as a supplier-evidence nonconformity in risk files.
- Open: the vendor's beat detector (oracle versus on-device), which class mapping they used (AAMI 5-class or otherwise), and whether "arrhythmia" means beat-level or rhythm-level classification.

**Confidence:** High that the claim as stated fails our non-negotiables, because the fault is structural: no manifests, no CIs, accuracy only, no on-target evidence. Medium on the presumption of random-beat leakage, since that is inferred from the wording and not confirmed by the vendor.
