# Checklist: what to look for in a Vue 3 component

Read at step 3 of SKILL.md. Each item gives the signal to look for, why it costs, and the usual fix. An item becomes a finding only when the code shows it (file:line) and the cost is real at this app's scale (see *Calibrating impact*). Grounded in the Vue performance guide [SRC-001] and the Vue style guide [SRC-002]; the project conventions come from the repo's CLAUDE.md.

## Performance: rendering and reactivity

| Signal | Why it costs | Usual fix |
|---|---|---|
| Function call or heavy expression in the template (`{{ formatAll(items) }}`, `.filter()`/`.sort()` inline in `v-for`) | re-run on every render of the component, unlike a computed, which is cached until its dependencies change | move to a `computed` |
| `computed` that mutates (`.sort()` on the source array, pushes to a ref) | side effect inside a getter: extra re-renders, order bugs | copy first (`slice()`), keep getters pure |
| `v-for` without `:key`, or `:key="index"` on a list that can reorder, filter or insert | Vue patches in place: wrong state reuse and extra DOM work | stable business key (`sku`, `id`, `month`) |
| `v-if` on the same element as `v-for` | in Vue 3 `v-if` is evaluated first, so it cannot see the loop variable; often a hidden bug, and the filter re-runs per render | filter in a computed, or wrap with `<template v-for>` |
| Large array or object of read-only API data held in `ref`/`reactive` | deep reactivity proxies every nested property | `shallowRef` and replace the whole value on refresh |
| `watch(..., { deep: true })` on a large structure, or a watcher that only derives a value | deep traversal on every change; a derived value belongs in a computed | watch a precise getter, or use `computed` |
| Child receives a prop that changes on every parent render (inline object/array literal, new function) | child re-renders even when its data did not change | hoist the literal, pass primitives, or compute once |
| Big list (hundreds of rows) rendered at once | DOM cost | pagination, `v-memo` on rows, virtual list only if measured |
| Static subtree re-evaluated (large SVG decorations, labels) | wasted render work | `v-once` for truly static content |
| Fetch in `onMounted` plus a `watch` on the same filters, both firing on load | duplicate network calls | one watcher with `immediate: true`, or a single loader |
| Listener, interval or observer added without cleanup | leak, work continues after unmount | remove in `onUnmounted` |
| All routes imported eagerly in the router; heavy modal always mounted | larger initial bundle and mount time | `component: () => import(...)`, `defineAsyncComponent`, `v-if` on rarely opened modals |

## Code reuse

| Signal | Usual fix |
|---|---|
| Same stateful logic (loading/error/fetch, filter wiring, formatting with currency) in two components or more | composable in `client/src/composables/` named `useXxx`, next to `useFilters` and `useI18n` |
| Same pure helper (date or currency formatting, status mapping) defined in several files | plain module of functions (for example `client/src/utils/`), no reactivity |
| Two or more components with the same template skeleton and styles (modal shell, card, table header) | base component with slots and props; keep differences in the callers |
| Copy-pasted `<style>` blocks | shared stylesheet or the base component's scoped style; global tokens already in `App.vue` |
| Component over about 400 lines mixing several concerns (a view holding charts, tables and modals) | split by concern into child components or composables; size alone is a lead, not a finding |
| Same constant or magic number in several files (thresholds, colors) | one exported constant |

Reuse is worth proposing when the shared part is stable and the copies already drifted or will need the same change. Two similar blocks that serve different purposes stay separate: say so in *Considered and not recommended*.

## Project conventions to respect

- Script styles are mixed: `export default { setup() }` in most views, `<script setup>` in most modals, and the plain Options API in a few files (the inventory script prints each file's style). Converging styles has no runtime gain: report it at most once, as a low-impact reuse item, and only if it blocks a proposed extraction; otherwise list it under *Considered and not recommended*.
- Charts are hand-made SVG, layouts CSS Grid: do not propose a chart or UI library.
- No new state library: shared state lives in composables.
- Translations go through `useI18n`; a reuse proposal keeps translated strings translated.
- No emojis in the UI.

## Calibrating impact

The data is in-memory mock JSON with lists of tens to a few hundred rows. Rate impact for this scale and say when a fix only pays off with more data.

- **High**: visible bug or wasted work on every interaction (wrong key on a reorderable list, duplicate fetches, mutation inside a computed), or duplication across three files or more that already drifted.
- **Medium**: measurable cost on a common path, or duplication across two files likely to change together.
- **Low**: cost only at a larger scale, or tidiness. List low items briefly, after the others.
