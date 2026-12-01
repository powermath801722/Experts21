# 02 — Signal-Processing Pipelines (ECG & PPG) for MCU Deployment

> Goal: a causal, fixed-point-friendly front end that (a) conditions the signal, (b) finds beats, (c) scores quality, and (d) produces model inputs that are **bit-identical between training and firmware**.

---

## 1. Reference pipeline (both modalities)

```
AFE (hardware HPF/LPF, ADC) ──► decimate/resample ──► baseline & powerline removal ──► band-limit
        │                                                                                   │
        │                                     ┌─────────────────────────────────────────────┤
        ▼                                     ▼                                             ▼
   lead-off / saturation flags          beat detector (R-peak / PPG foot/peak)        SQI engine
                                              │                                             │
                                              ▼                                             ▼
                               beat/window segmentation + RR features ──► SQI gate ──► NN / rules
                                                                                            │
                                                              temporal smoothing / episode logic ──► alarm / BLE event
```

Design rule **#1**: every block must be **causal** (or bounded look-ahead with explicit latency), integer or Q15/Q31-implementable, and the *same* implementation (or a bit-exact Python port) must be used to generate training data. The most common silent failure is training on zero-phase `scipy.signal.filtfilt` output and deploying a causal IIR: phase distortion changes QRS/PPG morphology and the quantized model sees out-of-distribution inputs.

## 2. ECG front end

### 2.1 Bandwidth by intent [H]
| Intent | Pass band | Notes |
|---|---|---|
| Diagnostic 12-lead | 0.05–150 Hz (adults), to 250 Hz paediatric | AHA/ACC/HRS 2007 recommendations; preserves ST segment |
| Monitoring (bedside/ambulatory rhythm) | ~0.5 (0.67)–40 Hz | 0.67 Hz HPF acceptable for rhythm/HR only if linear-phase; **distorts ST**; 40 Hz LPF attenuates notches/pacer spikes |
| QRS detection channel | ~5–15 Hz (Pan-Tompkins) | Maximises QRS energy vs. P/T and noise |

Standards: IEC 60601-2-25 (diagnostic electrocardiographs), **IEC 60601-2-27** (ECG monitoring equipment — includes frequency response, pacer pulse rejection, HR meter accuracy, alarm tests), **IEC 60601-2-47** (ambulatory ECG systems — includes arrhythmia-analysis performance reporting referencing EC57 databases).

### 2.2 Baseline wander & powerline
- **Causal IIR HPF** (2nd-order Butterworth @ 0.5 Hz, biquad in Q31/CMSIS-DSP `arm_biquad_cascade_df1_q31`) — cheapest; phase non-linear.
- **Two-stage median filter** (200 ms then 600 ms window, subtract estimate) — de Chazal 2004 standard for MIT-BIH; non-linear, morphology-preserving, but O(w) per sample with sorted buffers; latency ≈ 300 ms.
- **Linear-phase FIR** (e.g., 0.5 Hz HPF needs long taps; use multirate: decimate → filter → interpolate).
- Powerline: 50/60 Hz notch (IIR Q≈30) or adaptive (LMS with reference sinusoid). Many AFEs (ADS1292R, MAX30003) include digital filters — **document AFE filter settings as part of the model's input spec.**

### 2.3 R-peak detection
| Algorithm | Cost | Reported MITDB performance | Notes |
|---|---|---|---|
| **Pan & Tompkins 1985** | Integer, ~tens of ops/sample | Se/+P ≈ 99.3% (failed-detection 0.675%) [H] | BPF 5–15 Hz → derivative → squaring → 150 ms moving-window integration → dual adaptive thresholds, 200 ms refractory, search-back at 166% RR |
| Hamilton & Tompkins 1986 | Similar | ≈ 99.7% Se | Better documented thresholds; open-source C (EP Limited) |
| WQRS (Zong 2003) | Length-transform | ~99.5% | PhysioNet reference implementation |
| Elgendi 2013 two-moving-average | Very cheap | ≈ 99.8% Se reported | Good for MCU |
| U-Net / CNN detectors | 10–100k MAC/s | ≥99.8% and robust to noise | Consider only if ALU budget available; quantize to INT8 |

Evaluation: EC57 beat-by-beat matching with **150 ms tolerance**, `bxb` from WFDB. Test on NSTDB `em` noise — electrode-motion noise is the hardest and the most realistic for patches.

### 2.4 Beat segmentation & features for classifiers
- Window around R: e.g., −250 ms / +450 ms (≈ 0.7 s; 180 samples @ 250 Hz) or fixed 256-sample windows; for rhythm tasks use 5–30 s windows.
- **RR features are essential for S-beat detection** (SVEBs often have normal QRS morphology): pre-RR, post-RR, local mean RR (≈10 beats), global/average RR (≈5 min), and their ratios (pre-RR / local-RR). Including normalised RR features is the single largest inter-patient gain for SVEB in de Chazal-style systems and remains important for tiny CNNs (feed as auxiliary inputs to the dense head).
- Amplitude normalisation: per-window z-score or divide by median R amplitude over last N beats (patient-adaptive, cheap, reduces lead-placement shift).
- Resampling: choose a model sampling rate (e.g., 128 or 250 Hz) and resample **all datasets** (MITDB 360, AFDB 250, LTAFDB 128, CinC17 300, PTB-XL 500/100) with the same polyphase filter.

### 2.5 AF-specific pre-processing (classical, ultra-cheap baselines)
RR-irregularity statistics computed on 30–128-beat windows run in << 1 kB RAM and are hard to beat at rest:
- Normalised RMSSD, turning-point ratio, Shannon entropy of RR histogram (Dash et al. 2009).
- **COSEn** — coefficient of sample entropy (Lake & Moorman, *AJP Heart* 2011), designed for short windows.
- Lorenz/Poincaré-plot methods (Sarkar, Ritscher, Mehra, *IEEE TBME* 2008) — basis of AF detection in insertable cardiac monitors.
- Atrial activity: P-wave absence / f-wave energy (needs good SNR; usually not robust on wrist Lead-I).
Recommend: **ensemble a tiny CNN with an RR-irregularity rule** and require agreement or use the rule as a feature.

## 3. PPG front end

### 3.1 Acquisition parameters
- Wavelength: **green (~525 nm)** for wrist HR (better SNR vs. motion, higher melanin absorption); **red (~660) + IR (~880–940)** for SpO₂ (ratio-of-ratios) and perfusion index.
- Sampling: 25–64 Hz suffices for HR/AF from inter-beat intervals (with parabolic peak interpolation to recover timing resolution); ≥100–125 Hz for morphology, PAT/PTT, second-derivative (APG) features.
- LED drive current and duty cycle are **the dominant power term** (see `06-hardware-and-power.md`); AFEs (MAX86141, AFE4404/AFE4950, ADPD4100) support ambient-light cancellation and per-sample LED pulse widths of tens of µs.

### 3.2 Filtering
- HR/AF: band-pass ≈ 0.5–8 Hz (Chebyshev-II or Butterworth, 2nd–4th order). Charlton/Elgendi pipelines commonly use 0.5–8 Hz or 0.4–10 Hz.
- Morphology: wider (0.1–20 Hz) with linear-phase FIR if APG features are used.
- Respiratory-rate extraction: amplitude (RIAV), intensity/baseline (RIIV) and frequency (RIFV) modulations, fused (Charlton et al., *Physiol Meas* 2016; *IEEE Rev Biomed Eng* 2018).

### 3.3 Beat detection
- Charlton et al., "Detecting beats in the photoplethysmogram: benchmarking open-source algorithms," *Physiol Meas* 2022 [H]: 15 detectors compared across datasets; **MSPTD** (Bishop & Ercole 2018) and **qppg** were top performers; performance degrades sharply in AF and in ambulatory data. Use their PPG-beats toolbox for reference outputs.
- Elgendi et al. 2013 two-event-related-moving-averages systolic-peak detector — cheap, MCU-friendly.

### 3.4 Motion-artifact suppression (wrist)
| Approach | Cost | Notes |
|---|---|---|
| ACC-referenced adaptive filtering (NLMS / RLS, per-axis) | Low | Works when motion and pulse are spectrally separable; fails with cadence ≈ HR |
| **TROIKA** (Zhang et al., *IEEE TBME* 2015) | Medium-high (SSA + sparse reconstruction) | SPC-2015 MAE ≈ 2.3 bpm; too heavy for M4 at full rate without simplification |
| JOSS (joint sparse spectrum) | High | Similar accuracy |
| Spectral peak tracking with ACC notching (Wiener/spectral subtraction) | Low-medium | Practical MCU baseline (FFT 256–512 pts via CMSIS-DSP every 2 s) |
| Small CNN/TCN on PPG+ACC (e.g., CorNET-style, Q-PPG) | 50k–2M MAC/window | Reiss 2019 / Burrello et al. 2021–22 show sub-mW feasible on MCU [M] |
| **Gate rather than fix** | Minimal | For AF: only classify during **ACC-quiet windows** (as Apple/Fitbit do) — trading coverage for PPV |

Recommendation: for AF/arrhythmia screening, **gate on accelerometer stillness + PPG SQI** and accept lower duty coverage; for continuous HR under activity, use ACC-aided spectral tracking or a small CNN.

## 4. Signal Quality Indices (SQI)

### 4.1 ECG SQIs [H] (Li, Mark, Clifford, *Physiol Meas* 2008; Clifford et al., *Physiol Meas* 2012; Behar et al., *IEEE TBME* 2013)
| SQI | Definition | MCU cost |
|---|---|---|
| **bSQI** | Fraction of beats matched by two different QRS detectors (e.g., Pan-Tompkins vs. WQRS) within 150 ms over 10 s | Two detectors |
| kSQI | Kurtosis of signal (clean ECG ≫ 5) | Cheap |
| sSQI | Skewness | Cheap |
| pSQI | Power ratio 5–15 Hz / 5–40 Hz | FFT or band filters |
| basSQI | Power 0–1 Hz / 0–40 Hz (baseline) | FFT |
| Template correlation | Correlation of each beat to running median template | Cheap after detection |
| Flatline / saturation / lead-off | Hardware flags + variance thresholds | Trivial |

Combined via a tiny classifier (SVM/MLP/decision tree) — PhysioNet/CinC 2011 "acceptable vs unacceptable ECG" reached ≈ 0.93 accuracy [M].

### 4.2 PPG SQIs
- Elgendi, "Optimal signal quality index for photoplethysmogram signals," *Bioengineering* 2016 [H]: compared 8 SQIs; **skewness SQI** best separated excellent/acceptable/unfit.
- Orphanidou et al., *IEEE JBHI* 2015: beat-template correlation + physiological HR/RR-interval feasibility rules — widely used, cheap.
- Perfusion index, AC amplitude, clipping, ambient-light flag, ACC magnitude/variance.
- Learned SQI heads (DeepBeat uses a multitask quality output).

### 4.3 How SQIs should be used
1. **Gate inference** (don't classify garbage) → reduces false alarms (the CinC 2015 winners relied on SQI-based multimodal fusion).
2. **Fuse modalities** (ECG vs PPG vs ABP HR agreement).
3. **Report coverage**: % of wear time with SQI pass — must be in clinical claims (an AF detector that only analyses 20% of the day must say so).
4. Store SQI with every alarm event for post-market analysis.

## 5. Firmware implementation notes
- Use **CMSIS-DSP** for biquads (`arm_biquad_cascade_df1_q15/q31/f32`), FIR (`arm_fir_q15`), RFFT (`arm_rfft_fast_f32`, `arm_rfft_q15`), statistics; on Cortex-M4F single-precision float is fine for DSP — reserve INT8 for the NN.
- Ring buffers sized for the max look-back (e.g., 5 min of RR, 10 s of ECG @ 250 Hz = 2,500 × int16 = 5 kB).
- Use DMA from the AFE FIFO, wake the core every N samples (FIFO watermark) — key to low average current.
- **Golden-vector tests**: export Python reference outputs for each block on fixed records; CI compares firmware (on QEMU/FVP or HIL) output bit-exactly or within documented tolerance. Required evidence for IEC 62304 unit verification.

## Sources
- Pan & Tompkins, "A real-time QRS detection algorithm," *IEEE TBME* BME-32(3):230–236, 1985.
- Hamilton & Tompkins, "Quantitative investigation of QRS detection rules using the MIT/BIH arrhythmia database," *IEEE TBME* 1986.
- Kligfield et al., "Recommendations for the standardization and interpretation of the electrocardiogram, Part I," *Circulation* 115:1306–1324, 2007 (AHA/ACC/HRS).
- Li, Mark, Clifford, "Robust heart rate estimation from multiple asynchronous noisy sources using signal quality indices and a Kalman filter," *Physiol Meas* 29:15–32, 2008.
- Clifford et al., "Signal quality indices and data fusion for determining clinical acceptability of electrocardiograms," *Physiol Meas* 33:1419, 2012.
- Behar et al., "ECG signal quality during arrhythmia and its application to false alarm reduction," *IEEE TBME* 60(6), 2013.
- Elgendi, "Optimal signal quality index for photoplethysmogram signals," *Bioengineering* 3(4):21, 2016.
- Orphanidou et al., "Signal-quality indices for the electrocardiogram and photoplethysmogram," *IEEE JBHI* 19(3), 2015.
- Charlton et al., "Detecting beats in the photoplethysmogram: benchmarking open-source algorithms," *Physiol Meas* 43:085007, 2022.
- Bishop & Ercole, "Multi-scale peak and trough detection optimised for periodic and quasi-periodic neuroscience data," *Acta Neurochir Suppl* 2018 (MSPTD).
- Zhang, Pi, Liu, "TROIKA," *IEEE TBME* 62(2):522–531, 2015.
- Lake & Moorman, "Accurate estimation of entropy in very short physiological time series: the problem of atrial fibrillation detection in implanted ventricular devices," *AJP Heart* 300:H319, 2011.
- Sarkar, Ritscher, Mehra, "A detector for a chronic implantable atrial tachyarrhythmia monitor," *IEEE TBME* 55(3), 2008.
- Charlton et al., "Breathing rate estimation from the electrocardiogram and photoplethysmogram: a review," *IEEE Rev Biomed Eng* 11:2–20, 2018.
- Arm CMSIS-DSP documentation, <https://arm-software.github.io/CMSIS-DSP/>.
