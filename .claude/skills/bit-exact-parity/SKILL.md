---
name: bit-exact-parity
description: "Prove bit-exact (or documented-tolerance) parity of DSP and neural-network outputs between the Python reference and the target firmware, as a CI job. Use after any change to DSP, model, runtime, compiler, AFE config or MCU."
metadata:
  id: SK14
  research: "docs 02, 04, 05"
  sources: "S72, S74, S114"
  artefact: "Parity CI job + evidence"
---

# Bit Exact Parity (SK14)

## Procedure
1. Select golden inputs: fixed records covering each class, noise levels, edge cases (saturation, lead-off, very high or low HR).
2. Reference: Python DSP port plus the TFLite interpreter with **reference kernels** (`BUILTIN_REF`).
3. Target: firmware on HIL, or Arm Corstone FVP / QEMU in CI. Capture int8 model outputs and intermediate DSP outputs.
4. Compare element-wise. The expectation is **exact** equality for CMSIS-NN vs TFLM reference. Investigate any mismatch (version skew, rounding mode, compiler flags).
5. If a tolerance is unavoidable, document its bound, its clinical impact (flipped decisions on the test set) and its approval.
6. Wire it into CI as a required check. Archive the reports as IEC 62304 verification evidence.

## Checks
- [ ] Mismatch count = 0, or tolerance documented with flipped-decision count.
- [ ] Runs on every relevant change (DSP, model, runtime, toolchain, AFE).

## Output
Parity CI job definition plus a parity report (inputs, versions, mismatches, verdict).

## References
`docs/02` §5; `docs/04` §2.3; `docs/05` §4; [S114].
