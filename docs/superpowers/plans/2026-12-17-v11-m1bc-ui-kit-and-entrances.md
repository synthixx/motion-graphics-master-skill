# V11 M1-B/C — UI Fidelity Kit, Material Motion, Renderer Entrances Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace fake/placeholder UI and the uniform fade-up with real-fidelity app chrome, material-aware timing and designed entrances.

**Architecture:** `assets/kit/ui.tsx` holds presentational chrome that fills its parent box (so every part drops into a `SharedElement` state). `MAT` presets in `mg.tsx` turn a material into duration + ease. The visual-plan renderer's nine kinds share one `enterStyle()` instead of nine copies of fade-up, and text scales with the object.

**Tech Stack:** Remotion 4.0.550, React 18 (`react-dom/server` for markup tests in Node), TypeScript 5.6.

**Spec:** [docs/V11_MASTER_PLAN.md](../../V11_MASTER_PLAN.md) — §2 A3/A4, §6 M1-B and M1-C rows, draft §8.2 material table.

## Global Constraints

- Every UI part fills `width/height: 100%` of its parent and takes real content props; no grey placeholder bars, no lorem.
- Sizes derive from one `u` prop (short side of the frame); no 1080 constants.
- No emoji in visible copy (film_lint). No new dependency.

## Review Focus

1. **RTL message text** — `MessageBubble`/`Composer` pass `dir` through. Pinned by Task 1 markup test.
2. **Long content** — bubble/notification text must ellipsize or wrap inside the box, never overflow. Pinned by Task 2 fixture sheet.
3. **Existing visual-plan fixtures** — `VisualPlanSmoke` must still render after the renderer change. Pinned by Task 4.
4. **Unknown material name** — `matDur` throws with the valid list. Pinned by Task 3.
5. **30 fps** — `matDur` scales with fps. Pinned by Task 3.

---

### Task 1: ui.tsx — real-fidelity chrome

**Files:** Create `assets/kit/ui.tsx`; Modify `tests/remotion-worlds-smoke/selfcheck.mjs` (run `uiSelfcheck`), `tests/remotion-worlds-smoke/tsconfig.json` (include).

**Interfaces — Produces:** `Window({u, title, theme?: 'light'|'dark', sidebar?: ReactNode, children})`, `Composer({u, text?, placeholder, dir?, accent})`, `MessageBubble({u, name, text, time?, avatar?: string, mine?: boolean, dir?, accent})`, `Notification({u, app, title, body, time, icon?: ReactNode})`, `SearchBar({u, query, placeholder})`, `Dock({u, icons: ReactNode[]})`, `AppIcon({u, bg, children})`, `Cursor({u, press?: number /*0..1*/})`, `uiSelfcheck(render: (el) => string): void`.

- [ ] **Step 1: Failing markup test** — `uiSelfcheck(renderToStaticMarkup)` asserts: `MessageBubble name="Mia" text="Ready to ship?"` markup contains `Ready to ship?` and `Mia`; `dir="rtl"` appears when passed; `Window title="#launch"` contains `#launch`; `Notification` contains title and body; no markup contains `lorem`.
- [ ] **Step 2: Run** `node selfcheck.mjs` — Expected: FAIL (`uiSelfcheck` missing).
- [ ] **Step 3: Implement the components.**
- [ ] **Step 4: Run** `node selfcheck.mjs && npm run typecheck` — Expected: `kit selfcheck ok`, exit 0.
- [ ] **Step 5: Commit.**

### Task 2: UiKitSmoke fixture

**Files:** Create `tests/remotion-worlds-smoke/src/UiKitSmoke.tsx`; Modify `Root.tsx`, CI (render + sheet artifact).

- [ ] **Step 1:** A 4 s, 60 fps one-take: desktop `Window` with sidebar + three `MessageBubble`s, a `Notification` that is born from the dock icon (`SharedElement`), `Cursor` press with `Ripple`, `SearchBar` typing via `TypeOn`. 1080×1920 and 1920×1080.
- [ ] **Step 2: Run** typecheck, render both, `rhythm_check --profile ui-promo` — Expected: PASS; contact sheet shows no overflowing text.
- [ ] **Step 3: Commit.**

### Task 3: Material motion presets

**Files:** Modify `assets/kit/mg.tsx`, `assets/kit/continuity.tsx` (selfcheck).

**Interfaces — Produces:** `MAT: Record<'heavy'|'glass'|'chip'|'paper'|'metal'|'type'|'liquid', { mul: number; ease: Ease; overshoot: boolean }>`, `matDur(px: number, mat: keyof typeof MAT, fps: number): number` (= `durFor(px, MAT[mat].mul, fps)`, throws on unknown material).

- [ ] **Step 1: Failing asserts:** `matDur(400,'chip',60) < matDur(400,'heavy',60)`; `matDur(400,'glass',30) * 2 ≈ matDur(400,'glass',60)` (±1 frame); unknown material throws; only `chip` has `overshoot: true`.
- [ ] **Step 2–4:** RED, implement, GREEN.
- [ ] **Step 5: Commit.**

### Task 4: Renderer entrances and text scale

**Files:** Modify `assets/kit/visual-plan-renderer.tsx`, `schemas/visual-plan.schema.json` (optional `enter`, `from`).

**Interfaces — Produces:** `enterStyle(spec, p: number): React.CSSProperties` — `spec.enter` `'scale'` (default: scale 0.9→1 with `M.softLand`, opacity reaches 1 by p = 0.35, no translate), `'from'` (`spec.from` box → own box), `'rise'` (legacy fade-up, opt-in only), `'none'`. `TextStack` font size = `clamp(w * 0.085, 28, 140)`. `DeviceFrame` shows `spec.src` screenshot or its text content; grey placeholder bars removed.

- [ ] **Step 1: Failing asserts in `visualPlanRendererSelfcheck`:** default `enterStyle({kind:'paper-sheet'}, 0.5).transform` has no `translateY`; `enter:'rise'` keeps it; opacity at p 0.35 is 1.
- [ ] **Step 2–4:** RED, implement across all nine kinds, GREEN; `grep -c "translateY('" visual-plan-renderer.tsx` → only inside `enterStyle`'s `rise` branch.
- [ ] **Step 5:** Render `VisualPlanSmoke` at 0.25 and look at its sheet. Commit.

### Task 5: Docs

- [ ] `references/continuity.md` gains the UI kit + `MAT` table; `visual-rendering.md` documents `enter`; CHANGELOG; SKILL.md net +0 lines. Install selfcheck PASS. Commit.
