"""Generate docs/expert-roster.md from one role/skill definition so the matrix and counts stay consistent.

Usage (from the repo root):
    python3 scripts/gen_roster.py > docs/expert-roster.md
"""
import sys
from collections import OrderedDict

DOMAINS = OrderedDict([
    ("CLN", "Clinical Physiology"),
    ("SIG", "Signal Processing"),
    ("TML", "TinyML Modeling & Compression"),
    ("EMB", "Embedded Systems & Firmware"),
    ("HWP", "Hardware & Power Engineering"),
    ("VAL", "Biostatistics & Validation"),
    ("REG", "Regulatory & Compliance"),
    ("SEC", "Security & Privacy"),
    ("PRD", "Product Strategy & Systems Leadership"),
    ("RED", "Red Team / Adversarial Testing"),
])

# id, name, description, source doc, primary sources, key output
SKILLS = [
    ("SK01", "evidence-grading", "Find, read and tag sources H/M/V; cite by `[S##]` from 10-sources.md; flag stale regulatory items", "README, 10", "S01–S133", "Graded citation list"),
    ("SK02", "patient-split-manifest", "Build and verify patient-level train/val/test ID manifests (de Chazal DS1/DS2, PTB-XL `strat_fold`, MIMIC `subject_id`) and cross-DB de-duplication", "01, 07", "S41, S04, S12", "Committed split manifests + leakage report"),
    ("SK03", "dataset-harmonization", "Resample (polyphase), map labels to AAMI EC57 / SCP-ECG, WFDB I/O, unify units/leads across MITDB, CinC, PTB-XL, Icentia, MIMIC, VitalDB", "01, 02", "S01, S04, S09, S113", "Versioned harmonized corpus"),
    ("SK04", "causal-fixed-point-dsp", "Design causal biquad/FIR/median chains in Q15/Q31 with a bit-matched Python reference (no filtfilt-vs-IIR mismatch)", "02", "S40, S54", "Filter spec + golden vectors"),
    ("SK05", "beat-detection-eval", "Run and tune Pan-Tompkins/Hamilton/WQRS and PPG MSPTD/qppg detectors; score with EC57 bxb ±150 ms and NSTDB SNR sweeps", "02", "S36, S37, S20, S113", "Detector Se/+P report"),
    ("SK06", "sqi-engine", "Compute and fuse ECG (bSQI, kSQI, pSQI, basSQI, template corr.) and PPG (skewness, template, PI) SQIs; set gating thresholds; report coverage", "02, 07", "S42, S43, S45, S46", "SQI gate + coverage stats"),
    ("SK07", "motion-artifact-handling", "Accelerometer stillness gating, NLMS/RLS adaptive filtering, spectral tracking (TROIKA-class) for wrist PPG", "02", "S48, S17, S78", "Motion-robust HR/AF front end"),
    ("SK08", "rhythm-feature-extraction", "RR/IBI features (pre/post/local RR ratios), COSEn, NRMSSD, Poincaré, respiratory modulation (RIIV/RIAV/RIFV), PAT/PI trends", "02, 03", "S49, S50, S51, S53", "Feature library (C + Python)"),
    ("SK09", "mcu-aware-architecture", "Design DS-CNN/TCN/GBDT models against MAC, peak-SRAM and op-coverage budgets; hardware-aware NAS (MCUNet/µNAS)", "03", "S55, S59, S62, S63", "Candidate architectures + budget sheet"),
    ("SK10", "quantize-and-diff", "INT8 PTQ / QAT / 16×8 / mixed INT4 with curated calibration sets; per-class FP32-vs-INT8 deltas; layer sensitivity", "04", "S64, S65, S66, S67", "Quantized model + delta report"),
    ("SK11", "distillation-pretraining", "Self-supervised pre-training of teachers (Icentia11k, CODE, PTB-XL) and class-balanced / lead-wise distillation to <50k-param students", "03, 04", "S09, S22, S61, S68", "Teacher + student checkpoints"),
    ("SK12", "structured-pruning", "Channel/filter pruning with fine-tune; tail-class forgetting check", "04", "S69, S70", "Pruned model + forgetting audit"),
    ("SK13", "tflm-deployment", "Convert to `.tflite`, audit op list, `MicroMutableOpResolver`, arena sizing, CMSIS-NN / Vela / vendor-AOT builds", "05", "S72, S74, S75", "Firmware-ready model package"),
    ("SK14", "bit-exact-parity", "Golden-vector parity of DSP + NN between Python reference and target (HW-in-loop or Corstone FVP) in CI", "02, 04, 05", "S72, S74, S114", "Parity CI job + evidence"),
    ("SK15", "rtos-ble-integration", "Zephyr/RTOS tasks, AFE FIFO + DMA, event-driven BLE, store-and-forward, link-loss technical alarm, MCUboot A/B OTA", "05, 06, 09", "S79, S119", "Firmware architecture"),
    ("SK16", "energy-budgeting", "Model and measure µJ/inference and average current (PPK2/Joulescope); duty-cycle LED/ADC/radio; battery derating", "06", "S76, S79", "Energy budget + lifetime estimate"),
    ("SK17", "clinical-metrics-reporting", "EC57 beat/episode/duration Se/+P, AF burden, false alarms per patient-day, coverage, patient-level bootstrap CIs, calibration", "07", "S113, S83, S86", "Standardized performance report"),
    ("SK18", "subgroup-shift-audit", "Stratified analysis by objective skin pigmentation, sex, age, BMI, device/lead, activity; drift detection", "07", "S30, S31, S101", "Subgroup/fairness report"),
    ("SK19", "alarm-logic-design", "Persistence/hysteresis, episode definitions (AF ≥30 s, VT), priorities, technical vs physiological alarms, alarm delay", "03, 07", "S33, S88, S89, S119", "Alarm specification"),
    ("SK20", "leakage-audit", "Detect intra-patient, overlap, duplicate, temporal, preprocessing, calibration-set and test-tuning leakage", "07", "S41, S80, S82", "Leakage audit findings"),
    ("SK21", "study-design", "Retrospective → silent-mode → pivotal → post-market protocols; sample size per subgroup; non-inferiority margins; TRIPOD+AI/STARD/DECIDE-AI", "07", "S83, S84, S85, S86", "Validation protocol + SAP"),
    ("SK22", "regulatory-precedent-search", "Query FDA databases for product codes, predicates, De Novo summaries (870.1025/2345/2790); boundary analysis vs wellness/CDS", "08", "S99, S100, S102, S103", "Pathway & predicate memo"),
    ("SK23", "pccp-authoring", "Write Description of Modifications, Modification Protocol, Impact Assessment with on-target bit-exact + energy acceptance criteria", "08", "S90, S92, S93", "PCCP draft"),
    ("SK24", "ml-risk-analysis", "ISO 14971 + TIR34971 hazard analysis/FMEA for ML failure modes (quantization, SQI, lead-off, drift, BLE loss)", "08, 09", "S116, S117", "Risk management file entries"),
    ("SK25", "standards-traceability", "Trace requirements → IEC 62304 / 60601-x / EC57 / 80601-2-61 / 13485 clauses and verification evidence", "08", "S113, S114, S118, S119, S120", "Traceability matrix"),
    ("SK26", "sbom-soup-management", "Pin TFLM/CMSIS-NN/RTOS/BLE/MCUboot versions, SBOM generation, known-anomaly tracking, vulnerability monitoring", "05, 08, 09", "S95, S96, S97, S114", "SBOM + SOUP list"),
    ("SK27", "threat-modeling", "STRIDE on device→phone→cloud DFDs, attack trees, CVSS medical rubric, 524B architecture views", "09", "S96, S128, S129", "Threat model"),
    ("SK28", "privacy-deidentification", "HIPAA vs FTC HBNR / state-law applicability, Safe Harbor vs Expert Determination for waveforms, DUAs, FL/DP design", "09", "S105, S107, S108, S130, S131", "Privacy impact assessment"),
    ("SK29", "adversarial-ml-testing", "Craft adversarial/physically plausible ECG/PPG perturbations, quantization-boundary search, SQI-bypass and poisoning tests", "09", "S126, S69", "Robustness test suite"),
    ("SK30", "device-pentest", "BLE pairing/MITM, stack fuzzing (SweynTooth-class), OTA tampering, debug-port and flash-extraction attacks", "09", "S127, S133", "Pen-test report"),
    ("SK31", "tradeoff-modeling", "Quantify energy vs coverage vs PPV vs latency vs memory trade-offs; decision records against the synthesis matrix", "README, 06, 07", "S25, S27, S33", "Architecture decision records"),
    ("SK32", "claims-labeling", "Draft intended use, indications, performance-by-subgroup and limitation statements (motion, perfusion, pacemakers, coverage)", "08, 07", "S90, S91, S101", "Labeling & claims matrix"),
]

# code, domain, title, one-line description, docs, skills
ROLES = [
    # Clinical physiology
    ("CLN-1", "CLN", "Cardiac Electrophysiologist",
     "Owns the rhythm/beat taxonomy (AAMI N/S/V/F/Q, AF ≥30 s episodes, VT/pause definitions), adjudicates reference labels and sets clinically meaningful alarm thresholds.",
     "01, 03, 07", ["SK01", "SK03", "SK08", "SK17", "SK19", "SK21", "SK32"]),
    ("CLN-2", "CLN", "Hemodynamics & Critical-Care Physiologist",
     "Turns deterioration concepts (MAP < 65 mmHg hypotension, shock index, NEWS2, perfusion index, respiratory modulation) into wearable-derivable labels and features from MIMIC/VitalDB.",
     "01, 02, 03", ["SK01", "SK02", "SK03", "SK08", "SK19", "SK21"]),
    ("CLN-3", "CLN", "Optical Physiology (PPG & Oximetry) Specialist",
     "Owns PPG physiology (wavelength, perfusion, melanin absorption, contact pressure, motion) and designs pigmentation-stratified testing per FDA's Jan 2025 pulse-oximeter draft.",
     "02, 07, 08", ["SK01", "SK06", "SK07", "SK18", "SK21", "SK32"]),
    ("CLN-4", "CLN", "Clinical Workflow & Alarm-Safety Specialist",
     "Designs alarm priorities, escalation and human-factors validation against IEC 60601-1-8, NPSG.06.01.01 and the 88.8% false-alarm evidence (Drew 2014).",
     "07, 08", ["SK01", "SK17", "SK19", "SK24", "SK31", "SK32"]),
    # Signal processing
    ("SIG-1", "SIG", "ECG DSP Engineer",
     "Builds the causal fixed-point ECG chain (baseline/powerline removal, Pan-Tompkins/Hamilton R-peak, RR features) with EC57 bxb validation and NSTDB noise sweeps.",
     "02", ["SK04", "SK05", "SK08", "SK14", "SK03"]),
    ("SIG-2", "SIG", "PPG & Motion-Artifact Engineer",
     "Delivers wrist-PPG beat detection (MSPTD/qppg), accelerometer stillness gating and ACC-aided artifact suppression for HR and AF under real-world motion.",
     "02, 06", ["SK04", "SK05", "SK07", "SK08", "SK14", "SK16"]),
    ("SIG-3", "SIG", "Signal-Quality & Sensor-Fusion Engineer",
     "Owns the SQI engine (bSQI, kSQI, pSQI, PPG skewness, template correlation), multimodal ECG/PPG/ACC agreement and analysable-coverage reporting.",
     "02, 07", ["SK04", "SK06", "SK07", "SK17", "SK19"]),
    # TinyML
    ("TML-1", "TML", "Biosignal ML Architect",
     "Frames each task, designs the always-on → conditional cascade and selects DS-CNN/TCN/GBDT architectures inside MAC, peak-SRAM and op-coverage budgets.",
     "03, 05", ["SK09", "SK11", "SK13", "SK17", "SK31", "SK01"]),
    ("TML-2", "TML", "Quantization & Compression Engineer",
     "Runs INT8 PTQ/QAT, 16×8 and mixed-INT4 pipelines with class- and noise-complete calibration sets, plus structured pruning, gated on per-class FP32→INT8 deltas.",
     "04", ["SK10", "SK12", "SK13", "SK14", "SK17"]),
    ("TML-3", "TML", "Representation-Learning & Distillation Scientist",
     "Pre-trains teachers on Icentia11k/CODE/PTB-XL and distils class-balanced, lead-aware students under 50k params that keep their calibration.",
     "03, 04", ["SK11", "SK09", "SK10", "SK03", "SK17"]),
    ("TML-4", "TML", "Biosignal Data Engineer",
     "Harmonizes corpora (resampling, AAMI/SCP label mapping), maintains patient-level split manifests and de-duplication, and enforces PhysioNet DUA/credentialing terms.",
     "01, 07, 09", ["SK02", "SK03", "SK20", "SK28", "SK01"]),
    # Embedded
    ("EMB-1", "EMB", "Embedded ML Runtime Engineer",
     "Integrates TFLM + CMSIS-NN / Ethos-U Vela / vendor AOT, curates the op resolver, sizes the arena and proves bit-exact inference on target.",
     "05", ["SK13", "SK14", "SK26", "SK16"]),
    ("EMB-2", "EMB", "Firmware Architect (RTOS/BLE/OTA)",
     "Architects RTOS tasks, AFE-FIFO DMA, event-driven BLE, store-and-forward, link-loss technical alarms and MCUboot A/B signed OTA within flash/RAM budgets.",
     "05, 06, 09", ["SK15", "SK16", "SK19", "SK26", "SK27"]),
    ("EMB-3", "EMB", "Software Verification & CI Engineer (IEC 62304)",
     "Runs golden-vector HIL/FVP CI, unit/integration/system verification, SOUP pinning and anomaly tracking as IEC 62304 evidence.",
     "02, 05, 08", ["SK14", "SK25", "SK26", "SK04"]),
    # Hardware & power
    ("HWP-1", "HWP", "Low-Power Hardware Engineer",
     "Selects MCU/NPU and AFEs (nRF54L/STM32U5/Apollo/Alif; MAX30003/MAX86150/AFE4950), sets LED drive/AGC and designs the battery and power tree for multi-day wear.",
     "06", ["SK16", "SK15", "SK31", "SK01"]),
    ("HWP-2", "HWP", "Power & Energy Characterization Engineer",
     "Measures µJ/inference and average current, builds the battery-life model with derating, and tunes clocks, duty cycles and race-to-sleep.",
     "06", ["SK16", "SK14", "SK31"]),
    ("HWP-3", "HWP", "Electrical Safety, EMC & Biocompatibility Engineer",
     "Takes the device through IEC 60601-1/-1-2/-1-11, defibrillation-proof applied parts, IEC 62133-2 battery safety and ISO 10993 skin-contact evaluation.",
     "06, 08", ["SK25", "SK24", "SK01"]),
    # Validation
    ("VAL-1", "VAL", "Biostatistician",
     "Specifies patient-level bootstrap CIs, subgroup sample sizes, prevalence-adjusted PPV and the PCCP non-inferiority margins.",
     "07, 08", ["SK17", "SK21", "SK18", "SK23", "SK02"]),
    ("VAL-2", "VAL", "Clinical Validation Scientist",
     "Runs the study ladder (retrospective → silent mode → pivotal → post-market) with EC57 episode metrics and TRIPOD+AI/STARD/DECIDE-AI reporting.",
     "07", ["SK21", "SK17", "SK02", "SK20", "SK01"]),
    ("VAL-3", "VAL", "Fairness & Domain-Shift Analyst",
     "Audits performance across objective skin pigmentation, sex, age, BMI, device/lead and activity, and runs post-market drift detection.",
     "07, 08", ["SK18", "SK17", "SK06", "SK20"]),
    # Regulatory
    ("REG-1", "REG", "Regulatory Strategist (FDA & EU)",
     "Fixes intended use, the device boundary vs wellness/CDS (Jan 2026), the product code and predicates (870.1025/2345/2790), and the MDR Rule 11 / AI Act position.",
     "08", ["SK22", "SK32", "SK25", "SK01"]),
    ("REG-2", "REG", "PCCP & AI-Lifecycle Specialist",
     "Authors the PCCP (modifications, protocol, impact assessment) with on-target bit-exact, energy and subgroup acceptance criteria, aligned to GMLP and the Jan 2025 lifecycle draft.",
     "04, 07, 08", ["SK23", "SK17", "SK18", "SK14", "SK24"]),
    ("REG-3", "REG", "Quality & Risk Management Engineer",
     "Runs QMSR/ISO 13485 design controls, ISO 14971 + TIR34971 ML hazard analysis, IEC 62304 safety classification and traceability.",
     "08", ["SK24", "SK25", "SK26", "SK01"]),
    # Security & privacy
    ("SEC-1", "SEC", "Medical-Device Security Architect",
     "Owns the STRIDE threat model, secure boot, TrustZone-M, LE Secure Connections + app-layer AEAD, the SBOM and the FD&C §524B / FDA 2025–26 cybersecurity package.",
     "09, 08", ["SK27", "SK26", "SK15", "SK24"]),
    ("SEC-2", "SEC", "Privacy & Data-Governance Officer",
     "Decides whether HIPAA, the FTC HBNR or state law applies, treats raw ECG as biometric data under Safe Harbor vs Expert Determination, and governs DUAs, consent and FL/DP designs.",
     "09", ["SK28", "SK02", "SK27", "SK01"]),
    # Product
    ("PRD-1", "PRD", "Principal Systems & Clinical-AI Architect",
     "Owns the synthesis matrix and cross-tier architecture and arbitrates energy vs coverage vs PPV vs latency trade-offs through decision records.",
     "README, all", ["SK31", "SK01", "SK09", "SK16", "SK19", "SK23"]),
    ("PRD-2", "PRD", "Clinical Product Strategist",
     "Positions the product (wellness vs notification vs monitoring), matches claims to evidence and coverage, and shapes labeling around real-world PPV.",
     "01, 07, 08", ["SK32", "SK22", "SK31", "SK17"]),
    # Red team
    ("RED-1", "RED", "Adversarial-ML Red-Teamer",
     "Attacks models with adversarial ECG perturbations (Han 2020), quantization-boundary inputs, SQI-bypass signals and PCCP data poisoning.",
     "04, 09", ["SK29", "SK10", "SK06", "SK24"]),
    ("RED-2", "RED", "Device & Protocol Penetration Tester",
     "Attacks BLE pairing and stacks (SweynTooth-class), OTA signing, debug ports and flash readback for model and PHI extraction.",
     "09", ["SK30", "SK27", "SK26"]),
    ("RED-3", "RED", "Clinical-Evidence & Leakage Auditor",
     "Adversarially reviews every reported number for split leakage, test-set tuning, FP32-only metrics, missing coverage or subgroup gaps, and overstated claims.",
     "07, 01", ["SK20", "SK02", "SK17", "SK18", "SK32"]),
]

skill_ids = [s[0] for s in SKILLS]
skill_name = {s[0]: s[1] for s in SKILLS}
for r in ROLES:
    for sk in r[5]:
        assert sk in skill_name, (r[0], sk)
users = {sid: [r[0] for r in ROLES if sid in r[5]] for sid in skill_ids}
for sid, u in users.items():
    assert u, f"unused skill {sid}"

out = []
w = out.append
w("# Expert Agent Roster & Skill Matrix")
w("")
w("> **Author stance:** principal systems & clinical-AI architect.")
w("> **Basis:** the research in `docs/01`–`09`, with citations by ID from [`10-sources.md`](10-sources.md).")
w("> **Purpose:** the blueprint for the expert-agent team, covering who exists, what each one owns, and which reusable skills they share.")
w("")
w(f"**Summary:** {len(ROLES)} specialist agents across {len(DOMAINS)} domains share {len(SKILLS)} reusable skills. "
  f"{sum(1 for u in users.values() if len(u) > 1)} of the {len(SKILLS)} skills are used by more than one agent.")
w("")
w("---")
w("")
w("## 1. Design principles for the team")
w("")
w("1. **Separation of builder and challenger.** Every artefact that supports a clinical or regulatory claim has a builder role and an independent challenger from the Red Team or Validation domain. Example: TML-2 quantizes and RED-1 attacks the quantized model; VAL-2 reports and RED-3 audits the report.")
w("2. **Shared skills, single source of truth.** A skill such as `bit-exact-parity` is defined once and reused by DSP, ML, firmware, verification and regulatory agents. That way the evidence an engineer generates is the evidence the PCCP cites.")
w("3. **Grounded in the non-negotiables** (`README.md` §4): patient-level splits, on-target quantized metrics, per-class and per-subgroup reporting, false alarms per day plus coverage, bit-exact parity, pinned SOUP and SBOM, a PCCP-mapped change for every model update, and waveforms treated as PHI.")
w("4. **Every agent cites.** All agents use `SK01 evidence-grading` and cite `[S##]` IDs, tagging claims H/M/V.")
w("")
w("## 2. Roster")
w("")
for dcode, dname in DOMAINS.items():
    w(f"### {dname} (`{dcode}`)")
    w("")
    w("| Code | Role | One-line job description | Primary docs | Skills |")
    w("|---|---|---|---|---|")
    for r in ROLES:
        if r[1] != dcode:
            continue
        sk = ", ".join(f"`{s}`" for s in sorted(r[5]))
        w(f"| **{r[0]}** | {r[2]} | {r[3]} | {r[4]} | {sk} |")
    w("")

w("## 3. Reusable skill catalog")
w("")
w("Each skill is a reusable capability: a prompt module, tool bundle or script library that any agent listed in **Used by** loads. **Reuse** is the number of agents sharing the skill.")
w("")
w("| ID | Skill | What it does | Research basis (docs · sources) | Output artefact | Used by | Reuse |")
w("|---|---|---|---|---|---|---|")
for s in SKILLS:
    u = users[s[0]]
    w(f"| `{s[0]}` | **{s[1]}** | {s[2]} | {s[3]} · {s[4]} | {s[5]} | {', '.join(u)} | {len(u)} |")
w("")

w("## 4. Skill matrix: agents × skills")
w("")
w("● marks a skill the agent uses. Columns are agent codes (see §2). The **Σ** column counts the agents sharing each skill, and the bottom row counts the skills each agent carries.")
w("")
codes = [r[0] for r in ROLES]
w("| Skill | " + " | ".join(codes) + " | Σ |")
w("|---|" + "|".join([":-:"] * len(codes)) + "|:-:|")
for s in SKILLS:
    cells = ["●" if s[0] in r[5] else "" for r in ROLES]
    w(f"| `{s[0]}` {s[1]} | " + " | ".join(cells) + f" | **{len(users[s[0]])}** |")
w("| **Skills per agent** | " + " | ".join(str(len(r[5])) for r in ROLES) + " | |")
w("")

w("## 5. Skill sharing across domains")
w("")
w("The same matrix rolled up by domain. A cell lists which agents in that domain use the skill. Skills that cross three or more domains are the integration seams, and their definitions must stay stable.")
w("")
w("| Skill | " + " | ".join(DOMAINS.keys()) + " | Domains |")
w("|---|" + "|".join(["---"] * len(DOMAINS)) + "|:-:|")
role_domain = {r[0]: r[1] for r in ROLES}
cross = []
for s in SKILLS:
    row = []
    nd = 0
    for d in DOMAINS:
        us = [c for c in users[s[0]] if role_domain[c] == d]
        if us:
            nd += 1
        row.append(", ".join(us))
    cross.append((nd, s))
    w(f"| `{s[0]}` {s[1]} | " + " | ".join(row) + f" | {nd} |")
w("")
cross.sort(key=lambda x: (-x[0], x[1][0]))
w("**Most-shared skills (integration seams):** " + "; ".join(
    f"`{s[1]}` ({n} domains, {len(users[s[0]])} agents)" for n, s in cross[:8]) + ".")
w("")

w("## 6. Handoff pipeline (who feeds whom)")
w("")
w("```")
w("CLN-1/2/3 ─(label taxonomy, clinical definitions)─▶ TML-4 ─(harmonized data + split manifests)─▶ SIG-1/2/3")
w("   SIG-* ─(causal DSP + SQI + golden vectors)─▶ TML-1/3 ─(FP32 teacher/student)─▶ TML-2 ─(INT8 model + delta report)─▶ EMB-1")
w("   EMB-1 ─(on-target model, arena, parity)─▶ EMB-2 / HWP-2 ─(firmware build, µJ/inference, lifetime)─▶ EMB-3 (62304 CI evidence)")
w("   EMB-3 + TML-2 ─▶ VAL-1/2/3 ─(metrics, CIs, subgroups)─▶ REG-2 (PCCP) / REG-3 (risk file) / REG-1 (submission strategy)")
w("   SEC-1/2 ─(threat model, SBOM, PIA)─▶ REG-1/3          PRD-1 arbitrates trade-offs; PRD-2 aligns claims ↔ evidence")
w("   RED-1 ◀── TML-2, EMB-1      RED-2 ◀── EMB-2, SEC-1      RED-3 ◀── VAL-2, TML-4      (findings ─▶ REG-3 risk file)")
w("```")
w("")

w("## 7. Ownership of key deliverables (RACI-lite)")
w("")
w("| Deliverable | Responsible | Accountable | Consulted | Challenger |")
w("|---|---|---|---|---|")
for row in [
    ("Patient-level split manifests", "TML-4", "VAL-2", "CLN-1, VAL-1", "RED-3"),
    ("Causal DSP + SQI spec with golden vectors", "SIG-1, SIG-2, SIG-3", "PRD-1", "EMB-1, EMB-3", "RED-1"),
    ("Quantized on-target model package", "TML-2, EMB-1", "TML-1", "HWP-2, VAL-1", "RED-1"),
    ("Energy budget and battery-life claim", "HWP-2", "HWP-1", "EMB-2, PRD-2", "RED-3"),
    ("Alarm specification", "CLN-4", "CLN-1", "SIG-3, EMB-2, VAL-1", "RED-3"),
    ("Clinical validation protocol and report", "VAL-2", "VAL-1", "CLN-1, CLN-3, VAL-3", "RED-3"),
    ("Subgroup / skin-tone performance report", "VAL-3", "VAL-1", "CLN-3, REG-2", "RED-3"),
    ("PCCP", "REG-2", "REG-1", "TML-2, EMB-1, VAL-1, SEC-1", "RED-3"),
    ("Risk management file (14971 + TIR34971)", "REG-3", "REG-1", "all domains", "RED-1, RED-2"),
    ("Threat model + SBOM (524B)", "SEC-1", "REG-3", "EMB-2, EMB-1", "RED-2"),
    ("Privacy impact assessment / de-identification", "SEC-2", "REG-1", "TML-4, PRD-2", "RED-2"),
    ("Intended use, claims and labeling", "PRD-2", "REG-1", "CLN-1, VAL-2", "RED-3"),
    ("Architecture decision records", "PRD-1", "PRD-1", "all leads", "RED-3"),
]:
    w("| " + " | ".join(row) + " |")
w("")

w("## 8. Agent instantiation template")
w("")
w("Use this skeleton when turning a roster entry into a runnable agent definition:")
w("")
w("```yaml")
w("name: <code>-<slug>            # e.g. TML-2-quantization-engineer")
w("role: <one-line job description from §2>")
w("context:")
w("  - docs/README.md            # non-negotiables + synthesis matrix")
w("  - docs/<primary docs>")
w("  - docs/10-sources.md           # cite [S##]; tag H/M/V")
w("skills: [<SK ids from §2>]")
w("inputs:  <artefacts from upstream agents (§6)>")
w("outputs: <artefacts in §3 'Output artefact' for owned skills>")
w("acceptance:")
w("  - cites sources by ID; flags V-status claims")
w("  - respects non-negotiables (patient splits, on-target metrics, per-class/subgroup, coverage, parity, SBOM, PCCP mapping, PHI)")
w("challenger: <RED-x / VAL-x from §7>")
w("```")
w("")
w("## 9. Gaps & scaling notes")
w("")
w("- **Pediatric / special populations.** No dedicated role yet. If the intended use expands, add a pediatric cardiologist and extend `SK18`.")
w("- **Reimbursement / market access** is outside the current research corpus. Research it before adding a role.")
w("- **Cuffless BP** (ISO 81060-2 / IEEE 1708) would need a vascular physiologist and new PulseDB-based skills if it enters scope.")
top8 = {s[0] for _, s in cross[:8]}
n_dep = sum(1 for r in ROLES if top8 & set(r[5]))
w(f"- **Scaling:** the 8 most-shared skills listed in §5 should be implemented and version-controlled first, because {n_dep} of the {len(ROLES)} agents use at least one of them.")
w("")
sys.stdout.write("\n".join(out) + "\n")
