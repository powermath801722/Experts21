# s02-ecg-dsp-chain

- **Asked:** `sig-ecg-dsp-engineer` (SIG-1 ECG DSP Engineer)
- **Mode:** single · `claude -p --agent sig-ecg-dsp-engineer`
- **Status:** ok · 291s · turns 8 · cost $1.0933454
- **Specialists consulted:** —

## Prompt

> Specify a causal fixed-point ECG front end for a 250 Hz single-lead patch on Cortex-M4F: baseline removal, 50/60 Hz handling, QRS-detection band, Q-format per stage, total latency, and how to keep training data bit-identical to firmware.

## Answer

I couldn't reach the CMSIS-DSP docs through the proxy, and running code was blocked, so I'm writing the spec from the repo docs and hand calculations.

## SIG-1 ECG DSP Engineer: report

**Answer:** I recommend a fully integer chain at fs = 250 Hz with two outputs. The first is the model/strip channel at 0.5–40 Hz. The second is the QRS channel at 5–15 Hz, feeding a Pan-Tompkins detector re-derived for 250 Hz [S36, S40]. Baseline removal uses one 2nd-order Butterworth high-pass biquad at 0.5 Hz in Q31 with a 64-bit accumulator. On lead-on or after saturation, its state is loaded with the current DC value so no transient appears. Mains interference is handled by two fixed IIR notches at 50 and 60 Hz (Q = 30), both always on, followed by a 4th-order Butterworth low-pass at 40 Hz. Using both notches everywhere means there is one input spec and one golden-vector set for every region. Delay through the DSP is about 12 ms on the model channel and about 0.13 s on the detector path. R-to-detection latency is about 0.15–0.25 s, a beat-level decision is ready about 0.46 s after the R-peak (about 1.25 s at 60 bpm if post-RR is used), and search-back can take up to about 1.66×RR. To keep training data bit-identical, the firmware C sources are compiled for the host and used to generate all training tensors, checked against an independent integer Python port. The chain runs on whole records at ADC-code level, and augmentation is applied before the chain. A DSP hash is written into both the dataset and the model manifest, and the parity check runs in CI. None of this has been run yet: there are no coefficients from tooling, no golden vectors and no bxb results.

**Recommendations:**

1. **The spec (v0.1). All filters are causal; no filtfilt anywhere** [S40, S54] (M: design is derived; coefficients computed by hand and must be regenerated with tooling)

| # | Stage | Implementation | Q-format in → out | Key numbers | Delay at QRS frequencies |
|---|---|---|---|---|---|
| 0 | AFE (e.g. ADS1292R, 24-bit) | AFE register dump hashed into the input spec | code24 → Q31 = `code << 6` (2 guard bits, the CMSIS q31 rule) | Full scale ±VREF/gain, e.g. ±403 mV at gain 6 [S79, V] | Decimator: AFE-specific, V |
| 1 | Baseline HPF, 0.5 Hz, Butterworth, 2nd order | `arm_biquad_cas_df1_32x64_q31`, 1 stage, postShift = 1 | Q31 → Q31 | b = [0.991153, −1.982306, 0.991153], a1 = −1.982236, a2 = 0.982385 (CMSIS stores −a1, −a2); pole radius 0.9912; DC noise gain ≈ 6.7k (+76.5 dB) | ≈1 ms at 10 Hz; 0.13 s at 1 Hz |
| 2 | Notches at 50 and 60 Hz, Q = 30 | `arm_biquad_cascade_df1_q31`, 2 stages | Q31 → Q31 | 50 Hz: b0 = 0.984397, b1 = −0.608389, a2 = 0.968793. 60 Hz: b0 = 0.983638, b1 = −0.123527, a2 = 0.967276. Ring time constant τ ≈ 0.25 s | ≈0 |
| 3 | LPF 40 Hz, Butterworth, 4th order | df1_q31, 2 stages | Q31 → Q31 | −10 dB at 50 Hz, −19 dB at 60 Hz, −60 dB at 100 Hz | ≈10 ms (≈2.5 samples) |
| 4 | Physical normalisation | `y15 = SSAT16((y31·G + 2^(sh−1)) >> sh)` | Q31 → **Q15 at 1 µV/LSB** (±32.8 mV full scale) | G and sh are a calibrated per-AFE constant | 0 |
| 5 | QRS BPF, 5–15 Hz, Butterworth, 4th order | `arm_biquad_cascade_df1_q15`, 2 stages | Q15 → Q15 (saturating) | Design: `butter(2,[5,15],'bandpass',fs=250,output='sos')`, then quantise | ≈45 ms |
| 6 | Derivative | `d = (2x[n] + x[n−1] − x[n−3] − 2x[n−4]) >> 3` | Q15 → Q15 | — | 8 ms |
| 7 | Square | `s = (uint32)(d·d) >> 5` | → u32 | Maximum 2^25 | 0 |
| 8 | Moving-window integrator (MWI) | Running sum over N = 38 samples (152 ms), add newest and subtract oldest, no divide | u32 | ≤ 38·2^25 < 2^31 | ≈74 ms |
| 9 | Pan-Tompkins decision logic | All integer | — | SPKI += (PEAKI − SPKI) >> 3; T1 = NPKI + ((SPKI − NPKI) >> 2); T2 = T1 >> 1; refractory 50 samples; T-wave check at 90 samples; search-back when RR > (RR_avg·425) >> 8 (= 1.660×); 2 s learning phase [S36] | — |
| 10 | Fiducial | Find the maximum \|x\| on the stage-4 channel within ±25 samples of (detection − D), where D ≈ 32 samples | — | Beat time is an integer sample index (4 ms) | — |

2. **Why Q31 and not Q15 or f32 for the high-pass** (M, computed). With Q15 state, the noise gain of +76.5 dB leaves quantisation noise only about 14 dB below full scale. With f32 and a 300 mV electrode offset, the error is about ulp(0.3 V) × 6.7k, which is roughly 100 µV in the worst case. With Q31 and 2 guard bits, the error is ≤ 5 µV and the truncation bias is about 2.5 µV DC. Never use the `_fast_q31` variants on low-frequency poles. Doc 02 §5 says f32 is fine on M4F, but I override that here because integer arithmetic is deterministic [S54].

3. **Baseline restore.** On lead-on, saturation exit or reset, set the HPF state to x1 = x2 = x[n] and y1 = y2 = 0. Because the DC gain is 0, this gives exactly zero output, with no step response. That avoids the plain step response, which undershoots by 20.8% and takes about 4.6 s to settle from 300 mV to 10 µV. Blank the detector and model for 2 s after a restore (Pan-Tompkins learning plus notch settling), and log the blanked time as non-analysable coverage (non-negotiable 4). The reset logic is part of the spec and must be ported exactly (M, computed).

4. **Bandwidth limits your claims.** A causal 0.5 Hz IIR is not linear-phase, so it distorts ST [S40, H]. Restrict claims to rhythm and beat classification. Clinician review strips should be re-filtered off-device, from the stage-0 codes, with a 0.05 Hz or linear-phase 0.67 Hz filter. If ST is ever claimed, the front end has to change, for example to the two-stage median filter (≈300 ms latency) or a multirate linear-phase filter [S41]. That would be a PCCP-scope change.

5. **Bit-identical training data** (non-negotiable 5; [S114], H):
   - **(a) Single reference.** Compile the same firmware DSP `.c` files, with CMSIS-DSP pinned as SOUP, as a host library and call it through ctypes. Write an independent pure-integer Python port. It must emulate wrap-around on q31 biquad outputs, saturation on q15 outputs, floor shifts and the negated a-coefficients; check each of these against the pinned CMSIS source (M). CI requires the host library, the Python port and the target to agree exactly.
   - **(b) Data path.** WFDB mV → one pinned polyphase resampler to 250 Hz (360→250 is 25/36) → AFE emulation (mV → AFE codes, clipping at the AFE range, optional DC offset) → **the chain run continuously from sample 0 of each record** → segmentation. Never filter individual segments starting from zero state.
   - **(c) Augmentation.** Apply NSTDB noise, baseline wander, gain changes and mains injection at code level, *before* the chain.
   - **(d) Hashing.** Hash the coefficient tables, Q-formats, shifts, reset logic and AFE registers into `dsp_hash`. Store it in the training-tensor manifest and the signed model manifest. Firmware refuses to run a model whose `dsp_hash` does not match.
   - **(e) Lint.** CI fails on `filtfilt`, `sosfiltfilt` or float filtering in the training code.
   - **(f) Model input.** Q15 → int8/int16 must be a pure power-of-two shift with zero point 0. That means a fixed TFLite input scale of 2^k µV and no float z-score.

6. **Golden vectors** (SK04/SK14). Use MITDB 100, 105, 108, 203, 207 and 232, and NSTDB 118/119 em at −6 dB. Add synthetic vectors:
   - ±full-scale codes;
   - a ±300 mV DC step;
   - 50.0, 50.5, 60.0 and 59.5 Hz tones at maximum amplitude;
   - a chirp from 0.05 to 125 Hz;
   - an impulse;
   - pacer-like spikes;
   - flatline and lead-off code patterns;
   - heart rates of 30 and 250 bpm.

   Compare int outputs at every stage. Target mismatches = 0, on HIL, or on QEMU `mps2-an386` (Cortex-M4) with HIL as the arbiter (M). Re-run on any change to DSP, CMSIS-DSP, the compiler or its flags, or the AFE configuration.

7. **Detector validation** [S36, S37, S03, S113]. Run WFDB `bxb` with a ±150 ms window on all 48 MITDB records resampled to 250 Hz, plus INCART. Report per record and gross, using the EC57 learning-period convention (M). Run NSTDB em/ma/bw at 24, 18, 12, 6, 0 and −6 dB. Benchmarks: Pan-Tompkins ≈ 99.3% [S36, H] and Hamilton ≈ 99.7% [S37, M]. Proposed acceptance: gross Se and +P ≥ 99.5% on clean MITDB (target, V). Run Hamilton-Tompkins as the second detector for bSQI.

8. **RR feature library** (SK08). Store RR intervals as uint16 sample counts (4 ms resolution). The features are:
   - pre-RR and post-RR;
   - local mean over 10 beats (running sum);
   - global mean over about 5 minutes (EMA with shift 8);
   - ratios in Q8;
   - NRMSSD and COSEn over 30–128 beats [S41, S49, S51] (M).

   Post-RR adds one RR interval of decision latency.

**Quantities & assumptions:**
- **Assumed AFE.** ADS1292R, 24-bit, gain 6, VREF 2.42 V, so full scale ±403 mV and code << 6 gives 2^29 counts = 403 mV [S79, V]. A different AFE changes stages 0 and 4 only.
- **Hand-computed values.** All coefficients, attenuations, delays, the 20.8% undershoot, the 4.6 s settling time and the noise gains come from bilinear and analog Butterworth formulas. Regenerate them with scipy and quantise before freezing.
- **Notch tolerance to mains drift.** −18.5 dB at a 0.1 Hz offset, but only −5.8 dB at 0.5 Hz. Combined with the LPF, rejection is about −28 dB at 50 Hz and −37 dB at 60 Hz for a ±0.1 Hz offset.
- **Latency.**
  - DSP delay at QRS frequencies: model channel ≈ 12 ms; QRS channel plus derivative plus MWI ≈ 127 ms (D ≈ 32 samples).
  - Detection: ≈ 150–250 ms nominal, worst case about 1.66×RR + 0.2 s (≈ 1.9 s at 60 bpm).
  - Beat window: −250/+450 ms, so the decision is ready ≈ 0.46 s after R [doc 02 §2.4].
  - AFE decimator latency: not included (V).
- **Compute and memory.** About 5 q31 biquads, 2 q15 biquads and roughly 50 operations of detector logic, which comes to about 200–300 cycles/sample. That is about 75 k cycles/s, or about 0.1% of a 64 MHz M4F (estimate, V). State is under 200 B, the MWI buffer is 76 B, a 10 s ring buffer is 5 kB, and the RR history is under 1 kB.

**Cross-domain impacts / conflicts:**
- **TML:** the input is fixed at 250 Hz, Q15 at 1 µV/LSB, 0.5–40 Hz causal. A power-of-two input scale is mandatory, there is no float normalisation, augmentation must happen before the chain, and all training data must be regenerated from the chain.
- **EMB:** CMSIS-DSP must be pinned in the SBOM, a host-build target is needed, the parity job joins CI, and the firmware must check `dsp_hash`.
- **HWP:** about 0.1% CPU, roughly µA-level (to be measured). The AFE register set is frozen.
- **CLN/REG:** claims are limited to rhythm; no ST claims. Any change to DSP, AFE or detector is a PCCP or design-change item.
- **VAL:** 2 s blanking after each restore counts against analysable coverage.
- **SEC:** `dsp_hash` goes inside the signed manifest.

**Risks:**
- **High: pacemaker patients.** Pacer spikes are not resolvable at 250 Hz and are smeared by the 40 Hz LPF. AFE hardware pace detection is needed [S120, V].
- **High: electrode-motion noise.** It lies in-band and degrades Pan-Tompkins. This needs bSQI gating, and must be measured on NSTDB em.
- **Medium: AFE filtering missing from public data.** Public Holter data carry no AFE filtering, so the AFE emulation is only approximate and could cause domain shift. Validate on patch data recorded with the target device.
- **Medium: thresholds are retuned from 200 Hz.** Pan-Tompkins thresholds were tuned at 200 Hz, so the 250 Hz port's performance is unverified.
- **Medium: host-to-target parity.** The generic-C host build and the DSP-intrinsic M4 build could differ. Golden vectors on HIL guard against this.
- **Low: mains frequency excursions.** Excursions beyond ±0.3 Hz leave residual hum. An LMS canceller is the fallback.

**New sources:** none. I could not retrieve the CMSIS-DSP DF1 docs (the proxy refused the connection), so details of the wrap/saturate behaviour and the 32x64 state type are M against [S54].

**Handoffs & open questions:**
- **`tml-biosignal-data-engineer`:** implement the resample plus AFE-emulation path and add `dsp_hash` to the manifests.
- **`tml-biosignal-ml-architect` and `tml-quantization-engineer`:** choose the input shift k (int8 vs 16×8) and confirm there is no per-window float normalisation.
- **`emb-ml-runtime-engineer` and `emb-verification-engineer`:** set up the host build, the QEMU/HIL parity job and the manifest check.
- **`hwp-low-power-hardware-engineer`:** confirm the AFE, its decimator latency and pace detection.
- **`cln-cardiac-electrophysiologist`:** confirm the rhythm-only claim scope and the review-strip filtering.
- **`red-adversarial-ml-tester`:** attack with mains drift, pacer spikes, DC steps and em noise.
- **Open:** EC57 acceptance thresholds, and the exact IEC 60601-2-27/-47 frequency-response and impulse tests that apply to a rhythm-only patch (needs counsel or the standards text).

**Confidence:** medium. The architecture and Q-format rationale follow doc 02 and established practice. The numbers are analytic and haven't been through tooling, the CMSIS behaviour details couldn't be checked against the source, and there is no bxb or NSTDB evidence yet.
