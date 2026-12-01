# s11-positioning

- **Asked:** `prd-clinical-product-strategist` (PRD-2 Clinical Product Strategist)
- **Mode:** single · `claude -p --agent prd-clinical-product-strategist`
- **Status:** ok · 113s · turns 12 · cost $0.6941212
- **Specialists consulted:** —

## Prompt

> Should our first wrist-PPG AF product launch as general wellness, as an OTC irregular-rhythm notification, or as a prescription monitoring device? Compare evidence burden, claims, PPV expectations and time to market.

## Answer

## PRD-2 Clinical Product Strategist: report

**Answer:** Launch the first product as an **OTC irregular-rhythm notification (IRN)** under 21 CFR 870.2790, product code QDB, through a 510(k). The hardware can ship earlier with wellness-only features and have IRN switched on by firmware once cleared. A pure general-wellness launch can't mention AF, so most of the product's value is lost. Prescription monitoring needs pivotal evidence of continuous coverage, AF-burden accuracy and alarm performance that wrist PPG has not yet shown, and its predicate fit is uncertain. That makes it a second-generation indication. Our notification PPV should **not** be quoted as Apple's 0.84, Huawei's 91.6% or Fitbit's 98%. Those numbers come from self-selected cohorts, mostly at rest, often on concurrent episodes only. At our likely population prevalence, a realistic PPV is **0.7–0.9**, and only if our specificity per person-period reaches about 0.998 or better.

### Tier comparison

| | General wellness | OTC IRN (recommended) | Rx monitoring |
|---|---|---|---|
| Regulatory status | Not a device if there are no disease claims. "Detect or notify AF" counts as a disease claim, which makes it a device [S100][08 §1] (H) | Class II, QDB / 870.2790. De Novo DEN180042, then 510(k)s from Apple (K231173), Samsung (K230292) and Fitbit (2022) [S102] (M) | 870.1025 arrhythmia detector/alarm, Class II [S103] (M). PPG-only continuous AF monitoring may lack a close predicate, so a De Novo is possible (V) |
| Claims allowed | HR, HRV, sleep, "general heart health", stress. **No** rhythm, AF or "irregular" language | "Identifies episodes of irregular rhythm suggestive of AF and notifies the user." Not diagnostic, not for known AF, ≥22 y | AF detection or burden and alarms for diagnosed or at-risk patients under clinician oversight |
| Evidence burden | Low: truthful-advertising substantiation, FTC/state privacy law [S107][S108] | Prospective study against a **concurrent ECG** reference [07 §6] (H). Software documentation, human factors and labeling as special controls (M). PPV, Se and Sp with patient-level CIs and subgroups [README §4] | Enhanced software documentation [S94]. IEC 60601-1-8 alarms [S119]. Episode/duration Se/+P and burden error, EC57-style [S113]. False alarms per patient-day and coverage. Pivotal study in the intended population [07 §5] |
| PPV expectation | N/A (nothing to claim) | 0.7–0.9 per notification against concurrent ECG; about 0.3–0.4 yield on a later patch (see Quantities) | Higher pre-test probability (post-stroke, post-ablation, prevalence 10–30%) gives PPV ≥0.9. The binding constraints are coverage and false alarms per day |
| Time to market (my estimate, V) | 0–6 months | 15–24 months (study 6–9 months; 510(k) about 90 FDA days plus additional-information holds) | 30–48 months |
| Coverage | Not applicable | Opportunistic windows when the wearer is still. Must be stated, not hidden [07 §2.3] | Must show analysable coverage of the clinically relevant time. Wrist PPG during motion is weak [S31][S20] |

**Recommendations:**
1. **Position the product as OTC IRN (QDB 510(k)). Choose the predicate with the closest technology** (Fitbit or Samsung style PPG tachogram with persistence logic) [S102] (M). reg-regulatory-strategist confirms the predicate and requests a Pre-Sub.
2. **Run a dual-SKU or staged launch.** Ship the hardware with wellness-only HR/HRV features, with no rhythm wording in the UI, marketing or app-store copy [S100] (H). Turn IRN on through a signed firmware update after clearance. Collect consented, PHI-governed target-device data under the wellness tier for development only. That data must not be reused as the pivotal test set [README §4.1, §4.8] (H).
3. **Define PPV the way the predicates did, and report both denominators:**
   - (a) per-notification PPV against a concurrent ECG patch, the Apple 0.84 definition [S25] (H);
   - (b) diagnostic yield on a later patch.

   Pre-specify a lower 95% CI bound for PPV of at least 0.70 overall and in each skin-tone, age and sex subgroup, using patient-level bootstrap [07 §4] (H).
4. **Set the enrolment population to the population we will actually market to,** for example adults ≥22 with an older-adult stratum, rather than a convenience cohort with high AF prevalence. Report PPV re-weighted to the intended-use prevalence (1–3%) [07 §2.4] (H). Do not quote consumer-study PPVs in marketing or labeling. Those figures are [S26][S27] (M) and [S25] (H), and none were measured in our population or on our sensor.
5. **Make specificity per person-period the design target, not window-level AUC.** Use a stillness gate, a SQI gate and k-of-n tachogram persistence [README §2 AF row; S45][S49] (H). This also cuts energy use (see Cross-domain impacts).
6. **Write the labeling around the limitations of PPG** (see the draft labeling below). Exclude pacemakers and ICDs, known AF, age <22, and tattoos over the sensor. Give performance by objective skin-pigmentation measure (ITA/Monk) [S101][07 §2.2] (H).
7. **Plan Rx monitoring as a separate submission.** A PCCP can't expand the intended use; it only covers pre-specified modifications [S90] (H). Use IRN post-market data to start the Rx evidence base, governed by reg-pccp-specialist.

**Claims/evidence matrix (OTC IRN)**

| Claim | Evidence needed | Population / prevalence / coverage | Status |
|---|---|---|---|
| Notifies of irregular rhythm suggestive of AF | Prospective study against concurrent patch ECG, adjudicated by ≥2 cardiologists [07 §5–6] | Intended-use adults ≥22 without known AF, prevalence re-weighted to 1–3%, at-rest windows | To generate |
| PPV ≥ X | Lower 95% CI bound, patient bootstrap, quantized on-target firmware [README §4.2] | Same population; report by subgroup | To generate |
| Sensitivity (episode and patient level) | Se for "AF ≥ X min while the device was analysable", plus coverage % | Must state the fraction of AF time missed because of the stillness gate | To generate |
| Works across skin tones | Subgroup table by ITA/Monk with CIs [S101] | Enrol enough darker-skin participants to give each subgroup a usable CI | To generate. No public PPG-AF dataset has this metadata [README §5] |
| "Not diagnostic" / "absence ≠ no AF" | Labeling special control (M) | n/a | Labeling |

**Draft labeling (skeleton)**
- *Intended use:* "OTC software that analyses pulse-rate data from the wrist PPG sensor to identify episodes of irregular heart rhythm suggestive of atrial fibrillation and notify the user. Intended for adults 22 years and older not previously diagnosed with AF. Not intended to provide a diagnosis or to replace traditional diagnostic or treatment methods."
- *Limitations:*
  - The device checks only when you are still. It does not monitor continuously and **will not detect every AF episode**. In the study it analysed [__]% of wear time.
  - Not for pacemaker or ICD users.
  - Not for users with known AF.
  - Performance may be reduced with tattoos, low perfusion (cold), loose fit or motion.
  - Other arrhythmias, such as frequent ectopy, can trigger notifications.
  - Not an alarm. Does not detect heart attack, stroke or other emergencies. Seek emergency care for symptoms.
- *Performance section:* PPV [__] (95% CI) against concurrent ECG; Se/Sp; results by sex, age band, skin-pigmentation band and wrist circumference; coverage %; the quantized firmware version tested.

**Quantities & assumptions:**
- PPV = Se·p / (Se·p + (1−Sp)(1−p)), with Se = 0.90:

  | Prevalence p | Sp = 0.99 | Sp = 0.998 |
  |---|---|---|
  | 0.5% | 0.31 | 0.69 |
  | 1% | 0.48 | 0.82 |
  | 3% | 0.74 | 0.93 |
  | 10% | 0.91 | 0.98 |

  These are my calculations. The doc anchor (95/98 at 2% → 0.49) reproduces with the same formula [07 §2.4] (H).
- Consumer anchors:
  - Apple: 0.52% of 419,297 notified; per-notification PPV 0.84 against concurrent patch; tachogram PPV 0.71 [S25] (H).
  - Huawei: 91.6% [S26] (M).
  - Fitbit: 98%, concurrent episodes only [S27] (M).
  - The roughly 34% (Apple) and 32% (Fitbit) AF yield on a later patch is from my recall and is not in the docs (V). It needs verifying.
- Rough sample size for Se lower bound ≥0.80 at an expected 0.90: about 35 AF-positive participants, before allowing for subgroups and clustering. That is a minimum. val-biostatistician owns the real number.
- Time-to-market figures are my planning estimates (V), not sourced.
- Assumption: US-first launch. Under EU MDR the device is ≥ Class IIa by Rule 11 [S110] (M), which needs a notified body and lengthens the EU timeline.
- I could not verify the 2026 wellness guidance's wording on notifications: fda.gov and law-firm pages were refused by the proxy. Search summaries show that the guidance now allows wellness wearables to issue some notifications (V). The docs state that AF notification is still a disease claim [S100] (H).

**Cross-domain impacts / conflicts:**
- **HWP:** IRN with opportunistic at-rest sampling allows a low PPG duty cycle. Rx continuous burden would need a much higher LED duty cycle and battery capacity (hwp-power-characterization-engineer should quantify).
- **SIG:** the stillness and SQI gate sets both PPV and the coverage % that must be stated on the label. Tuning it is a labeling decision, not just a DSP one.
- **VAL:** we need a prospective concurrent-ECG study with objective skin-tone stratification and re-weighting to the intended-use prevalence.
- **REG:** predicate selection, Pre-Sub, special-controls mapping. The Rx indication needs a separate future submission.
- **SEC:** the wellness tier still collects waveforms (PHI/biometric) under FTC HBNR and WA MHMDA [S107][S108].
- **TML/EMB:** the pivotal study must run the quantized firmware that will be marketed.

**Risks:**
- **High:** marketing or UI copy in the wellness tier that implies rhythm detection would make it an uncleared device.
- **High:** quoting consumer-study PPVs without our own evidence is a misleading claim.
- **High:** false reassurance. Users may take "no notification" to mean "no AF", because coverage is low and paroxysmal AF is missed. The labeling must address this.
- **Medium:** PPV may differ across skin-tone subgroups, and no public reference data exists to check it before our own study [README §5].
- **Medium:** the predicate may be challenged on technology differences, which could force a De Novo and add 6–12 months.
- **Medium:** false positives drive unnecessary workups (cost and anxiety) [S116 hazards].

**New sources:**
- FDA 510(k) K231173 (Apple Irregular Rhythm Notification Feature). https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfPMN/pmn.cfm?ID=K231173
- FDA 510(k) K230292 (Samsung IHRN, 21 CFR 870.2790). https://www.accessdata.fda.gov/cdrh_docs/pdf23/K230292.pdf
- Google/Fitbit, "New Fitbit feature makes AFib detection more accessible," Apr 2022. https://blog.google/products/fitbit/irregular-heart-rhythm-notifications/
- Cooley LLP, "FDA Opens Aperture for Wearables in Latest General Wellness Guidance," Jan 20, 2026 (search summary only; page not retrieved). https://www.cooley.com/news/insight/2026/2026-01-20-fda-opens-aperture-for-wearables-in-latest-general-wellness-guidance
- Covington, "FDA Issues Revised Guidance on General Wellness Products," Jan 2026 (search summary only). https://www.cov.com/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products

**Handoffs & open questions:**
- **reg-regulatory-strategist:**
  - confirm the QDB predicate and the special controls from the DEN180042 decision summary;
  - read the full Jan 2026 wellness guidance for its notification limits;
  - plan the Pre-Sub;
  - decide whether Rx PPG-AF monitoring needs a De Novo.
- **val-biostatistician:** size the study for the PPV and Se lower bounds overall and per subgroup, with prevalence re-weighting.
- **val-fairness-shift-analyst:** design enrolment by ITA/Monk skin tone and wrist circumference.
- **val-clinical-validation-scientist:** write the concurrent-patch reference protocol.
- **sig-ppg-motion-engineer:** estimate expected coverage % under the stillness gate.
- **sec-privacy-governance-officer:** set up consent and governance for data collected in the wellness tier.
- **reg-pccp-specialist:** define the scope of the IRN PCCP.
- **red-evidence-leakage-auditor:** challenge the PPV definitions and check that wellness-tier data is kept out of the pivotal test set.
- **Open:** our target market segment (general adults vs ≥65) sets the prevalence and therefore the PPV, and I need it from the business owner. The consumer-study yield figures need verification.

**Confidence:** Medium. The regulatory boundary, the precedents and the PPV-versus-prevalence relationship are well grounded in H/M sources. The timelines, the realistic PPV range for our population and the latest wording of the wellness guidance are estimates or unverified (V). None of this is legal advice, and qualified counsel should confirm the regulatory positions.
