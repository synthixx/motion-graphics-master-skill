# External motion-design and open-design skill comparison

Date: 2027-01-01  
Scope: public repositories discovered through GitHub search and inspected at source-file level. This is a capability comparison, not a popularity ranking. Star counts are discovery signals only; they do not prove better output.

## Decision summary

**Keep Synthixx Motion Graphics Master as the primary skill. Do not replace it with or install another full motion skill pack.**

The current Synthixx system has a more complete autonomous film-production loop than the focused skill packs inspected: restartable seven-step production, user/producer approval gates, real-asset rules, a working deterministic film engine, camera/depth/ground systems, 2D/3D cost-aware routing, preview-before-final-render, partial repair, encoded-film QA, and an evidence-gated craft-learning ledger. The recent CI run validates code paths and fixture renders; it does not prove that the films are artistically superior.

Some repositories have stronger specialist explanations or broader catalogs. The useful transfer is selective: improve how a film's motion language is directed, how reference techniques are studied, and how creative choices are evaluated. Do not import their entire skill systems, runtime, editor, default style rules or fixed recipes.

## Comparison matrix

| Repository | Actual focus after source inspection | Relative to Synthixx | Decision |
|---|---|---|---|
| [iart-ai/motion-skills](https://github.com/iart-ai/motion-skills) | Broad collection: art direction, animation principles, charts, explainers, typography, Remotion, lower thirds, camera/composition, color, local studio and many specialist packs. | Strongest breadth/catalog competitor. Its art-direction skill gives a concise tone/energy model, Hero/Support/Texture hierarchy, restraint pass and per-shot direction notes. Some prescriptions (one easing family for ~90% of moves, all durations as base-unit multiples, a single transition family) are too rigid as universal cinematic rules. Synthixx has a deeper single-film production and repair pipeline. | **Selective learning only:** project-level motion-language contract and shot-intent vocabulary. Do not adopt the whole pack or its rigid numeric defaults. |
| [LottieFiles/motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | Philosophy-first UI motion: timing, easing, choreography, Disney principles, micro-interactions and state transitions. | A well-organized UI motion reference, not an autonomous cinematic motion-graphics production system. Several concepts are already present in Synthixx motion-craft and motion-language references. | **No install / no wholesale adoption.** Use as a cross-check for UI-motion fundamentals only. |
| [charlie947/motion-graphics-skills](https://github.com/charlie947/motion-graphics-skills) | 15 Claude/Codex skills for launch videos, brand intake, briefs, reference-to-motion, title sequences, effects and exports. Effect recipes are detailed, but share a fixed 8-second loop clock. | Useful production examples and brief discipline, but narrower and more recipe/template-led than Synthixx's open-ended film engine. A fixed loop recipe would constrain non-loop films. | **No skill import.** Borrow only the principle of separating a reference's technique from its brand, copy and palette; this is already covered by existing rules and will be made more explicit. |
| [akais-alt/ai-motion-design-skills](https://github.com/akais-alt/ai-motion-design-skills) | Compact skills for creative direction, cinematic video, kinetic type, logo animation, beat sync, transitions and social video. | Good domain decomposition and concise skill routing; the inspected creative-direction and kinetic-type guidance is introductory and already covered more deeply in Synthixx. | **No import.** Keep as a discovery source for future specialist audits. |
| [kylezantos/design-motion-principles](https://github.com/kylezantos/design-motion-principles) | UI interaction creation/auditing, reduced-motion accessibility, frequency gate, anti-pattern detection and performance. | Stronger on high-frequency UI interaction and reduced-motion auditing; not a cinematic film direction system. | **Out of primary scope.** Revisit only if Synthixx explicitly expands into app/web interaction motion. |
| [SpaceZephyr/awesome-design-for-agents](https://github.com/SpaceZephyr/awesome-design-for-agents) | A large inspiration catalog, including hundreds of motion references with source links, tags, bilingual breakdowns and practice prompts. | Not an executable skill or renderer. Useful as a reference-discovery index; some implementation notes are explicitly inferred rather than observed. | **Use as a lead generator only.** Always inspect the original video; label observation versus inference; never treat a generated prompt as source truth. |
| [ethanplusai/designtaste](https://github.com/ethanplusai/designtaste) | UI/product design research: study several real sites, preserve an existing design-system anchor, transfer techniques, and use eval graders for evidence and quality. | Not motion-specific, but its reference triangulation and technique-transfer evaluation are valuable for art direction. | **Selective process learning:** triangulate references, preserve the user's visual anchor, and evaluate technique transfer rather than copying a style. |

| [frankxai/awesome-motion-design-agent-skills](https://github.com/frankxai/awesome-motion-design-agent-skills) | Multi-skill motion catalog with motion-director, web-motion-auditor, a 0–3 quality rubric, reproducible easing study, package verification and paired-review evals. | Stronger than Synthixx's current benchmark in separating package integrity, harness discovery and instruction effectiveness; its paired review is carefully caveated as a small text-only pilot, not proof of motion output quality. The rubric is UI-weighted and should not be copied wholesale for cinematic films. | **Selective evaluation learning:** replicate skill-vs-baseline tests, record exact environment and preserve blind independent review. Do not import its skill packs or UI rubric as the film quality standard. |

| [Tejashmakwana/motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | Closest direct competitor inspected: brand-specific concept direction, detailed motion/type/transition/world references, a GSAP/HTML seek-safe runtime, frame-analysis gates, blind-review utility and a 716-row precedent library. | Stronger than Synthixx in the granularity of its measured move distributions and its compact brand-ownership test. Its own known-limits document says the corpus is skewed to short SaaS launch moments, many precedent rows are model-decoded and unverified, the taste history has one human rater, and the current generation has no A/B benchmark. Synthixx has a broader autonomous production workflow, user/producer checkpoints, 2D/3D cost-aware routing and a more explicit observed/inferred/unknown reference-grammar workflow. | **Do not replace or install.** Learn the subject-owned concept test and emphasis budgeting. Treat its timing statistics as hypotheses only; validate on Synthixx briefs before considering any numeric default. |
| [zstvns/design-skills](https://github.com/zstvns/design-skills) | An open design-skill system spanning brand audit/strategy, creative direction, art direction, design system, product film and UI motion. Its product-film skill consumes a locked brand system and real product assets, with beat-sheet, stylescape, brand-lead and owner checkpoints. | Stronger in end-to-end brand strategy and visual-identity governance; its product-film skill is narrower and assumes a brand context document, locked logo and Remotion stack. Synthixx is more self-contained for standalone explainers, stories and general motion-graphics films. | **Do not import as a replacement.** Borrow the muse-abstraction and material-boundary thinking when a film is explicitly a brand/product film. Keep the brand-strategy system optional rather than a prerequisite for every film. |
| [lovisdotio/motion2code](https://github.com/lovisdotio/motion2code) | Specialized reference-to-code reconstruction: sample the source video, extract cuts/palette, build seekable SVG/GSAP, render frame-by-frame and compare against the source with pixel differences and loop-seam checks. | More focused on exact recreation and frame-by-frame source fidelity. Synthixx already has reference study, optical-flow diagnostics and observed/inferred/unknown shot grammar, while its main job is original autonomous filmmaking rather than cloning a supplied clip. | **No install.** Consult only when the user explicitly requests a faithful, licensed reference reconstruction; do not let exact recreation become the default creative mode. |

| [RajaskaJanuardani/motion-craft](https://github.com/RajaskaJanuardani/motion-craft) | Remotion production skill with 44 style guides, 103 storyboard templates, camera rigs, scene components, sound and frame-matching QA (SSIM/PSNR). | Has more prewritten style/storyboard inventory and a detailed exact-replication workflow. It is explicitly pair-a-style-with-a-template and requires extensive brief questioning; this conflicts with Synthixx's open-ended, autonomous, non-template creative direction. Its replication QA is useful only for explicit exact recreation. | **Do not import.** The user has explicitly rejected template-led creative work. Keep exact-reference replication as a separate, opt-in mode. |
| [voxell-tech/motiongfx](https://github.com/voxell-tech/motiongfx) | Rust, backend-agnostic deterministic motion framework with declarative scene documents, springs, composable timelines and performance benchmarks. | Stronger in a general-purpose Rust timeline/runtime model, but it is not a complete film direction, Remotion renderer or creative skill. Synthixx already has a seek-safe production runtime and a visual plan layer. | **Watch, do not integrate.** No runtime migration or editor work; revisit only if a measured performance bottleneck justifies a separate prototype. |
| [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) | Google Stitch design-system and UI generation skills, plus Remotion composition setup/checklists. | UI/design-system centric; the Remotion checklist is mostly setup and render completeness, not motion craft. | **No import.** Consult only for Stitch-specific workflows or UI design-system interoperability. |

## What the source review says

### Strongest specialist direction contribution: iart-ai

The motion-art-direction skill explicitly separates creative direction from implementation. It asks for tone/energy, motion language, hierarchy, restraint and shot intent. Its Hero / Support / Texture model is useful vocabulary.

However, its recommendation to make roughly 90% of moves use one signature easing family and to force durations into multiples of one base unit can flatten cinematic motion when different objects have different weight, intent or physical cause. Synthixx must preserve its cause-led motion law and per-object physics. A coherent film language is not the same as one curve everywhere.

### Strongest reference-learning contribution: DesignTaste + SpaceZephyr

DesignTaste requires concrete observations from multiple references to combine into one original product visual, while preserving the host product's design system. Its evaluation material distinguishes actual reference evidence from a list of links or vague mood words.

SpaceZephyr supplies a broad motion inspiration index with source URLs and technique vocabulary. Its individual breakdowns sometimes say "inferred" or "presumed" about implementation. That is useful only when uncertainty stays explicit and the original clip is inspected.

### Strongest UI-motion contribution: Kyle Zantos + LottieFiles

The frequency gate, reduced-motion support, attention hierarchy and anti-pattern heuristics are valuable for interfaces. They should not be generalized into blanket restrictions for cinematic motion. A 500 ms modal and a 500 ms hero camera move are different design problems.

### Strongest effects/recipe contribution: Charlie Hills

The effect pack gives concrete worked examples and strong data/brand integrity in its brief writer. Its shared 8-second loop structure is an implementation recipe, not a universal motion-design principle. Synthixx should continue to invent new compositions and timing structures from the brief.

## Selective changes approved for Synthixx

1. **Project-level motion-language contract:** state emotional intent, energy, motion hierarchy, recurring motion grammar, shot purpose, and deliberate exceptions. This is a flexible design contract, not a rigid global easing preset.
2. **Reference technique-transfer protocol:** study multiple sources by the exact quality needed; inspect actual motion, capture evidence, separate observed from inferred implementation, preserve the user's brand/assets, and recombine techniques into an original visual.
3. **New benchmark:** require a film to synthesize techniques from three distinct references without copying any reference's layout, palette, copy, logo or exact sequence.
4. **No new runtime dependency:** all changes remain documentation and evaluation guidance until a real rendered candidate proves a need for code.

## Non-adoption rules

- Do not install or merge a competitor's entire skill pack into Synthixx.
- Do not copy their default visual style, motion personality presets, effect templates, code, or renderer.
- Do not treat stars, forks, repository claims, or generated sample prompts as proof of quality.
- Do not turn UI motion rules into cinematic rules.
- Do not change existing gates merely to make a new candidate pass.
- Do not claim a visual-quality win until blind human review of rendered films supports it.

## Licences checked

The inspected iart-ai motion-skills, LottieFiles, Charlie Hills, Kyle Zantos, akais-alt, SpaceZephyr, DesignTaste, zstvns/design-skills, motion2code, RajaskaJanuardani/motion-craft and voxell-tech/motiongfx expose MIT or MIT/Apache-2.0 licences; Google Stitch exposes Apache-2.0; FrankX exposes CC0 1.0; motionmaxxing exposes Apache-2.0. This phase imports no source code. Any future code reuse must preserve the relevant licence notices and be reviewed against the exact file's licence and dependencies.


### Strongest evaluation-method contribution: FrankX

The verification guide explicitly distinguishes package correctness, agent discovery, instruction-following and actual rendered quality. Its easing study shares curve functions between interactive and encoded renderers, decodes the final video, samples exact marker positions and reports pixel error. Its paired auditor review records the limitations of a small text-only sample rather than claiming general effectiveness.

Synthixx already has code-level CI and a human-review craft ledger. The useful next step is to strengthen the benchmark's repeated paired trials and environment records. A green CI run remains a technical gate, not an artistic verdict.


### Closest direct competitor: motionmaxxing

The most relevant new comparison is motionmaxxing. Its source contains unusually detailed motion measurements (roughly 4,288 distinct moves across 53 short professional moments), per-role timing distributions, a precedent retrieval script, a seek-safe GSAP runtime, and a blind side-by-side review tool. It also articulates a strong idea-ownership test: if the concept still works unchanged for a competitor, it may be a category idea rather than a brand-owned idea.

Its own known-limits file is unusually candid: the sample is genre-skewed toward 3–7 second SaaS launch moments; many rows in the precedent library are model-decoded and unverified; the prior blind taste history had one human rater; and the current generation has no A/B benchmark. Those caveats matter. The measurements are useful research leads, not universal timing laws.

Synthixx already has its own blind review utility, frame-analysis and reference-grammar tooling, craft-learning ledger, and a broader production workflow. The competitor's blind-review page has a stronger reviewer experience (synchronized playback, frame stepping, separate soundtrack listening and media-mismatch warnings); Synthixx's existing utility is simpler. The selective improvement adopted here is the subject-owned concept test and emphasis budgeting—not the competitor's timing numbers, runtime, style or precedent database. This led to an additive upgrade of Synthixx's own benchmark/blind_review.py: synchronized play/pause/seek/speed, frame stepping from probed FPS, muted-first review, one-at-a-time soundtrack audition and metadata mismatch warnings. The original CLI and scoring contract remain intact; CI must validate the change.


## Additional correction discovered during the comparison

A source-level audit of Synthixx's own motion-language and plan checker found two over-generalized defaults:

- The V2 plan checker required a shot-to-shot Handoff in every mode, even though the film spec described a thread as a creative choice. This has been corrected with explicit continuity modes: linked remains the backward-compatible default; episodic films may use independent cuts when the plan states the unifying thread and gives each cut a reason.
- The motion-language prose discouraged holds longer than about one second, although the rhythm checker itself was calibrated to a specific UI-promo profile. The prose now treats holds as genre- and story-dependent. UI-promo thresholds remain scoped to UI promos; the stillness benchmark explicitly opts out of that profile.

These are not changes to the renderer or a relaxation of QA. They prevent a narrow house style from being mistaken for a universal law.
