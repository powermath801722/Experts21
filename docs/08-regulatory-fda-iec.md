# 08 — Regulatory Pathway: FDA SaMD/SiMD, PCCP, IEC 62304 / 60601 and related standards

> Not legal advice. Status checked against FDA/Federal Register sources as of Nov 2026. Agents must re-verify guidance versions before any submission.

---

## 1. Is it a device? Where is the boundary?
- **Device software function**: software that meets the FD&C Act §201(h) device definition. Firmware inside a wearable = **Software in a Medical Device (SiMD)**; a phone/cloud app analysing the waveform = **Software as a Medical Device (SaMD)** (IMDRF SaMD WG, N10/N12, 2013–2014: risk categorisation by significance of information × state of condition).
- **General wellness** (FDA guidance revised **Jan 6, 2026**): low-risk products for wellness without disease claims. Detecting/notifying arrhythmia/AF or deterioration is a **disease claim** → device.
- **Clinical Decision Support** (FDA CDS guidance, revised Jan 6 and **Jan 29, 2026**): software that processes/analyses a **physiological signal** (ECG/PPG waveform) is generally **not** Non-Device CDS under §520(o)(1)(E) criterion 1 → remains a device.
- Wellness HR without claims vs. "irregular rhythm notification" is the classic boundary example.

## 2. Classification & precedent pathways (US)
| Function | Regulation / product code (illustrative) | Pathway precedent |
|---|---|---|
| Arrhythmia detector and alarm (incl. ST) | 21 CFR **870.1025**, Class II (special controls) | 510(k) (bedside/telemetry monitors, ambulatory analysis) |
| OTC ECG software (e.g., watch single-lead AF classification) | 21 CFR **870.2345** (product code QDA) | De Novo DEN180044 (Apple ECG app, 2018) → 510(k)s since |
| OTC PPG analysis software for irregular rhythm notification | 21 CFR **870.2790** (product code QDB) | De Novo DEN180042 (Apple IRN, 2018) → 510(k)s (Fitbit, Samsung, etc.) |
| Pulse oximeter | 21 CFR 870.2700 (DQA) | 510(k); see Jan 2025 draft guidance on skin pigmentation |
| Hypotension prediction (ABP-based) | De Novo 2018 (Edwards Acumen HPI) [M] | Precedent for "predictive" hemodynamic indices |
| Medical Device Development Tool | — | Apple AF History feature qualified as an MDDT (2024) — first digital health tech qualified for use as a biomarker in clinical studies [M] |

Use the FDA "AI-Enabled Medical Devices" list and 510(k)/De Novo databases to find current predicates (the Alexandria `fda-gov` provider can query clearances and product codes programmatically).

## 3. FDA AI-specific framework

### 3.1 Predetermined Change Control Plan (PCCP) [H]
- Statutory basis: **FD&C Act §515C** (added by FDORA, Dec 29, 2022).
- **Final guidance**: "Marketing Submission Recommendations for a Predetermined Change Control Plan for Artificial Intelligence-Enabled Device Software Functions" — announced **Dec 4, 2024** (FR Doc. 2024-28361; webinar Jan 14, 2025). Applies to 510(k), De Novo, PMA.
- Three required components:
  1. **Description of Modifications** — specific, enumerated planned changes (e.g., retrain beat classifier on additional device data; adjust AF alarm threshold within range X; add support for new MCU with bit-exact runtime; quantization scheme change INT8→mixed INT8/INT4 on layers L3–L5).
  2. **Modification Protocol** — data management (sources, inclusion/exclusion, **sequestered test set**, patient-level separation, representativeness incl. skin-tone/age/sex), retraining practices, **performance evaluation with pre-specified acceptance criteria** (non-inferiority margins per class/subgroup, false alarms/day), update procedures (OTA, rollback, user communication), cybersecurity.
  3. **Impact Assessment** — benefits/risks of each modification, interactions between modifications, mitigation.
- Changes outside the authorised PCCP require a new submission. Labelling should describe the PCCP to users.
- Related: draft guidance for PCCPs for **all** device types (Aug 2024); **PCCP Guiding Principles** (FDA/Health Canada/MHRA, Oct 2023).

TinyML-specific PCCP content to include:
- On-target **bit-exact verification** step for each model update (TFLM/CMSIS-NN version pinned).
- Resource envelope limits (flash, arena, latency, energy/inference) as acceptance criteria — battery life is part of essential performance for continuous monitors.
- Calibration-set and quantization recipe versioning.
- Firmware OTA via signed images (links to cybersecurity).

### 3.2 AI lifecycle draft guidance
- "**Artificial Intelligence-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations**" — draft, Jan 7, 2025 [M]. Recommends content: device description, user interface, labelling (model card-like), risk assessment, data management (train/tune/test independence, demographics), model description, performance validation (subgroups), device performance monitoring, cybersecurity, public submission summary.
- **Good Machine Learning Practice (GMLP)** — 10 guiding principles (FDA/HC/MHRA, Oct 2021); **Transparency** principles for MLMDs (June 2024).

### 3.3 Software documentation
- "**Content of Premarket Submissions for Device Software Functions**" (final, June 2023): **Basic vs Enhanced** documentation level (Enhanced when failure could cause death/serious injury — likely for arrhythmia alarms in monitoring). Items: software description, risk management file, SRS, architecture, SDS, **SBOM/OTS**, development & maintenance practices (IEC 62304 conformance acceptable), unresolved anomalies, V&V, revision history.
- Off-the-Shelf software guidance (TFLM, CMSIS-NN, RTOS, BLE stack are OTS/SOUP).

### 3.4 Cybersecurity (see also `09-privacy-security-threat-model.md`)
- **FD&C Act §524B** "cyber devices" (FDORA 2022): device that includes software, can connect to the internet (directly or indirectly — BLE→phone→cloud qualifies in FDA's reading), and could be vulnerable. Requires: postmarket vulnerability monitoring plan, secure-by-design processes, patches, **SBOM**.
- Guidance "Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions" — final **June 27, 2025**, revised **Feb 2026** to align with QMSR [H].

### 3.5 Quality system
- **QMSR** (21 CFR 820 incorporating **ISO 13485:2016** by reference) **effective Feb 2, 2026**; FDA inspections now under Compliance Program 7382.850 (QSIT retired) [H]. Design controls → ISO 13485 §7.3; software validation §7.3.7; risk management §7.1 (→ ISO 14971).

## 4. Standards map
| Standard | Role for an ECG/PPG TinyML device |
|---|---|
| **IEC 62304:2006+A1:2015** | Software lifecycle; **safety classes A/B/C** (arrhythmia alarm in monitoring → typically **Class B or C** depending on hardware risk controls); SOUP management; unit/integration/system verification; maintenance & problem resolution. (2nd edition in development — track.) |
| IEC 82304-1 | Health software products (standalone SaMD/app) |
| **ISO 14971:2019** + ISO/TR 24971:2020 | Risk management; ML hazards: false negatives (missed VT/AF), false positives (alarm fatigue, unnecessary anticoagulation workup), drift, quantization degradation, SQI failure modes |
| AAMI TIR34971:2023 (BS/AAMI 34971) | Applying ISO 14971 to machine learning |
| **IEC 60601-1** (+ collateral -1-2 EMC, **-1-8 alarms**, **-1-11 home healthcare**) | Basic safety and essential performance |
| **IEC 60601-2-27** | ECG monitoring equipment (bedside/telemetry; HR accuracy, alarms, pacer handling) |
| **IEC 60601-2-47** | Ambulatory ECG systems (Holter/patch; arrhythmia analysis performance reporting) |
| IEC 60601-2-25 | Diagnostic electrocardiographs |
| ISO 80601-2-61 | Pulse oximeter equipment (SpO₂ accuracy ARMS, PR accuracy) |
| ANSI/AAMI **EC57** | Testing/reporting arrhythmia & ST algorithm performance (MITDB, AHA, NSTDB, etc.) |
| ANSI/AAMI EC13 (now superseded by IEC 60601-2-27 for many aspects) | Cardiac monitors legacy |
| IEC 62366-1 | Usability engineering (alarm response, patch application) |
| **IEC 81001-5-1** | Security activities in the health-software lifecycle (recognised by FDA) |
| AAMI TIR57 / **AAMI SW96:2023** | Security risk management for devices |
| IEC 62133-2, IEC 62368-1 (where applicable) | Battery / electrical safety |
| ISO 10993-1 | Biocompatibility of skin-contact patch/adhesive |
| ISO 81060-2, IEEE 1708 | BP measurement (if cuffless BP features) |

## 5. EU / international notes
- **EU MDR 2017/745 Annex VIII Rule 11**: software providing information for diagnostic/therapeutic decisions is ≥ Class IIa; monitoring of vital physiological parameters where variations could result in immediate danger → **Class IIb**.
- **EU AI Act** (Reg. 2024/1689): AI that is a safety component of / is an MDR device needing notified-body assessment is **high-risk**; obligations for Annex I products apply from **Aug 2, 2027** (subject to any "digital omnibus" adjustments — verify). Requires data governance, logging, transparency, human oversight, accuracy/robustness/cybersecurity documentation — largely overlaps with MDR technical documentation.
- MDCG 2019-11 (software qualification/classification), MDCG 2019-16 (cybersecurity).
- UK MHRA Software & AI as a Medical Device Change Programme; Health Canada MLMD guidance with PCCP concept.

## 6. Practical regulatory artefacts the agent team should produce
1. Intended use / indications for use statement (population, setting, user, alarm vs. notification vs. diagnosis).
2. Device & software classification rationale (FDA product code, IEC 62304 class, MDR class).
3. Risk management file with ML-specific hazard analysis (FMEA including quantization, SQI, lead-off, BLE loss).
4. Software development plan + SOUP list (TFLM commit, CMSIS-NN version, RTOS, BLE stack) + SBOM.
5. Data management plan (sources, splits by patient, demographics, sequestered test set governance).
6. Verification: bit-exact on-target tests, EC57 database tests, IEC 60601-2-27/-47 performance tests.
7. Clinical validation protocol (see `07`).
8. PCCP draft (Description of Modifications / Modification Protocol / Impact Assessment).
9. Cybersecurity documentation (threat model, SBOM, vulnerability management plan).
10. Labelling: performance by subgroup, limitations (motion, skin perfusion, pacemakers), coverage statement.

## Sources
- FDA, PCCP for AI-Enabled Device Software Functions, final guidance (Dec 2024): <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial>; Federal Register 2024-28361 <https://www.govinfo.gov/content/pkg/FR-2024-12-04/pdf/2024-28361.pdf>.
- FDA, AI-Enabled Device Software Functions: Lifecycle Management and Marketing Submission Recommendations, draft guidance (Jan 2025).
- FDA/HC/MHRA, Good Machine Learning Practice: Guiding Principles (2021); PCCP Guiding Principles (2023); Transparency for MLMDs (2024).
- FDA, Content of Premarket Submissions for Device Software Functions (June 2023).
- FDA, Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions (June 2025; rev. Feb 2026) <https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket>.
- FDA, Quality Management System Regulation (effective Feb 2, 2026) <https://www.fda.gov/medical-devices/postmarket-requirements-devices/quality-management-system-regulation-qmsr>.
- FDA, Clinical Decision Support Software guidance (Jan 29, 2026) <https://www.fda.gov/media/109618/download>; General Wellness: Policy for Low Risk Devices (Jan 6, 2026) <https://www.fda.gov/media/90652/download>.
- FDA De Novo decision summaries DEN180044 (ECG app) and DEN180042 (Irregular Rhythm Notification Feature).
- IMDRF SaMD WG, "Software as a Medical Device: Possible Framework for Risk Categorization and Corresponding Considerations," N12, 2014.
- IEC 62304:2006/AMD1:2015; ISO 14971:2019; IEC 60601-1, -1-8, -1-11, -2-27, -2-47; ISO 80601-2-61; IEC 81001-5-1:2021; AAMI SW96:2023; AAMI TIR34971:2023.
- Regulation (EU) 2017/745 (MDR) Annex VIII; Regulation (EU) 2024/1689 (AI Act).
