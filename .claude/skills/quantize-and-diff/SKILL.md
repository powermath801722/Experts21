---
name: quantize-and-diff
description: "Quantize ECG/PPG models (INT8 PTQ, QAT, 16x8, mixed INT4) with a curated calibration set and report per-class FP32-vs-quantized deltas. Use whenever a model is converted for MCU deployment or its quantization recipe changes."
metadata:
  id: SK10
  research: "docs 04"
  sources: "S64, S65, S66, S67"
  artefact: "Quantized model + delta report"
---

# Quantize And Diff (SK10)

## Procedure
1. Follow the TFLite int8 spec: weights int8 symmetric per-channel (zero_point 0); activations int8 asymmetric per-tensor; bias int32 [S64, S65].
2. **Calibration set** (100–1,000 windows, training patients only) covering all classes (including large V beats), noise levels, amplitudes, leads and devices. Use percentile or MSE range estimation when outliers exist. Version it.
3. Full-integer PTQ with `supported_ops=[TFLITE_BUILTINS_INT8]` and int8 input/output, so conversion fails loudly on float islands.
4. Compare FP32 vs INT8 **per class** (Se, +P, F1), AUC, calibration (ECE) and false alarms/day on the inter-patient test and the external DB.
5. Escalate: if any class drops >1 pp sensitivity or AUC drops >0.005, run QAT. Use 16×8 for regression heads or high-dynamic-range inputs. Use INT4 weights only on large middle layers for flash relief [S66, S67].
6. Run per-layer sensitivity (quantization debugger) to find layers to keep at higher precision.

## Checks
- [ ] Calibration data ⊂ training patients.
- [ ] Per-class delta table present; overall accuracy alone is not accepted.
- [ ] Converted graph contains no unintended float ops.

## Output
Quantized `.tflite`, a delta report (table FP32 vs INT8 per class/subgroup) and the calibration-set manifest.

## References
`docs/04` §1–2, §5.
