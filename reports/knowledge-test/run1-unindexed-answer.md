Knowledge folder and docs are read. I'm now working through the nRF52840 budget numbers before writing the report.

## TML-1 Memory/latency feasibility of a quantized 1D-CNN + SQI gate on the nRF52840: report

**Answer:** Yes, on paper, for a small residual DS-CNN beat classifier (about 13k params, about 169k MAC/beat, INT8) with a rule-based SQI gate and a GBDT/rule rhythm stage. SRAM and per-beat latency have plenty of headroom on the nRF52840: about 107 of 256 kB is allocated, and the classifier uses at most about 4% CPU at 220 bpm. A teacher-class ResNet (Hannun-style, about 10⁸ MAC per window) does not fit, and a raw-waveform rhythm CNN at full 250 Hz breaks the 20 kB arena cap unless it downsamples early. The binding constraint is **flash, not SRAM**. The A/B OTA slot doubles every kB the app grows, and the budget sheet already sits at 19.9% flash headroom against its own ≥20% target. Every number below is a planning estimate (status V). None has been measured, and all the knowledge files are unindexed, so this is a design check, not a verified result.

**Recommendations:**
1. **Freeze the cascade: SQI/rules (always on) → INT8 DS-CNN per beat → RR-feature GBDT for AF plus a fixed VT run rule → phone confirmation.** No neural network in the rhythm stage for v1. Use a residual DS-CNN with at most 2–3 shallow skip blocks. Treat full ResNets as distillation teachers only. [S55 H, S41 H, S62 M; docs/03 §2.1, §5] (M)
2. **Fix the flash budget first.**
   - Re-measure TFLM + CMSIS-NN size with `MicroMutableOpResolver<6>`. The sheet's 40 kB "model + kernels" row leaves about 16 kB for the runtime, but t01 estimated 30–65 kB.
   - Move the 96 kB flash log to external QSPI flash, or shrink it.
   - Evaluate vendor AOT or an emlearn path to cut the runtime surface.
   - Re-check headroom with each slot counted twice. [S72 M, S74 H, S79 M; docs/05 §2–3, docs/06 §6] (V until measured)
3. **Make the SQI gate causal, sliding and bounded in latency, so it fits the ≤10 s VT budget.**
   - Score SQI per beat, or on ≤2 s hops over the existing 10 s ring, not on block windows you wait for.
   - The gate may DOWNGRADE a VT candidate to an audible technical alarm. It must never VETO one.
   - Cap the arbiter's defer time so that onset → alarm stays ≤10 s (worked chain below). [S42 H, S119 H; docs/03 §4; s03-sqi-vt] (M)
4. **Swap `MEAN` for `AVERAGE_POOL_2D` for global pooling.** I believe CMSIS-NN has no optimized MEAN kernel, so it would fall back to the TFLM reference kernel. That stays bit-exact but adds code and cycles. Also keep the graph free of SOFTMAX and stray QUANTIZE/DEQUANTIZE ops (convert with `TFLITE_BUILTINS_INT8` only). [S74 H repo; docs/05 §2] (V: verify against the pinned CMSIS-NN op table)
5. **Size the arena from measurement.** Use `RecordingMicroAllocator`, and budget for the residual skip tensor staying live: peak = input + output + skip. Ship at measured size +20–25% (12–16 kB target), within the 20 kB ADR cap. Any rhythm CNN on raw 10 s ECG must use stride ≥4 in its first layer. [S62 M; docs/03 §3, docs/05 §3] (M)
6. **Make the de Chazal-style RR + morphology GBDT the bar the NN must clear** on inter-patient DS1→DS2 (excluding record 202) plus INCART, using INT8 on-target metrics. The NN ships only if it beats the GBDT on S and V Se/+P, with patient-bootstrap CIs, false alarms/day and coverage reported. [S41 H, S55 H, S113 H] (H for method; numbers TBD)
7. **Resolve input clipping before quantization.** At a median R of 64 LSB, V beats larger than about 1.98× R clip. Either target a median R of 32 LSB or use an int16 first layer only, chosen on DS1 cross-validation. [t01 RED-1; S56 H] (V)

**Quantities & assumptions:**
- *Knowledge files read:* all **unindexed** (INDEX.md has no rows), so all are treated as **V** per README rule 3, whatever their front matter says.
  - `knowledge/tml-biosignal-ml-architect/README.md` (generated)
  - `knowledge/tml-biosignal-ml-architect/INDEX.md` (stub, empty)
  - `knowledge/tml-biosignal-ml-architect/decisions/2026-12-01-target-and-latency-constraints.md` (unindexed, V)
  - `knowledge/tml-biosignal-ml-architect/budgets/budget-nrf52840.csv` and `budget-nrf52840.csv.meta.yaml` (unindexed, V)
  - `knowledge/tml-biosignal-ml-architect/architectures/ds-cnn-beat-v1-card.yaml` and `ds-cnn-beat-v1-card.yaml.meta.yaml` (unindexed, V)
  - `knowledge/tml-biosignal-ml-architect/baselines/baseline-beat-classification.md` (unindexed; front matter says M, treated as V)
- *Other files read:*
  - `docs/README.md`, `docs/03-model-architectures-and-tasks.md`, `docs/05-inference-runtimes-and-operators.md`
  - `docs/06-hardware-and-power.md` (grep of the MCU/SRAM/budget sections)
  - `docs/10-sources.md` (grep of the cited IDs)
  - `reports/sessions/2026-11-30/team/t01-quant-sram-falsealarms.md` (full)
  - `reports/sessions/2026-11-30/single/s03-sqi-vt.md` (grep)
  - The two reports are agent outputs that have not been human-reviewed, so they count as V.
- *SRAM:* allocated rows sum to 107 kB of 256 kB, leaving 149 kB (58%) of headroom.
  - The classifier row is 16 kB; the card estimates a 10 kB arena.
  - The SQI/DSP row is 6 kB, against t01's estimate of 4–9 kB.
  - The BLE row of 24 kB is at the low end of docs/06's 20–50 kB range, so re-measure it with `ram_report`.
- *Flash:* allocated rows sum to 820 kB of 1024 kB, leaving 204 kB (**19.9%, below the ≥20% target**).
  - App image = 160 + 120 + 6 + 40 + 12 = 338 kB, mirrored in slot B.
  - If the runtime is really 30–65 kB, each slot grows by 14–49 kB, which costs 28–98 kB in total and leaves 10–17% headroom.
- *Compute/latency:*
  - 169k MAC at 0.5–1 MAC/cycle on the M4F gives 169k–338k cycles, which is 2.6–5.3 ms at 64 MHz before overhead. The card says 5 ms; the budget row says 7.5 ms.
  - At 220 bpm (3.67 beats/s) that is ≤27.5 ms/s, under 2.8% duty. DSP at 0.05 ms/sample × 250 Hz adds 1.25%.
  - The per-beat deadline at 220 bpm is 273 ms, so there is more than 30× margin.
- *VT alarm chain (worked):*
  - 8 V beats at 120 bpm = 4.0 s
  - Post-R window lookahead ≈ 0.36 s (assumes the 180-sample window is centred on R)
  - Detector delay ≈ 0.2–0.3 s
  - Arbiter defer: must be ≤ ~3 s
  - BLE / annunciation ≤ ~1–2 s
  - Total about 9–10 s, which only just fits. The arbiter defer and BLE latency are the knobs to cap.
- *Energy:* ~80 µJ/beat × ~100k beats/day = 8 J/day ≈ 93 µW ≈ 31 µA at 3 V (consistent with t01; V).
- *ResNet check:* 10⁸ MAC at 0.7 MAC/cycle is about 143 M cycles, or about 2.2 s per window at 64 MHz. That rules it out as an on-device model.
- *Rhythm-CNN check:* 2500 samples × 16 channels at stride 1 is about 40 kB int8 output plus 2.5 kB input, which breaks the 20 kB cap. At stride 4 it is about 12.5 kB.

**Cross-domain impacts / conflicts:**
- **Flagged conflict:** the ADR's 20 kB arena cap looks inherited from the nRF52832 (64 kB) work in t01. docs/06 §6 allows ≤~100 kB on the nRF52840. I'd keep 20 kB for v1 (energy, verification scope), but whether to relax it is a human decision.
- **EMB:** an extra arena, op or flash-log decision counts twice in flash because of A/B OTA. The resolver must list exactly 6 ops (5 if MEAN is replaced).
- **SIG/CLN:** the SQI gate must be causal on ≤2 s hops with a bounded defer, which constrains the SIG-3 arbiter design. CLN-4 owns the downgrade priority.
- **HWP:** about 31 µA for inference (estimate). This is not the battery driver; AFE supply topology dominates.
- **VAL:** the GBDT baseline doubles the evaluation work (two models, same manifests).

**Risks:**
- **High (technical):** flash headroom below 20% blocks future PCCP-authorised updates (M1/M4 retrain or SOUP bumps) within one OTA slot.
- **High (clinical):** SQI gating that waits on block windows, or vetoes outright, can silently miss VT or push the alarm past 10 s.
- **High (clinical):** INT8 input clipping or normaliser rescaling at VT onset flips V beats to N.
- **Medium (evidence):** every budget figure is V. No model has been trained or run on target, so the feasibility verdict could change after measurement.
- **Medium (regulatory):** the claimed op coverage ("all CMSIS-NN") is unverified, which affects the SOUP anomaly list.

**New sources:** none. All citations are already in docs/10-sources.md. The CMSIS-NN op-table detail for MEAN still needs checking against the pinned repo (an extension of S74).

**Handoffs & open questions:**
- **emb-ml-runtime-engineer:** measure the arena, flash and cycles of ds-cnn-beat-v1 at a pinned TFLM/CMSIS-NN commit, and confirm whether MEAN falls back to the reference kernel.
- **emb-firmware-architect:** `ram_report`/`rom_report`, the BLE stack's real RAM, the OTA scheme (swap vs overwrite) and moving the flash log to external flash.
- **sig-sqi-fusion-engineer:** a causal SQI design with a bounded defer, plus its share of the latency chain.
- **cln-alarm-safety-specialist:** sign-off on the 10 s end-to-end chain and the downgrade priority.
- **tml-quantization-engineer:** clipping fix and PTQ/QAT on DS1 cross-validation.
- **tml-biosignal-data-engineer:** commit the split manifests.
- **red-evidence-leakage-auditor:** challenge this report.
- **Human/PRD:** decide whether the 20 kB cap stands on the nRF52840.
- **Curators:** add INDEX.md rows so these files stop being treated as V.
- **Open:** BLE annunciation latency and whether an accelerometer is fitted for artefact plausibility checks.

**Confidence:** medium on the structural verdict (SRAM and latency fit, flash binds, the ResNet is out), because it rests on simple arithmetic and H/M design rules. Low on the absolute numbers, because every input is an unmeasured, unindexed planning estimate.