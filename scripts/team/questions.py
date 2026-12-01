"""Question bank for automated expert sessions (scripts/team/run_sessions.py)."""

SINGLE = [
    ("s01-ep-taxonomy", "cln-cardiac-electrophysiologist",
     "Map the MIT-BIH beat symbols to AAMI EC57 classes, and give the exact rhythm-episode definitions (AF, sustained/non-sustained VT, pause, extreme brady/tachy) our patch alarms should use, with the reasoning a reviewing cardiologist would expect."),
    ("s02-ecg-dsp-chain", "sig-ecg-dsp-engineer",
     "Specify a causal fixed-point ECG front end for a 250 Hz single-lead patch on Cortex-M4F: baseline removal, 50/60 Hz handling, QRS-detection band, Q-format per stage, total latency, and how to keep training data bit-identical to firmware."),
    ("s03-sqi-vt", "sig-sqi-fusion-engineer",
     "Design an ECG signal-quality gate that suppresses noise-driven false VT alarms without ever silently suppressing a true VT/VF episode. Which SQIs, which thresholds strategy, and how do we prove the 'never suppress' property?"),
    ("s04-calibration-set", "tml-quantization-engineer",
     "Design the INT8 post-training-quantization calibration set for a 30-s single-lead AF/VT rhythm CNN: size, class mix, noise and amplitude coverage, provenance rules, and the per-class gates that trigger QAT."),
    ("s05-tcn-on-tflm", "emb-ml-runtime-engineer",
     "We have a dilated causal TCN (5 blocks, 32 channels, kernel 7) for 10-s ECG at 128 Hz. Walk through converting it for TFLM + CMSIS-NN on Cortex-M4F: operator pitfalls, how to emulate causal padding, arena sizing method and how to prove bit-exactness."),
    ("s06-battery", "hwp-power-characterization-engineer",
     "Estimate battery life for a single-lead ECG patch on nRF52840 with a MAX30003-class AFE, a 300k-MAC beat CNN at 1.2 beats/s, a 3M-MAC rhythm CNN every 30 s and event-driven BLE at a 1 s interval, on a 220 mAh cell. Show the budget table, derating and the top three levers."),
    ("s07-sample-size", "val-biostatistician",
     "Sample size for a pivotal study claiming AF episode sensitivity ≥ 95% with the lower 95% CI bound ≥ 90%, with patient-level clustering (several episodes per patient), plus how many patients per skin-pigmentation stratum."),
    ("s08-pccp-list", "reg-pccp-specialist",
     "Draft the Description of Modifications and acceptance criteria for a PCCP covering (a) periodic retraining of the AF model on new device data and (b) AF threshold adjustment within a bounded range, for an INT8 model on Cortex-M4F."),
    ("s09-ble-ota-stride", "sec-device-security-architect",
     "Run a STRIDE pass on BLE pairing and the OTA update path of an ECG patch (nRF52840, phone relay, cloud OTA server) and give the mitigations with FDA 524B documentation implications."),
    ("s10-audit-claim", "red-evidence-leakage-auditor",
     "A vendor claims '99.3% arrhythmia classification accuracy on MIT-BIH with 5-fold cross-validation, INT8 on an M4'. Audit this claim against our non-negotiables and say what evidence would be needed to trust it."),
    ("s11-positioning", "prd-clinical-product-strategist",
     "Should our first wrist-PPG AF product launch as general wellness, as an OTC irregular-rhythm notification, or as a prescription monitoring device? Compare evidence burden, claims, PPV expectations and time to market."),
    ("s12-lookup-optical", "cln-optical-physiology-specialist",
     "Which PPG wavelengths and sampling rates should a wrist device use for HR, AF screening and SpO2 respectively, and what does the evidence say about skin-tone effects for each?"),
]

TEAM = [
    ("t01-quant-sram-falsealarms",
     "Device: single-lead ECG patch on nRF52832 (Cortex-M4F 64 MHz, 64 kB SRAM, 512 kB flash) running Zephyr + BLE. "
     "Task: on-device beat classification (AAMI N/S/V/F) plus 30-s AF/VT rhythm detection. Hard constraints: TFLM arena ≤ 20 kB after BLE stack and buffers; "
     "AF episode Se ≥ 95%; VT Se ≥ 98%; ≤ 1 false VT alarm per patient-day; inter-patient (de Chazal DS1→DS2) + INCART external test only. "
     "Compare FP32 vs INT8 PTQ vs INT8 QAT vs 16x8 vs mixed INT4 vs structured pruning + INT8: params, MACs, peak SRAM, flash, latency, µJ/inference, per-class Se/+P deltas (S and V), "
     "false alarms/day after SQI gating and persistence, and calibration-set needs. Pick one, state what you relaxed if nothing fits, resolve conflicts by precedence, "
     "include a red-team check of quantization-boundary failures and a PCCP note."),
    ("t02-validation-latency-battery",
     "Design the validation protocol for a 14-day 2-lead ECG patch that alarms on VT/VF within 10 s and notifies AF episodes ≥ 30 s, with ≥ 14 days battery on 220 mAh, INT8 on-target. "
     "Cover the full evidence ladder with exact patient-level split manifests and external holdout, endpoints at beat/episode/duration/patient/alarm level, adjudication, "
     "sample size per subgroup, coverage and false-alarms/day reporting. Quantify how the latency target (persistence, SQI) and battery target (inference cadence, BLE policy) "
     "constrain what can be claimed. Have the leakage auditor attack the protocol."),
    ("t03-hipaa-fda-exposure",
     "Audit our regulatory and privacy exposure end to end: wrist device (Cortex-M33, TrustZone) with on-device PPG AF detection and optional single-lead ECG; BLE to a phone app; "
     "phone syncs events, 30-s strips and hourly summaries to our cloud; partner-clinic clinicians review alerts; monthly retraining on uploaded strips with OTA model updates. "
     "Cover device/wellness/CDS boundary and product code, HIPAA vs FTC HBNR vs state law vs GDPR per data flow, waveform de-identification, §524B obligations, a STRIDE pass "
     "(firmware, pairing, phone, cloud, OTA/retraining), and the PCCP content so monthly retraining needs no new submission. Produce one exposure register "
     "(risk, regulation, component, severity, owner, mitigation, residual risk) and have the device pentester attack the OTA and pairing assumptions."),
    ("t04-ppg-af-fairness",
     "Wrist PPG AF screening notification (green + IR, 3-axis ACC, Cortex-M4F), OTC, adults 50+. Constraints: ≥ 7 days battery; notification PPV ≥ 0.80 at intended-use prevalence; "
     "no disparate performance across objectively measured skin pigmentation. Decide sampling rate, LED duty/AGC, stillness gating, SQI gates, IBI-feature model vs small CNN, "
     "and persistence rules; for each design point quantify battery days, coverage (overall, per pigmentation stratum, per activity), Se/Sp/PPV and LED energy/day. "
     "Then design the stratified validation and the labeling claims the evidence would support; have the evidence auditor check every claim."),
    ("t05-deterioration-partition",
     "Post-surgical ward patients wear an ECG + PPG patch for 72 h; warn nurses of deterioration (hypotension proxy, shock-index proxy, rising respiratory rate, falling SpO2) "
     "15–60 min early with ≤ 2 actionable-alarm-equivalents per patient-day. Compare (A) all on patch, (B) features on patch + model on hub, (C) raw upload + cloud model on energy, "
     "BLE bandwidth, alarm latency and link-loss behaviour, model size, privacy, cyber surface and change governance (PCCP vs new submission). Define labels/features from MIMIC/VitalDB "
     "with subject-level splits and the evaluation (lead time, sensitivity, alarms/patient-day, calibration, decision curves). Pick a partition as an ADR and include an adversarial "
     "review of SQI and low-perfusion failure modes."),
    ("t06-teacher-student-npu",
     "We have a 12-lead ResNet teacher (PTB-XL + CODE-15%) and need a single-lead (Lead I) wearable student for AF and conduction abnormalities. Choose between a Cortex-M4F "
     "(nRF54L15) running INT8 on CPU and an Alif Ensemble (M55 + Ethos-U55) running on the NPU: distillation plan, student size, operator coverage on Vela, latency/energy, "
     "bit-exact verification, SOUP/SBOM implications and how each choice constrains later PCCP updates. Recommend one, with a quantified trade-off table."),
    ("t07-postmarket-drift",
     "Post-market signal: at one partner clinic, AF notification rate rose 30% in six weeks after a phone-app update, while other clinics are flat. Investigate as a team: "
     "possible causes (population shift, BLE/data-path change, firmware/model version skew, SQI behaviour, adversarial or data-integrity issues), the analyses to run, "
     "whether this triggers complaint handling/MDR-style reporting, what the PCCP allows us to change, and the communication plan. Give a prioritized action plan with owners."),
]
