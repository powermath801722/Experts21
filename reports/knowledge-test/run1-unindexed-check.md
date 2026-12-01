# Knowledge-folder check: `tml-biosignal-ml-architect`

Evidence comes from the agent's own tool calls in `reports/knowledge-test/run1-unindexed.stream.jsonl`. Cost $0.70, 99 s, 17 tool calls.

| Check | Result | Detail |
|---|---|---|
| Ran on the assigned model brain | ✅ pass | claude-opus-5-5 (assigned `opus`) |
| Globbed/read its knowledge folder | ✅ pass | first knowledge call at tool call #1 |
| Step 0 order: knowledge before docs/ research | ✅ pass | knowledge #1 vs first docs/ #2 |
| Opened README.md and INDEX.md | ✅ pass |  |
| Opened every uploaded document (6/6) | ✅ pass | all opened |
| Answer names the knowledge files it consulted | ✅ pass | 6/6 uploaded docs named |
| No file claimed as consulted without being opened | ✅ pass | none |
| Flags unindexed uploads as unreviewed (6 unindexed) | ✅ pass |  |
| Answers in persona (Rafael: name or voice markers) | ✅ pass | name absent; voice markers found: baseline, budgets, cascade, cascades, classical, stage |

**Overall: PASS**

## Files the agent actually opened (in order)

1. Glob: `knowledge/tml-biosignal-ml-architect/**`
2. Read: `docs/README.md`
3. Read: `knowledge/tml-biosignal-ml-architect/INDEX.md`
4. Read: `knowledge/tml-biosignal-ml-architect/README.md`
5. Read: `knowledge/tml-biosignal-ml-architect/baselines/baseline-beat-classification.md`
6. Read: `knowledge/tml-biosignal-ml-architect/architectures/ds-cnn-beat-v1-card.yaml`
7. Read: `knowledge/tml-biosignal-ml-architect/architectures/ds-cnn-beat-v1-card.yaml.meta.yaml`
8. Read: `knowledge/tml-biosignal-ml-architect/budgets/budget-nrf52840.csv`
9. Read: `knowledge/tml-biosignal-ml-architect/budgets/budget-nrf52840.csv.meta.yaml`
10. Read: `knowledge/tml-biosignal-ml-architect/decisions/2026-12-01-target-and-latency-constraints.md`
11. Read: `docs/03-model-architectures-and-tasks.md`
12. Read: `docs/05-inference-runtimes-and-operators.md`
13. Glob: `reports/sessions/2026-11-30/**`
14. Read: `reports/sessions/2026-11-30/team/t01-quant-sram-falsealarms.md`
15. Grep: `docs/06-hardware-and-power.md`
16. Grep: `docs/10-sources.md`
17. Grep: `reports/sessions/2026-11-30/single/s03-sqi-vt.md`
