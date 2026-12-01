# 06 — Hardware Constraints & Power Budgets

> Cortex-M4F / M33 / M55(+NPU) memory and compute envelopes, sensor AFE and radio energy, and a worked budget method. Vendor figures are **datasheet/marketing claims at specific conditions** — re-measure on your board (e.g., Nordic PPK2, Joulescope, Otii).

---

## 1. Core compute characteristics [H unless marked]

| Core | ISA features relevant to NN/DSP | Effective int8 MAC/cycle (CMSIS-NN, approx.) | Notes |
|---|---|---|---|
| Cortex-M0+ | No DSP, no FPU | ≪ 0.25 | Only rules/GBDT |
| **Cortex-M4F** | DSP ext. (SMLAD: 2× 16-bit MAC/cycle), single-precision FPU | ~0.5–1 [M] (int8→int16 unpack overhead) | Workhorse of wearables (nRF52, Apollo3/4, STM32L4) |
| Cortex-M7 | Dual-issue, DSP, DP-FPU option, TCM, caches | ~1–2 [M] | Higher power; less common in patches |
| **Cortex-M33** | Armv8-M, **TrustZone-M**, optional DSP + FPU | ≈ M4 when DSP present | nRF53/nRF54L, STM32U5/L5, NXP MCX N/LPC55 — security for 524B |
| **Cortex-M55 / M85** | **Helium (MVE)** 128-bit vectors; M55 up to 8 int8 MAC/cycle peak (dual-beat) | ~4–8 [M] | Ambiq Apollo5, Alif Ensemble, STM32N6 |
| **Ethos-U55** | 32/64/128/256 MAC/cycle int8 | Near-peak for supported convs | Paired with M55/M85 |
| Ethos-U65 / U85 | 256–512 / 128–2048 MAC/cycle | — | U85 adds transformer-friendly ops |
| ADI MAX78000/2 | 64 parallel CNN processors, 442 kB weight memory (MAX78000) | — | Claimed µJ-level inference; PyTorch QAT flow |

## 2. Representative MCUs (datasheet-level, verify current revisions)

| Part | Core / clock | Flash / RAM | Radio | Notes |
|---|---|---|---|---|
| Nordic nRF52832 | M4F 64 MHz | 512 kB / 64 kB | BLE 5 | Many legacy wearables; RAM is the binding constraint |
| Nordic nRF52840 | M4F 64 MHz | 1 MB / 256 kB | BLE 5, 802.15.4 | TX ≈ 4.8 mA @ 0 dBm (DC-DC, 3 V) |
| Nordic nRF5340 | App M33 128 MHz + Net M33 64 MHz | 1 MB + 256 kB / 512 kB + 64 kB | BLE 5.x, LE Audio | TrustZone; dual core isolates radio stack |
| Nordic nRF54L15 | M33 128 MHz + RISC-V coprocessor | 1.5 MB RRAM / 256 kB | BLE 6.0 | Lower active/radio current than nRF52 (vendor claim) |
| ST STM32U5 | M33 160 MHz | up to 4 MB / 2.5 MB | — | ULP, TrustZone, large SRAM for activations |
| ST STM32N6 | M55 800 MHz + Neural-ART NPU (~600 GOPS claimed) | ext. flash / 4.2 MB | — | Overkill for single-lead; fits multi-lead/foundation-lite |
| Ambiq Apollo4 Plus | M4F 192 MHz (SPOT subthreshold) | 2 MB / 2.75 MB | BLE (Apollo4 Blue) | Very low µA/MHz (vendor claim ~4 µA/MHz) |
| Ambiq Apollo510 | M55 250 MHz (Helium) | 4 MB / 3.75 MB | — | Vendor claims large NN efficiency gains vs M4 |
| Alif Ensemble E3/E7 | M55 (HP+HE) + Ethos-U55 (128/256) | MRAM up to 5.5 MB / up to 13.5 MB | E1C/B1 variants with BLE | Low-power always-on HE core + NPU |
| NXP MCX N947 | Dual M33 150 MHz + eIQ Neutron NPU | 2 MB / 512 kB | — | |
| Espressif ESP32-S3 | Xtensa LX7 240 MHz, vector ext. | ext. flash/PSRAM | BLE/Wi-Fi | Popular in research (ArrythML) — higher power, not typical for medical patches |

## 3. Sensor AFEs

| AFE | Function | Power (typ., vendor) | Notes |
|---|---|---|---|
| ADI/Maxim **MAX30003** | 1-ch ECG, built-in R-to-R detector, FIFO | ~85 µW [M] | R-R hardware detection lets MCU sleep; ideal for RR-based AF |
| MAX30001 | ECG + bioimpedance | ~ 100 µW range | Respiration via BioZ |
| TI **ADS1292R** | 2-ch 24-bit ECG + respiration | ~ 335 µW/ch [M] | Common in research patches |
| ADI AD8232 | Analog single-lead ECG front end | ~ 170 µA | Needs MCU ADC |
| Maxim **MAX86150** | ECG + PPG combined | — | Watch-style Lead I + PPG |
| MAX86141/86171, TI AFE4404/AFE4950, ADI ADPD4100/4101 | PPG multi-LED/PD | AFE ~ 10s of µA + **LED current** | LED energy ∝ pulse current × pulse width × sample rate |
| Bosch BMA400 / ST LIS2DW12 accelerometer | Motion gating | ~ 1–15 µA | Wake-on-motion / stillness detection for AF gating |

**PPG LED dominates**: e.g., 20 mA pulse × 100 µs × 25 Hz ≈ 50 µA average LED current (≈ 165 µW at 3.3 V) per LED channel; multi-wavelength SpO₂ at 100 Hz can reach mW. Strategies: adaptive LED current to target DC level (AGC), low sample rate for HR (25 Hz + interpolation), burst higher rate only for morphology/SpO₂, ACC-gated sampling.

## 4. Radio
- BLE TX/RX peak currents: ~5–8 mA (nRF52), lower on nRF54L (vendor claims) at 0 dBm.
- Raw ECG stream 250 Hz × 16 bit = 4 kbps (+ overhead) → requires connection events every ~7.5–50 ms → average radio current often **> MCU + AFE combined**.
- On-device inference converts the link to **event-driven** (alarm + strips + hourly summaries) — typically the largest system-level energy win of TinyML (often 5–20× radio energy reduction) [M].
- Increase connection interval (e.g., 1–4 s) and use slave/peripheral latency; batch data; compress (delta + Huffman/ADPCM) when strips must be uploaded.
- Store-and-forward buffer in flash for disconnection (IEC 60601-1-8 / alarm-system design: define behavior when phone link lost — a **"technical alarm"**).

## 5. Worked energy-budget method

**Example target:** 7-day single-lead ECG patch, 3 V, CR2032-class ~ 220 mAh (or Li-po 150 mAh).

| Item | Assumption | Average current |
|---|---|---|
| ECG AFE (MAX30003-class) | continuous | ~ 30 µA |
| MCU sleep (RAM retention, RTC) | nRF52-class | ~ 2–3 µA |
| DSP + R-peak (if not in AFE) | 250 Hz, ~ 50 cycles/sample = 12.5 kcycles/s at ~ 3 mA @ 64 MHz → 0.02% duty | ~ 1 µA |
| Beat CNN | 300k MAC/beat, ~0.7 MAC/cycle → ~ 430k cycles ≈ 6.7 ms @ 64 MHz at ~ 3–4 mA; 1.2 beats/s → 0.8% duty | ~ 30 µA |
| Rhythm CNN | 3M MAC per 30 s → 67 ms @ 64 MHz per 30 s → 0.22% duty | ~ 8 µA |
| BLE event-driven | 1 s connection interval with latency, occasional strip upload | ~ 15–30 µA |
| Flash logging | periodic | ~ 5 µA |
| **Total** | | **≈ 90–110 µA → 220 mAh / 0.1 mA ≈ 2,200 h ≈ 90 days (ideal)** |

Apply derating for battery capacity at low temperature, pulse load (coin cells need buffer capacitor for BLE peaks), self-discharge, and ageing (≥ 30–50%). Compare: raw streaming at 7.5 ms connection interval can alone exceed ~ 300 µA.

General formula:
```
E_inference = (MACs / MAC_per_cycle) / f_clk × (I_active × V)     [J]
P_avg = Σ_i (I_i × V × duty_i) + I_sleep × V
Lifetime = C_batt × V × derate / P_avg
```
Running the core faster and sleeping sooner ("race to sleep") usually wins on parts with high static/peripheral overhead; on subthreshold parts (Ambiq) compute at lower clock may be optimal — measure µJ/inference at multiple clocks.

## 6. Memory budgeting checklist
- Flash: bootloader (MCUboot ~ 32–64 kB), **two image slots for OTA** (A/B) — effectively halves usable flash, BLE stack (SoftDevice/Zephyr ~ 100–200 kB), application, model(s), logs.
- SRAM: BLE stack (~ 20–50 kB), RTOS + stacks, signal ring buffers (5–30 kB), TFLM arena, DMA buffers, TrustZone secure partition (TF-M ~ 30–80 kB).
- Rule: on nRF52832-class (64 kB RAM), **model arena ≤ ~ 16–24 kB** realistically; on nRF52840/nRF54L (256 kB) ≤ ~ 100 kB.

## 7. Electrical-safety & environment couplings (affect HW design)
- IEC 60601-1 patient leakage/applied part type (BF/CF), creepage; IEC 60601-1-2 EMC (ESD, radiated immunity — BLE device must not corrupt ECG); IEC 60601-1-11 home-healthcare environment (ingress, drop, temperature); battery safety IEC 62133-2.
- Defibrillation-proof applied parts if the device may stay on during defibrillation (IEC 60601-2-27/-47 requirements).

## Sources
- Arm Cortex-M4/M33/M55 technical reference manuals; Arm Ethos-U55/U65/U85 product briefs (<https://developer.arm.com/Processors>).
- Lai et al., "CMSIS-NN," arXiv:1801.06601 (≈ 4.6× speed-up / 4.9× energy vs baseline on M7 reported).
- Nordic Semiconductor nRF52840, nRF5340, nRF54L15 product specifications (current-consumption tables).
- STMicroelectronics STM32U5, STM32N6 datasheets; Ambiq Apollo4/Apollo510 product briefs; Alif Ensemble datasheet; NXP MCX N94x datasheet; Analog Devices MAX78000, MAX30003, MAX86150 datasheets; TI ADS1292R, AFE4404 datasheets.
- Banbury et al., "MLPerf Tiny benchmark," 2021 (energy measurement methodology, EEMBC EnergyRunner).
- Burrello et al., "Q-PPG: Energy-efficient PPG-based heart rate monitoring on wearable devices," *IEEE TBioCAS* 2021.
