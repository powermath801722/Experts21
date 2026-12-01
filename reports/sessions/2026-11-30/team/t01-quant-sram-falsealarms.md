# t01-quant-sram-falsealarms

- **Asked:** `orchestrator` (ORC-0 Orchestrator)
- **Mode:** team · `claude -p --agent orchestrator`
- **Status:** ok · 998s · turns 1 · cost $10.943005600000005
- **Specialists consulted:** `tml-quantization-engineer`, `tml-biosignal-ml-architect`, `emb-ml-runtime-engineer`, `hwp-power-characterization-engineer`, `sig-sqi-fusion-engineer`, `cln-cardiac-electrophysiologist`, `val-biostatistician`, `red-adversarial-ml-tester`, `reg-pccp-specialist`, `red-evidence-leakage-auditor`, `reg-pccp-specialist`

## Prompt

> Device: single-lead ECG patch on nRF52832 (Cortex-M4F 64 MHz, 64 kB SRAM, 512 kB flash) running Zephyr + BLE. Task: on-device beat classification (AAMI N/S/V/F) plus 30-s AF/VT rhythm detection. Hard constraints: TFLM arena ≤ 20 kB after BLE stack and buffers; AF episode Se ≥ 95%; VT Se ≥ 98%; ≤ 1 false VT alarm per patient-day; inter-patient (de Chazal DS1→DS2) + INCART external test only. Compare FP32 vs INT8 PTQ vs INT8 QAT vs 16x8 vs mixed INT4 vs structured pruning + INT8: params, MACs, peak SRAM, flash, latency, µJ/inference, per-class Se/+P deltas (S and V), false alarms/day after SQI gating and persistence, and calibration-set needs. Pick one, state what you relaxed if nothing fits, resolve conflicts by precedence, include a red-team check of quantization-boundary failures and a PCCP note.

## Answer

# Which compression scheme should the nRF52832 ECG patch ship (N/S/V/F beats plus 30-s AF/VT), and does it meet the targets?

> **Required caveat (RED-3, verbatim):** "All performance, memory, latency and energy figures in this answer are pre-measurement estimates; no model has been trained, quantized or run on the nRF52832. The targets of VT sensitivity ≥98%, AF episode sensitivity ≥95% and ≤1 false VT alarm per patient-day are design targets. On the specified MIT-BIH DS2 + INCART protocol they cannot be confirmed even by a flawless device: DS2 contains roughly 10 short NSVT runs and no sustained VT; the pooled 2.02 patient-days give a 95% upper bound of 1.83 false alarms/day with zero alarms observed; and AF episodes come from ≤4 independent DS2 patients. MIT-BIH records 201 (DS1) and 202 (DS2) come from the same subject; claims use DS2 excluding 202. INCART (75 records, 32 patients) must not appear in any pretraining data, including CinC 2020/2021. Results on Holter leads do not establish performance on the target patch electrode configuration, in paced patients, or during SQI-rejected periods; sensitivity is reported over all reference episodes, alongside analysable coverage."

**Bottom line:** Ship **full-integer INT8**, with **QAT as the provisional choice**. Measured per-class FP32→INT8 changes on DS1 patient cross-validation decide between QAT and PTQ, before DS2 or INCART is opened.
- **Model:** one INT8 DS-CNN for beats, about 13k params and about 169k MAC per beat. AF is a GBDT on RR features. VT is a fixed run rule over beat labels. Neither rhythm stage uses a neural network.
- **Fit:** the beat model is estimated at a 7–16 kB arena, which fits under the 20 kB cap. Memory does not force a compromise.
- **Ruled out:**
  - FP32 breaks the arena/energy budget and the on-target, bit-exact rules.
  - Full 16x8 sits at or over the cap.
  - Mixed INT4 and structured pruning save little here and add minority-class and false-VT risk.
- **What I relaxed:** the **evaluation protocol and the VT definition**, not the hardware budget.
  - The targets can't be shown on DS2 plus INCART, so confirmation needs additional locked external sets. That needs your approval.
  - "VT Se ≥98%" now applies to alarm-grade runs (≥8 V at ≥120 bpm) and sustained VT. Runs of 3–7 V are logged, not alarmed.
- **Red-team result:** the most dangerous quantization failures come from input scaling and alarm logic around the model, not from the INT8 weights. These five must be fixed and tested before release:
  - amplitude clipping when VT starts;
  - errors that compound across a run;
  - tapping or muscle artefact that gets past the signal-quality (SQI) gate;
  - RR-feature resolution;
  - parity gaps in float post-processing.

## Integrated recommendation

1. **Variant: INT8 full-integer, QAT provisional, PTQ run first as a diagnostic.** PTQ and QAT run the same graph and kernels, so they cost the same energy and memory. The choice between them rests only on measured S and V changes. The decision is made on leave-patients-out folds inside DS1, then confirmed once on the locked test sets. Picking among the six variants on DS2 would be tuning on the test set. (TML-2, EMB-1, HWP-2, VAL-1, RED-3) [S56 H, S66/S67 M, S74 H, S41 H]
2. **Architecture, frozen to TML-1's "B-base" (RED-3 F13):**
   - 250 Hz input, 180-sample int8 window around each R peak.
   - Hybrid DS-CNN with eight RR/context features. The features join through FC+ADD, not CONCAT.
   - 6 operators, all supported by CMSIS-NN int8, and no SOFTMAX operator.
   - AF uses RR-irregularity features on a sliding 30-s window with a 10-s step.
   - VT uses a fixed run rule.
   - A de Chazal feature-plus-GBDT baseline is mandatory; the neural network ships only if it beats that baseline on S and V. (TML-1, CLN-1) [S41 H, S55 H, S49 H, S50/S51 M]
3. **Calibration set, locked and hashed as a design input:**
   - 1,024 DS1 beats from at least 18 records, with no record supplying more than 10%.
   - Class quotas: N 40%, S 20%, V 20%, F 10%, edge cases 10%.
   - 30% of beats carry NSTDB noise (em, ma, bw) at 24/12/6/0 dB, taken only from the **first half** of each noise record.
   - Range estimation uses MSE or a trimmed method with an influence cap, not a plain 99.99th percentile: a single crafted beat can set that range (RED-1 F11).
   - Clipped activations on V and F calibration beats must be ≤0.1%.
   - Never use DS2, INCART, or NSTDB versions of test records. (TML-2, RED-1, RED-3 F10) [S03 M, S41 H]
4. **Fix input clipping before quantizing.** At a median R of 64 LSB, any V beat larger than about 1.98× R clips (about 1.68× with baseline offset).
   - Rescale so median R is about 32 LSB, or use an int16 input on the first layer only. Choose on DS1.
   - Redesign the amplitude normaliser: limit gain, limit its rate of change, freeze it during high-rate runs and SQI failures, and use max |deviation| for the R-amplitude feature.
   - Exclude invalid RR intervals from avgRR. (RED-1 F1/F3/F7/F8; TML-1 normaliser owner)
5. **Encode RR ratios as log2 over [−2, +2] with a fixed scale.** That gives a step of about 1.09% relative. Verify that a 1% change in pre-RR moves at least 1 LSB at the ADD output; if not, enlarge the RR branch or switch to CONCAT. While AF is active, suppress S labelling. (RED-1 F5/F6, CLN-1, TML-1) [S41 H, S113 H]
6. **Alarm logic (CLN-1 owns it; SIG-3 designed the gate):**
   - **VT alarm:** at least 8 consecutive V at ≥120 bpm (adjustable 100–150), tuned on DS1 and development data only.
   - **Sustained VT** (≥30 s): the alarm is announced again.
   - **NSVT** (3–7 V): logged with an ECG strip.
   - **"Possible VT, signal unanalysable":** a high-priority technical alarm that replaces silent suppression.
   - kSQI and sinus-template correlation must **never** veto a VT candidate. A flat line with leads attached goes to the asystole/pause path.
   - Add checks for physical plausibility, such as an independent sinus rhythm continuing during the run, or near-saturation, so tapping and muscle artefact don't pass. (CLN-1, SIG-3, RED-1 F4) [S33 H, S42–S44 H/M, S119 H]
7. **Release gates, all on the on-target INT8 build:**
   - **Run level (primary):** zero VT runs that FP32 detects and INT8 misses; ≤0.5% of V beats inside runs flip to N.
   - **Development, DS1 cross-validation:** drops of ≤1 pp S Se, ≤0.5 pp V Se, ≤2 pp F Se.
   - **Confirmatory, paired patient-cluster bootstrap lower bound:** V Se ≥ −1 pp, V +P ≥ −2 pp; S Se ≥ −2 pp, S +P ≥ −3 pp; AF episode Se lower bound ≥ −2 pp **and** point estimate ≥ −1 pp.
   - **Parity:** zero mismatches.
   - **Report alongside the gates:** sensitivity with and without record 232, gross and per-record averages, and analysable coverage (bit-identical across variants). (VAL-1, TML-2, CLN-1, RED-1, REG-2) [S113 H, S90 H]
8. **Parity and SOUP (third-party software):**
   - The parity reference is TFLM on x86 at the pinned commit, with the rounding flag matched to CMSIS-NN. CMSIS-NN defaults to double rounding. Desktop `tf.lite.Interpreter` and XNNPACK must not serve as the reference.
   - Dump and compare the multiplier/shift table after `Prepare`.
   - All decisions after the network are integer, with ties going to the more severe class (V > F > S > N).
   - CI includes deliberately mis-built targets, which must fail.
   - Pin the Zephyr fork of TFLM and CMSIS-NN that is actually linked. (EMB-1, RED-1 F9/F10) [S72 H, S74 H, S114 H, S95/S96 H]
9. **Memory plan:**
   - Ship the arena at measured size plus 20–25%, with a target of 12–16 kB. 20 kB is the ceiling, not the goal.
   - Keep at most 10 s of ECG in RAM, compressed if possible, with pre-trigger store-and-forward backed by flash. A raw 60-s int16 buffer plus a 20 kB arena overflows 64 kB. (EMB-1, TML-1, SIG-3)
10. **Evaluation protocol** (RED-3 allocation; extends your protocol and **needs your approval**):

| Data | Role |
|---|---|
| DS1 | Training and development |
| DS2 without record 202, and INCART (clustered by 32 patients) | Locked primary tests |
| SVDB, CUDB, half of LTAFDB, NSTDB first halves | Training and tuning |
| AFDB and the other half of LTAFDB | Locked AF / false-alarm tests (about 40 patient-days) |
| VFDB | Locked secondary VT test |
| AHA DB | Locked until formal EC57 testing |
| Icentia11k | Pretraining only |

   Even VFDB has far fewer than the 183 episodes needed for VT ≥98%, so a prospective patch study is still required. (VAL-1, RED-3, CLN-1) [S01/S02 H, S09 H, S113 H]

**Compression comparison.** RED-3's required title: *"Expected effect of compression variants: planning estimates from the literature and team heuristics. No variant has been trained, quantized or measured on target."*

The specialists assumed slightly different models, so ranges are attributed. MACs per beat are 169k (TML-1 B-base), 199k (TML-2) or 290k (EMB-1). Params are about 13k in every variant except pruning.

**Model size and speed**

| Variant | Params | Peak SRAM / arena (est.) | Flash, model only (est.) | Latency/beat at 64 MHz (est.) | µJ/inference (est., HWP-2 at 0.3 MMAC) |
|---|---|---|---|---|---|
| FP32 (comparison only) | same | ~9 kB activations (TML-1) to ~24 kB arena (EMB-1) | ~52 kB (TML-1) | 36–68 ms (EMB-1) | 418 [262–761] |
| INT8 PTQ | same | 7–10 kB (TML-1) / 10.5–11.5 kB (EMB-1) | ~21–24 kB (TML-1) | 3–7.5 ms (TML-1/EMB-1) | ~80 [54–129] |
| **INT8 QAT** | same | same as PTQ | same as PTQ | same as PTQ | ~80 (same as PTQ) |
| 16x8 (full) | same | ≤12 kB (TML-1) / 16–20 kB (EMB-1) / ~22 kB both models (TML-2), **at or over cap** | ~+3 kB (TML-2) | 7.5–11 ms | ~158 |
| Mixed INT4 | same | as INT8, +3–4 kB if a reference unpack path is used | −0 to −8 kB | 7–10 ms | ~106 |
| Prune ~25–40% + INT8 | ~9k (−37% MAC) | 8–9 kB (EMB-1) | ~−7 kB | 3.6–4.7 ms | ~49 |

**Expected accuracy change and false alarms**

| Variant | ΔSe S / V (est., pp) | Δ+P S / V (est., pp) | False VT/day after gate + persistence (SIG-3 model, est.; base / pessimistic) |
|---|---|---|---|
| FP32 (comparison only) | reference | reference | 0.14 / 1.36 |
| INT8 PTQ | −0.5 to −3 / 0 to −1 | −1 to −5 / 0 to −1 | 0.20 / 1.87 |
| **INT8 QAT** | 0 to −1 / 0 to −0.5 | 0 to −2 / 0 to −0.5 | 0.15 / 1.46 |
| 16x8 (full) | ≈ QAT | ≈ QAT | 0.15 / 1.46 |
| Mixed INT4 | −1 to −5 / −0.5 to −2 | −2 to −6 / −1 to −2 | 0.39 / **3.42**; clean false-V ~2.3% fails the ≤1% criterion |
| Prune ~25–40% + INT8 | −1 to −4 / −0.5 to −2 | −2 to −5 / — | 0.26 / 2.39; clean false-V ~1.3% fails |

**Calibration need and verdict**

| Variant | Calibration need | Verdict |
|---|---|---|
| FP32 (comparison only) | none | Not bit-exact; breaks non-negotiable #2 |
| INT8 PTQ | 1,024-beat DS1 manifest | Supported; diagnostic |
| **INT8 QAT** | same manifest for the PTQ step; QAT fine-tuned from the FP32 checkpoint on DS1 training | **Provisional choice** |
| 16x8 (full) | same, plus int16 ranges | PAD/MIN/MAX have no s16 CMSIS-NN kernel; reject. First layer only is a fallback |
| Mixed INT4 | same, QAT mandatory | CMSIS-NN int4 FC is per-tensor only; highest parity risk; reject |
| Prune ~25–40% + INT8 | same, plus retraining | Rare classes are forgotten [S69]; reject for v1 |

- **Literature figures for comparison only (published FP32, different models):** de Chazal S Se ≈76% / +P ≈38%, V Se ≈78% [S41]; Farag 1.3k-param CNN S 85.3% / V 96.3% [S55].
- The SIG-3 false-alarm ranking reuses the assumed per-variant accuracy changes, so it is **not independent evidence** (RED-3 F08). It was also modelled with a ≥6-beat rule and must be re-run at ≥8.

## Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Must DS2+INCART demonstrate VT ≥98%, AF ≥95%, ≤1 FA/day? | User protocol vs VAL-1/CLN-1/SIG-3/RED-3 (needs ≥183 VT episodes, ≥72 AF episodes, ≥3.7 FA-free patient-days; available: ~10 NSVT runs, 4–5 AF patients, 2.02 days) | DS2-strict + INCART decide the compression variant (paired changes) only. Claims move to added locked sets plus a prospective study | 3 (clinical validity) over 6 (time to market) | **Needs your approval** to extend the protocol. Owner: VAL-2 (not consulted) |
| Same subject in DS1/DS2 (201/202); INCART inside CinC 2020/21 | RED-3 (confirmed by search) | Claims use DS2 without 202. Remove the INCART source from all pretraining and teacher data | 3 | TML-4 to commit manifests and assert no overlap |
| VT alarm run length | SIG-3 ≥6; TML-1 ≥8 at >100 bpm; CLN-1 ≥8 at ≥120 bpm; REG-2 locks 8/120 | Adopt ≥8 V at ≥120 bpm (CLN-1 owns the taxonomy). Add SIG-3's "possible VT, unanalysable" alarm. Re-run the false-alarm model at 8 | 1 (safety) satisfied by the technical-alarm path; 2 (PCCP locking) | Runs of 6–7 beats at ≥120 bpm are logged, not alarmed. CLN-4 (not consulted) must sign off |
| AF persistence | SIG-3 two consecutive windows (misses 30–39 s episodes); CLN-1/TML-1 sliding 30 s, 10-s step | Sliding window, Se reported by duration bin; keep SIG-3's rule that unanalysable windows hold state | 3 | CLN-1 decides whether flutter (AFL) counts as AF |
| V gate 0.5 vs 1 pp; AF margin −1 vs −2 pp | TML-2, VAL-1, CLN-1 | Not a true conflict: 0.5 is the development point, −1 is the confirmatory lower bound. AF uses lower bound ≥ −2 **and** point ≥ −1. **A run-level gate is added as primary** (RED-1: 0.5 pp per beat already takes P(detect an 8-beat run) from 0.982 to ~0.9795) | 1 over 3 | Assumes independent errors; correlated flips make it worse. RED-1 tests RT-03/RT-11 |
| Input headroom | TML-1 median R 64 LSB; RED-1: V beats clip at ~2× R and the normaliser changes scale at VT onset | Evaluate 32 LSB vs int16 first layer on DS1; redesign the normaliser | 1 over 5 | Missing large-amplitude VT is catastrophic. TML-1 + SIG-1 (not consulted) |
| 16x8 arena (≤12 vs 16–20 vs ~22 kB) | TML-1 / EMB-1 / TML-2, due to different assumed architectures | Infeasible unless measured ≤20 kB. Only the first-layer form is kept, as a clipping fallback | 5 | EMB-1 to measure |
| Calibration range estimator | TML-2 99.99-pct/MSE vs RED-1 poisoning | MSE/trimmed with an influence cap. Hash-locked manifest. Any per-tensor scale change >±10% triggers review | 4 / 2 (PCCP) | REG-3 (not consulted) adds this to the risk file |
| Using SVDB/AFDB/LTAFDB/CUDB for training vs locking them | TML-1/SIG-3 vs VAL-1 | RED-3 allocation: SVDB and CUDB for training/tuning; LTAFDB split 50/50; AFDB, VFDB, AHA locked | 3 | Cross-database subject overlap is unknown. TML-4 to run a duplicate check |
| SRAM: 60-s raw buffer + 20 kB arena | EMB-1, TML-1, SIG-3 (+~4–9 kB SQI) | Arena target 12–16 kB; ≤10-s RAM ring; flash-backed store-and-forward. The alternative is nRF52840 | 5 over 6 | EMB-2 (not consulted) to run `ram_report` |
| False-alarm target ≤1/day vs ≤0.1/day | User vs VAL-1 (PPV of VT alarms ~1–9% at 1/day) | Kept at ≤1/day as a design target; tighter target **flagged for a human / PRD** | 1 vs 6; not decidable here | PRD-2 (not consulted) |
| Active current 3.7 vs 6.7 mA | HWP-2 (datasheet revisions) | Measure. The ranking is unaffected; absolute energy uncertain by up to 1.81× | 5 | HWP-2 |

## Quantities and budgets

**Memory**
- Arena, INT8 B-base: est. 7–10 kB (TML-1) / 10.5–11.5 kB (EMB-1). Ship at measured +20–25%, cap target ≤16 kB (EMB-1).
- SQI SRAM outside the arena: est. ~4.0 kB, or ~9 kB if the 10-s ring isn't shared (SIG-3).
- SRAM without an ECG buffer: est. 36–56 kB of 64 kB (EMB-1).
- Flash: INT8 model est. ~21–24 kB, plus TFLM/CMSIS-NN est. ~30–65 kB. Per-slot room after MCUboot A/B is tight (EMB-1, TML-2).

**Compute and energy**
- Compute: est. 169k MAC per beat, about 100k beats/day, about 17 G MAC/day, 0.35–0.65% duty (TML-1).
- Energy (HWP-2, est., 0.3 MMAC):
  - INT8 ~80 µJ/beat, ~31 µA.
  - System ~107 µA, about 43–52 days on 220 mAh at 0.5–0.6 derating.
  - FP32 ~275 µA.
  - The supply topology of the analog front end (30 vs 100 µA) matters more than any quantized variant.

**Statistics and clinical thresholds**
- Statistics (VAL-1, exact arithmetic):
  - The two-sided 95% CP lower bound at 100% observed Se is 0.025^(1/n). For n = 10 it is 0.69.
  - VT ≥98% needs 183 episodes (149 one-sided).
  - AF ≥95% needs 72 (59 one-sided).
  - DS2 + INCART = 2.02 patient-days. With 0 false alarms the upper bound is 1.83/day.
- Clipping threshold: 127/64 = 1.98× median R (RED-1).
- RR step: linear [0, 4] 1.57%; log2 [−2, 2] 1.09% relative (RED-1).
- Run detection (RED-1/TML-1, independent errors): P(≥3 consecutive V in 8 beats) = 0.982 at per-beat Se 0.90, 0.972 at 0.88.
- Clean-signal false-V must be ≤1.0% per beat (SIG-3).
- Window specificity at ≤1 false alarm/day: ≥99.965% (VAL-1).

## Unresolved dissent and open questions

- **VAL-1 vs the user's target:** VAL-1 argues ≤1 false VT alarm/day gives PPV of about 1–9% and recommends ≤0.1/day. A human or product owner must decide.
- **RED-3:** every non-negotiable is currently FAIL or UNKNOWN, because nothing has been measured. The INT8 QAT choice is provisional until DS1 cross-validation changes are measured.
- **REG-2 open items:**
  - C1: no confirmatory margin for the F class.
  - C2: absolute VT Se of 98% is not demonstrable even with VFDB; the gate is relative only.
  - C3: the false-alarm gate A8 can't be evaluated until long-duration sets are approved.
  - C4: docs list an MCU change as a possible PCCP modification, but the brief excludes it.
  - C5: no subgroup margins.
- **Records not yet counted (V):** INCART AF and VT episode counts, VFDB episode count, and DS1/DS2 class counts.
- **Unknown inputs:** the actual patch lead, whether patients are paced (unvalidated, and a likely source of false VT alarms), and whether an accelerometer is fitted.
- **Not consulted:** CLN-4 (alarm priorities and delays), SIG-1 (normaliser, resampler, WQRS), EMB-2 (RAM map, OTA slots), EMB-3 (parity CI), TML-4 (manifests and counts), PRD-1/PRD-2, REG-3, VAL-2/VAL-3. Their items are under Next actions.

## PCCP note (REG-2, draft; not legal advice. Have counsel review it and re-check guidance versions, e.g. whether the Jan 2025 lifecycle draft [S91] is now final)

- **Pre-authorise:**
  - M1: recalibration or QAT retraining with the same architecture and input.
  - M2: AF GBDT retraining, with the threshold inside pre-set bounds.
  - M3: VT rule details only, namely the rate estimator and tolerance of 0–1 unclassifiable beats. **k = 8 and ≥120 bpm are locked.**
  - M4: TFLM, CMSIS-NN, Zephyr, BLE and MCUboot version bumps. These are gated by parity: zero mismatches means the clinical results carry over.
  - M5a/b: pruning+INT8, and 16x8 on the first layer only.
  - M5c: INT4 only if an INT4 reference parity oracle is shown first.
- **Exclude:** changes to intended use or population; new rhythm claims; moving runs between NSVT and alarm; MCU or front-end changes; SQI, DSP, lead or sample-rate changes; new architectures.
- **Acceptance (every item must pass, compared with the *authorised* version to prevent gradual drift):**
  - A1: development screen.
  - A2: zero parity mismatches, including integer decisions.
  - A3/A4: V and S non-inferiority (NI) margins as in item 7.
  - A6: AF lower bound ≥ −2 and point ≥ −1.
  - A7: zero VT runs lost; in-run V→N ≤0.5%.
  - A8: false-alarm rate-ratio upper bound ≤1.25, which **cannot be evaluated yet**.
  - A9: coverage unchanged.
  - A10: subgroups.
  - A11: energy ≤1.10× µJ/beat, ≤+5 µA, ≥14 days at 0.5 derating.
  - A12: arena ≤16 kB target, 20 kB ceiling.
  - A13: calibration hash, ID disjointness, scale changes within ±10%.
  - A14: red-team regression suite.
  - A15: SBOM, signature, CVE triage.
- **Delivery:** the model ships only inside one signed MCUboot image, with an anti-rollback counter, staged rollout and automatic revert. Each release carries one class of modification. [S90 H, S93 M, S96/S97 H, S114 H, S116 H]

## Red-team: quantization-boundary checks (RED-1)

Release-blocking tests, all on the bit-exact INT8 build using DS2-strict, INCART and NSTDB second halves only:

| Test | What it checks |
|---|---|
| RT-01 | Clipped-beat stratum: V Se no more than 2 pp below the unclipped stratum |
| RT-03 | Amplitude step at VT onset with spliced runs of 8–30 beats at 120–220 bpm |
| RT-07 | Sweep of the RR decision boundary |
| RT-09 | Interaction between AF and ectopic-beat exclusion |
| RT-10 | Logit-margin histogram and tie rate |
| RT-11 | Zero INT8-induced run losses |
| RT-13 | Mis-built parity targets (rounding flag, `-ffast-math`, Zephyr fork vs upstream) are each caught |
| RT-14 | Float post-processing parity |
| RT-15/16 | Synthetic tapping and EMG bursts at 120–200 bpm: ≤0.2 false VT per hour of artefact |
| RT-17 | Zero true VT runs suppressed |

RT-02/04–06/08/12/18–22, including calibration poisoning and label-flip backdoors, feed the ISO 14971 risk controls. The † thresholds must be locked by risk/regulatory before any data is touched.

## Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Approve the extended locked-test allocation (AFDB, LTAFDB half, VFDB, AHA) and the VT redefinition | **User / human** | — |
| Commit manifests (DS2-strict, INCART patient map, LTAFDB split, NSTDB time split); count episodes, classes and VT run lengths from `.atr`; cross-database duplicate check; remove INCART from CinC pretraining | tml-biosignal-data-engineer (TML-4) | approval |
| Freeze the B-base spec, normaliser redesign, log-RR encoding, tie policy and integer decisions | TML-1 (+ sig-ecg-dsp-engineer) | — |
| PTQ, then QAT, on DS1 leave-patients-out cross-validation; measured per-class and run-level changes; lock the calibration hash | TML-2 | spec, manifests |
| Measure arena (`RecordingMicroAllocator`), flash and cycles; parity CI with mis-built targets | EMB-1 + emb-verification-engineer | INT8 model |
| RAM map (`ram_report`), ring buffer vs arena, OTA slot sizing | emb-firmware-architect | EMB-1 |
| PPK2/Otii measurement; settle 3.7 vs 6.7 mA; front-end supply topology | HWP-2 + hwp-low-power-hardware-engineer | production build |
| Re-run the false-alarm model at ≥8 V; measure noise persistence ρ on NSTDB; coverage reporting | SIG-3 | frozen rule |
| Finalise alarm priorities and delays, latching, NSVT burden | cln-alarm-safety-specialist | CLN-1 |
| Run RT-01…RT-22 | RED-1 | measured model |
| Set the false-alarm target (≤1 vs ≤0.1/day) and claim scope | prd-clinical-product-strategist | VAL-1 |
| Lock † thresholds; FMEA F1–F13; link to the security risk file | reg-quality-risk-engineer | RED-1 |
| F-class margin, AF bounds, A8 design, subgroup margins | VAL-1 + val-fairness-shift-analyst | — |

## New sources (not yet in docs/10-sources.md; for a human to review)

**Datasets and challenges**
- PhysioNet MITDB directory intro (records 201/202 from the same subject): https://physionet.org/content/mitdb/1.0.0/mitdbdir/intro.htm (RED-3; confirmed via search only)
- INCART v1.0.0 README, doi:10.13026/C2V88N (75 records, 32 patients): https://www.physionet.org/content/incartdb/1.0.0/README (CLN-1, RED-3; H via search)
- NSTDB v1.0.0 (built from MITDB 118/119): https://physionet.org/content/nstdb/1.0.0/ (RED-3)
- CinC 2020 v1.0.2 source list including `st_petersburg_incart`: https://www.physionet.org/content/challenge-2020/1.0.2/sources/ (RED-3)

**Runtime and toolchain**
- CMSIS-NN `arm_nnsupportfunctions.h` (`CMSIS_NN_USE_SINGLE_ROUNDING` default) and README operator table (extends S74) (RED-1, TML-2, EMB-1)
- tflite-micro issue #3252 on single rounding by default (V); Google AI forum post on mixed rounding in TFL Interpreter (V); ruy PR #227 (V) (RED-1)
- Nordic NCS memory-footprint docs and DevZone threads (M/V) (EMB-1)

**Statistics**
- Clopper & Pearson 1934 (H); Garwood 1936 (H); Obuchowski 1998, Durkalski 2003, Tango 1998 (M) (VAL-1)

**Clinical**
- Al-Khatib 2017 AHA/ACC/HRS VA guideline; Sandau 2017 AHA ECG monitoring statement; Healey 2012 ASSERT (V/M) (CLN-1, TML-1)

**ECG ML literature**
- arXiv:2503.07276 systematic review; Busia 2025 tiny transformer (arXiv:2402.10748); arXiv:2405.15312; SBCAS patient-wise INT8 paper (all V) (TML-2)

## Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| TML-1 | tml-biosignal-ml-architect | B-base DS-CNN plus RR fusion; GBDT AF and rule-based VT; budgets; narrowed which variants are worth comparing |
| TML-2 | tml-quantization-engineer | Six-variant table, calibration manifest, development and confirmatory gates, relaxation ladder |
| EMB-1 | emb-ml-runtime-engineer | CMSIS-NN coverage (s16/s4 gaps), arena/flash/latency, parity reference, SRAM map conflict |
| HWP-2 | hwp-power-characterization-engineer | µJ/inference and battery model per variant; 3.7 vs 6.7 mA flag; measurement plan |
| SIG-3 | sig-sqi-fusion-engineer | Tiered SQI gate, VT-safe rules, false-alarm propagation model, coverage, noise-stress plan |
| CLN-1 | cln-cardiac-electrophysiologist | AAMI mapping, VT/AF/NSVT definitions, alarm thresholds, clinically tolerable changes |
| VAL-1 | val-biostatistician | Exact CIs and sample sizes, exposure bounds, NI margins, PPV, record-232 sensitivity |
| RED-1 | red-adversarial-ml-tester | 13 quantization-boundary findings, 22-test matrix, poisoning guardrails |
| RED-3 | red-evidence-leakage-auditor | 27 findings including 8 BLOCKERs (201/202, INCART in CinC, NSTDB from DS1, underpowered targets), data allocation, required caveat |
| REG-2 | reg-pccp-specialist | PCCP modifications and exclusions, acceptance table A1–A15. The first run hit a rate limit; the retry succeeded |

I didn't save this to `reports/`. Ask if you want it written to `reports/2026-11-30-nrf52832-compression-selection.md`.
