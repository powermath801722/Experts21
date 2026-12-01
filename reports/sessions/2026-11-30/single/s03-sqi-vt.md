# s03-sqi-vt

- **Asked:** `sig-sqi-fusion-engineer` (SIG-3 Signal-Quality & Sensor-Fusion Engineer)
- **Mode:** single · `claude -p --agent sig-sqi-fusion-engineer`
- **Status:** ok · 109s · turns 5 · cost $0.4268976
- **Specialists consulted:** —

## Prompt

> Design an ECG signal-quality gate that suppresses noise-driven false VT alarms without ever silently suppressing a true VT/VF episode. Which SQIs, which thresholds strategy, and how do we prove the 'never suppress' property?

## Answer

## SIG-3 Signal-Quality & Sensor-Fusion Engineer: report

**Answer:** Don't put a single, rhythm-agnostic SQI threshold in front of the VT/VF detector. Standard ECG SQIs read genuine VF, and some VT, as "noise". VF is close to sinusoidal, so kurtosis falls, spectral power moves below the pSQI band, and the two QRS detectors disagree, which pulls bSQI down [S44, M]. Use an **asymmetric, three-tier gate**: (1) hardware lead-off, saturation and flatline flags produce *technical* alarms; (2) generic SQIs gate only non-lethal inference (AF, beat classes); (3) a separate **VT/VF arbiter** can CONFIRM, DEFER for a bounded time, or DOWNGRADE to an annunciated technical alarm, and has no DISCARD path. Downgrade needs *positive* evidence of artifact **and** positive evidence of perfusion from PPG (the CinC 2015 approach [S21, H]). A missing modality always resolves to CONFIRM. Statistics cannot prove "never suppress". The proof therefore has two parts: an **architectural guarantee** that no code path silently drops a candidate, verified by state-machine verification, MC/DC coverage and fault injection under IEC 62304 [S114, H]; and an **empirical bound** on downgrades of true VT/VF, reported with a rule-of-three / patient-bootstrap upper confidence bound on patient-disjoint and noise-stressed data.

**Recommendations:**

1. **Split the gate by consequence, not by signal.** These are design recommendations built on [S43, S44, S119].
   - Tier 0 (hardware flags: lead-off, ADC saturation, flatline variance) → technical alarm "cannot monitor ECG", with its own priority and escalation timer [S119, H] (IEC 60601-1-8 technical vs physiological alarms).
   - Tier 1 (bSQI, kSQI, sSQI, pSQI, basSQI, template correlation) → gates AF and beat-classification inference, with coverage reported [S42, S43, H].
   - Tier 2 → the VT/VF arbiter (rec. 3). **Tier 1 must never sit upstream of the VT/VF candidate detector.** Status: M.

2. **Run a rhythm-conditional SQI set for VT/VF candidates.** Generic SQIs fail in a specific direction during VF: kSQI tends toward about 1.5 (sinusoid) instead of >5 (clean ECG), pSQI falls because VF energy sits around 3–7 Hz, below the 5–15 Hz band, and bSQI falls because PT and WQRS disagree on VF.
   - Use features that separate artifact from VF: motion-correlated ECG energy (ACC magnitude cross-correlated with the ECG envelope), >40 Hz EMG power ratio, basSQI, abrupt amplitude steps or clipping, and inter-lead disagreement if more than one lead is available.
   - Train or tune them on VT/VF-labelled alarms, as Behar 2013 did with arrhythmia-specific SQI classifiers [S44, M].
   - The VF spectral figures are standard physiology. Verify them against the CUDB/VFDB records (V).

3. **The VT/VF arbiter's decision rule** (my design, following the CinC 2015 multimodal-fusion approach [S21, H; S46, M]). CONFIRM by default. DOWNGRADE to a technical alarm ("ECG artifact – check patient", still audible) only if **all** of these hold within the 10 s window:
   - (a) artifact score from rec. 2 is above τ_art, a threshold specific to VT/VF;
   - (b) PPG is good quality: skewness SQI and template correlation pass [S45, H; S46, M], and ACC is not saturating;
   - (c) PPG shows pulsatile beats at a rate consistent with the pre-candidate ECG RR, or at least inconsistent with the candidate VT rate;
   - (d) no loss of pulsatility.

   Hard overrides:
   - Any of (a)–(d) unavailable → CONFIRM.
   - PPG pulsatility lost during a VT/VF candidate → **escalate to high priority**, even when ECG SQI is poor (pulseless VF is the case where ECG quality looks worst).
   - DEFER is capped at T_defer so the total alarm-condition delay stays within budget (≤10 s for VT, per doc 07 and IEC 60601-2-27 [S120, H]).
   - A candidate that is downgraded repeatedly (for example, ≥3 downgrades in 60 s, or ≥30 s cumulative) escalates to physiological priority.

   Status: M as design, V until validated.

4. **Threshold strategy: constrained optimisation, not accuracy maximisation.**
   - Choose τ_art and the Tier-2 thresholds to maximise false-alarm suppression **subject to zero true-VT/VF downgrades** on the development set.
   - Then back them off by a pre-specified margin. For example, move τ_art so that the lowest-artifact-score true event on the development set sits at least 20% of the score range away from the threshold.
   - Use per-alarm-type thresholds (VT and VF/VFL separately), as CinC 2015 scored each alarm type separately [S21, H].
   - Add hysteresis so the arbiter needs fewer clean windows to return to CONFIRM than it needed to enter DOWNGRADE.
   - Freeze the thresholds before the test set is opened, commit them with the split manifests, and change them only through a PCCP modification with pre-specified acceptance criteria (non-negotiables 1 and 7).

   Status: M.

5. **Proof part A, structural ("no silent suppression").**
   - Implement the arbiter as an explicit finite-state machine whose only outputs are {CONFIRM, DEFER(t≤T_defer), DOWNGRADE→technical alarm}. Every candidate has an event-log record carrying all SQIs, the decision and the reason code.
   - Verify:
     - exhaustive state/transition tests, or model checking of the FSM, against the invariant "every candidate produces an annunciated alarm within T_max";
     - MC/DC coverage of the decision logic;
     - fault injection (PPG absent, ACC stuck, SQI NaN or overflow, RTOS task starvation, BLE loss): every fault must resolve to CONFIRM or a technical alarm;
     - a bit-exact Q15/Q31 SQI reference against firmware in CI. Kurtosis and spectral ratios need Q31 accumulators, or float on M4F [non-negotiable 5].
   - This is IEC 62304 Class C unit and integration evidence, plus an ISO 14971 risk control [S114, S116, H; S117, M]. Status: H for method.

6. **Proof part B, empirical (bounding the downgrade of true episodes).**
   - Report the true-VT/VF downgrade rate with its upper 95% bound. With 0 events observed in n independent episodes the bound is ≈3/n, so ≤1% needs about 300 *patient-independent* episodes.
   - Clustering within patients reduces the effective n, so use a patient-level bootstrap [non-negotiable 3].
   - Datasets:
     - CinC 2015 VT and VF/VFL alarms, with patient-disjoint dev/test splits [S21, H];
     - CUDB and VFDB VT/VF episodes, plus MITDB VT runs [S01, H; S02, M];
     - **noise-stress sweeps**: NSTDB `em`, `ma` and `bw` noise added to true VT/VF records at 24, 18, 12, 6, 0 and −6 dB [S03, M]. VT with superimposed electrode-motion noise is the case where the gate is most likely to wrongly downgrade.
   - Report downgrade rate against SNR, per noise type and per alarm type.

   Status: M.

7. **Coverage reporting that can't hide failures.** Report three things next to Se/+P and false alarms per patient-day [S33, H]:
   - overall analysable coverage (Tier-1 pass % of wear time);
   - **coverage during adjudicated VT/VF time**. If this falls much below overall coverage, the SQI is mislabelling the arrhythmia as noise, which is the Behar failure mode [S44, M];
   - the fraction of VT/VF candidates resolved as CONFIRM, DEFER or DOWNGRADE, with alarm-delay distributions.

   Break each out by subgroup and activity context [doc 07 §2.3]. Status: H for requirement.

8. **Post-market:** log the full SQI vector, the ACC/PPG evidence and the arbiter reason code with every candidate, including downgrades. Prospectively adjudicate a random sample of downgrades plus 100% of any downgrade followed by an adverse event, and feed the results into PCCP drift monitoring [doc 02 §4.3, doc 07 §5]. Status: H for requirement.

**Quantities & assumptions:**
- Clinical ECG kurtosis is >5 (kSQI); pSQI band 5–15 / 5–40 Hz; basSQI 0–1 / 0–40 Hz; bSQI uses a 150 ms match over 10 s [doc 02 §4.1; S42, S43, H].
- Sinusoid kurtosis = 1.5 (mathematical). VF dominant frequency ≈3–7 Hz (V, verify against CUDB/VFDB).
- 88.8% of arrhythmia alarms were false (12,671 annotated alarms, 461 ICU patients) [S33, H].
- CinC 2015: five alarm types, including VT and VF/flutter. The scoring heavily penalised false negatives; I recall it as (TP+TN)/(TP+TN+FP+5·FN) (V, re-check [S21]).
- Rule of three: 0 failures in n gives a 95% upper bound ≈3/n. 300 episodes → ≤1%; 3,000 → ≤0.1%.
- VT alarm-condition delay ≤10 s (doc 07 §3, design target; confirm the clause in IEC 60601-2-27 [S120]).
- Compute assumption: 10 s ring buffer at 250 Hz = 2,500 × int16 = 5 kB [doc 02 §5]. The second detector (WQRS [S38, M] or Hamilton [S37, M]) roughly doubles QRS-detection cycles. This is an estimate, not measured.
- Assumption: a wrist or patch PPG is co-located. Without PPG, rec. 3 always resolves to CONFIRM, and the false-alarm reduction comes only from rec. 2's artifact evidence and persistence.

**Cross-domain impacts / conflicts:**
- **HWP:** the second QRS detector, the band-power SQIs and continuous PPG during VT candidates add current. PPG can be duty-cycled up on VT candidates only, but cold-start settling has to fit inside T_defer. hwp-power-characterization-engineer to measure.
- **CLN:** DOWNGRADE to a technical alarm is a priority change. Whether a downgraded VT may sound as medium rather than high priority is an alarm-safety decision and needs IEC 62366-1 human-factors validation [S122, H].
- **EMB:** a deterministic FSM, a watchdog that fails to CONFIRM on task starvation, and SQI logs in the event record (storage and BLE bandwidth).
- **VAL:** n ≥ ~300 independent true VT/VF episodes for a ≤1% bound will likely require external ICU or ambulatory data beyond the public DBs.
- **PRD:** in labelling and claims, coverage will be lower than the raw wear time.
- **SEC:** waveform snippets in alarm logs are PHI (non-negotiable 8).
- Precedence: patient safety outranks the false-alarm-reduction product value, which is why missing data resolves to CONFIRM.

**Risks:**
- **High (clinical):** a generic SQI downstream or upstream of the VT detector labels VF as noise. Mitigated by recs 1–3 and the coverage-during-event metric.
- **High:** PPG "pulse present" from a motion artifact, a periodic arm movement at the VT rate, falsely confirms perfusion. Require ACC-independence of PPG periodicity, and hand to red-team.
- **Medium (statistical):** public VT/VF episode counts are small and patient-clustered, so "zero downgrades" may carry a wide upper bound. Report it honestly and don't claim "never".
- **Medium (regulatory):** threshold tuning on the test set would invalidate the claim. Freeze thresholds and map them to the PCCP.
- **Medium (technical):** fixed-point kurtosis overflow or saturation in Q15 could create spurious "noise" flags. Use Q31 accumulators and the bit-exact CI.
- **Low:** alarm-delay creep from DEFER. The hard cap and test belong in emb-verification.

**New sources:** (not in docs/10-sources.md; status V until a human verifies)
- Nolle FM, et al. CREI-GARD, a new concept in computerized arrhythmia monitoring systems. *Computers in Cardiology* 1986;13:515–518 (CU Ventricular Tachyarrhythmia Database, PhysioNet `cudb`).
- Greenwald SD. Development and analysis of a ventricular fibrillation detector. MS thesis, MIT, 1986 (MIT-BIH Malignant Ventricular Ectopy Database, PhysioNet `vfdb`).
- Plesinger F, et al. Taming of the monitors: reducing false alarms in intensive care units. *Physiol Meas* 2016;37(8):1313–1325 (CinC 2015 top-ranked approach).

**Handoffs & open questions:**
- **cln-alarm-safety-specialist:** decide whether DOWNGRADE (high→technical medium) is acceptable for VT and VF, or whether VF must stay CONFIRM-only. Set T_defer and the escalation counts.
- **sig-ecg-dsp-engineer:** second QRS detector (WQRS or Hamilton), the >40 Hz EMG band, and the Q31 kurtosis/band-power reference with golden vectors.
- **sig-ppg-motion-engineer:** a PPG pulsatility/perfusion detector that is robust to periodic motion, and PPG warm-up latency.
- **val-clinical-validation-scientist / val-biostatistician:** episode-level sample size for the downgrade upper bound, patient-disjoint CinC 2015 / CUDB / VFDB manifests, and the NSTDB-on-VT stress protocol.
- **emb-verification-engineer:** FSM model check, MC/DC coverage and the fault-injection campaign.
- **red-adversarial-ml-tester (challenger):** attack the arbiter with motion-at-VT-rate PPG, tremor, electrode tapping, and VT mixed with `em` noise.
- **reg-pccp-specialist:** encode the frozen thresholds and acceptance criteria.
- **Open:** behaviour for single-lead patches without PPG, where the design falls back to CONFIRM plus persistence only and false-alarm gains will be modest. Also, the VF spectral figures and the CinC 2015 scoring formula still need verification.

**Confidence:** medium. The architecture (an asymmetric gate with no discard path, positive-evidence-only suppression, and a structural plus statistical proof) follows directly from Li/Clifford/Behar and CinC 2015 [S21, S42–S44] and from standard safety engineering. The thresholds are a strategy, not values, until tuned on patient-disjoint data. The VF-specific SQI behaviour rests on Behar 2013 (M status) and needs confirming on CUDB/VFDB.
