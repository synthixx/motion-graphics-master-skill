# Architecture and Product Decision Log

Record durable decisions here. Add newest decisions at the top. Do not silently reverse a decision; add a new entry with rationale and migration notes.

## D-001 — Preserve the existing production pipeline
**Date:** 2026-12-30  
**Decision:** Improve the visual engine and creative craft without rebuilding the established end-to-end workflow.  
**Reason:** The existing skill already produces useful videos; the current objective is stronger and more varied visual output.  
**Consequence:** All seven production steps, current CLI contracts, templates and legacy Storymotion remain protected.

## D-002 — Treat technique research as evidence, not imitation
**Date:** 2026-12-30  
**Decision:** Extract reusable mechanisms from references and rebuild original scenes.  
**Reason:** A reference can demonstrate multiple techniques, but copying its exact artwork or shot sequence is neither necessary nor acceptable.  
**Consequence:** Every technique record includes timestamp, evidence, confidence, mechanism, implementation recipe and originality boundary.

## D-003 — Capability labels must be evidence-backed
**Date:** 2026-12-30  
**Decision:** Use NATIVE, COMPOSABLE, NEW PRIMITIVE, EXTERNAL and NOT VERIFIED consistently.  
**Reason:** A prompt description is not an implementation.  
**Consequence:** NATIVE requires source and test evidence; visual capabilities also need render inspection before quality claims.

## D-004 — Deterministic rendering is a core contract
**Date:** 2026-12-30  
**Decision:** New time-dependent effects must be deterministic and seek-safe.  
**Reason:** Interactive preview, resumable render and distributed rendering require stable frame output.  
**Consequence:** Use explicit stable seeds; avoid frame-to-frame mutable simulation unless state is reproducibly derived or cached with validated checkpoints.

## D-005 — Keep main protected
**Date:** 2026-12-30  
**Decision:** All current programme changes remain on `train/round-1`.  
**Reason:** Owner requested safe development without disturbing the production baseline.  
**Consequence:** No merge, release or main-branch mutation without explicit owner approval.
