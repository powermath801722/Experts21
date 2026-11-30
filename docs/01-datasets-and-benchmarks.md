# 01 — Datasets & Benchmarks for ECG/PPG Edge Inference

> Scope: public corpora used to train/evaluate arrhythmia, atrial fibrillation (AF) and hemodynamic-deterioration models, the evaluation protocols attached to them, and the reported "state of the art" numbers **with the caveats that make most of them non-comparable**.
>
> Confidence tags: **[H]** high (primary source / dataset card), **[M]** medium (well-known secondary figure, verify before quoting externally), **[V]** verify — plausible but should be re-checked against the paper before use in a submission.

---

## 1. ECG — beat-level arrhythmia

### 1.1 MIT-BIH Arrhythmia Database (MITDB) [H]
- 48 half-hour, 2-channel ambulatory recordings from 47 subjects (Boston Beth Israel, 1975–79); 360 Hz, 11-bit over 10 mV. Channel A is usually modified limb lead II (MLII); channel B is V1 (occasionally V2/V4/V5).
- ~110,000 beat annotations by two cardiologists; rhythm annotations (e.g., `(AFIB`, `(VT`).
- 4 paced records (102, 104, 107, 217) are **excluded** under AAMI EC57 practice.
- PhysioNet: <https://physionet.org/content/mitdb/>

**AAMI EC57 heartbeat superclasses** (the de-facto label mapping):

| AAMI class | Meaning | MIT-BIH symbols |
|---|---|---|
| N | Non-ectopic (normal, LBBB, RBBB, atrial/nodal escape) | N, L, R, e, j |
| S (SVEB) | Supraventricular ectopic | A, a, J, S |
| V (VEB) | Ventricular ectopic | V, E |
| F | Fusion of ventricular + normal | F |
| Q | Unknown/paced | /, f, Q |

**Inter-patient split (de Chazal et al., 2004)** [H] — the only split that should be used for generalisation claims:
- **DS1 (train):** 101, 106, 108, 109, 112, 114, 115, 116, 118, 119, 122, 124, 201, 203, 205, 207, 208, 209, 215, 220, 223, 230
- **DS2 (test):** 100, 103, 105, 111, 113, 117, 121, 123, 200, 202, 210, 212, 213, 214, 219, 221, 222, 228, 231, 232, 233, 234

Reference numbers to calibrate expectations (inter-patient, DS2):
- de Chazal 2004 (LDA on morphology + RR features): N Se ≈ 87%, **S Se ≈ 76% / +P ≈ 38%**, V Se ≈ 78% / +P ≈ 82% [M].
- Tiny matched-filter CNN (Farag, *Sensors* 2023, 1,267 params): accuracy 98.2%, SVEB Se 85.3%, VEB Se 96.3% [H, from abstract].
- Typical "99%+ accuracy" claims almost always come from **intra-patient / random beat splits** — see `07-clinical-validation-pitfalls.md`.

Takeaway for agents: **report per-class Se and +P for S and V on DS2**; overall accuracy is dominated by N (~90% of beats) and is nearly meaningless.

### 1.2 Companion PhysioNet ECG databases [H]
| DB | Content | Use |
|---|---|---|
| MIT-BIH Supraventricular Arrhythmia DB (SVDB) | 78 × 30 min, 128 Hz | Extra S beats; cross-DB test |
| St Petersburg INCART | 75 × 30 min, 12-lead, 257 Hz | Cross-DB generalisation |
| MIT-BIH Noise Stress Test (NSTDB) | Clean records + calibrated `bw` (baseline wander), `ma` (muscle), `em` (electrode motion) noise at chosen SNR | Robustness curves vs. SNR (EC57 noise testing) |
| European ST-T DB | 90 × 2 h | ST/ischaemia, also beat test |
| AHA DB (not free; ECRI) | 80+ records | Required by EC57 for formal claims |
| CU Ventricular Tachyarrhythmia DB, MIT-BIH Malignant Ventricular Ectopy DB | VT/VF episodes | Shockable rhythm detection |

### 1.3 Icentia11k [H]
- 11,000 patients, single-lead CardioSTAT patch, 250 Hz, up to 2 weeks each; ~2.7 B beats with semi-automated + technician-reviewed beat/rhythm labels (Tan et al., 2019, arXiv:1910.09570).
- Ideal for **self-supervised pre-training** of patch-style single-lead models before distillation to an MCU student. Labels are partly algorithm-derived → noisy.

## 2. ECG — rhythm / AF / multi-label

### 2.1 AF-specific
| DB | Facts | Notes |
|---|---|---|
| MIT-BIH AF DB (AFDB) [H] | 25 long-term (≈10 h) 2-channel records, 250 Hz (23 with signal) | Classic AF episode detection; only 25 subjects → tiny for generalisation |
| Long-Term AF DB (LTAFDB) [H] | 84 × 24–25 h, 128 Hz | Paroxysmal/persistent AF; better for AF-burden estimation |
| PhysioNet/CinC Challenge 2017 [H] | 8,528 single-lead AliveCor recordings (9–60 s, 300 Hz); labels Normal / AF / Other / Noisy | Hidden test ≈3,658. Winning F1 (mean of N, AF, O) ≈ 0.83. "Other" and "Noisy" labels are notoriously inconsistent. Closest public analogue to **smartwatch Lead-I** spot checks. |

### 2.2 12-lead and reduced-lead corpora
- **PTB-XL** (Wagner et al., *Sci Data* 2020) [H]: 21,799 10-s 12-lead ECGs from 18,869 patients, 500 Hz (+100 Hz copy); 71 SCP-ECG statements; 5 diagnostic superclasses (NORM, MI, STTC, CD, HYP) plus form and rhythm labels. **Ships with 10 patient-stratified folds; fold 9 = validation, fold 10 = test** (higher-quality, human-validated labels). Use `strat_fold` — never random-split records.
  - Benchmark (Strodthoff et al., *IEEE JBHI* 2021): best models (xresnet1d101, inception1d) macro-AUC ≈ 0.925 on "all statements", ≈ 0.93 superdiagnostic, ≈ 0.95+ on rhythm [M].
- **PTB-XL+** (2023): adds feature sets (from commercial algorithms) and median beats — useful for interpretable feature-based students.
- **PhysioNet/CinC 2020 & 2021** [H]: ~88k (2021) 12-lead ECGs pooled from CPSC-2018, Georgia, PTB/PTB-XL, INCART, Chapman-Shaoxing, Ningbo; 2021 explicitly evaluated **12-, 6-, 4-, 3- and 2-lead** subsets → directly relevant to reduced-lead wearables. Beware **cross-source duplicates** (PTB-XL is included) and label-mapping inconsistencies across sites.
- **Chapman-Shaoxing / Ningbo** [H]: ~10,646 and ~34,905 patients respectively, 500 Hz 10-s 12-lead with rhythm labels.
- **CODE / CODE-15%** (Ribeiro et al., *Nat Commun* 2020): 2.3 M exams (15% subset ≈ 345k public) — pre-training scale.
- **MIMIC-IV-ECG** (2023): ~800k diagnostic 12-lead ECGs linked to MIMIC-IV EHR → enables outcome labels (e.g., deterioration) rather than only rhythm labels.

### 2.3 Landmark deep-learning results (context, not MCU-sized)
- Hannun et al., *Nat Med* 2019: 34-layer 1-D ResNet on 91,232 single-lead Zio patch ECGs (53,549 patients), 12 rhythm classes; class-average AUC 0.97, F1 0.837 vs. cardiologists 0.780 [H].
- Attia et al., *Lancet* 2019: AI-ECG detects history of AF from sinus-rhythm 12-lead, AUC ≈ 0.87 [H].
- These are **teacher** candidates for knowledge distillation (see `04-model-compression-quantization.md`).

## 3. PPG — AF, HR, and hemodynamics

### 3.1 Wrist / ambulatory PPG
| Dataset | Facts | Use |
|---|---|---|
| IEEE Signal Processing Cup 2015 [H] | 12 train (+10 test) subjects, wrist PPG (2 ch) + 3-axis accel + chest ECG, 125 Hz, treadmill running | HR under intense motion (TROIKA, JOSS benchmarks) |
| PPG-DaLiA (Reiss et al., *Sensors* 2019) [H] | 15 subjects, ~2.5 h daily-life activities, Empatica E4 wrist BVP (64 Hz) + ACC, chest ECG reference | Realistic motion; leave-one-subject-out HR benchmark (deep models MAE ≈ 4–8 bpm depending on method) [M] |
| WESAD [H] | 15 subjects, wrist + chest, stress protocol | Secondary HR/PPG domain |
| DeepBeat (Torres-Soto & Ashley, *npj Digit Med* 2020) [M] | Wrist PPG with AF labels + signal-quality labels | AF from PPG with joint quality head |
| MIMIC PERform (Charlton et al.) [H] | Curated MIMIC-III PPG/ECG segments incl. AF vs non-AF, ethnicity subsets | Ready-made AF-from-PPG and beat-detection testbeds |

### 3.2 ICU / perioperative waveforms (deterioration, BP, hypotension)
- **MIMIC-III Waveform Database Matched Subset** [H]: ~22k waveform records for ~10k patients linked to MIMIC-III clinical data; ECG, PPG ("PLETH"), ABP at 125 Hz.
- **MIMIC-IV Waveform Database** (v0.1, 2022+) [H]: early release, WFDB format, linked to MIMIC-IV.
- **VitalDB** (Lee et al., *Sci Data* 2022) [H]: 6,388 non-cardiac surgical patients, high-resolution ECG (500 Hz), PPG, arterial pressure, anaesthesia drugs → intra-op hypotension prediction benchmark.
- **PulseDB** (Wang et al., *Front Digit Health* 2023) [M]: 5,361 subjects, ~5.2 M 10-s ECG+PPG+ABP segments harmonised from MIMIC-III matched + VitalDB, with subject-disjoint "calibration-free" test splits — use these, not random-segment splits, for cuffless-BP claims.
- **BIDMC PPG & Respiration** [H]: 53 × 8 min ICU recordings with breath annotations — respiratory-rate-from-PPG benchmark.
- **PhysioNet/CinC 2015 "Reducing False Arrhythmia Alarms in the ICU"** [H]: 750 training (+500 hidden) alarms of 5 types (asystole, extreme brady, extreme tachy, VT, VF/flutter) with ECG, PPG, ABP — the canonical benchmark for **multi-modal false-alarm suppression**.

### 3.3 Large consumer AF studies (real-world PPV anchors) [H]
| Study | N | Result |
|---|---|---|
| Apple Heart Study (Perez et al., *NEJM* 2019) | 419,297 | 0.52% notified; PPV of a notification vs. concurrent ECG patch ≈ 0.84 (tachogram PPV 0.71) |
| Huawei Heart Study (Guo et al., *JACC* 2019) | 187,912 | PPV ≈ 91.6% for suspected AF |
| Fitbit Heart Study (Lubitz et al., *Circulation* 2022) | 455,699 | PPG irregular-rhythm detection PPV ≈ 98% vs. patch (for concurrent episodes) |

These show the operational regime: **low prevalence, PPV-dominated, opportunistic sampling at rest**, which is what an on-device PPG AF model must be tuned for.

## 4. Hemodynamic deterioration — what "labels" exist
There is no single public "deterioration" benchmark; agents should construct tasks from MIMIC/VitalDB/eICU:
- **Hypotension prediction**: MAP < 65 mmHg for ≥1 min, predicted 5–15 min ahead from ABP (Hatib et al., *Anesthesiology* 2018 — basis of Edwards' Hypotension Prediction Index, FDA De Novo 2018) [M]. Non-invasive analogue: PPG morphology + HR/HRV + PAT trends.
- **Early warning scores** (NEWS2, MEWS) computed from vitals; wearable-derivable components: HR, RR (from PPG/ECG modulation), SpO₂, (temperature). Wearable continuous monitoring trials on general wards show feasibility but mixed outcome evidence [M].
- **Shock index** (HR/SBP), perfusion index (PI = AC/DC of IR PPG), PPG amplitude variability (pleth variability index), respiratory modulation.
- **Label leakage trap**: windows from the same ICU stay adjacent in time; split by **patient (subject_id)**, not by stay or segment.

## 5. Benchmark protocol checklist (for every agent)
1. Split by **patient**, documented as record ID lists committed to the repo.
2. Hold out at least one **entire external database** (e.g., train MITDB-DS1 + Icentia, test INCART/SVDB; or train PTB-XL, test Chapman/Georgia).
3. Use EC57 beat-matching (±150 ms window) for detector evaluation; episode/duration Se/+P for AF.
4. Report per-class Se, +P, F1, plus **false alarms per patient-day** at the operating point.
5. Report results **after quantization, on target** (or bit-exact simulator), not only FP32.
6. Report noise robustness on NSTDB at SNR 24, 18, 12, 6, 0, −6 dB.

## Sources
- Moody & Mark, "The impact of the MIT-BIH Arrhythmia Database," *IEEE EMB Mag* 2001; PhysioNet MITDB.
- de Chazal, O'Dwyer, Reilly, "Automatic classification of heartbeats using ECG morphology and heartbeat interval features," *IEEE TBME* 51(7), 2004.
- ANSI/AAMI EC57:2012 (R2020), *Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms*.
- Farag, "A Tiny Matched Filter-Based CNN for Inter-Patient ECG Classification and Arrhythmia Detection at the Edge," *Sensors* 23(3):1365, 2023. <https://www.mdpi.com/1424-8220/23/3/1365>
- Wagner et al., "PTB-XL, a large publicly available electrocardiography dataset," *Sci Data* 7:154, 2020.
- Strodthoff et al., "Deep learning for ECG analysis: benchmarks and insights from PTB-XL," *IEEE JBHI* 25(5), 2021.
- Clifford et al., "AF classification from a short single lead ECG recording: the PhysioNet/CinC Challenge 2017," *CinC* 2017.
- Reyna et al., "Will two do? Varying dimensions in electrocardiography: the PhysioNet/CinC Challenge 2021," *CinC* 2021.
- Hannun et al., *Nat Med* 25:65–69, 2019. Attia et al., *Lancet* 394:861–867, 2019. Ribeiro et al., *Nat Commun* 11:1760, 2020.
- Tan et al., "Icentia11K," arXiv:1910.09570.
- Reiss et al., "Deep PPG," *Sensors* 19(14):3079, 2019. Zhang, Pi, Liu, "TROIKA," *IEEE TBME* 62(2), 2015.
- Johnson et al., MIMIC-III (*Sci Data* 2016); Moody et al., MIMIC-III Waveform Matched Subset (PhysioNet). Lee et al., "VitalDB," *Sci Data* 9:279, 2022.
- Clifford et al., "The PhysioNet/CinC Challenge 2015: Reducing false arrhythmia alarms in the ICU," *CinC* 2015.
- Perez et al., *NEJM* 381:1909–1917, 2019; Guo et al., *JACC* 74(19):2365–2375, 2019; Lubitz et al., *Circulation* 146:1415–1424, 2022.
- Hatib et al., "Machine-learning algorithm to predict hypotension based on high-fidelity arterial pressure waveform analysis," *Anesthesiology* 129:663–674, 2018.
