# s06-battery

- **Asked:** `hwp-power-characterization-engineer` (HWP-2 Power & Energy Characterization Engineer)
- **Mode:** single · `claude -p --agent hwp-power-characterization-engineer`
- **Status:** ok · 158s · turns 8 · cost $0.7010853000000001
- **Specialists consulted:** —

## Prompt

> Estimate battery life for a single-lead ECG patch on nRF52840 with a MAX30003-class AFE, a 300k-MAC beat CNN at 1.2 beats/s, a 3M-MAC rhythm CNN every 30 s and event-driven BLE at a 1 s interval, on a 220 mAh cell. Show the budget table, derating and the top three levers.

## Answer

Bash was blocked, so I'm doing the arithmetic by hand and writing up the report now.

## HWP-2 Power & Energy Characterization: report

**Answer:** My nominal estimate for this patch (nRF52840 + MAX30003, a 300k-MAC beat CNN at 1.2 beats/s, a 3M-MAC rhythm CNN every 30 s, event-driven BLE at a 1 s interval) is about **89 µA average, or 267 µW at 3.0 V**. On a 220 mAh CR2032-class cell that is **about 103 days before derating**. After 0.6 derating it is **about 62 days**, and in the conservative case (worst-case currents, 0.5 derating) it is **about 36 days**. Two items set the budget. The **beat CNN (~28 µA, 32%)** and the **ECG AFE (~30 µA, 34%)** are about two-thirds of the total. BLE (~12 µA) comes next. One risk could cut the life by a third: if the AFE is fed through an LDO instead of a buck converter, battery-side AFE current is about 77 µA instead of 30 µA, and the conservative life drops to **about 27 days**. Every figure here is a model built from datasheet values. None of it is a measurement, so it can't yet support a battery-life claim. It needs a measured profile on a production build first.

**Recommendations:**
1. **Lever 1: cut the beat CNN's cost (saves about 14–21 µA).** Three options:
   - Gate the CNN so it runs only on beats that fail a cheap check against the RR and morphology template. Running it on 25% of beats saves about 21 µA, taking the 0.6-derated life from ~62 to ~81 days.
   - Distill the model to about 150k MAC, which saves about 14 µA.
   - Raise MAC/cycle toward 1.0 with CMSIS-NN-friendly layers and the model in RAM or cache. Each 0.1 MAC/cycle is worth about 3–5 µA.

   Gating and distillation both change the model, so they need per-class non-inferiority checks (VAL) and a PCCP mapping. [S74 H/M, docs/06 §1, §5] **M**
2. **Lever 2: settle the AFE power tree and configuration (protects about 47 µA).** Feed the MAX30003 from a high-efficiency buck converter (or the nRF52840's REG0 DC-DC), not an LDO from the cell. Use the lowest sample rate the DSP and CNN validate at. Set the FIFO watermark as high as possible so the MCU wakes less often. Use the AFE's hardware R-to-R detector to trigger beat extraction. The 85 µW at 1.1 V figure is from the vendor page. Whether battery-side current is 30 µA or 77 µA depends on regulator topology and needs confirming on the board. [S79 M; docs/06 §3] **V**
3. **Lever 3: add peripheral latency on the BLE link (saves about 7–9 µA).** Keep the 1 s interval and add peripheral latency of 4–9. The patch can still send at any anchor, so device-to-phone alarm latency stays ≤1 s. Phone-to-device commands slow down, though, so CLN/EMB need to approve that. Also use 2M PHY with data-length extension (DLE) for strips, and 0 dBm or lower TX power. Strip uploads are cheap (well under 1 µA for about 20 strips a day). Keeping the connection alive is what costs. [docs/06 §4; S133 H] **M**
4. **Measure before claiming anything.** Run a PPK2 or Otii in source mode at 3.0 V and 2.5 V on the signed production build that passes the bit-exact parity gate. Capture each state, then a 24-hour duty profile that includes a tachycardia segment. Then repeat with a real CR2032 at 0, 25 and 37 °C under the actual pulse load. [S76 M, S79 M] **M**
5. **Don't do a clock sweep on this part.** The nRF52840 runs its CPU from a fixed 64 MHz clock with no voltage or frequency scaling, so race-to-sleep at 64 MHz is already the best operating point. What can be tuned is wake overhead (HFXO vs HFINT, batching beats into one invocation) and running from RAM vs flash. [docs/06 §2, §5] **M**
6. **Proposed PCCP acceptance criteria for energy**, owned by reg-pccp-specialist. All measured on the reference profile and production build:
   - E_beat ≤ 85 µJ
   - E_rhythm ≤ 850 µJ
   - P_avg ≤ 100 µA
   - Derated life (0.5) ≥ 2× the labelled wear period

   Battery life is essential performance for a continuous monitor. [S90 H; non-negotiable 7] **M**

**Quantities & assumptions:**

*Assumptions.* 3.0 V Li-MnO₂ coin cell, 220 mAh rated at about 0.2 mA to 2.0 V (2376 J nominal). CPU active current is 3.5 mA, from 52 µA/MHz × 64 MHz ≈ 3.3 mA plus clock and peripheral overhead, at 3 V with DC-DC on. MAC/cycle is 0.7 nominal, with a 0.5–1.0 range. The ECG is sampled at 256 sps.

*Budget table (state × current × duty):*

| State | Assumption | Duty / rate | Avg current: nominal (range) | Share |
|---|---|---|---|---|
| Sleep, System ON, full RAM retention, RTC | 2.35–3.16 µA (product brief) | continuous | 3.0 (2.4–3.2) µA | 3% |
| ECG AFE, MAX30003 | 85 µW @1.1 V via buck, η≈0.85 | continuous | 30 (28–35) µA; **77 µA if LDO** | 34% |
| FIFO/SPI servicing + DSP | ~8 wakes/s; 12.5 kcycles/s DSP | ~0.1% | 3 (1–6) µA | 3% |
| Beat CNN | 6.70 ms @3.5 mA × 1.2/s | 0.80% | 28.1 (19.7–39.4) µA | 32% |
| Rhythm CNN | 67 ms @3.5 mA per 30 s | 0.22% | 7.8 (5.5–10.9) µA | 9% |
| BLE, 1 s interval, event-driven | ~8–12 µC per event + strips | — | 12 (6–25) µA | 13% |
| Flash logging (events/summaries only) | — | — | 3 (1–5) µA; raw Holter logging +25–40 µA | 3% |
| Misc (regulator quiescent current, lead-off, battery monitor, RTOS ticks) | — | — | 2 (1–3) µA | 2% |
| **Total** | | | **88.9 µA** (best 64.6, worst 127.5, worst + LDO 169.5) | |

*µJ per inference (E = MAC/(MAC/cycle) / f × I × V):*

| Model | MAC | MAC/cycle | Time | µJ/inference | Inferences/day | J/day |
|---|---|---|---|---|---|---|
| Beat CNN | 300k | 0.7 (0.5–1.0) | 6.70 ms (4.69–9.38) | **70** (49–98) | 103,680 | 7.29 |
| Rhythm CNN | 3M | 0.7 (0.5–1.0) | 67 ms (47–94) | **703** (492–984) | 2,880 | 2.02 |
| Whole system | — | — | — | — | — | 23.0 J/day |

*Derating:*

| Factor | Value | Basis |
|---|---|---|
| Pulse load (BLE peaks 5–8 mA, NN bursts 3.5 mA × 67 ms, cell resistance rising with age) | 0.80 | needs a bulk capacitor; without one, ~0.5–0.6 |
| Temperature (cold storage or ambient; skin contact helps) | 0.90 | estimate |
| Shelf ageing and self-discharge | 0.97 | estimate |
| Cutoff voltage (system brown-out about 2.0–2.2 V) | 0.95 | estimate |
| **Combined** | **0.66 → 0.6 used** (0.5 conservative, which also covers a +15% unit-to-unit current guard band) | docs/06 §5 says ≥30–50% |

*Battery life:*

| Case | Avg current | Ideal | Derated 0.6 | Derated 0.5 |
|---|---|---|---|---|
| Best | 64.6 µA | 142 d | 85 d | 71 d |
| **Nominal** | **88.9 µA** | **103 d** | **62 d** | **52 d** |
| Worst | 127.5 µA | 72 d | 43 d | 36 d |
| Worst + LDO-fed AFE | 169.5 µA | 54 d | 32 d | 27 d |
| Nominal with levers 1 and 3 | ~60 µA | 153 d | ~92 d | ~76 d |

*Duty-profile sensitivity.* Sustained 150 bpm (2.5 beats/s) raises the beat CNN to 58.6 µA and the total to about 119 µA. Lifetime claims therefore need to state the heart-rate mix in the profile. My nominal total matches the 90–110 µA reference budget in docs/06 §5.

**Cross-domain impacts / conflicts:**
- **TML/VAL:** Gating the beat CNN or distilling it to about 150k MAC saves 14–21 µA, but either could hurt sensitivity on rare ectopic classes. It needs per-class non-inferiority evidence with patient-level CIs. Lowering the sample rate to 128 sps changes the DSP and the model inputs, which means retraining and redoing parity.
- **EMB:** Energy numbers count only for the signed production build that passes the bit-exact parity check. Changing the SoftDevice or Zephyr version can shift BLE current, so the BLE stack version must be pinned in the SBOM.
- **CLN/PRD:** Peripheral latency slows phone-to-device commands (up to ~5–10 s) but not alarms going out.
- **HWP-1:** The AFE regulator choice is worth up to 47 µA. Coin-cell pulse load needs a bulk capacitor (≥100 µF class), which costs board area and leakage.
- **SIG:** Gating inference on the signal-quality index (SQI) saves energy but reduces analysable coverage. Report coverage alongside sensitivity.

**Risks:**
- **High (regulatory/technical):** A battery-life claim based on this model before any measurement. Every current here is datasheet-level (M/V).
- **High (technical):** If the AFE is LDO-fed or raw Holter data is logged to flash, average current goes up 40–90 µA.
- **Medium (safety):** Coin-cell voltage sag under BLE and NN pulses late in life can cause brown-out resets during an alarm. This needs a low-battery technical alarm with margin (IEC 60601-1-8 [S119]).
- **Medium:** The beat CNN load scales with heart rate and with false R-peak detections in noise, so a noisy or tachycardic patient drains faster.
- **Low:** I couldn't confirm the 3.5 mA CPU figure for nRF52840 RAM vs flash execution with my sources.

**New sources:**
- Analog Devices. MAX30003 product page: "85 µW at 1.1 V supply", 0.5 µA shutdown. <https://www.analog.com/en/products/MAX30003.html> (specific instance of S79; the supply-current table was not retrieved, **V**)
- Nordic Semiconductor. nRF52840 Product Brief v3.0: System ON with full RAM retention 2.35/3.16 µA; 52 µA/MHz CoreMark from flash. <https://www.mouser.com/datasheet/3/926/1/nrf52840-soc-v3.0.pdf>; <https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/cpu.html> (specific instance of S79, **M**)

**Handoffs & open questions:**
- **hwp-low-power-hardware-engineer:** Confirm the AFE regulator topology and MAX30003 supply current from the datasheet's electrical-characteristics table. Size the bulk capacitor for the cell and define the brown-out threshold.
- **emb-ml-runtime-engineer:** Provide measured cycles per invocation for both models (TFLM + CMSIS-NN, pinned commits). Test whether running from RAM lowers active current.
- **emb-firmware-architect:** Confirm the FIFO watermark, the peripheral-latency setting, whether a pre-event buffer can stay in RAM (no raw flash logging), and the HFXO strategy.
- **tml-distillation-scientist / val-biostatistician:** Assess feasibility and the non-inferiority cost of a 150k-MAC or gated beat CNN.
- **reg-pccp-specialist:** Adopt the energy acceptance criteria in recommendation 6.
- **red-evidence-leakage-auditor:** Challenge whether the duty profile (heart-rate mix, noise burden) represents the intended population.
- **Open questions:** The labelled wear duration (7 or 14 days?) and whether the cell is really CR2032 or a Li-po.

**Confidence:** Medium on the structure of the budget and on which items dominate. My nominal figure matches the docs/06 §5 reference to within 10%. Low to medium on the absolute currents, especially battery-side AFE current and BLE charge per event, which have not been measured.

Sources: [MAX30003 – Analog Devices](https://www.analog.com/en/products/MAX30003.html) · [nRF52840 Product Brief v3.0](https://www.mouser.com/datasheet/3/926/1/nrf52840-soc-v3.0.pdf) · [nRF52840 PS – CPU](https://docs.nordicsemi.com/r/bundle/ps_nrf52840/page/cpu.html)
