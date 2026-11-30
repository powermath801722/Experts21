# 04 — Model Compression & Quantization Trade-offs

> FP32 → INT8/INT4, PTQ vs QAT, structured pruning, knowledge distillation — and how each interacts with clinical metrics (especially **minority-class sensitivity**).

---

## 1. Quantization fundamentals (TFLite / CMSIS-NN integer spec) [H]
- Affine mapping: `real = scale × (q − zero_point)`.
- **TFLite int8 spec** (Jacob et al., CVPR 2018; TFLite quantization spec):
  - Weights: int8, **symmetric** (zero_point = 0), **per-channel (per-axis)** for Conv/DepthwiseConv, per-tensor for FC (per-channel FC is supported in newer versions).
  - Activations: int8, **asymmetric**, per-tensor.
  - Bias: int32 with scale = input_scale × weight_scale.
  - Requantization via fixed-point multiplier + shift (no float at runtime) → bit-exact between TFLM reference kernels and CMSIS-NN.
- **16×8 mode** (int16 activations, int8 weights): TFLite experimental `EXPERIMENTAL_TFLITE_BUILTINS_ACTIVATIONS_INT16_WEIGHTS_INT8`; supported for many ops in TFLM and CMSIS-NN (`_s16` kernels) and by Ethos-U. Useful when the input signal has high dynamic range (raw ECG with baseline, PPG DC+AC) or for regression heads (HR, BP).
- **INT4 weights**: TFLM supports packed int4 weights for some kernels (Conv/FC) by unpacking at runtime; CMSIS-NN has added int4-weight (`s4`) convolution/FC kernels in recent releases. Benefit is mainly **flash halving**; compute speed-up is limited on M4 (unpack cost). Verify kernel coverage for your exact versions before committing.
- Binary/ternary networks: research-grade for ECG; large accuracy loss on inter-patient S beats; not recommended for clinical claims.

## 2. PTQ vs QAT

| Aspect | PTQ (post-training, full-integer) | QAT (quantization-aware training) |
|---|---|---|
| Effort | Converter + **representative dataset** (100–1,000 windows) | Fake-quant nodes, STE gradients, fine-tune epochs |
| Typical ECG/PPG CNN loss (overall acc.) | 0–1 pp for ≥ 20k-param CNNs [M] | ≤ 0.3 pp; recovers small models |
| Where loss concentrates | **Minority classes (S, F), boundary rhythms, noisy inputs**, regression tails | Same, smaller |
| Risks | Calibration set unrepresentative → clipped ranges | Train/deploy op mismatch if converter fuses differently than training graph |
| Best for | Models > ~20k params, INT8 | Models < 10k params, INT4 weights, 16×8 regression |

Evidence anchors:
- TinyML arrhythmia on ultra-low-cost MCU (Cuevas-Rodriguez et al., 2025, PMC13203760): INT8 21.9 kB, 97.6% acc, −0.7 pp vs FP32, 74% memory reduction [H, from abstract table].
- ArrythML (arXiv:2606.02256, 2026): QAT INT8 autoencoders on ESP32-S3/TFLM, ~180 kB, 9 ms latency, recall 84% / F1 79% after filtering ambiguous cases — shows realistic inter-record numbers once evaluation is honest [H, abstract].
- General: Krishnamoorthi 2018 whitepaper; Nagel et al. 2021 "A white paper on neural network quantization" (AdaRound, bias correction, cross-layer equalisation — all help PTQ on depthwise-heavy nets).

### 2.1 Calibration-set design (often overlooked)
- Must contain **all rhythm classes, noise levels, amplitude ranges, leads/devices**. A calibration set of clean sinus rhythm under-estimates activation ranges → saturation on large ectopic beats (V beats have larger amplitude/width) → **V/F sensitivity drop**.
- Use percentile (99.9–99.99%) or MSE/KL range estimation rather than min/max when outliers exist.
- Lock and version the calibration set as a design input (PCCP modification protocols must specify it).

### 2.2 Input quantization
- Quantize the model input explicitly (int8/int16). Define the analog→digital→model scaling chain end-to-end: ADC LSB (µV) → filter gain → normalization → input scale/zero-point. A change in AFE gain is a **model input change** under change control.

### 2.3 Verification after quantization
1. Compare FP32 vs INT8 **per-class** Se/+P on inter-patient test and external DB; confusion-matrix delta.
2. **Bit-exact check**: TFLite interpreter (with reference kernels) on PC vs. target (TFLM + CMSIS-NN) on golden vectors → identical int8 outputs expected; document any tolerance.
3. Sensitivity analysis per layer (TF Model Optimization debugger / `tf.lite.experimental.QuantizationDebugger`) to find layers to keep at int16.

## 3. Pruning
| Type | Flash | Latency on CMSIS-NN/TFLM | Notes |
|---|---|---|---|
| Unstructured (magnitude) 50–90% | Saves only if stored compressed (TFLM supports some compression schemes; Vela compresses weights for Ethos-U) | **No speed-up** — dense kernels | Good for Ethos-U (weight compression + zero-skipping partial), little benefit on M4 |
| **Structured (channel/filter)** | Proportional | **Proportional MAC reduction** | Preferred for MCU; use L1-norm or Taylor importance; fine-tune after |
| N:M sparsity (2:4) | — | Needs HW support (not on Cortex-M/Ethos-U55) | Not applicable today |

Pruning combined with QAT: prune → fine-tune → QAT → convert. Re-verify minority classes; pruning disproportionately removes features used only by rare classes ("forgetting" of tails — Hooker et al., "What do compressed deep neural networks forget?", 2019).

## 4. Knowledge distillation (KD)
- Hinton et al. 2015 soft-target KD; for ECG use teacher trained on large corpora (Icentia11k, CODE, PTB-XL + Chapman) → student < 50k params.
- Variants: feature/intermediate distillation (FitNets), **class-balanced KD** (weight S/F classes), multi-teacher (12-lead teacher → single-lead student — "lead knowledge distillation", e.g., teacher sees 12-lead, student sees Lead I), self-distillation.
- KD + QAT jointly (teacher in FP32, student fake-quant) often beats sequential.
- Validate that the student inherits **calibration**, not only accuracy.

## 5. Decision recipe
1. Train FP32 student with distillation + class-balanced loss; establish inter-patient + external metrics.
2. Structured prune to hit MAC/latency budget (see `06-hardware-and-power.md`).
3. PTQ INT8 with curated calibration set. If any per-class Se drops > 1 pp or AUC > 0.005 → QAT.
4. If flash-bound: INT4 weights on large layers only (mixed precision), keep first/last layers INT8 (or int16 activations at input).
5. Bit-exact on-target verification; record model card (params, MACs, arena size, flash, latency, energy/inference, per-class metrics FP32 vs INT8).

## 6. Typical budgets (order-of-magnitude)
| Model | Params | MAC/inference | INT8 flash | Arena SRAM | M4F @ 64 MHz latency (CMSIS-NN) |
|---|---|---|---|---|---|
| Matched-filter / tiny CNN beat classifier | 1–5k | 50–300k | 2–8 kB | 2–8 kB | < 5 ms |
| DS-CNN rhythm, 30 s @ 128 Hz | 20–80k | 1–5 M | 25–90 kB | 15–40 kB | 20–150 ms |
| ResNet-lite 10 s @ 250 Hz | 150–500k | 10–50 M | 160–520 kB | 40–120 kB | 0.3–1.5 s (→ M55/NPU) |

Latency assumes ~0.5–1 effective int8 MAC/cycle on M4 with CMSIS-NN (SMLAD dual 16-bit MAC, minus unpack/overhead) [M]; measure, don't assume.

## Sources
- Jacob et al., "Quantization and training of neural networks for efficient integer-arithmetic-only inference," CVPR 2018.
- TensorFlow Lite 8-bit quantization specification, <https://ai.google.dev/edge/litert/models/quantization_spec>.
- Krishnamoorthi, "Quantizing deep convolutional networks for efficient inference: A whitepaper," arXiv:1806.08342, 2018.
- Nagel et al., "A white paper on neural network quantization," arXiv:2106.08295, 2021.
- Hinton, Vinyals, Dean, "Distilling the knowledge in a neural network," arXiv:1503.02531, 2015.
- Hooker et al., "What do compressed deep neural networks forget?" arXiv:1911.05248.
- Han, Mao, Dally, "Deep compression," ICLR 2016.
- Cuevas-Rodriguez et al., "Real-Time Cardiac Arrhythmia Classification Using TinyML on Ultra-Low-Cost Microcontrollers," PMC13203760.
- "ArrythML: An Autoencoder-Based TinyML Approach for On-Device Arrhythmia Detection," arXiv:2606.02256, 2026.
- Arm CMSIS-NN, <https://github.com/ARM-software/CMSIS-NN> (int8/int16 TFLM-bit-exact kernels; experimental float API for Helium).
