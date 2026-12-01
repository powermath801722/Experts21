# 05 — Inference Runtimes & Operator Support (TFLite Micro / LiteRT, CMSIS-NN, Ethos-U/Vela, ONNX Runtime, alternatives)

---

## 1. Runtime landscape (status as of late 2026)

| Runtime | Target class | Model format | Notes |
|---|---|---|---|
| **TensorFlow Lite for Microcontrollers (TFLM)** | Cortex-M, RISC-V, DSPs, ESP32 | `.tflite` flatbuffer compiled into C array | No OS/dynamic alloc; core runtime ≈ 16 kB on M3; arena allocated statically; reference kernels + optimized kernel backends (CMSIS-NN, Xtensa, ESP-NN, Ethos-U custom op). Google rebranded TFLite as **LiteRT**; Ethos-U integration remains in the TFLM ecosystem (not LiteRT v2) per LiteRT maintainers (GitHub issue #3867). |
| **CMSIS-NN** | Cortex-M (M0…M55/M85) | Library called by TFLM/others | int8 and int16 kernels **bit-exact with TFLM reference**; uses DSP (SMLAD) on M4/M7/M33-with-DSP and **Helium (MVE)** on M55/M85; recent int4-weight kernels; experimental float32/float16 API for Helium. |
| **Arm Ethos-U55/U65/U85 + Vela** | MCU-class NPU paired with M55/M85 | `.tflite` → Vela-optimized `.tflite` with `ethos-u` custom op | Requires **quantized int8 (or int16) activations and weights**; unsupported ops fall back to CPU; Vela memory modes (Shared_Sram, Dedicated_Sram (not U55), Sram_Only); MLIA reports operator placement. U55: 32–256 MACs/cycle. |
| **ExecuTorch** (PyTorch) | Mobile → MCU; Arm Cortex-M + Ethos-U backend via TOSA | `.pte` | 1.0 released Oct 2025; growing Cortex-M/Ethos-U support; check quantizer↔kernel coverage. |
| **ST Edge AI Core / STM32Cube.AI**, **NXP eIQ (TFLM, Glow, Neutron)**, **Ambiq neuralSPOT**, **Alif**, **Edge Impulse EON**, **Renesas RUHMI**, **Maxim/ADI ai8x** (MAX78000/2 CNN accelerator) | Vendor MCUs/NPUs | tflite/onnx/keras import | Often ahead-of-time code generation (no interpreter overhead); vendor op lists differ. |
| **ONNX Runtime** | **Not MCU** — x86/ARM Cortex-A/mobile (ORT Mobile), phones, gateways | `.onnx` / `.ort` | Relevant for the **phone/hub tier** (e.g., confirmatory model on smartphone) and for training-side INT8 QDQ validation; ONNX→MCU paths go through vendor tools (Cube.AI, eIQ Glow, TVM/microTVM — microTVM is no longer actively maintained upstream). |
| **emlearn / m2cgen** | Any C target | sklearn → C | Trees, GBDT, small MLPs for feature-based models. |
| **IREE** | Research/edge | MLIR | Emerging bare-metal support. |

## 2. Operator support pitfalls for ECG/PPG models
| Pattern | Problem | Fix |
|---|---|---|
| `Conv1D` | Lowered to `RESHAPE`/`EXPAND_DIMS` + `CONV_2D` (H=1) | Fine; ensure reshape ops are in resolver; keep NHWC |
| `padding="causal"` | Not a TFLite padding type | Explicit `PAD` (or `ZeroPadding1D`) + VALID |
| Dilated conv | `CONV_2D` dilation supported; some converters emit SpaceToBatch/BatchToSpace | Use TF ≥ 2.x converter; verify graph in Netron |
| BatchNorm | Must be folded | Train-time fuse or converter folds if pattern matches; check for stray `MUL/ADD` |
| Swish/GELU/SiLU | int8 `HARD_SWISH` exists; GELU int8 support limited | Use ReLU/ReLU6/HardSwish |
| LayerNorm, Softmax over long seq | Decomposed into many ops, int8 accuracy loss | Avoid on M4; int16 path or CPU float |
| LSTM/GRU | TFLM `UNIDIRECTIONAL_SEQUENCE_LSTM` int8/int16 hybrid; GRU unrolled; NPU usually CPU fallback | Prefer TCN |
| `RESIZE`, `GATHER`, `TRANSPOSE` (multi-lead re-ordering) | Slow / CPU fallback on NPU | Reorder in DSP code before inference |
| Dynamic shapes | Unsupported in TFLM | Fixed window sizes; streaming by state buffers |
| Float ops in "int8" model | Converter leaves `DEQUANTIZE`/`QUANTIZE` around unsupported ops | Use `inference_input_type=int8`, `supported_ops=[TFLITE_BUILTINS_INT8]` to make conversion fail loudly |
| PyTorch export | ONNX→TF conversions (onnx2tf) may produce transposes/float islands | Use AI Edge Torch / ExecuTorch Arm quantizer; inspect op list |

**Practice:** build with `MicroMutableOpResolver<N>` listing only needed ops (code-size savings 10s of kB and an explicit, reviewable SOUP surface for IEC 62304).

## 3. Memory model (TFLM)
- **Flash**: model flatbuffer (weights + graph) + runtime + kernels.
- **SRAM arena**: activations (planned by greedy memory planner, reusing buffers), persistent tensors (per-channel quant params, scratch), variable tensors (RNN state).
- Peak arena ≈ max over layers of concurrently live tensors; use `MicroInterpreter::arena_used_bytes()` and `RecordingMicroAllocator` to size precisely.
- Offline memory planning (`OfflineMemoryAllocation` metadata) and Vela's tensor allocation can reduce arena further.
- Place arena in fastest SRAM (TCM/DTCM on M7/M55); weights may stay in flash (XIP) — on some parts (e.g., nRF54L RRAM, STM32 with ART accelerator) flash reads stall; measure.

## 4. Profiling & verification
- TFLM `MicroProfiler` per-op ticks; DWT cycle counter (`DWT->CYCCNT`) for end-to-end.
- Arm Virtual Hardware / Corstone-300/310/320 FVPs for CI on M55+U55/U85 without boards.
- **Bit-exactness test**: PC TFLite interpreter with `OpResolverType.BUILTIN_REF` vs TFLM on target. CMSIS-NN is designed to be bit-exact with TFLM reference kernels; deviations should be investigated (version mismatch, rounding mode).
- Treat runtime + kernels as **SOUP/OTS software** (IEC 62304 §8.1.2, FDA OTS guidance): pin versions/commit hashes, record known anomalies (GitHub issues), include in SBOM (cybersecurity 524B).

## 5. Choosing a stack
| Situation | Recommendation |
|---|---|
| nRF52/nRF53/nRF54, STM32L4/U5, Apollo4 (M4F/M33) | TFLM + CMSIS-NN, INT8; or vendor AOT (Cube.AI / neuralSPOT) for lower overhead |
| Alif Ensemble, STM32N6 (Neural-ART), NXP MCX N (Neutron), Corstone-based (M55+U55/U85) | TFLM + Ethos-U via Vela (Arm) or vendor NPU compiler; design for 100% NPU op coverage (check with MLIA / vendor analyzer) |
| MAX78000/2 | ai8x-training/synthesis (PyTorch QAT, weights in dedicated CNN memory) |
| Feature-based / GBDT | emlearn → plain C, MISRA-checkable |
| Phone / bedside hub | ONNX Runtime Mobile, Core ML, LiteRT GPU/NPU delegate |

## Sources
- David et al., "TensorFlow Lite Micro: Embedded machine learning for TinyML systems," MLSys 2021.
- TFLM repository <https://github.com/tensorflow/tflite-micro>; LiteRT docs <https://ai.google.dev/edge/litert>.
- LiteRT issue "Usage of LiteRT with an Ethos-U55 accelerator" #3867, <https://github.com/google-ai-edge/litert/issues/3867>.
- Lai, Suda, Chandra, "CMSIS-NN: Efficient neural network kernels for Arm Cortex-M CPUs," arXiv:1801.06601, 2018; <https://github.com/ARM-software/CMSIS-NN>.
- Arm Vela compiler <https://pypi.org/project/ethos-u-vela/>; Zephyr TFLM Ethos-U sample <https://docs.zephyrproject.org/latest/samples/modules/tflite-micro/tflm_ethosu/README.html>; Arm MLIA learning path <https://learn.arm.com/learning-paths/embedded-and-microcontrollers/analyze-ethos-u-models-with-mlia/>.
- ExecuTorch <https://pytorch.org/executorch/>; ONNX Runtime <https://onnxruntime.ai/>.
- Banbury et al., "MLPerf Tiny benchmark," NeurIPS Datasets & Benchmarks 2021.
- FDA, "Off-The-Shelf Software Use in Medical Devices" guidance (2019, updated 2023).
