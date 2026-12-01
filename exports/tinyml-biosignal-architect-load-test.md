# Skill export test: `tinyml-biosignal-architect.zip`

Unzipped into a fresh temporary directory, outside any repository: `/tmp/skill-clean-0yjmifr1`.

| Check | Result | Detail |
|---|---|---|
| Zip has exactly one top-level folder | ✅ pass | tinyml-biosignal-architect |
| No absolute or parent-relative paths in zip | ✅ pass | none |
| SKILL.md starts with YAML frontmatter | ✅ pass |  |
| Frontmatter uses only Agent Skills spec fields | ✅ pass | compatibility, description, license, metadata, name |
| name: lowercase-hyphenated, ≤64 chars, matches folder | ✅ pass | tinyml-biosignal-architect |
| name avoids reserved words (anthropic, claude) | ✅ pass |  |
| description present, ≤1,024 chars, no angle brackets | ✅ pass | 483 chars |
| compatibility ≤500 chars | ✅ pass | 93 chars |
| SKILL.md under 500 lines | ✅ pass | 117 lines |
| All 22 relative links in SKILL.md resolve | ✅ pass | all resolve |
| Package size reasonable (<8 MB) | ✅ pass | 124 kB unzipped, 64 kB zipped |
| Claude Code discovers the skill in a clean directory | ✅ pass | cwd=/tmp/skill-clean-0yjmifr1/workspace (no repo, no CLAUDE.md) |
| Clean directory is outside any git repository | ✅ pass |  |
| Live: run succeeded | ✅ pass | $0.73, models claude-opus-5-5 |
| Live: read its bundled knowledge files | ✅ pass | 8 reads under references/knowledge/ |
| Live: answer lists files consulted | ✅ pass |  |
| Live: answers as the persona (Rafael) or in its voice | ✅ pass |  |

**Overall: PASS**

## Live invocation

Prompt: `/tinyml-biosignal-architect Does a quantized INT8 1D-CNN beat classifier with real-time signal-quality gating fit our target MCU's memory and latency budget? Give the verdict, the top three risks and the exact files you consulted.`

Files it read:

- `**/*`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/README.md`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/INDEX.md`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/budgets/budget-nrf52840.csv`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/budgets/budget-nrf52840.csv.meta.yaml`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/architectures/ds-cnn-beat-v1-card.yaml`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/architectures/ds-cnn-beat-v1-card.yaml.meta.yaml`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/baselines/baseline-beat-classification.md`
- `.claude/skills/tinyml-biosignal-architect/references/knowledge/decisions/2026-12-01-target-and-latency-constraints.md`
- `.claude/skills/tinyml-biosignal-architect/references/research/README.md`
- `.claude/skills/tinyml-biosignal-architect/references/research/05-inference-runtimes-and-operators.md`
- `.claude/skills/tinyml-biosignal-architect/references/research/06-hardware-and-power.md`
- `.claude/skills/tinyml-biosignal-architect/references/skills/mcu-aware-architecture.md`
- `.claude/skills/tinyml-biosignal-architect/references/research/02-signal-processing-pipelines.md`
- `.claude/skills/tinyml-biosignal-architect/references/research/03-model-architectures-and-tasks.md`
- `.claude/skills/tinyml-biosignal-architect/references/research/04-model-compression-quantization.md`
- `.claude/skills/tinyml-biosignal-architect/references/skills/tflm-deployment.md`
- `S(41|55|59|62|72|74|79|88|119|30|31)\b|Cuevas|Pan|Clifford|Li, Mark|MCUNet|TFLite|CMSIS`

### Answer

## TinyML & Edge Biosignal Architect: report

**Answer:** **The design fits, with small changes.** The candidate INT8 DS-CNN beat classifier (`ds-cnn-beat-v1`) uses about 10 kB of working memory for its activations. The project's limit is about 20 kB, so that is 2× margin. Total SRAM is about 107 of 256 kB, leaving 149 kB (58%) free. Compute takes about 3–7.5 ms per beat against a 10 s VT alarm budget, so compute time does not limit alarm speed. The tight resource is **flash**: only 204 kB is free, which is 19.9% against a target of at least 20%, and every kB added to the application costs 2 kB because of the two OTA slots. Every per-stage number in the knowledge files is a planning estimate (status V), not a measurement. So the verdict is provisional until it is measured on the target.

**Recommendations:**
1. **Win back flash headroom now.** For example, shrink the 96 kB flash log or trim the BLE and RTOS footprint so headroom is ≥ 20%. Treat each kB of application growth as 2 kB. Source: `budget-nrf52840.csv` (V); [S79] (M).
2. **Keep the arena limit at 20 kB, not the research figure of about 100 kB for this part.** The project decision record is stricter and project-specific, so it wins over research 06 §6. The card's 10 kB estimate is plausible, and early stride-2 downsampling should bring it down to about 2–4 kB. Source: decision record (V); [S62] (M).
3. **Use QAT, not PTQ, for the production model.** At 13k parameters the model is below the roughly 20k size where post-training quantization is usually safe. Calibrate on data that covers every class and noise level, and fall back to QAT if any class's sensitivity drops by more than 1 percentage point. Source: research 04 §2 and §5; [S56] (H).
4. **Complete the operator list.** Conv1D usually converts to `EXPAND_DIMS` + `CONV_2D`. Causal padding needs an explicit `PAD`, and an on-device softmax needs `SOFTMAX`. Convert with int8 built-in ops only so the conversion fails loudly, and list exactly the needed ops in `MicroMutableOpResolver`. Source: research 05 §2; [S72] (M), [S74] (H repo).
5. **Make the quality gate safe for VT/VF by design.** A failed quality check should mean "unanalysable", which routes to a VT/VF detector that does not depend on SQI or raises a visible technical alarm. It must never drop data silently. Source: decision record; [S44] (M), [S43] (H), [S119] (H).
6. **Build the GBDT baseline the CNN must beat.** It should use RR and morphology features, which is de Chazal-style. Inter-patient DS1→DS2 targets: S Se above ≈76%, S +P above ≈38%, V Se above ≈78%, and approach Farag's S 85.3% / V 96.3%, with INT8 measured on target and patient-level bootstrap confidence intervals. Source: `baseline-beat-classification.md` (M); [S41], [S55] (H).

**Quantities & assumptions:**

| Item | Value | Source / derivation |
|---|---|---|
| Target | nRF52840, Cortex-M4F at 64 MHz, 256 kB SRAM, 1 MB flash | Decision record; [S79] |
| SRAM used | 8 + 24 + 40 + 5 + 6 + 16 + 4 + 4 = **107 kB**, so 149 kB (58%) free | Budget CSV. The 8 kB for MCUboot is conservative, since the bootloader's RAM is normally reclaimed at runtime |
| Flash used | 48 + 338 (OTA slot B) + 160 + 120 + 6 + 40 + 12 + 96 = **820 kB**, so 204 kB (**19.9%**) free | Budget CSV. Slot B (338 kB) equals the application image |
| Model | 13k params, 169k MACs per beat, 180-sample int8 window plus 8 auxiliary RR features | Architecture card (V) |
| Peak activation SRAM | Card estimate 10 kB, budget row 16 kB including kernel scratch, limit about 20 kB | Card, CSV, decision record. My own check: 180 samples × 16 channels at full rate ≈ 2.9 kB per tensor; adding 32 channels at full rate gives a live pair of about 8.6 kB. Stride 2 early gives about 2–4 kB |
| Flash for model | About 13 kB of INT8 weights, 24 kB with the graph, 40 kB with runtime and kernels | Card, CSV; TFLM core is about 16 kB [S72] |
| Latency | 169k MACs ÷ (0.5–1 MAC/cycle) = 169–338k cycles = **2.6–5.3 ms** plus interpreter overhead. Card says 5 ms (range 3–7.5), budget says 7.5 ms | Research 04 §6, 06 §1 (M) |
| CPU duty in the worst case | At 300 bpm (5 beats/s): 5 × 7.5 ms = 3.75% | Derived |
| Energy per beat | 7.5 ms × about 3.5 mA × 3 V ≈ **79 µJ**, which matches the 80 µJ budget row. At 1.2 beats/s that is about 32 µA average | Research 06 §5 |
| Cost of DSP, R-peak and SQI | 0.05 ms per sample × 250 Hz = 12.5 ms/s, or about 3,200 cycles per sample, about 44 µA. **That is more than the CNN.** Research suggests about 50 cycles per sample for DSP plus R-peak, so this row is likely pessimistic or the SQI code needs work | CSV row; research 06 §5 |
| Battery | Research's worked example gives about 90–110 µA in total, which is about 90 days ideal on a 220 mAh cell. That leaves a large margin over 7 days, but the patch cell's capacity is **not** given in the knowledge files | Research 06 §5 (M, assumed cell) |
| AF / rhythm stage | GBDT: 12 kB flash, 4 kB SRAM, 1 ms | CSV |

Knowledge file status: the budget, architecture card and decision record are **V**; the baselines file is **M**. Research 06 says the arena can be about 100 kB on this part, while the project decision record caps it at about 20 kB. I followed the decision record.

**Cross-discipline impacts:**
- **DSP:** the SQI stage is now the largest energy item, and its window length sets how quickly a VT alarm can fire. A 10 s bSQI window alone could use up the whole 10 s alarm budget.
- **Firmware:** with A/B OTA slots, every application kB costs 2 kB of flash, and every op added to the resolver grows the image and the list of off-the-shelf (SOUP) software to manage.
- **Power:** the CNN is cheap. Battery life depends on the radio and the SQI implementation.
- **Validation and regulatory:** QAT makes the calibration set and the quantization recipe into locked design inputs under the change-control plan (PCCP). Coverage, meaning the share of time that passes the quality gate, has to be reported.
- **Security:** pin the versions of TFLM, CMSIS-NN, Zephyr, the BLE stack and MCUboot in the SBOM.

**Risks:**
1. **High, clinical: the SQI gate suppresses VT/VF.** VF has no distinct QRS complexes, so a two-detector agreement check (bSQI) fails, kurtosis drops, and template correlation fails on wide V beats. A simple gate rejects exactly the rhythms that matter most.
   - *Retire by:* designing the safe routing path in Recommendation 5.
   - *Test:* run every VT/VF episode with electrode-motion noise (NSTDB em) across a range of signal-to-noise ratios. Accept only if **0** episodes are suppressed and alarm latency stays ≤ 10 s from onset, including the SQI window, the 450 ms post-R window and the episode logic.
   - *Owner:* DSP and clinical validation.
2. **High, clinical/technical: INT8 loses sensitivity on minority classes and the CNN fails to beat the GBDT baseline.** Large V and F beats get clipped if the calibration set is mostly clean sinus rhythm. A 13k-parameter model is in the size range where post-training quantization tends to lose accuracy.
   - *Retire by:* QAT with a calibration set covering every class and noise level.
   - *Test:* compare per-class FP32 and on-target INT8 results on DS2 plus an external database, with patient-level bootstrap confidence intervals, alongside false alarms per patient-day (≤ 1 false VT alarm per day) and coverage.
   - *Owner:* compression and validation.
3. **Medium, technical: the budget is unmeasured and the flash margin is already below target.** All per-stage rows are V, flash headroom is at 19.9%, the op list is probably incomplete, and the SQI cost estimate looks off by about 60×.
   - *Retire by:* building the real image and measuring it with Zephyr `rom_report`/`ram_report`, TFLM `arena_used_bytes()`, the DWT cycle counter and a PPK2 current meter. Then replace the CSV rows and add flash, RAM and latency limits as CI checks.
   - *Owner:* embedded runtime and firmware.
- **Others:**
  - Medium: DSP or NN output differs between the Python reference and the firmware. Enforce a golden-vector check in CI.
  - Medium: the BLE stack uses more RAM than the 24 kB budgeted. Research gives 20–50 kB, and the 149 kB headroom absorbs that.

**Verify with specialists:**
- **DSP:** SQI cycle cost and the length of the gating window.
- **Embedded runtime:** the op list, the arena measurement and bit-exact checks.
- **Firmware and power:** the flash map, the OTA layout and the capacity of the patch cell.
- **Clinical:** VT/VF safety of the gate and episode logic.
- **Validation:** inter-patient split manifests and the baseline comparison.
- **Regulatory:** the change-control (PCCP) entries for QAT and calibration changes.
- **Security:** SBOM pinning.

**Files consulted** (all under `/tmp/skill-clean-0yjmifr1/workspace/.claude/skills/tinyml-biosignal-architect/references/`):
- `knowledge/README.md`
- `knowledge/INDEX.md`
- `knowledge/budgets/budget-nrf52840.csv`
- `knowledge/budgets/budget-nrf52840.csv.meta.yaml`
- `knowledge/architectures/ds-cnn-beat-v1-card.yaml`
- `knowledge/architectures/ds-cnn-beat-v1-card.yaml.meta.yaml`
- `knowledge/baselines/baseline-beat-classification.md`
- `knowledge/decisions/2026-12-01-target-and-latency-constraints.md`
- `research/README.md`
- `research/02-signal-processing-pipelines.md`
- `research/03-model-architectures-and-tasks.md`
- `research/04-model-compression-quantization.md`
- `research/05-inference-runtimes-and-operators.md`
- `research/06-hardware-and-power.md`
- `research/10-sources.md` (searched for the source IDs only, not read in full)
- `skills/mcu-aware-architecture.md`
- `skills/tflm-deployment.md`

I did not read `research/07-clinical-validation-pitfalls.md` or the other skill files. Points about VF signal behaviour and VT/VF test databases come from my general knowledge, not those files.

**Confidence:** **Medium.** The arithmetic is consistent across the budget sheet, the architecture card and the research, and the margins on SRAM, latency and energy are wide. But every per-stage number is an unmeasured estimate, flash is right at its limit, and how the quality gate behaves on VT/VF is untested.

