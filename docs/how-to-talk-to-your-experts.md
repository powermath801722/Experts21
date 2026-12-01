# How to Talk to Your Experts

A practical guide to querying the 33-agent TinyML clinical-biosignal team (each agent with its own model brain and persona; see [`agent-brains.md`](agent-brains.md)): one specialist, one skill, or the whole team through the orchestrator. It ends with five high-leverage prompts built to force cross-disciplinary trade-offs.

> **Background:** the architecture, wiring and rules are in [`CLAUDE.md`](../CLAUDE.md). The roster and skill matrix are in [`expert-roster.md`](expert-roster.md), and the research the agents rely on is `docs/01`–`10`.

---

## 1. Exact syntax

### 1.1 Ask one specialist

> **One-click links for every agent:** the [Agent Directory](agent-directory.md) has an **Ask in Claude Code** link per agent, opening a Claude Code session prefilled with `@agent-<name>` and an example question, plus links to each agent's definition and knowledge folder on GitHub.

Run these from the repository root (`Experts21/`) so Claude Code loads `.claude/agents/`.

| Goal | Exact syntax | Notes |
|---|---|---|
| One task, typed mention | `@agent-tml-quantization-engineer Should our 30-s AF CNN use INT8 PTQ or QAT?` | `@agent-<name>` works for any project agent. While you type, the typeahead shows files; the mention still resolves on submit |
| One task, picker | Type `@`, choose **tml-quantization-engineer (agent)**, which inserts `@"tml-quantization-engineer (agent)"`, then write your question | Same effect as the typed form |
| Natural language | `Use the reg-pccp-specialist subagent to draft PCCP acceptance criteria for threshold changes.` | Claude decides whether to delegate. The `@` forms are more reliable |
| Whole session as that specialist | `claude --agent sig-ecg-dsp-engineer` | Every turn is answered by that agent with its preloaded skills |
| Headless / scripted | `claude -p --agent val-biostatistician "Sample size for AF episode Se ≥ 95%, lower CI bound ≥ 90%?"` | Good for CI or batch questions |

Agent names follow `<domain>-<role>`. The full list:

- **CLN:** `cln-cardiac-electrophysiologist`, `cln-hemodynamics-physiologist`, `cln-optical-physiology-specialist`, `cln-alarm-safety-specialist`
- **SIG:** `sig-ecg-dsp-engineer`, `sig-ppg-motion-engineer`, `sig-sqi-fusion-engineer`
- **TML:** `tml-biosignal-ml-architect`, `tml-quantization-engineer`, `tml-distillation-scientist`, `tml-biosignal-data-engineer`
- **EMB:** `emb-ml-runtime-engineer`, `emb-firmware-architect`, `emb-verification-engineer`
- **HWP:** `hwp-low-power-hardware-engineer`, `hwp-power-characterization-engineer`, `hwp-safety-emc-engineer`
- **VAL:** `val-biostatistician`, `val-clinical-validation-scientist`, `val-fairness-shift-analyst`
- **REG:** `reg-regulatory-strategist`, `reg-pccp-specialist`, `reg-quality-risk-engineer`
- **SEC:** `sec-device-security-architect`, `sec-privacy-governance-officer`
- **PRD:** `prd-systems-architect`, `prd-clinical-product-strategist`
- **RED:** `red-adversarial-ml-tester`, `red-device-pentester`, `red-evidence-leakage-auditor`
- **Team:** `orchestrator`, `meta-agent`, `evidence-librarian` (haiku, fast factual lookups)

A single specialist answers inside its own remit only. When it needs another domain it lists a **Handoff** to that agent, rather than guessing. If your question crosses domains, use the orchestrator.

### 1.2 Run a skill directly (no agent)

```text
/leakage-audit Check whether our MIT-BIH results used the de Chazal DS1/DS2 split.
```

Any of the 35 skills in `.claude/skills/` works as `/<skill-slug>`, for example `/energy-budgeting`, `/pccp-authoring` or `/threat-modeling`. The skill runs in your current conversation instead of an isolated agent.

### 1.3 Ask the full team (via the orchestrator)

| Mode | Exact syntax | When to use |
|---|---|---|
| **Recommended** | `claude --agent orchestrator`, then type your question | The orchestrator is the main thread. Its `Agent(...)` allowlist is enforced, and it dispatches specialists in parallel directly |
| Headless | `claude -p --agent orchestrator "<your question>"` | Scripts, CI, saved reports |
| From a normal session | `@agent-orchestrator <your question>` | Explicit routing |
| Implicit | Just ask a biosignal question in a normal session | The routing rule in `CLAUDE.md` sends it to the orchestrator |

Depth-limited environments set `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`, as this repo's cloud container does. There, an orchestrator running as a subagent has no `Agent` tool, so it replies `## DISPATCH-REQUIRED` with its routing plan and briefs. The main session then runs those briefs and calls the orchestrator back in `SYNTHESIZE:` mode, following `CLAUDE.md`. Starting with `claude --agent orchestrator` avoids the round-trip.

**What you get back:** the unified response format:

- Bottom line
- Integrated recommendation (attributed to agent codes, cited `[S##]` with H/M/V)
- Trade-offs and conflict-resolution table
- Quantities and budgets
- Unresolved dissent
- Next actions with owners
- New sources (for human review; `docs/10-sources.md` is never edited by agents)
- Agents consulted

### 1.3b Teach an agent, then check it read your documents

1. Upload your documents into the agent's knowledge folder on GitHub. Use the **Upload files** links in the [Agent Directory](agent-directory.md); the TinyML lead also has a [starter pack](../templates/tml-biosignal-ml-architect/README.md). Then add `INDEX.md` rows.
2. **Pull the latest from `main`** so your checkout has the new files.
3. Ask the agent by its exact slug. For the TinyML / embedded biosignal lead:

```text
@agent-tml-biosignal-ml-architect Using the new documents in your knowledge folder and the docs/ research, evaluate whether our target MCU memory and latency budget supports a quantized 1D-CNN/ResNet-style arrhythmia classifier with real-time signal quality gating, identify the top three technical bottlenecks or risks to resolve first, and list the exact files you consulted.
```

The agent's Step 0 makes it read its folder first and list the files it used. Unindexed uploads are labelled "unindexed" and treated as unreviewed.

[`reports/knowledge-test/`](../reports/knowledge-test/README.md) has this exact test run twice, without and with `INDEX.md` rows. Both runs are verified from the agent's own tool calls by `scripts/team/check_knowledge_use.py`.

**Repeat for each agent you care about.** If an answer is off (an ignored file, the wrong figures, the wrong voice), tell Claude what you expected and ask it to fix that agent.

### 1.4 Tips that change answer quality

1. **Give the hard constraints up front:** MCU and memory, signals and leads, population, setting, intended use, battery target, alarm latency, regulatory market. The orchestrator copies them into every brief, because specialists never see your conversation.
2. **Ask for numbers on common axes:** sensitivity, false alarms/patient-day, coverage, µA / days, kB SRAM/flash, latency in s, PCCP impact.
3. **Ask for a challenger by name** if you want a specific adversary, e.g. "include `red-adversarial-ml-tester`". The orchestrator adds one automatically for claim-bearing questions.
4. **Ask for a saved report:** "save the unified answer to `reports/`".
5. **Follow up in the same session.** The orchestrator can re-brief only the agents a follow-up affects.

---

## 2. Five high-leverage multi-agent prompts

Each prompt is written for the orchestrator. Paste it after `claude --agent orchestrator`, or prefix it with `@agent-orchestrator`. Each one names constraints that genuinely conflict, so the team has to quantify, resolve by precedence and record dissent rather than optimise one axis.

### Prompt 1: Quantization accuracy vs SRAM vs false alarms

```text
Device: single-lead ECG patch on nRF52832 (Cortex-M4F 64 MHz, 64 kB SRAM, 512 kB flash) running Zephyr + BLE.
Task: on-device beat classification (AAMI N/S/V/F) plus 30-s AF/VT rhythm detection.
Hard constraints: TFLM arena ≤ 20 kB after BLE stack and buffers; AF episode Se ≥ 95%; VT Se ≥ 98%;
≤ 1 false VT alarm per patient-day; inter-patient (de Chazal DS1→DS2) + INCART external test only.

Compare FP32 baseline vs INT8 PTQ vs INT8 QAT vs 16x8 vs mixed INT4 (middle layers) vs structured pruning + INT8.
For each option give: params, MACs, peak SRAM, flash, latency on M4F, µJ/inference, per-class Se/+P deltas
(especially S and V), false alarms/day after SQI gating and persistence logic, and calibration-set requirements.
Then pick one option, state which constraint you relaxed if none fits, and resolve conflicts by the team's
precedence order. Include a red-team check of quantization-boundary failures and a PCCP note on what a
later precision change would require.
```

*Likely routing:* `tml-biosignal-ml-architect`, `tml-quantization-engineer`, `emb-ml-runtime-engineer`, `sig-sqi-fusion-engineer`, `cln-alarm-safety-specialist`, `hwp-power-characterization-engineer`, `val-biostatistician`, then `red-adversarial-ml-tester`.

*Trade-off forced:* SRAM and flash pressure push toward INT4 and pruning. Minority-class sensitivity and the false-alarm budget push back. The answer must show per-class deltas, not overall accuracy.

### Prompt 2: Inter-patient validation protocol under latency and battery targets

```text
We need a validation protocol for a 14-day ECG patch (2 leads) that alarms on VT/VF within 10 s and notifies
AF episodes ≥ 30 s, with ≥ 14 days battery on a 220 mAh cell. Model runs INT8 on-target.

Design the full evidence ladder: retrospective (which databases, exact patient-level split manifests, external
holdout), target-device retrospective, prospective silent mode, pivotal study, post-market monitoring.
Specify endpoints (beat, episode, duration, patient, alarm level), reference standard and adjudication,
sample size per subgroup (sex, age, BMI, lead placement, pacing/BBB), and how coverage and false alarms/day are reported.

Show how the latency target (persistence windows, SQI gating) and the battery target (inference cadence,
BLE event policy) constrain what the study can claim, and quantify the sensitivity/latency/energy trade-off.
Have the leakage auditor attack the protocol before you finalize it.
```

*Likely routing:* `val-clinical-validation-scientist`, `val-biostatistician`, `val-fairness-shift-analyst`, `tml-biosignal-data-engineer`, `cln-cardiac-electrophysiologist`, `cln-alarm-safety-specialist`, `hwp-power-characterization-engineer`, `emb-firmware-architect`, then `red-evidence-leakage-auditor`.

*Trade-off forced:* longer persistence windows cut false alarms but break the 10-s VT latency. Lower inference cadence saves battery but weakens episode sensitivity. All three have to be validated together, not in isolation.

### Prompt 3: HIPAA / FDA SaMD exposure audit across firmware, BLE/cloud sync and model updates

```text
Audit our regulatory and privacy exposure end to end. System: wrist device (Cortex-M33, TrustZone) with on-device
PPG AF detection and optional single-lead ECG; BLE to a phone app; phone syncs events, 30-s strips and hourly
summaries to our cloud; clinicians at partner clinics review alerts; we want to retrain monthly on uploaded strips
and push model updates OTA.

Cover: device vs wellness vs CDS boundary and likely product code/predicates; HIPAA (covered entity/BA?) vs FTC
HBNR vs state law vs GDPR for each data flow; de-identification of waveforms for retraining; FD&C §524B cyber-device
obligations (SBOM, threat model, vulnerability plan); a STRIDE pass over firmware, BLE pairing, phone, cloud and the
OTA/retraining pipeline; and what a PCCP must contain so monthly retraining does not need a new submission.

Produce a single exposure register: risk, regulation/standard, system component, severity, owner, mitigation,
residual risk. Resolve conflicts between data-hungry retraining and privacy/regulatory constraints by precedence,
and have the device pentester try to break the OTA and pairing assumptions.
```

*Likely routing:* `reg-regulatory-strategist`, `reg-pccp-specialist`, `reg-quality-risk-engineer`, `sec-device-security-architect`, `sec-privacy-governance-officer`, `emb-firmware-architect`, then `red-device-pentester`.

*Trade-off forced:* monthly retraining and strip uploads raise data value but also HIPAA/BA exposure, re-identification risk (ECG is biometric), 524B scope and PCCP complexity.

### Prompt 4: Wrist-PPG AF screening, with fairness vs coverage vs battery vs claims

```text
Product: wrist PPG AF screening notification (green + IR LEDs, 3-axis accelerometer, Cortex-M4F), OTC, adults 50+.
Constraints: ≥ 7 days battery; PPV of an AF notification ≥ 0.80 at the intended-use prevalence; no disparate
performance across objectively measured skin pigmentation (not Fitzpatrick alone).

Decide: PPG sampling rate and LED duty/AGC; motion (stillness) gating thresholds; SQI gates; IBI-feature model vs
small CNN; tachogram persistence rules. For each design point quantify: battery days, analysable coverage (overall
and per pigmentation stratum and activity context), Se/Sp/PPV, and energy per day spent on LEDs.

Then design the pigmentation-stratified validation and draft the labeling claims and limitations the evidence
would actually support. Resolve the conflict between more coverage (less gating, more LED power) and PPV/battery
by precedence, and have the evidence auditor check every claim against the planned evidence.
```

*Likely routing:* `cln-optical-physiology-specialist`, `sig-ppg-motion-engineer`, `sig-sqi-fusion-engineer`, `tml-biosignal-ml-architect`, `hwp-low-power-hardware-engineer`, `hwp-power-characterization-engineer`, `val-fairness-shift-analyst`, `prd-clinical-product-strategist`, `reg-regulatory-strategist`, then `red-evidence-leakage-auditor`.

*Trade-off forced:*

- Tighter motion gating raises PPV but cuts coverage, unevenly across subgroups.
- Higher LED current improves SNR in darker skin but costs battery.
- Claims have to reflect coverage and stratified results.

### Prompt 5: Hemodynamic-deterioration early warning, and where to compute

```text
Use case: post-surgical general-ward patients wear an ECG + PPG patch for 72 h. Goal: warn nurses of deterioration
(hypotension MAP < 65 mmHg proxy, rising shock-index proxy, respiratory-rate rise, SpO2 fall) 15–60 min early,
without adding to alarm fatigue (target ≤ 2 actionable-alarm-equivalents per patient-day).

Compare three partitions: (A) all features + model on the patch, (B) features on the patch, model on the bedside
hub/phone, (C) raw upload with cloud model. For each give: patch energy and battery life, BLE bandwidth, alarm latency
and behaviour on link loss, model size limits, data-privacy exposure, cybersecurity surface, and how threshold or
model changes would be governed (PCCP vs new submission).

Define labels and features from MIMIC/VitalDB with subject-level splits, the evaluation (lead time, sensitivity,
alarms/patient-day, calibration, decision curves), and the escalation/alarm design. Pick a partition, record it as an
architecture decision record with quantified trade-offs, and include an adversarial review of SQI and low-perfusion
failure modes.
```

*Likely routing:* `cln-hemodynamics-physiologist`, `cln-alarm-safety-specialist`, `tml-biosignal-ml-architect`, `prd-systems-architect`, `hwp-power-characterization-engineer`, `emb-firmware-architect`, `val-biostatistician`, `reg-pccp-specialist`, `sec-privacy-governance-officer`, then `red-adversarial-ml-tester`.

*Trade-off forced:* on-device compute saves bandwidth and privacy exposure but limits model capacity and updates. Cloud compute adds link-loss latency, PHI exposure and 524B surface. The alarm budget caps sensitivity.

---

<!-- LIVE-SESSIONS:START -->

## 3. Live team sessions (Step 6 results, t01–t07)

These are the **actual unified answers** the team produced for seven cross-disciplinary prompts. Each was run headless as
`claude -p --agent orchestrator "<prompt>"` by `scripts/team/run_sessions.py` (read-only tools, so nothing in the repo was edited).
Each prompt pulls on conflicting constraints, so the orchestrator had to dispatch specialists in parallel, add a red-team challenger,
resolve conflicts by precedence and return one answer.

- **Totals:** 7 team sessions · $71.72 for the successful runs (re-runs after usage-limit failures are not included).
- **Raw files:** full transcripts in [`../reports/sessions/2026-11-30/team/`](../reports/sessions/2026-11-30/team/), with a run index and the 12 single-specialist sessions in [`../reports/sessions/2026-11-30/README.md`](../reports/sessions/2026-11-30/README.md).
- **Caveat:** these are **unreviewed agent outputs**. Every number is a pre-measurement estimate unless the answer says otherwise, and the challengers' caveats inside each answer apply. Treat them as worked examples of how the team reasons, not as validated engineering results.

| # | Prompt | Specialists consulted | Time | Cost |
|---|---|---|---|---|
| [t01](#t01-quantization-accuracy-vs-sram-vs-false-alarms) | Quantization accuracy vs SRAM vs false alarms | 10 | 998 s | $10.94 |
| [t02](#t02-inter-patient-validation-protocol-under-latency-and-battery-targets) | Inter-patient validation protocol under latency and battery targets | 8 | 692 s | $5.88 |
| [t03](#t03-hipaa--fda-samd-exposure-audit-across-firmware-blecloud-sync-and-model-updates) | HIPAA / FDA SaMD exposure audit across firmware, BLE/cloud sync and model updates | 6 | 650 s | $6.09 |
| [t04](#t04-wrist-ppg-af-screening-with-fairness-vs-coverage-vs-battery-vs-claims) | Wrist-PPG AF screening, with fairness vs coverage vs battery vs claims | 13 | 1741 s | $19.12 |
| [t05](#t05-hemodynamic-deterioration-early-warning-and-where-to-compute) | Hemodynamic-deterioration early warning, and where to compute | 14 | 831 s | $14.75 |
| [t06](#t06-12-lead-teacher--single-lead-student-and-cpu-vs-npu) | 12-lead teacher → single-lead student, and CPU vs NPU | 10 | 832 s | $10.91 |
| [t07](#t07-post-market-drift-investigation) | Post-market drift investigation | 11 | 350 s | $4.02 |

### t01: Quantization accuracy vs SRAM vs false alarms

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
Device: single-lead ECG patch on nRF52832 (Cortex-M4F 64 MHz, 64 kB SRAM, 512 kB flash) running Zephyr + BLE. Task: on-device beat classification (AAMI N/S/V/F) plus 30-s AF/VT rhythm detection. Hard constraints: TFLM arena ≤ 20 kB after BLE stack and buffers; AF episode Se ≥ 95%; VT Se ≥ 98%; ≤ 1 false VT alarm per patient-day; inter-patient (de Chazal DS1→DS2) + INCART external test only. Compare FP32 vs INT8 PTQ vs INT8 QAT vs 16x8 vs mixed INT4 vs structured pruning + INT8: params, MACs, peak SRAM, flash, latency, µJ/inference, per-class Se/+P deltas (S and V), false alarms/day after SQI gating and persistence, and calibration-set needs. Pick one, state what you relaxed if nothing fits, resolve conflicts by precedence, include a red-team check of quantization-boundary failures and a PCCP note.
```

**Run:** 998 s · $10.94 · full transcript: [`t01-quant-sram-falsealarms.md`](../reports/sessions/2026-11-30/team/t01-quant-sram-falsealarms.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| TML-2 | `tml-quantization-engineer` | Ines | Quantization & Compression Engineer |
| TML-1 | `tml-biosignal-ml-architect` | Rafael | Biosignal ML Architect |
| EMB-1 | `emb-ml-runtime-engineer` | Dmitri | Embedded ML Runtime Engineer |
| HWP-2 | `hwp-power-characterization-engineer` | Felix | Power & Energy Characterization Engineer |
| SIG-3 | `sig-sqi-fusion-engineer` | Kenji | Signal-Quality & Sensor-Fusion Engineer |
| CLN-1 | `cln-cardiac-electrophysiologist` | Amara | Cardiac Electrophysiologist |
| VAL-1 | `val-biostatistician` | Samuel | Biostatistician |
| RED-1 | `red-adversarial-ml-tester` | Zara | Adversarial-ML Red-Teamer |
| REG-2 | `reg-pccp-specialist` | Marcus | PCCP & AI-Lifecycle Specialist |
| RED-3 | `red-evidence-leakage-auditor` | Ruth | Clinical-Evidence & Leakage Auditor |

<details><summary><strong>Full unified answer for t01</strong> (click to expand)</summary>

### Which compression scheme should the nRF52832 ECG patch ship (N/S/V/F beats plus 30-s AF/VT), and does it meet the targets?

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

#### Integrated recommendation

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

#### Trade-offs and conflict resolutions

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

#### Quantities and budgets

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

#### Unresolved dissent and open questions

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

#### PCCP note (REG-2, draft; not legal advice. Have counsel review it and re-check guidance versions, e.g. whether the Jan 2025 lifecycle draft [S91] is now final)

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

#### Red-team: quantization-boundary checks (RED-1)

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

#### Next actions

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

#### New sources (not yet in docs/10-sources.md; for a human to review)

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

#### Agents consulted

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

</details>

### t02: Inter-patient validation protocol under latency and battery targets

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
Design the validation protocol for a 14-day 2-lead ECG patch that alarms on VT/VF within 10 s and notifies AF episodes ≥ 30 s, with ≥ 14 days battery on 220 mAh, INT8 on-target. Cover the full evidence ladder with exact patient-level split manifests and external holdout, endpoints at beat/episode/duration/patient/alarm level, adjudication, sample size per subgroup, coverage and false-alarms/day reporting. Quantify how the latency target (persistence, SQI) and battery target (inference cadence, BLE policy) constrain what can be claimed. Have the leakage auditor attack the protocol.
```

**Run:** 692 s · $5.88 · full transcript: [`t02-validation-latency-battery.md`](../reports/sessions/2026-11-30/team/t02-validation-latency-battery.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| VAL-2 | `val-clinical-validation-scientist` | Chiara | Clinical Validation Scientist |
| CLN-1 | `cln-cardiac-electrophysiologist` | Amara | Cardiac Electrophysiologist |
| TML-4 | `tml-biosignal-data-engineer` | Mei | Biosignal Data Engineer |
| VAL-1 | `val-biostatistician` | Samuel | Biostatistician |
| VAL-3 | `val-fairness-shift-analyst` | Jamal | Fairness & Domain-Shift Analyst |
| SIG-3 | `sig-sqi-fusion-engineer` | Kenji | Signal-Quality & Sensor-Fusion Engineer |
| HWP-2 | `hwp-power-characterization-engineer` | Felix | Power & Energy Characterization Engineer |
| RED-3 | `red-evidence-leakage-auditor` | Ruth | Clinical-Evidence & Leakage Auditor |

<details><summary><strong>Full unified answer for t02</strong> (click to expand)</summary>

### Validation protocol for a 14-day, 2-lead ECG patch: VT/VF alarm within 10 s, AF notification for episodes ≥30 s, ≥14 days on 220 mAh, INT8 on-target

**Bottom line:** The protocol has six stages: public retrospective data, retrospective patch data, bench/hardware-in-the-loop, silent mode, a pivotal study with three cohorts, and post-market. Every claim-bearing number comes from the locked INT8 build running on the patch, with patient-level splits and patient-level CIs. The leakage auditor (RED-3) found **8 critical flaws** in the first draft, and the integrated design below fixes them:

- VT/VF sensitivity must be scored against a recorder that is independent of the patch.
- The episode length a VT/VF must reach to count must equal the length the device can actually alarm on.
- "10 s" must be defined in IEC 60601-1-8 terms, not as an internal timestamp.
- Each co-primary endpoint must be sized for about 93% power so that all of them together reach about 80%.
- The test-set reuse limit must be counted over the device's lifetime, not per release.
- The battery claim must rest on measurements of the signed production build.

**What latency allows you to claim:** VT ≥120 bpm and VF lasting about 5 s or more, alarmed at the patch. Delivery to a phone or clinician cannot be claimed.

**What battery allows:** a 1 s hop with a held BLE connection fits at about 183 µA (≈33 days, modelled). Raw streaming, or a VT/VF model of about 3 M MACs, pushes the 14-day claim to the edge or past it.

**Not yet verified:** the VT/VF enriched-cohort size and the exact sample-size numbers have not been run. Bash was denied to VAL-1, RED-3 and me.

#### Integrated recommendation

**1. Evidence ladder (VAL-2, with fixes from RED-3)**

| Stage | Data | What it may claim |
|---|---|---|
| **R1** public retrospective | Development: MITDB DS1 plus subject 201/202. Internal test: **DS2-clean** (DS2 without 202; canonical DS2 is also reported, flagged as leaky). EC57 tables on the AHA DB plus DS2-clean only [S113 H, S41 H]. NSTDB used for development only, never reported as performance (RED-3 F10) | Algorithm capability, gap between FP32 and INT8 |
| **R2** archived patch data | Archived 2-lead patch recordings, adjudicated | How much performance shifts on patch hardware |
| **B** bench/HIL | Digital and analog playback through the AFE. Golden-vector parity diff = 0. IEC 60601-2-27/-47 tests [S120 H]. Latency measured with an **external annunciation sensor** (F7) | Parity, latency, energy |
| **S** silent mode | Inpatient telemetry plus ambulatory AF patients. **Parameter manifest hashed and locked before S starts**; data from S is never used to retune (F18). SAP signed before the pivotal study | Failure modes, inputs to sample size (ICC, k, π) |
| **P** pivotal | Cohort A: consecutive intended-use patients, ambulatory, multi-site. Cohort B: patients enriched for paroxysmal AF. Cohort C: patients enriched for VT/VF (EP lab and monitored inpatients; ICD stored EGMs **excluded from P1**, F4) | The claims |
| **PM** post-market | Real-world use | Drift monitoring, input to the PCCP |

Cohort names follow VAL-1's scheme, which resolves a naming clash (RED-3 ix). Reporting guidelines: TRIPOD+AI [S83 H] for R1/R2, DECIDE-AI [S84 M] for S, STARD [S86 M] plus STARD-AI (new source) for P.

**2. Reference standard and adjudication (CLN-1, with RED-3 F1/F2)**
- Two blinded board-certified cardiologists, at least one an electrophysiologist, read independently. A third EP breaks ties.
- Agreement: κ ≥0.80 per 10 s epoch. Onset tolerance ±1 s for VT/VF and ±5 s for AF.
- **P1 (VT/VF sensitivity) is computed only on time covered by an independent recorder.** That is 100% of Cohort C, plus a Holter subset in Cohort A worn on days 1–2 **and** days 12–14. This merges CLN-1's "≥48 h" with VAL-3's wear-day design. Sensitivity read from the patch's own full-disclosure recording is a labelled secondary.
- Alarm strips, scanner candidates and a random ≥5% sample of non-alarm hours are shown to readers **mixed together and unlabelled**. The false-negative rate is corrected for verification bias using the random audit (Begg–Greenes/IPW).
- Clocks are re-aligned to R-peaks every hour to within 50 ms; uncorrected drift would be about 24 s over 14 days (CLN-1).
- Re-adjudication after unblinding covers discordant events plus an equal number of random concordant events, blinded.

**3. Rhythm definitions (CLN-1/SIG-3/VAL-2, resolved under conflict 1)**
- **Must-alarm** episodes are VT ≥120 bpm lasting ≥6 s and VF/VFL/polymorphic VT lasting ≥5 s. Sensitivity is reported in duration bins: <5, 5–10, 10–30 and ≥30 s.
- **Valid-optional:** NSVT, SVT with aberrancy, and wide-complex tachycardia of undetermined origin. Alarms on these are counted in the total alarm burden per day (F3).
- AF means ≥30 s. The same merge rule (gaps <10 s merged) and the same 15–30 s grey zone apply **equally to device output and reference** (F14).
- Flutter is a separate class.
- Pause, asystole and AV block are logged and adjudicated but do not alarm. This is a labelling limitation.

**4. Split manifests and external holdout (TML-4, with RED-3 F6/F11/F12)**
- Splits use `group_id`: connected components over subject links, source-ID crosswalks (including teacher pre-training corpora and CinC 2020/21 copies), SHA-256 of int16 at native rate and at 250 Hz, and near-duplicate matching (xcorr ≥0.99).
- CI asserts **0** shared group, hash or near-duplicate cluster across splits. An overlap that hasn't been checked counts as a failure.
- A hashed subject key spans R2, S, site A and the pivotal study, so no patient appears in more than one stage.
- **External holdout, used once, whole databases:** AFDB (AF), SDDB (VT/VF), INCART and SVDB (ectopy false positives), **CUDB** (VF; moved from development under conflict 5), and **prospective held-out sites**. Chapman/Ningbo/Georgia are reserved for the 10 s AF stratum only and **excluded from episode endpoints** (F11).
- Development only: PTQ calibration set, SQI thresholds, persistence parameters and the lead transform, each hashed into the manifest.
- Governance:
  - A **lifetime** run ledger for each partition.
  - Each PCCP modification is tested on a **newly sequestered prospective holdout** [S90 H].
  - Exceeding the run budget fails CI.
  - Every result row carries the flatbuffer SHA, the firmware SHA and the parity run ID (F17).

**5. Endpoint hierarchy (VAL-1/VAL-2/SIG-3, resolved under conflicts 3, 4 and 13)**
- **VT/VF family.** All co-primaries must pass (intersection-union test, α 0.025 one-sided). Each is sized for about **93% power**.
  - **(a) Timely sensitivity:** detected within 10 s, measured end-to-end on independent-reference time. Misses count as failures. Target point ≥0.95, lower bound ≥0.90.
  - **(b) False VT/VF alarms:** all physiological alarms per **worn** patient-day. Upper bound ≤0.2/day.
  - **(c) Zero SQI-suppressed true VT/VF.**
  - Secondaries:
    - CLN-1's distribution criteria: median ≤0.1/day and 95th-percentile patient ≤1/day.
    - p95 latency, with misses censored (F9).
    - Duration-binned sensitivity.
    - Results per source, with no pooled claim.
    - Phone-delivery latency while connected.
    - Percentage of time connected.
    - Zero sustained VT/VF unalarmed by 30 s, reported with a 3/n upper bound (F23).
- **AF family.** Co-primaries:
  - AF episode Se (lower bound ≥0.85);
  - AF episode +P **observed in Cohort A only** (point 0.85, lower bound ≥0.80; F15);
  - patient-level Sp (lower bound ≥0.90).
  - Fixed-sequence secondaries: patient Se (lower bound ≥0.90), AF duration Se/+P, burden MAE ≤2 percentage points, false AF notifications ≤0.5/day.
  - PPV at an assumed π is labelled "modelled".
- **Coverage** (a gated secondary): median analysable time on either lead ≥90%. Reported across three denominators (prescribed, worn, analysable), by wear-day and by activity. Sensitivity is always given twice: on analysable time and end-to-end (SIG-3).
- **INT8 versus FP32:** results must be bit-exact. FP32→INT8 Δ ≥ −1 percentage point per class. No VT/VF episode may be missed by INT8 that FP32 caught. The false-alarm ratio's upper bound must be ≤1.10. The FP32-vs-INT8 non-inferiority test runs on development data, never on test data (VAL-1, F17).

**6. Sample size (VAL-1, checked by hand by RED-3; not executed)**

| Endpoint | VAL-1 | RED-3 by-hand check |
|---|---|---|
| AF patient Se 0.95 vs goal 0.90, 90% power | ≈300 AF+ | ≈304 |
| VT/VF Se 0.98 vs goal 0.90 | 80 independent episodes | **70** (exact); ×DEFF 1.6 ≈ 112 episodes / ~38 patients |
| VT/VF Se with a realistic expected 0.95 and the joint-power correction | — | **≈238 independent episodes**; VAL-1's "≥50 VT/VF patients" is **optimistic** |
| Episodes needed if none are missed, for lower bound 0.90 / 0.95 | 36 / 72 | 36 / 72 |

- Enrolment (VAL-1): about **1,240 (A) + 355 (B) + 70 (C) ≈ 1,665**. Cohort C must be re-sized upward. Without enrichment, about 3,700 would be needed.
- Clustering:
  - Estimate ICC during silent mode.
  - Cap the number of episodes counted per patient, or also report patient-averaged Se, to handle VT storms (F16).
  - Clopper–Pearson on effective n is the pre-specified primary method whenever there are no misses or fewer than 30 clusters (F20).

**7. Subgroups (VAL-3 and VAL-1, merged under conflict 7)**
- Sample-size tiers, in patients with events:

| Patients with events | How the subgroup is reported |
|---|---|
| <10 | "Insufficient data" |
| 10–37 | Descriptive, exact CI |
| ≥38 | Estimation, CI half-width ≤0.07 |
| ≥80 | Formal non-inferiority test, δ 5 percentage points |

- Holm correction across sex and three age bands.
- Gated on false alarms per day and coverage (cheap, because these depend on patient-days):
  - age ≥75;
  - BMI ≥30;
  - QRS ≥120 ms or BBB, for VT false alarms;
  - activity context;
  - wear days 10–14.
- VT/VF sensitivity by subgroup is descriptive only.
- Labelling may say "no disparity" **only** if a non-inferiority test passes (F21).
- Wear completion is reported by Kaplan–Meier, along with coverage per *prescribed* day (F22).
- Inputs from every source go through the patch AFE model and the bit-exact DSP before any shift analysis.

**8. Battery validation (HWP-2, with RED-3 F8)**
- Bench: 3 cell lots × 10 units, tested at 5, 25 and 40 °C on aged cells. Five replay profiles: nominal, 24 h AF plus NSVT, alarm-heavy, 50% link loss, and noise.
- Pass criterion: the one-sided 95/95 lower tolerance bound must be **≥336 h plus 24 h of reserve** after the low-battery alarm.
- Tests run **only on the signed production build hash used in the pivotal study**.
- In the study: per-patient Kaplan–Meier of time to 14 days. Battery death counts as lost coverage and as a miss.
- Golden-vector parity must hold at minimum voltage (Vmin).

#### How latency and battery constrain the claims

| Constraint | Quantified effect | Claim consequence |
|---|---|---|
| Window/hop/persistence (SIG-3) | 4 s window, 1 s hop, 3-of-4 persistence: detection median 5.5 s, max 6.0 s, 7.0 s if one window is missed, worst case to the phone 10.0 s. A 5 s window with 2.5 s hop and 2-of-3 persistence reaches **11.1 s** with one miss. A 10 s window with 5 s hop reaches 16.6 s | Only a hop of about 1 s holds the 10 s worst case. "10 s" = onset to high-priority signal generated at the patch |
| Shortest alarmable episode | f·W + (k−1)H ≈ **4.4 s** (f = 0.6, V; must be measured with an onset sweep) | The claim covers VT/VF of about 5 s or more, **not** "sustained ≥30 s VT" semantics. Artefact longer than about 4–6 s cannot be rejected by persistence alone, so false alarms per day must be *measured*; independence-based arithmetic is invalid |
| SQI versus VF | bSQI, kSQI and template correlation all fall during VF [S44 M] | The VT/VF path can be vetoed only by a hardware fault, or by motion plus lead disagreement plus basSQI together. A veto is never silent: it raises an "unanalysable" technical alarm. In end-to-end Se, VT/VF during unanalysable time counts as a miss |
| Energy at cadence (HWP-2) | 1 s hop plus a 1 s BLE connection interval: **183 µA → 32.7 days** at 0.65 derating. A ~3 M MAC model (≈0.70 mJ, consistent with SIG-3's 0.75 mJ): 339 µA → 17.6 days, **13.5 days at 0.5 derating (fail)**. Raw streaming: 376 µA → 15.9 / 12.2 days. ADS1292R-class AFE: 16.1 days | VT/VF model compute ≤1.5 M MAC/s. No streaming |
| BLE policy | A 10 s end-to-end alarm needs a **held connection** (1 s interval with peripheral latency costs about 3–7 µA). Connecting on demand cannot meet 10 s | Phone-delivery latency is a secondary endpoint, valid only while connected. Report % time connected per patient-day. Link loss raises a technical alarm [S119 H]. Alarms stored and forwarded later keep their original timestamp and a "late" flag |
| Full disclosure | 1.2 GB over 14 days needs ≥4 Gbit power-gated NAND (CLN-1, HWP-2) | The reference substrate costs flash and energy. The pivotal build may differ from the commercial build, so the battery claim is tied to the build hash (F8) |

**Claim template (SIG-3, edited for F3/F7):**
> "Alarms on VT ≥120 bpm ≥6 s and VF ≥5 s. End-to-end episode Se [x]% (95% CI), [y]% during analysable time. Onset to patch high-priority signal: median [z] s, p95 [w] s, timely Se@10 s [v]%. [F] false alarms per worn patient-day. Analysable on either lead [C]% of worn time. Phone delivery ≤[P] s while connected ([L]% of wear). Not claimed: shorter or slower VT, VT/VF during unanalysable time, clinician delivery. Se established in monitored/induced VT/VF populations; false-alarm rate in ambulatory use."

#### Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| 1. VT/VF eligibility | VAL-2: VT ≥6 s / VF ≥3 s. CLN-1: VT ≥10 s / VF ≥5 s. SIG-3: shortest alarmable ≈4.4–5.5 s. RED-3 F3: eligibility must equal claim | VT ≥120 bpm ≥6 s, VF ≥5 s, with duration-binned Se. The broader denominator is the harder test and matches device physics | 1 Safety, then 3 Evidence validity | CLN-1 must sign off; this departs from CLN-1's 10 s |
| 2. False-alarm target | VAL-2: upper bound ≤0.2/day. CLN-1: median ≤0.1 and p95 patient ≤1. VAL-1: illustrative 0.05 | Co-primary is upper bound ≤0.2 per worn day; CLN-1's distribution criteria are secondaries. All targets are V proposals | 1 Safety (alarm fatigue) | No ambulatory standard exists. Needs a Pre-Sub. Owner: CLN-4, which was **not consulted** |
| 3. AF primary level | VAL-2: episode Se/+P. VAL-1: patient Se/Sp | Episode Se, episode +P (Cohort A) and patient Sp are co-primaries, since the claim is per episode; patient Se is the first secondary | 2 Regulatory: claim must match evidence | VAL-1 must size the episode-level co-primaries (gap) |
| 4. Meaning of "10 s" | SIG-3/CLN-1: device declaration. HWP-2: end-to-end. RED-3 F7: IEC alarm-signal generation | Onset to high-priority signal generated at the patch, measured with an external sensor. Phone delivery is secondary | 2 Regulatory [S119 H], then 1 Safety | VF patients can't respond to a local alarm, so it only reaches bystanders (HWP-2). Product decision for a human |
| 5. Role of LTAFDB/VFDB/CUDB | VAL-2: external. TML-4: development plus 30% internal | CUDB is held out whole as external VF data. LTAFDB and VFDB stay in development (with 30% internal test). SDDB and AFDB are external | 3 Evidence validity over 5 Feasibility | Less VT/VF training data. TML-4 to confirm volume |
| 6. Coverage target | VAL-2: median ≥90%. VAL-1: ≥85% | Median ≥90% on either lead, gated | 3 Evidence validity | Unmeasured on patch |
| 7. Subgroup minimum n | VAL-3: 10/30. VAL-1: 20/38/80 | Tiered: <10 / 10–37 / ≥38 / ≥80 | 3 Evidence validity | — |
| 8. Independence of reference | CLN-1: patch full disclosure. VAL-3 and RED-3 F1: not independent | P1 only on independent-recorder time | 3 Evidence validity, then 1 Safety | Adds Holter cost and burden |
| 9. Joint power | VAL-1: 80% per endpoint. RED-3 F5: ≈51% jointly | About 93% per co-primary, or simulated joint power | 3 Evidence validity | Cohort C grows. Owner: VAL-1 |
| 10. Energy per inference | SIG-3: 0.75 mJ. HWP-2: ≈0.24 mJ at 1 M MAC | HWP-2 owns the model. SIG-3's figure corresponds to HWP-2's 3 M MAC case. Cap the VT/VF model at ≤1.5 M MAC/s; measure | 5 Feasibility under 1 Safety (battery) | Nothing measured yet. Owner: HWP-2 |
| 11. Derating | HWP-2: 0.65 design point. Brief: 0.80–0.85 | 0.65, plus a 0.5 worst-case check | 1 Safety (battery for continuous monitoring) | Cell chemistry unknown (coin cell vs pouch). Owner: HWP-1 |
| 12. Test-set reuse | TML-4: ≤5 runs per release, retire after 2× overrun. RED-3 F6: unlimited across releases | Lifetime ledger; a fresh prospective holdout for each PCCP modification | 2 Regulatory, then 3 Evidence validity | Ongoing data-collection cost |

No lower tier has overridden a higher one. However, two items need **explicit human risk-acceptance** before the SAP is locked:
- Whether Cohort C (EP lab, monitored, induced episodes) may stand in for sensitivity to spontaneous ambulatory VT/VF.
- Whether paced and ICD patients are included and powered, or excluded in the IFU.

#### Quantities and budgets

| Quantity | Value | Agent |
|---|---|---|
| Battery average-current budget | 655 µA nominal; 557 / 524 / **426** / 327 µA at 0.85 / 0.80 / 0.65 / 0.50 derating | HWP-2 |
| Recommended configuration | 4 s window, 1 s hop, 3-of-4 persistence, 1 s BLE interval: 183 µA, 32.7 days (modelled) | HWP-2, SIG-3 |
| Compute ceiling | ≈4.1 M MAC/s; design target ≤1.5 M MAC/s; 0.234 nJ/MAC on M4/M33 (M) | HWP-2 |
| Latency, recommended configuration | Median 5.5 s, max 6.0 s / 7.0 s; to phone ≤10.0 s; 86,400 inferences/day | SIG-3 |
| Shortest alarmable VT | ≈4.4 s (f = 0.6, V) | SIG-3 |
| Full disclosure storage | 1 kB/s; 86 MB/day; 1.2 GB over 14 days | CLN-1, HWP-2 |
| Clock drift if not re-aligned | ≈24 s over 14 days at ±20 ppm | CLN-1 |
| PPV of a patient-level AF notification (Se .95 / Sp .98) | 71% at π = 5%; 95% at π = 30% | VAL-1, RED-3 |
| VT/VF alarm PPV (r = 0.001/patient-day) | 1.9% at 0.05 false alarms/day; 9% at 0.01; 50% at 0.001 | VAL-1 |
| Enrolment | ≈1,665 (A 1,240 / B 355 / C 70, C to be increased); ≈3,700 without enrichment | VAL-1, RED-3 |
| VT/VF episodes needed | 112 (exact, optimistic) up to ≈238 independent (realistic, joint power) | RED-3 |
| Battery bench test | ≥30 units; 95/95 lower bound ≥360 h | HWP-2, RED-3 |

#### Unresolved dissent and open questions
- **Sample-size numbers have not been executed.** VAL-1, RED-3 and I were all denied Bash. Running VAL-1's script (with the 93%-power and episode-level co-primary additions) is required before the SAP is locked.
- **VT/VF cohort size:** RED-3 calls "≥50 VT/VF patients" optimistic. VAL-1 hasn't responded.
- **Representativeness of Cohort C** (induced, monitored, sedated patients) versus ambulatory VT/VF: VAL-2 and RED-3 both rate this a high risk. It needs an FDA Pre-Sub.
- **Paced, ICD and BBB patients:** include and power them, or exclude them in the IFU? VAL-3 and CLN-1 flagged this; it is undecided.
- **Ambiguous BLE delay budget:** SIG-3 gives the 1 s-hop design 5.5–7.0 s at the device, while HWP-2 gives 8–9 s end-to-end. These are different endpoints but need a single number.
- **Unverified dataset facts:** AFDB/LTAFDB and VFDB/MITDB/CUDB overlap, Icentia11k's CC BY-NC-SA licence for commercial use, and record counts. PhysioNet was unreachable.
- **Unsourced targets:** every numeric acceptance target is a V-status team proposal, not a predicate or guidance value.
- **Gaps in the panel:** CLN-4 (alarm safety), REG-1/REG-2 (Pre-Sub, PCCP wording) and HWP-1 (cell chemistry, AFE choice) were not consulted. Their sign-off is needed before the protocol is final.

#### Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Run exact Clopper–Pearson and negative-binomial sizing at 93% power for each co-primary, including AF episode endpoints, and re-size Cohort C | VAL-1 | Bash access |
| Approve the VT ≥6 s / VF ≥5 s eligibility rule and the false-alarm targets | CLN-1, CLN-4 | Conflicts 1 and 2 |
| Write the source-ID crosswalk and near-duplicate CI assertion across all corpora, plus the cross-study subject key and lifetime ledger | TML-4 | PhysioNet access |
| Measure energy per inference, BLE, NAND and AFE currents; reconcile the energy-per-inference conflict | HWP-2, HWP-1 | Hardware selection |
| Run the onset-sweep test to measure f; bench-test latency with an external annunciation sensor | SIG-3, EMB-3 | Stage B build |
| Prepare the Pre-Sub on enriched-cohort sensitivity, 10 s wording and targets; map endpoints into PCCP acceptance criteria | REG-1, REG-2 | This protocol |
| Decide on paced/ICD patients and the intended-use π | PRD-2, REG-1 | Pre-Sub |
| Re-audit the locked SAP | RED-3 | All of the above |

#### New sources (not yet in docs/10-sources.md; for a human to review)
- Sounderajah V, et al. STARD-AI. *Nat Med.* 2025;31:3283–3289, doi:10.1038/s41591-025-03953-8 (H, checked by VAL-2; resolves the V status in [S86]).
- Al-Khatib SM, et al. 2017 AHA/ACC/HRS ventricular arrhythmia guideline (M); Zeppenfeld K, et al. 2022 ESC VA guideline (M); Healey JS, et al. ASSERT, *NEJM* 2012 (M). Reported by CLN-1.
- Nolle FM, et al. CREI-GARD (CUDB), *Comput Cardiol* 1986 (M/V); Greenwald SD, MIT MS thesis 1986 (VFDB/SDDB) (M/V). Reported by VAL-2, SIG-3 and TML-4.
- Moody & Mark 1983 (AFDB) (V); Petrutiu et al., *Europace* 2007 (LTAFDB) (V). Reported by TML-4.
- Clopper & Pearson 1934; Wilson 1927; Hanley & Lippman-Hand, *JAMA* 1983; Donner & Klar 2000; Mancl & DeRouen 2001; Field & Welsh 2007; Zhu & Lakkis 2014; FDA diagnostic-statistics guidance 2007 (all M). Reported by VAL-1.
- To retrieve (V): ANSI/AAMI EC38 status relative to IEC 60601-2-47; the Nordic nRF54L15 power tables; Apple's BLE accessory guidelines; cell pulse-discharge curves.

#### Agents consulted
- **VAL-2** (`val-clinical-validation-scientist`): the six-stage ladder, the endpoint hierarchy, the scarce-VT/VF source strategy and the reporting guidelines.
- **CLN-1** (`cln-cardiac-electrophysiologist`): three-tier VT/VF truth, AF rules, the adjudication protocol, clinical targets and database label gaps.
- **TML-4** (`tml-biosignal-data-engineer`): `group_id` manifest schema, the database-to-role assignment, the external holdout and governance.
- **VAL-1** (`val-biostatistician`): CI methods, sample sizes, enrolment, multiplicity and non-inferiority margins.
- **VAL-3** (`val-fairness-shift-analyst`): the subgroup table, shift tests, wear-day drift and post-market triggers.
- **SIG-3** (`sig-sqi-fusion-engineer`): latency budget per configuration, the SQI-vs-VF veto policy, coverage denominators and the claim template.
- **HWP-2** (`hwp-power-characterization-engineer`): the battery model, cadence and BLE configurations, claim constraints and the battery validation protocol.
- **RED-3** (`red-evidence-leakage-auditor`), wave 2: attacked the protocol and returned 24 findings (8 critical), 21 internal conflicts, a by-hand sample-size check and per-claim verdicts.

</details>

### t03: HIPAA / FDA SaMD exposure audit across firmware, BLE/cloud sync and model updates

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
Audit our regulatory and privacy exposure end to end: wrist device (Cortex-M33, TrustZone) with on-device PPG AF detection and optional single-lead ECG; BLE to a phone app; phone syncs events, 30-s strips and hourly summaries to our cloud; partner-clinic clinicians review alerts; monthly retraining on uploaded strips with OTA model updates. Cover device/wellness/CDS boundary and product code, HIPAA vs FTC HBNR vs state law vs GDPR per data flow, waveform de-identification, §524B obligations, a STRIDE pass (firmware, pairing, phone, cloud, OTA/retraining), and the PCCP content so monthly retraining needs no new submission. Produce one exposure register (risk, regulation, component, severity, owner, mitigation, residual risk) and have the device pentester attack the OTA and pairing assumptions.
```

**Run:** 650 s · $6.09 · full transcript: [`t03-hipaa-fda-exposure.md`](../reports/sessions/2026-11-30/team/t03-hipaa-fda-exposure.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| REG-1 | `reg-regulatory-strategist` | Helena | Regulatory Strategist (FDA & EU) |
| SEC-2 | `sec-privacy-governance-officer` | Leila | Privacy & Data-Governance Officer |
| SEC-1 | `sec-device-security-architect` | Viktor | Medical-Device Security Architect |
| REG-2 | `reg-pccp-specialist` | Marcus | PCCP & AI-Lifecycle Specialist |
| RED-2 | `red-device-pentester` | Malik | Device & Protocol Penetration Tester |
| RED-1 | `red-adversarial-ml-tester` | Zara | Adversarial-ML Red-Teamer |

<details><summary><strong>Full unified answer for t03</strong> (click to expand)</summary>

### End-to-end regulatory and privacy exposure audit: wrist PPG-AF device with optional single-lead ECG, BLE to phone, cloud, clinic portal, monthly retraining and OTA

**Bottom line:** The design can be cleared, but four structural problems need fixing before submission.

1. **Intended use.** The PPG-AF and ECG features are devices. They fit two OTC 510(k)s: 21 CFR 870.2790 (QDB) and 870.2345 (QDA). The clinic portal fails CDS criterion 1, so it belongs inside the device boundary as a display-only component. If clinicians start triaging, escalating or promising response times, the product becomes 870.1025 monitoring and alarm, and the PCCP cannot fix that.
2. **No single privacy regime applies.** The same 30-s strip falls under HIPAA in the clinic path, where you are a business associate (BA), and under FTC HBNR, WA MHMDA and GDPR in the consumer path. Retraining on clinic PHI is not a BA function. It needs per-record authorization or consent and an Expert Determination; Safe Harbor cannot de-identify raw waveforms.
3. **The PCCP is feasible, but monthly release is not.** Write it as "a candidate at most every 28 days, release only on pass". Expect real releases every 6–12 weeks.
4. **The red team broke several security and retraining controls.** Rollback protection, the self-test, the default mcumgr OTA command surface, retraining intake, the quantization calibration set and the one-sided rollout monitoring all failed as designed. The fixes are listed below.

None of the controls has been tested. Nothing here is legal advice. Every regime and classification call needs qualified counsel.

#### Integrated recommendation

1. **Claims and pathway.**
   - File a Pre-Sub, then two 510(k)s (QDB and QDA) with the PCCP inside them. Predicate lineage is DEN180042 and DEN180044; specific K-numbers still need to be pulled. (REG-1) [S102 M][S99 H][S100 H][S90 H]
   - Use "notification", not "monitoring", "diagnosis" or "alarm". Never state a clinician response time.
   - Hourly summaries stay general wellness only if they contain no AF, rhythm or burden content.
2. **Portal scope.**
   - Phase 1 portal shows device outputs only: no ranking, escalation or SLA.
   - Any prescription monitoring service is a separate Phase 2 submission: 870.1025 or De Novo, Enhanced documentation, and IEC 60601-1-8. (REG-1, REG-2) [S103 M][S94 M][S119 H]
3. **EU.**
   - Plan for MDR Rule 11 Class IIa, with IIb as a contingency.
   - The EU has no PCCP equivalent. Agree a predetermined change protocol with the notified body (MDCG 2020-3), otherwise ship a frozen EU model or a slower cadence. (REG-1, REG-2) [S110 M]
   - Build AI Act Art. 9–15 evidence into the technical file now.
4. **Privacy by data flow.** (SEC-2)
   - Tag every record at ingest with context (CLINIC or CONSUMER), jurisdiction and consent flags, and apply the strictest regime that could apply.
   - Sign BAAs (plus a subcontractor BAA with the cloud host) and Art. 28 DPAs with clinics before go-live.
   - Remove all third-party ad and analytics SDKs and enforce an egress allow-list in CI. This is the top FTC exposure (GoodRx/Premom/BetterHelp line). [S107 M][S108 M][S112 M][S105 H]
5. **Retraining data governance.** (SEC-2, REG-2, RED-1) [S105 H][S130 M]
   - A strip is eligible only with HIPAA §164.508 authorization or Expert Determination (US clinic), separate MHMDA "model improvement" opt-in (US consumer), or Art. 9(2)(a) explicit consent (EU).
   - Never claim raw strips are "de-identified". ECG identification is reported at 100% with 3–6 beats on curated data (M), and a 30-s strip holds about 30–50.
   - Keep a stable keyed pseudonym inside the enclave so patient-level splits hold (non-negotiable #1).
   - **Clinician review labels must never be used as training labels.** They are not blind to the device output, and that use also falls outside BA permitted uses.
6. **PCCP envelope.** (REG-2, refined by RED-1)
   - In scope:
     - M1: retrain weights at a fixed graph hash, arena size and SBOM.
     - M2: threshold, specified as an int8 code range whose dequantised probability is verified to lie in [a, b].
     - M3: PTQ recalibration on a **separately curated, versioned calibration set (not field uploads)**, with a per-tensor scale-drift gate.
   - Everything else needs a new submission: architecture, ops, precision, DSP, SQI, episode logic, alarm routing, new class or population, ECG/PPG role change, SOUP or toolchain changes.
7. **PCCP acceptance criteria.** All are conjunctive, int8 on target, and judged on patient-bootstrap CI bounds against the **original cleared model (v0)**. (REG-2, RED-1; margins pending VAL-1 sign-off)
   - Performance: Se δ 3 pp overall and 5 pp per subgroup; Sp δ 0.5 pp; false notifications per user-day RR ≤1.10; coverage ≥ v0 − 2 pp; intersectional subgroups with a minimum n.
   - Change control: cumulative churn vs v0 ≤10%; bit-exact parity with 0 mismatches.
   - Resources: energy ≤ v0 × 1.05.
   - Robustness and security: a physically plausible perturbation library, an SQI-false-pass bound, a trigger sweep, custodian-held secret canaries, reproducible training, and a membership-inference audit of both the model and its diff from the previous release.
8. **Retraining intake hardening.** (RED-1, RED-2)
   - A device signature proves origin, not that the physiology is real.
   - Add PPG–ECG coupling and liveness screens.
   - Replace per-patient caps with **per-cluster caps** (account, phone, payment, lot).
   - Require ≥50% of each cycle's new data from identity-verified cohort participants with concurrent ECG.
   - Plant seeded gold strips for each adjudicator.
   - Log selection propensity and run ECG-prompted random windows to counter the feedback loop where the model's own positives dominate training.
9. **Rollout.** Randomised staged rollout (5% → 25% → 100%) with **two-sided** sequential stopping. A drop in the notification rate, or a rise in the missed-AF proxy (a user-initiated ECG classified AF with no prior PPG notification), must also halt it, because a suppression backdoor looks like an improvement. (RED-1, REG-2)
10. **OTA and boot.** (SEC-1, with RED-2 fixes)
    - Use separate HSM keys (M-of-N quorum, offline root) for firmware and model images, a manifest carrying the PCCP modification ID, and A/B slots.
    - **Add a per-release monotonic model-version floor in TF-M protected storage**, separate from the rarely bumped OTP epoch counter.
    - **Compile out mcumgr shell, fs, os-reset and img-erase/confirm** in production and assert this in CI.
    - Treat the boot self-test as an **integrity control only**.
    - Enforce `min_fw_version` atomically so a model never runs against an incompatible DSP or runtime ABI.
11. **Pairing and link.** (SEC-1, RED-2) [S133 H][S127 H]
    - LESC Secure-Connections-Only with Numeric Comparison. Use NFC OOB if there is no display, never Just Works.
    - Every GATT characteristic, including SMP/DFU, requires authenticated encryption and rejects writes before encryption (BLESA).
    - App-layer AEAD from device to cloud, with the nonce counter persisted in TF-M storage.
    - Single bond, opened only by a button press.
12. **§524B package.** Every artefact is currently missing: threat model and DFDs, CVSS-scored risk assessment linked to ISO 14971, multi-patient and patchability views, SBOM per release (device, phone and cloud, with VEX), CVD and patch SLA, an independent pentest, and labelling. Build it now. (SEC-1) [S96 H][S97 H]

#### Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Monthly cadence vs evidence and EU route | Business: monthly. REG-2: a cycle takes about 5–6 weeks. REG-1: MDR significant change for each update | PCCP says "candidate ≤ every 28 days, ≤1 version in rollout, release on pass". Default to quarterly unless drift is shown. EU gets a frozen model or an agreed change protocol | Regulatory, then clinical validity | M; REG-2, REG-1 |
| Anti-rollback counter economy vs blocking reinstall of a worse model | SEC-1: bump OTP only at epochs (≈126 increments over 7 years would exhaust it). RED-2: any model in the same epoch can be freely reinstalled | Separate TF-M-stored version floor that advances on every release. OTP epoch stays rare. Rollback means re-signing the earlier model as a roll-forward | Safety > feasibility | M until hardware-tested; SEC-1, EMB-2 |
| Self-test as release assurance | SEC-1 and REG-2: confirm the image on the golden-vector self-test. RED-1 and RED-2: the golden vectors are known (self-check only), so a backdoored model passes | Self-test = integrity only. Behavioural assurance comes from off-device secret canaries and the trigger sweep | Safety | M; RED-1, REG-2 |
| Clinic data as training labels | REG-2: partner-clinic data allowed under a BAA. RED-1: labels are not blind to the device output. SEC-2: a BA cannot use them for product improvement | Clinic review is used for post-market surveillance only. Training labels come from blinded adjudicators | Regulatory/legal + clinical validity | L; SEC-2, VAL-2 |
| M3 calibration set source | REG-2: sampled from training data. RED-1: one poisoned window can set the activation ranges and hurt low-perfusion and darker-skin users | Curated, versioned design input plus a scale-drift gate | Clinical validity (subgroup) | L; TML-2 |
| Rollout monitoring | REG-2: stop on rises in false notifications, PPV or coverage. RED-1: suppression reads as improvement | Two-sided bands plus the missed-AF proxy | Safety | M; VAL-1 |
| Cluster-linkage poisoning defence vs data minimisation | RED-1: link account, phone and payment. SEC-2: minimise identifying metadata (non-negotiable #8) | Link in a segregated enclave with a retention limit. Don't export the linkage keys | Safety > privacy, but only with controls. **Flag for human risk acceptance** | M; SEC-2, SEC-1 |
| DP-SGD for privacy and Sybil-resistance vs per-class sensitivity | SEC-2 and RED-1: DP is useful. SEC-2 and RED-1 also note DP disproportionately hurts rare classes and minority subgroups | DP only if it passes every per-class and subgroup NI gate on int8. Phase 1 uses the MIA gate without DP | Safety/validity > privacy | **Unresolved**; TML-3, SEC-2 |
| Liveness and ACC–PP coherence screens vs coverage and fairness | RED-1: add them. They also risk discarding real low-perfusion AF | Re-baseline coverage at v0 and report rejection rate per subgroup | Safety vs validity, needs quantifying | **Unresolved**; SIG-3, CLN-3, VAL-3 |
| AI Act Annex I date | [S111]: 2 Aug 2027. REG-1 web check: Digital Omnibus moves it to 2 Aug 2028 (V) | Plan to 2027 until the Official Journal is checked (the conservative choice) | Regulatory | L; REG-1 |
| Portal commercial value vs display-only scope | Partner clinics want triage. REG-1 and REG-2: that creates monitoring and alarm obligations | Display-only in Phase 1. PRD was not consulted, so this is a business decision for a human | Regulatory > product | M; PRD-2 (gap) |

#### Exposure register

Severity is H/M/L from the specialists' qualitative ratings. It has **not** yet been scored with ISO 14971 or CVSS; that is REG-3's next action. Residual ratings assume the mitigation is implemented and verified.

| # | Risk | Regulation | Component | Sev | Owner | Mitigation | Residual |
|---|---|---|---|---|---|---|---|
| **Regulatory / boundary** | | | | | | | |
| 1 | Monthly model shipped without an authorised PCCP or outside its envelope (adulterated/misbranded) | FD&C §515C [S97 H]; PCCP guidance [S90 H] | Retraining, OTA | H | REG-2 | PCCP in the first 510(k). Graph, arena and SBOM identity gate. Release checklist | L–M |
| 2 | Portal scope creep into prescription monitoring (870.1025, IIb, Enhanced documentation, 60601-1-8) | [S99 H][S103 M][S94 M][S110 M] | Clinic portal | H | REG-1 / PRD-2 | Display-only Phase 1. Ban SLAs. Pre-Sub for Phase 2 | M |
| 3 | EU significant change on each retrain | MDR / MDCG 2020-3 (new); AI Act Art. 43(4) | EU SKUs | H | REG-1 | Agreed change protocol with the notified body, or frozen EU model | M–H |
| 4 | Off-label monitoring, diagnosis or AF-burden claims, including in hourly summaries | [S100 H] | App, marketing, clinic materials | M–H | PRD-2 | Banned-terms list, claims matrix, regulatory sign-off | L–M |
| 5 | Predicate mismatch (INT8 TinyML, portal, OTA) leads to NSE or De Novo | 510(k) substantial equivalence [S102 M] | Whole system | M | REG-1 | Pre-Sub, nearest K-numbers, on-target evidence | M |
| 6 | Safety rollback not handled as a correction or MDR report | 21 CFR 806/803 (new) | Post-market | M | REG-3 | Pre-specified reportability decision tree | L |
| 7 | Relying on stale guidance (CDS Jan 29 2026, possible Aug 2025 PCCP revision, AI Act date) | [S99 H][S90 H][S111 V] | Regulatory file | M | REG-1 | Quarterly re-verification log | L |
| **Privacy** | | | | | | | |
| 8 | Health events leak through third-party SDKs | FTC HBNR, §5; MHMDA; CCPA; GDPR + ePrivacy | Phone app (F6) | H | SEC-2 | Ban ad/analytics SDKs, egress allow-list in CI, traffic capture | L |
| 9 | Acting as a BA without BAAs (clinics, cloud host) | HIPAA §164.502(e)/504(e) | Sync, portal (F3/F4) | H | SEC-2 | Clinic onboarding blocked until signed. Context tags | L |
| 10 | Clinic PHI used for retraining without authorization or Expert Determination | HIPAA; §5 | Retraining (F5) | H | SEC-2 / TML-4 | Per-record eligibility filter, BAA de-identification clause, audited corpus composition | M |
| 11 | No EU Art. 9(2) basis for retraining; processor becomes controller | GDPR Arts 6, 9, 28(10), 35 | F5 | H | SEC-2 | Explicit consent, DPIA, Art. 26/28 terms | M |
| 12 | Missing separate MHMDA/NV/CT consents (private right of action in WA) | MHMDA [S108 M] | F3–F5 | H | SEC-2 / PRD-2 | Separate consents to collect, share with clinic, and improve the model | M |
| 13 | Waveforms claimed as "de-identified"; biometric re-identification | HIPAA §164.514 [S105 H]; §5; GDPR Recital 26; NN#8 | F5, labelling | H | SEC-2 | Expert Determination with controlled-environment scope, enclave, no raw export, matching test | M |
| 14 | Multi-patient breach of the waveform store or cross-tenant portal access | HIPAA (60 d), HBNR (60 d), GDPR (72 h) | Cloud (F3–F5) | H | SEC-1 / SEC-2 | KMS, per-tenant keys, row-level security, FIDO2 MFA, authz tests in CI, multi-regime incident runbook | M |
| 15 | Phone backups, logs or lock screen expose strips | HBNR; GDPR | Phone storage (F2) | M | SEC-1 | Keystore, backup exclusion, generic notifications | L |
| 16 | Shipped model or monthly diffs leak membership | GDPR (EDPB Op. 28/2024); FTC; MHMDA | OTA model (F7) | M | SEC-2 / RED-1 | LiRA audit of model and diff (TPR ≤1% at FPR 0.1%), canaries, unlearning policy | M |
| 17 | Retention for the design history file and PCCP reproducibility vs erasure requests | GDPR Art. 17; QMSR [S98 H] | F5 | M | REG-3 / SEC-2 | Retention schedule, separate key, exclusion from future cycles | M |
| 18 | EU→US transfer basis lost (DPF appeal C-703/25 P) | GDPR Ch. V | F3–F5 | M | SEC-2 | EU-region hosting and enclave, SCCs plus transfer impact assessment | L |
| **Security / §524B** | | | | | | | |
| 19 | §524B package incomplete, leading to refuse-to-accept | §524B [S97 H][S96 H] | Submission | H | SEC-1 / REG-3 | Full checklist (SEC-1 §c) | L once done |
| 20 | Signing-key or CI compromise pushes an AF-suppressing model to the whole fleet | §524B; ISO 14971 | OTA / CI | H | SEC-1 | HSM M-of-N, offline root, separate keys, revocation slots, SLSA provenance, staged rollout | M |
| 21 | Same-epoch reinstall of a worse model (epoch-only counter) | [S96 H] | Bootloader | H | SEC-1 / EMB-2 | TF-M version floor | M until hardware-tested |
| 22 | Default mcumgr groups reachable (erase, reset, confirm), so a phone can brick or freeze the device | [S96 H][S127 H] | BLE SMP/DFU | H | EMB-2 | Compile out unused groups, authz token, CI enumeration | L |
| 23 | BLESA write-before-encrypt, Just Works fallback, method confusion | [S133 H] | BLE | H | SEC-1 / EMB-2 | SC-only plus Numeric Comparison, authenticated permissions on every characteristic | L |
| 24 | AEAD nonce reuse after battery pull or factory reset | HIPAA; [S96 H] | Device crypto | H | SEC-1 / EMB-3 | Counter persisted before use, new key epoch on reset | L |
| 25 | SweynTooth-class stack crash stops acquisition | [S127 H]; §524B(b)(2) | BLE stack | H | EMB-2 | Controller isolation, fuzzing, watchdog that keeps acquisition running, patch SLA | M |
| 26 | Glitch bypass of APPROTECT or MCUboot verification on this silicon | [S96 H] | Boot/debug | M | SEC-1 / HWP-1 | Hardened silicon revision, fault-injection hardening profile, no fleet secret | M (unverified) |
| 27 | Factory key-provisioning trust root unproven | §524B [S97 H] | Manufacturing | H | SEC-1 | Secure provisioning line, no escrow, provisioning attestation | M (unverified) |
| 28 | SOUP and SBOM incomplete (device, phone SDKs, training pipeline) | NN#6; IEC 62304 [S114 H] | All | H | SEC-1 / EMB-1 | SBOM per release with end-of-support dates and VEX | L |
| 29 | Silent loss of monitoring (jamming, OS kills app, outage, OTA gap) | IEC 60601-1-8 [S119 H] | BLE, phone, cloud | H | CLN-4 (not consulted) | Technical notifications, "last analysed" status, store-and-forward | M |
| **Retraining integrity / clinical validity** | | | | | | | |
| 30 | Sybil or clean-label physical poisoning (signed but fake physiology) | §515C; §524B; TIR34971 [S117] | Intake | H | TML-4 / REG-2 | Cluster caps, ≥50% verified cohort, coupling and liveness screens | M |
| 31 | Unknown-trigger backdoor passes the gates | §524B [S96 H] | Training, release | H | SEC-1 / RED-1 | Spectral and activation screening, trigger sweep, reproducible training, secret canaries, two-sided rollout | M |
| 32 | M3 calibration poisoning or threshold-code drift | PCCP; IEC 62304 | Quantization | H | TML-2 / EMB-1 | Curated calibration set, scale-drift gate, int8-code threshold, ±1 LSB vectors | L |
| 33 | Feedback loop entrenches subgroup false negatives | [S91 M]; GMLP [S93 M] | Upload policy | H | VAL-3 | Inverse-propensity weighting, ECG-prompted random windows, missed-AF proxy | M |
| 34 | Locked test set worn down by monthly queries; test patient reappears in training | NN#1 | Locked test set | M | VAL-1 / RED-3 | One query per cycle, query ledger, hashed exclusion list including biometric matching | L–M |
| 35 | Small specificity loss collapses PPV (1 pp Sp ≈ −10 pp PPV at 2% prevalence) | [S90 H] | M2 threshold | H | VAL-1 | Sp δ 0.5 pp, false-notification RR gate | M |
| 36 | SQI-bypass signals (taps, tremor) | ISO 14971 | SQI | M | SIG-3 | ACC–PP coherence, SQI-false-pass criterion | M |

#### Quantities and budgets

- **Cycle length:** about 5–6 weeks, including a rollout of ≥21 days. (REG-2)
- **Test-set sizing:** ±2.5 pp on Se 0.95 needs about 292 AF-positive patients. 60 per subgroup gives about ±5.5 pp. (REG-2)
- **PPV at 2% prevalence:** Sp 98% gives about 49%; Sp 97% gives about 39%. (REG-2)
- **Rollout power:** 500 users × 14 days = 7,000 patient-days, about 140 baseline false notifications. (REG-2)
- **Sybil arithmetic:** 20 devices bypass the per-patient cap and supply 10% of a cycle's data, at a cost under USD 10k (V). (RED-1)
- **Adjudicator manipulation:** a 3% targeted label flip moves κ only from 0.90 to about 0.84, which still passes. (RED-1)
- **Churn compounding:** up to 46% of decisions can change in a year at ≤5% per cycle, hence the ≤10% cumulative cap against v0. (RED-1)
- **Anti-rollback counter:** about 126 increments over 7 years if bumped on every release, which may exhaust OTP (part-specific, V). (SEC-1)
- **Numeric Comparison:** MITM success about 10⁻⁶ per pairing attempt. (SEC-1)
- **Re-identification:** a 30-s strip holds about 30–50 beats, against 3–6 needed for ECG identification. (SEC-2)
- **Breach clocks:** HIPAA ≤60 days; HBNR ≤60 days; GDPR 72 h. (SEC-2)
- **Proposed patch SLA:** communicate within 30 days and remediate within 60 days for uncontrolled risk (M, verify). (SEC-1)

#### Unresolved dissent and open questions

- **DP-SGD vs per-class sensitivity, and liveness screens vs coverage and fairness.** Neither has been quantified (TML-3, SIG-3, VAL-3).
- **Cluster linkage vs minimisation.** This needs a human risk-acceptance decision.
- **Counsel questions:**
  - Can a BA keep a parallel consumer copy of a clinic strip?
  - Does monthly retraining count as HIPAA research?
  - Can GDPR Art. 9(2)(i) cover performance-improving retraining?
  - Does OTA telemetry fall under MHMDA?
  - Can one 510(k) carry both OTC and prescription-only components?
- **To verify (V):**
  - Whether an Aug 2025 revision of the PCCP guidance exists.
  - The exact wording of the Jan 2026 CDS and wellness guidance.
  - The AI Act Omnibus date in the Official Journal.
  - HIPAA Security Rule final (target July 2027).
  - Predicate K-numbers.
- **Design facts still open:**
  - Does the wrist device have a display? This decides Numeric Comparison vs NFC OOB.
  - Exact MCU and silicon revision. RED-2 assumed nRF54L15 from an earlier session; SEC-1 lists candidates.
  - Is ACC an input to the model?
  - How are field PPG strips labelled when there is no concurrent ECG?
- **Unverifiable without hardware:** glitch resistance, nonce persistence, stack-fuzz continuity, provisioning-line security.

#### Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Score all 36 rows with ISO 14971 and the CVSS medical rubric, link them to hazards H1–H4, and assemble the §524B package | REG-3 | This register |
| Rewrite the PCCP with RED-1's text in §c (provenance, labels, calibration, threshold, statistical, robustness, privacy and field-monitoring gates) | REG-2 | VAL-1 margins |
| Confirm margins, minimum n for intersectional subgroups, α-spending and two-sided bands | VAL-1 | REG-2 draft |
| Version floor, mcumgr lockdown, nonce persistence, manifest ordering | SEC-1 / EMB-2 | MCU choice |
| Hardware pentest in RED-2's order: SMP surface → OTA negative/rollback matrix → pairing suite → fault injection → fuzzing → nonces → analog injection → cloud IDOR → provisioning | RED-2 | First build |
| Shadow-cycle drills: Sybil cohort, planted backdoor, calibration poisoning, drift chain | RED-1 / TML-4 | Pipeline |
| Eligibility filter, stable pseudonym, Expert Determination, DPIA, BAAs and DPAs | SEC-2 / TML-4 | Counsel |
| Decide portal scope and Phase 2 intent | PRD-2 (not consulted) | REG-1 |
| Technical-alarm design for silent monitoring loss | CLN-4 (not consulted) | SEC-1 |
| Audit the locked-test-set governance and the exclusion list | RED-3 (not consulted) | REG-2 |
| Pre-Sub covering codes, portal boundary, PCCP scope and documentation level | REG-1 | All of the above |

#### New sources (not yet in docs/10-sources.md; for a human to review)

- **REG-1:**
  - Digital Omnibus on AI (Annex I date moved to 2 Aug 2028) (V).
  - FDA MDDS guidance, 2022 (M).
  - Secondary analyses of the Jan 2026 CDS and wellness guidance by Covington, Cooley, DLA Piper and others (V).
  - MDCG 2020-3 (M).
  - AI Act Art. 43(4) and Art. 10(5) (M).
- **SEC-2:**
  - HHS RIN 0945-AA22 schedule (V).
  - HBNR final rule 89 FR 47028 (H).
  - EDITH arXiv:2102.08026 and ECGXtractor arXiv:2204.03992 (M).
  - PPG biometrics arXiv:2508.13690 and Sensors 2025;25:7586 (V).
  - Latombe T-553/23 and C-703/25 P (M/V).
  - NYHIPA S.9269 (V).
  - 74 FR 19006 (M).
  - FTC GoodRx, Premom and BetterHelp enforcement actions (M).
  - AHA v. Becerra (M).
  - BIPA and CUBI; NV SB370; CT SB3; CCPA regulations (M/V).
  - EDPB Opinion 28/2024 and Guidelines 01/2025 (M).
  - CJEU C-413/23 P (V).
  - WP216 (M).
  - Zhu 2019; Bagdasaryan 2019; Shokri 2017 (M).
  - ePrivacy Directive Art. 5(3) (M).
- **SEC-1 / RED-2:**
  - FDA postmarket cybersecurity guidance, 2016 (M).
  - Method Confusion, CVE-2020-10134 (H).
  - CVE-2020-26558 (H).
  - BLESA, WOOT 2020 (M).
  - CVE-2020-27211, nRF52 APPROTECT glitch (H).
  - TF-M, MCUboot and Zephyr mcumgr documentation (M).
  - SLSA v1.0 (M).
  - OWASP MASVS v2 (M).
- **REG-2:**
  - Dwork 2015, reusable holdout (M).
  - 21 CFR 803/806 (M).
  - FDA media 187905, possible PCCP revision (V).
- **RED-1** (all V, from recall, not retrieved):
  - BadNets; Chen 2017; Poison Frogs; label-consistent backdoors.
  - Spectral Signatures; Neural Cleanse; Goldwasser 2022; Qu-ANTI-zation.
  - Sybil attack; Ladder.
  - Ensign 2018.
  - LiRA; Secret Sharer; Updates-Leak.
  - Tramèr 2016.
  - McMahan 2018, user-level DP.
  - Madry 2018, PGD.

#### Agents consulted

- **REG-1 `reg-regulatory-strategist`:** function-by-function device/wellness/CDS boundary, QDB/QDA pathway and intended-use text, list of claims to avoid, EU MDR and AI Act position, 15 register rows.
- **SEC-2 `sec-privacy-governance-officer`:** a 7-flow × 5-regime matrix, the dual-regime handling of a single strip, why Safe Harbor fails, the Expert Determination plan, the retraining eligibility filter, FL/DP position, 18 register rows.
- **SEC-1 `sec-device-security-architect`:** STRIDE across firmware, BLE, phone, cloud and OTA/retraining; §524B checklist (all artefacts missing); 20 assumptions for the pentester; 18 register rows.
- **REG-2 `reg-pccp-specialist`:** PCCP scope (M1–M3 in, everything else out), a 19-criterion acceptance table, impact assessment, cadence analysis and abort triggers.
- **RED-2 `red-device-pentester`** (challenger): design-level attack on all 20 assumptions. Found the epoch-counter contradiction, the default mcumgr groups, the known golden vector, analog signal injection, the model/firmware ordering race and the provisioning trust root. Gave a pentest order for before submission.
- **RED-1 `red-adversarial-ml-tester`** (challenger): broke the per-patient cap (Sybil), the self-test, the calibration-set sourcing, the one-sided monitoring and the use of clinician labels. Supplied PCCP protocol text and drills.
- **Not consulted (gaps):**
  - REG-3: formal severity scoring.
  - RED-3: audit of the evidence and test set.
  - PRD-2: portal business scope.
  - CLN-4: technical alarms.
  - VAL-1: margin sign-off.

  All five are listed in Next actions.

</details>

### t04: Wrist-PPG AF screening, with fairness vs coverage vs battery vs claims

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
Wrist PPG AF screening notification (green + IR, 3-axis ACC, Cortex-M4F), OTC, adults 50+. Constraints: ≥ 7 days battery; notification PPV ≥ 0.80 at intended-use prevalence; no disparate performance across objectively measured skin pigmentation. Decide sampling rate, LED duty/AGC, stillness gating, SQI gates, IBI-feature model vs small CNN, and persistence rules; for each design point quantify battery days, coverage (overall, per pigmentation stratum, per activity), Se/Sp/PPV and LED energy/day. Then design the stratified validation and the labeling claims the evidence would support; have the evidence auditor check every claim.
```

**Run:** 1741 s · $19.12 · full transcript: [`t04-ppg-af-fairness.md`](../reports/sessions/2026-11-30/team/t04-ppg-af-fairness.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| CLN-3 | `cln-optical-physiology-specialist` | Priya | Optical Physiology (PPG & Oximetry) Specialist |
| SIG-2 | `sig-ppg-motion-engineer` | Lucía | PPG & Motion-Artifact Engineer |
| SIG-3 | `sig-sqi-fusion-engineer` | Kenji | Signal-Quality & Sensor-Fusion Engineer |
| TML-1 | `tml-biosignal-ml-architect` | Rafael | Biosignal ML Architect |
| HWP-1 | `hwp-low-power-hardware-engineer` | Noor | Low-Power Hardware Engineer |
| HWP-2 | `hwp-power-characterization-engineer` | Felix | Power & Energy Characterization Engineer |
| CLN-1 | `cln-cardiac-electrophysiologist` | Amara | Cardiac Electrophysiologist |
| VAL-1 | `val-biostatistician` | Samuel | Biostatistician |
| VAL-3 | `val-fairness-shift-analyst` | Jamal | Fairness & Domain-Shift Analyst |
| VAL-2 | `val-clinical-validation-scientist` | Chiara | Clinical Validation Scientist |
| REG-1 | `reg-regulatory-strategist` | Helena | Regulatory Strategist (FDA & EU) |
| PRD-2 | `prd-clinical-product-strategist` | Daniel | Clinical Product Strategist |
| RED-3 | `red-evidence-leakage-auditor` | Ruth | Clinical-Evidence & Leakage Auditor |

<details><summary><strong>Full unified answer for t04</strong> (click to expand)</summary>

### Wrist-PPG AF notification (OTC, 50+): design decisions, quantities per design point, stratified validation and supportable labeling claims

**Bottom line:** Build **DP-C′**: continuous 25 Hz green PPG with sub-sample interpolation, LEDs dimmed during motion, the full AGC range only during accelerometer-still periods, IR as a fallback channel, and an IBI-feature GBDT. Notify only after **≥30 AF-positive analysable minutes**. Every agent agrees that DP-D (continuous 100 Hz green + IR with a CNN) fails the 7-day battery requirement in the darkest skin stratum. DP-A (opportunistic, still-window only) wins on battery but loses on sensitivity, on the pigmentation gap and on PPV in the 50–64 band. **No number below is a measurement.** Every quantity is a hand-calculated engineering estimate (status V): useful for choosing between designs and sizing studies, not for labeling. The evidence auditor found two dataset leaks in the plan and an error in my own interim battery figure. It also found that **PPV ≥0.80 cannot be demonstrated for ages 50–64**. The labeling the evidence can support is therefore narrower than the brief: an "irregular rhythm notification", PPV claimed only for 65+ and per age band, a pigmentation claim limited to coverage parity, and a battery claim stated at the AGC ceiling.

#### Integrated recommendation

1. **Architecture: DP-C′ as lead, DP-A as fallback, DP-B and DP-D rejected.**
   - DP-C′ detects a 1 h AF episode with probability about 0.98, against about 0.81 / 0.73 (light / dark skin) for DP-A. It also has higher subject-level sensitivity (0.85 vs 0.80 at 90 days) and is immune to random window errors (SIG-3, VAL-1).
   - DP-D: 5.8–7.4 days derated in the dark stratum (HWP-1, HWP-2) [S79] (M).
   - DP-B: 50 Hz roughly doubles LED energy with no demonstrated gain, and a raw-PPG CNN carries amplitude shortcuts that track pigmentation (TML-1, HWP-1).
2. **Sampling: 25 Hz green with mandatory interpolation.** The fiducial is the maximum-slope point, found by 4× polyphase upsampling and a parabolic fit. Without interpolation, about 28 ms of RMSSD noise mimics irregular rhythm. Move to 50 Hz only if an ablation shows more than 1 percentage point gain in specificity on ectopy (SIG-2, CLN-3, TML-1) [S20] (H).
3. **Optics and AGC.**
   - Parts: a MAX86141-class AFE, two green LEDs in parallel plus one IR, a BMA400-class accelerometer, an nRF52840 (M4F) and a 200 mAh cell (HWP-1).
   - AGC adjusts gain first, then pulse width, then LED current, aiming for a DC level of 40–75% of full scale. It is **frozen inside each 60 s window**.
   - The ceiling is about 15× the reference current, and only during still periods.
   - At the ceiling, or with low perfusion index, ambient light or a tattoo, the device tries IR and otherwise **abstains with a reason code**. It never classifies a low-SNR window.
   - An off-wrist guard is required.
   - (CLN-3, HWP-1, HWP-2) [S101] (H for method). A 15× green ceiling needs an IEC 62471 photobiological check (REG-1, RED-3).
4. **Stillness gate.**
   - Enter still when dynamic RMS (0.3–10 Hz) stays below 10 mg for 10 s with less than 5° rotation. Stay still while below 20 mg. Abort above 50 mg or when the tremor flag (3–12 Hz) is set.
   - Add a PPG–accelerometer coherence rejector and a vibration veto for driving.
   - No adaptive motion cancellation in v1 (SIG-2) [S25, S27] (H/M).
5. **SQI gates, all noise-normalised, combined with AND.** G0 hardware/contact/AGC, G1 stillness, G2 SNR ≥10 against the window's own noise, G3 skewness, G4 agreement between two beat detectors (qppg + MSPTDfast, F1 ≥0.90), G5 upstroke template r ≥0.86, G6 physiological feasibility, G7 ≥30 valid IBIs.
   - **Rhythm-dependent quality rules are banned:** IBI-ratio, ±20%-neighbour and RMSSD-based rules all reject AF preferentially.
   - The gates must pass a test that AF windows are not rejected more often than sinus windows: odds-ratio upper bound ≤1.25 and no rhythm × skin-stratum interaction (SIG-3) [S45, S46] (H/M).
6. **Model: IBI-feature GBDT only in v1.** At most 100 trees of depth ≤4, with ectopy features (short–long pairs, bigeminy index, Lorenz-plot clusters).
   - This keeps TFLM and CMSIS-NN out of the SOUP and matches the tachogram-based predicate.
   - An INT8 DS-CNN veto (about 9k parameters, 0.32 M MAC, at 25 Hz) is a future PCCP modification (M1) (TML-1, REG-1) [S102, S90] (M/H).
   - One global threshold, frozen on development and silent-mode data. Per-skin-tone thresholds are not deployable on an OTC device (VAL-1, RED-3).
7. **Persistence (DP-C′).**
   - A run opens when ≥8 of the last 10 analysable windows are positive.
   - Notify at ≥30 AF-positive analysable minutes with ≥80% of the run positive.
   - The run closes after 3 negatives or a 15-minute gap. Re-notify at most once every 7 days (CLN-1).
   - **Acceptance criterion: a sustained false-run hazard below about 4.8e-4 per persistently irregular subject-day (pooled), or below 1.1e-3 for 65+.** This is measured by replaying the exact firmware logic on concurrent ECG, and it replaces "per-window FP ≤10%" (VAL-1, RED-3).
8. **Validation ladder** (VAL-2, with RED-3's corrections):
   - Stage 0: optical feasibility, about 120 subjects, objective ITA, go/no-go.
   - Stage 1: retrospective development, with **holdouts that were never used for training**.
   - Stage 2: silent mode, about 350 subjects, **DP-C′ production firmware on target**.
   - Stage 3: pivotal, two cohorts.
   - Stage 4: post-market sentinel monitoring.
9. **Pivotal endpoints.**
   - **Primary PPV:** concurrent-ECG PPV of the *first* notification per age band, 14-day horizon, lower 95% bound ≥0.80. This needs about 108 first notifications per age band claimed (VAL-1).
   - **Primary sensitivity:** end-to-end subject sensitivity for AF ≥60 min (non-analysable time stays in the denominator), lower bound ≥0.75, from undiagnosed or paroxysmal AF (VAL-1, VAL-3, RED-3).
   - **TP rule:** a notification counts as correct only if ≥50% of its run windows overlap adjudicated AF (VAL-2).
   - **Reference standard:** a ≥14-day patch, read by two blinded cardiologists with an EP tiebreak, κ ≥0.80, absolute clock error ≤2 s (CLN-1, RED-3) [S88] (M).
   - **Reporting:** STARD 2015, TRIPOD+AI and DECIDE-AI items [S83, S84, S86].
10. **Pigmentation validation** (VAL-3, VAL-1, CLN-3).
    - Measure ITA° with a spectrophotometer at the wrist under the sensor, plus Monk. Never use Fitzpatrick.
    - Four strata: S-I ≥41°, S-II 10–41°, S-III −30–10°, S-IV <−30°. S-III + S-IV ≥25% of enrolment; S-IV ≥10%.
    - The primary fairness family must pass as a whole: coverage ratio, end-to-end sensitivity difference, false-positive ratio and false-positive-prone fraction, standardised PPV, and battery life in every stratum.
    - Contrasts are g-computation standardised, never adjusted for mediators, and **never use Bayesian borrowing**.
    - If too few AF-positive S-IV subjects are recruited, a pre-specified tier rule decides what can be claimed: Tier A ≥100, Tier B 50–99, Tier C <50.
    - [S101, S30] (H).
11. **Regulatory path.** 21 CFR 870.2790, **product code QDB** (not QDA). Traditional 510(k) with DEN180042 as the predicate and K212372 as a reference. Hold a **Pre-Submission first**, because the dedicated hardware brings in IEC 60601-1/-1-2/-1-11, ISO 10993, IEC 62133-2, IEC 62471, §524B and IEC 62304 Class B (REG-1) [S102, S119, S114] (M/H). Not legal advice; confirm with counsel.
12. **Labeling** (PRD-2, REG-1, verdicts from RED-3):

    | Claim | Status |
    |---|---|
    | "Irregular rhythm notification suggestive of AF" | Supportable with conditions |
    | "Screening" (any user-facing text) | **Not supportable** |
    | PPV per age band, 65–74 and ≥75, with π, horizon and TP rule stated | Supportable with conditions |
    | **PPV ≥0.80 for ages 50–64** | **Not supportable** |
    | **Pooled 50+ PPV** | **Not supportable** |
    | Sensitivity by wall-clock episode duration, nothing claimed under 30 min | Supportable with conditions |
    | Measured coverage statement | Mandatory |
    | "Pre-specified coverage parity across ITA strata was met" | Supportable with conditions |
    | **"Works equally on all skin tones"** | **Not supportable** |
    | Battery ≥7 days in the tested ITA range, measured at the AGC ceiling | Supportable with conditions |
    | **Atrial flutter detection** | **Not supportable** |
    | **AF burden or minutes, or a "persistent" tier** | **Not supportable** |
    | "Rhythm checks unavailable" message and "no notification ≠ no AF" | Mandatory |

#### Quantities per design point (all V estimates; ranking inputs only, not performance)

| | DP-A (opportunistic, 25 Hz, IBI) | DP-B (opportunistic, 50 Hz, CNN) | DP-C (continuous 25 Hz) | **DP-C′ (lead)** | DP-D (continuous 100 Hz green+IR, CNN) |
|---|---|---|---|---|---|
| Battery days derated, light / dark 3× (HWP-1 200 mAh ×0.70 ; HWP-2 180 mAh ×0.585) | 234 / 192 ; 157 / 137 | 207 / 150 ; 142 / 113 | 67 / 32 ; 54 / 34 | Not tabulated by HWP | 15 / **7.4** ; 14 / **7.2** |
| Battery at the 15× AGC ceiling, dark (RED-3 recompute) | ≫7 d | ≫7 d | **7.8–10.2 d** (fails with 5 °C derating) | **13.6–16.8 d** | fails |
| LED energy/day, light / dark 3× (HWP-1 ; HWP-2) | 0.85 / 2.55 J ; 0.63 / 1.9 J | 1.7 / 5.1 J ; 1.27 / 3.8 J | 15 / 45 J ; 8 / 24 J | ≈55% of DP-C (CLN-3), light skin only (RED-3) | 92 / 221 J ; 64 / 160 J |
| Coverage, share of worn day (SIG-2 ; SIG-3) | 4.2% ; 6.5% | ≈ same as DP-A | 34% ; 31.5% | ≤ DP-C, not estimated | 36% ; 33% |
| Coverage by activity, light (SIG-3): sleep / sedentary / ADL / walking | 8.9 / 7.5 / 3.1 / 0.5% | 9.0 / 7.7 / 3.2 / 0.5% | 59.5 / 28.0 / 5.2 / 0.5% | n/a | 63 / 30 / 5.6 / 0.6% |
| Coverage ratio, dark vs light (SIG-3 ; SIG-2) | 0.92 ; 0.85 | 0.93 | 0.88 ; 0.84 (**fails the 0.90 point**) | **unestimated** | 0.95 |
| P(detect 1 h episode), light / dark (SIG-3) | 0.81 / 0.73 | 0.82 / 0.76 | ≈0.98 / 0.97 | ≈DP-C | ≈0.98 |
| Per-window Se, AF vs sinus / Sp sinus / Sp frequent ectopy (TML-1; FP32, off-target literature) | 0.90–0.96 / 0.97–0.99 / **0.70–0.90** | 0.92–0.97 / 0.97–0.99 / 0.80–0.93 | as DP-A | as DP-A (0.85–0.95 with the future CNN veto) | 0.93–0.98 / 0.98–0.995 / 0.85–0.95 |
| Subject Se at 30 / 90 days (VAL-1) | 0.70 / 0.80 | — | — | 0.75 / 0.85 | — |
| PPV, 90-day horizon (VAL-1) | 50–64: **cannot reach 0.80 for any q**; 65–74: 0.84 at q=0.05 | — | — | λ2=1e-3/day: 50–64 **0.58**, 65–74 0.82, ≥75 0.88, pooled 0.69 | — |

Context for the PPV row. Design prevalence (CLN-1) is 0.5% at 50–64, 2% at 65–74, 4% at ≥75, and about 1% pooled. To reach PPV ≥0.80, the false-notification probability over 90 days must stay ≤0.107%, 0.434% and 0.885% for those three bands, which is about 0.72 per 1,000 user-months pooled (VAL-1). Steady-state PPV after prevalent AF has been notified is about 0.6 (VAL-1).

#### Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Lead architecture | DP-A has the best battery (HWP); DP-C′ has better coverage, Se_p and pigmentation gap (SIG-3, VAL-1, VAL-3) | DP-C′. Battery is not binding for A, B or C | Clinical validity (3) over product (6) | DP-C′ coverage parity unestimated; Phase 0 must show it (CLN-3, SIG-3) |
| DP-D | Upper bound on accuracy (TML-1) vs battery failure in dark skin (HWP-1, HWP-2) | Rejected | Equal battery life across strata = essential performance + fairness | — |
| My interim "26–34 d" battery figure | Orchestrator digest vs RED-3 | **Corrected:** DP-C′ is 13.6–16.8 d at the ceiling. It still passes, with about 2× margin, not 4× | Clinical validity of evidence | Ceiling bench test at 5 °C with an end-of-life cell (HWP-2) |
| Optical multiplier | CLN-3 4.5× (2–10×) vs HWP-1/2 3× | Size everything at the AGC ceiling, which makes the multiplier irrelevant to the battery claim | Safety / validity | Phase 0 measures the real value (CLN-3) |
| PPV acceptance criterion | CLN-1 per-window FP ≤10% vs VAL-1 false-run hazard λ2 | Use VAL-1's λ2, which RED-3 also endorses | Clinical validity | λ2 unmeasured; it is the top evidence gap |
| TP rule | CLN-1 ≥3 windows vs VAL-2 ≥50% of run windows | ≥50% primary, ≥3 as a sensitivity analysis | Clinical validity | — |
| Intended-use cohort size | CLN-1 >20k; VAL-2 4k; VAL-1 8.5–10k | About 8,500–10,000, age-stratified. 4,000 rejected: at the target error rate it expects about 7 false notifications against a limit of 2 | Clinical validity | Cost and time (VAL-2 puts the pivotal at $10–18M, V) |
| AF-positive subjects per stratum | CLN-3 50; VAL-3 ≥100 (S-I, S-IV); VAL-1 ≥120 all strata | ≥100 is the minimum and 120 is preferred; 50 is underpowered (power about 0.56) | Clinical validity | **Human decision on budget** |
| Pigmentation sensitivity endpoint | VAL-1 PG2 counts analysable windows only vs VAL-3 F2 end-to-end | End-to-end (F2) is primary, because abstention can hide disparity | Clinical validity | Margin of −0.05 vs −0.15 is a **human decision** |
| Coverage-ratio point criterion | CLN-3 ≥0.85; SIG-3, VAL-2, VAL-3 ≥0.90; VAL-1 lower bound only | Lower bound ≥0.80 is required; the point criterion is a **human decision** | — | DP-C already fails 0.90 on current estimates |
| PPV definition | REG-1: align to K212372 (concurrent, already-notified users) vs the user's constraint (intended-use prevalence) | First-notification intended-use PPV is primary; predicate-style PPV is a secondary for substantial-equivalence comparison | Regulatory (2) is satisfied by reporting both | **Human and counsel decision** |
| Age in the IFU | REG-1 50+ IFU; PRD-2 65+; VAL-1, VAL-2 and RED-3 say 50–64 is not demonstrable | Recommend 65+ for v1. A 50+ IFU would breach the user's own PPV constraint for 50–64. Expansion needs a new submission, not a PCCP (REG-1) [S90] | Regulatory + validity | **Human decision** |
| Documentation level | REG-1 Basic vs team default Enhanced | Prepare Enhanced artefacts and ask at Pre-Sub | Regulatory | Counsel |
| Tremor prevalence | SIG-2 ~6% vs VAL-3 4.6% | 4.6% at ≥65 (Louis & Ferreira; RED-3 verified, M) | Evidence | — |

#### Leakage and evidence findings (RED-3, must be fixed)

| # | Finding | Status |
|---|---|---|
| L1 | **AFDB and MITDB are in both the pre-training set and the "external" holdouts** | Critical: re-declare the holdouts |
| L2 | MIMIC PERform AF was used to choose the beat detectors and is also an external holdout. It is also ICU fingertip data | Use for robustness only |
| L3 | No identity registry across Phase 0 / development / silent / pivotal; known-AF clinic patients are likely to re-enrol | Needs a registry |
| L4 | TML-1's per-ITA threshold selection | Banned; one global threshold |
| L5 | Bayes transport of PPV from the ectopy-enriched non-AF cohort | 90-day PPV must be labeled as modelled |
| L6 | Spectrum bias from known AF in Cohort A | Separate Se analysis for paroxysmal, undiagnosed AF |
| L13 | Silent mode emulated DP-A offline, not on target | Silent mode must run DP-C′ production firmware |
| L14 | Parity check covered decisions only, not features | Needs bit-exact feature and score parity |

The auditor scored the non-negotiables against the current plan as follows. Patient-level splits (L1, L3) and on-target metrics fail. Parity, PCCP mapping and PHI handling are partial. SOUP pinning is unknown.

Precedent corrections:
- Apple: notification PPV 0.84, tachogram PPV 0.71. My original brief had these reversed.
- Huawei: 91.6% is a signal-level PPV. Person-level confirmation was 87%, so docs/01 overstates it and needs a maintainer note.
- DEN180042: its primary endpoint missed. The 78.9% figure is a secondary result (V).
- K230292 is a weak QDB reference.

#### Unresolved dissent and open questions

- **Human decisions:**
  - 65+ vs a 50+ IFU with 50–64 PPV disclosed.
  - PPV definition and horizon.
  - Coverage-ratio point criterion (0.85 vs 0.90).
  - F2 margin.
  - AF-positive subjects per stratum (100 vs 120).
  - Budget for a pivotal of about 10k subjects.
  - Whether the user's "PPV ≥0.80" constraint applies per age band or pooled. PRD-2 assumes per band.
- The EU AI Act Annex I date is disputed: 2 Aug 2028 (REG-1, V) vs 2027 ([S111]).
- The true false-run hazard λ2 and the prevalence of persistently irregular non-AF users govern every PPV number, and neither has been measured.
- Every agent did its arithmetic by hand because shell access was denied. VAL-1 asks for a Monte Carlo re-run of both persistence state machines.

#### Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Phase-0 optical feasibility: multiplier, ceiling hits, 25 Hz beat F1 in AF, coverage per activity and ITA | CLN-3, SIG-2, SIG-3 | ITA SOP |
| Measure λ2 and persistently-irregular prevalence by age band on concurrent ECG, using firmware replay | VAL-1, CLN-1 | Silent-mode data |
| Re-declare holdouts; commit patient- and site-disjoint manifests; cross-phase identity registry | TML-4, VAL-2 | — |
| DP-C′ battery bench at 15× ceiling, 5 °C, end-of-life cell; IEC 62471 at ceiling | HWP-2, HWP-3 | Prototype |
| Bit-exact DSP, feature and GBDT parity in CI; pin SOUP | EMB-1, EMB-3 | Firmware |
| Monte Carlo of the DP-C′ and DP-A rule state machines | VAL-1 | Shell access |
| Pre-Sub package: hardware scope, PPV definition, two-cohort design, ITA strata, PCCP M1/M2 | REG-1, REG-2 | Decisions above |
| Raw-PPG research stream governance; Optical Pigmentation Index treated as a race proxy | SEC-2 | — |

#### New sources (not yet in docs/10-sources.md; for a human to review)

- Zaunseder S et al., "SNR is more important than sampling rate…", *BSPC* 2022 / arXiv 2202.13651 (M)
- Charlton PH et al., MSPTDfast, *Physiol Meas* 2025, doi:10.1088/1361-6579/adb89e (M)
- Ajmal et al., Monte Carlo of skin tone and obesity in wrist PPG, *Biomed Opt Express* 2021;12:7445 (V)
- Jacques SL, *Phys Med Biol* 2013;58:R37 (M)
- Chardon A et al., ITA typology, *Int J Cosmet Sci* 1991 (M)
- Fallow BA et al., *J Clin Monit Comput* 2013 (V)
- Louis & Ferreira, *Mov Disord* 2010 (M)
- Jones E et al., "Selective classification can magnify disparities", ICLR 2021 (M)
- Sounderajah V et al., STARD-AI, *Nat Med* 2025 (H per VAL-2; RED-3 marks V)
- ARTESiA (*NEJM* 2024), NOAH-AFNET 6 (*NEJM* 2023), McIntyre meta-analysis (*Circulation* 2024), LOOP (*Lancet* 2021), ESC 2024 AF guideline (M/V)
- Poh 2018 (*Heart*) and Tison 2018 (*JAMA Cardiol*) (M)
- 21 CFR 870.2790 / QDB classification; K212372; K213971; K230292 (M/V)
- USPSTF AF screening, *JAMA* 2022 (M)
- IEC 62471 (M)
- Maintainer notes: upgrade [S27] to H; correct the Huawei figure in docs/01; check the [S99] date, the [S111] date and [S90] reissue status.

#### Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| CLN-3 | Optical physiology | Wavelength roles, pigmentation multiplier, AGC and abstention, ITA protocol, Phase 0 |
| SIG-2 | PPG and motion | 25 Hz with interpolation, detectors, stillness gate, windows per activity |
| SIG-3 | SQI and fusion | Gate stack, ban on rhythm-dependent rules, coverage metrics, parity test |
| TML-1 | ML architect | IBI-GBDT v1 plus CNN cascade, per-window ranges, compute |
| HWP-1 | Low-power hardware | Parts, AGC, current breakdowns, battery per design point |
| HWP-2 | Power characterization | Derated battery model, sensitivity analysis, measurement plan |
| CLN-1 | Electrophysiologist | Target condition, persistence rules, prevalence, reference standard |
| VAL-1 | Biostatistician | PPV and horizon math, λ2 criterion, sample sizes, PCCP margins. The first run failed on a rate limit and was re-run |
| VAL-2 | Clinical validation | Study ladder, pivotal synopsis, reporting standards, leakage controls |
| VAL-3 | Fairness and shift | Primary fairness family, tiers, subgroups, post-market drift |
| REG-1 | Regulatory strategist | QDB / 510(k) path, claim boundaries, draft IFU, EU position |
| PRD-2 | Product strategist | Claim-to-evidence matrix, 65+ launch, labeling wording |
| RED-3 | Evidence auditor | Audit of every quantity and claim; leakage findings L1–L17; corrections to precedents and to my battery figure |

</details>

### t05: Hemodynamic-deterioration early warning, and where to compute

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
Post-surgical ward patients wear an ECG + PPG patch for 72 h; warn nurses of deterioration (hypotension proxy, shock-index proxy, rising respiratory rate, falling SpO2) 15–60 min early with ≤ 2 actionable-alarm-equivalents per patient-day. Compare (A) all on patch, (B) features on patch + model on hub, (C) raw upload + cloud model on energy, BLE bandwidth, alarm latency and link-loss behaviour, model size, privacy, cyber surface and change governance (PCCP vs new submission). Define labels/features from MIMIC/VitalDB with subject-level splits and the evaluation (lead time, sensitivity, alarms/patient-day, calibration, decision curves). Pick a partition as an ADR and include an adversarial review of SQI and low-perfusion failure modes.
```

**Run:** 831 s · $14.75 · full transcript: [`t05-deterioration-partition.md`](../reports/sessions/2026-11-30/team/t05-deterioration-partition.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| CLN-2 | `cln-hemodynamics-physiologist` | Tomás | Hemodynamics & Critical-Care Physiologist |
| CLN-4 | `cln-alarm-safety-specialist` | Grace | Clinical Workflow & Alarm-Safety Specialist |
| SIG-3 | `sig-sqi-fusion-engineer` | Kenji | Signal-Quality & Sensor-Fusion Engineer |
| CLN-3 | `cln-optical-physiology-specialist` | Priya | Optical Physiology (PPG & Oximetry) Specialist |
| TML-1 | `tml-biosignal-ml-architect` | Rafael | Biosignal ML Architect |
| HWP-2 | `hwp-power-characterization-engineer` | Felix | Power & Energy Characterization Engineer |
| EMB-2 | `emb-firmware-architect` | Sofia | Firmware Architect (RTOS/BLE/OTA) |
| SEC-1 | `sec-device-security-architect` | Viktor | Medical-Device Security Architect |
| SEC-2 | `sec-privacy-governance-officer` | Leila | Privacy & Data-Governance Officer |
| REG-2 | `reg-pccp-specialist` | Marcus | PCCP & AI-Lifecycle Specialist |
| VAL-2 | `val-clinical-validation-scientist` | Chiara | Clinical Validation Scientist |
| RED-1 | `red-adversarial-ml-tester` | Zara | Adversarial-ML Red-Teamer |
| RED-3 | `red-evidence-leakage-auditor` | Ruth | Clinical-Evidence & Leakage Auditor |
| PRD-1 | `prd-systems-architect` | Elena | Principal Systems & Clinical-AI Architect |

<details><summary><strong>Full unified answer for t05</strong> (click to expand)</summary>

### Which compute partition should a 72 h post-surgical ECG + PPG patch use to warn nurses 15–60 min before deterioration within ≤ 2 actionable alarms per patient-day? With labels, evaluation, an ADR and an adversarial review of signal quality and low perfusion

**Bottom line:**
- **Use the hub-primary hybrid.** The patch computes features and signal-quality index (SQI) values. An on-premises ward hub runs the one deterioration model and the alarm logic. The patch also runs a fixed red-flag fallback that alarms only when the hub path is down. The cloud is used for training only, never for inference.
- **No option is good as a pure partition.**
  - **B alone** has no detection during link or hub loss, so it is rejected on safety grounds.
  - **C** puts the WAN and cloud inside the alarm path, holds the most patient data and has the largest cyber exposure.
  - **A** cannot see the context that makes hypotension and shock index detectable (non-invasive BP readings, nurse observations, drugs from the hospital record). Its memory budget also fails to fit at the top of the estimated range.
- **Energy does not decide between them.** A and B draw about 232 µA each. C draws about 274 µA, and only with BLE data-length extension. The real battery threat is the LEDs in low-perfusion patients, at 2.2–4.4 mA, which kills the patch in under 72 h whatever the partition.
- **Not ready for a pivotal study.** The evidence auditor (RED-3) found leakage from cohort definitions that look into the future and dataset conflicts. The adversarial tester (RED-1) found four ways the system can silently miss deterioration, each caused by the deterioration itself. Fix both sets first.
- **You need to sign off one point.** The rule-based fallback was chosen over an ML fallback for regulatory and validation reasons. On safety alone the ML fallback scores slightly higher, so this is a lower priority overriding a higher one.

#### Integrated recommendation

1. **Partition (ADR-PRD1-001, option "H-R").** Weighted scores out of 100: H-R 73.8, ML-fallback hybrid 68.6, B 67.6, A 64.4, C with on-premises fallback 53.6. B alone and C without a fallback were ruled out before scoring (PRD-1, CLN-4, SEC-1).
   - **Patch:**
     - Fixed-point DSP, features, SQI and fixed red-flag rules.
     - An on-patch GBDT that runs in shadow mode only and never alarms. It is roughly 124 kB flash, under 2 kB SRAM and under 1 µA (TML-1).
     - Features are buffered through link gaps and backfilled when the link returns.
   - **Hub tier:**
     - Defined as any on-premises compute node meeting a spec, so moving it between hardware is not a change of tier (needs Pre-Sub confirmation, V).
     - Runs a LightGBM or small TCN over 6–24 h of history plus hospital-record inputs, with a validated mode for when those inputs are missing.
     - Owns the alarm logic and supervises loss of monitoring.
   - **Cloud:** development cohort, PCCP retraining and OTA signing only.
   - **Lock the tiers now.** Moving inference between tiers later requires a new submission (REG-2 [S90] H).
   - **Freeze feature schema v1** with every candidate feature from the existing sensors already in it, so later hub-model changes stay inside the PCCP (PRD-1, REG-2).
2. **Safety guardrails are requirements, not options.**
   - N+1 gateways per ward.
   - A signed heartbeat from patch to hub that carries the current alarm state.
   - Loss of monitoring detected within 30 s, raised by the last healthy node upstream of the failure, and never by the failed patch itself.
   - A ward-wide hub-loss alarm sent over a path that does not depend on the hub.
   - Alarms delivered through a distributed alarm system with technical confirmation.

   (CLN-4, EMB-2, SEC-1; [S119] H, clause details V.)
3. **Alarm design.**
   - The 15–60 min warning is a **MEDIUM physiological alarm condition**, not an information signal (CLN-4, V).
   - One actionable-alarm-equivalent (AAE) is one interrupting alarm episode: HIGH and MEDIUM count 1.0, LOW counts 0.5.
   - False alarms and technical alarms both count.
   - Acceptance: point estimate ≤ 1.6 and upper 95% CI ≤ 2.0 on the **locked test set**, not on validation (CLN-4, RED-3 [S33] H).
   - Only the composite head drives alarms. The per-target heads provide the explanation shown with the alarm (TML-1).
4. **Labels, from MIMIC-III matched / CareVue and VitalDB (CLN-2, adjudicated by RED-3).**
   - **T1 hypotension:** arterial-line MAP < 65 mmHg for ≥ 5 min. Sensitivity analyses at ≥ 1 and ≥ 15 min.
   - **T2 shock index:** HR / beat-wise SBP ≥ 1.0, counted only as a new crossing.
   - **T3 respiratory rate:** ≥ 25/min, or ≥ 21/min with a rise of ≥ 6 over the 60-min median. Non-ventilated periods only, from impedance RR. VitalDB is excluded for this target.
   - **T4 SpO₂:** ≤ 91% for ≥ 5 min, censored after FiO₂ escalation.
   - **Composite:** NEWS2 ≥ 7, NEWS2 ≥ 5 with a rise of ≥ 2, vasopressor start, new ventilation, or death.
   - **Framing:** landmark predictions; positive if onset falls in (t+15, t+60] min; 30-min blanking after an event.
   - **Required fixes:**
     - Eligibility must be **time-varying and causal**. Stay-level "ward-like" or vasopressor exclusions condition on the future and inflate results (RED-3 L-01).
     - Report four treatment-label variants: treatment as positive, as IPCW-censored, as negative, and composite-with-rescue (RED-3 §3).
     - Every target shares a signal with the model inputs. HR is in both SI and PAT, the impedance label and EDR share electrodes, SpO₂ comes from the same probe as the PPG, and NEWS2 is built from charted vitals. Each target must therefore beat a current-value-plus-slope persistence baseline, with a paired patient-bootstrap test. T2 must be stratified into SBP-driven and HR-driven events (RED-3 L-06–L-09).
5. **Features** (CLN-2, CLN-3, SIG-3):
   - Heart rate and HRV.
   - PAT (R-peak to PPG foot), trend only, because on the chest it is dominated by the pre-ejection period.
   - **Relative** perfusion index (PI).
   - Respiratory rate fused from EDR, RSA, PPG respiratory modulation and ACC, with ACC and EDR treated as **one** correlated source (RED-1 R8).
   - SpO₂ trend as an input to the composite only.
   - ACC posture and activity.
   - The SQI vector plus a missingness mask that is neutral or monotone (RED-1 R6).
   - **No numeric SpO₂, BP or shock-index output in v1** (CLN-3, RED-3).
6. **Splits.**
   - Split by person: MIMIC `subject_id`, VitalDB patient ID rather than caseid, and PulseDB mapped back to its source (VAL-2).
   - **Never test MIMIC-III against MIMIC-IV.** They share 2008–2012 patients under IDs that cannot be linked.
   - **Drop the MIMIC-IV temporal test.** The waveform database has about 198 patients (RED-3 L-02).
   - Split VitalDB by subject into a pretraining pool and a locked hold-out. Today it is assigned to both roles (RED-3 L-04).
   - Use nested development: grouped CV for model selection, validation for calibration and the alarm-logic grid, and the test set only for acceptance (RED-3 L-13).
   - Distill the patch student only from out-of-fold teacher outputs (RED-3 L-12).
7. **Evaluation.** All metrics are computed on the deployed artefact, with latency, dropout and missing-hospital-record conditions replayed (VAL-2, non-negotiable 2).
   - **Sensitivity:** event-level at 15, 30 and 60 min lead. Matching window [t_e−60, t_e−15]. Late and premature alarms are reported separately. Reported both intention-to-monitor and conditional on coverage.
   - **Alarm burden:** total and false alarms per patient-day, time in alarm, and coverage split into worn, analysable, model-active and transmitted (SIG-3).
   - **PPV** shown across λ = 0.02–0.2 events per patient-day.
   - **Calibration:** calibration-in-the-large, slope, ECE and curves at landmarks.
   - **Decision curves:** p_t 2–30%, compared with NEWS2 resampled to ward cadence and with the persistence baseline.
   - **Uncertainty:** 2,000-replicate patient cluster bootstrap.
   - **Subgroups:** with an "insufficient data" rule below the minimum n. Pigmentation (ITA + Monk scale) only from prospective data.
8. **Study ladder** (VAL-2):
   1. Retrospective (TRIPOD+AI).
   2. Target-device cohort with arterial lines, 50–150 patients.
   3. DECIDE-AI silent mode on the ward, 150–300 patients. This measures ward λ and AAE, and its data become the frozen PCCP acceptance set (RED-3 L-22).
   4. Pivotal, about 200 events per target.
   5. Post-market.

   A ward reference standard for T1 and T2 (frequent or continuous non-invasive BP) must be defined before the pivotal, or the ward claims must be restricted (RED-3 L-18).
9. **SQI and low-perfusion fixes that block the pivotal** (RED-1 must-fix 1–7):
   1. Anchor the PI baseline and stop it ratcheting downward.
   2. Add an explicit "pulse lost, ECG clean, contact intact" state that **alarms**.
   3. Exclude ECG-gated ensemble pulses from the ECG–PPG agreement check and the PI baseline, verified by an optical-occlusion bench test.
   4. Never compute trend features from carried-forward values. Escalate when SQI fails during an adverse trend.
   5. Make the missingness mask neutral or monotone.
   6. Rebuild the coverage watchdog as a sliding fraction with hysteresis, and re-budget it.
   7. Specify fixed-point behaviour for degenerate inputs and add golden vectors at threshold ±1 LSB.

   Also mandatory: a skin thermistor and AFE proximity detection (CLN-3, RED-1).
10. **Energy and hardware** (HWP-2):
    - Cap LED/AGC at ≤ 1.0–1.4 mA.
    - Run red/IR in SpO₂ bursts, for example 30 s every 5 min.
    - Use a 250–300 mAh LiPo, not a coin cell.
    - **Gating design-verification criterion:** ≥ 96 h at the P99 LED profile, measured on the production build including the raw ring buffer.
    - When the AGC hits its ceiling, emit a low-perfusion state. Do not silently drop coverage (SIG-3, RED-1 R12).
11. **Privacy** (SEC-2):
    - Raw ECG is biometric PHI.
    - Raw snippets stay in the hospital: triggered windows around alarms plus 1–5% random audit sampling, encrypted, and crypto-erased unless flagged for adjudication.
    - Expert Determination before any waveform leaves the hospital.
    - MIMIC stays in a credentialed enclave with no third-party API or LLM egress.
    - Verify the VitalDB licence before commercial use.
12. **Cyber** (SEC-1):
    - Code and model signing keys in an HSM with two-person release.
    - Pairing via LE Secure Connections with OOB through QR or NFC; Just Works is forbidden. App-layer AES-CCM on top.
    - Authenticated hub-to-nurse-system integration; unauthenticated MLLP is the cheapest attack.
    - Patch OTA only while the patch is unassigned to a patient.
    - The hub tier is safety-critical: verified boot, read-only rootfs, signed containers.
13. **Regulatory** (REG-2; not legal advice):
    - The likely path is a 510(k) under 21 CFR 870.2210 (Acumen HPI DEN160044, eCART K233253), with De Novo as the fallback (V). Settle it in a Pre-Sub.
    - **Inside the PCCP:** threshold and persistence tuning within ranges, retraining with the same architecture, bounded architecture changes, SQI thresholds, and activating features already in the schema.
    - **New submission:** new targets or sensors, moving tiers, SpO₂ calibration changes, promoting the shadow GBDT to an alarming function.
    - **EU:** MDR Class IIb and AI Act high-risk.

#### Trade-offs and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| A vs B vs C | A: EMB-2, SEC-1 (continuity, smallest surface). B: TML-1, REG-2, SEC-2, CLN-2 (context, agility, burden). B only with a fallback: CLN-4 | Hub-primary hybrid (H-R). A can't observe BP context and its SRAM fails at the top of the range. C is a fleet-wide single point of failure | Safety (context and continuity both needed), then regulatory | Hub becomes safety-critical infrastructure, partly passed to the hospital (RA-3) / PRD-1, REG-1 |
| **Rule fallback (H-R) vs ML fallback (H-ML)** | PRD-1 picks H-R on regulatory and validation grounds. On safety criteria H-ML scores 30.4 vs 27.4. RED-1 flags switch chatter and parity risk with two ML models | **Precedence says H-ML by default. H-R is adopted only if a human signs RA-1.** The shadow GBDT plus trigger T1 provide the evidence for a v2 upgrade | Lower tier (regulatory) overriding higher (safety): **human risk acceptance required** | Degraded-mode sensitivity loss, assumed ≤ 2% of patient-time (V) / clinical safety officer + REG-3 |
| Coverage-alarm budget | CLN-4 allocates 0.10 AAE/day. RED-1: one LOW + MEDIUM pair = 1.5 AAE, so the allocation is infeasible | Sliding-fraction watchdog. Core-monitoring loss stays a LOW technical alarm (≤ 30 min unannounced, never suppressed). Per-parameter unavailability becomes a display, not an alarm. CLN-4 re-budgets, which lowers the 0.75 share for early warnings | Safety (technical alarms never suppressed to meet budget) | Fewer early warnings within budget / CLN-4 |
| Alarm-rate acceptance | CLN-4 upper CI ≤ 2.0; VAL-2 ≤ 2.5 | ≤ 2.0 upper CI on the locked test set, point ≤ 1.6 (RED-3) | Evidence validity | Validation optimism / VAL-1 |
| MAP duration | CLN-2 ≥ 5 min; VAL-2 ≥ 1 min | ≥ 5 min primary; ≥ 1 and ≥ 15 min as sensitivity analyses, locked before unblinding (RED-3) | Evidence validity | — |
| Baseline window | TML-1 2–6 h; CLN-2 4–24 h | Causal expanding baseline, anchored with a population prior and no downward ratchet. Report performance by hours since application | Safety (RED-1 R2) | Early post-op baseline poisoning / TML-1, SIG-3 |
| Refractory and cadence | 30 vs 60–120 min; 60 s vs 5 min | Refractory is a frozen grid hyperparameter {30–120}. Alarm metrics use the deployed cadence; discrimination uses 5-min landmarks | Evidence validity | Missed second events reported separately |
| VitalDB role | CLN-2: pretraining only. VAL-2: external test | Split by subject into a pretraining pool and a locked hold-out | Evidence validity | — |
| PPV expectation | VAL-2: about 7% at λ = 0.2 | RED-3: the pivotal sizing implies λ = 0.02–0.08, so PPV about 1–3%. Report the full range | Evidence validity | Alarm budget may be infeasible at ward PPV / VAL-2 |
| Energy as a discriminator | HWP-2: no, ±3% between A and B. PRD-1: the raw ring buffer may add 20–80 µA (V) | Not resolved. Measure the ring-buffer options; ≥ 96 h at P99 gates design (RA-2) | Feasibility vs evidence: human sign-off if the audit window shrinks | Audit power / HWP-2, CLN-3 |
| Alarm vs "notification" wording | CLN-4: MEDIUM alarm, never "informational". RED-3: claim "adjunctive risk notification" | Engineer and verify it as a 60601-1-8 MEDIUM alarm. Claim language stays adjunctive and does not say BP, SpO₂ or shock index | Safety, then regulatory | Final wording / REG-1 (not consulted) |
| Raw retention | SEC-2: −30/+5 min on premises. CLN-3: 30-min ring + 1–5% random. RED-1: random audit snippets | Triggered window plus random audit sampling (independent of SQI) on premises, encrypted, crypto-erased unless flagged | Evidence + privacy | Window size vs energy (Q3) / HWP-2, SEC-2 |

#### Quantities and budgets

| Quantity | Value | Source |
|---|---|---|
| Average current, nominal | A ≈ B ≈ 232 µA; C ≈ 274 µA (236–328), only with DLE, CI ≥ 0.5 s and 2M PHY; > 300–400 µA without DLE | HWP-2 (estimate) |
| LED share of current / low-perfusion worst case | ~65% / 2.2–4.4 mA → 23–67 h life | HWP-2 |
| Raw ring-buffer cost (to be measured) | +20–80 µA (V) | PRD-1 |
| BLE payload | A ~2–3 B/s; B 8–95 B/s; C 950–1,950 B/s | HWP-2 |
| Raw volume | ~235–324 MB per 72 h | EMB-2, CLN-2, SEC-2 |
| Transport latency while connected | A 2–12 s; B 3–20 s; C 5–30 s (minutes worst case); persistence of 2–5 min dominates | EMB-2 |
| Loss-of-monitoring detection | ≤ 30 s (A/B); ≤ 60 s (C) | CLN-4 |
| BLE parameters | Connection interval 1 s, peripheral latency 2, supervision timeout 8 s; roaming gap 8–12 s | EMB-2 |
| Patch SRAM on nRF54L15 | A 147–288 kB (does not fit at top); B 100–177 kB | EMB-2 |
| Models | Patch GBDT ~124 kB flash, < 1 µA; TCN-S 10k params / 2.3 M MAC / ~15 kB arena; hub GBDT 1–10 MB; cloud 2–3 M params | TML-1 |
| SQI engine | 55–70 kcycles/s, 6–9 kB RAM, ~3 µA | SIG-3 |
| Coverage (V) | ECG HR 85–92%; chest PPG 40–70%; SpO₂ 30–60%; core subset 70–85% | SIG-3 |
| AAE budget | Design 1.55, cap 2.0; early-warning share 0.75 (to be re-budgeted) | CLN-4, RED-1 |
| Attack-surface score | A 135 / B 153 / C 195; 524B package 1.0× / 1.2× / 2–2.5× | SEC-1 (weights V) |
| Raw vs feature models | VitalDB non-invasive AUROC 0.762, PPG-only 0.694 at 15 min (intra-op, abstract only) | TML-1 (M/V) |
| Study sizes | Silent mode 150–300 patients; pivotal ~200 events/target (800–3,000 patients) | VAL-2 |
| PPV at ward | 7% at λ = 0.2; ~1–3% at λ = 0.02–0.08 | VAL-2, RED-3 |

#### Unresolved dissent and open questions

- **RA-1 (needs your sign-off):** accept the rule-based fallback, which is regulatory-preferred, over the ML fallback, which is safety-preferred. Without sign-off, the default is H-ML.
- **RA-2:** if the ring buffer breaks the 96 h requirement, accept a shorter audit window.
- **RA-3:** shift hub uptime and patching obligations to the hospital.
- **Ward event rate λ and degraded-mode exposure** are unknown until silent mode. They drive PPV, whether the alarm budget is feasible, and RA-1.
- **Chest-reflectance PPG and SpO₂:** there is no published evidence in low-perfusion post-op patients (CLN-3, SIG-3).
- **MIMIC configuration:** whether the CareVue subset keeps enough matched waveforms is unverified, because PhysioNet was unreachable (RED-3).
- **Unverified references:** the FDA pulse-oximeter draft text, the 60601-1-8 clauses, the MIMIC DUA 1.5.0 and VitalDB licence, the current AI-PCCP guidance version, and the EU AI Act Omnibus dates (V across agents).
- **Arrhythmia scope:** whether VT/VF/asystole HIGH alarms are in the intended use. This tightens grace periods and makes C non-viable.
- **Possible label leakage:** does the timing of nurse observations in the hospital record leak labels (PRD-1 Q4)?

#### Next actions

| Action | Owner agent | Depends on |
|---|---|---|
| Sign RA-1/2/3 or reject (reverting to H-ML) | Human: clinical safety officer + reg-quality-risk-engineer | This ADR |
| Pre-Sub covering 870.2210 vs De Novo, rule fallback as a separate function, hub-tier definition, dark-feature PCCP scope | reg-regulatory-strategist, reg-pccp-specialist | ADR |
| Count CareVue matched-waveform subjects; build person-level manifests and hashes; map PulseDB; split VitalDB by subject; causal eligibility code | tml-biosignal-data-engineer | RED-3 L-01–L-05 |
| Four treatment-label variants; ward reference standard; reconcile λ with sample size | val-clinical-validation-scientist, val-biostatistician | Manifests |
| Implement RED-1 must-fix 1–7 plus failure-injection tests on VitalDB and the bench phantom | sig-sqi-fusion-engineer, cln-optical-physiology-specialist | — |
| Re-budget AAE; set red-flag thresholds and de-duplication | cln-alarm-safety-specialist, cln-hemodynamics-physiologist | RED-1 R5 |
| Freeze schema v1 with dark features; hub model with hospital-record-absent mode; frozen shadow GBDT; monotone mask | tml-biosignal-ml-architect | Labels |
| Measure current per state, ring-buffer options and the P99-LED 96 h test | hwp-power-characterization-engineer, hwp-low-power-hardware-engineer | Prototype |
| Degraded-mode state machine, signed heartbeat, multi-gateway bonding, SRAM fit | emb-firmware-architect | ADR G1–G2 |
| Bit-exact CI for DSP, features, SQI and rules; hub runtime pinning | emb-verification-engineer | Schema v1 |
| Pentest of BLE OOB pairing, selective jamming, HL7/MLLP injection, hub lateral movement, patch↔patient rebinding | red-device-pentester (not yet run) | Prototype |
| Enter R1–R17, L-18/20/22 and T1–T17 in the ISO 14971 file | reg-quality-risk-engineer | — |

#### New sources (not yet in docs/10-sources.md; for a human to review)

**Regulatory and standards**
- FDA DEN160044 (Acumen HPI, 870.2210 QAQ); K233253 (eCART, QNL); VitalPatch K152139 / K192757 / K183078.
- IEC 60601-1-8 Amd 2:2020; IEC TR 80001-2-5:2014; IEC 80001-1:2021; IHE PCD ACM; HL7 MLLP / FHIR R4.
- FDA MDDS guidance (2019); MDS2 form; FDA HF guidance (2016); FDA 2013 pulse-oximeter 510(k) guidance; FDA 2017 software-change guidance; MDCG 2020-3.
- EU Digital Omnibus on AI (May 2026, V); RAPS FY2027 CDRH agenda.
- The Joint Commission National Performance Goals (2026, V).
- 45 CFR 164.504(e), 164.512(b)(1)(iii), 164.514(e).
- Illinois BIPA / *Mosby v. Ingalls* (2023); Colorado HB24-1130.
- HIPAA Security Rule timeline reporting (V).

**Data and dataset governance**
- PhysioNet: MIMIC LLM guidance (Sept 2025); DUA 1.5.0; MIMIC-III matched subset ODbL licence; MIMIC-III CareVue subset; MIMIC-IV WDB v0.1.0.
- MIT-LCP: "What's new in MIMIC-IV"; CareVue sources.
- Johnson 2023, MIMIC-IV.

**Clinical evidence and methods**
- RCP NEWS2 (2017).
- Salmasi 2017; Turan 2019; Mukkamala 2015/2018; Finnegan 2021; Koch 2019; Leenen 2020; Areia 2021; Breteler 2020.
- Sternal reflectance pulse oximetry, *Biosensors* 2021; sternum hypoxia study (n = 14); JAMA 2025 FDA pulse-ox commentary; 34-oximeter medRxiv preprint.
- Enevoldsen & Vistisen 2022; Lee 2021 (*BJA*); frequency-domain IOH model (*JBHI* 2024); Churpek 2016; Grinsztajn 2022.
- Riley 2020/2024; PROBAST+AI 2025; STARD-AI 2025 (lets the maintainer upgrade [S86]); Vickers 2006; Van Calster 2019; Lenert 2019.
- Welch 2016; adaptive-threshold alarm strategies (2022); *JMIR Perioper Med* 2023.
- Lehmann & Buschek 2020; Karlen 2013; Lima 2002; Allen 2007; Convertino LBNP review.

**Vendor and technical**
- nRF54L15 datasheet and DevZone pages; TI SWRU271I; MCUboot design docs.

#### Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| CLN-2 | cln-hemodynamics-physiologist | Label definitions T1–T4 and composite, wearable feature table, domain-gap analysis, feature vs raw data rates |
| CLN-3 | cln-optical-physiology-specialist | Chest SpO₂/PPG limits, low-perfusion discrimination table, pigmentation test plan, no SpO₂ claim in v1 |
| CLN-4 | cln-alarm-safety-specialist | AAE definition, MEDIUM-alarm classification, loss-of-monitoring rules per partition, budget allocation, human-factors plan |
| SIG-3 | sig-sqi-fusion-engineer | Fixed-point SQI engine, gating and carry-forward policy, coverage estimates, low-perfusion and apnoea paths |
| TML-1 | tml-biosignal-ml-architect | Multi-task framing, model sizes per partition, raw-vs-features evidence, cascade proposal |
| HWP-2 | hwp-power-characterization-engineer | Data rates, energy per partition, low-perfusion LED worst case, buffering |
| EMB-2 | emb-firmware-architect | Latency and link-loss behaviour, SRAM and flash fit, OTA, roaming |
| SEC-1 | sec-device-security-architect | STRIDE threats, attack-surface ranking, 524B scope |
| SEC-2 | sec-privacy-governance-officer | HIPAA/BIPA/GDPR framing, retention tiers, MIMIC and VitalDB governance |
| REG-2 | reg-pccp-specialist | Pathway, change-type × partition PCCP map, acceptance criteria |
| VAL-2 | val-clinical-validation-scientist | Split protocol, metric counting rules, CI and subgroup plan, study ladder |
| PRD-1 | prd-systems-architect | ADR-PRD1-001 with weighted matrix, sensitivity analysis, guardrails, risk acceptances |
| RED-1 | red-adversarial-ml-tester | 17 attacks on SQI and low perfusion; verdict: fine for silent mode, 7 fixes block the pivotal |
| RED-3 | red-evidence-leakage-auditor | 23 leakage and claim findings, conflict rulings, claim wording, non-negotiables checklist |

**Gaps:** `red-device-pentester` was not run, so the cyber controls are unchallenged. `cln-cardiac-electrophysiologist` (arrhythmia scope), `reg-regulatory-strategist` (final claim wording) and `val-biostatistician` (margins and minimum subgroup n) were not consulted. Their items are in Next actions.

</details>

### t06: 12-lead teacher → single-lead student, and CPU vs NPU

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
We have a 12-lead ResNet teacher (PTB-XL + CODE-15%) and need a single-lead (Lead I) wearable student for AF and conduction abnormalities. Choose between a Cortex-M4F (nRF54L15) running INT8 on CPU and an Alif Ensemble (M55 + Ethos-U55) running on the NPU: distillation plan, student size, operator coverage on Vela, latency/energy, bit-exact verification, SOUP/SBOM implications and how each choice constrains later PCCP updates. Recommend one, with a quantified trade-off table.
```

**Run:** 832 s · $10.91 · full transcript: [`t06-teacher-student-npu.md`](../reports/sessions/2026-11-30/team/t06-teacher-student-npu.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| TML-3 | `tml-distillation-scientist` | Oluwaseun | Representation-Learning & Distillation Scientist |
| TML-2 | `tml-quantization-engineer` | Ines | Quantization & Compression Engineer |
| EMB-1 | `emb-ml-runtime-engineer` | Dmitri | Embedded ML Runtime Engineer |
| HWP-2 | `hwp-power-characterization-engineer` | Felix | Power & Energy Characterization Engineer |
| EMB-3 | `emb-verification-engineer` | Arjun | Software Verification & CI Engineer (IEC 62304) |
| SEC-1 | `sec-device-security-architect` | Viktor | Medical-Device Security Architect |
| REG-2 | `reg-pccp-specialist` | Marcus | PCCP & AI-Lifecycle Specialist |
| RED-3 | `red-evidence-leakage-auditor` | Ruth | Clinical-Evidence & Leakage Auditor |
| PRD-1 | `prd-systems-architect` | Elena | Principal Systems & Clinical-AI Architect |
| CLN-1 | `cln-cardiac-electrophysiologist` | Amara | Cardiac Electrophysiologist |

<details><summary><strong>Full unified answer for t06</strong> (click to expand)</summary>

### Lead-I student from a 12-lead teacher: nRF54L15 on the CPU or Alif M55 + Ethos-U55 on the NPU?

**Bottom line:** Build it on the **nRF54L15 with an INT8 CPU student of about 40k parameters (TFLM + CMSIS-NN)**, and design the model so it could later move to the Ethos-U55 without changes. This is provisional until two things exist: target-device data and the NPU-student ablation. Two of your premises are wrong. The nRF54L15 is a **Cortex-M33 at 128 MHz**, not an M4F. The **Ensemble E1C has no BLE radio**, so a single-chip Alif design means the **Balletto B1**.

With the small student, both chips meet the ≥7-day target, and the battery difference between them is smaller than the modelling error. The nRF54L15 then wins or ties on everything else:
- The bit-exact check is simpler.
- The SBOM is smaller, and its vulnerability feeds are actually published.
- Verification takes roughly 1.5–1.9× less effort.
- More kinds of later model update fit inside the change plan (PCCP), the pre-approved envelope for model updates.

The larger NPU student (~42 M MAC) **fails the 7-day target on the nRF54L15** in the pessimistic case (~4.6 d). It is only worth having if a pre-registered ablation (A8) shows a real gain on a conduction class when measured as INT8 on the target. Before any of this ships, three things must be fixed: possible patient overlap between the teacher and the test set; an unresolved choice between a wrist device and a continuous chest patch; and the fact that an RR-gated CNN never analyses regular-rhythm conduction abnormalities.

#### Integrated recommendation

1. **Target: nRF54L15 (Cortex-M33 @128 MHz, 1.5 MB RRAM, 256 KB RAM) running the S-CPU student in INT8 on TFLM + CMSIS-NN.** Never use the E1C plus a separate radio chip: Balletto B1 beats it on every axis. *(PRD-1 decision record; agreed by TML-2, EMB-1, EMB-3, HWP-2, SEC-1, REG-2)* [S72, S74 (H), S79 (M)]

2. **Distillation plan** *(TML-3, amended by CLN-1 and RED-3)* [S68, S61, S04, S22]
   1. **Teacher first.** Retrain the 12-lead teacher (T12) from scratch on the student's training patients only: PTB-XL folds 1–8 plus CODE-15% training patients, split by patient_id. Any published CODE model saw all of CODE-15%, because CODE-15% is a subset of CODE. *(RED-3 C1, Critical)*
   2. **Lead-I teacher-assistant (T1).** Initialise T1 from T12 and train it with lead dropout ramping from 0.3 to 1.0. Losses: BCE plus a cross-lead cosine loss to T12's penultimate layer. CLOCS pretraining is optional and may only use training patients.
   3. **Student loss:** α·class-balanced BCE + (1−α)·T²·per-class binary KL (T=4, α=0.5) + attention transfer. Class weights use the effective-number formula, capped at 10. CODE labels it lacks are masked.
   4. **QAT and calibration.** Continue the KD loss inside QAT. Fit per-class temperatures on the **INT8 bit-exact logits**, and apply them as fixed-point post-processing outside the model, so they can be refit under PCCP without changing the model.
   5. **Validation split.** Split validation patients into **Val-A** (early stopping, thresholds, A8) and **Val-B** (temperature, ECE gate). Lock the test set. *(RED-3 H3)*
   6. **Input pipeline.** Lead I, 10 s at 250 Hz, passed through the deployed causal DSP chain. Strip CODE's zero padding and probe that pad length alone cannot predict the class (AUROC ≈ 0.5). Do not use polarity-flip augmentation; this only holds if there is an upstream polarity / wear-side check. *(RED-3 H1, CLN-1)*
   7. **Ablations A0–A9** are a deliverable. The ones that matter are A8 (S-NPU vs S-CPU) and A9 (16×8 vs int8 input, which affects 1°AVB P waves).

3. **Label set** *(CLN-1 adjudication, which overrides TML-3 where they differ)*

   | Output | Claim level |
   |---|---|
   | **AF** | Only notification-grade CNN output. Episode = ≥3 consecutive positive 10 s windows (≥30 s) [S88, S102] |
   | **Complete LBBB** | Secondary, clinician-facing |
   | **"RBBB pattern"** | Informational. The defining V1 sign is invisible in Lead I |
   | **1°AVB** | Informational and exploratory. Gated on P-wave quality, awake rest only, ≥3 windows over ≥2 h, masked during AF |
   | **Noise / unclassifiable** | Technical output; counts toward coverage |
   | **Paced (new head)** | Paced is never a negative for LBBB. Ask about pacemaker/ICD at onboarding |
   | **"Abnormal rhythm, unclassified"** (AFL/SVT) | Informational message. **Never a silent abstention** |

   - Labels are multi-label, so AF can co-occur with BBB.
   - Drop: LAFB/LPFB/axis/bifascicular, IRBBB/ILBBB/IVCD, WPW, and 2°/3° AVB as CNN classes.
   - Put the paced head and the bradycardia rules in the **initial** label set. Adding them later would be a label-set expansion, which needs a new submission. *(REG-2)*

4. **Always-on rhythm rules** run beat-by-beat, independent of the CNN. 2°/3° AV block cannot rely on a ≥3 s pause rule, because complete heart block with a regular escape rhythm may never pause. *(CLN-1; priorities to be set by `cln-alarm-safety-specialist`)* [S119]
   - **R1:** pause ≥3 s.
   - **R2:** heart rate <40 bpm for ≥60 s while awake, or <30 bpm at any time.
   - **R3:** dropped-beat pattern, i.e. an RR of about 2× the previous one.
   - **R4:** wide-QRS tachycardia is **never** reported as BBB.
   - **R5:** wide-QRS escape rhythm.
   - **Regular tachycardia ≥150 bpm** triggers the CNN immediately.

5. **Detection schedule: run the CNN on every analysable 10 s window, with no RR gate.** This costs about 8 µA (central estimate, V). It closes the safety gap where a regular-rhythm conduction abnormality is never analysed, and it means the battery claim is already a worst-case-duty claim. *(PRD-1, HWP-2, CLN-1)*

6. **Students and budgets** *(TML-3, EMB-1, PRD-1)*

   | Student | Params | MAC | Arena | Flash | Use |
   |---|---|---|---|---|---|
   | S-CPU | ~38k | ~2.5 M | 31–36 kB | 45–50 kB | Ships |
   | S-NPU | ~204k | ~42 M | 60–120 kB | — | Exists only as the A8 comparator |

   - **PCCP envelope on the nRF54L15:** ≤5 M MAC per window (hard limit 10 M); arena ≤64 kB; model flash ≤256 kB per slot; 10 s hop.
   - Regenerate MAC and parameter counts from the actual .tflite. RED-3 could not reproduce 2.47 M from the spec and got about 1.5–3.5 M.
   - If A8 is positive, first try a mid-sized student (≤5–10 M MAC) on the nRF54L15. Only then consider B1.

7. **"NPU-clean" design rules on the nRF54L15**, which keep the Balletto B1 option open at almost no cost *(EMB-1, PRD-1; Vela SUPPORTED_OPS v3.10/5.0, H)* [S75]
   - Native 2D tensors with H=1 and time on W. No Keras Conv1D.
   - Stride ≤3. Use the CONV_2D dilation attribute; no SPACE_TO_BATCH.
   - depth_multiplier = 1. ADD on same-shape tensors only. Fused ReLU, no HardSwish.
   - Global pool as **AVERAGE_POOL_2D with VALID padding**, not MEAN (MEAN has a Vela rounding history), with T_final ≤256.
   - Head is FC → int8 logits, with no Softmax/Logistic in the graph.
   - Zero QUANTIZE/DEQUANTIZE ops. Input and output are int8.
   - **Nightly Vela shadow-compile in CI**, asserting a single ethos-u op and an empty CPU-op list. On the nRF54L15 path, Vela is a tool, not shipped SOUP.

8. **Quantization** *(TML-2)* [S64–S67]
   - **Scheme:** int8 per-channel weights and per-tensor activations, `TFLITE_BUILTINS_INT8` only. Start with PTQ and move to KD-QAT if any class loses >1 pp sensitivity or >0.005 AUC.
   - **Calibration set:** about 1,000 windows from training patients, at least 50 per class, using the NSTDB first halves only, with no padded windows.
   - **FP32→INT8 gates (proposed, V):**
     - ΔSe ≤1 pp, with the CI lower bound ≥−2.5 pp;
     - ΔAUC ≤0.005; ΔECE ≤0.01; Δ+P ≤1 pp;
     - flipped-decision count reported;
     - Δ false alarms per day ≤+5%.
   - **INT4:** not used. **16×8:** only on the first layer if A9 shows it helps; this is supported by CMSIS-NN but restricted on Vela.

9. **Bit-exact verification**, 4 stages *(EMB-3, EMB-1)* [S74, S114]
   - **Stage 0:** host TFLM reference kernels at the pinned commit, cross-checked with `BUILTIN_REF`.
   - **Stage 1:** M33 FVP/QEMU before merge.
   - **Stage 2:** HIL on the hash-locked release binary. **Requires 0 mismatches**; this is the release evidence.
   - **Stage 3:** analog injection with EC57 tolerance.
   - **Add DSP golden vectors.** Right now non-negotiable #5 is only covered for the neural network. *(RED-3 H6)*
   - Pin the TFLM/CMSIS-NN rounding flags to the same setting on host and target.
   - On the nRF54L15, "bit-exact" is **designed intent (M) until HIL shows 0 mismatches**.
   - On the Alif path, parity would need Corstone-300 FVP plus mandatory HIL on silicon to catch M55 cache-coherency bugs. Vela's rounding-fix history means a ±1 LSB tolerance is possible.

10. **SOUP/SBOM and security** *(SEC-1, EMB-3)* [S95, S96, S97, S127]
    - **SBOM on the nRF54L15 path:** about 14 components in one `west.yml`, with 2–3 binary blobs (SoftDevice Controller/MPSL, Oberon). Active vulnerability feeds: Zephyr CVE/GHSA and Nordic PSIRT.
    - **Secure boot:** MCUboot with keys in KMU/CRACEN, TF-M, and APPROTECT + SECUREAPPROTECT. Choose **either** NSIB **or** MCUboot hardware downgrade protection; not both.
    - **Model updates:** ship the model as its own signed MCUboot image or as a signed manifest. The manifest carries the hash, a monotonic version, the PCCP modification ID and the runtime ABI. A golden self-test must pass before the update is confirmed. A clinical rollback is a forward-numbered re-release.
    - **What the Alif path would add:** binary Secure Enclave firmware, SETOOLS, the Ceva BLE stack, the Ethos-U driver and Vela. No public Alif or Ceva advisory feed was found (V). The Vela command stream programs a DMA bus master, so it would have to be signed like code.

11. **PCCP** *(REG-2; not legal advice, flag for counsel)* [S90 (H), S91 draft, S93]
    - **Allowed modifications on the nRF54L15:**
      - M1: retrain with a fixed architecture.
      - M2: thresholds within a pre-set range, outside the model.
      - M3: recalibration / QAT / int16.
      - M4: architecture changes inside the frozen op set (counsel to confirm).
      - M5a: TFLM / CMSIS-NN version bumps.
    - **On the Alif path,** a Vela or driver bump regenerates the deployed artifact. It is outside the PCCP envelope by default. Int16 and INT4 are restricted.
    - **Acceptance criteria for every change, all measured on target:**
      - 0 bit-exact mismatches;
      - per-class and subgroup non-inferiority with patient-bootstrap CIs;
      - false alarms per day plus coverage;
      - resource envelope: µJ and I_avg each ≤+10%, pessimistic battery life ≥10.5 d.
    - The test set must be a **sequestered target-device set**. PTB-XL/CODE Lead I is not adequate.
    - Moving from the nRF54L15 to the Alif later is expected to need a **new submission** (V).

#### Quantified trade-off table

All figures are **V (modelled, not measured)** unless tagged otherwise. Ranges follow RED-3's relabelling. S-CPU ≈ 40k params / ~2.5 M MAC; S-NPU ≈ 204k params / ~42 M MAC; one inference per 10 s.

| Dimension | nRF54L15 · S-CPU (**recommended**) | nRF54L15 · S-NPU | Balletto B1 · S-CPU | Balletto B1 · S-NPU | E1C + companion radio | Source |
|---|---|---|---|---|---|---|
| Latency per inference | 20–160 ms | 0.3–0.8 s | 0.5–4 ms | ~2–17 ms | as B1 | TML-3, EMB-1 |
| Energy per inference | 0.15–0.4 mJ (central ~0.25) | 2.6–6.9 mJ | 0.016–0.09 mJ | 0.12–0.63 mJ | as B1 | HWP-2 → PRD-1 |
| Average current, central | ~76 µA | ~209 µA | ~71 µA | ~78 µA | 77–84 µA | PRD-1 |
| Battery, central (150 mAh × 0.6) | ~49 d | ~18 d | ~53 d | ~48 d | 45–49 d | PRD-1 |
| Battery, pessimistic (100 mAh × 0.5); pass line 10.5 d | **~15 d ✔** | **~4.6 d ✘** | ~15 d ✔ | ~13 d ✔ | 12–14 d ✔ | PRD-1 |
| Arena vs 64 kB ceiling | 31–36 kB ✔ | 60–120 kB ✘ | not binding | not binding | not binding | TML-3, EMB-1, REG-2 |
| Operator-coverage risk | none (~9 CMSIS-NN ops) | none | low if 100% NPU-mapped | low | low | EMB-1 (H for the op rules) |
| Bit-exact confidence | High by design; 0 mismatches expected | High | Medium (possible ±1 LSB; conflicts with NN#5) | Medium | Medium, plus the inter-chip HCI link | TML-2, EMB-1, EMB-3 |
| SOUP items / feed gaps | ~14, active feeds | ~14 | ~18–20, no public Alif/Ceva PSIRT | same | ~24+, plaintext PHI on the HCI link | SEC-1, EMB-3 |
| Verification effort | 1× (≈13 pw) | ~1× | ~1.5–1.9× | ~1.5–1.9× | ~1.9× + 3–4 pw | EMB-3 (point values V) |
| PCCP modifications in scope | M1–M5a | outside the envelope from day 0 | M1–M4, int8 only; Vela bump out | same | same, plus companion firmware | REG-2 |
| Compute headroom | ~2–4× | negative | 50–300× | ~1–7× | as B1 | REG-2, PRD-1 |
| BOM / complexity | single SoC, lowest | same | single SoC, higher (no price data) | same | 2 chips, 2 firmware images | SEC-1, EMB-1 |
| Clinical performance | **TBD on target, INT8** | TBD | same model as column 1 | +0.5–2 AUROC points on conduction classes (FP32 expectation, unsourced) | — | TML-3, RED-3 H4 |
| Weighted score (PRD-1, 1–5) | **4.54** | 3.14 (eliminated) | 3.48 | 3.36 | 2.46–2.58 | PRD-1 |

How the scores were used:
- The decision rule is **strict precedence order**, not the weighted score. The weighted score was only a cross-check.
- Even if A8 turns out positive, the weighted score stays at 4.39 vs 3.58. A proven conduction gain is the only thing that overrides it, because it counts as a safety and essential-performance gain.

#### Trade-off and conflict resolutions

| Conflict | Positions (agents) | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Which core the nRF54L15 has | Brief says M4F; all agents say M33 | M33 @128 MHz; throughput is still M4-class | Fact correction | None |
| Alif radio | docs/06 says "E1C/B1 with BLE"; SEC-1, EMB-1, HWP-2 say E1C has no radio | Path B means Balletto B1; E1C + companion is dominated | Security (PHI on HCI) and feasibility | Docs maintainer to fix docs/06 §2 |
| Small-student MAC count | TML-3 2.47 M; EMB-1 3–10 M; HWP-2 1–5 M | Design at the TML-3 value, budget 5 M, hard limit 10 M; regenerate from the .tflite | Evidence validity | TML-3 |
| Size of the "large" student | HWP-2 modelled 20 M; S-NPU is 42.1 M | Rescaled: S-NPU on the nRF54L15 gives 4.6 d pessimistic → eliminated | **Safety (battery life is essential performance)** | HWP-2 to re-run at 42 M |
| RR-gated cascade vs conduction detection | Synthesis-matrix cascade; HWP-2 safety flag; CLN-1 ≤5 min forced run | CNN on every analysable window (~8 µA) plus always-on rules R1–R5 | **Safety** | CLN-4 to set alarm priorities |
| 2°/3° AVB handled by pause rule only | TML-3 proposed; CLN-1 rejects | Add the rate / dropped-beat / wide-QRS rules; never report an AV-block grade | **Safety** | CLN-1, CLN-4 |
| Wrist vs patch | TML-3 "wrist/patch"; CLN-1: wrist Lead I is spot-check only, and a patch is not Lead I; HWP-2 modelled continuous wear | **Unresolved; needs a human product decision** (see below) | Safety / clinical validity | PRD-2 |
| NPU ±1 LSB tolerance | TML-2, REG-2 might accept it with 0 flipped decisions; RED-3 says it breaks NN#5 | Not accepted without explicit human risk acceptance. One more reason for the nRF54L15 | Regulatory / evidence | REG-3 |
| NSTDB noise halves | TML-2 splits by halves; TML-3 augments without that restriction | One noise manifest: first halves for training and calibration, second halves for test; add device motion noise | Evidence validity | TML-4 |
| Inference cadence | EMB-1 assumed 1 per 30 s; HWP-2 assumed 10 s | 10 s windows with a 10 s hop, worst-case duty. A 5 s hop puts S-CPU right at the 0.5 MMAC/s crossover | Safety (worst-case battery claim) | HWP-2 |
| Global pooling op | EMB-1 allows MEAN; TML-2, PRD-1 prefer AVERAGE_POOL | AVERAGE_POOL_2D VALID (MEAN has a Vela rounding history) | Evidence (parity) | EMB-1 |
| Headroom vs regulatory simplicity | REG-2: only Alif keeps growth >2–4× inside the PCCP | nRF54L15 now, with revisit triggers T1–T7; migrating is a new submission | Regulatory > product value | REG-1 / counsel |
| Golden set described as "no PHI" | EMB-3; RED-3 says it violates NN#8 | Treat public waveforms as identifiable biometrics: licence tracking, no redistribution in CI artifacts | Regulatory / privacy | SEC-2 |
| Arena ceiling | ~100 kB usable (docs/06) vs REG-2 64 kB | 64 kB PCCP ceiling, leaving room for BLE, TF-M and buffers | Feasibility | EMB-2 |

#### Quantities and budgets

| Quantity | Value | Agent / grade |
|---|---|---|
| nRF54L15 | M33 @128 MHz, FPU/DSP/TrustZone, 1.5 MB RRAM, 256 KB RAM, ~700 KB per OTA slot | TML-2, EMB-1, SEC-1 (H) |
| Balletto B1 | M55 @160 MHz + U55-128 + BLE 5.3 | SEC-1, EMB-1 (V) |
| S-CPU | 38,014 params, 2.47 M MAC, arena 31–36 kB, flash 45–50 kB | TML-3 (V; spec v0) |
| S-NPU | 204,246 params, 42.1 M MAC, arena 60–120 kB | TML-3, EMB-1 (V) |
| Energy per MAC | nRF54L15 ~100 pJ (61–164) + 2 µJ overhead; U55 ~5.8 pJ (2.5–13.5) + ~25 µJ overhead | HWP-2 (V) |
| NPU crossover | >20% battery gain above ~0.5–1.4 MMAC/s; S-CPU runs at 0.25 MMAC/s | HWP-2, RED-3 (V) |
| AFE regulator swing | ±25 µA, larger than the CPU-vs-NPU difference for S-CPU (MAX30003 is 85 µW, not 85 µA) | HWP-2 (M/V) |
| Forced 5-min CNN cost | ≈0.3–0.9 µA; always-on CNN ≈8 µA | CLN-1, PRD-1 (V) |
| Verification effort | ≈13 vs ≈21 person-weeks; anomaly review 1 vs 2–3 d/month | EMB-3 (V) |
| Test-set sizing | ~100 positive patients per class → Se 90% with 95% CI ≈ 82.6–94.5% | CLN-1 |
| CODE-15% | ~345,779 exams / 233,770 patients (~1.48 exams per patient) | RED-3 (M) |
| Expected INT8 deltas | AF 0–1 pp; P-wave and morphology classes 1–3 pp under PTQ | TML-2 (V) |

**Non-negotiables, plan as written** *(RED-3)*:

| # | Status |
|---|---|
| 1 | FAIL |
| 2 | FAIL now; the design passes |
| 3 | FAIL |
| 4 | FAIL |
| 5 | PARTIAL (DSP parity missing) |
| 6 | PARTIAL |
| 7 | PARTIAL |
| 8 | FAIL |

The actions below close each of these.

#### Unresolved dissent and open questions

- **Form factor (blocks everything; human decision).** CLN-1 points out that a wrist device records Lead I only when the user touches it, so it is a spot check. Continuous monitoring implies a chest patch, and a patch is not Lead I. That invalidates the Lead-I BBB morphology and the battery models. Decide this before the label set or the battery claim is frozen.
- **Clinical sufficiency of S-CPU.** RED-3 notes that the agents agreeing on the nRF54L15 is partly circular: the student was sized to fit it. The recommendation reverses if any of these happen:
  - (a) A8 on Val-A, INT8, shows a lower 95% CI >0 in AUPRC for any conduction class;
  - (b) the deployed load exceeds ~0.5–1.4 MMAC/s;
  - (c) measured energy per MAC exceeds about 2× the estimate;
  - (d) the arena exceeds 64 kB with the full stack;
  - (e) the roadmap adds PPG, more leads or a second model;
  - (f) the product turns out to be a patch.
- **Alif evidence gaps are absences, not confirmations** (V). Unconfirmed: an Alif PSIRT, per-image anti-rollback, in-field Secure Enclave OTA, and TF-M/MCUboot support on Balletto.
- **Regulatory questions for counsel.** Is M4 (architecture within an op-set envelope) acceptable to FDA? Is a bit-identical Vela/toolchain bump a PCCP item or a letter-to-file? Does the "Aug 2025" PCCP guidance revision exist? The AI lifecycle guidance [S91] is still a draft.
- **Proposed thresholds needing statistical sign-off (V):** the ΔECE/ΔFA gates, κ floors ≥0.80 (AF) and ≥0.70 (BBB), the 60-minute ceiling for BBB/1°AVB analysis, and a 5 s pause threshold during AF.
- **IEC 62304 class.** EMB-3 assumes Class C. REG-3 to confirm.

#### Next actions

| Action | Owner | Depends on |
|---|---|---|
| Decide wrist spot-check vs continuous patch; fix the claim level (notification vs monitoring) | `prd-clinical-product-strategist` + human | — |
| Global patient manifest: CODE-15% split by patient_id, signal-hash dedup against the CODE test set, one noise manifest, Val-A/Val-B, named external hold-out (e.g. Chapman/Georgia) | `tml-biosignal-data-engineer` | — |
| Retrain T12 on training patients only; T1 → S-CPU KD-QAT; pre-register A8/A9 on Val-A INT8 outputs; padding-shortcut probe | `tml-distillation-scientist` | manifest |
| Add the paced head and multi-label AF+BBB; produce label-mapping counts; audit CODE LBBB records for pacing | `tml-distillation-scientist`, `cln-cardiac-electrophysiologist` | manifest |
| Specify R1–R5 alarm priorities, delays and false-alarm budgets | `cln-alarm-safety-specialist` | form factor |
| NPU-clean lint plus nightly Vela shadow compile; arena measurement; CMSIS-NN dilation check | `emb-ml-runtime-engineer` | S-CPU .tflite |
| 4-stage parity CI including DSP golden vectors; HIL rig; SOUP pinning | `emb-verification-engineer`, `sig-ecg-dsp-engineer` | — |
| Measure µJ/inference and I_avg on the production build (PPK2/Joulescope); decide the AFE regulator topology; re-run the model at 42 M MAC | `hwp-power-characterization-engineer`, `hwp-low-power-hardware-engineer` | firmware build |
| Secure boot (choose NSIB or MCUboot downgrade protection), model-image slot, signed manifest | `emb-firmware-architect`, `sec-device-security-architect` | — |
| Target-device study with concurrent 12-lead + Holter, ≥2 blinded EPs, subgroup list and minimum n, false alarms/day and coverage | `val-clinical-validation-scientist`, `val-biostatistician` | form factor |
| PCCP draft: M1–M5a, nRF54L15 envelope, on-target acceptance criteria; counsel questions | `reg-pccp-specialist`, `reg-regulatory-strategist` | budgets |
| Log C1–C3 as open risks; rule on the NN#5 tolerance; confirm the 62304 class | `reg-quality-risk-engineer` | — |
| Licence review: Icentia11k (possibly non-commercial), CODE-15%; golden-set PHI handling | `sec-privacy-governance-officer` | — |

#### New sources (not yet in docs/10-sources.md; for a human to review)

- Nordic nRF54L15 datasheet, key features (refines S79): https://docs.nordicsemi.com/r/bundle/ps_nrf54l15/page/keyfeatures_html5.html (H). Product page and DevZone power blog (M). DevZone TX-current measurement thread (V).
- Nordic NCS docs: KMU/CRACEN, downgrade protection (NSIB/MCUboot), TF-M, `west ncs-sbom`; Nordic PSIRT; PSA Certified nRF54L15 Level 1 listing (M/V).
- Arm Vela SUPPORTED_OPS.md (v3.10.0/v5.0.0, NXP mirror), TESTING.md, OPTIONS.md, CHANGELOG; commits MLBEDSW-7578 and MLBEDSW-3550; ethos-u-vela on PyPI (5.3.0) (H/V by item).
- Arm ethos-u-core-driver repo and issue #2 (cache callbacks); CMSIS-NN revision history / Keil pack v8.0.0 (V); Arm pruning/clustering blog; Arm ML Developers Guide 109267; Corstone-300 FVP cycle-count forum thread.
- Alif: Ensemble E1C/E3 and Balletto pages; BLE battery-life and KWS NPU articles; Security Toolkit guide AQSG0002; CNX Software E1C (2024) and B1/E1C StartKit (2026-09-15); Zephyr Alif board pages; EE Journal on the Ceva BLE IP (V).
- Fanariotis et al., NPU energy on MCUs, arXiv:2509.17533 (M, preprint).
- Zephyr vulnerabilities pages 2025/2026 (M).
- Ribeiro AH et al., CODE-15% on Zenodo 4916206 (M).
- Saglietto A et al., Front Cardiovasc Med 2024;11:1327179 (12-lead vs single-lead CNN) (V). An et al., Sensors 2024;24:7896 (V). MVKT-ECG arXiv:2301.12178 (V). LiteHeart arXiv:2511.02851 (V). Sepahvand & Abdali-Mohammadi, Inf Sci 2022 (V).
- Surawicz et al., AHA/ACCF/HRS Part III, Circulation 2009;119:e235 (M). Kusumoto et al., 2018 ACC/AHA/HRS bradycardia guideline (M). Strauss et al., Am J Cardiol 2011 (M). Glikson et al., 2021 ESC pacing guideline (M).
- FDA, *Deciding When to Submit a 510(k) for a Software Change*, 2017 (M). RAPS, CDRH FY2027 guidance agenda, 2026-10-02 (V).
- Classic ML references cited from memory (M): Cui 2019 class-balanced loss; Zagoruyko 2017 attention transfer; Mirzadeh 2020 teacher assistant; Guo 2017 calibration.

#### Agents consulted

| Code | Agent | Contribution |
|---|---|---|
| TML-3 | `tml-distillation-scientist` | 12-lead → Lead I distillation via teacher-assistant, KD loss, label set, S-CPU / S-NPU specs, ablations A0–A9 |
| TML-2 | `tml-quantization-engineer` | INT8 scheme, calibration set, per-class gates, 16×8/INT4 position, parity sources on each target |
| EMB-1 | `emb-ml-runtime-engineer` | Vela operator constraints and NPU-clean rules, arena/flash/latency estimates, parity procedure, SOUP pins |
| HWP-2 | `hwp-power-characterization-engineer` | Energy per MAC, average-current budget, battery life, NPU crossover, cascade safety finding, measurement protocol |
| EMB-3 | `emb-verification-engineer` | 4-stage parity CI, FVP limits, Class C assumption, SOUP counts, effort estimates |
| SEC-1 | `sec-device-security-architect` | SBOM deltas, vulnerability-feed gaps, secure boot / model-update design, NPU command stream as code, E1C has no radio |
| REG-2 | `reg-pccp-specialist` | Modification matrix M1–M5b, on-target acceptance criteria, Vela freeze manifest, headroom analysis |
| CLN-1 | `cln-cardiac-electrophysiologist` | Label-set adjudication, paced head, rules R1–R5, CNN interval limits, wrist-vs-patch conflict, adjudication protocol |
| PRD-1 | `prd-systems-architect` | Decision record: 6-configuration trade-off table, elimination and precedence logic, weighted score, revisit triggers T1–T7 |
| RED-3 | `red-evidence-leakage-auditor` | Critical leakage findings (teacher overlap, CODE split, no target data), false-precision relabelling, non-negotiable scorecard, reversal criteria |

</details>

### t07: Post-market drift investigation

**Prompt** (paste after `claude --agent orchestrator`, or prefix with `@agent-orchestrator`):

```text
Post-market signal: at one partner clinic, AF notification rate rose 30% in six weeks after a phone-app update, while other clinics are flat. Investigate as a team: possible causes (population shift, BLE/data-path change, firmware/model version skew, SQI behaviour, adversarial or data-integrity issues), the analyses to run, whether this triggers complaint handling/MDR-style reporting, what the PCCP allows us to change, and the communication plan. Give a prioritized action plan with owners.
```

**Run:** 350 s · $4.02 · full transcript: [`t07-postmarket-drift.md`](../reports/sessions/2026-11-30/team/t07-postmarket-drift.md)

**Specialists the orchestrator consulted:**

| Code | Agent | Persona | Role |
|---|---|---|---|
| VAL-3 | `val-fairness-shift-analyst` | Jamal | Fairness & Domain-Shift Analyst |
| VAL-1 | `val-biostatistician` | Samuel | Biostatistician |
| EMB-2 | `emb-firmware-architect` | Sofia | Firmware Architect (RTOS/BLE/OTA) |
| SIG-3 | `sig-sqi-fusion-engineer` | Kenji | Signal-Quality & Sensor-Fusion Engineer |
| CLN-1 | `cln-cardiac-electrophysiologist` | Amara | Cardiac Electrophysiologist |
| REG-3 | `reg-quality-risk-engineer` | Yuki | Quality & Risk Management Engineer |
| REG-2 | `reg-pccp-specialist` | Marcus | PCCP & AI-Lifecycle Specialist |
| PRD-2 | `prd-clinical-product-strategist` | Daniel | Clinical Product Strategist |
| RED-2 | `red-device-pentester` | Malik | Device & Protocol Penetration Tester |
| RED-1 | `red-adversarial-ml-tester` | Zara | Adversarial-ML Red-Teamer |
| RED-3 | `red-evidence-leakage-auditor` | Ruth | Clinical-Evidence & Leakage Auditor |

<details><summary><strong>Full unified answer for t07</strong> (click to expand)</summary>

### AF notification rate up 30% at one clinic after the phone-app update: causes, analyses, reportability, PCCP scope and communications

**Bottom line:** The rise is not yet distinguishable from noise. With realistic overdispersion, one clinic over six weeks gives z≈1.7 (p≈0.08). Across about 40 monitored clinics, there is an ~87% chance that one crosses p<0.05 by chance (VAL-1, checked by RED-3). The cause has to be found by deterministic checks, not by significance tests. The leading hypotheses are all in the phone-app or data path:
- duplicate or replayed events from store-and-forward,
- one AF episode split into several notifications,
- a changed or bypassed phone-side confirm model, for example a different runtime or fp16 hardware path on the clinic's phone models,
- the update interacting with that clinic's mix of phones, OS versions or hub.

A real change in the clinic's patients and an attack are both less likely (EMB-2, RED-1, RED-2, VAL-3). The single most decisive test is to compare each device's own stored episode log with what the app and cloud delivered. Treat the clinic report as a **complaint and open a CAPA now**. Whether it must be reported to FDA or EU authorities depends on the root cause. The reporting clock may have started at the clinic's first contact, so record that date today (REG-3). The containment must **never suppress a genuine notification**, and **SQI thresholds must not be tightened** as a fix. Missing true AF ranks above false-alarm burden (CLN-1, SIG-3, EMB-2).

#### Integrated recommendation (prioritized)

**Days 0–2: contain, preserve evidence, start the formal process**
1. **Open a complaint record and a CAPA.** Record the date the clinic first contacted us; that date may start the reporting clock. Ask the clinic directly about harms: any anticoagulation started, cardioversion, ED visit, or AF that was missed after a notification. *Owner: QA/RA (REG-3).* [S98, S118] (H). The CFR and EU clause numbers are from memory (V), so counsel must verify them.
2. **Contain without suppressing anything** (EMB-2, approved through CLN-1):
   - Pause the staged rollout of the new app build fleet-wide.
   - Do not force a rollback until every phone's store-and-forward queue has been flushed and acknowledged; a premature rollback could drop buffered events.
   - On the server, tag duplicate notifications using an identity key (serial, boot_count, event_seq, or the device episode ID). Tag only; never drop. The first notification of every episode is always delivered.
   - If the confirm model is bypassed, deliver the notification marked "unconfirmed".
   - Freeze firmware/model updates to that clinic.
   - Make no threshold or SQI changes.
3. **Legal hold and chain of custody** (RED-2, REG-3):
   - Copy logs, build artifacts, the SBOM for both app versions and the clinic's phone-management inventory to write-once storage with SHA-256 hashes.
   - **Do not sync or pair returned devices before they are imaged.** Syncing flushes store-and-forward and destroys the ground truth.
   - Work from metadata first. Waveforms are PHI, so only BAA-covered clinicians review strips [S105, S130] (H/M).
4. **Interim clinical guidance to the index clinic,** framed as reinforcing the existing labeling:
   - A notification is not a diagnosis.
   - Confirm AF on a 12-lead ECG or a patch/Holter, physician-reviewed and ≥30 s, before starting anticoagulation or rhythm therapy.
   - Do not dismiss notifications.
   - Report suspected duplicates.

   *Owner: Medical Affairs + RA (CLN-1, PRD-2).* [S88] (M)
5. **Lock the statistical analysis plan before anyone is unblinded.** It must fix:
   - estimands, the model and thresholds below, and the control clinics and phone/OS strata,
   - the episode key and the rule that episodes are dated by onset, not delivery,
   - the adjudication protocol, the patch sub-study and the quarantine manifests.

   *Owner: VAL-1, audited by RED-3.* The hypothesis came from the same six weeks of data, so those weeks are descriptive only.

**Days 2–7: deterministic root-cause checks (no statistics needed)**

6. **Break the rise into its parts:** device episodes per patient-day × confirm-pass rate × notifications per unique episode × analysable hours (EMB-2, RED-1, SIG-3, VAL-3).
   - If device episodes are flat and notifications rose, the problem is in the data path.
   - Any notifications-per-unique-episode ratio above 1.00 is a defect and triggers an immediate software CAPA.
7. **Compare the two app builds' code and configuration:** acknowledgement and dedup logic, episode merging, timestamps and clock sync, BLE MTU and reassembly, notification policy, the confirm model's hash, runtime and hardware path, phone-side SQI gating, and clinic configuration history. *Owner: the mobile app engineering team (no specialist on this team covers it), with EMB-2 and SIG-3.*
8. **Cross-tabulate by version and platform:** app build × firmware/model hash × confirm-model version × phone model/OS × hub vs personal phone × hardware lot, across **all** clinics, not just this one (VAL-3, EMB-2, RED-2).
   - Check enrolled serial numbers against the device history record to catch test, demo or loaner devices (RED-2).
9. **Replay on the clinic's actual phone models:**
   - Feed reference signals ("golden vectors") through the old build, the new build and a reference CPU path.
   - Pass criteria: preprocessing matches bit for bit, and decisions agree ≥99.9% **on a set enriched with near-threshold cases**.
   - Also measure how much score mass sits near the threshold before and after the update (RED-1, tightened by RED-3).
   - Confirm the INT8 model on the sensor is bit-exact (EMB-1/EMB-3 handoff).
10. **Security checks** (RED-2):
    - Does the app or cloud accept replayed events, and are events cryptographically bound to the device?
    - Verify the app signing certificate and build hash against the release manifest.
    - Read the rollback-protection counters on returned units, under written authorization.
    - If replay is accepted or events are not device-bound, it is a vulnerability and goes to coordinated disclosure even with no sign of exploitation [S96, S97] (H).

**Days 5–14+: clinical and statistical confirmation**

11. **Blinded adjudication across four groups** (index and control clinic, before and after the update) (CLN-1, VAL-1, RED-3):
    - Two EPs plus a tie-breaker; report agreement (κ).
    - Include 10% decoy strips. Flag duplicates from metadata before blinding.
    - PPG-only episodes go in a separate stratum and never count as confirmed AF.
    - Render every strip through one cloud renderer, so the app version cannot reveal which period it came from.
    - Interim look at about **170 per group**; cap at about **650 per group**, with group-sequential stopping rules.
12. **Patch sub-study for sensitivity.** Give a concurrent ECG patch to randomly selected patients at the index and control clinics. Notification-only review cannot detect missed AF, and "other clinics flat" could hide falling sensitivity combined with rising false positives (RED-3, VAL-1, CLN-1).
13. **Main rate model** (VAL-1, reconciled by RED-3):
    - Negative-binomial mixed model with a patient random effect, using unique episodes per analysable patient-day, dated by onset.
    - Difference-in-differences against the other clinics, with "post" defined by each patient's own app-install time, plus pre-update trend checks.
    - Report rates per worn day and per analysable day.
    - Then run case-mix standardization (VAL-3), drift monitoring on SQI and score distributions (VAL-3, SIG-3), and the subgroup table with patient-level bootstrap CIs (minimum 20 patients and 200 patient-days per cell).
14. **Request clinic information** through the privacy officer, minimum necessary (CLN-1, PRD-2):
    - Enrolment counts and indications by week, and referral source.
    - Post-op, post-ablation and cardioversion cohorts, and medication changes.
    - Device and phone mix, and any new strap or electrode lots or exercise programmes.

**After root cause**

15. **Fix route depends on the cause** (REG-2):
    - **Bug fix or rollback that restores the cleared behaviour:** handled through design-change control and a documented 510(k) software-change assessment (likely a letter to file). It is not a PCCP modification.
    - **Global threshold change within the authorized range, or a global retrain:** goes through the PCCP protocol.
    - **Site-specific threshold or model, episode or notification logic, or SQI changes:** outside a typical PCCP, so a new submission or a notified-body assessment.
    - **Acceptance criteria for any fix:**
      - end-to-end replay including reconnect and duplicate cases, with notifications equal to unique device episodes (corrected by RED-3);
      - per-class and subgroup non-inferiority, a false-alarm ceiling and a coverage floor;
      - bit-exact parity and the energy envelope;
      - signed staged rollout with a tested rollback.
16. **Quarantine the incident data:** exclude this clinic's post-update data, and all four adjudication groups, from training, calibration and the locked test set. Keep it as a sealed "incident challenge set" used only for verification. Never use device outputs as labels. Cap any one site at ≤5% of a retraining batch (V threshold) and run leave-one-site-out checks (RED-1, REG-2, RED-3).
17. **Process CAPA.** The phone app is **device software under IEC 62304**, not off-the-shelf software (SOUP). Find out whether the update went through change control with end-to-end regression tests; if not, open a separate process CAPA. Re-check the Class B rationale: if ECG confirmation is not a documented risk control outside the software, the app should be Class C (REG-3).

**Reportability** (REG-3; clocks are V, so counsel must verify):

| Root cause | US reporting | EU reporting |
|---|---|---|
| Sensitivity regression, dropped or mislabeled episodes, version skew, or SQI letting bad segments through | Likely a **30-day MDR** | Likely a serious incident (15 days) |
| Duplicates or false positives only, with sensitivity and stored records verified intact | Probably not an MDR, with a documented rationale | Art. 88 trend report if statistically significant |
| Any patient harm | Report regardless of cause | Report regardless of cause |
| A real population change | Not reportable; record the rationale | Not reportable; record the rationale |

- A rollback or patch made to reduce a risk to health is a **21 CFR 806 correction**: report within 10 working days, or keep a record if it is not risk-reducing.
- In the EU, an FSCA requires notifying the authority before acting.
- The decision is made by the designated vigilance owner and the EU person responsible for regulatory compliance (PRRC), and reviewed by counsel.

**Communications** (PRD-2, corrected by RED-3):
- **Until root cause is known, say only what we have observed.** Do not say "the algorithm is fine", "it's your population", or quote any PPV figure.
- **Correction:** the "labeled PPV 0.84" figure is retracted. It comes from the Apple Heart Study [S25] (H), not from our device. Baseline PPV must be measured from the pre-update groups.
- **Sequence:**
  1. Internal incident bridge (days 0–1).
  2. Clinic clinical lead by phone, then a letter (days 1–3).
  3. Clinic IT through a secure ticket.
  4. Patients only through the clinic's own script.
  5. Interim findings with CIs around weeks 2–3.
  6. Root cause and closure through the CAPA.
- Regulators are contacted only as RA decides.
- Pause sales claims that cite PPV.
- **Escalate to a customer letter or Field Safety Notice** (RA decides) if any of these occur:
  - the cause is a software or data-path defect, or the same build runs at other sites;
  - adjudicated PPV falls below baseline − 0.10;
  - any sign of missed AF or a coverage drop;
  - any patient harm;
  - a security or integrity cause;
  - the fix falls outside the PCCP.

#### Trade-offs and conflict resolutions
| Conflict | Positions | Resolution | Precedence rule | Residual risk / owner |
|---|---|---|---|---|
| Rollback vs keep the build | REG-3: keep the prior build ready / EMB-2: no forced rollback before queues flush | Pause the rollout now. Roll back only after queues are flushed and acknowledged, and file it as an 806 correction if applicable | 1 Safety (no dropped events) | Buffered events lost; EMB-2 / app team |
| Tighten SQI to cut false positives | Tempting fix / SIG-3: AF itself lowers SQI | **Rejected.** SQI changes only with re-verified sensitivity, a count of true AF episodes newly rejected, and a PCCP/510(k) route | 1 Safety | Missed AF; SIG-3, REG-2 |
| Adjudication sample size | CLN-1/VAL-3 ~100; VAL-1 170; RED-3: closure impossible at that size | 170 per group as the interim look, up to ~650; below the closure bar the result is "indeterminate", not "closed" | 3 Evidence validity | Slow conclusion; VAL-1 |
| Duplicate threshold | VAL-1 1.02; VAL-3 1.05 | With a unique key, any ratio above 1.00 is a defect; 1.02 is the alert level | 3 | — |
| False-alarm rate-ratio threshold | VAL-1 1.25; VAL-3 1.15 | CAPA if point estimate ≥1.15 with lower bound >1; close only if upper bound <1.15; otherwise extend sampling | 3 | — |
| Before-update cohort as the key discriminator | VAL-3 / RED-3: confounded, since new enrollees only ever get the new app | Supporting analysis only | 3 | — |
| Deduplication key | VAL-1: onset time / EMB-2: (serial, boot_count, event_seq) | Use EMB-2's key; date episodes by onset with the device clock validated | 3 | Telemetry may lack the key (EMB-2 gap) |
| Baseline PPV 0.84 | PRD-2 / VAL-1 assumed it / RED-3: borrowed from another device | Measure it from the pre-update groups; retract the claim from communications | 2/3 | — |
| PCCP acceptance wording | REG-2: notifications = adjudicated count / RED-3 | Notifications = unique device episodes | 3 | — |
| Interim guidance scope | CLN-1: consider all sites / PRD-2: other sites only if not site-specific | Index clinic now. All-site labeling reminder **decided by RA within 7 days**, defaulting to yes if any data-path defect is confirmed | 1 Safety vs 6 Product | **Human decision flagged** |

#### Quantities and budgets
- Significance of the single-clinic signal under stated assumptions (200 patients × 42 days, 0.05 notifications/patient-day, NB k=0.5): z≈1.73, p≈0.08. Detecting it reliably needs ≥880 baseline episodes, or ≥1,670 with Bonferroni across 40 clinics (VAL-1).
- Chance that one of 40 clinics crosses p<0.05 by chance: ≈0.87 (VAL-1, checked by RED-3).
- PPV scenarios if baseline were 0.84: all extra notifications false gives 0.646; all true AF gives 0.877. **These are scenarios, not observations** (VAL-1, RED-3).
- PPV CI half-width: about ±0.11 at 170 per group with design effect 1.6; about ±0.05 at about 650 per group (RED-3).
- Same +30% rise with opposite PPV movement (Se 0.95, Sp 0.98, 2% prevalence): prevalence going from 2% to 3.25% raises PPV from 49% to 62%; specificity falling from 98% to 96.8% lowers PPV to 38% (VAL-1, doc 07 §2.4).
- A coverage rise from 40% to 52% alone gives ×1.30 (SIG-3).
- Phone replay agreement ≥99.9% on a near-threshold-enriched set (RED-1/RED-3). Immediate software CAPA if coverage drops ≥5 percentage points (VAL-1).

#### Unresolved dissent and open questions
- **Not yet known:** whether telemetry carries event_seq/boot_count and the device episode ID, whether per-window confirm scores are logged, whether the clinic uses a shared hub or managed phones, the scope of our actual authorized PCCP, and whether a clinic-level configuration exists.
- **The 30% figure itself is unverified:** we don't know what the clinic counted (portal events or notifications patients received).
- **Software safety class:** Class B vs C is unresolved, pending the risk-control rationale.
- **Unverified thresholds:** the PSI cut-offs, the 5% site cap and all regulatory clocks are unverified (V).
- **Possible fleet-wide flaw:** if replay acceptance is confirmed, the same flaw may be exploitable fleet-wide (RED-2).
- **Gaps in this review:** no mobile-app engineering specialist exists on the team. `reg-regulatory-strategist`, `emb-verification-engineer`, `sec-device-security-architect`, `sec-privacy-governance-officer` and `cln-alarm-safety-specialist` were named as handoffs but were not consulted in this pass.

#### Next actions
| # | Action | Owner | Depends on | Due |
|---|---|---|---|---|
| 1 | Complaint + CAPA; record the awareness date; ask the clinic about harms | REG-3 / QA-RA | — | D0 |
| 2 | Pause rollout; tag-only dedup; freeze OTA; no threshold or SQI changes | App team + EMB-2; sign-off by CLN-4 | — | D0–1 |
| 3 | Legal hold; write-once log export; do not sync returned devices | REG-3, RED-2 | — | D0–1 |
| 4 | Interim guidance letter to the index clinic | Medical Affairs, PRD-2, RA | 1 | D1–3 |
| 5 | Lock the analysis plan, thresholds and quarantine manifests | VAL-1, audited by RED-3 | — | D2 |
| 6 | Device log vs cloud comparison and decomposition | Data eng + EMB-2, VAL-3 | 3 | D2 |
| 7 | Code and configuration diff of the two app builds; version cross-tab | App team, EMB-2, SIG-3, VAL-3 | 6 | D3–6 |
| 8 | Phone-model replay; score mass near threshold; sensor bit-exact check | EMB-1, EMB-3, RED-1, TML-2 | 7 | D3–7 |
| 9 | Replay/binding/signature security checks (authorized) | RED-2, SEC-1 | 3 | D3–7 |
| 10 | Blinded adjudication + patch sub-study | CLN-1, VAL-2, SEC-2 (PHI) | 5 | D5–14+ |
| 11 | Mixed-model difference-in-differences, case-mix and subgroup analyses | VAL-1, VAL-3 | 5, 6 | D5–12 |
| 12 | MDR/806/EU vigilance determination; all-site guidance decision | REG-1 + REG-3 + counsel | 6–11 | ≤D7 provisional; final at root cause |
| 13 | Fix routing (design change vs PCCP vs submission) and acceptance testing | REG-2, EMB-3 | root cause | after D14 |
| 14 | Ongoing per-clinic × version × OS monitoring and funnel plots | VAL-1, VAL-3 | 5 | continuous |
| 15 | Consider adding a mobile-app/companion-software specialist to the team | meta-agent | — | backlog |

#### New sources (not yet in docs/10-sources.md; for a human to review)
- 21 CFR Parts 803 (803.50, 803.53), 806 (806.10, 806.20) and 820.35 (REG-3, REG-2, PRD-2, RED-2). M/V
- FDA, *Deciding When to Submit a 510(k) for a Software Change to an Existing Device* (2017). M
- FDA, *Medical Device Reporting for Manufacturers* (2016). V
- FDA, *Postmarket Management of Cybersecurity in Medical Devices* (2016). M; check whether it has been superseded.
- EU MDR 2017/745 Arts 2(64)–(65), 15, 83–89 and Annex IX §4.10; MDCG 2023-3 Rev.1; MDCG 2020-3; MDCG 2025-6; MEDDEV 2.12/1 rev.8. M/V
- EU AI Act 2024/1689 Art 3(23) and 43(4). M
- ISO/IEC 29147:2018 and 30111:2019. M
- Van Gelder IC et al., 2024 ESC AF Guidelines, *Eur Heart J* 2024;45:3314. V
- Page 1954 (CUSUM); Spiegelhalter 2005 (funnel plots); Wagner 2002 (interrupted time series); Benjamini–Hochberg 1995. M
- MCUboot documentation, https://docs.mcuboot.com. V

#### Agents consulted
- **VAL-3 `val-fairness-shift-analyst`:** decomposition, difference-in-differences, case-mix and drift tests, subgroup plan.
- **VAL-1 `val-biostatistician`:** significance and multiplicity maths, mixed-model design, adjudication sample size, decision tiers.
- **SIG-3 `sig-sqi-fusion-engineer`:** SQI and coverage hypotheses, analysed-hour decomposition, warning against tightening SQI.
- **EMB-2 `emb-firmware-architect`:** ranked data-path and version-skew failure modes, telemetry gaps, containment that never suppresses.
- **CLN-1 `cln-cardiac-electrophysiologist`:** adjudication protocol, clinical explanations, harm pathways, interim guidance.
- **REG-3 `reg-quality-risk-engineer`:** complaint and CAPA, reporting decision tree, risk-file and IEC 62304 actions, records to hold.
- **REG-2 `reg-pccp-specialist`:** which fixes fall inside or outside the PCCP, assessment of the app update, retraining guards, EU notes.
- **PRD-2 `prd-clinical-product-strategist`:** stakeholder and communication plan, escalation triggers, labeling implications.
- **RED-2 `red-device-pentester`** (challenger): security and integrity hypotheses ranked against benign causes, cybersecurity-event criteria, chain of custody.
- **RED-1 `red-adversarial-ml-tester`** (challenger): phone runtime and threshold mechanisms, replay tests, data-quarantine and poisoning drill.
- **RED-3 `red-evidence-leakage-auditor`** (wave 2): adopt-with-fixes verdict; 13 findings including the borrowed PPV, an unreachable closure rule, invisible sensitivity and leakage; reconciled thresholds and the list of items to lock before unblinding.

Not legal advice. Qualified regulatory counsel must verify all regulatory clocks and determinations before anything is filed.

</details>

<!-- LIVE-SESSIONS:END -->

## 4. Writing your own cross-disciplinary prompt

A prompt makes the team trade off, rather than just list facts, when it has:

1. **A concrete system:** MCU, sensors, leads, population, setting, intended use.
2. **At least two hard constraints that conflict:** battery vs coverage, latency vs false alarms, flash vs minority-class sensitivity, data value vs privacy.
3. **Required quantities on common axes**, so the options are comparable.
4. **An explicit instruction to decide:** pick an option, name what was relaxed, resolve by precedence and record the decision.
5. **A named challenger** for the claims you care most about.

The team's precedence order resolves what stays in conflict, from highest to lowest:

1. Patient safety
2. Regulatory/legal
3. Clinical validity of evidence
4. Security/privacy
5. Technical feasibility
6. Product value

A lower tier can override a higher one only through an explicit human risk-acceptance decision, which the orchestrator flags.
