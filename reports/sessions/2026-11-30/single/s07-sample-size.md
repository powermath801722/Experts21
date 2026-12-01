# s07-sample-size

- **Asked:** `val-biostatistician` (VAL-1 Biostatistician)
- **Mode:** single · `claude -p --agent val-biostatistician`
- **Status:** ok · 134s · turns 12 · cost $0.5831622
- **Specialists consulted:** —

## Prompt

> Sample size for a pivotal study claiming AF episode sensitivity ≥ 95% with the lower 95% CI bound ≥ 90%, with patient-level clustering (several episodes per patient), plus how many patients per skin-pigmentation stratum.

## Answer

## VAL-1 Biostatistician: report

**Answer:** Plan for about **190 evaluable AF-positive patients, 62–64 in each of three objectively measured pigmentation strata**. That means enrolling about **225 AF-positive patients** (75 per stratum) before attrition. These figures are hand-computed: the Bash tool was denied, so I could not run the simulation or the exact-binomial check. The success test is one-sided α = 0.025, which is the same as requiring the lower bound of a two-sided 95% CI on pooled episode sensitivity to be ≥ 90%. That needs about **301 *effective* independent episodes at 90% power**, assuming true sensitivity is 95%. Clustering inflates this. With a design effect of about 2.4 (4 episodes per patient, ICC 0.2, cluster-size CV 1.0), it becomes about 720 episodes, or about 181 patients. Splitting those patients equally across three strata also gives each stratum about 90% power to show its own lower bound ≥ 85%. If the regulator or labelling instead needs **lower bound ≥ 90% in every stratum**, the study roughly triples to about 180 evaluable AF-positive patients per stratum (about 540 in total). Also, requiring "point estimate ≥ 95% **and** lower bound ≥ 90%" when true sensitivity is 95% gives only about 50% power on the point-estimate part. Either drop the point-estimate gate or power the study assuming true sensitivity is about 97%.

**Recommendations:**
1. **Primary endpoint.** Use pooled (EC57 "gross") AF episode sensitivity on the locked, on-target INT8 firmware, against adjudicated concurrent ECG. Adjudication is by two cardiologists blinded to the algorithm, plus a tie-breaker, with κ reported. Pre-specify the minimum episode duration (for example ≥ 30 s) and the overlap rule for counting an episode as detected [S113][S88] (H/M). Success is the lower bound of the 95% patient-level bootstrap CI ≥ 0.90, using ≥ 2,000 patient resamples (BCa or percentile, fixed in advance) [docs/07 §4] (H).
2. **Do not gate success on the point estimate being ≥ 95%.** Report it in the label claim as "Se X% (95% CI L–U)". If the sponsor insists on a dual gate, size the study assuming true Se = 0.97. With n_eff of about 133, P(estimate ≥ 0.95) is about 91% and joint power is about 85% (computed, M).
3. **Sample size, base case.** Use n_eff = 301 episodes (true Se 0.95, H0 ≤ 0.90, α 0.025 one-sided, 90% power, normal approximation; an exact Clopper–Pearson check typically adds about 5–10%). Multiply by the design effect DE = 1 + ((CV² + 1)·m̄ − 1)·ρ to get **181 evaluable AF-positive patients**. Inflate by 15% for dropout and unevaluable records to get **213, rounded to 225 for equal strata** (computed, M; the ICC and CV are assumptions).
4. **Pigmentation strata.** Use three strata defined objectively by spectrophotometric ITA plus Monk Skin Tone, not Fitzpatrick alone [S101] (H for the principle). Set enrolment quotas, not just targets: **≥ 62 evaluable AF-positive patients per stratum, about 75 enrolled**. The dark stratum (MST 8–10, ITA < −30°) will be the slowest to enrol, so open sites with that in mind. FDA's pulse-oximetry draft is the analogue: ≥ 150 participants with a spread across skin tones [S101]. The exact bin cutoffs are V (from press and secondary reports, not checked against the guidance text), and that draft covers SpO₂, not AF.
5. **Multiplicity.** Use a fixed-sequence (hierarchical) test so no α is split:
   - (1) Overall Se lower bound ≥ 0.90.
   - (2) Each stratum's Se lower bound ≥ 0.85, tested together as an intersection.
   - (3) Non-disparity: the dark-minus-light difference in Se has a lower bound > −0.10.

   Step 3 is descriptive unless the study is enlarged; see the quantities section. Any gap beyond the 5 pp flag margin goes to the PCCP and claims owners [SK18] (M).
6. **Coverage and estimand.** Primary analysis is intention-to-diagnose: an AF episode that falls in time the SQI gate marks as not analysable counts as **missed**. Secondary analysis is on analysable time only. Report coverage per stratum, because SQI gating can hide PPG failures in darker skin [S31][S30] (H). If coverage is expected to be around 80% in a stratum, the true intention-to-diagnose Se assumed for sizing must be lowered to match. Otherwise the study is underpowered.
7. **Cluster-size control.** Paroxysmal-AF patients can contribute dozens of episodes. Pre-specify a cap (for example the first 10 adjudicated episodes per patient, or a random sample of 10). Also report a patient-weighted mean Se as a sensitivity analysis. This keeps CV ≤ 1 and stops a few patients driving the result (M).
8. **Blinded sample-size re-estimation.** After about 50% of AF-positive patients are enrolled, re-estimate the nuisance parameters (m̄, CV, ρ, coverage) from pooled data **without** unblinding Se by stratum. Pre-specify that n can only increase. Better still, estimate ρ first from silent-mode data (ladder step 3) [docs/07 §5] (M).
9. **AF-negative cohort for Sp, PPV and false alarms per patient-day.** This needs its own sizing. Report patient-level PPV at the **stated intended-use prevalence**, never at the study's enriched prevalence (H, docs/07 §2.4):
   - At Se 0.95 / Sp 0.98: PPV is about 32% at 1% prevalence, about 49% at 2%, and about 84% at 10%.
10. **Reporting.** Follow STARD [S86] and TRIPOD+AI [S83]. Report every subgroup row with n, CI and coverage. Lock the SAP and split manifest before unblinding, and set thresholds on separate development patients only (H).

**Quantities & assumptions:**
- **Independent-episode n.** Formula: n = [z₁₋α·√(p0·q0) + z₁₋β·√(p1·q1)]² / (p1 − p0)², with p0 = 0.90 and one-sided α = 0.025. All values below are computed.

| True Se | n at 80% power | n at 90% power |
|---|---|---|
| 0.95 | 238 | 301 |
| 0.96 | 157 | 196 |
| 0.97 | 109 | 133 |

- **Design effect.** Cluster-size formula from Eldridge et al. (see New sources). ρ, m̄ and CV are **assumptions, not sourced**.

| m̄ | CV | ρ = 0.1 | ρ = 0.2 | ρ = 0.3 |
|---|---|---|---|---|
| 4 | 1.0 | 1.7 | 2.4 | 3.1 |
| 4 | 1.5 | 2.2 | 3.4 | 4.6 |

- **Patients at true Se 0.95 and 90% power** (= 301 × DE / 4). The range runs from 128 patients (ρ 0.1, CV 1) to 346 (ρ 0.3, CV 1.5). The base case is 181. At 80% power the base case is 143.
- **Per-stratum lower bound ≥ 0.85** (true 0.95): n_eff = 96 at 90% power, or 78 at 80%. With DE 2.4 that is **58 or 47 patients per stratum**.
- **Per-stratum lower bound ≥ 0.90**: same as the overall calculation, so about 181 patients per stratum (about 540 in total).
- **Precision only:** ±5 pp half-width needs n_eff 73, about 44 patients per stratum; ±3 pp needs n_eff 203, about 122 patients.
- **Non-disparity** between two strata (Se 0.95 vs 0.95):

| Margin δ | Power | n_eff per stratum | Patients per stratum (DE 2.4, m̄ 4) |
|---|---|---|---|
| 0.05 | 90% | 399 | about 240 |
| 0.05 | 80% | 298 | about 180 |
| 0.10 | 90% | 100 | about 60 |

  This is why I set the confirmatory non-disparity margin at −0.10 at the base size.
- **Attrition and enrolment.** I assumed 15% dropout or unevaluable records. If about 50% of an enriched paroxysmal-AF cohort shows at least one adjudicated episode during wear (assumption), total enrolment is about 450 for 225 AF-positive patients. The AF-negative cohort is extra.

**Cross-domain impacts / conflicts:**
- **VAL (clinical-validation-scientist):** fixed per-stratum quotas lengthen enrolment, and the dark stratum is likely the rate-limiting step. It needs a spectrophotometer at every site.
- **SIG/SQI:** under the intention-to-diagnose rule, SQI rejections count against sensitivity. Aggressive gating now costs the primary endpoint directly.
- **TML/EMB:** the firmware must be frozen (on-target INT8, bit-exact) before the first patient is enrolled. Any change mid-study needs a new protocol.
- **REG (PCCP):** the pivotal per-stratum results become the baseline for later PCCP non-inferiority margins (proposed: no per-stratum drop of more than 2–3 pp in the lower bound). A tighter PCCP margin would need a larger sequestered test set.
- **PRD:** a "non-disparate across skin tones" label claim needs the roughly 540-patient design.

**Risks:**
- **High, technical/regulatory:** the ICC and cluster-size CV are unsourced. If ρ is 0.3 and CV is 1.5, the base design (181) has much less than 90% power, since 346 would be needed. Mitigation: estimate both in silent mode and use blinded re-estimation.
- **High, clinical:** the PPG signal disadvantage in dark skin hidden by gating [S30][S31]. Mitigation: intention-to-diagnose primary analysis plus coverage reported per stratum.
- **Medium, regulatory:** FDA may expect the lower bound ≥ 90% in each stratum for AF the way it does for SpO₂. Settle this in a Pre-Sub before locking n.
- **Medium, statistical:** with a few high-burden patients, the bootstrap can undercover. The episode cap and the BCa CI help.
- **Medium, evidence:** the pulse-oximetry draft is still a draft, its bin details are V, and it applies to AF only by analogy.

**New sources:**
- Eldridge SM, Ashby D, Kerry S. Sample size for cluster randomized trials: effect of coefficient of variation of cluster size and analysis method. *Int J Epidemiol.* 2006;35(5):1292–1300. (M, from memory, not retrieved.)
- FDA press release, "FDA proposes updated recommendations to help improve performance of pulse oximeters across skin tones," Jan 2025. <https://www.fda.gov/news-events/press-announcements/fda-proposes-updated-recommendations-help-improve-performance-pulse-oximeters-across-skin-tones> (retrieved; the ≥ 150-participant figure, V until checked against <https://fda.gov/media/184896/download>).
- PMC12363702 (secondary source for the MST 1–4 / 5–7 / 8–10 bins with ITA > 30° / 30° to −30° / < −30°). <https://pmc.ncbi.nlm.nih.gov/articles/PMC12363702> (V).

**Handoffs & open questions:**
- **val-clinical-validation-scientist:** provide the expected episodes per patient, cluster-size distribution, ICC and SQI coverage by pigmentation from silent-mode or target-device data. Confirm the intended-use population and its AF prevalence.
- **val-fairness-shift-analyst:** confirm the ITA/MST stratum cutoffs and the 5 pp flag margin.
- **reg-pccp-specialist / reg-regulatory-strategist:** take "per-stratum lower bound ≥ 0.85 vs ≥ 0.90" to a Pre-Sub. Use these pivotal results as the PCCP baseline.
- **prd-clinical-product-strategist:** decide whether a "non-disparate performance" claim is worth roughly 2.5–3× the cost.
- **red-evidence-leakage-auditor:** check the locked thresholds, the sequestered test set and the split manifest.
- **Unresolved:** the exact-binomial and clustered-simulation verification was not run. Someone with execution rights should simulate a beta-binomial model with negative-binomial episode counts and patient bootstrap, ≥ 2,000 replicates per scenario, before the SAP is locked. AF-negative cohort sizing is also outstanding.

**Confidence:** medium. The formulas and the base arithmetic are standard and I checked them by hand. The clustering parameters, the coverage effect and the regulator's expectation per stratum are assumptions that change n by up to about 2–3×. None of the numbers has been simulated yet.
