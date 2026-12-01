# Exports

## `tinyml-biosignal-architect`: standalone Claude skill

The lead **TinyML & Edge Biosignal Architect** (Rafael, `tml-biosignal-ml-architect`), packaged as one skill you can upload to Claude.

**Package:** [tinyml-biosignal-architect.zip](tinyml-biosignal-architect.zip) · [direct download](https://github.com/powermath801722/Experts21/raw/main/exports/tinyml-biosignal-architect.zip) · [browse the unzipped folder](tinyml-biosignal-architect/) · [load-test results](tinyml-biosignal-architect-load-test.md)

### What's inside

| Path | Contents |
|---|---|
| `SKILL.md` | Valid `name` / `description` frontmatter (Agent Skills spec fields only). Rafael's persona (voice, working style), mission, Step 0 "read the knowledge files first" rule, focus, guardrails, the eight non-negotiables, the architecture-fit procedure, the report format and an index of every reference file |
| `references/skills/` | The agent's six assigned skills: `mcu-aware-architecture`, `tflm-deployment`, `tradeoff-modeling`, `distillation-pretraining`, `clinical-metrics-reporting`, `evidence-grading` |
| `references/knowledge/` | The agent's curated knowledge folder: the MCU budget sheet, architecture card, baselines, constraints decision, `INDEX.md` with statuses, and metadata sidecars |
| `references/research/` | Relevant research from `docs/`: the index plus 02 DSP, 03 architectures, 04 compression, 05 runtimes, 06 hardware/power, 07 validation pitfalls, and the 10-sources bibliography |

### Install it in Claude

1. **Download the zip.** Open [tinyml-biosignal-architect.zip](tinyml-biosignal-architect.zip) on GitHub and click the **download** button, the ↓ arrow at the right of the file header. Or use the [direct download link](https://github.com/powermath801722/Experts21/raw/main/exports/tinyml-biosignal-architect.zip). Keep it zipped.
2. **Upload it.** In Claude, open **Customize → Skills → Add → Upload skill** and choose `tinyml-biosignal-architect.zip`. If Skills isn't offered, check that skills are enabled for your plan or organization.
3. **Ask.** In any chat, ask a question in its remit. Claude loads the skill automatically when the question matches. You can also name it: "Use the tinyml-biosignal-architect skill to …".

### Questions to try

- *Does a quantized INT8 1D-CNN beat classifier with real-time signal-quality gating fit our nRF52840 memory and latency budget? Give the verdict, the top three risks and the exact files you consulted.*
- *Can a ResNet-style model run on a Cortex-M4F at 64 MHz for 10-s ECG windows, or should it only be a distillation teacher? Show the MAC and peak-SRAM arithmetic.*
- *Design the always-on → conditional inference cascade for AF and VT detection on a patch, with an SQI gate that never suppresses VT.*
- *Our flash headroom is under 20% with A/B OTA. What should we cut or move first?*
- *Which operators should we avoid for TFLM + CMSIS-NN int8 on an M4, and how do we size the tensor arena?*

The skill answers in Rafael's voice, reads its bundled knowledge files first and ends with the exact files it consulted.

### Rebuild after changing the agent or its knowledge

The package is generated from the agent definition, its knowledge folder and `docs/`. After uploading new knowledge documents, rebuild and re-test from the repository root, then re-upload the new zip in Claude:

```bash
python3 scripts/team/export_skill.py
```

```bash
python3 scripts/team/test_skill_export.py exports/tinyml-biosignal-architect.zip --live
```

`test_skill_export.py` unzips the package into an empty directory outside any repository. It checks the upload rules (a single top-level folder, spec-only frontmatter, name and description limits, every link resolving), confirms that Claude Code discovers the skill there, and with `--live` runs it once to confirm it reads its bundled knowledge files.
