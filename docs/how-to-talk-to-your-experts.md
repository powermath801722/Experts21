# How to Talk to Your Experts

A practical guide to querying the 32-agent TinyML clinical-biosignal team: one specialist, one skill, or the whole team through the orchestrator. It ends with five high-leverage prompts built to force cross-disciplinary trade-offs.

> **Background:** the architecture, wiring and rules are in [`CLAUDE.md`](../CLAUDE.md). The roster and skill matrix are in [`expert-roster.md`](expert-roster.md), and the research the agents rely on is `docs/01`–`10`.

---

## 1. Exact syntax

### 1.1 Ask one specialist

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
- **Team:** `orchestrator`, `meta-agent`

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

## 3. Writing your own cross-disciplinary prompt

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
