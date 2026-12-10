---
name: "vue-component-analysis"
description: "Analyzes the structure of Vue 3 components and reports ranked, evidence-backed optimizations for rendering performance and code reuse, without editing any file. Use when asked to review, audit or analyze Vue components or views for performance, re-renders, reactivity cost, component size, duplicated logic or refactoring into composables or shared components, even without the word optimize. Do not use for applying the changes (vue-expert agent), dead-code cleanup across frontend and backend (/optimize command) or general code review (code-reviewer agent)."
license: "à définir"
metadata:
  author: "Ippon Technologies"
  version: "0.1.0"
  date: "2026-12-10"
---

# Vue component analysis

Goal: a ranked report of performance and code-reuse improvements for Vue 3 components, where every item points to the code, states its real impact at this app's scale, and can be handed to the vue-expert agent by its ID. This skill reads and reports; it edits no file, because changes to `.vue` files go through vue-expert (project CLAUDE.md) and the user picks what to apply.

## 1. Set the scope

- A file or folder named in the request: analyze it. For reuse, still run the script on `client/src` and keep only duplicated blocks that involve the named files, because duplication only shows up across files.
- Nothing named: analyze `client/src` (views, components, composables, `main.js`).
- A request about one theme only ("perf issues", "what can be shared"): cover that theme; mention the other in one summary line at most.

State the scope in the first line of the report.

## 2. Gather mechanical evidence

Run, from the repo root:

```bash
python3 .claude/skills/vue-component-analysis/scripts/inventory.py <scope>
```

It reads the `.vue` and `.js` files under the given paths, writes nothing and makes no network call; it exits with code 2 if a path does not exist (check the path and rerun). It prints line counts per block and the script style of each component, the composables and child components each imports, template leads (missing or index `:key`, `v-if` with `v-for`, deep watchers) and blocks of identical code found in several places. Every line is a lead to confirm by reading, not a finding. If Python is unavailable, collect the same facts with `wc -l` and `grep`, and say so in the report.

## 3. Read and analyze

Read `references/checklist.md` now: it lists the signals, the project conventions to respect and how to rate impact. Then read every file in scope in full; for duplicated blocks, open each location the script gave.

Look for two things:
- **Performance**: work repeated on each render, reactivity heavier than the data needs, list keys, watchers, fetch patterns, bundle size and lazy loading.
- **Code reuse**: logic, helpers, template skeletons and styles copied across components, and components that mix several concerns.

Bugs noticed along the way (broken component, wrong calculation, stale state) are worth reporting even though they are outside the two themes: list them in their own short section, without analyzing them further.

## 4. Check each finding before keeping it

For each candidate:
1. Re-open the cited lines and confirm the code says what the finding claims; drop it otherwise.
2. Rate impact (high, medium, low) for this app's data size, as the checklist defines, and effort (S: under an hour, M: half a day, L: more).
3. Rate confidence: **confirmed** when the code alone proves it, **likely** when it depends on runtime behavior that was not measured. A likely finding can still be high impact; say in its *Why it costs* line what would confirm it (a profile, a network trace). Nothing is run or profiled by this skill: say so once in the report rather than implying measurements.

Prefer five solid findings over twenty speculative ones. A suggestion that only changes style, or that adds a library the project avoids, goes to *Considered and not recommended* with one line of reason.

## 5. Write the report

Use this structure, in the language of the user's request (translate the headings too):

```markdown
# Vue component analysis: <scope>

Static reading of <N> files; nothing was run or profiled.

## Summary
<3 to 5 lines: the most valuable changes and the overall state.>

## Findings
| ID | Theme | Impact | Effort | Confidence | Location | Finding |
|---|---|---|---|---|---|---|
| P1 | Performance | High | S | confirmed | `client/src/views/Orders.vue:106` | <one line> |
| R1 | Reuse | Medium | M | confirmed | 5 modals, see details | <one line> |

## Details
### P1. <title>
- Evidence: <file:line, and a short quote of the code when it helps>
- Why it costs: <one or two sentences, at this app's scale>
- Proposed change: <what to do, naming the composable or component to create when relevant>

## Bugs noticed (outside scope)
- `<file:line>`: <one line>

## Considered and not recommended
- <suggestion>: <reason>

## Next step
Pick the IDs to apply; they will be implemented through the vue-expert agent.
```

Order findings by impact, then by effort (high impact and small effort first). The effort sizes and the line or row counts in the checklist are rules of thumb for this repo, not measured thresholds. Use `P` for performance and `R` for reuse IDs. Omit an empty section rather than writing "none", except *Findings*.

The skill ends when the report is delivered, without applying any change, even a small one, because the user decides what to change. When the user then names IDs, the session delegates those items to the vue-expert agent with each item's details (evidence, proposed change); that work is outside this skill.
