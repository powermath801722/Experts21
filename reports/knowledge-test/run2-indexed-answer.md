## TML-1 TinyML & Edge Biosignal Architect: report

**Answer:** On the nRF52840 fixed in the ADR, memory and compute fit a quantized INT8 beat classifier with real-time SQI gating easily. That includes a small residual (ResNet-style) depthwise-separable CNN. The binding constraints are elsewhere:
- **SRAM:** 107 of 256 kB committed, so 58% headroom.
- **Beat compute:** about 3% of a 250-bpm beat interval.
- **The real limits** are the end-to-end VT alarm-latency chain (SQI window plus BLE), INT8 input headroom at VT onset, and flash once OTA A/B doubling is counted.

A Hannun/Ribeiro-class ResNet does not fit. It needs about 10⁸–10⁹ MAC per 10 s and millions of parameters, so it can only be a teacher. A ResNet over a raw 10-s rhythm window also breaks the ~20 kB arena cap; the rhythm stage stays RR-feature GBDT.

Every per-stage number in the knowledge folder is a status-V planning estimate. Nothing has been measured on target, and three of the four documents still carry template placeholders. So this is a **conditional feasibility verdict, not a measured one**.

**Recommendations:**
1. **Keep the cascade.** Order the stages as follows:
   - always-on causal DSP, R-peak detection and SQI (µW);
   - an INT8 beat model, run only on SQI-pass beats or VT candidates;
   - the RR-feature GBDT for AF on a 30-s sliding window with a 10-s step;
   - a fixed VT run rule (≥8 V at ≥120 bpm, from t01);
   - phone confirmation for strips.

   No NN at rhythm level for v1. [S41 H, S49 H, S71 M; docs/03 §1, §5] (M)
2. **Allow a "ResNet-style" beat model only as a residual DS-CNN.** Use stride-2 stem, 2–3 depthwise-separable residual blocks, 16→32 channels, a 1×1 projection skip, ReLU, folded BN, global pooling, then FC plus the 8 RR features through ADD.
   - My sizing: about 6–7k params, about 230k MAC per beat, about 4.3 kB peak live activations (skip + DW out + PW out at 90×16). That gives an estimated 8–10 kB arena, inside the 16 kB budget row.
   - Same op set as ds-cnn-beat-v1. The residual ADD is CMSIS-NN s8.
   - Prefer `AVERAGE_POOL_2D` over `MEAN` for global pooling. I believe CMSIS-NN has no optimized MEAN kernel, so MEAN would fall back to the TFLM reference kernel (V, EMB-1 to confirm).
   - No SOFTMAX: take an integer argmax on the logits, with ties going to the more severe class. [S62 M, S74 H, S72 M; docs/03 §2.1, §3; docs/05 §2] (V until measured)
3. **Reject a full ResNet on raw 10-s / 250 Hz input on this part.**
   - With a stride-4 stem, one 625×16 int8 tensor is 10 kB. With the skip held live, about 30 kB is live, over the ADR's ~20 kB cap.
   - Teacher-class ResNets cost about 1.6–3.1 s of compute per 10 s at 0.5–1 MAC/cycle. That is 16–31% duty, which breaks the energy budget.
   - Use them as distillation teachers only (TML-3). [S23 H, S22 H, S62 M; docs/03 §2.1] (M)
4. **Write a decomposed VT-latency budget before freezing any SQI design.** My estimate of onset-to-phone latency:

   | Component | Estimate |
   |---|---|
   | 8 V beats at 120 bpm (7 RR intervals) | 3.5 s |
   | Post-R context | 0.45 s |
   | Detector/filter delay | ~0.2–0.5 s |
   | Inference | 0.0075 s |
   | BLE connection interval | 1–4 s |
   | **Total, excluding SQI wait** | **≈ 5.2–8.5 s** |

   bSQI as defined in docs/02 is computed over 10 s. If the gate waits for a complete 10-s window, latency reaches ~15 s and fails the ≤10-s requirement.
   - **SQI:** use a sliding SQI with ≤2–3 s effective look-back and a 1-s hop.
   - **VT path:** VT candidates bypass the SQI veto and raise "possible VT, signal unanalysable" instead.
   - **BLE:** cap the BLE connection interval at ≤1 s, or force an immediate parameter update when an alarm is pending. [S42 H, S43 H, S44 M, S36 H, S119 H; docs/02 §4.1; docs/06 §4] (M)
5. **Fix INT8 input headroom before PTQ or QAT.**
   - At a median R of 64 LSB, V beats larger than about 1.98× R clip.
   - Evaluate a median R of 32 LSB against an int16 first layer, on DS1 leave-patients-out only.
   - Freeze the amplitude normaliser during high-rate runs and SQI failures.
   - Encode RR features as log2 over [−2, 2]. [S64 M, S67 M, S56 H; t01 items 4–5] (V)
6. **Run the baseline gate.** The NN ships only if it beats a de Chazal-feature GBDT (emlearn) on S and V Se/+P. Test inter-patient on DS2 without record 202, and externally on INCART, all INT8 on target, with patient-bootstrap CIs, false alarms per patient-day and coverage. The current bar is de Chazal (S Se ≈76% / +P ≈38%, V ≈78%/82%) and Farag (S 85.3%, V 96.3%), both FP32 literature figures, not ours. [S41 H, S55 H, S71 M, S113 H] (M)
7. **Correct the flash budget sheet.**
   - The "model + kernels = 40 kB" row assumes about 16 kB of runtime. t01 estimated TFLM plus CMSIS-NN at 30–65 kB.
   - Build with `MicroMutableOpResolver<6>` and measure with `rom_report`.
   - Consider a separate model partition or an AOT path so model growth isn't doubled by the OTA mirror. [S72 M, S74 H, S79 M; docs/05 §2–3; docs/06 §6] (V)

**Quantities & assumptions:**

*Knowledge files read:*
- `knowledge/tml-biosignal-ml-architect/README.md` (generated)
- `knowledge/tml-biosignal-ml-architect/INDEX.md`
- `knowledge/tml-biosignal-ml-architect/budgets/budget-nrf52840.csv` and `budgets/budget-nrf52840.csv.meta.yaml`: indexed, **V**
- `knowledge/tml-biosignal-ml-architect/architectures/ds-cnn-beat-v1-card.yaml` and `architectures/ds-cnn-beat-v1-card.yaml.meta.yaml`: indexed, **V**
- `knowledge/tml-biosignal-ml-architect/baselines/baseline-beat-classification.md`: indexed, **M**
- `knowledge/tml-biosignal-ml-architect/decisions/2026-12-01-target-and-latency-constraints.md`: indexed, **V**
- No unindexed uploads; the `.gitkeep` files are empty.
- Curation gap: `owner: <your name>` and "EDIT" markers are still present in all four documents. Per README rule 3, V items may not drive decisions, so my figures below are conditional.

*Other files read:*
- `docs/README.md` (§2, §4)
- `docs/03-model-architectures-and-tasks.md`
- `docs/05-inference-runtimes-and-operators.md`
- `docs/06-hardware-and-power.md`
- `docs/02-signal-processing-pipelines.md` (grep of the SQI and windowing sections only)
- `docs/10-sources.md`
- `reports/sessions/2026-11-30/team/t01-quant-sram-falsealarms.md`: an internal agent output cited by the knowledge metadata, not curated. Treated as V.

*SRAM (from budget-nrf52840.csv):*
- Committed rows sum to 8+24+40+5+6+16+4+4 = 107 kB, leaving 149 kB free (58%). Matches the sheet.
- The 8 kB MCUboot RAM is reclaimed at runtime, so this total is conservative.
- docs/06 rule of thumb for this part: arena ≤ ~100 kB.

*Flash:*
- Committed: 48+338+160+120+6+40+12+96 = 820 kB, leaving 204 kB = **19.9%, below the sheet's own ≥20% target**.
- Slot B (338 kB) equals the application image: 160+120+6+40+12.
- If runtime and kernels are 30–65 kB instead of the implied ~16 kB, the beat row grows by 14–49 kB. Doubled for OTA, headroom falls to **176 kB (17.2%) or 106 kB (10.4%)**.

*Compute and energy:*
- 169–230k MAC per beat at 0.5–1 MAC/cycle is 2.6–7.2 ms at 64 MHz. The sheet's 7.5 ms is consistent.
- Duty: 7.5 ms of a 240-ms beat interval at 250 bpm is about 3%.
- 7.5 ms × ~3.5 mA × 3 V ≈ 79 µJ, matching the sheet's 80 µJ. At 1.2 beats/s that is about 32 µA.
- **Discrepancy:** the sheet budgets 0.05 ms per sample for DSP+SQI, about 3,200 cycles. docs/06 assumes about 50 cycles per sample, a 64× difference. At the sheet value that is 12.5 ms/s (1.25% duty, about 44 µA), more than the CNN.

*Battery:*
- System total is about 129–144 µA with the sheet's SQI figure, or about 86–101 µA with docs/06's.
- 7 days at 144 µA with 0.5 derating needs about 48 mAh. Against a 220 mAh cell the margin is large, but the ADR doesn't state the patch cell's capacity.

*Residual DS-CNN sizing (my arithmetic; same method as docs/03 §3):*
- Stem: k7, 1→16, stride 2, about 10k MAC.
- Block 1: DW k5 + PW at 90×16, twice, about 60k MAC.
- Block 2: stride 2 to 45×32 with projection skip, about 103k MAC.
- Block 3: 23×32, about 54k MAC.
- Head: trivial.
- Total about 227k MAC and about 6–7k params.

*VT latency:* assumes the 180-sample window spans −250/+450 ms (docs/02 §3), and a BLE connection interval of 1–4 s (docs/06 §4).

*Conflict:* t01 was scoped to the **nRF52832 (64 kB SRAM)**, while the ADR now fixes the **nRF52840**. t01's SRAM conflicts (60-s buffer plus 20 kB arena) no longer bind. Its quantization and alarm findings still apply.

**Cross-domain impacts / conflicts:**
- **SIG (sig-sqi-fusion-engineer):** the SQI look-back must be ≤2–3 s, or provably non-blocking for VT candidates. This changes the 10-s bSQI definition in docs/02.
- **EMB (emb-firmware-architect):** the BLE alarm path needs a connection interval ≤1 s or an alarm-triggered parameter update. If kept continuously, that adds roughly +5–15 µA average, which needs measuring.
- **EMB (emb-ml-runtime-engineer):** the flash runtime row needs measuring, and the partition/OTA scheme may change.
- **HWP (hwp-power-characterization-engineer):** the 0.05 ms/sample DSP+SQI figure is the single largest uncertainty in compute energy, between about 1 and 44 µA.
- **CLN (cln-alarm-safety-specialist):** the decomposed latency budget needs sign-off. Slow VT near 100 bpm takes about 5.2 s of detection alone.
- **REG (reg-pccp-specialist):** adding a residual skip is an architecture change, so it must be frozen before the PCCP baseline (t01 excludes "new architectures").

**Risks:**
1. **High (patient safety, top risk #1):** the VT alarm-latency chain is undefined. A 10-s SQI window plus a long BLE connection interval can exceed the 10-s requirement, or silently delay alarms.
2. **High (clinical/technical, top risk #2):** INT8 input clipping and normaliser rescaling at VT onset, plus S/V sensitivity loss from quantization. Only on-target INT8 numbers count, and none exist yet.
3. **Medium-high (technical/regulatory, top risk #3):** flash headroom is already 19.9%, under target, and the runtime is likely under-counted. OTA A/B doubles every kB, which could block future PCCP model updates or the SBOM'd SOUP bumps.
4. **Medium:** SQI compute cost is inconsistent across sources (64×), so the energy and coverage trade-off is unknown.
5. **Medium (evidence):** all knowledge items are V with placeholder owners, so no decision here is yet backed by measurement.
6. **Low:** SRAM and battery life, on current estimates.

**New sources:** none. Everything cited is already in docs/10-sources.md. t01 is an internal report, not a bibliography source.

**Handoffs & open questions:**
- **sig-sqi-fusion-engineer:** redesign the SQI for short look-back and VT bypass, and measure cycles per sample on target.
- **emb-ml-runtime-engineer:** convert the ds-cnn-beat-v1 and residual variants. Measure `arena_used_bytes`, `rom_report` flash and DWT cycles, and confirm MEAN vs AVERAGE_POOL_2D kernel coverage.
- **emb-firmware-architect:** set the BLE alarm-path connection policy and the partition/OTA layout.
- **tml-quantization-engineer:** run the input-headroom study (32 LSB vs int16 first layer), then PTQ followed by QAT on DS1 leave-patients-out.
- **tml-distillation-scientist:** ResNet teacher to residual-DS-CNN student.
- **tml-biosignal-data-engineer:** commit the DS2-without-202 and INCART manifests.
- **cln-alarm-safety-specialist:** sign off the latency decomposition.
- **red-evidence-leakage-auditor:** challenge the verdict and the V-status inputs.
- **Human curator:** fill the owner fields and remove the EDIT markers in the knowledge files. Then state the patch cell capacity and whether the VT rate threshold may drop to 100 bpm.

**Confidence:** medium for the structural verdict. SRAM and compute fit by wide margins, and the peak-SRAM arithmetic follows docs/03 §3. Low for absolute numbers: every per-stage figure is an unmeasured V estimate, and the SQI and runtime-flash rows conflict with docs/ and t01.