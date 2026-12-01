# Skill export test: `rafael-tml-biosignal-ml-architect.zip`

Unzipped into a fresh temporary directory, outside any repository: `/tmp/skill-clean-3g4di4k5`.

| Check | Result | Detail |
|---|---|---|
| Zip has exactly one top-level folder | ✅ pass | rafael-tml-biosignal-ml-architect |
| No absolute or parent-relative paths in zip | ✅ pass | none |
| SKILL.md starts with YAML frontmatter | ✅ pass |  |
| Frontmatter uses only Agent Skills spec fields | ✅ pass | compatibility, description, license, metadata, name |
| name: lowercase-hyphenated, ≤64 chars, matches folder | ✅ pass | rafael-tml-biosignal-ml-architect |
| name avoids reserved words (anthropic, claude) | ✅ pass |  |
| description present, ≤1,024 chars, no angle brackets | ✅ pass | 516 chars |
| compatibility ≤500 chars | ✅ pass | 93 chars |
| SKILL.md under 500 lines | ✅ pass | 118 lines |
| All 22 relative links in SKILL.md resolve | ✅ pass | all resolve |
| Package size reasonable (<8 MB) | ✅ pass | 124 kB unzipped, 65 kB zipped |
| Claude Code discovers the skill in a clean directory | ✅ pass | cwd=/tmp/skill-clean-3g4di4k5/workspace (no repo, no CLAUDE.md) |
| Clean directory is outside any git repository | ✅ pass |  |
| Live: run succeeded | ✅ pass | $0.45, models claude-opus-5-5 |
| Live: plain-language prompt triggered the skill (Skill tool call) | ✅ pass | auto-invoked from its description |
| Live: read its bundled knowledge files | ✅ pass | 7 reads under references/knowledge/ |
| Live: answer lists files consulted | ✅ pass |  |
| Live: answers as the persona (Rafael) or in its voice | ✅ pass |  |

**Overall: PASS**

## Live invocation

Prompt (sent verbatim): `Ask Rafael whether this quantized 1D-CNN model fits within a 256 KB SRAM budget on a Cortex-M33 and what validation pitfalls I should check.`

Files it read:

- `**/*`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/README.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/INDEX.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/architectures/ds-cnn-beat-v1-card.yaml`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/budgets/budget-nrf52840.csv`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/decisions/2026-12-01-target-and-latency-constraints.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/baselines/baseline-beat-classification.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/skills/mcu-aware-architecture.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/skills/tflm-deployment.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/research/07-clinical-validation-pitfalls.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/research/06-hardware-and-power.md`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/research/05-inference-runtimes-and-operators.md`
- `\b(S41|S55|S59|S74|S88|S119|S62)\b`
- `.claude/skills/rafael-tml-biosignal-ml-architect/references/knowledge/architectures/ds-cnn-beat-v1-card.yaml.meta.yaml`
- `(?i)quantiz|PTQ|QAT|calibration`

### Answer

I'm writing up Rafael's answer now.

## TinyML & Edge Biosignal Architect: report

**Answer:** Your message didn't include a model, and the workspace has none. So I assessed the team's only candidate, `ds-cnn-beat-v1`: an INT8 DS-CNN with about 13k parameters and about 169k MACs per beat. **Verdict: fits with changes.** Its working memory for activations (the "arena") should need about 10 kB. Against the 256 kB of SRAM, the current budget sheet leaves about 149 kB (58%) free. On a Cortex-M33 that runs TrustZone, the secure partition (TF-M) takes another 30–80 kB, which still leaves about 69–119 kB. Three things stop it being a clean "fits":
- The architecture card and budget sheet are written for an nRF52840 (Cortex-M4F), not an M33.
- Every number is an unverified estimate (V).
- The project's decision record caps the arena at about 20 kB, and that cap must be confirmed by measurement on the device.

**Recommendations:**
1. **Measure, don't estimate.** Read `arena_used_bytes()` with `RecordingMicroAllocator` on the M33 and confirm it is ≤ 20 kB. The decision record caps it there, which is stricter than the general "≤ ~100 kB on 256 kB parts" rule, and the decision record governs. [V, decision record; H, research 05 §3]
2. **Count the SRAM the M33 adds.** Add a TF-M / secure-partition row (30–80 kB) to the budget sheet, plus any extra DMA buffers. Then check that free headroom stays ≥ 20%. [H, research 06 §6]
3. **Confirm the M33 has the DSP extension.** Without it, CMSIS-NN can't use its fast SMLAD multiply-accumulate path and runs well below "about M4 speed". Measure latency with the DWT cycle counter at the production clock. [H, research 06 §1]
4. **Make the integer pipeline strict.** Convert with `TFLITE_BUILTINS_INT8` and int8 input/output types, and check in Netron that there are no QUANTIZE/DEQUANTIZE islands. Keep the resolver to exactly the six ops on the card (CONV_2D, DEPTHWISE_CONV_2D, FULLY_CONNECTED, ADD, MEAN, RESHAPE), plus PAD if you use causal padding. [H, research 05 §2; S74]
5. **Re-target the knowledge files.** Create an M33 copy of the budget sheet and architecture card (for example for the nRF54L15 or nRF5340) and get them reviewed so they move from V to H.

**Quantities & assumptions:**
- **SRAM allocated (budget sheet):**

  | Item | SRAM |
  |---|---|
  | MCUboot | 8 kB |
  | BLE | 24 kB |
  | RTOS + application | 40 kB |
  | ECG ring buffer | 5 kB |
  | DSP / SQI | 6 kB |
  | Beat classifier | 16 kB |
  | AF / GBDT stage | 4 kB |
  | Log | 4 kB |
  | **Total** | **107 kB of 256 kB → 149 kB free** |

- **Peak arena:** 10 kB by the card's estimate, against 16 kB in the budget sheet. That's a mismatch to reconcile when you measure.
- **Flash:** about 24 kB for the model (card), against 40 kB in the budget sheet. Comfortable.
- **Latency:** 169k MAC ÷ 0.5–1 MAC/cycle gives 169k–338k cycles. That's 2.6–5.3 ms at 64 MHz, or 1.3–2.6 ms at 128 MHz (nRF54L15 / nRF5340 app core). This assumes the DSP extension is present. The budget allows 7.5 ms per beat and 10 s for a VT alarm.
- **Status:** the card, budget sheet and decision record are V, and the baselines file is M. So the verdict rests on unverified planning estimates.

**Cross-discipline impacts:**
- **Firmware/security:** TrustZone splits SRAM, so you have to decide whether the arena sits in the secure or non-secure partition.
- **Power:** a faster M33 clock lets the chip finish sooner and get back to sleep, but energy per inference has to be re-measured.
- **Regulatory:** any change to the target MCU, the calibration set or the AFE gain is a change to the model's input. Each needs its own PCCP entry with acceptance criteria set in advance.

**Validation pitfalls to check (top risks first):**
1. **Patient overlap between train and test (High).** If beats from the same patient appear on both sides of the split, accuracy looks like 98–99%. Under the de Chazal DS1→DS2 split, which keeps patients separate, S-beat +P can collapse to about 38%. Retire it by committing the split's patient ID lists and including their hash in every report. [H, S41; research 07 §1.1]
2. **A bad quantization calibration set (High).** If the calibration set is clean sinus rhythm only, activation ranges come out too narrow. Large V beats then saturate and V/F sensitivity drops. Draw the calibration set from training patients only, never test patients, and include every class and noise level. If any class's sensitivity drops by more than 1 percentage point after quantization, switch to QAT. [H, research 04 §2.1; research 07 §1.2]
3. **Reporting FP32 or desktop numbers (High).** Only the INT8 metrics measured on the device count. Add a CI test that checks the Python reference and the firmware give bit-identical outputs, with TFLM and CMSIS-NN versions pinned. [H, S74; research 05 §4]
4. **Smaller leakage paths (Medium).** Overlapping windows split after windowing, normalization or SMOTE fitted on the full dataset, thresholds tuned on the test set, and duplicate records across databases.
5. **Domain shift (Medium).** MIT-BIH's MLII lead is not the same signal as a chest-patch lead. Test on data from the target device across rest, activity and sleep, and include paced and bundle-branch-block patients.
6. **Incomplete reporting (Medium).** Reports need sensitivity and +P per class, with confidence intervals bootstrapped by patient (beats from one patient aren't independent). Put false alarms per patient-day (limit ≤ 1 false VT alarm) and analysable coverage next to sensitivity. Remember that PPV depends on prevalence.
7. **Signal-quality gating hiding VT/VF (High, safety).** Test specifically that gating never silently suppresses a VT/VF alarm.
8. **No baseline comparison (Medium).** The model must beat a de Chazal-style feature + GBDT baseline on the same patient-separated split and on an external dataset. [M, S41, S55]

**Verify with specialists:**
- **Embedded runtime:** measured arena size, DSP extension present, op audit.
- **Firmware/security:** TF-M SRAM footprint.
- **Validation:** split manifests, calibration-set provenance.
- **Clinical:** adjudicated reference labels.
- **Regulatory:** PCCP entry for the MCU change.

**Files consulted:**
- `references/knowledge/README.md`
- `references/knowledge/INDEX.md`
- `references/knowledge/architectures/ds-cnn-beat-v1-card.yaml` and its `.meta.yaml`
- `references/knowledge/budgets/budget-nrf52840.csv`
- `references/knowledge/decisions/2026-12-01-target-and-latency-constraints.md`
- `references/knowledge/baselines/baseline-beat-classification.md`
- `references/skills/mcu-aware-architecture.md`
- `references/skills/tflm-deployment.md`
- `references/research/04-model-compression-quantization.md` (searched)
- `references/research/05-inference-runtimes-and-operators.md`
- `references/research/06-hardware-and-power.md`
- `references/research/07-clinical-validation-pitfalls.md`
- `references/research/10-sources.md` (searched)

**Confidence:** Medium-low. The margins are large, but all the model and budget numbers are unverified estimates made for an M4F part. I also don't know which M33 part you're using, whether TrustZone is on, or whether the model I assessed is actually yours.

---

If you send your model (the `.tflite` file, or its layer list with input length and channel counts) and the M33 part number, Rafael can size its peak SRAM layer by layer instead of using the team's draft model.


---

**Final package re-check:** after this live run, the zip was rebuilt once more. The only change was one corrected link line in the bundled copy of `docs/README.md` (`references/research/README.md`). The zero-cost package and discovery checks were re-run on the final zip: **PASS**.
