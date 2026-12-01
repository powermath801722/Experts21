# Exports

## `rafael-tml-biosignal-ml-architect`: Rafael as a standalone Claude skill

**Rafael**, the lead **TinyML & Edge Biosignal Architect** (agent `tml-biosignal-ml-architect`, TML-1, brain `opus`; see [docs/agent-brains.md](../docs/agent-brains.md)), packaged as one skill you can upload to your Claude account. Once uploaded, you can consult him in any regular Claude chat, outside Claude Code and outside this repository.

**Package:** [rafael-tml-biosignal-ml-architect.zip](rafael-tml-biosignal-ml-architect.zip) · [direct download](https://github.com/powermath801722/Experts21/raw/main/exports/rafael-tml-biosignal-ml-architect.zip) · [browse the unzipped folder](rafael-tml-biosignal-ml-architect/) · [clean-folder load test](rafael-tml-biosignal-ml-architect-load-test.md)

### What's inside

| Path | Contents |
|---|---|
| `SKILL.md` | Valid `name` / `description` frontmatter (Agent Skills spec fields only; the description starts with "Rafael" so asking for him by name triggers it). Rafael's personality (voice, working style), mission, "read the knowledge files first" rule, focus, guardrails, the eight non-negotiables, the architecture-fit procedure, the report format and an index of every reference |
| `references/skills/` | His six assigned skills: `mcu-aware-architecture`, `tflm-deployment`, `tradeoff-modeling`, `distillation-pretraining`, `clinical-metrics-reporting`, `evidence-grading` |
| `references/knowledge/` | His knowledge files: MCU budget sheet, architecture card, baselines, constraints decision, `INDEX.md` with statuses, and metadata sidecars |
| `references/research/` | The research from `docs/` he relies on: the index, 02 DSP, 03 architectures, 04 compression, 05 runtimes, 06 hardware/power, 07 validation pitfalls, 10 bibliography |

**Privacy check:** every export is scanned before zipping. The exporter refuses to package API keys or tokens, email addresses, patient identifiers (MRN, date of birth, SSN-like numbers) or raw waveform/record files. All knowledge documents are marked `phi: none`.

### 1. Download the zip from GitHub

1. Open this repository on the `main` branch and go to the `exports/` folder.
2. Click [rafael-tml-biosignal-ml-architect.zip](rafael-tml-biosignal-ml-architect.zip).
3. Click **Download raw file**, the downward-arrow icon on the right of the file bar. Keep the file zipped.

### 2. Upload the skill to your Claude account

Steps per Claude's Help Center ([Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)):

**Newer claude.ai layout** (the left sidebar shows **Plugins** and no Customize; `claude.ai/customize/skills` redirects to the Plugins page):

1. Click **Plugins** in the left sidebar.
2. Click the black **Add ▾** button at the top right of the Plugins page, next to the All / Connectors / Skills filters.
3. Choose the option to upload a skill, and select `rafael-tml-biosignal-ml-architect.zip`.
4. The skill appears under **Your plugins**, and when you choose the **Skills** filter. Make sure it's enabled.

**Older layout** (Help Center steps):

1. On [claude.ai](https://claude.ai), click **Customize** in the left sidebar, then **Skills**. Or go straight to **[claude.ai/customize/skills](https://claude.ai/customize/skills)**. Customize isn't the same as Claude Design, which is a separate tool for visual designs.
2. Click the **"+"** button, then **"+ Create skill"**.
3. Select **"Upload a skill"** and choose `rafael-tml-biosignal-ml-architect.zip`.
4. Check that it appears in your skills list as **rafael-tml-biosignal-ml-architect**, with the description beginning *"Rafael, the TinyML & Edge Biosignal Architect: …"*, and that its toggle is **on**.

**If you see no "+" / "Create skill" option:**
- **Wrong control.** On the Plugins page, the **All / Connectors / Skills** chips only filter the directory. Uploading your own zip is under the **Add ▾** button at the top right. In the older layout it's the **"+"** on **[claude.ai/customize/skills](https://claude.ai/customize/skills)**.
- **File creation is off.** Skills need it. Turn on **[Settings → Capabilities](https://claude.ai/settings/capabilities) → "Create and edit files"**, which older layouts call "Code execution and file creation".
- **Team or Enterprise plan.** An owner may have turned off **User-created skills**, or on Enterprise your role may lack **Create skills**. The owner can re-enable it, or upload the zip under **[Organization settings → Plugins & skills](https://claude.ai/admin-settings/skills)** to provision it for everyone.
- **Mobile app.** Use claude.ai in a desktop browser.
- **Upload error.** The usual causes are a folder name that doesn't match the skill name, a missing SKILL.md, or invalid characters. This zip passes all of those checks (see the load test).

Skills enabled in claude.ai also sync to Claude Code when you sign in with the same account (`/skills` lists them under "claude.ai sync").

### 3. Use Rafael in any Claude chat

You don't need Claude Code or this repository. Ask for Rafael by name, and attach your own files if you have them: a model architecture summary, an MCU datasheet, or an ECG/PPG evaluation log. For example:

> *Ask Rafael whether this quantized 1D-CNN model fits within a 256 KB SRAM budget on a Cortex-M33 and what validation pitfalls I should check.*

More to try:

- *Ask Rafael whether a ResNet-style model can run on a Cortex-M4F at 64 MHz for 10-s ECG windows, or should only be a distillation teacher. Show the MAC and peak-SRAM arithmetic.*
- *Ask Rafael to design the always-on → conditional inference cascade for AF and VT detection on a patch, with an SQI gate that never suppresses VT.*
- *Ask Rafael what to cut first if our flash headroom is under 20% with A/B OTA.*
- *Ask Rafael which operators to avoid for TFLM + CMSIS-NN int8 on an M4, and how to size the tensor arena.*

Rafael answers in his own voice (budgets, cascades, "beat the classical baseline"). He reads his bundled knowledge files first, uses any files you attach, and ends with the exact files he consulted.

### Rebuild after changing the agent or its knowledge

The package is generated from the agent definition, its knowledge folder and `docs/`. After uploading new knowledge documents, rebuild and re-test from the repository root, then upload the new zip in Claude, replacing the old one:

```bash
python3 scripts/team/export_skill.py
```

```bash
python3 scripts/team/test_skill_export.py exports/rafael-tml-biosignal-ml-architect.zip --live
```

The exporter names the package `<first-name>-<agent-slug>` and runs the privacy scan.

`test_skill_export.py` unzips the package into an empty folder outside any repository. It checks:
- the upload rules: a single top-level folder, spec-only frontmatter, name and description limits
- that every reference path resolves
- that Claude Code discovers the skill there
- with `--live`: that a real question gets answered from the bundled knowledge files

Add `--prompt "Ask Rafael …"` to test that asking by name triggers the skill.
