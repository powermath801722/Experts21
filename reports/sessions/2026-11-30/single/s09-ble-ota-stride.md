# s09-ble-ota-stride

- **Asked:** `sec-device-security-architect` (SEC-1 Medical-Device Security Architect)
- **Mode:** single · `claude -p --agent sec-device-security-architect`
- **Status:** ok · 144s · turns 11 · cost $0.7799388
- **Specialists consulted:** —

## Prompt

> Run a STRIDE pass on BLE pairing and the OTA update path of an ECG patch (nRF52840, phone relay, cloud OTA server) and give the mitigations with FDA 524B documentation implications.

## Answer

## SEC-1 Medical-Device Security Architect: report

**Answer:** Two things set the security posture for this patch. First, **the nRF52840 is a Cortex-M4F with no TrustZone-M**, so the team's default "TF-M isolation" control can't be built on this part and has to be replaced or the MCU changed. Second, **the phone and the BLE link are untrusted transport**, so authenticity has to be end to end: cloud signs, device verifies, and the phone only relays. The highest-severity threat is a compromised OTA signing key or server pushing a modified model or firmware that suppresses VT/AF alarms on every patch at once. That is the FDA "multi-patient harm" scenario. Its mitigations are offline HSM-held signing keys, a signed manifest with anti-rollback, MCUboot primary-slot validation, and a boot-time golden-ECG self-test before an image is confirmed. On the pairing side, a display-less patch falls back to "Just Works" by default. This should be replaced with LESC Secure-Connections-Only plus NFC out-of-band pairing, with an app-layer AEAD channel authenticated by device-unique certificates on top. The device is almost certainly a §524B cyber device (BLE→phone→cloud), so this analysis feeds the threat model, the cybersecurity risk assessment, the four architecture views, the SBOM and the vulnerability management plan [S96, S97].

### Data flow and trust boundaries (scope of this pass)
```
TB0 physical ─ [Patch nRF52840: MCUboot(+NSIB) → Zephyr app | TFLM model | log | SMP/OTA svc | NFC-A tag]
TB1 radio    ─── BLE GATT (pairing: LESC; data: app-AEAD; OTA: SMP over GATT)
TB2 phone OS ─ [Phone app: relay, UI, OTA client, store-and-forward]  ← untrusted for integrity
TB3 internet ─── TLS 1.2+/1.3, cert-pinned
TB4 cloud    ─ [Ingestion | OTA server/manifest service | build+signing (HSM, offline root) | PCCP pipeline]
```

### STRIDE: BLE pairing / link
| # | Threat | Example | Mitigation | Residual |
|---|---|---|---|---|
| P-S1 | **S**poofing (MITM at pairing) | NoInputNoOutput patch falls back to Just Works, so the attacker relays both sides [S133] | Secure-Connections-Only mode. OOB pairing via the nRF52840's on-chip NFC tag (phone taps the patch). App-layer mutual authentication with a device-unique ECDSA P-256 key and manufacturer-CA certificate, so a BLE-layer MITM still can't forge data | Low |
| P-S2 | **S**poofing (method confusion, CVE-2020-10134) | Attacker gets numeric comparison on one side and passkey on the other | Don't offer passkey or numeric comparison at all (patch has no UI). NFC OOB only. Phone UI never asks the user to type a code | Low |
| P-S3 | **S**poofing (passkey impersonation, CVE-2020-26558; invalid-curve) | Attacker reflects the peer's public key and recovers the passkey bit by bit | Don't use a static printed passkey. BLE controller/host must be a version that rejects a peer key with the same X coordinate and validates the curve (pin it and check in SBOM triage) | Low |
| P-S4 | **S**poofing (fake peripheral or fake phone) | Rogue "patch" injects false AF events; rogue central reads PHI | Device certificate checked by the cloud, not only the app. Patch accepts only bonded centrals that also hold an app-layer session key. Pairing window opens only on a physical action (NFC tap or button) and lasts ≤60 s | Low |
| P-T1 | **T**ampering (reconnection spoofing, BLESA-class) | Attacker spoofs a bonded peer on reconnect and sends unencrypted writes | All characteristics, including SMP/OTA, need security level 4 (authenticated LESC, 128-bit key). Reject any write before encryption. App-layer AES-CCM with counter-based nonces, replay window and sequence numbers | Low |
| P-T2 | **T**ampering (key-size downgrade) | Attacker negotiates a reduced encryption key size | Require a 16-octet key. Reject anything smaller | Low |
| P-R1 | **R**epudiation | "I never paired that phone" / unexplained alarm-path gaps | Device log of pairing and bond events, hash-chained and flushed to the cloud. Cloud audit trail linking device ID, account and bond | Med |
| P-I1 | **I**nfo disclosure (PHI/biometric) | Sniffing strips; ECG is a biometric [S130]; non-negotiable #8 | LESC encryption plus app-layer AEAD end to end to the cloud, so the phone handles ciphertext for waveform strips. Data minimisation: events and short strips only | Low |
| P-I2 | **I**nfo disclosure (tracking and identifiers) | Static MAC, or a serial number in the device name. Both are Safe Harbor identifiers | Resolvable private addresses (RPA) with rotation. Generic advertising name. Serial number only inside the encrypted channel | Low |
| P-D1 | **D**oS (jamming, pairing flood, stack crash) | Missed VT notification; SweynTooth-class crash [S127] | Link-loss technical alarm (local haptic plus dashboard "no data" after N min). Local storage of episodes. Watchdog restart of the BLE stack without stopping the monitoring task. Rate-limit pairing and connections. Fuzz the controller/host | **Med** (jamming can't be prevented, only detected) |
| P-E1 | **E**levation (controller/host memory-corruption CVE) | Remote code execution through the BLE stack while the inference sits in the same address space | **No TrustZone on M4.** Use Zephyr userspace/MPU to put the BLE host and the inference/alarm logic in separate partitions, mark the stack non-executable, and enable a stack canary. Patch quickly via signed OTA. Track Nordic PSIRT | **Med-High** (this is where the missing TrustZone hurts most) |

### STRIDE: OTA path (cloud → phone → BLE → MCUboot)
| # | Threat | Example | Mitigation | Residual |
|---|---|---|---|---|
| O-S1 | **S**poofing (malicious image) | Attacker-built firmware or model that suppresses alarms | MCUboot ECDSA-P256 (or Ed25519) signature verification. Only public keys on the device. Signing in an HSM. Offline root key. Separate keys for firmware and model. Two-person release approval | Low |
| O-S2 | **S**poofing (fleet-wide signing-key compromise) | Stolen CI key signs a malicious fleet image (**multi-patient harm**) | Root of trust: NSIB (immutable stage) with several provisioned key hashes and **key revocation**, so the trust anchor itself can be rotated. CI never holds the private key; it gets a signature only after release-gate approval. Monitor signing events | Low-Med |
| O-T1 | **T**ampering (rollback) | Re-install an older signed image with a known CVE or the old model | Signed security counter in the image TLV plus MCUBOOT_HW_ROLLBACK_PROT with a power-fail-safe NV counter. The nRF52840 has no dedicated OTP counter peripheral, so it lives in a locked flash/UICR region (V) | Med (implementation-dependent) |
| O-T2 | **T**ampering (wrong target / mix-and-match) | Correctly signed image for another HW revision or SKU; model built for a different DSP version | Signed manifest TLV with HW ID, minimum bootloader version, firmware↔model compatibility, and model blob SHA-256 [docs/09 §5] | Low |
| O-T3 | **T**ampering (external flash or time-of-check/time-of-use) | Secondary slot on QSPI swapped after verification | `MCUBOOT_VALIDATE_PRIMARY_SLOT` (verify on every boot). Verify after swap. Optional MCUboot image encryption (ECIES) for the off-chip slot | Low |
| O-T4 | **T**ampering (phone or app as attacker) | Phone modifies, withholds or replays updates (freeze attack) | Integrity is end to end, so phone changes fail verification. Manifests carry an expiry, and the cloud flags devices that stay on an old version past the patch SLA. Device reports its version after reboot, signed with the device key | Med (freezing is only detectable) |
| O-R1 | **R**epudiation | Nobody can show who released which image | Signed release records (who, what hash, which PCCP modification ID). Device reports installed hashes. Retain records for the device lifetime | Low |
| O-I1 | **I**nfo disclosure (image or model extraction) | Reverse engineering, then crafting adversarial inputs [S126] | **Assume extraction** (Kerckhoffs). APPROTECT is bypassable by glitching on older nRF52840 revisions (CVE-2020-27211), so **no fleet-wide secret on the device**. Per-device keys derived from the HUK through the CC310 KDR, with the HUK page locked by ACL. Adversarial robustness is the defence, not secrecy | Med (accepted) |
| O-D1 | **D**oS (brick or monitoring gap) | Bad image, interrupted swap, or OTA draining the battery | A/B swap with test-then-confirm. Confirm only after the self-test passes: model hash, **golden-ECG strip → expected output**, AFE alive, BLE up. Otherwise automatic revert. OTA gated on battery level. Download runs while monitoring continues. Measure the reboot gap and tell the clinician in advance | Med (the monitoring gap is an essential-performance item) |
| O-D2 | **D**oS (unauthenticated SMP commands) | Remote `erase`/`reset`/`test` commands, or a flood of uploads | SMP/mcumgr only over a security-level-4 link plus an app-layer authorisation token. Disable the shell, fs and stat groups in production. Rate-limit | Low |
| O-E1 | **E**levation (SWD) | Debug port used to dump or reflash | APPROTECT plus `CONFIG_NRF_APPROTECT_LOCK` in UICR. Use hardened-APPROTECT silicon (later revision, V). Tamper-evident enclosure. Physical attacks are in scope for one device, not the fleet | Med |
| O-E2 | **E**levation (OTA server or cloud) | Admin compromise changes the rollout targets | Least privilege. Server can schedule but **can't sign**. Staged rollout (canary cohort, then fleet) with auto-halt on technical-alarm or telemetry anomalies | Low-Med |

### Attack trees (safety goals)
- **G1: Suppress a VT/AF alarm across the fleet.** This needs an image that passes verification. Routes: (a) signing-key theft (O-S2), (b) rollback to a vulnerable version (O-T1), (c) BLE remote code execution, then disabling the alarm task (P-E1), (d) a mis-matched model (O-T2). Cut set: HSM plus revocation, the security counter, MPU isolation plus patching, and the manifest compatibility check. Detection backstop: the golden-input self-test plus the model version logged with every alarm [docs/09 §5].
- **G2: Inject false AF or VT for one patient.** Routes: (a) MITM at Just Works (P-S1), (b) rogue peripheral (P-S4), (c) spoofed reconnection (P-T1). Cut set: NFC OOB, the device certificate checked by the cloud, and app-layer AEAD with replay protection.
- **G3: Silent loss of monitoring.** Jamming or crash (P-D1), or OTA bricking (O-D1). These can only be detected, not prevented. Cut set: technical alarms and A/B revert.

**Recommendations:**
1. **Resolve the TrustZone gap.** Either (a) keep the nRF52840 and formally replace TF-M with MPU partitioning, ACL plus the CC310 KDR for keys, and stronger patching, and record the residual EoP risk in the cybersecurity risk assessment; or (b) move to an M33 part with TrustZone (nRF5340 or nRF54L15). I recommend (b) for new designs and (a) only with a documented justification [S79 M; docs/09 §4.2]. **H** for the fact that the nRF52840 has no TrustZone; **M** for the recommendation.
2. **Pairing:** Secure-Connections-Only, NFC OOB, no static passkey, 16-octet keys, security level 4 on every PHI and SMP characteristic, pairing window only after a physical action, RPA privacy [S133 H; docs/09 §4.2]. The CVE details (10134, 26558) come from the Bluetooth SIG and NVD (see New sources). **H**
3. **App-layer AEAD (AES-CCM)** with device-unique keys and certificates provisioned at manufacturing, ending at the cloud and not the phone, with sequence-number replay protection [docs/09 §4.2; S96]. **M**
4. **OTA chain:** MCUboot signature check plus primary-slot validation, HW-rollback security counter, signed compatibility manifest including the model hash, NSIB key revocation, HSM/offline root, two-person release, staged rollout with auto-halt [docs/09 §4.2, §5; S96]. MCUboot option names come from upstream (New sources). **M**. The NV-counter implementation on the nRF52840 is **V**.
5. **Confirm only after the self-test,** including the golden ECG vector. Revert automatically. Treat the OTA monitoring gap as an essential-performance requirement [docs/09 §5; S119]. **M**
6. **No fleet secrets on the device.** Plan for APPROTECT bypass (CVE-2020-27211) and specify hardened-APPROTECT silicon [S127-class reasoning; New sources]. **H** for the CVE; **V** for which revision fixes it.
7. **Score every row** with the MITRE medical CVSS rubric (exploitability, not probability), and link each security risk to an ISO 14971 hazard: missed VT (O-S1/O-S2/P-E1) and false AF (P-S1/P-S4) [S129 M; S116 H; S124 M]. **M**
8. **§524B package mapping** [S96 H; S97 H; S94 M]:
   - (a) **Threat model:** the tables above, plus DFDs and attack trees.
   - (b) **Cybersecurity risk assessment** kept separate from the safety probability analysis.
   - (c) **Architecture views:**
     - Global system view (TB0–TB4).
     - **Multi-patient harm view** (OTA server/signing key → fleet, the main item).
     - **Updatability/patchability view** (signed OTA through the phone, revert, patch SLA, and how a BLE-controller CVE is patched in the field).
     - Security use-case views (pairing, OTA, reconnection, decommissioning and unbonding).
   - (d) **SBOM** (SPDX or CycloneDX, one per release). Include: nRF Connect SDK, Zephyr, MCUboot, NSIB, the BLE controller (SoftDevice Controller or Zephyr LL) and MPSL, nrfxlib/CC310 runtime and Oberon/PSA crypto, TFLM commit, CMSIS-NN, CMSIS-DSP, imgtool, phone BLE/SMP client libraries, OTA server stack. Record support status and known-vulnerability assessment for each.
   - (e) **Vulnerability management plan:** PSIRT, NVD and GitHub feeds; coordinated vulnerability disclosure; triage SLA; out-of-cycle patch path.
   - (f) **Security testing:** BLE pen test and fuzzing, OTA negative tests (bad signature, rollback, wrong HW ID, power cut mid-swap), SBOM scanning.
   - (g) **Labeling:** customer security information (pairing procedure, update behaviour, end of support).

   **H** that these artefacts are required; **M** for the exact section names, which need re-checking against the Feb 2026 revision.
9. **PCCP coupling.** Every model OTA carries a PCCP modification ID in its signed manifest. The PCCP "update procedures" section must cite this OTA design, revert included [S90 H; non-negotiable #7]. **H**

**Quantities & assumptions:**
- nRF52840: Cortex-M4F, 1 MB flash, 256 KB RAM, CC310, NFC-A, no TrustZone, no KMU, so only the single KDR key slot [S79 M; Nordic HUK docs H]. Internal A/B leaves about (1024 − ~48 KB bootloader − storage)/2 ≈ 450–480 KB per slot. This is my estimate, not measured. External QSPI is assumed for the secondary slot if the image is larger.
- Pairing window ≤60 s: design assumption.
- The ECDSA-P256 verify time on CC310 and the OTA energy per image are **not quantified** here. HWP needs to measure them (V).
- Assumptions: Zephyr/NCS stack, SMP (mcumgr) over GATT for DFU, and a phone that is untrusted for integrity.

**Cross-domain impacts / conflicts:**
- **HWP:** Option 1(b) changes the MCU, which changes the energy budget, cost and BOM. NFC OOB needs an NFC antenna on the patch. The tamper-evident enclosure has mechanical cost. OTA energy and the self-test add to the battery budget.
- **EMB:** MPU/userspace partitioning costs RAM and latency. Primary-slot validation adds tens of ms per boot (V). External-flash slot. The self-test runs before confirm.
- **PRD/UX:** "tap phone to patch" pairing flow. The phone app must never ask users to type codes.
- **CLN/REG:** the OTA monitoring gap and the link-loss technical-alarm thresholds are alarm-safety decisions (IEC 60601-1-8 [S119]).
- **TML/RED-ML:** because extraction is assumed, adversarial robustness testing is a required control, not an optional one [S126].

**Risks:**
- **High:** EoP through BLE-stack memory corruption on an M4 without TrustZone (P-E1). Fleet compromise through the signing key or OTA server (O-S2/O-E2), mitigated but catastrophic if it happens.
- **Medium:** undetectable jamming or OTA freeze, so monitoring gaps are only detected. Rollback counter robustness on flash. Physical APPROTECT bypass exposing per-device keys.
- **Regulatory (Medium):** submitting "TrustZone-M" as a control on hardware that lacks it would be an inconsistency in the submission. The guidance section names need re-verification. This report is not legal advice.

**New sources:**
- NVD. CVE-2020-27211 (nRF52 APPROTECT bypass by fault injection); LimitedResults, "Debug Resurrection on nRF52 Series," Black Hat EU 2020. <https://nvd.nist.gov/vuln/detail/CVE-2020-27211>; <https://i.blackhat.com/eu-20/Wednesday/eu-20-LimitedResults-Debug-Resurrection-On-nRF52-Series.pdf>
- Tschirschnitz M, Peukert L, et al. "Method Confusion Attack on Bluetooth Pairing." IEEE S&P 2021 (CVE-2020-10134). <https://www.cs.cit.tum.de/fileadmin/w00cfj/ct/papers/2021-SP-Tschirschnitz_Peukert.pdf>; Bluetooth SIG notice <https://www.bluetooth.com/learn-about-bluetooth/key-attributes/bluetooth-security/method-vulnerability/>
- NVD. CVE-2020-26558 (passkey-entry impersonation); Bluetooth SIG notice. <https://nvd.nist.gov/vuln/detail/CVE-2020-26558>; <https://bluetooth.com/learn-about-bluetooth/key-attributes/bluetooth-security/passkey-impersonation>
- Nordic Semiconductor. nRF Connect SDK, "Hardware unique key" and "Enabling access port protection mechanism." <https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/libraries/security/hw_unique_key.html>; <https://developer.nordicsemi.com/nRF_Connect_SDK/doc/latest/nrf/security/ap_protect.html>
- MCUboot. "bootutil: Introduce HW rollback protection" (MCUBOOT_HW_ROLLBACK_PROT); TF-M secure-boot rollback-protection design doc. <https://git.trustedfirmware.org/plugins/gitiles/mirror/mcuboot/+/c30841376029f53c099c7d78548dc555807da63d>; <https://trustedfirmware-m.readthedocs.io/en/latest/design_docs/booting/secure_boot_rollback_protection.html>

**Handoffs & open questions:**
- **emb-firmware-architect:** decide between keeping the nRF52840 and moving to an M33 part. Specify the MPU partition map, the SMP security config, slot layout and the self-test-gated confirm.
- **hwp-low-power-hardware-engineer:** NFC antenna, silicon revision with hardened APPROTECT, and energy for OTA, verify and self-test.
- **reg-quality-risk-engineer:** take P-E1, O-S2 and O-D1 into the ISO 14971 ↔ SW96 linkage, and assemble the §524B package sections.
- **reg-pccp-specialist:** bind manifest modification IDs to PCCP update procedures.
- **cln-alarm-safety-specialist:** set the link-loss and OTA-gap technical-alarm thresholds.
- **red-device-pentester:** challenge NFC-OOB downgrade paths, reconnection spoofing, SMP command exposure, rollback across a power cut, and glitching on the chosen silicon revision.
- **red-adversarial-ml-tester:** robustness, given that extraction is assumed.
- **Open questions:**
  - Which nRF52840 revision and build code is in the BOM?
  - Is NSIB's monotonic counter on nRF52 power-fail-safe enough for MCUBOOT_HW_ROLLBACK_PROT? (V)
  - What are the exact section titles in the Feb 2026 guidance revision? These need re-verifying before submission.

**Confidence:** Medium-high. The STRIDE structure, the pairing weaknesses and the OTA controls rest on H sources and vendor documentation I checked. The nRF52-specific counter and APPROTECT revision details, and the exact Feb 2026 guidance section names, are still V/M. No timing or energy figures were measured.
