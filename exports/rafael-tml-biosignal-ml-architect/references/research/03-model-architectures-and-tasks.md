# 03 — Model Architectures & Task Formulations for Tiny Biosignal Inference

> How to frame each clinical task and which architecture families fit sub-MB flash / sub-256 kB SRAM budgets.

---

## 1. Task taxonomy

| Task | Input | Output | Decision cadence | Typical tiny model |
|---|---|---|---|---|
| Beat classification (AAMI N/S/V/F) | 0.5–1 s window around R + RR features | 4–5 classes | Per beat (~1–3 Hz) | 1-D CNN 1–50k params |
| Rhythm classification (AF, flutter, VT, brady/tachy, pauses) | 5–30 s single/multi-lead | multi-label | Every 5–30 s | 1-D CNN/TCN 20–300k params; RR-feature GBDT |
| AF from PPG | 30–60 s PPG (+ACC) or IBI sequence | AF / non-AF / poor quality | Opportunistic at rest | IBI-feature MLP or small CNN; DeepBeat-style multitask |
| Shockable-rhythm / VT-VF | 4–8 s ECG | shockable / not | 1–2 s hop | CNN; must meet AHA AED performance goals (VF Se > 90%, NSR Sp > 99%) |
| HR / HRV under motion | 8 s PPG + ACC | bpm | 2 s hop | CNN/TCN regressor; spectral tracker |
| Respiratory rate | 32–64 s PPG/ECG | breaths/min | 15–30 s | Feature fusion; tiny CNN |
| Hemodynamic deterioration | Minutes–hours of trends (HR, RR, SpO₂, PI, PAT, HRV) | risk score / alert | 1–15 min | GBDT/logistic on features; tiny GRU/TCN on trends |
| Signal quality | window | good/acceptable/unfit | every window | Rules or < 5k-param MLP |

**Architectural principle:** decompose into a **cascade** — always-on cheap stage (rules/SQI/RR statistics, µW) → conditional NN stage (mW for ms) → optional phone/cloud confirmation. Most energy-optimal published systems use this "wake-up" pattern.

## 2. Architecture families that map well to MCU runtimes

### 2.1 1-D CNNs (default)
- Conv1D implemented as Conv2D with H=1 in TFLite / CMSIS-NN; depthwise-separable 1-D convs cut MACs 5–10× with small accuracy cost.
- Patient-specific 1-D CNN (Kiranyaz, Ince, Gabbouj, *IEEE TBME* 2016): tiny, but relies on per-patient training data (intra-patient protocol — not a generalisation claim).
- Matched-filter CNN (Farag 2023): 1,267 params, inter-patient MITDB DS2 98.2% acc — demonstrates the floor of model size for beat classification.
- Residual 1-D CNNs (Hannun 2019; Ribeiro 2020) are teacher-class (millions of params, ~10⁸–10⁹ MAC per 10 s).

### 2.2 Temporal Convolutional Networks (TCN)
- Dilated causal convolutions give long receptive fields with constant memory; streaming-friendly (buffer only the dilation history).
- ECG-TCN (Ingolfsson et al., AICAS 2021) deployed on GAP8/RISC-V parallel MCU and Cortex-M for 5-class arrhythmia at sub-mJ/inference [V].
- Caveat: TFLM has no "causal" padding — implement as explicit left-padding + VALID conv; dilation supported in Conv2D.

### 2.3 Recurrent models
- LSTM/GRU are natural for IBI sequences but: TFLM supports `UNIDIRECTIONAL_SEQUENCE_LSTM` (int8/int16 hybrid paths), GRU typically gets unrolled into primitive ops; CMSIS-NN has an LSTM kernel (s8/s16); Ethos-U support is limited. **Prefer TCN/CNN** unless state size is tiny.

### 2.4 Attention / Transformers
- Self-attention cost is O(T²); for 10 s @ 250 Hz use patching (e.g., 25-sample tokens → 100 tokens). Softmax/LayerNorm/GELU int8 support is uneven; often fall back to float or CPU. Use as **teachers** or on M55/NPU-class parts only.

### 2.5 Classical ML
- Gradient-boosted trees / random forests on RR + morphology + SQI features: microsecond inference, KB-scale, interpretable, easy to verify. Tools: **emlearn**, m2cgen, TreeLite → C code.
- Should be the **baseline every NN must beat** on inter-patient + external tests; for PPG-AF at rest, IBI-feature models are very competitive.

### 2.6 Foundation / self-supervised pre-training (teacher side)
- Contrastive (CLOCS, Kiyasseh 2021), masked-autoencoder and large ECG/PPG foundation models (e.g., Apple's PPG/ECG foundation models trained on Apple Heart & Movement Study data, Abbaspourazad et al., ICLR 2024 [M]) produce strong representations; distil task heads into MCU students. Check licences — many weights are not released.

## 3. Hardware-aware NAS & design rules
- **MCUNet / TinyNAS** (Lin et al., NeurIPS 2020) — jointly optimise architecture and memory schedule; **peak SRAM = largest (input + output) activation pair** at any layer, not total params.
- µNAS (Liberis et al., 2021), DNAS with latency LUTs; Arm's ML Inference Advisor (MLIA) for Ethos-U compatibility/perf estimates.
- Rules of thumb for Cortex-M4F + CMSIS-NN:
  - Keep channel counts multiples of 4 (SIMD packing) — 8/16 even better for M55/Helium and Ethos-U.
  - Prefer ReLU/ReLU6 (fused for free) over Swish/GELU.
  - Fold BatchNorm into conv weights before quantization.
  - Downsample early (stride 2–4 in first layers) — the first layer at full sampling rate dominates activation memory.
  - Global average pooling instead of large dense layers (flash savings).
  - Avoid ops outside the target's kernel list (see `05-inference-runtimes-and-operators.md`).

## 4. Output post-processing (clinically decisive)
- **Temporal smoothing**: median/majority over k windows; hidden-Markov or hysteresis (e.g., declare AF after 3 of 4 positive 30-s windows; clear after 2 negative).
- **Episode logic** matched to clinical definitions: AF episodes ≥ 30 s (HRS/EHRA definition for device-detected AF); pause ≥ 3 s; VT ≥ 3 consecutive V beats at > 100 bpm (sustained ≥ 30 s).
- **Calibration**: temperature scaling on validation set *after quantization*; required if thresholds are tuned for PPV.
- **Abstention**: output "unclassifiable" when SQI fails or softmax entropy high; count abstentions in performance reporting.

## 5. Mapping tasks → suggested starting points

| Task | Start with | Upgrade path |
|---|---|---|
| Beat classification (patch) | Pan-Tompkins + RR features + 4-layer DS-CNN (~10–30k params, INT8) | Distil from ResNet teacher pre-trained on Icentia11k |
| AF from single-lead ECG | RR-irregularity (COSEn/NRMSSD) rule + 1-D CNN on 30 s @ 128 Hz | Multitask (AF + noise + other) trained on CinC2017 + LTAFDB + Icentia |
| AF from wrist PPG | ACC stillness gate → IBI features → GBDT | CNN on raw PPG with quality head; ECG confirmation workflow |
| Multi-lead (patch with 2–3 leads) | Lead-wise shared CNN encoder + late fusion | Train with lead dropout to tolerate lead-off |
| Hemodynamic deterioration | On-device feature extraction (HR, RR, SpO₂, PI, PAT, HRV) → phone/cloud model | On-device trend model with PCCP-governed thresholds |

## Sources
- Kiranyaz, Ince, Gabbouj, "Real-time patient-specific ECG classification by 1-D convolutional neural networks," *IEEE TBME* 63(3), 2016.
- Hannun et al., *Nat Med* 2019; Ribeiro et al., *Nat Commun* 2020.
- Bai, Kolter, Koltun, "An empirical evaluation of generic convolutional and recurrent networks for sequence modeling," arXiv:1803.01271 (TCN).
- Ingolfsson et al., "ECG-TCN: Wearable cardiac arrhythmia detection with a temporal convolutional network," IEEE AICAS 2021.
- Lin et al., "MCUNet: Tiny deep learning on IoT devices," NeurIPS 2020; Liberis, Dudziak, Lane, "µNAS," EuroMLSys 2021.
- Kiyasseh, Zhu, Clifton, "CLOCS: Contrastive learning of cardiac signals across space, time, and patients," ICML 2021.
- Abbaspourazad et al., "Large-scale training of foundation models for wearable biosignals," ICLR 2024.
- Torres-Soto & Ashley, "Multi-task deep learning for cardiac rhythm detection in wearable devices," *npj Digit Med* 3:116, 2020.
- Kirchhof et al., 2016 ESC AF guidelines / Hindricks et al., 2020 ESC AF guidelines (30 s AF episode definition); Joglar et al., 2023 ACC/AHA/ACCP/HRS AF guideline.
- Kerber et al., "Automatic external defibrillators for public access defibrillation: recommendations for specifying and reporting arrhythmia analysis algorithm performance," *Circulation* 95:1677, 1997.
- emlearn: <https://github.com/emlearn/emlearn>.
