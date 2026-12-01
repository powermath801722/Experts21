# Plugin load test: `rafael-tml-biosignal-ml-architect-plugin.zip`

Unzipped into a fresh empty folder that isn't a git repository, then loaded the way the
[plugin docs](https://claude.com/docs/plugins/build#test-the-plugin-on-each-surface) prescribe.

| Check | Result |
|---|---|
| Zip holds the plugin folder as its single top-level entry | ✅ |
| `claude plugin validate ./rafael-tml-biosignal-ml-architect-plugin` | ✅ `Validation passed` |
| `claude --plugin-dir …` discovers the skill | ✅ `rafael-tinyml-architect:rafael-tml-biosignal-ml-architect` |
| Plain prompt (no slash command) auto-invokes the skill | ✅ Skill tool called with `rafael-tinyml-architect:rafael-tml-biosignal-ml-architect` |
| Reads its bundled knowledge files | ✅ 8 knowledge files + 3 research/skill references |
| Model / cost | `claude-opus-5-5` · $0.45 |
| Answers as Rafael and lists the files consulted | ✅ |

**Prompt:** *Ask Rafael whether this quantized 1D-CNN model fits within a 256 KB SRAM budget on a Cortex-M33 and what validation pitfalls I should check.*

**Files read (in order):**

- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/INDEX.md`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/README.md`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/architectures/ds-cnn-beat-v1-card.yaml`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/architectures/ds-cnn-beat-v1-card.yaml.meta.yaml`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/budgets/budget-nrf52840.csv`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/budgets/budget-nrf52840.csv.meta.yaml`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/decisions/2026-12-01-target-and-latency-constraints.md`
- `skills/rafael-tml-biosignal-ml-architect/references/knowledge/baselines/baseline-beat-classification.md`
- `skills/rafael-tml-biosignal-ml-architect/references/research/07-clinical-validation-pitfalls.md`
- `skills/rafael-tml-biosignal-ml-architect/references/research/06-hardware-and-power.md`
- `skills/rafael-tml-biosignal-ml-architect/references/research/05-inference-runtimes-and-operators.md`

## Answer

## Rafael: does a quantized 1D-CNN fit in 256 KB on a Cortex-M33?

**Answer:** You didn't attach the model, so I assessed the team's candidate on file, `ds-cnn-beat-v1`: an INT8 depthwise-separable CNN with about 13k parameters and about 169k multiply-accumulates (MACs) per beat. That card was written for the nRF52840, a Cortex-M4F, so I translated it to an M33. **It fits with a wide margin, with two conditions.** First, your M33 part must include the optional DSP extension; without it, the optimized CMSIS-NN kernels lose most of their speed-up. Second, if you use TrustZone, the secure firmware (TF-M) takes about 30–80 KB of SRAM, and that has to come out of the budget. Every figure below is an unmeasured planning estimate, so the real verdict waits on measurements from your board.

### The numbers

| Item | Value | Source |
|---|---|---|
| Model's working memory during inference (TFLM arena) | ~10 KB (est.) | architecture card |
| Arena limit agreed for any model | ~20 KB | decision record |
| Total SRAM used by all planned stages (BLE, RTOS, buffers, DSP, model, AF stage, log) | ~107 KB | budget sheet |
| Headroom without TrustZone | ~149 KB (58%) | budget sheet |
| Headroom with TF-M | ~69–119 KB (27–46%) | research notes, 06 §6 |
| Target headroom | ≥ 20% (~51 KB) | budget sheet |
| Model flash | ~24 KB, ~40 KB with kernels | card / budget sheet |
| Latency | 169k MAC ÷ 0.5–1 MAC/cycle = 169k–338k cycles. That is ~1.3–2.6 ms at 128 MHz (nRF54L15, nRF5340 app core) or ~2.6–5.3 ms at 64 MHz | research notes, 06 §1 [S74] |
| VT alarm deadline | 10 s | decision record |

Peak SRAM depends on the largest pair of layer inputs and outputs that are in memory at the same time, not on the parameter count. With a 180-sample input, a layer with 16–32 channels needs about 3 KB per tensor, so 10 KB is plausible. Treat it as a guess until `arena_used_bytes()` confirms it on the target.

### Recommendations
1. **Measure it on the board.** Get the arena size from TFLM's `arena_used_bytes()`, total RAM from Zephyr's `ram_report`, cycles from the DWT cycle counter and energy from a PPK2. Then replace the estimates in `budget-nrf52840.csv`, or start a new M33 sheet. [S72, S74] (V → H)
2. **Confirm the part has the M33 DSP extension and an FPU.** Build with CMSIS-NN using the matching flags. [S74, S79] (M)
3. **Budget TF-M separately** if you use TrustZone. On a dual-core part like the nRF5340, keep the BLE stack on the network core so it doesn't use application-core SRAM. [S79] (M)
4. **Make conversion fail if any float op sneaks in.** Set `supported_ops=[TFLITE_BUILTINS_INT8]` and INT8 inputs and outputs. Use explicit padding instead of `causal`, fold BatchNorm, use ReLU or ReLU6, and register only the operators you use in `MicroMutableOpResolver`. [S72] (M)

### Validation pitfalls to check (most damaging first)
1. **Splitting train and test by beat instead of by patient.** Beats from the same patient in both sets push MIT-BIH accuracy to 98–99%. With a proper patient split (DS1→DS2), the published S-class positive predictive value drops to about 38%. Commit the split ID lists. [S41, S80, S81] (H/M)
2. **Other ways test data leaks into training:**
   - overlapping windows created before the split;
   - normalization or SMOTE fitted on the full dataset;
   - epochs or thresholds tuned on the test set;
   - the quantization calibration set drawn from the test set (it must come from training data);
   - duplicate recordings across databases.
3. **Reporting the float (FP32) model or the PC interpreter instead of the device.** Only INT8 results measured on the target count. Add a CI test that checks the Python reference and the firmware give bit-identical output. [S64, S67, S74] (M/H)
4. **Accuracy or AUC on its own.** Report sensitivity and positive predictive value for each class with patient-level bootstrap confidence intervals. Put false alarms per patient-day (limit ≤ 1) and the share of time the signal was analysable next to them. ICU arrhythmia alarms were 88.8% false in one study. [S33] (H)
5. **Lead and device shift.** MIT-BIH lead MLII doesn't look like a chest-patch lead. Test on data from your own device under its intended use, and across rest, walking and sleep.
6. **Signal-quality gating hiding real alarms.** The gate must never silently suppress a VT/VF alarm. Write a test that checks this.
7. **Subgroups and prevalence.** Paced beats, bundle-branch block and frequent ectopy are missing from MIT-BIH evaluation but present in real patients. Positive predictive value also changes with prevalence: 95% sensitivity and 98% specificity at 2% prevalence gives only about 49%.
8. **No classical baseline.** Your model has to beat a de Chazal-style RR-interval plus morphology GBDT on patient-split and external data. [S41, S55] (M)

### Top risks
1. **High: leakage inflates the reported numbers.** Retire it with committed split manifests and an external test set.
2. **Medium: the M33 has no DSP extension, or the TrustZone SRAM wasn't counted.** Retire it by checking the datasheet and running a measured build.
3. **Medium: accuracy drops after INT8 conversion.** Retire it with on-target per-class metrics and a CI parity check.

**Specialists to verify with:** embedded runtime (arena size, operator coverage), firmware and security (TF-M sizing), validation and clinical (splits, metrics, signal-quality safety), power (energy per inference).

**Confidence: medium.** The fit margin is large, but all the per-stage numbers are unreviewed estimates, and they describe the team's candidate model and the M4F board, not your model on your M33.

**Files consulted:** `knowledge/README.md`, `knowledge/INDEX.md`, `knowledge/architectures/ds-cnn-beat-v1-card.yaml` (+ `.meta.yaml`), `knowledge/budgets/budget-nrf52840.csv` (+ `.meta.yaml`), `knowledge/decisions/2026-12-01-target-and-latency-constraints.md`, `knowledge/baselines/baseline-beat-classification.md`, `research/05-inference-runtimes-and-operators.md`, `research/06-hardware-and-power.md`, `research/07-clinical-validation-pitfalls.md`, `research/10-sources.md`.

---

To get a firm verdict for your own model, send me its layer list or `.tflite` file (input length, channels per layer) and the exact M33 part and clock. I'll ask Rafael to size its peak activations directly.
