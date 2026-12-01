# Sources & References

Every source cited across `docs/`, de-duplicated and grouped by type. Each entry gives a stable ID (`[S##]`), a full citation, the documents that cite it, and its verification status.

## How to read this file

| Field | Meaning |
|---|---|
| **ID** | Stable key (`S01`…). Agents should cite by ID in new work (e.g., "per [S02]"). |
| **Cited in** | `01`–`09` = topic files, `R` = `docs/README.md`, `X` = `expert-roster.md`. |
| **Status** | **H**: retrieved or checked against the primary source/dataset page during this research (2026-11-30). **M**: standard, widely cited reference given from established bibliographic knowledge; re-check page numbers or figures before external use. **V**: plausible but needs verification before citation in a regulatory or peer-reviewed context. |

Citation style is a compact Vancouver variant. DOIs appear only where they were confidently known. For all other entries, resolve via title search (PubMed, IEEE Xplore, Google Scholar) rather than trusting a guessed identifier. Standards are cited by number and edition; obtain them from IEC/ISO/AAMI.

---

## A. Datasets & data resources

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S01 | Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. *IEEE Eng Med Biol Mag.* 2001;20(3):45–50. Database: <https://physionet.org/content/mitdb/> | 01, 02, 07, R | H |
| S02 | Goldberger AL, et al. PhysioBank, PhysioToolkit, and PhysioNet: components of a new research resource for complex physiologic signals. *Circulation.* 2000;101(23):e215–e220. (Hosts MITDB, AFDB, LTAFDB, SVDB, INCART, NSTDB, European ST-T, BIDMC, MIMIC waveforms.) | 01, 02 | M |
| S03 | Moody GB, Muldrow WE, Mark RG. A noise stress test for arrhythmia detectors. *Computers in Cardiology.* 1984;11:381–384. (MIT-BIH Noise Stress Test DB.) | 01, 02 | M |
| S04 | Wagner P, Strodthoff N, Bousseljot RD, et al. PTB-XL, a large publicly available electrocardiography dataset. *Sci Data.* 2020;7:154. doi:10.1038/s41597-020-0495-6 | 01, 07, R | H |
| S05 | Strodthoff N, Wagner P, Schaeffter T, Samek W. Deep learning for ECG analysis: benchmarks and insights from PTB-XL. *IEEE J Biomed Health Inform.* 2021;25(5):1519–1528. | 01, R | M |
| S06 | Clifford GD, Liu C, Moody B, et al. AF classification from a short single lead ECG recording: the PhysioNet/Computing in Cardiology Challenge 2017. *Comput Cardiol.* 2017;44. | 01, 03, R | H |
| S07 | Reyna MA, Sadr N, Perez Alday EA, et al. Will two do? Varying dimensions in electrocardiography: the PhysioNet/Computing in Cardiology Challenge 2021. *Comput Cardiol.* 2021;48. | 01, R | M |
| S08 | Perez Alday EA, Gu A, Shah AJ, et al. Classification of 12-lead ECGs: the PhysioNet/Computing in Cardiology Challenge 2020. *Physiol Meas.* 2020;41(12):124003. | 01, 07 | M |
| S09 | Tan S, Androz G, Chamseddine A, et al. Icentia11K: an unsupervised representation learning dataset for arrhythmia subtype discovery. arXiv:1910.09570. 2019. | 01, 03, 04, 07, R | H |
| S10 | Zheng J, Zhang J, Danioko S, et al. A 12-lead electrocardiogram database for arrhythmia research covering more than 10,000 patients (Chapman-Shaoxing). *Sci Data.* 2020;7:48. | 01 | M |
| S11 | Johnson AEW, Pollard TJ, Shen L, et al. MIMIC-III, a freely accessible critical care database. *Sci Data.* 2016;3:160035. | 01, 09, R | M |
| S12 | Moody B, Moody G, Villarroel M, Clifford GD, Silva I. MIMIC-III Waveform Database Matched Subset (v1.0). PhysioNet. 2020. | 01, 07 | M |
| S13 | Moody B, et al. MIMIC-IV Waveform Database (v0.1.0). PhysioNet. 2022. | 01 | M |
| S14 | Gow B, Pollard T, Nathanson LA, et al. MIMIC-IV-ECG: Diagnostic electrocardiogram matched subset. PhysioNet. 2023. | 01 | M |
| S15 | Lee H-C, Park Y, Yoon SB, et al. VitalDB, a high-fidelity multi-parameter vital signs database in surgical patients. *Sci Data.* 2022;9:279. | 01, R | H |
| S16 | Wang W, Mohseni P, Kilgore KL, Najafizadeh L. PulseDB: a large, cleaned dataset based on MIMIC-III and VitalDB for benchmarking cuff-less blood pressure estimation methods. *Front Digit Health.* 2023;4:1090854. | 01, 07 | M |
| S17 | Reiss A, Indlekofer I, Schmidt P, Van Laerhoven K. Deep PPG: large-scale heart rate estimation with convolutional neural networks (PPG-DaLiA). *Sensors.* 2019;19(14):3079. | 01, 02, R | H |
| S18 | Schmidt P, Reiss A, Duerichen R, Marberger C, Van Laerhoven K. Introducing WESAD, a multimodal dataset for wearable stress and affect detection. *ICMI.* 2018. | 01 | M |
| S19 | Pimentel MAF, Johnson AEW, Charlton PH, et al. Toward a robust estimation of respiratory rate from pulse oximeters (BIDMC dataset). *IEEE Trans Biomed Eng.* 2017;64(8):1914–1923. | 01 | M |
| S20 | Charlton PH, Kotzen K, Mejía-Mejía E, et al. Detecting beats in the photoplethysmogram: benchmarking open-source algorithms (incl. MIMIC PERform datasets). *Physiol Meas.* 2022;43:085007. | 01, 02, 07, R | H |
| S21 | Clifford GD, Silva I, Moody B, et al. The PhysioNet/Computing in Cardiology Challenge 2015: reducing false arrhythmia alarms in the ICU. *Comput Cardiol.* 2015;42:273–276. | 01, 02, 07, R | H |
| S22 | Ribeiro AH, Ribeiro MH, Paixão GMM, et al. Automatic diagnosis of the 12-lead ECG using a deep neural network (CODE). *Nat Commun.* 2020;11:1760. doi:10.1038/s41467-020-15432-4 | 01, 03, 04 | H |

## B. Clinical studies & landmark AI-ECG/PPG results

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S23 | Hannun AY, Rajpurkar P, Haghpanahi M, et al. Cardiologist-level arrhythmia detection and classification in ambulatory electrocardiograms using a deep neural network. *Nat Med.* 2019;25:65–69. doi:10.1038/s41591-018-0268-3 | 01, 03, R | H |
| S24 | Attia ZI, Noseworthy PA, Lopez-Jimenez F, et al. An artificial intelligence-enabled ECG algorithm for the identification of patients with atrial fibrillation during sinus rhythm. *Lancet.* 2019;394:861–867. doi:10.1016/S0140-6736(19)31721-0 | 01 | H |
| S25 | Perez MV, Mahaffey KW, Hedlin H, et al. Large-scale assessment of a smartwatch to identify atrial fibrillation (Apple Heart Study). *N Engl J Med.* 2019;381:1909–1917. doi:10.1056/NEJMoa1901183 | 01, R | H |
| S26 | Guo Y, Wang H, Zhang H, et al. Mobile photoplethysmographic technology to detect atrial fibrillation (Huawei Heart Study). *J Am Coll Cardiol.* 2019;74(19):2365–2375. | 01, R | M |
| S27 | Lubitz SA, Faranesh AZ, Selvaggi C, et al. Detection of atrial fibrillation in a large population using wearable devices: the Fitbit Heart Study. *Circulation.* 2022;146:1415–1424. | 01, R | M |
| S28 | Torres-Soto J, Ashley EA. Multi-task deep learning for cardiac rhythm detection in wearable devices (DeepBeat). *npj Digit Med.* 2020;3:116. | 01, 02, 03 | M |
| S29 | Hatib F, Jian Z, Buddi S, et al. Machine-learning algorithm to predict hypotension based on high-fidelity arterial pressure waveform analysis. *Anesthesiology.* 2018;129:663–674. | 01, 08, R | M |
| S30 | Sjoding MW, Dickson RP, Iwashyna TJ, Gay SE, Valley TS. Racial bias in pulse oximetry measurement. *N Engl J Med.* 2020;383:2477–2478. doi:10.1056/NEJMc2029240 | 07, R | H |
| S31 | Bent B, Goldstein BA, Kibbe WA, Dunn JP. Investigating sources of inaccuracy in wearable optical heart rate sensors. *npj Digit Med.* 2020;3:18. | 07, R | H |
| S32 | Bickler PE, Feiner JR, Severinghaus JW. Effects of skin pigmentation on pulse oximeter accuracy at low saturation. *Anesthesiology.* 2005;102(4):715–719. | 07 | H (cited in FDA draft guidance [S101]) |
| S33 | Drew BJ, Harris P, Zègre-Hemsey JK, et al. Insights into the problem of alarm fatigue with physiologic monitor devices: a comprehensive observational study of consecutive intensive care unit patients. *PLoS One.* 2014;9(10):e110274. doi:10.1371/journal.pone.0110274 | 07, R | H |
| S34 | Sendelbach S, Funk M. Alarm fatigue: a patient safety concern. *AACN Adv Crit Care.* 2013;24(4):378–386. | 07 | M |
| S35 | Abbaspourazad S, Elachqar O, Miller AC, et al. Large-scale training of foundation models for wearable biosignals. *ICLR.* 2024. | 03 | M |

## C. Signal processing & signal quality

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S36 | Pan J, Tompkins WJ. A real-time QRS detection algorithm. *IEEE Trans Biomed Eng.* 1985;BME-32(3):230–236. doi:10.1109/TBME.1985.325532 | 02, R | H |
| S37 | Hamilton PS, Tompkins WJ. Quantitative investigation of QRS detection rules using the MIT/BIH arrhythmia database. *IEEE Trans Biomed Eng.* 1986;BME-33(12):1157–1165. | 02 | M |
| S38 | Zong W, Moody GB, Jiang D. A robust open-source algorithm to detect onset and duration of QRS complexes (WQRS). *Comput Cardiol.* 2003;30:737–740. | 02 | M |
| S39 | Elgendi M, Norton I, Brearley M, Abbott D, Schuurmans D. Systolic peak detection in acceleration photoplethysmograms measured from emergency responders in tropical conditions. *PLoS One.* 2013;8(10):e76585. | 02 | M |
| S40 | Kligfield P, Gettes LS, Bailey JJ, et al. Recommendations for the standardization and interpretation of the electrocardiogram, Part I (AHA/ACC/HRS). *Circulation.* 2007;115:1306–1324. | 02, R | H |
| S41 | de Chazal P, O'Dwyer M, Reilly RB. Automatic classification of heartbeats using ECG morphology and heartbeat interval features. *IEEE Trans Biomed Eng.* 2004;51(7):1196–1206. | 01, 02, 07, R | H |
| S42 | Li Q, Mark RG, Clifford GD. Robust heart rate estimation from multiple asynchronous noisy sources using signal quality indices and a Kalman filter. *Physiol Meas.* 2008;29:15–32. | 02, R | H |
| S43 | Clifford GD, Behar J, Li Q, Rezek I. Signal quality indices and data fusion for determining clinical acceptability of electrocardiograms. *Physiol Meas.* 2012;33:1419–1433. | 02, R | H |
| S44 | Behar J, Oster J, Li Q, Clifford GD. ECG signal quality during arrhythmia and its application to false alarm reduction. *IEEE Trans Biomed Eng.* 2013;60(6):1660–1666. | 02 | M |
| S45 | Elgendi M. Optimal signal quality index for photoplethysmogram signals. *Bioengineering.* 2016;3(4):21. | 02, R | H |
| S46 | Orphanidou C, Bonnici T, Charlton P, et al. Signal-quality indices for the electrocardiogram and photoplethysmogram: derivation and applications to wireless monitoring. *IEEE J Biomed Health Inform.* 2015;19(3):832–838. | 02 | M |
| S47 | Bishop SM, Ercole A. Multi-scale peak and trough detection optimised for periodic and quasi-periodic neuroscience data (MSPTD). *Acta Neurochir Suppl.* 2018;126:189–195. | 02 | M |
| S48 | Zhang Z, Pi Z, Liu B. TROIKA: a general framework for heart rate monitoring using wrist-type photoplethysmographic signals during intensive physical exercise. *IEEE Trans Biomed Eng.* 2015;62(2):522–531. | 01, 02, R | H |
| S49 | Lake DE, Moorman JR. Accurate estimation of entropy in very short physiological time series: the problem of atrial fibrillation detection in implanted ventricular devices (COSEn). *Am J Physiol Heart Circ Physiol.* 2011;300:H319–H325. | 02, R | H |
| S50 | Sarkar S, Ritscher D, Mehra R. A detector for a chronic implantable atrial tachyarrhythmia monitor. *IEEE Trans Biomed Eng.* 2008;55(3):1219–1224. | 02, R | M |
| S51 | Dash S, Chon KH, Lu S, Raeder EA. Automatic real time detection of atrial fibrillation. *Ann Biomed Eng.* 2009;37(9):1701–1709. | 02 | M |
| S52 | Charlton PH, Bonnici T, Tarassenko L, et al. An assessment of algorithms to estimate respiratory rate from the electrocardiogram and photoplethysmogram. *Physiol Meas.* 2016;37:610–626. | 02 | M |
| S53 | Charlton PH, Birrenkott DA, Bonnici T, et al. Breathing rate estimation from the electrocardiogram and photoplethysmogram: a review. *IEEE Rev Biomed Eng.* 2018;11:2–20. | 02 | M |
| S54 | Arm Ltd. CMSIS-DSP software library documentation. <https://arm-software.github.io/CMSIS-DSP/> | 02 | H |

## D. Models, compression & architectures

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S55 | Farag MM. A tiny matched filter-based CNN for inter-patient ECG classification and arrhythmia detection at the edge. *Sensors.* 2023;23(3):1365. <https://www.mdpi.com/1424-8220/23/3/1365> | 01, 03, R | H |
| S56 | Cuevas-Rodriguez EO, et al. Real-time cardiac arrhythmia classification using TinyML on ultra-low-cost microcontrollers: a feasibility study for resource-constrained environments. PMC13203760. <https://pmc.ncbi.nlm.nih.gov/articles/PMC13203760/> | 04, R | H |
| S57 | ArrythML: an autoencoder-based TinyML approach for on-device arrhythmia detection on resource-constrained embedded systems. arXiv:2606.02256. 2026. <https://arxiv.org/html/2606.02256v1> | 04, R | H |
| S58 | Kiranyaz S, Ince T, Gabbouj M. Real-time patient-specific ECG classification by 1-D convolutional neural networks. *IEEE Trans Biomed Eng.* 2016;63(3):664–675. | 03 | M |
| S59 | Bai S, Kolter JZ, Koltun V. An empirical evaluation of generic convolutional and recurrent networks for sequence modeling. arXiv:1803.01271. 2018. | 03 | M |
| S60 | Ingolfsson TM, Wang X, Hersche M, et al. ECG-TCN: wearable cardiac arrhythmia detection with a temporal convolutional network. *IEEE AICAS.* 2021. | 03 | V |
| S61 | Kiyasseh D, Zhu T, Clifton DA. CLOCS: contrastive learning of cardiac signals across space, time, and patients. *ICML.* 2021. | 03, 04 | M |
| S62 | Lin J, Chen W-M, Lin Y, Cohn J, Gan C, Han S. MCUNet: tiny deep learning on IoT devices. *NeurIPS.* 2020. | 03, R | M |
| S63 | Liberis E, Dudziak Ł, Lane ND. μNAS: constrained neural architecture search for microcontrollers. *EuroMLSys.* 2021. | 03 | M |
| S64 | Jacob B, Kligys S, Chen B, et al. Quantization and training of neural networks for efficient integer-arithmetic-only inference. *CVPR.* 2018. | 04, R | M |
| S65 | Google AI Edge. LiteRT 8-bit quantization specification. <https://ai.google.dev/edge/litert/models/quantization_spec> | 04 | M |
| S66 | Krishnamoorthi R. Quantizing deep convolutional networks for efficient inference: a whitepaper. arXiv:1806.08342. 2018. | 04, R | M |
| S67 | Nagel M, Fournarakis M, Amjad RA, et al. A white paper on neural network quantization. arXiv:2106.08295. 2021. | 04, R | M |
| S68 | Hinton G, Vinyals O, Dean J. Distilling the knowledge in a neural network. arXiv:1503.02531. 2015. | 04, R | M |
| S69 | Hooker S, Courville A, Clark G, Dauphin Y, Frome A. What do compressed deep neural networks forget? arXiv:1911.05248. 2019. | 04, R | M |
| S70 | Han S, Mao H, Dally WJ. Deep compression: compressing deep neural networks with pruning, trained quantization and Huffman coding. *ICLR.* 2016. | 04 | M |
| S71 | emlearn: machine learning inference engine for microcontrollers and embedded devices. <https://github.com/emlearn/emlearn> | 03, 05 | M |

## E. Runtimes, toolchains & hardware

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S72 | David R, Duke J, Jain A, et al. TensorFlow Lite Micro: embedded machine learning for TinyML systems. *MLSys.* 2021. Repo: <https://github.com/tensorflow/tflite-micro> | 05, R | M |
| S73 | Google AI Edge. LiteRT issue #3867, "Usage of LiteRT with an Ethos-U55 accelerator." <https://github.com/google-ai-edge/litert/issues/3867> | 05 | H |
| S74 | Lai L, Suda N, Chandra V. CMSIS-NN: efficient neural network kernels for Arm Cortex-M CPUs. arXiv:1801.06601. 2018. Repo: <https://github.com/ARM-software/CMSIS-NN> | 04, 05, 06, R | H (repo) / M (paper) |
| S75 | Arm Ltd. Vela compiler for Ethos-U NPUs. <https://pypi.org/project/ethos-u-vela/>; Zephyr TFLM Ethos-U sample <https://docs.zephyrproject.org/latest/samples/modules/tflite-micro/tflm_ethosu/README.html>; Arm MLIA learning path <https://learn.arm.com/learning-paths/embedded-and-microcontrollers/analyze-ethos-u-models-with-mlia/> | 05 | H |
| S76 | Banbury C, Reddi VJ, Torelli P, et al. MLPerf Tiny benchmark. *NeurIPS Datasets and Benchmarks.* 2021. | 05, 06, R | M |
| S77 | PyTorch. ExecuTorch documentation. <https://pytorch.org/executorch/>; Microsoft. ONNX Runtime. <https://onnxruntime.ai/> | 05 | M |
| S78 | Burrello A, Jahier Pagliari D, Risso M, et al. Q-PPG: energy-efficient PPG-based heart rate monitoring on wearable devices. *IEEE Trans Biomed Circuits Syst.* 2021;15(6):1196–1209. | 02, 06 | M |
| S79 | Vendor datasheets and product briefs: Arm Cortex-M4/M33/M55 TRMs and Ethos-U55/U65/U85 briefs; Nordic nRF52832/nRF52840/nRF5340/nRF54L15; STMicroelectronics STM32U5/STM32N6; Ambiq Apollo4/Apollo510; Alif Ensemble; NXP MCX N94x; Analog Devices MAX78000, MAX30003, MAX30001, MAX86150, MAX86141; TI ADS1292R, AFE4404, AFE4950; ADI AD8232, ADPD4100; Espressif ESP32-S3. | 06 | M (re-verify revision-specific figures) |

## F. Validation methodology & reporting guidelines

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S80 | Llamedo M, Martínez JP. Heartbeat classification using feature selection driven by database generalization criteria. *IEEE Trans Biomed Eng.* 2011;58(3):616–625. | 07, R | M |
| S81 | Mondéjar-Guerra V, Novo J, Rouco J, Penedo MG, Ortega M. Heartbeat classification fusing temporal and morphological information of ECGs via ensemble of classifiers. *Biomed Signal Process Control.* 2019;47:41–48. | 07 | M |
| S82 | Luz EJS, Schwartz WR, Cámara-Chávez G, Menotti D. ECG-based heartbeat classification for arrhythmia detection: a survey. *Comput Methods Programs Biomed.* 2016;127:144–164. | 07, R | M |
| S83 | Collins GS, Moons KGM, Dhiman P, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. *BMJ.* 2024;385:e078378. doi:10.1136/bmj-2023-078378 | 07, R | H |
| S84 | Vasey B, Nagendran M, Campbell B, et al. Reporting guideline for the early-stage clinical evaluation of decision support systems driven by artificial intelligence: DECIDE-AI. *Nat Med.* 2022;28:924–933. | 07, R | M |
| S85 | Liu X, Cruz Rivera S, Moher D, et al. Reporting guidelines for clinical trial reports for interventions involving artificial intelligence: the CONSORT-AI extension. *Nat Med.* 2020;26:1364–1374. (Companion: SPIRIT-AI, *Nat Med.* 2020;26:1351–1363.) | 07 | M |
| S86 | Bossuyt PM, et al. STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. *BMJ.* 2015;351:h5527. (STARD-AI extension: track publication status.) | 07 | M / V (STARD-AI) |
| S87 | Kerber RE, Becker LB, Bourland JD, et al. Automatic external defibrillators for public access defibrillation: recommendations for specifying and reporting arrhythmia analysis algorithm performance. *Circulation.* 1997;95:1677–1682. | 03 | M |
| S88 | Hindricks G, et al. 2020 ESC guidelines for the diagnosis and management of atrial fibrillation. *Eur Heart J.* 2021;42:373–498; Joglar JA, et al. 2023 ACC/AHA/ACCP/HRS guideline for the diagnosis and management of atrial fibrillation. *Circulation.* 2024;149:e1–e156. | 03 | M |
| S89 | The Joint Commission. Sentinel Event Alert #50: Medical device alarm safety in hospitals. 2013; National Patient Safety Goal NPSG.06.01.01. | 07, R | M |

## G. US regulatory sources (FDA, HHS, FTC)

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S90 | FDA. *Marketing Submission Recommendations for a Predetermined Change Control Plan for Artificial Intelligence-Enabled Device Software Functions.* Final guidance; notice of availability Dec 4, 2024 (FR Doc. 2024-28361). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial>; <https://www.govinfo.gov/content/pkg/FR-2024-12-04/pdf/2024-28361.pdf>; webinar Jan 14, 2025. | 08, R, X | H |
| S91 | FDA. *Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations.* Draft guidance, Jan 2025. | 08, R | M |
| S92 | FDA. *Predetermined Change Control Plans for Medical Devices.* Draft guidance, Aug 2024. | 08 | M |
| S93 | FDA, Health Canada, MHRA. *Good Machine Learning Practice for Medical Device Development: Guiding Principles* (Oct 2021); *PCCP for ML-Enabled Medical Devices: Guiding Principles* (Oct 2023); *Transparency for ML-Enabled Medical Devices: Guiding Principles* (Jun 2024). | 08, R | M |
| S94 | FDA. *Content of Premarket Submissions for Device Software Functions.* Final guidance, Jun 2023. | 08, R | M |
| S95 | FDA. *Off-The-Shelf Software Use in Medical Devices.* Guidance (2019; updated 2023). | 05, 08 | M |
| S96 | FDA. *Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions.* Final guidance Jun 27, 2025 (FR Doc. 2025-11669); revised Feb 2026 for QMSR alignment. <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket>; <https://www.fda.gov/media/119933/download> | 08, 09, R | H |
| S97 | Federal Food, Drug, and Cosmetic Act §515C (PCCPs) and §524B (Ensuring cybersecurity of devices), added by the Food and Drug Omnibus Reform Act of 2022 (FDORA §3305 for 524B), enacted Dec 29, 2022. | 08, 09 | H |
| S98 | FDA. *Quality Management System Regulation (QMSR)*, 21 CFR Part 820 incorporating ISO 13485:2016 by reference; final rule Feb 2, 2024 (FR Doc. 2024-01709), effective Feb 2, 2026; Compliance Program 7382.850. <https://www.fda.gov/medical-devices/postmarket-requirements-devices/quality-management-system-regulation-qmsr> | 08, R | H |
| S99 | FDA. *Clinical Decision Support Software.* Guidance issued Jan 29, 2026 (supersedes Jan 6, 2026 version). <https://www.fda.gov/media/109618/download> | 08, R | H |
| S100 | FDA. *General Wellness: Policy for Low Risk Devices.* Guidance issued Jan 6, 2026. <https://www.fda.gov/media/90652/download> | 08, R | H |
| S101 | FDA. *Pulse Oximeters for Medical Purposes — Non-Clinical and Clinical Performance Testing, Labeling, and Premarket Submission Recommendations.* Draft guidance; FR Jan 7, 2025 (Doc. 2024-31540). <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/pulse-oximeters-medical-purposes-non-clinical-and-clinical-performance-testing-labeling-and> | 07, 08, R | H |
| S102 | FDA. De Novo decision summaries DEN180044 (ECG App; 21 CFR 870.2345) and DEN180042 (Irregular Rhythm Notification Feature; 21 CFR 870.2790). 2018. | 08, R | M |
| S103 | 21 CFR 870.1025 (Arrhythmia detector and alarm); 21 CFR 870.2700 (Oximeter). | 08, R | M |
| S104 | FDA. Medical Device Development Tools (MDDT) program, qualification of Apple AF History Feature, 2024. | 08 | V |
| S105 | HHS. 45 CFR §164.514 (de-identification standard); HHS OCR. *Guidance Regarding Methods for De-identification of Protected Health Information in Accordance with the HIPAA Privacy Rule.* 2012. | 09, R | H |
| S106 | HHS. HIPAA Security Rule to Strengthen the Cybersecurity of Electronic PHI, Notice of Proposed Rulemaking, Jan 2025. | 09 | V (final status) |
| S107 | FTC. Health Breach Notification Rule, 16 CFR Part 318 (amended 2024). | 09, R | M |
| S108 | Washington State. My Health My Data Act, RCW 19.373 (2023). | 09 | M |

## H. International regulation

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S109 | IMDRF SaMD Working Group. *Software as a Medical Device (SaMD): Key Definitions* (N10, 2013); *Possible Framework for Risk Categorization and Corresponding Considerations* (N12, 2014). | 08 | M |
| S110 | Regulation (EU) 2017/745 on medical devices (MDR), Annex VIII Rule 11; MDCG 2019-11 (software qualification/classification); MDCG 2019-16 (cybersecurity). | 08, R | M |
| S111 | Regulation (EU) 2024/1689 (Artificial Intelligence Act), high-risk obligations for Annex I products applicable from Aug 2, 2027 (subject to amendment, verify). | 08, R | M / V (timing) |
| S112 | Regulation (EU) 2016/679 (GDPR) Art. 9; European Health Data Space Regulation (2025). | 09 | M |

## I. Consensus standards

| ID | Standard | Cited in | Status |
|---|---|---|---|
| S113 | ANSI/AAMI EC57:2012 (R2020). Testing and reporting performance results of cardiac rhythm and ST segment measurement algorithms. | 01, 02, 07, 08, R | H |
| S114 | IEC 62304:2006+AMD1:2015. Medical device software — Software life cycle processes. | 02, 05, 08, R | H |
| S115 | IEC 82304-1:2016. Health software — Part 1: General requirements for product safety. | 08 | M |
| S116 | ISO 14971:2019. Medical devices — Application of risk management; ISO/TR 24971:2020 guidance. | 08, 09, R | H |
| S117 | AAMI TIR34971:2023 (BS/AAMI 34971). Application of ISO 14971 to machine learning in artificial intelligence. | 08, R | M |
| S118 | ISO 13485:2016. Medical devices — Quality management systems. | 08 | H |
| S119 | IEC 60601-1 (basic safety & essential performance); IEC 60601-1-2 (EMC); IEC 60601-1-8 (alarm systems); IEC 60601-1-11 (home healthcare environment). | 06, 07, 08, R | H |
| S120 | IEC 60601-2-25 (electrocardiographs); IEC 60601-2-27 (ECG monitoring equipment); IEC 60601-2-47 (ambulatory electrocardiographic systems). | 02, 06, 07, 08, R | H |
| S121 | ISO 80601-2-61. Particular requirements for pulse oximeter equipment. | 08, R | H |
| S122 | IEC 62366-1:2015+AMD1:2020. Usability engineering for medical devices. | 07, 08 | H |
| S123 | IEC 81001-5-1:2021. Health software and health IT systems safety, effectiveness and security — Part 5-1: Security activities in the product life cycle. | 08, 09, R | H |
| S124 | AAMI SW96:2023. Standard for medical device security — security risk management; AAMI TIR57:2016 (principles for medical device security risk management). | 08, 09, R | M |
| S125 | IEC 62133-2 (secondary lithium cell safety); ISO 10993-1 (biological evaluation); ISO 81060-2 (non-invasive sphygmomanometers); IEEE 1708 (wearable cuffless BP). | 06, 08 | M |

## J. Security & privacy research

| ID | Citation | Cited in | Status |
|---|---|---|---|
| S126 | Han X, Hu Y, Foschini L, Chinitz L, Jankelson L, Ranganath R. Deep learning models for electrocardiograms are susceptible to adversarial attack. *Nat Med.* 2020;26:360–363. | 09, R, X | H |
| S127 | Garbelini ME, Wang C, Chattopadhyay S, Sun S, Kurniawan E. SweynTooth: unleashing mayhem over Bluetooth Low Energy. *USENIX ATC.* 2020; FDA Safety Communication on SweynTooth, Mar 2020. | 09, R, X | H |
| S128 | MITRE & Medical Device Innovation Consortium (MDIC). *Playbook for Threat Modeling Medical Devices.* 2021. | 09, R | H |
| S129 | MITRE. *Rubric for Applying CVSS to Medical Devices.* 2020. | 09 | M |
| S130 | Odinaka I, Lai P-H, Kaplan AD, et al. ECG biometric recognition: a comparative analysis. *IEEE Trans Inf Forensics Secur.* 2012;7(6):1812–1824. | 09 | M |
| S131 | Abadi M, Chu A, Goodfellow I, et al. Deep learning with differential privacy. *ACM CCS.* 2016. | 09 | M |
| S132 | McMahan HB, Moore E, Ramage D, Hampson S, Agüera y Arcas B. Communication-efficient learning of deep networks from decentralized data. *AISTATS.* 2017. | 09 | M |
| S133 | Bluetooth SIG. Bluetooth Core Specification (LE Secure Connections, v4.2+). | 09 | H |

---

## Source statistics

| Category | Count |
|---|---|
| A. Datasets & data resources | 22 |
| B. Clinical studies & landmark results | 13 |
| C. Signal processing & SQI | 19 |
| D. Models, compression & architectures | 17 |
| E. Runtimes, toolchains & hardware | 8 |
| F. Validation methodology & reporting | 10 |
| G. US regulatory | 19 |
| H. International regulation | 4 |
| I. Consensus standards | 13 |
| J. Security & privacy research | 8 |
| **Total** | **133** |

Status breakdown: H (checked) = 53 (incl. one H-repo/M-paper) · M (standard reference, re-check figures) = 75 · V or partly V (verify) = 5. The V items are S60, S86 (STARD-AI), S104, S106, S111 (timing) and part of S79.

## Maintenance protocol

This file is a **read-only reference input** for the agent team (`.claude/agents/`). Agents and skills cite it but never write to it or produce it as an output. They report any new sources in their own outputs, and a human maintainer applies the steps below.

1. **Adding a source:** append with the next free ID; never renumber. Fill **Cited in** and **Status**.
2. **Upgrading status:** M→H once a retrieved copy confirms the cited claim. Record the date in the commit message.
3. **Regulatory sources:** re-verify quarterly. FDA guidance pages carry "supersedes" notices, as with S96 and S99.
4. **Retractions and errata:** check Retraction Watch and the publisher before relying on a single-study figure in a submission.
5. **Licensing:** PhysioNet-credentialed datasets (MIMIC-*) need CITI training and a DUA. Never re-host them.
