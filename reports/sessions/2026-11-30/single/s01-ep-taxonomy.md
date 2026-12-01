# s01-ep-taxonomy

- **Asked:** `cln-cardiac-electrophysiologist` (CLN-1 Cardiac Electrophysiologist)
- **Mode:** single · `claude -p --agent cln-cardiac-electrophysiologist`
- **Status:** ok · 185s · turns 14 · cost $0.8890245999999999
- **Specialists consulted:** —

## Prompt

> Map the MIT-BIH beat symbols to AAMI EC57 classes, and give the exact rhythm-episode definitions (AF, sustained/non-sustained VT, pause, extreme brady/tachy) our patch alarms should use, with the reasoning a reviewing cardiologist would expect.

## Answer

Still working: I've read the corpus docs and checked the CinC-2015 alarm definitions and guideline thresholds. Now I'm writing up the mapping and the episode definitions.

## CLN-1 Cardiac Electrophysiologist: report

**Answer:** MIT-BIH beat symbols map to AAMI EC57 classes as follows: N = {N, L, R, e, j}, S = {A, a, J, S}, V = {V, E}, F = {F}, Q = {/, f, Q}. Non-beat symbols (`! x | ~ + [ ] "`) are excluded from beat scoring. Ventricular-flutter waves (`!`) are scored as a VF/VFL episode, not as beats [S01][S113][S41] (H). After the paced records 102/104/107/217 are excluded, Q and F are too small to support a claim (Q is about 33 beats; F sits almost entirely in two patients). DS2 S-sensitivity is dominated by record 232, so the label table itself limits what we can claim.

The episode reference definitions are guideline-anchored:
- **AF:** at least 30 s of irregularly irregular RR with no distinct P waves [S88].
- **VT:** 3 or more consecutive V beats above 100 bpm. NSVT lasts under 30 s and self-terminates. Sustained VT lasts 30 s or more, or is terminated early because of compromise.
- **Pause:** an R-R gap of 3.0 s or more.
- **Extreme brady:** under 40 bpm over 5 consecutive beats.
- **Extreme tachy:** over 140 bpm over 17 consecutive beats.
- **VF/VFL:** a fibrillatory waveform lasting 4 s or more [S21].

Alarm triggers for the life-threatening classes must fire well before the 30 s definitional boundary.

**Recommendations:**

1. **Adopt this beat label-mapping table as the single committed mapping** (`labels/aami_ec57_map.csv`, owned by CLN-1, consumed by TML-data) [S01][S113][S41] (H for the mapping; M for counts, recalled from the PhysioNet MITDB directory and not re-fetched because the proxy refused physionet.org):

| AAMI | MITDB symbol | Meaning | Whole-DB count (M) | Clinical note for reviewers |
|---|---|---|---|---|
| N | `N` | Normal | ~75,052 | — |
| N | `L` / `R` | LBBB / RBBB beat | ~8,075 / ~7,259 | Wide QRS, so the main source of false V. Report V +P stratified by BBB records |
| N | `e` / `j` | Atrial / nodal escape | ~16 / ~229 | Escapes are protective, not premature, so they are correctly kept out of S |
| S | `A` / `a` / `J` / `S` | APC / aberrated APC / nodal premature / SV premature | ~2,546 / ~150 / ~83 / ~2 | Prematurity is part of the definition. `a` mimics V morphology |
| V | `V` | PVC | ~7,130 | — |
| V | `E` | Ventricular escape | ~106 (record 207) | Not premature. The rate criteria below stop slow escape/IVR from triggering VT |
| F | `F` | Fusion V+N | ~803 (≈373 in rec 208, ≈362 in rec 213) | Effectively a two-patient class. No standalone F claim |
| Q | `/` `f` `Q` | Paced / paced fusion / unclassifiable | ~7,028 / ~982 / ~33 | `/` and `f` are confined to the excluded paced records |
| excl. | `!` | Ventricular flutter wave | ~472 (rec 207) | Score as a VFL episode, not as beats |
| excl. | `x` | Non-conducted P wave | ~193 | Not a beat, but explains block or post-PAC pauses. Keep it for pause adjudication |
| excl. | `\|` `~` `+` `[` `]` `"` | Artifact, quality change, rhythm change, VF on/off, comment | — | Use `\|` as a hard-negative noise set |
| Other DBs | `B` → N, `n` → N, `r` → V | BBB-unspecified, SV escape, R-on-T PVC | — | (V) These follow the EC57 class logic. Confirm against the EC57 text before a submission |

2. **Write every S-beat claim on RR features plus morphology, and report S on DS2 with and without record 232** (≈1,382 of ≈1,837 DS2 S beats, M). SVEBs usually have normal QRS morphology, and the published inter-patient S +P is about 38% [S41][S80] (M). Report patient-level bootstrap CIs (non-negotiable #3).
3. **Fold F into V for run counting: an F beat inside a V run neither breaks nor extends the run.** Make no standalone F or Q performance claim, and report their counts only (V, proposed). Clinically, fusion inside a wide-complex run supports VT through AV dissociation.
4. **Flag the canonical DS1/DS2 split for audit.** MITDB has 48 records from 47 subjects, and records 201 (DS1) and 202 (DS2) come from the same subject. This is a small intra-subject leak inside the "gold-standard" split [S01][S41] (M; confirm on the MITDB directory). Drop 202 from DS2, or report the result both ways.
5. **Map MITDB rhythm annotations onto our episode taxonomy:**
   - `(AFIB` → AF and `(AFL` → AFL. These stay separate labels in one "AF/AFL" alarm family, and the claim covers AF only.
   - `(VT` → VT, with the NSVT/sustained split made by duration. `(VFL` → VF/VFL.
   - `(IVR` → slow ventricular rhythm, which is not VT. `(SVTA` → SVT.
   - `(SBR` → sinus brady, which is checked against the extreme-brady rule. `(BII` → 2° AV block, a pause source.
   - `(B` / `(T` / `(AB` → bigeminy/trigeminy, logged as ectopy burden. `(PREX` → pre-excitation, an AF/WCT confounder.
   - `(NOD` → junctional. `(P` → paced, excluded.
   
   MITDB has few sustained VT/VF episodes, so VT/VF episode claims need CUDB/VFDB (and the AHA DB for EC57 claims) [S113] (H/M).
6. **Use these episode definitions as the reference standard (what adjudicators label), separate from the alarm trigger:**

| Episode | Reference definition | Evidence |
|---|---|---|
| **AF** | Irregularly irregular RR and no distinct repeating P waves, for **≥30 s** continuous. Onset is the first beat of the qualifying run. Offset is the last AF beat before ≥30 s of non-AF. Unanalysable time is excluded from both AF and non-AF and counted against coverage | [S88] (M); docs/03 §4 |
| **AFL** | Organised atrial activity (flutter waves) for ≥30 s. Labelled separately | (V) Regular-block AFL defeats RR-irregularity detectors, so it is not claimed unless validated |
| **VT run** | **≥3 consecutive V-class beats, mean rate >100 bpm** (mean RR <600 ms) | docs/03 §4; 2017 VA guideline (new source, M) |
| **NSVT** | VT run lasting 3 beats to **<30 s** that self-terminates | Same as above |
| **Sustained VT** | VT lasting **≥30 s**, or shorter if terminated because of haemodynamic compromise. A patch cannot observe compromise, so the reference uses duration only | Same as above |
| **VF/VFL** | Fibrillatory, flutter or oscillatory ventricular waveform for **≥4 s** | [S21] (H, confirmed via search) |
| **Wide-complex tachycardia, indeterminate** | Adjudicators may not separate VT from SVT with aberrancy, BBB or pre-excitation on single-lead data. **Treat it as VT for safety scoring** | Standard clinical practice ("WCT is VT until proven otherwise") (M) |
| **Pause** | R-to-R interval **≥3.0 s** between consecutive true QRS complexes, with both flanking segments SQI-acceptable. Cause (sinus arrest, exit block, AV block via `x`/BII, post-PAC, AF pause) is labelled separately and may be "indeterminate" on a single lead | 2018 bradycardia guideline (new source, M); [S21] uses ≥4 s for ICU asystole |
| **Extreme brady** | **HR <40 bpm over ≥5 consecutive beats** | [S21] (H) |
| **Extreme tachy** | **HR >140 bpm over ≥17 consecutive beats**. Rhythm-agnostic. The rhythm label (sinus, AF-RVR, SVT, VT) is added by adjudication | [S21] (H) |
| Sinus brady (trend only) | HR <50 bpm. Logged, no alarm | 2018 bradycardia guideline (M) |

7. **Proposed alarm-trigger mapping for CLN-ALM to own and tune.** These are proposals and need cardiologist sign-off (V):
   - **Highest priority:**
     - VF/VFL, detected within ≤10 s of onset [S21][S120].
     - VT with a run of ≥5 V beats above 100 bpm [S21] that persists beyond a short confirmation window (proposed ≥10 s), or that runs above 150 bpm. Do not wait 30 s.
     - Pause at or above a high threshold (proposed ≥6 s).
   - **Medium priority:**
     - Pause ≥3 s.
     - Extreme brady and extreme tachy per [S21].
     - AF with a sustained ventricular rate above 150 bpm.
   - **Event or notification (not an alarm):**
     - AF onset ≥30 s, NSVT 3–4 beats, bigeminy, isolated S/V beats.
   
   The rationale: missing VF, sustained VT or a long pause can kill, while a delayed AF onset notification costs minutes and not lives.
8. **Keep the trigger rate threshold above 100 bpm and log slower runs as IVR/AIVR.** This applies to E-beat runs and slow ventricular rhythms (50–100 bpm). Dropping the threshold mainly adds false alarms.
9. **Require multimodal corroboration for pause and brady alarms where the hardware allows it.** That means two-flank SQI, plus PPG pulse absence and ACC context. Asystole and brady alarms carried a large share of the false alarms in [S21] and [S33] (H), and lead-off or low-amplitude QRS undersensing in patch leads is the dominant mimic. Do not suppress alarms by time of day (for example nocturnal pauses) without an explicit clinical risk decision.
10. **Adjudication SOP:**
    - Two blinded cardiologists or electrophysiologists annotate, and a third breaks ties. Report Cohen's κ per beat class and per episode type, with pre-specified targets of ≥0.8 for AF, VT and pause (V, proposed).
    - The reference uses concurrent Holter with ≥2 leads where possible. PPG claims require a concurrent ECG reference [S41]; docs/07 §6.
    - Beats are matched within ±150 ms [S113]. Episode boundary tolerance is pre-specified (proposed ±2 s).
    - Noise segments are labelled and reported as coverage.
11. **Write these limitation statements into labelling:**
    - Paced patients were excluded from MITDB evaluation, yet they will be present in deployment. Either contraindicate or validate pacing-spike handling.
    - Single-lead patch data cannot support P-wave-dependent diagnoses (AFL versus AF, AV-block type, SVT mechanism, VT versus aberrancy) with 12-lead confidence.
    - The AF claim is "AF ≥30 s"; AFL is not claimed.

**Quantities & assumptions:**
- **Intended use (assumed):** an adult ambulatory single- or two-lead ECG patch, optionally with PPG and ACC, sending alarms to a remote monitoring centre (MCT-like). No bedside responder.
- **MITDB:** 48 records from 47 subjects at 360 Hz [S01] (H). Beat counts are listed in Rec 1 (M).
- **DS2 class totals (de Chazal):** N ≈44,259, S ≈1,837, V ≈3,221, F ≈388, Q ≈7. **DS1:** N ≈45,866, S ≈944, V ≈3,788, F ≈415, Q ≈8 [S41] (M, recalled).
- **CinC-2015 [S21]:** asystole >4 s, extreme brady <40 bpm over 5 beats, extreme tachy >140 bpm over 17 beats, VT ≥5 V beats above 100 bpm, VF ≥4 s. These were confirmed via search against the PhysioNet sources table. The paper text uses equivalent window phrasings: fewer than 5 beats in 6 s, more than 17 beats in 6.85 s, 5 beats in 2.4 s.
- **Rate equivalences:** 100 bpm = RR 600 ms; 40 bpm = RR 1.5 s, so 5 beats span about 6 s.
- **AED goals:** VF Se >90% and NSR Sp >99% (docs/03, [S87], M). These are a floor reference for VF, not our target.
- The 6 s high-priority pause, the 10 s VT confirmation, the 150 bpm thresholds and the κ ≥0.8 target are proposals (V) and need clinical sign-off.

**Cross-domain impacts / conflicts:**
- **TML-data:** must use the committed mapping table, drop or flag record 202, add CUDB/VFDB/AFDB/LTAFDB for episode claims, and keep `x` and `|` annotations rather than discarding them.
- **SIG:** a pause alarm needs a two-flank SQI and a QRS-undersensing check. The T-wave double-count guard is required for extreme-tachy specificity.
- **HWP/SIG:** PPG corroboration of pauses costs LED duty-cycle current, sized by HWP.
- **CLN-ALM:** owns persistence, priorities and false alarms per patient-day. The early VT trigger (before 30 s) raises the false-alarm rate.
- **VAL:** S and F metrics need patient-level bootstrap and leave-one-patient-out (232, 208, 213) sensitivity analyses. Sample sizes for VT/VF/pause episodes are probably the binding constraint.
- **REG:** the "AF ≥30 s, not AFL" claim and the paced-patient limitation shape intended use and the product code [S103].

**Risks:**
- **Critical:** a late or missed VT/VF alarm if the trigger is tied to the 30 s definition.
- **High:** a false pause or asystole from lead-off or undersensing, leading to alarm fatigue [S33].
- **High:** S and F performance overstated by single-patient dominance, or by the 201/202 leak.
- **Medium:**
  - Paced patients in deployment while the evaluation excluded them.
  - AFL missed by RR-based AF logic.
  - WCT misclassification on a single lead.
- **Medium (regulatory):** the guideline thresholds cited here come from ESC 2020/ACC-AHA 2023 [S88] and the 2017/2018 ACC/AHA/HRS guidelines (new sources). Re-verify their versions and wording before submission. This is not legal advice.

**New sources:**
- Al-Khatib SM, et al. 2017 AHA/ACC/HRS Guideline for Management of Patients With Ventricular Arrhythmias and the Prevention of Sudden Cardiac Death. *Circulation.* 2018;138:e272–e391. <https://www.acc.org/Guidelines/Guidelines/2017/10/30/10/45/Ventricular-Arrhythmias-and-the-Prevention-of-Sudden-Cardiac-Death> (M: the NSVT and sustained-VT definitions were not confirmed in the retrieved text).
- Kusumoto FM, et al. 2018 ACC/AHA/HRS Guideline on the Evaluation and Management of Patients With Bradycardia and Cardiac Conduction Delay. *J Am Coll Cardiol.* 2019;74:e51–e156. doi:10.1016/j.jacc.2018.10.044. <https://pubmed.ncbi.nlm.nih.gov/30412709/>; summary at <https://www.cardiosmart.org/news/2018/11/bradycardia-guideline-2018> (M: the <50 bpm and ≥3 s sinus node dysfunction criteria come from the summary).
- PhysioNet/CinC Challenge 2015 alarm definition table (supplements [S21]): <https://physionet.org/content/challenge-2015/1.0.0/sources/>; paper: <https://lcp.mit.edu/pdf/CliffordCinC2015.pdf> (H via search).

**Handoffs & open questions:**
- `tml-biosignal-data-engineer`: implement the mapping CSV, handle record 202, and add the episode databases.
- `cln-alarm-safety-specialist`: set the persistence and priority values in Rec 7 and the false-alarm-per-day budget.
- `val-clinical-validation-scientist`: run episode sample sizes and the adjudication-κ plan.
- `red-evidence-leakage-auditor`: verify the 201/202 same-subject claim and the record-232 dominance.
- `sig-ecg-dsp-engineer`: undersensing and pause SQI.
- **Unresolved:**
  - The exact EC57 wording for `n` and `B`, and the EC57 AF-episode minimum-duration rules. The standard is not in hand.
  - The MITDB counts could not be re-fetched because the proxy refused physionet.org.
  - Whether the intended use includes paced patients or real-time (ICU-like) response.

**Confidence:** medium. The core AAMI mapping, the CinC-2015 alarm criteria and the 30 s AF/VT definitions are well established and partly re-checked. The per-symbol counts, the DS2 composition and the 201/202 detail are recalled rather than re-retrieved. The proposed alarm triggers are clinical-judgement proposals (V) that need sign-off.

Sources: [CinC 2015 sources table](https://physionet.org/content/challenge-2015/1.0.0/sources/) · [Clifford CinC 2015 paper](https://lcp.mit.edu/pdf/CliffordCinC2015.pdf) · [ACC 2017 VA guideline](https://www.acc.org/Guidelines/Guidelines/2017/10/30/10/45/Ventricular-Arrhythmias-and-the-Prevention-of-Sudden-Cardiac-Death) · [2018 Bradycardia guideline (PubMed)](https://pubmed.ncbi.nlm.nih.gov/30412709/) · [CardioSmart bradycardia summary](https://www.cardiosmart.org/news/2018/11/bradycardia-guideline-2018)
