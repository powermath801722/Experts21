---
name: tflm-deployment
description: "Convert and deploy ECG/PPG models to microcontrollers with TFLite Micro + CMSIS-NN, Ethos-U/Vela or vendor AOT tools: operator audit, resolver, arena sizing, profiling. Use when packaging a model for firmware."
metadata:
  id: SK13
  research: "docs 05"
  sources: "S72, S74, S75"
  artefact: "Firmware-ready model package"
---

# Tflm Deployment (SK13)

## Procedure
1. Convert to `.tflite` (int8 builtins only). Inspect the graph in Netron. Replace unsupported patterns:
   - `padding='causal'` → explicit PAD + VALID.
   - GELU/Swish → ReLU/HardSwish.
   - LayerNorm/long Softmax → avoid on M4.
   - LSTM → prefer TCN.
   - Transposes/gathers → do them in DSP code.
2. Build with `MicroMutableOpResolver<N>` listing only the required ops (code size and SOUP surface).
3. Size the arena with `RecordingMicroAllocator` / `arena_used_bytes()`, add margin, and place it in the fastest SRAM.
4. CPU path: link the CMSIS-NN optimized kernels (bit-exact with TFLM reference [S74]).
5. NPU path (Ethos-U55/65/85): `vela --accelerator-config ethos-u55-<macs>` plus a memory mode. Check placement with Arm MLIA, aiming for 100% NPU ops [S75]. Ethos-U requires quantized int8/int16 and lives in TFLM, not LiteRT v2.
6. Profile per op (`MicroProfiler`, DWT cycle counter). Record latency at the production clock.
7. Pin versions: TFLM commit, CMSIS-NN version, Vela version.

## Checks
- [ ] No float ops or unexpected QUANTIZE/DEQUANTIZE.
- [ ] Arena size measured.
- [ ] Versions pinned and handed to `sbom-soup-management`.

## Output
Model package: C array, resolver list, arena size, per-op profile, versions.

## References
`docs/05` §1–5.
