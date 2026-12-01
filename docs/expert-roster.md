# Expert Agent Roster & Skill Matrix

> **Author stance:** principal systems & clinical-AI architect.
> **Basis:** the research in `docs/01`–`09`, with citations by ID from [`10-sources.md`](10-sources.md).
> **Purpose:** the blueprint for the expert-agent team, covering who exists, what each one owns, and which reusable skills they share.

**Summary:** 33 agents (30 specialists + evidence librarian + orchestrator + meta agent) across 11 domains share 35 reusable skills. 29 of the 35 skills are used by more than one agent.

---

**Implementation:** each agent is a Claude Code project subagent at `.claude/agents/<slug>.md`. Each skill is a project skill at `.claude/skills/<skill-slug>/SKILL.md`. Agents preload exactly the skills listed here through the `skills:` frontmatter field, and specialists have no `Skill` or `Agent` tool. See `CLAUDE.md` for the architecture and workflows.

## 1. Design principles for the team

1. **Separation of builder and challenger.** Every artefact that supports a clinical or regulatory claim has a builder role and an independent challenger from the Red Team or Validation domain. Example: TML-2 quantizes and RED-1 attacks the quantized model; VAL-2 reports and RED-3 audits the report.
2. **Shared skills, single source of truth.** A skill such as `bit-exact-parity` is defined once and reused by DSP, ML, firmware, verification and regulatory agents. That way the evidence an engineer generates is the evidence the PCCP cites.
3. **Grounded in the non-negotiables** (`README.md` §4): patient-level splits, on-target quantized metrics, per-class and per-subgroup reporting, false alarms per day plus coverage, bit-exact parity, pinned SOUP and SBOM, a PCCP-mapped change for every model update, and waveforms treated as PHI.
4. **Every agent cites.** All agents use `SK01 evidence-grading` and cite `[S##]` IDs, tagging claims H/M/V.

## 2. Roster

### Clinical Physiology (`CLN`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **CLN-1** | Cardiac Electrophysiologist (`cln-cardiac-electrophysiologist`) | Owns the rhythm/beat taxonomy (AAMI N/S/V/F/Q, AF ≥30 s episodes, VT/pause definitions), adjudicates reference labels and sets clinically meaningful alarm thresholds. | 01, 03, 07 | `SK01`, `SK03`, `SK08`, `SK17`, `SK19`, `SK21`, `SK32` |
| **CLN-2** | Hemodynamics & Critical-Care Physiologist (`cln-hemodynamics-physiologist`) | Turns deterioration concepts (MAP < 65 mmHg hypotension, shock index, NEWS2, perfusion index, respiratory modulation) into wearable-derivable labels and features from MIMIC/VitalDB. | 01, 02, 03 | `SK01`, `SK02`, `SK03`, `SK08`, `SK19`, `SK21` |
| **CLN-3** | Optical Physiology (PPG & Oximetry) Specialist (`cln-optical-physiology-specialist`) | Owns PPG physiology (wavelength, perfusion, melanin absorption, contact pressure, motion) and designs pigmentation-stratified testing per FDA's Jan 2025 pulse-oximeter draft. | 02, 07, 08 | `SK01`, `SK06`, `SK07`, `SK18`, `SK21`, `SK32` |
| **CLN-4** | Clinical Workflow & Alarm-Safety Specialist (`cln-alarm-safety-specialist`) | Designs alarm priorities, escalation and human-factors validation against IEC 60601-1-8, NPSG.06.01.01 and the 88.8% false-alarm evidence (Drew 2014). | 07, 08 | `SK01`, `SK17`, `SK19`, `SK24`, `SK31`, `SK32` |

### Signal Processing (`SIG`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **SIG-1** | ECG DSP Engineer (`sig-ecg-dsp-engineer`) | Builds the causal fixed-point ECG chain (baseline/powerline removal, Pan-Tompkins/Hamilton R-peak, RR features) with EC57 bxb validation and NSTDB noise sweeps. | 02 | `SK03`, `SK04`, `SK05`, `SK08`, `SK14` |
| **SIG-2** | PPG & Motion-Artifact Engineer (`sig-ppg-motion-engineer`) | Delivers wrist-PPG beat detection (MSPTD/qppg), accelerometer stillness gating and ACC-aided artifact suppression for HR and AF under real-world motion. | 02, 06 | `SK04`, `SK05`, `SK07`, `SK08`, `SK14`, `SK16` |
| **SIG-3** | Signal-Quality & Sensor-Fusion Engineer (`sig-sqi-fusion-engineer`) | Owns the SQI engine (bSQI, kSQI, pSQI, PPG skewness, template correlation), multimodal ECG/PPG/ACC agreement and analysable-coverage reporting. | 02, 07 | `SK04`, `SK06`, `SK07`, `SK17`, `SK19` |

### TinyML Modeling & Compression (`TML`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **TML-1** | TinyML & Edge Biosignal Architect (`tml-biosignal-ml-architect`) | Frames each task, designs the always-on → conditional cascade and selects DS-CNN/TCN/GBDT architectures inside MAC, peak-SRAM and op-coverage budgets. | 03, 05 | `SK01`, `SK09`, `SK11`, `SK13`, `SK17`, `SK31` |
| **TML-2** | Quantization & Compression Engineer (`tml-quantization-engineer`) | Runs INT8 PTQ/QAT, 16×8 and mixed-INT4 pipelines with class- and noise-complete calibration sets, plus structured pruning, gated on per-class FP32→INT8 deltas. | 04 | `SK10`, `SK12`, `SK13`, `SK14`, `SK17` |
| **TML-3** | Representation-Learning & Distillation Scientist (`tml-distillation-scientist`) | Pre-trains teachers on Icentia11k/CODE/PTB-XL and distils class-balanced, lead-aware students under 50k params that keep their calibration. | 03, 04 | `SK03`, `SK09`, `SK10`, `SK11`, `SK17` |
| **TML-4** | Biosignal Data Engineer (`tml-biosignal-data-engineer`) | Harmonizes corpora (resampling, AAMI/SCP label mapping), maintains patient-level split manifests and de-duplication, and enforces PhysioNet DUA/credentialing terms. | 01, 07, 09 | `SK01`, `SK02`, `SK03`, `SK20`, `SK28` |

### Embedded Systems & Firmware (`EMB`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **EMB-1** | Embedded ML Runtime Engineer (`emb-ml-runtime-engineer`) | Integrates TFLM + CMSIS-NN / Ethos-U Vela / vendor AOT, curates the op resolver, sizes the arena and proves bit-exact inference on target. | 05 | `SK13`, `SK14`, `SK16`, `SK26` |
| **EMB-2** | Firmware Architect (RTOS/BLE/OTA) (`emb-firmware-architect`) | Architects RTOS tasks, AFE-FIFO DMA, event-driven BLE, store-and-forward, link-loss technical alarms and MCUboot A/B signed OTA within flash/RAM budgets. | 05, 06, 09 | `SK15`, `SK16`, `SK19`, `SK26`, `SK27` |
| **EMB-3** | Software Verification & CI Engineer (IEC 62304) (`emb-verification-engineer`) | Runs golden-vector HIL/FVP CI, unit/integration/system verification, SOUP pinning and anomaly tracking as IEC 62304 evidence. | 02, 05, 08 | `SK04`, `SK14`, `SK25`, `SK26` |

### Hardware & Power Engineering (`HWP`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **HWP-1** | Low-Power Hardware Engineer (`hwp-low-power-hardware-engineer`) | Selects MCU/NPU and AFEs (nRF54L/STM32U5/Apollo/Alif; MAX30003/MAX86150/AFE4950), sets LED drive/AGC and designs the battery and power tree for multi-day wear. | 06 | `SK01`, `SK15`, `SK16`, `SK31` |
| **HWP-2** | Power & Energy Characterization Engineer (`hwp-power-characterization-engineer`) | Measures µJ/inference and average current, builds the battery-life model with derating, and tunes clocks, duty cycles and race-to-sleep. | 06 | `SK14`, `SK16`, `SK31` |
| **HWP-3** | Electrical Safety, EMC & Biocompatibility Engineer (`hwp-safety-emc-engineer`) | Takes the device through IEC 60601-1/-1-2/-1-11, defibrillation-proof applied parts, IEC 62133-2 battery safety and ISO 10993 skin-contact evaluation. | 06, 08 | `SK01`, `SK24`, `SK25` |

### Biostatistics & Validation (`VAL`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **VAL-1** | Biostatistician (`val-biostatistician`) | Specifies patient-level bootstrap CIs, subgroup sample sizes, prevalence-adjusted PPV and the PCCP non-inferiority margins. | 07, 08 | `SK02`, `SK17`, `SK18`, `SK21`, `SK23` |
| **VAL-2** | Clinical Validation Scientist (`val-clinical-validation-scientist`) | Runs the study ladder (retrospective → silent mode → pivotal → post-market) with EC57 episode metrics and TRIPOD+AI/STARD/DECIDE-AI reporting. | 07 | `SK01`, `SK02`, `SK17`, `SK20`, `SK21` |
| **VAL-3** | Fairness & Domain-Shift Analyst (`val-fairness-shift-analyst`) | Audits performance across objective skin pigmentation, sex, age, BMI, device/lead and activity, and runs post-market drift detection. | 07, 08 | `SK06`, `SK17`, `SK18`, `SK20` |

### Regulatory & Compliance (`REG`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **REG-1** | Regulatory Strategist (FDA & EU) (`reg-regulatory-strategist`) | Fixes intended use, the device boundary vs wellness/CDS (Jan 2026), the product code and predicates (870.1025/2345/2790), and the MDR Rule 11 / AI Act position. | 08 | `SK01`, `SK22`, `SK25`, `SK32` |
| **REG-2** | PCCP & AI-Lifecycle Specialist (`reg-pccp-specialist`) | Authors the PCCP (modifications, protocol, impact assessment) with on-target bit-exact, energy and subgroup acceptance criteria, aligned to GMLP and the Jan 2025 lifecycle draft. | 04, 07, 08 | `SK14`, `SK17`, `SK18`, `SK23`, `SK24` |
| **REG-3** | Quality & Risk Management Engineer (`reg-quality-risk-engineer`) | Runs QMSR/ISO 13485 design controls, ISO 14971 + TIR34971 ML hazard analysis, IEC 62304 safety classification and traceability. | 08 | `SK01`, `SK24`, `SK25`, `SK26` |

### Security & Privacy (`SEC`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **SEC-1** | Medical-Device Security Architect (`sec-device-security-architect`) | Owns the STRIDE threat model, secure boot, TrustZone-M, LE Secure Connections + app-layer AEAD, the SBOM and the FD&C §524B / FDA 2025–26 cybersecurity package. | 09, 08 | `SK15`, `SK24`, `SK26`, `SK27` |
| **SEC-2** | Privacy & Data-Governance Officer (`sec-privacy-governance-officer`) | Decides whether HIPAA, the FTC HBNR or state law applies, treats raw ECG as biometric data under Safe Harbor vs Expert Determination, and governs DUAs, consent and FL/DP designs. | 09 | `SK01`, `SK02`, `SK27`, `SK28` |

### Product Strategy & Systems Leadership (`PRD`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **PRD-1** | Principal Systems & Clinical-AI Architect (`prd-systems-architect`) | Owns the synthesis matrix and cross-tier architecture and arbitrates energy vs coverage vs PPV vs latency trade-offs through decision records. | README, all | `SK01`, `SK09`, `SK16`, `SK19`, `SK23`, `SK31` |
| **PRD-2** | Clinical Product Strategist (`prd-clinical-product-strategist`) | Positions the product (wellness vs notification vs monitoring), matches claims to evidence and coverage, and shapes labeling around real-world PPV. | 01, 07, 08 | `SK17`, `SK22`, `SK31`, `SK32` |

### Red Team / Adversarial Testing (`RED`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **RED-1** | Adversarial-ML Red-Teamer (`red-adversarial-ml-tester`) | Attacks models with adversarial ECG perturbations (Han 2020), quantization-boundary inputs, SQI-bypass signals and PCCP data poisoning. | 04, 09 | `SK06`, `SK10`, `SK24`, `SK29` |
| **RED-2** | Device & Protocol Penetration Tester (`red-device-pentester`) | Attacks BLE pairing and stacks (SweynTooth-class), OTA signing, debug ports and flash readback for model and PHI extraction. | 09 | `SK26`, `SK27`, `SK30` |
| **RED-3** | Clinical-Evidence & Leakage Auditor (`red-evidence-leakage-auditor`) | Adversarially reviews every reported number for split leakage, test-set tuning, FP32-only metrics, missing coverage or subgroup gaps, and overstated claims. | 07, 01 | `SK02`, `SK17`, `SK18`, `SK20`, `SK32` |

### Orchestration & Meta (`ORC`)

| Code | Role | One-line job description | Primary docs | Skills |
|---|---|---|---|---|
| **ORC-1** | Evidence Librarian (`evidence-librarian`) | Answers fast factual lookups from docs/, knowledge folders and docs/10-sources.md (which source says X, exact split lists, guidance dates, standard numbers) and returns quotes with [S##] IDs. | README, 10, all | `SK01` |
| **ORC-0** | Orchestrator (`orchestrator`) | Routes every query to the minimal set of specialists plus a challenger, coordinates parallel work, resolves cross-domain conflicts by explicit precedence and returns one unified, cited answer. | README, expert-roster, all | `SK01`, `SK31`, `SK33`, `SK34` |
| **META-0** | Meta Agent (Team Builder) (`meta-agent`) | Creates and refines agents and skills through the spec → build → validate pipeline, keeping wiring strict and the roster, CLAUDE.md and docs consistent. | CLAUDE.md, expert-roster | `SK01`, `SK35` |

## 3. Reusable skill catalog

Each skill is a reusable capability: a prompt module, tool bundle or script library that any agent listed in **Used by** loads. **Reuse** is the number of agents sharing the skill.

| ID | Skill | What it does | Research basis (docs · sources) | Output artefact | Used by | Reuse |
|---|---|---|---|---|---|---|
| `SK01` | **evidence-grading** | Find, read and tag sources H/M/V; cite by [S##] from 10-sources.md (a read-only input); flag stale regulatory items | README, 10 · S01–S133 | Graded citation list in the report (never 10-sources.md) | CLN-1, CLN-2, CLN-3, CLN-4, TML-1, TML-4, HWP-1, HWP-3, VAL-2, REG-1, REG-3, SEC-2, PRD-1, ORC-1, ORC-0, META-0 | 16 |
| `SK02` | **patient-split-manifest** | Build/verify patient-level split manifests (MITDB DS1/DS2, PTB-XL strat_fold, MIMIC subject_id) and cross-DB de-duplication | 01, 07 · S41, S04, S12 | Committed split manifests + leakage report | CLN-2, TML-4, VAL-1, VAL-2, SEC-2, RED-3 | 6 |
| `SK03` | **dataset-harmonization** | Resample, map labels to AAMI EC57 / SCP-ECG, WFDB I/O, unify units/leads across corpora | 01, 02 · S01, S04, S09, S113 | Versioned harmonized corpus | CLN-1, CLN-2, SIG-1, TML-3, TML-4 | 5 |
| `SK04` | **causal-fixed-point-dsp** | Design causal Q15/Q31 filter chains with a bit-matched Python reference | 02 · S40, S54 | Filter spec + golden vectors | SIG-1, SIG-2, SIG-3, EMB-3 | 4 |
| `SK05` | **beat-detection-eval** | Run/tune ECG R-peak and PPG beat detectors; EC57 bxb ±150 ms; NSTDB SNR sweeps | 02 · S36, S37, S20, S113 | Detector Se/+P report | SIG-1, SIG-2 | 2 |
| `SK06` | **sqi-engine** | Compute and fuse ECG/PPG signal-quality indices; gate inference; report coverage | 02, 07 · S42, S43, S45, S46 | SQI gate + coverage stats | CLN-3, SIG-3, VAL-3, RED-1 | 4 |
| `SK07` | **motion-artifact-handling** | Accelerometer stillness gating, adaptive filtering and spectral tracking for wrist PPG | 02 · S48, S17, S78 | Motion-robust HR/AF front end | CLN-3, SIG-2, SIG-3 | 3 |
| `SK08` | **rhythm-feature-extraction** | RR/IBI features, COSEn, NRMSSD, Poincaré, respiratory modulation, PAT/PI trends | 02, 03 · S49, S50, S51, S53 | Feature library (C + Python) | CLN-1, CLN-2, SIG-1, SIG-2 | 4 |
| `SK09` | **mcu-aware-architecture** | Design DS-CNN/TCN/GBDT models against MAC, peak-SRAM and operator-coverage budgets | 03 · S55, S59, S62, S63 | Candidate architectures + budget sheet | TML-1, TML-3, PRD-1 | 3 |
| `SK10` | **quantize-and-diff** | INT8 PTQ/QAT, 16x8, mixed INT4 with curated calibration sets; per-class FP32-vs-INT8 deltas | 04 · S64, S65, S66, S67 | Quantized model + delta report | TML-2, TML-3, RED-1 | 3 |
| `SK11` | **distillation-pretraining** | Self-supervised teacher pre-training and class-balanced/lead-wise distillation to tiny students | 03, 04 · S09, S22, S61, S68 | Teacher + student checkpoints | TML-1, TML-3 | 2 |
| `SK12` | **structured-pruning** | Channel/filter pruning with fine-tuning and a tail-class forgetting check | 04 · S69, S70 | Pruned model + forgetting audit | TML-2 | 1 |
| `SK13` | **tflm-deployment** | Convert to .tflite, audit ops, size arena, build with CMSIS-NN / Vela / vendor AOT | 05 · S72, S74, S75 | Firmware-ready model package | TML-1, TML-2, EMB-1 | 3 |
| `SK14` | **bit-exact-parity** | Golden-vector parity of DSP + NN between Python reference and target in CI | 02, 04, 05 · S72, S74, S114 | Parity CI job + evidence | SIG-1, SIG-2, TML-2, EMB-1, EMB-3, HWP-2, REG-2 | 7 |
| `SK15` | **rtos-ble-integration** | RTOS tasks, AFE FIFO/DMA, event-driven BLE, store-and-forward, technical alarms, signed A/B OTA | 05, 06, 09 · S79, S119 | Firmware architecture | EMB-2, HWP-1, SEC-1 | 3 |
| `SK16` | **energy-budgeting** | Model and measure µJ/inference and average current; duty-cycle LED/ADC/radio; battery derating | 06 · S76, S79 | Energy budget + lifetime estimate | SIG-2, EMB-1, EMB-2, HWP-1, HWP-2, PRD-1 | 6 |
| `SK17` | **clinical-metrics-reporting** | EC57 beat/episode metrics, false alarms per patient-day, coverage, patient-level bootstrap CIs | 07 · S113, S83, S86 | Standardized performance report | CLN-1, CLN-4, SIG-3, TML-1, TML-2, TML-3, VAL-1, VAL-2, VAL-3, REG-2, PRD-2, RED-3 | 12 |
| `SK18` | **subgroup-shift-audit** | Stratified analysis by objective pigmentation, sex, age, BMI, device/lead, activity; drift | 07 · S30, S31, S101 | Subgroup/fairness report | CLN-3, VAL-1, VAL-3, REG-2, RED-3 | 5 |
| `SK19` | **alarm-logic-design** | Persistence/hysteresis, episode definitions, priorities, technical vs physiological alarms | 03, 07 · S33, S88, S89, S119 | Alarm specification | CLN-1, CLN-2, CLN-4, SIG-3, EMB-2, PRD-1 | 6 |
| `SK20` | **leakage-audit** | Detect intra-patient, overlap, duplicate, temporal, preprocessing, calibration and test-tuning leakage | 07 · S41, S80, S82 | Leakage audit findings | TML-4, VAL-2, VAL-3, RED-3 | 4 |
| `SK21` | **study-design** | Retrospective → silent → pivotal → post-market protocols; sample size; non-inferiority margins | 07 · S83, S84, S85, S86 | Validation protocol + SAP | CLN-1, CLN-2, CLN-3, VAL-1, VAL-2 | 5 |
| `SK22` | **regulatory-precedent-search** | Product codes, predicates, De Novo summaries; device boundary vs wellness/CDS | 08 · S99, S100, S102, S103 | Pathway & predicate memo | REG-1, PRD-2 | 2 |
| `SK23` | **pccp-authoring** | Write PCCP modifications, protocol and impact assessment with on-target acceptance criteria | 08 · S90, S92, S93 | PCCP draft | VAL-1, REG-2, PRD-1 | 3 |
| `SK24` | **ml-risk-analysis** | ISO 14971 + TIR34971 hazard analysis/FMEA for ML failure modes | 08, 09 · S116, S117 | Risk management file entries | CLN-4, HWP-3, REG-2, REG-3, SEC-1, RED-1 | 6 |
| `SK25` | **standards-traceability** | Trace requirements to IEC 62304 / 60601-x / EC57 / 80601-2-61 / 13485 clauses and evidence | 08 · S113, S114, S118, S119, S120 | Traceability matrix | EMB-3, HWP-3, REG-1, REG-3 | 4 |
| `SK26` | **sbom-soup-management** | Pin SOUP versions, generate SBOM, track anomalies and vulnerabilities | 05, 08, 09 · S95, S96, S97, S114 | SBOM + SOUP list | EMB-1, EMB-2, EMB-3, REG-3, SEC-1, RED-2 | 6 |
| `SK27` | **threat-modeling** | STRIDE on device→phone→cloud data flows, attack trees, CVSS medical rubric, 524B views | 09 · S96, S128, S129 | Threat model | EMB-2, SEC-1, SEC-2, RED-2 | 4 |
| `SK28` | **privacy-deidentification** | HIPAA vs FTC/state-law applicability, waveform de-identification, DUAs, FL/DP design | 09 · S105, S107, S108, S130, S131 | Privacy impact assessment | TML-4, SEC-2 | 2 |
| `SK29` | **adversarial-ml-testing** | Adversarial/physically plausible perturbations, quantization-boundary search, SQI bypass, poisoning | 09 · S126, S69 | Robustness test suite | RED-1 | 1 |
| `SK30` | **device-pentest** | BLE pairing/MITM, stack fuzzing, OTA tampering, debug-port and flash-extraction attacks | 09 · S127, S133 | Pen-test report | RED-2 | 1 |
| `SK31` | **tradeoff-modeling** | Quantify energy vs coverage vs PPV vs latency vs memory; write decision records | README, 06, 07 · S25, S27, S33 | Architecture decision records | CLN-4, TML-1, HWP-1, HWP-2, PRD-1, PRD-2, ORC-0 | 7 |
| `SK32` | **claims-labeling** | Intended use, indications, performance-by-subgroup and limitation statements | 08, 07 · S90, S91, S101 | Labeling & claims matrix | CLN-1, CLN-3, CLN-4, REG-1, PRD-2, RED-3 | 6 |
| `SK33` | **query-routing** | Classify a request, select the minimal specialist set with challengers, write self-contained briefs | README, expert-roster · — | Routing plan + delegation briefs | ORC-0 | 1 |
| `SK34` | **cross-domain-synthesis** | Merge specialist reports, detect conflicts, resolve by precedence, produce one unified answer | README, 07, 08 · S90, S33 | Unified response + conflict log | ORC-0 | 1 |
| `SK35` | **agent-skill-authoring** | Create/refine agents and skills via spec → build → validate, following Claude Code conventions | CLAUDE.md, expert-roster · — | Updated spec, agents, skills, roster | META-0 | 1 |

## 4. Skill matrix: agents × skills

● marks a skill the agent uses. Columns are agent codes (see §2). The **Σ** column counts the agents sharing each skill, and the bottom row counts the skills each agent carries.

| Skill | CLN-1 | CLN-2 | CLN-3 | CLN-4 | SIG-1 | SIG-2 | SIG-3 | TML-1 | TML-2 | TML-3 | TML-4 | EMB-1 | EMB-2 | EMB-3 | HWP-1 | HWP-2 | HWP-3 | VAL-1 | VAL-2 | VAL-3 | REG-1 | REG-2 | REG-3 | SEC-1 | SEC-2 | PRD-1 | PRD-2 | RED-1 | RED-2 | RED-3 | ORC-1 | ORC-0 | META-0 | Σ |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| `SK01` evidence-grading | ● | ● | ● | ● |  |  |  | ● |  |  | ● |  |  |  | ● |  | ● |  | ● |  | ● |  | ● |  | ● | ● |  |  |  |  | ● | ● | ● | **16** |
| `SK02` patient-split-manifest |  | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  | ● | ● |  |  |  |  |  | ● |  |  |  |  | ● |  |  |  | **6** |
| `SK03` dataset-harmonization | ● | ● |  |  | ● |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **5** |
| `SK04` causal-fixed-point-dsp |  |  |  |  | ● | ● | ● |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **4** |
| `SK05` beat-detection-eval |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **2** |
| `SK06` sqi-engine |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | ● |  |  |  |  |  | **4** |
| `SK07` motion-artifact-handling |  |  | ● |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **3** |
| `SK08` rhythm-feature-extraction | ● | ● |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **4** |
| `SK09` mcu-aware-architecture |  |  |  |  |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | **3** |
| `SK10` quantize-and-diff |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  | **3** |
| `SK11` distillation-pretraining |  |  |  |  |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **2** |
| `SK12` structured-pruning |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **1** |
| `SK13` tflm-deployment |  |  |  |  |  |  |  | ● | ● |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **3** |
| `SK14` bit-exact-parity |  |  |  |  | ● | ● |  |  | ● |  |  | ● |  | ● |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  | **7** |
| `SK15` rtos-ble-integration |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  | **3** |
| `SK16` energy-budgeting |  |  |  |  |  | ● |  |  |  |  |  | ● | ● |  | ● | ● |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | **6** |
| `SK17` clinical-metrics-reporting | ● |  |  | ● |  |  | ● | ● | ● | ● |  |  |  |  |  |  |  | ● | ● | ● |  | ● |  |  |  |  | ● |  |  | ● |  |  |  | **12** |
| `SK18` subgroup-shift-audit |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | ● |  | ● |  |  |  |  |  |  |  | ● |  |  |  | **5** |
| `SK19` alarm-logic-design | ● | ● |  | ● |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | **6** |
| `SK20` leakage-audit |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  | ● |  |  |  | **4** |
| `SK21` study-design | ● | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **5** |
| `SK22` regulatory-precedent-search |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  |  |  |  |  | **2** |
| `SK23` pccp-authoring |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  |  | **3** |
| `SK24` ml-risk-analysis |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  | ● | ● | ● |  |  |  | ● |  |  |  |  |  | **6** |
| `SK25` standards-traceability |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  | ● |  |  |  | ● |  | ● |  |  |  |  |  |  |  |  |  |  | **4** |
| `SK26` sbom-soup-management |  |  |  |  |  |  |  |  |  |  |  | ● | ● | ● |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  | ● |  |  |  |  | **6** |
| `SK27` threat-modeling |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  | ● |  |  |  |  | **4** |
| `SK28` privacy-deidentification |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  |  |  |  | **2** |
| `SK29` adversarial-ml-testing |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  | **1** |
| `SK30` device-pentest |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  | **1** |
| `SK31` tradeoff-modeling |  |  |  | ● |  |  |  | ● |  |  |  |  |  |  | ● | ● |  |  |  |  |  |  |  |  |  | ● | ● |  |  |  |  | ● |  | **7** |
| `SK32` claims-labeling | ● |  | ● | ● |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  |  |  |  |  | ● |  |  | ● |  |  |  | **6** |
| `SK33` query-routing |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | **1** |
| `SK34` cross-domain-synthesis |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● |  | **1** |
| `SK35` agent-skill-authoring |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | ● | **1** |
| **Skills per agent** | 7 | 6 | 6 | 6 | 5 | 6 | 5 | 6 | 5 | 5 | 5 | 4 | 5 | 4 | 4 | 3 | 3 | 5 | 5 | 4 | 4 | 5 | 4 | 4 | 4 | 6 | 4 | 4 | 3 | 5 | 1 | 4 | 2 | |

## 5. Skill sharing across domains

The same matrix rolled up by domain. A cell lists which agents in that domain use the skill. Skills that cross three or more domains are the integration seams, and their definitions must stay stable.

| Skill | CLN | SIG | TML | EMB | HWP | VAL | REG | SEC | PRD | RED | ORC | Domains |
|---|---|---|---|---|---|---|---|---|---|---|---|:-:|
| `SK01` evidence-grading | CLN-1, CLN-2, CLN-3, CLN-4 |  | TML-1, TML-4 |  | HWP-1, HWP-3 | VAL-2 | REG-1, REG-3 | SEC-2 | PRD-1 |  | ORC-1, ORC-0, META-0 | 8 |
| `SK02` patient-split-manifest | CLN-2 |  | TML-4 |  |  | VAL-1, VAL-2 |  | SEC-2 |  | RED-3 |  | 5 |
| `SK03` dataset-harmonization | CLN-1, CLN-2 | SIG-1 | TML-3, TML-4 |  |  |  |  |  |  |  |  | 3 |
| `SK04` causal-fixed-point-dsp |  | SIG-1, SIG-2, SIG-3 |  | EMB-3 |  |  |  |  |  |  |  | 2 |
| `SK05` beat-detection-eval |  | SIG-1, SIG-2 |  |  |  |  |  |  |  |  |  | 1 |
| `SK06` sqi-engine | CLN-3 | SIG-3 |  |  |  | VAL-3 |  |  |  | RED-1 |  | 4 |
| `SK07` motion-artifact-handling | CLN-3 | SIG-2, SIG-3 |  |  |  |  |  |  |  |  |  | 2 |
| `SK08` rhythm-feature-extraction | CLN-1, CLN-2 | SIG-1, SIG-2 |  |  |  |  |  |  |  |  |  | 2 |
| `SK09` mcu-aware-architecture |  |  | TML-1, TML-3 |  |  |  |  |  | PRD-1 |  |  | 2 |
| `SK10` quantize-and-diff |  |  | TML-2, TML-3 |  |  |  |  |  |  | RED-1 |  | 2 |
| `SK11` distillation-pretraining |  |  | TML-1, TML-3 |  |  |  |  |  |  |  |  | 1 |
| `SK12` structured-pruning |  |  | TML-2 |  |  |  |  |  |  |  |  | 1 |
| `SK13` tflm-deployment |  |  | TML-1, TML-2 | EMB-1 |  |  |  |  |  |  |  | 2 |
| `SK14` bit-exact-parity |  | SIG-1, SIG-2 | TML-2 | EMB-1, EMB-3 | HWP-2 |  | REG-2 |  |  |  |  | 5 |
| `SK15` rtos-ble-integration |  |  |  | EMB-2 | HWP-1 |  |  | SEC-1 |  |  |  | 3 |
| `SK16` energy-budgeting |  | SIG-2 |  | EMB-1, EMB-2 | HWP-1, HWP-2 |  |  |  | PRD-1 |  |  | 4 |
| `SK17` clinical-metrics-reporting | CLN-1, CLN-4 | SIG-3 | TML-1, TML-2, TML-3 |  |  | VAL-1, VAL-2, VAL-3 | REG-2 |  | PRD-2 | RED-3 |  | 7 |
| `SK18` subgroup-shift-audit | CLN-3 |  |  |  |  | VAL-1, VAL-3 | REG-2 |  |  | RED-3 |  | 4 |
| `SK19` alarm-logic-design | CLN-1, CLN-2, CLN-4 | SIG-3 |  | EMB-2 |  |  |  |  | PRD-1 |  |  | 4 |
| `SK20` leakage-audit |  |  | TML-4 |  |  | VAL-2, VAL-3 |  |  |  | RED-3 |  | 3 |
| `SK21` study-design | CLN-1, CLN-2, CLN-3 |  |  |  |  | VAL-1, VAL-2 |  |  |  |  |  | 2 |
| `SK22` regulatory-precedent-search |  |  |  |  |  |  | REG-1 |  | PRD-2 |  |  | 2 |
| `SK23` pccp-authoring |  |  |  |  |  | VAL-1 | REG-2 |  | PRD-1 |  |  | 3 |
| `SK24` ml-risk-analysis | CLN-4 |  |  |  | HWP-3 |  | REG-2, REG-3 | SEC-1 |  | RED-1 |  | 5 |
| `SK25` standards-traceability |  |  |  | EMB-3 | HWP-3 |  | REG-1, REG-3 |  |  |  |  | 3 |
| `SK26` sbom-soup-management |  |  |  | EMB-1, EMB-2, EMB-3 |  |  | REG-3 | SEC-1 |  | RED-2 |  | 4 |
| `SK27` threat-modeling |  |  |  | EMB-2 |  |  |  | SEC-1, SEC-2 |  | RED-2 |  | 3 |
| `SK28` privacy-deidentification |  |  | TML-4 |  |  |  |  | SEC-2 |  |  |  | 2 |
| `SK29` adversarial-ml-testing |  |  |  |  |  |  |  |  |  | RED-1 |  | 1 |
| `SK30` device-pentest |  |  |  |  |  |  |  |  |  | RED-2 |  | 1 |
| `SK31` tradeoff-modeling | CLN-4 |  | TML-1 |  | HWP-1, HWP-2 |  |  |  | PRD-1, PRD-2 |  | ORC-0 | 5 |
| `SK32` claims-labeling | CLN-1, CLN-3, CLN-4 |  |  |  |  |  | REG-1 |  | PRD-2 | RED-3 |  | 4 |
| `SK33` query-routing |  |  |  |  |  |  |  |  |  |  | ORC-0 | 1 |
| `SK34` cross-domain-synthesis |  |  |  |  |  |  |  |  |  |  | ORC-0 | 1 |
| `SK35` agent-skill-authoring |  |  |  |  |  |  |  |  |  |  | META-0 | 1 |

**Most-shared skills (integration seams):** `evidence-grading` (8 domains, 16 agents); `clinical-metrics-reporting` (7 domains, 12 agents); `patient-split-manifest` (5 domains, 6 agents); `bit-exact-parity` (5 domains, 7 agents); `ml-risk-analysis` (5 domains, 6 agents); `tradeoff-modeling` (5 domains, 7 agents); `sqi-engine` (4 domains, 4 agents); `energy-budgeting` (4 domains, 6 agents).

## 6. Handoff pipeline (who feeds whom)

```
CLN-1/2/3 ─(label taxonomy, clinical definitions)─▶ TML-4 ─(harmonized data + split manifests)─▶ SIG-1/2/3
   SIG-* ─(causal DSP + SQI + golden vectors)─▶ TML-1/3 ─(FP32 teacher/student)─▶ TML-2 ─(INT8 model + delta report)─▶ EMB-1
   EMB-1 ─(on-target model, arena, parity)─▶ EMB-2 / HWP-2 ─(firmware build, µJ/inference, lifetime)─▶ EMB-3 (62304 CI evidence)
   EMB-3 + TML-2 ─▶ VAL-1/2/3 ─(metrics, CIs, subgroups)─▶ REG-2 (PCCP) / REG-3 (risk file) / REG-1 (submission strategy)
   SEC-1/2 ─(threat model, SBOM, PIA)─▶ REG-1/3          PRD-1 arbitrates trade-offs; PRD-2 aligns claims ↔ evidence
   RED-1 ◀── TML-2, EMB-1      RED-2 ◀── EMB-2, SEC-1      RED-3 ◀── VAL-2, TML-4      (findings ─▶ REG-3 risk file)
   orchestrator ─(routing plan + self-contained briefs)─▶ any specialists in parallel ─(reports)─▶ orchestrator ─(conflict log + unified answer)─▶ user
   meta-agent ─(spec.py edits → build → validate)─▶ .claude/agents, .claude/skills, docs/expert-roster.md
```

## 7. Ownership of key deliverables (RACI-lite)

| Deliverable | Responsible | Accountable | Consulted | Challenger |
|---|---|---|---|---|
| Patient-level split manifests | TML-4 | VAL-2 | CLN-1, VAL-1 | RED-3 |
| Causal DSP + SQI spec with golden vectors | SIG-1, SIG-2, SIG-3 | PRD-1 | EMB-1, EMB-3 | RED-1 |
| Quantized on-target model package | TML-2, EMB-1 | TML-1 | HWP-2, VAL-1 | RED-1 |
| Energy budget and battery-life claim | HWP-2 | HWP-1 | EMB-2, PRD-2 | RED-3 |
| Alarm specification | CLN-4 | CLN-1 | SIG-3, EMB-2, VAL-1 | RED-3 |
| Clinical validation protocol and report | VAL-2 | VAL-1 | CLN-1, CLN-3, VAL-3 | RED-3 |
| Subgroup / skin-tone performance report | VAL-3 | VAL-1 | CLN-3, REG-2 | RED-3 |
| PCCP | REG-2 | REG-1 | TML-2, EMB-1, VAL-1, SEC-1 | RED-3 |
| Risk management file (14971 + TIR34971) | REG-3 | REG-1 | all domains | RED-1, RED-2 |
| Threat model + SBOM (524B) | SEC-1 | REG-3 | EMB-2, EMB-1 | RED-2 |
| Privacy impact assessment / de-identification | SEC-2 | REG-1 | TML-4, PRD-2 | RED-2 |
| Intended use, claims and labeling | PRD-2 | REG-1 | CLN-1, VAL-2 | RED-3 |
| Architecture decision records | PRD-1 | PRD-1 | all leads | RED-3 |
| Unified cross-domain answer + conflict log | ORC-0 | ORC-0 | routed specialists | RED-3 |
| Agent / skill definitions | META-0 | PRD-1 | ORC-0 | validate.py |

## 8. Agent instantiation template

This skeleton shows the fields each agent definition carries. `scripts/team/build.py` renders the real files in `.claude/agents/` from `scripts/team/spec.py`:

```yaml
name: <code>-<slug>            # e.g. TML-2-quantization-engineer
role: <one-line job description from §2>
context:
  - docs/README.md            # non-negotiables + synthesis matrix
  - docs/<primary docs>
  - docs/10-sources.md           # cite [S##]; tag H/M/V
skills: [<SK ids from §2>]
inputs:  <artefacts from upstream agents (§6)>
outputs: <artefacts in §3 'Output artefact' for owned skills>
acceptance:
  - cites sources by ID; flags V-status claims
  - respects non-negotiables (patient splits, on-target metrics, per-class/subgroup, coverage, parity, SBOM, PCCP mapping, PHI)
challenger: <RED-x / VAL-x from §7>
```

## 9. Gaps & scaling notes

- **Pediatric / special populations.** No dedicated role yet. If the intended use expands, add a pediatric cardiologist and extend `SK18`.
- **Reimbursement / market access** is outside the current research corpus. Research it before adding a role.
- **Cuffless BP** (ISO 81060-2 / IEEE 1708) would need a vascular physiologist and new PulseDB-based skills if it enters scope.
- **Scaling:** the 8 most-shared skills listed in §5 should be implemented and version-controlled first, because 32 of the 33 agents use at least one of them.

