# s12-lookup-optical

- **Asked:** `cln-optical-physiology-specialist` (CLN-3 Optical Physiology (PPG & Oximetry) Specialist)
- **Mode:** single · `claude -p --agent cln-optical-physiology-specialist`
- **Status:** ok · 58s · turns 9 · cost $0.454203
- **Specialists consulted:** —

## Prompt

> Which PPG wavelengths and sampling rates should a wrist device use for HR, AF screening and SpO2 respectively, and what does the evidence say about skin-tone effects for each?

## Answer

Quick status: I've read the corpus docs. I tried to fetch the details of the FDA draft study design, but the proxy blocked it, so those specifics are marked V below. Here is the report.

## CLN-3 Optical Physiology (PPG & Oximetry) Specialist: report

**Answer:** Use **green light (~525 nm) at 25–64 Hz** for wrist HR and for AF screening based on beat-to-beat intervals. Raise the rate to **≥100–125 Hz** if AF or deterioration features depend on pulse shape (morphology, PAT/PTT, second-derivative features). For SpO₂, use **red (~660 nm) plus IR (~880–940 nm)** with the ratio-of-ratios method. 25–64 Hz is a reasonable starting assumption for the SpO₂ channel, but that figure is not in the corpus. The skin-tone evidence differs by use. For **SpO₂**, pigmentation bias is established: in Sjoding 2020, hidden low oxygen (true saturation below 88% while the device read 92–96%) occurred in 11.7% of Black patients versus 3.6% of White patients [S30, H] [S32, H]. For **wearable HR**, Bent 2020 found that motion, not Fitzpatrick skin type, caused the significant error increases [S31, H]. Melanin still absorbs green light strongly and lowers signal strength, and Bent used Fitzpatrick only, so skin tone has not been shown to be harmless for HR. For **PPG-based AF**, the corpus has no pigmentation-stratified evidence, so this is an open gap that each claim has to test.

**Recommendations:**
1. **HR channel.** Use green ~525 nm at 25–64 Hz, band-pass ~0.5–8 Hz, with a 3-axis accelerometer captured alongside for spectral tracking or a small CNN [S17, H] [S48, H] [S78, M]. Status: H for the wavelength and sampling defaults in docs/02. Report error per activity context (rest, walking, daily activities, sleep), because motion is the main source of error [S31, H].
2. **AF channel.** Use the same green channel at 25–64 Hz with parabolic peak interpolation to recover beat timing. Use ≥100 Hz if the model uses pulse shape. Gate every inference on accelerometer stillness plus a PPG quality index (skewness index [S45, H]; template correlation [S46, M]), and report the share of time that can be analysed. Consumer studies used the same stillness gating [S25, H] [S27, M]. Status: M, because beat detectors degrade sharply during AF itself [S20, H], and this is a confounder that the label must state.
3. **SpO₂ channel.** Use red ~660 nm plus IR ~880–940 nm. Treat a medical-purpose SpO₂ claim as falling under 21 CFR 870.2700, ISO 80601-2-61 and the Jan 2025 FDA draft [S101, H] [S103, M] [S121, H]. Wellness or sport SpO₂ is outside the draft's scope only if the claims stay non-medical. A wrist reflectance SpO₂ sensor is harder than a fingertip one, so budget for the extra calibration and study work. Status: H for scope, V for wrist-specific performance.
4. **Pigmentation-stratified test plan for all three outputs.** Measure skin tone objectively: spectrophotometer ITA at the sensor site, plus Monk Skin Tone rating. Do not rely on Fitzpatrick alone [S101, H]. Stratify enrolment across ITA and Monk bins. Report:
   - HR: error and limits of agreement per bin.
   - AF: sensitivity, specificity and PPV per bin, plus false alarms per patient-day and analysable coverage.
   - SpO₂: accuracy (ARMS) and bias across saturation levels, especially 70–85%, using a controlled-desaturation design.

   All results need patient-level bootstrap CIs (non-negotiables 3–4). Status: H for the principle. The exact enrolment numbers and distribution rules in the FDA draft are V; I could not retrieve the full text.
5. **Stratify by other confounders too:** low perfusion (cold, vasoconstriction, shock), tattoos at the sensor site, wrist circumference and BMI, contact pressure, age and arterial stiffness, and arrhythmia burden [S20, H] (docs/07 §2.2). Record perfusion index and coverage per subgroup, since quality gating can hide disparity by dropping more data from darker-skinned or poorly perfused users. Status: H.
6. **Labelling limitations to draft now.** Performance may degrade with motion, low perfusion, tattoos and poor fit. AF analysis runs only during stillness, with a stated coverage figure. Show SpO₂ performance by objectively measured pigmentation group. Do not claim "no skin-tone effect" for HR without your own stratified data. Status: M.

**Quantities & assumptions:**
- Wavelengths: green ~525 nm; red ~660 nm; IR ~880–940 nm (docs/02 §3.1).
- Sampling: 25–64 Hz for HR and AF; ≥100–125 Hz for pulse-shape features (docs/02; README §2).
- Filters: 0.5–8 Hz for HR and AF; 0.1–20 Hz for morphology.
- Sjoding 2020: hidden low oxygen in 11.7% vs 3.6% of patients [S30].
- Assumption: the SpO₂ channel can run at 25–64 Hz, because the ratio-of-ratios method needs pulse amplitude, not fine timing. This is not stated in the corpus (V).
- Assumption: wrist SpO₂ is a reflectance design.
- Unverified (V): the FDA draft's enrolment size and Monk-bin distribution rules.

**Cross-domain impacts / conflicts:**
- **HWP:** LED drive current is the largest power cost. Adding red and IR channels, or sampling at ≥100 Hz, raises average current, and darker skin may need more LED current to reach the same signal strength.
- **SIG:** the stillness gate lowers coverage.
- **VAL:** stratified enrolment and a desaturation lab add cost to the study.
- **REG:** an SpO₂ claim brings in an extra product code and the FDA draft requirements.
- **PRD:** labelling has to describe coverage and limitations honestly.

**Risks:**
- **High:** SpO₂ that overestimates saturation in darker skin could hide hypoxaemia.
- **High:** quality gating that drops more data in darker skin or low perfusion is a hidden disparity.
- **Medium:** PPG AF detection fails exactly when beat detection breaks down.
- **Medium:** the FDA guidance is still a draft and may change. Re-verify the version, and treat this as needing qualified counsel, not legal advice.

**New sources:**
- FDA press release, "FDA proposes updated recommendations to help improve performance of pulse oximeters across skin tones," Jan 2025: [link](https://www.fda.gov/news-events/press-announcements/fda-proposes-updated-recommendations-help-improve-performance-pulse-oximeters-across-skin-tones). Found by search; the fetch was blocked.
- Federal Register 90(4), Jan 7, 2025, Doc. 2024-31540 (comment docket FDA-2023-N-4976, comments due Mar 10, 2025): [govinfo](https://www.govinfo.gov/content/pkg/FR-2025-01-07/html/2024-31540.htm). This adds detail to [S101].

**Handoffs & open questions:**
- `sig-ppg-motion-engineer`: motion-artifact pipeline and stillness gate design.
- `val-fairness-shift-analyst`: subgroup audit plan and the coverage-by-subgroup check.
- `prd-clinical-product-strategist`: decide whether SpO₂ is a medical claim or a wellness feature.
- `hwp-low-power-hardware-engineer`: LED current budget per skin-tone bin.
- `red-evidence-leakage-auditor`: challenge this report.
- Open: get the full FDA draft PDF to confirm the enrolment numbers and distribution rules. Separately, no public PPG-AF dataset with objective skin-tone data exists (README §5).

**Confidence:** Medium-high. The wavelength, sampling and skin-tone evidence comes from H-status corpus sources. The FDA draft's study numbers and the wrist reflectance SpO₂ performance could not be verified.

Sources: [FDA draft guidance page](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/pulse-oximeters-medical-purposes-non-clinical-and-clinical-performance-testing-labeling-and) · [Federal Register 2024-31540](https://www.govinfo.gov/content/pkg/FR-2025-01-07/html/2024-31540.htm) · [FDA press release](https://www.fda.gov/news-events/press-announcements/fda-proposes-updated-recommendations-help-improve-performance-pulse-oximeters-across-skin-tones)
