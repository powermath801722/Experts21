# Automated expert sessions

Run 2026-12-01 08:49 with `scripts/team/run_sessions.py`. Each file holds the prompt and the full answer.
These are **unreviewed agent outputs**: they are not knowledge until a human curates them into `knowledge/<agent>/` per its README.

**Total:** 19 sessions · 19 ok · $80.00

| ID | Asked | Status | Time | Cost | Specialists consulted |
|---|---|---|---|---|---|
| [s01-ep-taxonomy](single/s01-ep-taxonomy.md) | `cln-cardiac-electrophysiologist` | ok | 185s | $0.8890245999999999 | — |
| [s02-ecg-dsp-chain](single/s02-ecg-dsp-chain.md) | `sig-ecg-dsp-engineer` | ok | 291s | $1.0933454 | — |
| [s03-sqi-vt](single/s03-sqi-vt.md) | `sig-sqi-fusion-engineer` | ok | 109s | $0.4268976 | — |
| [s04-calibration-set](single/s04-calibration-set.md) | `tml-quantization-engineer` | ok | 120s | $0.6101363999999999 | — |
| [s05-tcn-on-tflm](single/s05-tcn-on-tflm.md) | `emb-ml-runtime-engineer` | ok | 230s | $0.9737461000000001 | — |
| [s06-battery](single/s06-battery.md) | `hwp-power-characterization-engineer` | ok | 158s | $0.7010853000000001 | — |
| [s07-sample-size](single/s07-sample-size.md) | `val-biostatistician` | ok | 134s | $0.5831622 | — |
| [s08-pccp-list](single/s08-pccp-list.md) | `reg-pccp-specialist` | ok | 158s | $0.7360882 | — |
| [s09-ble-ota-stride](single/s09-ble-ota-stride.md) | `sec-device-security-architect` | ok | 144s | $0.7799388 | — |
| [s10-audit-claim](single/s10-audit-claim.md) | `red-evidence-leakage-auditor` | ok | 55s | $0.3402784 | — |
| [s11-positioning](single/s11-positioning.md) | `prd-clinical-product-strategist` | ok | 113s | $0.6941212 | — |
| [s12-lookup-optical](single/s12-lookup-optical.md) | `cln-optical-physiology-specialist` | ok | 58s | $0.454203 | — |
| [t01-quant-sram-falsealarms](team/t01-quant-sram-falsealarms.md) | `orchestrator` | ok | 998s | $10.943005600000005 | tml-quantization-engineer, tml-biosignal-ml-architect, emb-ml-runtime-engineer, hwp-power-characterization-engineer, sig-sqi-fusion-engineer, cln-cardiac-electrophysiologist, val-biostatistician, red-adversarial-ml-tester, reg-pccp-specialist, red-evidence-leakage-auditor, reg-pccp-specialist |
| [t02-validation-latency-battery](team/t02-validation-latency-battery.md) | `orchestrator` | ok | 692s | $5.8816353999999995 | val-clinical-validation-scientist, cln-cardiac-electrophysiologist, tml-biosignal-data-engineer, val-biostatistician, val-fairness-shift-analyst, sig-sqi-fusion-engineer, hwp-power-characterization-engineer, red-evidence-leakage-auditor |
| [t03-hipaa-fda-exposure](team/t03-hipaa-fda-exposure.md) | `orchestrator` | ok | 650s | $6.0890718999999995 | reg-regulatory-strategist, sec-privacy-governance-officer, sec-device-security-architect, reg-pccp-specialist, red-device-pentester, red-adversarial-ml-tester |
| [t04-ppg-af-fairness](team/t04-ppg-af-fairness.md) | `orchestrator` | ok | 1741s | $19.116132599999997 | cln-optical-physiology-specialist, sig-ppg-motion-engineer, sig-sqi-fusion-engineer, tml-biosignal-ml-architect, hwp-low-power-hardware-engineer, hwp-power-characterization-engineer, cln-cardiac-electrophysiologist, val-biostatistician, val-biostatistician, val-fairness-shift-analyst, val-clinical-validation-scientist, reg-regulatory-strategist, prd-clinical-product-strategist, red-evidence-leakage-auditor |
| [t05-deterioration-partition](team/t05-deterioration-partition.md) | `orchestrator` | ok | 831s | $14.752250199999999 | cln-hemodynamics-physiologist, cln-alarm-safety-specialist, sig-sqi-fusion-engineer, cln-optical-physiology-specialist, tml-biosignal-ml-architect, hwp-power-characterization-engineer, emb-firmware-architect, sec-device-security-architect, sec-privacy-governance-officer, reg-pccp-specialist, val-clinical-validation-scientist, red-adversarial-ml-tester, red-evidence-leakage-auditor, prd-systems-architect |
| [t06-teacher-student-npu](team/t06-teacher-student-npu.md) | `orchestrator` | ok | 832s | $10.9136893 | tml-distillation-scientist, tml-quantization-engineer, emb-ml-runtime-engineer, hwp-power-characterization-engineer, emb-verification-engineer, sec-device-security-architect, reg-pccp-specialist, red-evidence-leakage-auditor, prd-systems-architect, cln-cardiac-electrophysiologist |
| [t07-postmarket-drift](team/t07-postmarket-drift.md) | `orchestrator` | ok | 350s | $4.0223227999999995 | val-fairness-shift-analyst, val-biostatistician, emb-firmware-architect, sig-sqi-fusion-engineer, cln-cardiac-electrophysiologist, reg-quality-risk-engineer, reg-pccp-specialist, prd-clinical-product-strategist, red-device-pentester, red-adversarial-ml-tester, red-evidence-leakage-auditor |
