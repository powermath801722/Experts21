---
name: alarm-logic-design
description: "Design alarm and episode logic for ECG/PPG monitors: persistence and hysteresis, clinical episode definitions, priorities, technical vs physiological alarms, and alarm-condition delay. Use when converting model outputs into alerts or notifications."
metadata:
  id: SK19
  research: "docs 03, 07"
  sources: "S33, S88, S89, S119"
  artefact: "Alarm specification"
---

# Alarm Logic Design (SK19)

## Procedure
1. Episode definitions: AF ≥30 s [S88]; pause ≥3 s; VT = ≥3 consecutive V beats at >100 bpm (sustained ≥30 s); extreme brady/tachy thresholds as clinically specified.
2. Temporal logic: majority or median over k windows; hysteresis (e.g., declare AF after 3 of 4 positive 30-s windows, clear after 2 negative); HMM smoothing where useful.
3. Gate on SQI. Abstain rather than alarm on poor signal.
4. Priorities (IEC 60601-1-8 [S119]): high (VT/VF/asystole), medium, low, and **technical alarms** (lead-off, poor signal, low battery, link lost).
5. Specify the alarm-condition delay per alarm type and measure it.
6. Set the false-alarm budget (per patient-day) jointly with sensitivity floors. Use Drew 2014 (88.8% false arrhythmia alarms [S33]) as the cautionary baseline.

## Checks
- [ ] Life-threatening rhythms never suppressed by persistence logic beyond the specified delay.
- [ ] Every technical failure maps to a technical alarm.
- [ ] Alarm delay and false alarms/day measured.

## Output
Alarm specification: table of alarm type × definition × logic × priority × delay × target false-alarm rate.

## References
`docs/03` §4; `docs/07` §3.
