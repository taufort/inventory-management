# Notes de conception : vue-component-analysis

Historique des versions et des mesures : `meta/journal.md`, à ne lire qu'à la demande.

Rationale de conception en état présent et registre des écarts assumés. Non chargé à l'exécution : audit et maintenance uniquement (voir `README.md`).

## Type, curseur, profil de capacité

- **Type** : technique (procedure: scope, evidence, checklist, verification, fixed report). Costliest failure to prevent: a vague or speculative report (unverified items, impact overstated for a small mock dataset, style migrations sold as performance) that cannot be handed to vue-expert item by item.
- **Curseur** : model-led analysis, human-led decision. The skill reports, the user picks IDs, vue-expert applies.
- **Profil de capacité** : non mesuré. Written for the session model (frontier); not tested on a compact model.

## Baseline (2026-12-10)

A general-purpose subagent without the skill answered two realistic requests (Dashboard.vue alone, all of client/src). Strong on content: real file:line evidence, real bugs, sound reuse proposals (BaseModal, data-fetch composable). Gaps the skill targets: no impact, effort or confidence per item; no IDs for handoff; bugs, dead code and perf mixed in one list; a recommendation to converge on `<script setup>` presented as an improvement; a "100 template lines" threshold attributed to the project without a source. The skill's added value is structure, calibration and repeatability more than detection.

## Matrice de qualité responsable

| Dimension | Pertinente ? | Ce qu'elle veut dire ici | Comment l'honorer | Comment la propager |
|---|---|---|---|---|
| Responsabilité, transparence et explicabilité | oui | each item traceable to code | file:line evidence, confidence label | step 4, step 5 (Evidence line) |
| Vie privée et données | non | reads source code only, no personal data | none needed | none |
| Autonomie, non-manipulation et recours | oui | the user decides what to change | report-only, user picks IDs | step 5 *Next step*, end condition |
| Propriété intellectuelle | partielle | public repo; checklist paraphrases the Vue docs | no copied text, source named | none |
| Authenticité | sans objet | no content presented as human-written | none | none |
| Diversité et équité | sans objet | no people are described or rated | none | none |
| Honnêteté intellectuelle et véracité | oui | no implied measurements, impact at real scale | "nothing was run" line, confirmed/likely, calibrated impact | step 4, report header |
| Qualité de conception | oui | proposals fit project conventions | conventions section of the checklist | step 3 |
| Inclusivité | sans objet | developer-facing technical report | none | none |
| Accessibilité | partielle | the report is Markdown read in a terminal or editor | table plus headings, short lines | step 5 template |
| Compréhensibilité | oui | a developer acts on each item without re-analysis | why it costs, proposed change per item | step 5 *Details* |
| Expérience utilisateur | oui | short, ranked, actionable report | summary first, order by impact then effort, empty sections omitted | step 5 |
| Localisation | partielle | report language | English unless the user writes in another language | step 5 |
| Neutralité et indépendance | oui | no push toward libraries or styles | library and style suggestions go to *Considered and not recommended* | step 4 |
| Sobriété | oui | reading ~7 000 lines costs tokens | script gathers leads first; scope argument narrows reading | steps 1-2 |
| Sécurité | partielle | script reads local files only | script writes nothing, no network; described in step 2 | step 2 |
| Transmissibilité | oui | maintained by others in a public repo | design notes, tested script, checklist separate from procedure | none |

## Écarts assumés

- **License left "à définir"**: the repository has no license file; choosing one for the repo is the owner's decision. Re-test: when the repo gets a license, align the field and add LICENSE.txt.
- **Author is the organization**, without a personal email, because the repo is public.
- **Semantic audit with judge and full evaluation against the model alone not run at creation**: replaced by one baseline run, one run with the skill and a cold read. Condition to re-run: before sharing outside this demo.

## Décisions en vigueur

- Report only, no edits (user decision, 2026-12-10).
- Scope: argument, else all of client/src (user decision, 2026-12-10).
- Location: project `.claude/skills/` (user decision, 2026-12-10).
- Bugs found along the way are listed briefly, not dropped, because the baseline showed they are often the most valuable output.
