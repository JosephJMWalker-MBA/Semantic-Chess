# Semantic Chess — development stewardship

## Invariants
- Canonical legal chess; labels never change movement or results.
- Stable character identity through capability changes.
- Seeded flag topology fixed per game.
- Python remains authoritative; 2D, 3D, and speech are clients.
- Research claims require measured, reproducible evidence.

## Sequence
1. Reliability: persistence, undo, exports, stale-state rejection and automated regression coverage (v0.4 implementation).
2. Playability: verify real browser/GPU and voice interactions; optimize name placement and capture/last-move feedback; improve keyboard and mobile controls.
3. Learning modes: optional flag recall exercises, progressive concealment and location search.
4. Research: versioned experimental protocols contrasting entity and location semantics; preserve null results; no alteration of chess rules without explicit new research scope.

## Admission
Committed code is not evidence of runtime correctness. Record test results and browser playtest observations before declaring releases validated. No telemetry or external publication by default.

## v0.5 cycle
Implemented read-only authoritative replay, atlas, character passports, exact-layout restart, and 2D arrow-key navigation. Next: validate browser interactions and improve 3D label legibility, then pilot optional geography recall.

## v0.6 cycle
Both allegiances, exact-layout side changes, perspective controls, optional opponent narration and browser smoke-test gate. Maintain legacy save compatibility; no changes to standard chess legality.

## v0.7 cycle
Independent flag recognition practice with local progress, similar-flag distractors, adaptive selection and browser isolation checks. Validate first; animation and richer learning measures remain separate follow-ups.

## v0.8 cycle
Corrected final-score transition in flag practice, added presentation-only 3D journey animation and pure snapshot motion-plan tests. Follow-up: real GPU/browser rendering validation and polish before expanding the animation system.

## v0.9 cycle
Durable local snapshot library, automatic archival before replacing games with moves, validated JSON import, content-addressed integrity and browser round-trip checks. No external sync or game-format change. Next: post-game descriptive reports and physical WebGL validation.

## v1.0-rc1 cycle
Read-only descriptive game reports for live and archived records, material balance timeline, transparent definitions and reproducible JSON exports. Stable 1.0 admission requires full regression plus recorded physical WebGL, voice and Stockfish acceptance. Research metrics are descriptive; no intelligence or learning claims.

## Validation harness
Ten automated gates and five physical acceptance gates documented in VALIDATION.md. Full automated evidence and reviewed physical acceptance are required before stable v1.0; no automatic release promotion.

Validation v2 adds independent evidence verification and negative tests; stable release still requires reviewed physical acceptance.

Validation v3 expands G10 to real canvas pointer picking, captures, castling, promotion, interrupted animation, reduced motion and context-loss continuity. No stable-release claim until new evidence passes.

## v1.0-rc2
Owner-directed visual refactor: layered neutral board, occupied flags, current-location shields, independent presets and compact tabbed shell. Preserve all existing game and research capabilities; run validation before further layers.

## v1.0-rc3
Persist display preferences, adjustable tile intensity, focused inspector and latest journey card, 3D check feedback. Expand regression checks before further semantic layers.

## v1.0-rc4
Shield geometry/flag fit, camera and perspective continuity, static shadow reuse, coalesced texture arrivals, hidden-mesh pick rejection. Added browser camera/perspective assertions; no new semantic layer introduced.

## v1.0-rc5
2D pointer drag with threshold, legal-only release, optional committed-move animation, visual capability selection across views, selection feedback. Extend existing browser gates rather than replace them.

## v1.0-rc6
Incremental 2D board/history/atlas reconciliation, bounded verified archive metadata cache, competing-client and killed-server recovery tests, deterministic long-session regression. Preserve current save and evidence formats.

## v1.0-rc7
Isolated deterministic performance observations with raw timing distributions, workload and revision provenance, separate CI artifact. Establish baselines before setting regression budgets or changing algorithms.

## v1.0-rc8
First measured optimization: remove discarded lottery generation during authoritative record replay. Preserve exact saved permutation, full move validation and fresh-game lottery. Record browser timing medians/p95 in CI output as well as raw artifacts. Compare matching benchmark protocol before further optimization.

## v1.0-rc9
Extract board2d, commands and history presentation boundaries; syntax-check modules and add pure interpretation/history tests. Preserve browser integration and benchmark protocol. Subsequent slices: request transport, interaction lifecycle and report/archive panels.

## v1.0-rc10
Extract transport and read-only panels, test exact revision and conflict contracts, preserve modal/request coordination. Next slice: interaction lifecycle and explicit transition boundaries.

## v1.0-rc11
Interaction lifecycle extraction, single-use revision-bound offers, cancellation and castling animation-pair checks. Next: explicit semantic layer extension contract with isolated read-only projections.

## v1.0-rc12
Shared read-only semantic projection contract v1; integrate both renderers, test immutable scalar boundaries, canonical ordering and negative declarations. Additional semantic channels require explicit adapters and validation; creative content remains open.

## v1.0-rc13
Shared evaluation trace, read-only per-square inspector, projected board counts and local diagnostic export. Next: systematic renderer conformance for the declared channels and extension admission documentation, before introducing another creative layer.

## v1.0-rc14
Independent preset and per-square renderer conformance with actual DOM and 3D scene inventory, projected label policy propagation, local hashed evidence. Next: formal extension admission process and a minimal example channel in an isolated test fixture, not a new production creative layer.

## v1.0-rc15
Document extension admission; demonstrate a separate fixture-only channel and adapters. Require and independently reconstruct full conformance evidence from game records. Next: consolidate release readiness, physical acceptance and a baseline before owner-defined semantic expansion.

## v1.0-rc16
Consolidate verified functional and benchmark evidence, isolated physical acceptance guide and explicit owner review hold. Preserve this candidate baseline before further semantic expansion. No stable tag or additional production layer without approval.

## v1.1-rc1 — owner-directed location artwork
Subdued empty-square flags and optional miniature flagpoles in 2D/3D. Preserve full-square look, explicit previous modes, shields and legal indicators. Next: evaluate physical flagpole scale, readability and placement before introducing landmark artwork.

## v1.1-rc2 — digital collector foundation
Introduce the source-controlled appearance catalog, local default and per-character assignment, cross-renderer material integration and persistence/identity tests. Evaluate appearance physically; next explore richer geometry and explicit local opt-in preference observations. No remote data collection or manufacturing commitment.

## v1.1-rc3 — Journey rules pilot
Introduce opt-in time budget, distance costs, dated Ukraine/Russia briefing and revision-bound acknowledgment; preserve standard mode, legal replay and records. Next: measure playability, define elapsed-time policy separately, and explore capture opportunity costs, sourced conflict coverage and optional original travel audio. No current global conflict feed or learning claim.

## v1.1-rc4 — soundtrack and world context
External curated listening links, location browse/follow, persistent conflict indicators and source links; no ads manipulation, playback control or changes to frozen Journey-v1. Next: server-authoritative classical decision clock design, then versioned timing admission and playtest.

## v1.1-rc5 — Journey Classical
Separate server-authoritative 60+30 pilot, persisted turn anchor, elapsed ledger, timeout revision and client display. No pause or undo. Next: physical long-form playtest, travel balance and clock robustness before further costs or soundtrack expansion.

## v1.1-rc6 — owner-directed audio
Tactile procedural cue layer, audition/volume/perspective, local soundtrack file playback and owner Suno links. Next: owner listening and original soundtrack production, measured crossfades and sample-based refinement; character investment accounting remains planned.

## v1.1-rc7 — adaptive music director
Temporary local regional audio catalog, independent volume, explicit start/stop, queued two-deck fades, microphone ducking and bounded resource lifecycle. Next physical audition and authored assets, then material foley and ambiance; no rules changes.

## v1.1-rc8 — material acoustics
Add distinct bounded procedural profiles for each pack, mixed contact/castling and identity-based promotion. Neutral mode and preview; verify source-controlled behavior, then physically audition. Next: character investment ledger and local playtest feedback; original soundtrack still awaits recordings.

## v1.1-rc9 — position score director
Local country/intensity variants, board heuristic and explicit Stockfish-assisted analysis with detached bounded worker. Next: listen to authored variations, evaluate dwell and phrase transitions, then character investment ledger. No game rules changed.

## v1.1-rc10 — community and study foundation
Composer, creative request and track proposal queue, explicit owner moderation, approved local audio, favorites/shuffle and story recap. Next: integrated adaptive approved mixes, compact audio controls and per-event toggles; sourced ticker and opening trainer, then authored middlegame/endgame cases. Production community authentication and public distribution admission remain separate.

## v1.1-rc11 — pattern laboratory
Six verified constructed motifs with color-reversed counterparts, guided and mixed recall, solution arrows and session completion observations. Next: diverse geometries, failed patterns, multi-move tactics and opening repertoire; separate explicit assisted overlays.

## RC12 — recurring geometry and opening curriculum
Expand six tactical motifs to two distinct geometries per side; six opening recall cases with move-order context; local progress and weak-item practice. Next multi-ply authored branches and verified defense trees.

## RC13 — sequenced practice
Correct RC12 startup failure; add named opening routes, tactical refutation and forced two-move mate. Next multiple legal defense branches and opening transpositions; keep progress descriptive.

## RC14 — structure bridge
Four opening-derived plans, three verified transposition pairs, study-only geometry overlays. Next: branching defense trees, multiple valid moves and full plans from structure to conversion.

## RC15 — exhaustive calculation
Add two color variants of a quiet mate-in-two, unique key and complete legal defense proof, explicit branch traversal and completion accounting. Next more geometries, broader goals and bounded deeper proofs.

## RC16 — objective-based strategy
Four quiet-move objectives, multiple valid moves, feature-specific feedback. Next multi-objective tradeoffs, response-aware plans and conversion practice; separate from competitive live play.

## RC17 — Decision Laboratory
Three paired local objectives, preservation and immediate legal-reply counterexample, independent criterion feedback. Next: competing priorities and multi-move conversion; no live changes.

## RC18 — Priority Laboratory
Two incompatible-objective cases, explicit learner priority, local Pareto feedback, fresh alternate attempt. Next: resource-cost comparisons and conversion goals.

## RC19 — Investment Laboratory
Three cost comparisons under frozen Journey quotes, explicit preservation and budgets, local feedback and post-solution comparison. Next: descriptive character history ledger and conversion practice, no new penalties.

## RC20 — character investment history
Read-only per-character and side ledger in live/review/report, no new rules. Next: conversion and contextual storytelling; no extra capture penalty without explicit authorization.

## RC21 — conversion
Four exact mate-in-one conversion studies, minimum capture among mates, full-board resolution and stalemate distinction. Next bounded multi-move conversion and endgame technique.

## RC22 — endgame
Direct opposition, mirrored pawn escort, rook underpromotion and explicit Academy promotion UI. Next deeper mating proofs and coordinated conversion.

## RC23 — coordination
Three named mating studies, verified two-defense ladder and role evidence. Next: consolidate course navigation and deepen multi-move training.

## RC24 — curriculum navigation
Four pathways, grouped modes, next-study recommendation and separate completion/unassisted coverage. No new studies or live changes. Next: post-game study recommendations and deeper repertoire-linked exercises.

## RC25 — post-game reflection
Finished report links to existing studies based on exact opening/structure positions and committed events, with provenance. Next: more precise observable motif detection and retrospective position review; no live advice.
