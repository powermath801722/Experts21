---
name: causal-fixed-point-dsp
description: "Design causal, fixed-point (Q15/Q31) ECG/PPG filter chains with a bit-matched Python reference and golden vectors. Use when specifying or changing any filtering, baseline removal or band-limiting stage."
metadata:
  id: SK04
  research: "docs 02"
  sources: "S40, S54"
  artefact: "Filter spec + golden vectors"
---

# Causal Fixed Point Dsp (SK04)

## Purpose
Make sure the signal the model sees in firmware is exactly the signal it was trained on.

## Procedure
1. Pick bandwidth by intent: ECG monitoring ~0.5–40 Hz; diagnostic 0.05–150 Hz; QRS detection channel 5–15 Hz; PPG HR/AF ~0.5–8 Hz. [S40]
2. Baseline: causal 2nd-order HPF biquad, or the two-stage median filter (200 ms + 600 ms, latency ≈300 ms). Powerline: 50/60 Hz notch (Q≈30) or adaptive LMS.
3. Implement with CMSIS-DSP (`arm_biquad_cascade_df1_q15/q31`, `arm_fir_q15`) and port **the same arithmetic** to Python (integer ops, same rounding/saturation).
4. Record AFE settings (gain, on-chip filters, ADC LSB). They are part of the model input specification.
5. Generate golden vectors: fixed input records → reference outputs per stage.
6. State latency per stage and in total.

## Checks
- [ ] No zero-phase (`filtfilt`) processing anywhere in the training pipeline.
- [ ] Python reference vs firmware output: bit-exact, or a documented tolerance with justification.
- [ ] Overflow/saturation tested at maximum ADC amplitude and with large baseline offsets.

## Output
Filter specification (coefficients in Q format, structure, latency) plus golden-vector files.

## References
`docs/02` §1, §2.1–2.2, §5; [S40, S54].
