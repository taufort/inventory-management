# Journal : vue-component-analysis

Historique des versions, des mesures et des corrections, en ordre chronologique. Lu seulement à la demande (voir `README.md`).

## 0.1.0 (2026-12-10)

- Squelette créé par `scaffold_skill.py`.
- Baseline without the skill (2 requests, one subagent): see design-notes, *Baseline*.
- Added scripts/inventory.py (template leads, script style, duplicated blocks) and its tests (6, passing).
- run_checks.py --run-tests: 7 checks, 0 failed.
- Cold read (cold-reader, 6 questions): all answered from the text; fixed handoff to vue-expert, single-theme requests, cross-file reuse for a single-file scope, likely vs impact, rules of thumb, heading language.
- One run with the skill on "all of client/src" (fresh subagent, about 148k tokens, 26 tool calls): 16 findings with IDs, impact, effort, confidence; impact calibrated to the real data size; dead code routed to /optimize; script-style migration and libraries under "not recommended"; 7 bugs listed apart. Spot-checked: useI18n.js:120 (new computed per call), Dashboard.vue:289 (PurchaseOrderModal unresolved). Single run, no judge: not a measured evaluation.
