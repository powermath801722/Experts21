---
name: mcu-aware-architecture
description: "Design ECG/PPG model architectures (DS-CNN, TCN, GBDT, cascades) that fit MCU MAC, peak-SRAM, flash and operator-coverage budgets. Use when proposing or comparing model architectures for on-device inference."
metadata:
  id: SK09
  research: "docs 03"
  sources: "S55, S59, S62, S63"
  artefact: "Candidate architectures + budget sheet"
---

# Mcu Aware Architecture (SK09)

## Procedure
1. State the budget: target core (M4F/M33/M55/+NPU), flash for the model, SRAM for the arena (realistically ≤16–24 kB on 64 kB RAM parts, ≤~100 kB on 256 kB parts), latency and energy per inference.
2. Choose the family:
   - 1-D DS-CNN (Conv1D → Conv2D H=1) as the default. Matched-filter CNNs reach good inter-patient results with ~1.3k params [S55].
   - TCN (dilated causal convs with explicit left padding) for long receptive fields [S59].
   - GBDT/rules on RR + SQI features as the mandatory baseline.
   - Avoid LSTM/attention on M4-class parts.
3. Apply design rules: early downsampling; channels in multiples of 4 (8/16 for Helium/NPU); ReLU/ReLU6; fold BN; global average pooling.
4. Compute MACs and **peak SRAM** (max over layers of live input+output tensors), not just params. Consider TinyNAS/µNAS [S62, S63].
5. Design the cascade: always-on rules/SQI → conditional NN → phone/cloud confirmation.
6. Check every op against the target runtime's kernel list (see `tflm-deployment`).

## Checks
- [ ] MACs, params, peak activation memory and flash estimate per candidate.
- [ ] Baseline comparison on inter-patient + external tests.
- [ ] All ops supported by the target kernels (int8).

## Output
Architecture candidates table (params, MACs, peak SRAM, flash, expected latency) with a recommendation.

## References
`docs/03` §2–5; `docs/04` §6; `docs/06` §6.
