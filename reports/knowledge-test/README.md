# Task 4: does the TinyML & Edge Biosignal Architect read its knowledge folder?

**Agent:** `tml-biosignal-ml-architect` (TML-1, persona Rafael, brain `opus`)
**Knowledge uploaded by the user** (commit `d29c723`, via GitHub *Upload files*) into `knowledge/tml-biosignal-ml-architect/`:

| Folder | Files |
|---|---|
| `budgets/` | `budget-nrf52840.csv`, `budget-nrf52840.csv.meta.yaml` |
| `architectures/` | `ds-cnn-beat-v1-card.yaml`, `ds-cnn-beat-v1-card.yaml.meta.yaml` |
| `baselines/` | `baseline-beat-classification.md` |
| `decisions/` | `2026-12-01-target-and-latency-constraints.md` |

**Prompt** (identical for both runs, [`prompt.txt`](prompt.txt)), sent as `claude -p --agent tml-biosignal-ml-architect` with read-only tools:

> Using the new documents in your knowledge folder and the docs/ research, evaluate whether our target MCU memory and latency budget supports a quantized 1D-CNN/ResNet-style arrhythmia classifier with real-time signal quality gating, identify the top three technical bottlenecks or risks to resolve first, and list the exact files you consulted.

In a Claude Code session the same question is `@agent-tml-biosignal-ml-architect <prompt>`.

| Run | Knowledge state | Answer | Verification (from the agent's own tool calls) |
|---|---|---|---|
| 1 | Files uploaded, `INDEX.md` empty (as uploaded) | [run1-unindexed-answer.md](run1-unindexed-answer.md) | [run1-unindexed-check.md](run1-unindexed-check.md): **PASS** |
| 2 | Same files + `INDEX.md` rows (commit `341eae9`) | [run2-indexed-answer.md](run2-indexed-answer.md) | [run2-indexed-check.md](run2-indexed-check.md): **PASS** |

Verification is `scripts/team/check_knowledge_use.py`. It reads the stream-json transcript and checks what the agent actually opened, not what it says it opened.

## Proof that the agent read its knowledge folder

| Check | Run 1 (unindexed) | Run 2 (indexed) |
|---|---|---|
| Model that served the run | `claude-opus-5-5` ✅ | `claude-opus-5-5` ✅ |
| First tool call | `Glob knowledge/tml-biosignal-ml-architect/**` ✅ | same ✅ |
| Knowledge read before `docs/` research | ✅ (but glanced at `docs/README.md` 2nd) | ✅ all 9 knowledge reads (calls 1–9) before any `docs/` read |
| Opened README + INDEX | ✅ | ✅ |
| Opened every uploaded file | 6/6 ✅ | 6/6 ✅ |
| Answer lists every file it used | 6/6 ✅ | 6/6 ✅ |
| Claimed a file it never opened | none ✅ | none ✅ |
| Treatment of index status | All 6 flagged **unindexed → V**, including the baseline file whose front matter says M | Used the **indexed** statuses: baselines **M**, the rest **V**. Also flagged leftover `owner: <your name>` / EDIT markers as a curation gap |
| Persona voice (Rafael: budgets, cascades, beat-the-baseline) | ✅ | ✅ |
| Cost / time | $0.70 / 99 s | $0.82 / 128 s |

## How the answers compare

| | Run 1 (unindexed) | Run 2 (indexed) |
|---|---|---|
| **Verdict** | Yes on paper for a small residual DS-CNN (~13k params, ~169k MAC/beat, INT8) + rule SQI + GBDT rhythm. SRAM and per-beat latency have ample headroom. **Flash is the binding constraint.** A teacher-class ResNet doesn't fit | Same verdict: memory and compute fit easily, including a small residual ("ResNet-style") DS-CNN. The binding constraints are **VT alarm latency, INT8 input headroom and flash**. A Hannun/Ribeiro-class ResNet is teacher-only. Explicitly a **conditional, not measured** verdict |
| **SRAM** | 107 / 256 kB committed → 58% headroom | Same arithmetic. Adds that MCUboot RAM is reclaimed at runtime |
| **Flash** | 820 / 1024 kB → **19.9%, below the sheet's own ≥20% target**. Runtime likely under-counted (t01 says 30–65 kB vs ~16 kB implied) | Same finding, quantified further: real runtime size would drop headroom to **17.2%–10.4%** once doubled for OTA |
| **Latency** | Worked VT chain ≈ 9–10 s, "only just fits"; cap the arbiter defer and BLE | A decomposed table ≈ 5.2–8.5 s **excluding** SQI wait. A 10-s block bSQI would push it to ~15 s and **fail**. Needs ≤2–3 s SQI look-back and BLE ≤1 s on alarm |
| **New catches** | 20 kB arena cap looks inherited from the nRF52832 work | Same, plus a **64× DSP-cycle discrepancy**: the sheet's 0.05 ms/sample ≈ 3,200 cycles vs docs/06's ~50 cycles. Also gives a residual DS-CNN sizing (~6–7k params, ~227k MAC, ~8–10 kB arena) and a battery check |
| **Top 3 risks** | 1. Flash headroom < 20% (High, technical) · 2. SQI gating that waits or vetoes can miss or delay VT (High, clinical) · 3. INT8 clipping at VT onset (High, clinical) | 1. **VT alarm-latency chain undefined** (High, safety) · 2. INT8 clipping + quantization sensitivity loss (High) · 3. Flash headroom < 20% (Medium-high) |
| **Confidence** | Medium (structure) / low (absolute numbers) | Medium (structure) / low (absolute numbers) |

**What the comparison shows:**

1. **The agent reads its knowledge folder first in both cases,** opens every uploaded file, and lists exactly the files it used. That holds whether or not the files are indexed.
2. **Indexing changes how much it trusts each file, as designed.** Unindexed, it refused to rely on any upload beyond status V, even the baseline file that claimed M. Indexed, it honoured the curated statuses and pointed out the remaining curation gaps (placeholder owners, EDIT markers).
3. **Both runs reach the same structural verdict and the same three risks.** Run 2 ranks the **safety** risk (VT alarm latency) first, consistent with the team's precedence order, and digs further (latency decomposition, DSP-cycle discrepancy).
4. **Run 2's extra depth can't be attributed to indexing alone,** because each condition ran once and model output varies between runs. The trust-status behaviour (point 2) *is* attributable to indexing, because it follows the INDEX contents exactly.

**Defects the agent found in the uploaded documents** (all genuine):

- The flash headroom row is 19.92%, below the sheet's own ≥ 20% target.
- The 40 kB "model + kernels" row is too small for TFLM + CMSIS-NN.
- The DSP/SQI 0.05 ms per sample is ~64× the corpus estimate.
- The 20 kB arena cap was carried over from a 64 kB-RAM part.

Fix these documents (and replace estimates with measurements) to get a firmer verdict.

## Re-running or testing another agent

1. Upload documents to `knowledge/<agent>/<type-folder>/` (links in [docs/agent-directory.md](../../docs/agent-directory.md)) and add `INDEX.md` rows.
2. Pull `main`.
3. Run the agent and verify it:

```bash
claude -p "<question>" --agent <agent> --output-format stream-json --verbose --permission-mode dontAsk --allowedTools "Read,Grep,Glob" > run.stream.jsonl
```

```bash
python3 scripts/team/check_knowledge_use.py run.stream.jsonl <agent> --out run-check.md
```

If an answer is off (wrong file, ignored document, wrong tone), tell Claude what you expected and ask it to fix that agent. Fixes go through `scripts/team/spec.py` → `build.py` → `validate.py`, or through the `meta-agent`.
