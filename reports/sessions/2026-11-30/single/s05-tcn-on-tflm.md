# s05-tcn-on-tflm

- **Asked:** `emb-ml-runtime-engineer` (EMB-1 Embedded ML Runtime Engineer)
- **Mode:** single · `claude -p --agent emb-ml-runtime-engineer`
- **Status:** ok · 230s · turns 14 · cost $0.9737461000000001
- **Specialists consulted:** —

## Prompt

> We have a dilated causal TCN (5 blocks, 32 channels, kernel 7) for 10-s ECG at 128 Hz. Walk through converting it for TFLM + CMSIS-NN on Cortex-M4F: operator pitfalls, how to emulate causal padding, arena sizing method and how to prove bit-exactness.

## Answer

I ran out of permission to use Bash, so the live checks went through WebFetch. TFLM `main` and the CMSIS-NN README were fetched on 2026-11-30.

## EMB-1 Embedded ML Runtime Engineer: report

**Answer:** The TCN converts cleanly to an all-int8 TFLM graph with 5–7 builtin ops. Get causal padding by left-only zero padding (`PAD`) plus `VALID` dilated `CONV_2D`, and build the network as 2-D with H=1 so the converter doesn't insert reshapes. The problem is memory and compute, not operators. Each 1280×32 int8 activation is 40,960 B and residual blocks keep three of them live, so the full-window graph needs about 126 kB of arena. That is above the ≤ ~100 kB guideline for nRF52840-class parts. It also costs about 83 M MAC per window, roughly 1.3–2.6 s per 10-s window on a 64 MHz M4F. I recommend a chunked-causal streaming variant that keeps explicit state tensors. With state reset at each window start it gives exactly the same integers as the full-window graph, and it cuts the arena to about 27 kB. For bit-exactness, treat **TFLM host reference kernels at the pinned commit** as the golden reference, not TFLite `BUILTIN_REF`. Then require zero mismatches against the CMSIS-NN build, first in an emulator on every PR and then on the real board.

**Recommendations:**

*A. Conversion and operator pitfalls*
1. **Convert with int8 only so float islands fail loudly.** Use `supported_ops=[TFLITE_BUILTINS_INT8]` and `inference_input_type = inference_output_type = int8`. Then open the result in Netron and check the op list. It should contain only `PAD`, `CONV_2D`, `ADD`, `MEAN`, `FULLY_CONNECTED` and optionally `SOFTMAX`/`RESHAPE`. There must be no `QUANTIZE`/`DEQUANTIZE`, `MUL`, `SPACE_TO_BATCH_ND` or `BATCH_TO_SPACE_ND` [S72, M; docs/05 §2].
2. **Build as Conv2D with H=1 instead of Conv1D.** Use input `[1,1,1280,C]`, kernel `(1,7)` and `dilation_rate=(1,d)`. Keras Conv1D is lowered to `EXPAND_DIMS`/`RESHAPE` around `CONV_2D` (docs/05 §2). If the planner doesn't alias those tensors, each reshape can add another 40 kB live buffer. Check in Netron that `dilation_w_factor = d` is set on each `CONV_2D`, rather than appearing as a SpaceToBatch decomposition [S72, M].
3. **Fold everything that training adds.** BatchNorm, weight-norm (Bai-style TCNs use it [S59, M]) and dropout must be folded into the weights or removed before export. Fuse ReLU into `CONV_2D` and `ADD`. Any stray `MUL`/`ADD` pair means a BatchNorm wasn't folded (docs/05 §2) [S72, M].
4. **Make block 1's residual a real 1×1 `CONV_2D` (1→32).** Don't rely on a broadcast `ADD` from 1 channel to 32 channels. The other residual `ADD`s are same-shape int8 adds that requantize both inputs. They go to CMSIS-NN elementwise add and are bit-exact [S74, H repo].
5. **Dilated conv dispatch.** On TFLM `main` (fetched 2026-11-30), `cmsis_nn/conv.cc` passes `dilation.w/h` into `arm_convolve_wrapper_s8` and has no int8 reference fallback [S72 repo, H for `main`]. Older TFLM versions fell back to the reference kernel when dilation ≠ 1. CMSIS-NN added conv dilation in commit #1377 (see New sources). **Re-verify at the pinned commit.** Then compare `MicroProfiler` ticks per MAC for the d=16 conv against the d=1 conv. A slowdown of 3× or more points to a generic or slow path [V].
6. **Head.** `GlobalAveragePooling` becomes `MEAN`, which TFLM supports in int8 (not CMSIS-NN accelerated, but small). Prefer exporting **logits** over int8 `SOFTMAX`. Int8 softmax output has 1/256 resolution, which coarsens alarm-threshold tuning, and it adds one more op to keep in parity (docs/05 §2) [S65, M].
7. **Input quantization belongs to the model contract.** The DSP chain's int16 output → int8 step must use the model's input scale and zero-point, implemented once in shared integer C and called from Python via bindings. `np.round` rounds half-to-even, while TFLM's quantize rounds half away from zero, so a naive Python port will mismatch [V; verify at the pinned commit]. Raw ECG with a wandering baseline may clip in int8. Whether 16×8 is warranted is `tml-quantization-engineer`'s call (docs/04 §1) [S65, M].

*B. Emulating causal padding (pick one, then lock it as a design input)*

8. **Default for the full-window graph:** `ZeroPadding2D(((0,0),(6·d,0)))` followed by `VALID` conv in every layer. This makes `PAD` + `CONV_2D` (docs/03 §2.2, docs/05 §2) [S72, M]. Int8 `PAD` fills with the input zero-point, which represents real 0, so it matches Keras zero padding exactly. Don't use `SAME` plus a crop. It pads symmetrically, wastes MACs and adds `STRIDED_SLICE`. Don't pad only once at the input either. That isn't equivalent to per-layer zero padding because biases make the padded region non-zero in deeper layers. It's valid only if the model is retrained that way.
9. **Recommended for arena and energy: a chunked-causal streaming variant with explicit state I/O.**
   - The model takes a chunk of C samples (for example 128) plus one history tensor per conv, of size 6·d × C_in.
   - `CONCATENATION(state, x)` replaces `PAD`, followed by `VALID` dilated conv. `STRIDED_SLICE` emits the new state.
   - At each 10-s window start, firmware fills every state buffer with that layer input's zero-point. This makes it **integer-identical** to the full-window graph, because each output depends only on its receptive-field inputs and the same per-channel multipliers. Item 15 tests this equivalence.
   - Pitfall: `CONCATENATION` must see identical quantization parameters on the state and the input. If the converter assigns different ones, `CONCATENATION` requantizes and equivalence breaks. Check in Netron.
   - Keep state explicit rather than in TFLM resource variables (`VAR_HANDLE`/`ASSIGN_VARIABLE`). Hidden state is harder to reset, review and test.
   - Mark: equivalence argument H by construction; real implementation must be shown by parity [S72, M].
10. **Window semantics are a model change, not a runtime choice.** Carrying real history across windows instead of zero-resetting removes the ~2.9 s zero-history edge effect, but it shifts the input distribution away from training. That is a `tml-biosignal-ml-architect`/VAL decision and needs a PCCP modification [S90, H].

*C. Arena sizing method*

11. **Four steps, in order** (docs/05 §3) [S72, M]:
    1. Do the analytic estimate (below).
    2. Run a host TFLM build at the pinned commit with `RecordingMicroInterpreter` to get the persistent, non-persistent and tail breakdown.
    3. On target, allocate an oversized arena, run `AllocateTensors()` and read `arena_used_bytes()` from the **CMSIS-NN build**. CMSIS-NN scratch buffers (`arm_convolve_s8_get_buffer_size`) depend on `ARM_MATH_DSP`, so host numbers aren't final.
    4. Lock the arena at measured + 1 kB plus 16-B alignment. Add a boot-time check that `AllocateTensors()` succeeds, otherwise raise a technical alarm or enter a safe state. Add a CI gate that fails if `arena_used_bytes` grows without approval.

    Place the arena in DTCM or TCM where the part has it. The nRF52840 has none, so keep the arena out of SRAM regions that compete with BLE or DMA. Leave weights in flash and measure flash wait states.
12. **Curate the resolver.**
    - Full-window graph: `MicroMutableOpResolver<6>` with `PAD`, `CONV_2D`, `ADD`, `MEAN`, `FULLY_CONNECTED` and `RESHAPE` only if the FC needs it.
    - Streaming graph: swap `PAD` for `CONCATENATION` and `STRIDED_SLICE`.
    - Don't register `QUANTIZE`/`DEQUANTIZE`. A model that regresses to a float island then fails at `AllocateTensors()` instead of silently running float code. This list is also the reviewable SOUP surface for IEC 62304 [S114, H].

*D. Proving bit-exactness*

13. **Golden reference.** The CMSIS-NN README (retrieved 2026-11-30) says CMSIS-NN is bit-exact with TFLite reference kernels. It also warns that TFL and TFLM reference kernels may not be bit-exact with each other, and in that case CMSIS-NN follows TFLM [S74, H repo]. So the canonical golden is **TFLM host reference kernels at the pinned commit**, for example the `tflite_micro` Python interpreter built from that commit [V for the package API]. Run TFLite `OpResolverType.BUILTIN_REF` too, as a reported comparison only, and log any divergence. This sharpens docs/05 §4 and SK14 step 2.
14. **Comparison ladder:**
    - **R1:** TFLM host reference (golden).
    - **T1:** the identical firmware binary (`-mcpu=cortex-m4 -mfpu=fpv4-sp-d16`, CMSIS-NN with DSP path) in an M4-capable emulator such as QEMU `mps2-an386` or an Arm M4 FVP. This runs on every PR [V: confirm the emulator supports DSP instructions]. Corstone-300/310 are M55 and the wrong core for this.
    - **T2:** HIL on the production board at production clock, nightly and per release.

    Compare the int8 output bytes, every block output (exposed as extra outputs in a debug-only build, or via TFLM's layer-by-layer debugger [V]), the DSP int16 output and the int8 input quantization. Also compare episode or alarm decisions. Pass means **0 mismatching bytes** and a matching SHA-256 of the output stream [S74, H; S114, H].
15. **Streaming equivalence test.** If item 9 is adopted, chunked T1/T2 output must equal full-window R1 output byte for byte. The `MEAN` head then runs as a firmware int32 accumulation. Implement it by reusing TFLM's integer mean arithmetic, not a re-derivation, because the rounding mode matters [V].
16. **Mismatch triage checklist:**
    - `CMSIS_NN_USE_SINGLE_ROUNDING` must match the rounding TFLM expects. The README says this flag "may affect the output" and must be mirrored in TFL/TFLM [S74, H]. An unverified forum report says rounding mode varies per op in recent TF (see New sources) [V].
    - The TFLM commit and CMSIS-NN version must be the pair tested together.
    - Requantization multipliers are computed from float scales at `Prepare()` using double arithmetic. Ban `-ffast-math`, `-fsingle-precision-constant` and any double-as-float settings, because a 1-LSB multiplier drift shows up as sparse mismatches [M].
    - The converter version can change the graph, so pin it as toolchain SOUP.

    There is no tolerance by default. If one is ever accepted, report flipped-decision counts on the test set, as SK14 step 5 requires.
17. **Golden vector set.**
    - Patient-derived windows: at least 20 per class and per noise level, from **test-split patients in the committed manifest** (non-negotiable 1). They are PHI or biometric data (non-negotiable 8), so store them access-controlled and commit only their hashes.
    - Synthetic stress vectors, committed in the repo: flatline at the zero-point (lead-off), ±rail saturation, steps, pacing-like spikes, synthetic heart rates of 30 and 250+ bpm, and uniform-random int8 to exercise requantization corner cases.
18. **Pin and SBOM.** Pin the TFLM commit SHA, CMSIS-NN tag, CMSIS-Core, the TF/LiteRT converter version, flatbuffers, and the `arm-none-eabi-gcc` version and flags. Hand these to `sbom-soup-management` (CycloneDX or SPDX). Any change re-triggers item 14 [S95, M; S96, H; S114, H].

**Quantities & assumptions:**
- **Model assumptions** (the brief didn't specify these): Bai-style blocks [S59] with 2 dilated convs each, dilations 1/2/4/8/16, ReLU, BatchNorm folded, length-preserving causal padding, a 1×1 residual conv in block 1, GAP + FC head with ≤ 5 classes, input 1280×1 int8. If each block has only one conv, halve the MACs and parameters below. The peak arena is unchanged.
- **Receptive field:** 1 + 2·6·(1+2+4+8+16) = 373 samples = 2.9 s. With one conv per block it is 187 samples = 1.46 s.
- **Parameters:**
  - Total: about 65 k, which is about 64.8 kB of int8 weights plus about 1.3 kB of int32 biases.
  - Per conv: a 32→32 conv has 7·32·32 = 7,168 weights.
  - Count: 9 such convs, plus the first conv (224) and the 1×1 residual (32).
  - Flash: about 65 kB of model plus TFLM core (~16 kB on M3, docs/05 §1) plus kernels, so roughly 100–130 kB [estimate].
- **MACs per window:** 9 × 1280 × 7,168 + first conv 0.29 M + residual 0.04 M ≈ **82.9 M MAC**.
- **Latency:** at 0.5–1 int8 MAC/cycle on M4F with CMSIS-NN (docs/06, [M]), 83–166 Mcycles.
  - nRF52840 at 64 MHz: **1.3–2.6 s per 10-s window**, central estimate 1.85 s at 0.7 MAC/cycle.
  - Apollo4 at 192 MHz: 0.43–0.86 s.
  - Not measured. The on-target `MicroProfiler`/DWT numbers are a deliverable once a board build exists.
- **Energy (rough, nRF52840):** 1.85 s × ~3.5 mA (docs/06 run-current assumption) per 10 s ≈ **0.65 mA average** for inference alone. Compare about 30 µA for the beat CNN in the docs/06 worked budget.
- **Arena, full-window graph:**
  - One activation: 1280×32 = 40,960 B. The padded tensor at d=16: (1280+96)×32 = 44,032 B.
  - Peak during the last block's second conv: residual x + padded h1 + h2 = **125,952 B**.
  - Add CMSIS-NN scratch (about 1 kB, depends on `ARM_MATH_DSP`), about 2.5 kB of per-channel multipliers and shifts, and interpreter overhead: **about 130 kB**.
  - Worst case with non-aliased Conv1D reshapes: about 167 kB.
- **Arena, chunked streaming (C=128):** about 4 + 7.2 + 4 kB live per layer, giving **about 15 kB** of arena. State totals 192·d B per 32-channel conv, about 11.7 kB across all convs, for **about 27 kB** in all. MACs are the same for non-overlapping windows. With a 2-s hop on overlapping windows, it avoids a 5× recompute.
- **Budget reference:** nRF52840 arena ≤ ~100 kB, nRF52832 ≤ ~16–24 kB (docs/06 §SRAM).

**Cross-domain impacts / conflicts:**
- **HWP:** about 0.65 mA average inference current on a 64 MHz M4F if the model runs on every 10-s window. That likely breaks a multi-day patch budget. It needs gating by signal-quality check (SQI) or the RR-irregularity rule, and/or a faster or more efficient core.
- **TML:** 83 M MAC and 126 kB of arena argue for early downsampling (stride or pooling after block 1 or 2), fewer early channels, or a streaming retrain. The int8 input range may need 16×8.
- **EMB-firmware:** the streaming variant moves about 11.7 kB of state buffers, window-reset logic and the `MEAN` accumulation into firmware. Arena placement interacts with BLE and DMA SRAM.
- **VAL/REG:** zero-history versus carried-history window semantics is a model change. Any switch needs PCCP-mapped non-inferiority per class and subgroup.
- **SEC/privacy:** patient-derived golden vectors are PHI and need access-controlled CI artefacts.

**Risks:**
- **High, technical and safety:** the full-window arena overflows nRF52840-class RAM alongside the BLE stack, giving a runtime allocation failure or a forced architecture change late in the program.
- **High, energy:** the inference duty cycle (13–26%) could undercut the battery-life claim.
- **Medium, parity:** silent rounding-mode skew between TFL, TFLM and CMSIS-NN, or 1-LSB multiplier drift from compiler flags, could flip borderline alarms. This is why item 13 makes TFLM reference the golden and item 16 bans `-ffast-math`.
- **Medium:** a slow CMSIS-NN path for dilated 1×N convs at the pinned commit could multiply latency. Detect it with per-op profiling.
- **Low–Medium:** a `CONCATENATION` quantization-parameter mismatch in the streaming graph breaks equivalence. This is caught by item 15.
- **Regulatory, Medium:** an unpinned converter or emulator version undermines IEC 62304 SOUP evidence [S114].

**New sources:**
- Arm. CMSIS-NN README, "bit-exact with TFL reference kernels… may not be bit-exact… follows TFLM" and the `CMSIS_NN_USE_SINGLE_ROUNDING` option table. <https://github.com/ARM-software/CMSIS-NN/blob/main/README.md>, retrieved 2026-11-30. This is part of the S74 repo, but the specific claim should be recorded. H.
- TensorFlow. TFLM `tensorflow/lite/micro/kernels/cmsis_nn/conv.cc` (`main`), retrieved 2026-11-30. <https://github.com/tensorflow/tflite-micro/blob/main/tensorflow/lite/micro/kernels/cmsis_nn/conv.cc>. H for `main` only.
- Arm. "CMSIS-NN: Add dilation support for conv (#1377)", CMSIS_5 mirror. <https://review.trustedfirmware.org/plugins/gitiles/mirror/ARM-software/CMSIS_5/+/2d81a20d409ee12081a1bfe856c5571c13773b01%5E%21>. M.
- Google AI Developers Forum. "Mixed rounding behavior in quantized model using TFL Interpreter." <https://discuss.ai.google.dev/t/mixed-rounding-behavior-in-quantized-model-using-tfl-interpreter/138662>. V (user report).
- QEMU `mps2-an386` (Cortex-M4) machine documentation. Not retrieved. V.

**Handoffs & open questions:**
- **`tml-biosignal-ml-architect`:** confirm the block layout and dilations, decide on downsampling or a streaming retrain, and settle window semantics (zero-reset or carried history).
- **`tml-quantization-engineer`:** decide between int8 and 16×8 input, supply the calibration-set-locked `.tflite`, and confirm logits output.
- **`emb-firmware-architect`:** own the state buffers, window reset, `MEAN` accumulation and arena placement against the BLE stack.
- **`emb-verification-engineer`:** stand up the R1/T1/T2 parity CI and confirm the M4 emulator's DSP-instruction fidelity.
- **`hwp-power-characterization-engineer`:** measure µJ per inference at production clock.
- **`red-adversarial-ml-tester`:** attack the saturation and edge-case vectors at the int8 boundary.
- **Open questions:**
  - Target MCU and clock. I assumed nRF52840 at 64 MHz.
  - The current CMSIS-NN 1×N or dilated fast-path constraints at the pinned tag.
  - Whether the pinned TFLM uses single or double rounding for each op in this graph.

**Confidence:** medium. The operator, padding and parity methods are well grounded: TFLM `main` and the CMSIS-NN README were checked today. The memory and MAC arithmetic is exact *given my architecture assumptions*. Latency and energy are estimates from [M] throughput figures, nothing has been measured on target, and the per-op rounding and fast-path details at the pinned commit are still [V].
