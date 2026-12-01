# TinyML for Clinical Biosignal Monitoring — Research Index

**Scope:** ultra-low-power, on-device inference for real-time monitoring with single- and multi-lead **ECG** and **PPG**: arrhythmia (beat and rhythm), **atrial fibrillation**, and **hemodynamic deterioration**. Covers data, DSP, models, compression, runtimes, hardware/power, clinical validation, regulation, and privacy/security.

**Audience:** a team of expert agents. Each file stands alone and ends with its sources. Confidence tags: **[H]** primary/dataset-card verified · **[M]** widely reported figure, re-check before quoting externally · **[V]** verify before use.

**Last reviewed:** 2026-11-30. Regulatory items checked against FDA/Federal Register pages on that date.

---

## 1. Document map

| # | File | Covers | Suggested owner agent |
|---|---|---|---|
| 01 | [`01-datasets-and-benchmarks.md`](01-datasets-and-benchmarks.md) | MIT-BIH (+AAMI EC57, de Chazal DS1/DS2), AFDB/LTAFDB, CinC 2017/2020/2021, PTB-XL, Icentia11k, MIMIC-III/IV waveforms, VitalDB, PulseDB, PPG-DaLiA, SPC-2015, CinC 2015 false alarms, consumer AF studies | Data Curator |
| 02 | [`02-signal-processing-pipelines.md`](02-signal-processing-pipelines.md) | Bandwidths, baseline/powerline removal, Pan-Tompkins and peers, beat segmentation and RR features, PPG filtering, beat detection, motion artifacts (ACC/TROIKA), ECG and PPG SQIs, firmware DSP | DSP Engineer |
| 03 | [`03-model-architectures-and-tasks.md`](03-model-architectures-and-tasks.md) | Task taxonomy, CNN/TCN/RNN/attention/GBDT fit, hardware-aware NAS, cascades, episode logic and calibration | ML Architect |
| 04 | [`04-model-compression-quantization.md`](04-model-compression-quantization.md) | TFLite int8 spec, 16×8, INT4, PTQ vs QAT, calibration-set design, structured pruning, distillation, decision recipe, size/latency tables | Compression Engineer |
| 05 | [`05-inference-runtimes-and-operators.md`](05-inference-runtimes-and-operators.md) | TFLM/LiteRT, CMSIS-NN, Ethos-U and Vela, ExecuTorch, vendor AOT, ONNX Runtime (phone tier), operator pitfalls, arena memory, bit-exact verification | Embedded ML Runtime Engineer |
| 06 | [`06-hardware-and-power.md`](06-hardware-and-power.md) | M4F/M33/M55/NPU throughput, MCU table, ECG/PPG AFEs, LED and BLE energy, worked 7-day patch budget, flash/SRAM budgeting, 60601 hardware couplings | Firmware/HW Power Engineer |
| 07 | [`07-clinical-validation-pitfalls.md`](07-clinical-validation-pitfalls.md) | Inter- vs intra-patient leakage, leakage catalogue, lead/device/skin-tone/motion shift, prevalence and PPV, alarm fatigue, metrics, study ladder, reporting guidelines | Clinical Validation Scientist |
| 08 | [`08-regulatory-fda-iec.md`](08-regulatory-fda-iec.md) | SaMD/SiMD, wellness/CDS boundary (Jan 2026), product codes and De Novo precedents, PCCP (final Dec 2024), AI lifecycle draft (Jan 2025), QMSR (Feb 2026), 524B, IEC 62304/60601/EC57/ISO 14971 map, EU MDR and AI Act | Regulatory Affairs |
| 09 | [`09-privacy-security-threat-model.md`](09-privacy-security-threat-model.md) | HIPAA vs FTC/state law, Safe Harbor vs Expert Determination for waveforms (ECG as biometric), privacy-enhancing architecture, STRIDE threat model device→phone→cloud, ML security–safety coupling | Security & Privacy Engineer |
| 10 | [`10-sources.md`](10-sources.md) | Master bibliography: 133 de-duplicated sources (S01–S133) grouped by type, with cited-in mapping, H/M/V verification status and a maintenance protocol | All agents (cite by `[S##]`) |
| — | [`expert-roster.md`](expert-roster.md) | 30 specialist agents in 10 domains, 32 reusable skills, the agent × skill matrix, cross-domain sharing, handoff pipeline, RACI and an agent template | Principal Architect (PRD-1) |
| — | [`how-to-talk-to-your-experts.md`](how-to-talk-to-your-experts.md) | Exact syntax for querying one specialist (`@agent-<name>`, `claude --agent <name>`), a skill (`/<skill>`) or the full team via the orchestrator, plus five cross-disciplinary trade-off prompts | Everyone |
| — | [`agent-brains.md`](agent-brains.md) | Model brain (opus / sonnet / haiku) and persona (first name, voice, working style) for every agent, with the reason for each choice | Meta agent (META-0) |
| — | [`agent-directory.md`](agent-directory.md) | **Links to every agent:** Ask in Claude Code (prefilled `@agent-<name>` session), definition and knowledge folder on GitHub, upload links, CLI commands and an example question per agent | Everyone |
| — | [`../exports/README.md`](../exports/README.md) | Standalone Claude skill `rafael-tml-biosignal-ml-architect.zip` (Rafael, lead TinyML architect) with download and Customize → Skills upload steps | Everyone |

---

## 2. Synthesis matrix: design decision × evidence × risk × default

| Design decision | Key evidence | Main failure mode | Default recommendation | Verification metric | Governing standard / guidance | Docs |
|---|---|---|---|---|---|---|
| Train/test split | de Chazal 2004; Llamedo 2011; Luz 2016 | Intra-patient leakage inflates accuracy to 99%+ | Patient-level splits as committed ID lists, plus one fully external DB | Per-class Se/+P on DS2 and external DB | EC57; TRIPOD+AI | 01, 07 |
| Sampling rate | AHA 2007; Charlton 2022 | Too low loses QRS/PPG timing; too high wastes energy | ECG 125–250 Hz (rhythm), 250–500 Hz (morphology); PPG 25–64 Hz (HR/AF), ≥100 Hz (morphology) | Detector Se/+P at the chosen fs; energy per hour | IEC 60601-2-27/-47 | 02, 06 |
| Filtering | AHA 2007; de Chazal 2004 | filtfilt in training vs causal IIR in firmware (morphology shift) | One causal, fixed-point filter chain, bit-matched in Python and C | Golden-vector diff = 0 | IEC 62304 unit verification | 02, 05 |
| R-peak detection | Pan-Tompkins 1985 (~99.3%) | Fails under electrode-motion noise | Pan-Tompkins/Hamilton + bSQI second detector | EC57 bxb Se/+P; NSTDB SNR sweep | EC57 | 02 |
| Motion handling (PPG) | TROIKA 2015; Bent 2020 | HR/AF errors during activity | ACC stillness gate for AF; ACC-aided spectral tracking or small CNN for HR | MAE by activity context; coverage % | ISO 80601-2-61 (SpO₂) | 02, 07 |
| SQI gating | Li/Clifford 2008/2012; Elgendi 2016; CinC 2015 | Classifying noise → false alarms | Rule-based SQI (bSQI, kSQI, template corr., PPG skewness) gates every inference | False alarms per patient-day; coverage | IEC 60601-1-8 | 02, 07 |
| AF detection method | Lake & Moorman 2011; Sarkar 2008; Apple/Fitbit/Huawei studies | Low PPV at low prevalence; PPG fails in motion | RR-irregularity rule + tiny CNN ensemble; multi-window persistence; ECG confirmation | Episode/duration Se/+P; PPV at the intended prevalence | EC57; 870.2345/870.2790 precedents | 01, 03 |
| Model family | Farag 2023 (1.3k params); Hannun 2019 (teacher) | Unsupported ops, SRAM overflow | DS-CNN/TCN, ReLU, BN folded, channels multiple of 4/8 | Arena bytes, MACs, latency on target | — | 03, 05 |
| Precision | Jacob 2018; Nagel 2021; Cuevas-Rodriguez 2025 (−0.7 pp INT8) | Minority-class (S/F/V) sensitivity loss; calibration-set clipping | INT8 PTQ with class- and noise-complete calibration set; QAT if any class drops >1 pp; 16×8 for regression heads; INT4 only for flash relief | FP32 vs INT8 per-class delta; bit-exact on target | PCCP modification protocol | 04 |
| Pruning | Hooker 2019 | Unstructured pruning gives no speed-up on CMSIS-NN; forgets tail classes | Structured channel pruning, then fine-tuning, then QAT | MAC reduction vs per-class delta | — | 04 |
| Distillation | Hinton 2015; CLOCS 2021; foundation models | Student inherits teacher bias, loses calibration | Large teacher pre-trained on Icentia/CODE/PTB-XL, class-balanced KD | ECE and per-class Se of the student | GMLP | 03, 04 |
| Runtime | TFLM (MLSys 2021); CMSIS-NN; Vela | Float islands, CPU fallback on NPU, untracked SOUP versions | TFLM + CMSIS-NN (M4/M33); Vela/vendor NPU (M55+U55); pinned versions in SBOM | Op list review; 100% NPU placement (MLIA) | IEC 62304 SOUP; FDA OTS; 524B SBOM | 05, 08 |
| MCU class | Datasheets; MLPerf Tiny | RAM is the binding limit (BLE stack, OTA slots, TF-M) | nRF52840/nRF54L/STM32U5 for single-lead; M55+NPU for multi-lead/12-lead-lite | Measured µJ/inference; battery-life model | IEC 60601-1, -1-11 | 06 |
| Radio strategy | Nordic current tables | Raw streaming dominates energy | Event-driven BLE: alarms, strips, summaries; long connection interval | Average current (PPK2); link-loss technical alarm | IEC 60601-1-8 | 06, 09 |
| Domain shift | Sjoding 2020; FDA 2025 pulse-ox draft; Bent 2020 | Disparate performance by skin tone, lead or device | Target-device data; objective pigmentation measurement; augmentation | Subgroup Se/Sp/MAE with CIs | FDA AI lifecycle draft; pulse-ox draft | 07 |
| Alarm design | Drew 2014 (88.8% false); TJC NPSG.06.01.01 | Alarm fatigue | Persistence, multimodal agreement, priorities, technical vs physiological alarms | False alarms/day; alarm delay | IEC 60601-1-8, -2-27 | 07 |
| Regulatory path | DEN180044/DEN180042; 870.1025 | Wrong claim → wrong pathway | Pick the product code from the intended use; Enhanced documentation for monitoring alarms | Predicate comparison table | FD&C 510(k)/De Novo; Software Content guidance 2023 | 08 |
| Model updates | PCCP final guidance (Dec 2024) | Each retrain needs a new submission | PCCP listing retrain, threshold and quantization changes, with on-target bit-exact and energy acceptance criteria | Pre-specified non-inferiority per class/subgroup | §515C; PCCP guidance | 08 |
| QMS | QMSR (Feb 2, 2026) | Legacy QSR-only processes | ISO 13485-aligned design controls; IEC 62304 lifecycle | Audit readiness (CP 7382.850) | 21 CFR 820 (QMSR) | 08 |
| Privacy | 45 CFR 164.514; ECG biometrics | Raw ECG re-identifies people; timestamps leak | Treat waveforms as identifiable; date shifting plus DUA; on-device minimisation | Expert-determination report | HIPAA / FTC HBNR / GDPR | 09 |
| Security | MITRE/MDIC playbook; SweynTooth; Han 2020 | OTA tampering, BLE MITM, adversarial inputs, data poisoning | Secure boot (MCUboot), LESC plus app-layer AEAD, TrustZone-M, debug lock, signed model manifest, locked test set | Pen test; threat-model coverage; SBOM | §524B; FDA cyber guidance 2025/2026; IEC 81001-5-1 | 09 |

---

## 3. Reference architecture (end-to-end)

```
 Sensor tier (µW–mW)                 Phone / hub tier                 Cloud tier
 ┌───────────────────────────────┐   ┌──────────────────────────┐    ┌──────────────────────────────┐
 │ ECG AFE / PPG AFE + ACC       │   │ Relay + UI + notification │    │ Clinician portal / alerts    │
 │ → causal DSP (CMSIS-DSP)      │BLE│ Optional confirm model    │TLS │ PCCP retraining pipeline     │
 │ → R-peak / PPG beat detection │──▶│ (ONNX RT / Core ML)       │──▶ │ (locked test set, GMLP)      │
 │ → SQI gate                    │   │ Store & forward           │    │ Signed OTA (model + fw)      │
 │ → INT8 model (TFLM+CMSIS-NN)  │   │ Technical alarm on loss   │    │ Post-market monitoring       │
 │ → episode logic → event       │   └──────────────────────────┘    └──────────────────────────────┘
 │ Secure boot · TrustZone · log │
 └───────────────────────────────┘
```

## 4. Cross-cutting "non-negotiables" for the agent team
1. **No intra-patient splits** in any reported number. Commit the split ID lists.
2. **Quantized, on-target metrics are the metrics.** Report FP32 only for comparison.
3. **Per-class and per-subgroup reporting** with patient-level bootstrap CIs.
4. **False alarms per patient-day and analysable coverage** go next to sensitivity.
5. **Bit-exact DSP and NN parity** between the Python reference and the firmware, enforced in CI.
6. **Pin and SBOM every SOUP item:** TFLM commit, CMSIS-NN, RTOS, BLE stack, MCUboot.
7. **Every model change maps to a PCCP modification** with pre-specified acceptance criteria.
8. **Treat raw waveforms as identifiable PHI or biometric data.**

## 5. Open questions / research gaps (for follow-up agents)
- Public **wearable-device** ECG datasets with adjudicated rhythm labels **and objective skin-tone metadata** are scarce. PPG-AF datasets with this metadata are scarcer still.
- There is no standard public benchmark for **hemodynamic deterioration from wearable (non-invasive) signals**. Tasks have to be built from MIMIC/VitalDB with patient-level splits.
- Robustness of INT4/mixed-precision ECG models on **minority classes** under inter-patient evaluation is under-reported.
- EC57 and the AHA database are dated (1970s–80s recordings, Holter leads). It is unclear how FDA will weigh modern patch/watch test data against them.
- Final status of the HIPAA Security Rule amendments, the FDA AI lifecycle guidance (draft Jan 2025), and the EU AI Act timing for Annex I devices. Re-check each quarter.

---

## 6. Consolidated bibliography (key sources by topic)

> The complete, de-duplicated list with stable IDs and verification status is in [`10-sources.md`](10-sources.md). The list below is a quick-reference subset.

**Datasets and benchmarks**
1. Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE EMB Mag* 20(3):45–50, 2001. <https://physionet.org/content/mitdb/>
2. de Chazal P, O'Dwyer M, Reilly RB. Automatic classification of heartbeats using ECG morphology and heartbeat interval features. *IEEE TBME* 51(7):1196–1206, 2004.
3. ANSI/AAMI EC57:2012(R2020). Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms.
4. Wagner P, et al. PTB-XL, a large publicly available electrocardiography dataset. *Sci Data* 7:154, 2020.
5. Strodthoff N, et al. Deep learning for ECG analysis: benchmarks and insights from PTB-XL. *IEEE JBHI* 25(5):1519–1528, 2021.
6. Clifford GD, et al. AF classification from a short single lead ECG recording: the PhysioNet/CinC Challenge 2017. *CinC* 44, 2017.
7. Reyna MA, et al. Will two do? Varying dimensions in electrocardiography: the PhysioNet/CinC Challenge 2021. *CinC* 48, 2021.
8. Tan S, et al. Icentia11K: An unsupervised representation learning dataset for arrhythmia subtype discovery. arXiv:1910.09570.
9. Lee H-C, et al. VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Sci Data* 9:279, 2022.
10. Reiss A, et al. Deep PPG: large-scale heart rate estimation with convolutional neural networks. *Sensors* 19(14):3079, 2019.
11. Clifford GD, et al. The PhysioNet/CinC Challenge 2015: Reducing false arrhythmia alarms in the ICU. *CinC* 42, 2015.
12. Perez MV, et al. Large-scale assessment of a smartwatch to identify atrial fibrillation. *NEJM* 381:1909–1917, 2019.
13. Guo Y, et al. Mobile photoplethysmographic technology to detect atrial fibrillation. *JACC* 74(19):2365–2375, 2019.
14. Lubitz SA, et al. Detection of atrial fibrillation in a large population using wearable devices: the Fitbit Heart Study. *Circulation* 146:1415–1424, 2022.
15. Hannun AY, et al. Cardiologist-level arrhythmia detection and classification in ambulatory ECGs using a deep neural network. *Nat Med* 25:65–69, 2019.
16. Hatib F, et al. Machine-learning algorithm to predict hypotension based on high-fidelity arterial pressure waveform analysis. *Anesthesiology* 129:663–674, 2018.

**Signal processing**

17. Pan J, Tompkins WJ. A real-time QRS detection algorithm. *IEEE TBME* 32(3):230–236, 1985.
18. Kligfield P, et al. Recommendations for the standardization and interpretation of the ECG, Part I. *Circulation* 115:1306–1324, 2007.
19. Li Q, Mark RG, Clifford GD. Robust heart rate estimation from multiple asynchronous noisy sources using SQIs and a Kalman filter. *Physiol Meas* 29:15–32, 2008.
20. Clifford GD, et al. Signal quality indices and data fusion for determining clinical acceptability of ECGs. *Physiol Meas* 33:1419–1433, 2012.
21. Elgendi M. Optimal signal quality index for photoplethysmogram signals. *Bioengineering* 3(4):21, 2016.
22. Charlton PH, et al. Detecting beats in the photoplethysmogram: benchmarking open-source algorithms. *Physiol Meas* 43:085007, 2022.
23. Zhang Z, Pi Z, Liu B. TROIKA. *IEEE TBME* 62(2):522–531, 2015.
24. Lake DE, Moorman JR. Accurate estimation of entropy in very short physiological time series (COSEn). *AJP Heart* 300:H319–H325, 2011.

**Models, compression and runtimes**

25. Farag MM. A tiny matched filter-based CNN for inter-patient ECG classification and arrhythmia detection at the edge. *Sensors* 23(3):1365, 2023.
26. Jacob B, et al. Quantization and training of neural networks for efficient integer-arithmetic-only inference. CVPR 2018.
27. Nagel M, et al. A white paper on neural network quantization. arXiv:2106.08295, 2021.
28. Krishnamoorthi R. Quantizing deep convolutional networks for efficient inference. arXiv:1806.08342, 2018.
29. Hinton G, Vinyals O, Dean J. Distilling the knowledge in a neural network. arXiv:1503.02531, 2015.
30. Lin J, et al. MCUNet: Tiny deep learning on IoT devices. NeurIPS 2020.
31. David R, et al. TensorFlow Lite Micro: Embedded machine learning for TinyML systems. MLSys 2021.
32. Lai L, Suda N, Chandra V. CMSIS-NN: Efficient neural network kernels for Arm Cortex-M CPUs. arXiv:1801.06601, 2018.
33. Banbury C, et al. MLPerf Tiny benchmark. NeurIPS Datasets & Benchmarks 2021.
34. Cuevas-Rodriguez EO, et al. Real-time cardiac arrhythmia classification using TinyML on ultra-low-cost microcontrollers. PMC13203760.
35. ArrythML: An autoencoder-based TinyML approach for on-device arrhythmia detection. arXiv:2606.02256, 2026.

**Clinical validation**

36. Sjoding MW, et al. Racial bias in pulse oximetry measurement. *NEJM* 383:2477–2478, 2020.
37. Bent B, et al. Investigating sources of inaccuracy in wearable optical heart rate sensors. *npj Digit Med* 3:18, 2020.
38. Drew BJ, et al. Insights into the problem of alarm fatigue with physiologic monitor devices. *PLoS One* 9(10):e110274, 2014.
39. Collins GS, et al. TRIPOD+AI statement. *BMJ* 385:e078378, 2024.
40. Vasey B, et al. DECIDE-AI. *Nat Med* 28:924–933, 2022.

**Regulatory, privacy and security**

41. FDA. Marketing Submission Recommendations for a PCCP for AI-Enabled Device Software Functions (final, Dec 2024). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial>
42. FDA. AI-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations (draft, Jan 2025).
43. FDA. Cybersecurity in Medical Devices: QMS Considerations and Content of Premarket Submissions (June 2025; rev. Feb 2026). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket>
44. FDA. Quality Management System Regulation, effective Feb 2, 2026. <https://www.fda.gov/medical-devices/postmarket-requirements-devices/quality-management-system-regulation-qmsr>
45. FDA. Clinical Decision Support Software (Jan 29, 2026); General Wellness: Policy for Low Risk Devices (Jan 6, 2026).
46. FDA. Pulse Oximeters for Medical Purposes (draft, Jan 2025). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/pulse-oximeters-medical-purposes-non-clinical-and-clinical-performance-testing-labeling-and>
47. FDA. Content of Premarket Submissions for Device Software Functions (June 2023).
48. FDA/Health Canada/MHRA. Good Machine Learning Practice: 10 Guiding Principles (2021); PCCP Guiding Principles (2023).
49. IEC 62304:2006+A1:2015; ISO 14971:2019; IEC 60601-1/-1-8/-1-11/-2-27/-2-47; ISO 80601-2-61; IEC 81001-5-1:2021; AAMI SW96:2023; AAMI TIR34971:2023.
50. 45 CFR §164.514; HHS OCR De-identification Guidance (2012); FTC Health Breach Notification Rule (16 CFR 318, 2024).
51. MITRE & MDIC. Playbook for Threat Modeling Medical Devices, 2021.
52. Han X, et al. Deep learning models for electrocardiograms are susceptible to adversarial attack. *Nat Med* 26:360–363, 2020.
53. Garbelini ME, et al. SweynTooth: Unleashing mayhem over Bluetooth Low Energy. USENIX ATC 2020.
54. Regulation (EU) 2017/745 (MDR); Regulation (EU) 2024/1689 (AI Act).
