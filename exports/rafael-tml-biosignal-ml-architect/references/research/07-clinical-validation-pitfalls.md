# 07 — Clinical Validation Pitfalls

> Why published ECG/PPG TinyML numbers rarely survive deployment, and the validation design that does.

---

## 1. Data leakage

### 1.1 Intra-patient vs. inter-patient splits [H]
- In MIT-BIH, ~half-hour from one person yields ~2,000+ beats with highly patient-specific morphology. Random beat-level splits put near-duplicate beats of the same patient in train and test → reported accuracies of 98–99.9%.
- Under the de Chazal **DS1→DS2 inter-patient** protocol, SVEB sensitivity/PPV collapse (de Chazal 2004: S +P ≈ 38%), and many deep models report S Se in the 30–85% range [M]. Llamedo & Martínez (*IEEE TBME* 2011) and Mondéjar-Guerra et al. (*BSPC* 2019) document this gap.
- Luz et al., "ECG-based heartbeat classification for arrhythmia detection: A survey," *Comput Methods Programs Biomed* 2016 — reviews the inflated-result problem.

### 1.2 Other leakage modes
| Leak | Example | Guard |
|---|---|---|
| Segment overlap | Sliding windows with 50% overlap split randomly | Split by patient before windowing |
| Record ↔ patient | PTB-XL has multiple ECGs per patient | Use `strat_fold` (patient-level) |
| Cross-database duplicates | PTB-XL inside CinC 2020/2021; MIMIC-III waveforms in PulseDB/UCI BP | De-duplicate by source IDs / hashing |
| Temporal adjacency | ICU windows from same stay | Split by `subject_id`, consider time-based external test |
| Pre-processing fit on full data | Normalization stats, PCA, SMOTE before split | Fit on train only; SMOTE inside folds |
| Hyper-parameter / threshold tuning on test | Picking epoch with best DS2 score | Separate validation patients; lock test |
| Label derivation from the target signal | Deterioration label from ABP while model sees PPG-derived BP | Define label/feature provenance explicitly |
| Device/site confounding | AF patients all from one hospital/device | Stratify; site-held-out evaluation |
| Calibration (quantization) set ⊂ test set | PTQ representative data drawn from test | Calibration set from train only |

## 2. Domain shift

### 2.1 Lead and device shift (ECG)
- MITDB MLII ≠ smartwatch Lead I ≠ chest-patch modified lead (bipolar, short inter-electrode distance → smaller amplitudes, different P-wave visibility).
- Different AFE bandwidths, ADC resolution, sampling rates, built-in filters, electrode types (wet Ag/AgCl vs dry/textile → more motion artifact, higher impedance).
- Mitigations: train on mixed-source data; augment (amplitude scaling, baseline wander, EMG/EM noise from NSTDB, lead-axis rotation via Dower/Frank transforms for 12-lead→patch synthesis, time-warp within physiologic limits); test on **target-device data** collected under the intended use.

### 2.2 Skin tone, perfusion and PPG [H]
- Melanin strongly absorbs green light → lower AC amplitude/SNR in darker skin, all else equal; also affects red/IR SpO₂ calibration.
- **Pulse oximetry bias**: Sjoding et al., *NEJM* 2020 — occult hypoxaemia (SaO₂ < 88% with SpO₂ 92–96%) in 11.7% of Black vs 3.6% of White patients. FDA panels (2022, 2024) and the **January 2025 FDA draft guidance** "Pulse Oximeters for Medical Purposes" propose clinical testing stratified by **objective skin-pigmentation measurement** (e.g., individual typology angle via spectrophotometry, plus Monk Skin Tone scale) rather than Fitzpatrick alone, with labelling claims of non-disparate performance.
- Wearable HR: Bent et al., *npj Digit Med* 2020 — across 6 wearables, **no statistically significant HR-error difference by Fitzpatrick skin tone**, but significant error increases during activity; i.e., motion is a larger effect than skin tone for HR, while SpO₂ bias by pigmentation is established. Don't over-generalise either way: test each claim.
- Other PPG confounders: tattoos, low perfusion (cold, vasoconstriction, shock — exactly when deterioration monitoring matters), obesity/wrist circumference, age-related arterial stiffness, arrhythmia itself (AF breaks PPG beat detection — Charlton 2022), sensor contact pressure.

### 2.3 Motion & activity
- Error distributions shift heavily with activity; validate across rest / walking / ADLs / sleep and report per-context metrics plus SQI coverage.
- Consumer AF detection (Apple/Fitbit) restricts to stillness windows; claims must reflect that.

### 2.4 Population & clinical shift
- Pacemakers (paced beats excluded from MITDB evaluation, but present in real patients), bundle-branch block, frequent ectopy, paediatrics, pregnancy, post-op patients.
- Prevalence differences: screening (AF prevalence ~1–5% in older adults) vs. post-stroke monitoring vs. ICU. **PPV depends on prevalence**; a 95% Se / 98% Sp classifier at 2% prevalence has PPV ≈ 49%.

## 3. False-alarm fatigue [H]
- Drew et al., *PLoS One* 2014 (UCSF): 2,558,760 alarms over 31 days in 461 ICU patients; of 12,671 annotated arrhythmia alarms, **88.8% were false positives**.
- Sendelbach & Funk, *AACN Adv Crit Care* 2013: 72–99% of clinical alarms are false.
- The Joint Commission Sentinel Event Alert #50 (2013) and **National Patient Safety Goal NPSG.06.01.01** require hospitals to manage alarm safety.
- PhysioNet/CinC 2015 Challenge: multimodal SQI-gated algorithms suppressed large fractions of false alarms while keeping true-alarm suppression low.
- IEC 60601-1-8 (alarm systems): priority levels, alarm signal characteristics, technical vs physiological alarms, alarm-condition delay.

Design implications for TinyML monitors:
1. Optimise and report **false alarms per patient-day** (or per hour) at fixed sensitivity, not just AUC.
2. Use SQI gating, multi-window persistence, and multimodal agreement (ECG + PPG + ACC).
3. Separate **technical alarms** (lead-off, poor signal, low battery, link lost) from physiological alarms.
4. Specify **alarm-condition delay** (latency) and measure it (e.g., VT alarm within ≤ 10 s; IEC 60601-2-27 defines tests for alarm time).
5. Human-factors validation (IEC 62366-1) with nurses/patients for alarm response.

## 4. Metrics & statistics that should be in every report
- Beat level (EC57): gross & average Se/+P for V, S; FPR; with ±150 ms matching.
- Episode level (AF, VT): episode Se/+P, **duration Se/+P**, AF burden error; minimum episode length.
- Patient level: Se/Sp for "patient has AF ≥ X min".
- Alarm level: false alarms per patient-day; time-to-detection.
- **95% CIs with patient-level bootstrap** (beats are not independent).
- Subgroup tables: sex, age bands, skin pigmentation (objective measure), BMI, activity context, device/lead, comorbidities (pacing, BBB).
- Calibration (reliability diagram, ECE) for risk outputs; decision-curve analysis for deterioration scores.
- Post-quantization, on-target results (not just FP32 offline).
- Coverage: % of analysable time.

## 5. Study design ladder
1. **Retrospective, inter-patient, external DB** (algorithm development).
2. **Retrospective on target-device data** from intended population.
3. **Prospective silent/shadow mode** (device runs, outputs hidden, compared to reference Holter/telemetry with adjudication by ≥ 2 cardiologists blinded to the algorithm).
4. **Prospective pivotal study** supporting the regulatory claim (pre-specified endpoints, sample size per subgroup).
5. **Post-market real-world performance monitoring** (drift detection, complaint trending; feeds PCCP).

Reporting guidelines: **TRIPOD+AI** (BMJ 2024), **STARD** (diagnostic accuracy; STARD-AI extension), **DECIDE-AI** (early live clinical evaluation, *Nat Med* 2022), **CONSORT-AI / SPIRIT-AI** (trials, 2020), **PROBAST(+AI)** for bias assessment.

## 6. Reference annotation quality
- Use adjudicated labels (2 annotators + tie-breaker), report inter-rater agreement (Cohen's κ).
- Semi-automatic labels (Icentia11k) and the CinC 2017 "Other/Noisy" classes contain label noise — use for pre-training, not final claims.
- For PPG AF, the reference must be **concurrent ECG** (patch/Holter), not a later ECG.

## Sources
- de Chazal et al., *IEEE TBME* 2004; Llamedo & Martínez, "Heartbeat classification using feature selection driven by database generalization criteria," *IEEE TBME* 58(3), 2011; Mondéjar-Guerra et al., *Biomed Signal Process Control* 47:41–48, 2019; Luz et al., *CMPB* 127:144–164, 2016.
- Sjoding et al., "Racial bias in pulse oximetry measurement," *NEJM* 383:2477–2478, 2020.
- FDA, "Pulse Oximeters for Medical Purposes — Non-Clinical and Clinical Performance Testing, Labeling, and Premarket Submission Recommendations," draft guidance, Jan 2025 (FR 2025-01-07, Doc. 2024-31540). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/pulse-oximeters-medical-purposes-non-clinical-and-clinical-performance-testing-labeling-and>
- Bent et al., "Investigating sources of inaccuracy in wearable optical heart rate sensors," *npj Digit Med* 3:18, 2020.
- Drew et al., "Insights into the problem of alarm fatigue with physiologic monitor devices," *PLoS One* 9(10):e110274, 2014.
- Sendelbach & Funk, "Alarm fatigue: a patient safety concern," *AACN Adv Crit Care* 24(4), 2013.
- The Joint Commission, Sentinel Event Alert #50 (2013); NPSG.06.01.01.
- Clifford et al., PhysioNet/CinC Challenge 2015.
- Collins et al., "TRIPOD+AI statement," *BMJ* 385:e078378, 2024; Vasey et al., "DECIDE-AI," *Nat Med* 28:924–933, 2022; Liu et al., "CONSORT-AI," *Nat Med* 26:1364–1374, 2020.
- ANSI/AAMI EC57:2012(R2020); IEC 60601-1-8; IEC 60601-2-27; IEC 62366-1.
