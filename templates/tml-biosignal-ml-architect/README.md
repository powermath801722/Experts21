# Starter pack: teach the TinyML & Edge Biosignal Architect (Rafael)

Four ready-to-edit documents, one per knowledge type folder, in priority order. GitHub's upload page only accepts files **from your computer**; you can't drag files from GitHub itself. So: **download → edit on your computer → upload with the matching link → add the INDEX rows → commit to `main`**.

The example values come from the team's t01 session and the research corpus. Every per-stage number is a planning estimate (status **V**) until you replace it with your own measurements or specs.

**Download everything at once:** [tml-biosignal-ml-architect-starter.zip](https://github.com/powermath801722/Experts21/raw/main/templates/tml-biosignal-ml-architect-starter.zip) (unzip it; the files are already arranged in their type folders).

## Upload in priority order

| # | Type folder | Starter file(s) to download | What to put in it | Upload into this folder |
|---|---|---|---|---|
| 1 | `budgets/` | [budget-nrf52840.csv](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/budgets/budget-nrf52840.csv) + [.meta.yaml](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/budgets/budget-nrf52840.csv.meta.yaml) | Your target MCU's memory and latency budget (columns `target,stage,flash_kB,sram_kB,latency_ms,energy_uJ`), or a datasheet excerpt or spec sheet as PDF | [**Upload to budgets/**](https://github.com/powermath801722/Experts21/upload/main/knowledge/tml-biosignal-ml-architect/budgets) |
| 2 | `architectures/` | [ds-cnn-beat-v1-card.yaml](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/architectures/ds-cnn-beat-v1-card.yaml) + [.meta.yaml](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/architectures/ds-cnn-beat-v1-card.yaml.meta.yaml) | Any model you're considering: params, MACs, layers, operators | [**Upload to architectures/**](https://github.com/powermath801722/Experts21/upload/main/knowledge/tml-biosignal-ml-architect/architectures) |
| 3 | `baselines/` | [baseline-beat-classification.md](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/baselines/baseline-beat-classification.md) | Accuracy results you have, especially inter-patient or external-test | [**Upload to baselines/**](https://github.com/powermath801722/Experts21/upload/main/knowledge/tml-biosignal-ml-architect/baselines) |
| 4 | `decisions/` | [2026-12-01-target-and-latency-constraints.md](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/decisions/2026-12-01-target-and-latency-constraints.md) | Constraints already decided, e.g. "must run on M4F at 64 MHz", "VT alarm within 10 s" | [**Upload to decisions/**](https://github.com/powermath801722/Experts21/upload/main/knowledge/tml-biosignal-ml-architect/decisions) |

To download a single file, open its link and click **Download raw file** (the ↓ icon at the top right of the file view). Upload the `.meta.yaml` sidecar together with its CSV or YAML file: select both in the upload dialog.

## Step by step

1. **Download** the zip (or single files) above and open them on your computer.
2. **Edit:**
   - Replace example values with your project's numbers.
   - Set `owner` to your name.
   - Set `status`: `H` for values checked against a primary source or measurement, `M` for standard references, `V` for estimates.
   - Keep `phi: none`. Never add patient data.
3. **Upload:** click the matching **Upload to …/** link above, choose the file (and its `.meta.yaml`), write the commit message, keep **Commit directly to the `main` branch**, and click **Commit changes**.
4. **Index:** open [INDEX.md in edit mode](https://github.com/powermath801722/Experts21/edit/main/knowledge/tml-biosignal-ml-architect/INDEX.md), paste the matching rows from [INDEX-rows.md](https://github.com/powermath801722/Experts21/blob/main/templates/tml-biosignal-ml-architect/INDEX-rows.md), edit them, and commit to `main`. Without a row, the agent still reads the file but treats it as unreviewed.
5. **Ask the agent:** use the [Ask in Claude Code link](../../docs/agent-directory.md#tml-biosignal-ml-architect), or in a session type `@agent-tml-biosignal-ml-architect <your question>`. It lists the knowledge files it read.

Accepted formats and the full curation rules are in [`knowledge/tml-biosignal-ml-architect/README.md`](https://github.com/powermath801722/Experts21/blob/main/knowledge/tml-biosignal-ml-architect/README.md).
