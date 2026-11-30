# 09 — Privacy (HIPAA & beyond), De-identification, and Threat Modeling

---

## 1. Who is regulated?
- **HIPAA** applies to covered entities (providers, plans, clearinghouses) and their **business associates**. A wearable company is a BA when it creates/receives/maintains/transmits PHI **on behalf of** a covered entity (e.g., prescribed remote cardiac monitoring billed by a clinic). A direct-to-consumer wellness/notification product is usually **not** HIPAA-covered.
- Non-HIPAA consumer health data: **FTC Health Breach Notification Rule** (amended 2024 to explicitly cover health apps and connected devices), FTC Act §5, and state laws (Washington **My Health My Data Act** 2023, California CMIA/CCPA-CPRA sensitive data, Connecticut, Nevada).
- EU: **GDPR** Art. 9 (health data special category), plus EHDS regulation (2025) for secondary use.
- HIPAA Security Rule: an NPRM (Jan 2025) proposed removing "addressable" flexibility and mandating encryption, MFA, asset inventories — **track final rule status** [V].

## 2. De-identification of biosignal datasets
HIPAA §164.514(b) offers two methods [H]:
1. **Safe Harbor** — remove 18 identifiers, including all elements of **dates** (except year) directly related to the individual (admission, discharge, birth, death; ages > 89 aggregated), **device identifiers and serial numbers** (#13), **biometric identifiers** (#16), full-face photos, any unique code — and no actual knowledge that the remainder can identify.
2. **Expert Determination** — a qualified expert determines re-identification risk is "very small," documenting methods.

Biosignal-specific issues:
- **ECG is a biometric.** ECG-based person identification achieves high accuracy in research (often > 90–99% on curated sets) → raw waveforms are arguably biometric identifiers under Safe Harbor #16; most public waveform datasets (MIMIC, VitalDB) rely on **date shifting, ID re-mapping, credentialed access + data use agreements** rather than Safe Harbor alone. Treat raw ECG/PPG as identifiable.
- **Timestamps**: waveform files embed acquisition time; shift consistently per patient (MIMIC shifts into 2100–2200) to preserve intervals.
- **Device metadata**: serial numbers, BLE MAC addresses, firmware IDs in headers must be removed/pseudonymised.
- **Linkage risk**: rare rhythm + age + location can single out individuals; apply k-anonymity/l-diversity checks on metadata tables.
- PhysioNet credentialed datasets require CITI training + DUA; respect licence terms when creating derived datasets (e.g., cannot re-host MIMIC waveforms publicly).

## 3. Privacy-enhancing architecture
- **On-device inference as data minimisation**: transmit events, summary features and short strips rather than continuous raw waveforms (also the biggest power win — see `06`).
- Encrypt at rest on device (flash encryption / secure storage in TrustZone), in transit (BLE LE Secure Connections + application-layer encryption, TLS 1.2+/1.3 phone→cloud).
- **Federated learning** for PCCP-governed updates (gradients from phones/hubs, not raw waveforms) — note gradient leakage risks; combine with **secure aggregation** and **differential privacy (DP-SGD)**; DP noise costs accuracy on rare classes — quantify.
- Consent & transparency: purpose limitation for secondary ML training; opt-in for research use.

## 4. Threat model (device → phone → cloud)

### 4.1 System decomposition
```
[Patient] ─skin─ [Sensor patch/watch: AFE → MCU (TFLM model) → flash log → BLE]
                        │ BLE GATT (LESC)
                  [Phone app / hub: relay, UI, optional confirm model]
                        │ TLS
                  [Cloud: ingestion, clinician portal, model training/PCCP pipeline, OTA server]
```

### 4.2 STRIDE analysis (abridged)
| Element | Threat (STRIDE) | Example | Mitigation |
|---|---|---|---|
| BLE link | **S**poofing / **T**ampering | MITM during "Just Works" pairing; fake peripheral injecting events | LE Secure Connections with OOB/Numeric Comparison or passkey; app-layer authenticated encryption (AES-CCM) with device-unique keys provisioned at manufacturing |
| BLE stack | **D**oS / EoP | SweynTooth-class (2020) stack vulnerabilities crash/deadlock or bypass security | Patchable stack (signed OTA), vendor PSIRT monitoring, fuzzing; SBOM entry |
| Firmware | **T**ampering / **E**levation | Malicious OTA image, modified model weights → suppressed alarms | **Secure boot** (MCUboot with ECDSA-P256/Ed25519 signature, anti-rollback counters), TrustZone-M isolation (TF-M, PSA Certified), debug port (SWD/JTAG) lock (APPROTECT/RDP) |
| Model in flash | **I**nfo disclosure | Model extraction (IP theft), enabling crafted adversarial inputs | Readback protection, flash encryption; assume extraction possible (Kerckhoffs) |
| Model input | **T**ampering | **Adversarial ECG perturbations** imperceptible to clinicians flip DNN classification (Han et al., *Nat Med* 2020) | Physical threat model limited (attacker needs signal-path access), but: SQI/physiological plausibility checks, ensemble with rule-based RR features, adversarial-robustness testing as part of V&V |
| Training pipeline | **T**ampering | **Data poisoning** of PCCP retraining data; label manipulation | Data provenance, access controls, sequestered locked test set, acceptance criteria that block regressions, two-person review of model releases |
| Phone app | **I**nfo disclosure / **R**epudiation | PHI in logs, insecure local storage, screenshots | OS keystore, no PHI in logs, audit trails, certificate pinning |
| Cloud | **I**nfo disclosure / **D**oS | Breach of waveform store; alert delivery outage | HIPAA Security Rule safeguards, encryption, least privilege, monitoring; alarm-delivery redundancy & technical alarms on loss |
| Alarm path | **D**oS (safety) | Jamming BLE → missed VT notification | Detect link loss → local haptic/audible alert, technical alarm to clinician dashboard |
| Time | **T**ampering | RTC manipulation → wrong episode timestamps | Signed time sync, monotonic counters |

### 4.3 Methods & references
- **Playbook for Threat Modeling Medical Devices** (MITRE & MDIC, 2021) — STRIDE, attack trees, data-flow diagrams applied to devices.
- FDA premarket cybersecurity guidance (June 2025; Feb 2026 rev.): threat model, cybersecurity risk assessment (exploitability-based, separate from safety probability), **SBOM**, architecture views (global system, multi-patient harm, updatability/patchability, security use case views), penetration testing, vulnerability management plan; §524B cyber-device obligations.
- IEC 81001-5-1 (secure lifecycle), AAMI SW96 (security risk management), IEC 62443 concepts, PSA Certified levels for MCUs.
- CVSS + exploitability with clinical-impact rubric (MITRE rubric for applying CVSS to medical devices, 2020).

## 5. Security-to-safety coupling for ML
- A compromised model is a **safety hazard** (missed arrhythmia). Link ISO 14971 hazards ↔ AAMI SW96 security risks.
- Model integrity check at boot (hash of model blob in signed manifest) and periodic runtime check.
- Golden-input self-test at startup (known ECG strip → expected output) detects corruption (also helps IEC 60601-1 essential performance).
- Log model version + SQI + output for every alarm (post-market surveillance, PCCP real-world performance monitoring).

## Sources
- 45 CFR §164.514 (HIPAA de-identification); HHS OCR, "Guidance Regarding Methods for De-identification of PHI" (2012).
- HHS, HIPAA Security Rule NPRM (Jan 2025, 90 FR 898) [verify status].
- FTC Health Breach Notification Rule, 16 CFR Part 318 (amended 2024). Washington My Health My Data Act (RCW 19.373).
- Johnson et al., MIMIC-III/IV de-identification descriptions (PhysioNet).
- Han et al., "Deep learning models for electrocardiograms are susceptible to adversarial attack," *Nat Med* 26:360–363, 2020.
- Garbelini et al., "SweynTooth: Unleashing mayhem over Bluetooth Low Energy," USENIX ATC 2020; FDA Safety Communication on SweynTooth (2020).
- MITRE & MDIC, "Playbook for Threat Modeling Medical Devices," 2021.
- FDA, Cybersecurity in Medical Devices guidance (June 2025; rev. Feb 2026); FD&C Act §524B.
- IEC 81001-5-1:2021; AAMI SW96:2023; Bluetooth Core Specification (LE Secure Connections).
- Abadi et al., "Deep learning with differential privacy," CCS 2016; McMahan et al., "Communication-efficient learning of deep networks from decentralized data," AISTATS 2017.
- Odinaka et al., "ECG biometric recognition: A comparative analysis," *IEEE TIFS* 7(6), 2012.
