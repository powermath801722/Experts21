---
name: structured-pruning
description: "Apply structured (channel/filter) pruning to ECG/PPG models and audit tail-class forgetting. Use when a model exceeds MAC/latency budget on MCU."
metadata:
  id: SK12
  research: "docs 04"
  sources: "S69, S70"
  artefact: "Pruned model + forgetting audit"
---

# Structured Pruning (SK12)

## Procedure
1. Prefer **structured** pruning. Unstructured sparsity gives no speed-up with dense CMSIS-NN kernels and saves flash only if stored compressed (Ethos-U/Vela can compress weights).
2. Rank channels by L1 norm or Taylor importance; prune iteratively (e.g., 10–20% per step), fine-tuning each step.
3. Recompute MACs, peak SRAM and latency after each step.
4. Run the **forgetting audit**: compressed nets lose rare-class performance first [S69]. Track S/F/V sensitivity and subgroup metrics at each step.
5. Then quantize (see `quantize-and-diff`).

## Checks
- [ ] Per-class sensitivity curve vs pruning ratio.
- [ ] Latency measured, not assumed.

## Output
Pruned model and a forgetting-audit table (ratio × MACs × per-class Se).

## References
`docs/04` §3; [S69, S70].
