# Semantic Chess validation contract v4

## Invocation

From a clean checkout, stop nothing: the harness starts disposable loopback servers on OS-assigned ports and never opens the player's save. Install Python requirements, Node 22, Stockfish (set STOCKFISH_PATH if needed), and validation-only browser packages:

```sh
python3 -m pip install -r requirements.txt
npm install --no-save --no-package-lock playwright@1.51.1 three@0.185.1
npx playwright install chromium
python3 validate.py --profile full
```

On Linux install browser system dependencies with `npx playwright install --with-deps chromium`. `--profile core` omits engine and browser gates and cannot support a full release. Evidence defaults to ignored validation-results/<timestamp>; --out accepts a new directory only. CI uploads evidence even when a gate fails. Missing dependencies fail their gate, not silently pass.

## Automated gates

| ID | Required evidence |
|---|---|
| G01 | Existing Python unit regressions, including all promotions, en passant, castling, storage faults, archive integrity, reports and legacy saves |
| G02 | 256 seeded lotteries and 16 deterministic paired games (up to 100 plies per pair), canonical legality, identities, fixed layouts, replay, automatic termination |
| G03–04 | Client and 3D module syntax |
| G05 | Geography selection and motion-plan tests |
| G06 | HTTP invalid move/origin/stale revision, read-only review/report, invalid import, archive restoration |
| G07 | Real Stockfish UCI over HTTP, both allegiances, turn enforcement, undo |
| G08 | Existing full 2D browser interaction suite |
| G09 | Typed voice-command parser and explicit confirmation, hidden flags, compact viewport |
| G10 | Real Three.js software-WebGL initialization, canvas-pointer selection and moves, capture, castling, promotion, animation interruption, reduced motion, context-loss fallback, screenshots |

The oracle in G02 is python-chess, the same rules library used in production; this is a differential representation test, not independent chess-engine certification. G10 substitutes a deterministic placeholder flag image and locally serves the exact pinned Three.js package in the test browser; it does not certify CDN availability, physical GPU performance, or visual quality. Canvas raycasting is exercised with overhead-camera pointer events; arbitrary camera angles and touch gestures remain physical acceptance. G09 does not certify real speech recognition. The engine test uses the installed Stockfish, not a calibrated strength benchmark.

## Evidence and admission

Each run records commit before and after, tracked worktree cleanliness, environment, profile, per-gate exit codes, times, logs, screenshots and SHA-256 hashes in summary.json. Full automated PASS requires all ten gates to pass against the same clean tracked revision. A core pass is incomplete. No run grants stable release approval automatically. CI setup failure is a blocked run, not successful validation; inspect workflow logs.

Physical acceptance must record commit, device/browser/OS, date, expected and actual observations, evidence paths, and PASS/FAIL/NOT RUN for each item:

| ID | Exercise |
|---|---|
| M01 | Physical GPU: orbit, zoom, flip, click piece/destination, capture, castling, promotion, reduced motion, view switch mid-animation; inspect frame pacing and label legibility |
| M02 | Real microphone: recognized command, incorrect recognition, permission refusal, explicit confirmation, no mutation before confirmation |
| M03 | Speakers: opponent narration, interruption, no self-recognition, disabled setting |
| M04 | Local installed Stockfish: both sides, all difficulty settings, interruption and resume |
| M05 | Real flag artwork: all 64 images render, similar-flag separation, hover/hidden modes, practice image failure recovery |

Record these separately using validation/physical-acceptance.md. Do not mark a manual gate passed from a software screenshot or a code inspection. Stable 1.0 remains on HOLD until full automated pass and reviewed physical evidence. No claims about learning or intelligence follow from validation.

## Evidence verification v2
Run `python3 -m validation.evidence validation-results/<run-directory> --commit <expected-sha>` on a completed full bundle. CI invokes the same verifier before success. It checks exact gate inventory, full-profile success, unchanged commit, clean tracked and nonignored untracked files, required logs/screenshots, complete file inventory and hashes, and all manual gates remaining NOT RUN. Core evidence cannot pass this verifier. This detects missing or changed artifacts against the manifest; it is not a digital signature or proof against an actor rewriting both manifest and artifacts. Historical schema-1 bundles remain historical evidence, not v2-admitted bundles. Use the default ignored output or a directory outside the checkout. No player saves are touched.

## Validation v3 — actual canvas interaction
G10 clicks projected character/location label centers through the pointer-transparent overlay into the real canvas raycaster. It asserts hover identification, selection without mutation, normal move and capture, exact identity destinations after castling and promotion, cancellation by view switch during the travel status transition, reduced-motion completion, and context-loss state preservation. Fixture histories are imported through the actual API in a disposable save. New required screenshots: webgl-capture.png, webgl-castling.png, webgl-promotion.png. Evidence schema 3 prevents a schema-2 bundle from silently satisfying the expanded gate. Tests check final state and synchronization, not frame-by-frame visual fidelity; actual artwork, physical GPU, orbit/zoom/touch and voice remain manual.

## Layered UI regression
G05 includes layer-policy unit checks. G08 asserts 32 occupied plates and shields at startup, hidden default names, 64 plates in Research, no flags/shields in Classic, no server-state changes from presets, and transfer of occupied plate and shield code after a move. G09 uses the Voice and Settings panels; G10 explicitly selects Research to keep projected label centers available for pointer tests. Physical visual acceptance is still required.

RC3 adds G05 negative controls for malformed/unavailable layer storage, G08 custom layer reload/reset and inspector checks, and G10 a Play-mode WebGL screenshot (additional hashed evidence, not a new schema requirement). The physical visual review remains outstanding.

RC4 extends G10 with camera zoom projection changes, angled-tabletop evidence, no state mutation from camera controls and cross-view orientation continuity. These are functional checks; no measured FPS improvement or physical visual approval is claimed.

RC5 extends G08 with illegal drag state preservation, legal drag submission, optional 2D animation completion and promotion cancellation/underpromotion identity checks. G10 uses the actual visual promotion chooser rather than a browser prompt. Mouse events are automated; real touch ergonomics and physical motion quality are not certified.

RC6 adds G01 process-kill recovery and prolonged-session reopen, archive and report checks; G06 races two HTTP clients sharing one revision and requires one success and one stale rejection; G08 verifies stable square/token/atlas/history node identities. Cache tests corrupt a snapshot without changing its size or mtime and require detection. This is not a power-loss simulation or cross-process locking certification. No measured latency or memory improvement is claimed.

RC7 adds statistical/fixture unit tests to G01 and a separate post-validation performance observation step. See BENCHMARK.md for boundaries. Functional admission remains distinct from timing observations; no latency threshold or physical rendering claim.

RC8 adds G01 checks proving that replay, review, undo and same-layout reset do not invoke the lottery, fresh games still do, restored layouts are independently owned, and malformed records/illegal or post-terminal moves remain rejected. Existing invariant and browser gates are unchanged.

RC9 expands G03 to syntax-check the inline controller and six browser modules (G04 remains the separate WebGL check), G05 to pure command proposal/negative-control and history-format checks. G08/G09/G10 and benchmark continue to exercise the same integrated behavior. No evidence schema change.

RC10 adds syntax checks for transport and panels and G05 request-contract tests (revision injection, conflict callback and originating revision, malformed/non-success/network failure, no automatic retry). G08/G09/G10 exercise the extracted panel and transport integrations. No evidence schema change.

RC11 adds interaction syntax and pure move-offer tests (stale revision, blocked context, single use, invalid capability, castle paths), plus browser Escape-during-drag cancellation. Existing promotion, voice, animation and WebGL gates remain intact. Actual microphone and physical touch acceptance remain manual.

RC12 adds projection syntax and G05 tests for all presets, occupied/empty squares, promoted identity, immutable output, deterministic ordering, declared scalar inputs and malformed/duplicate registry declarations. Existing G08/G10 tests exercise renderer integration and the benchmark retains its previous protocol. Physical visual acceptance remains manual.

RC13 adds diagnostic trace parity and malformed-output unit tests to G05, plus G08 opt-in diagnostics, independent square selection, preset counts, JSON download contents, live/history distinction and unchanged server state checks. G03 syntax-checks diagnostics.js. No new evidence schema or latency threshold.

RC14 extends G10 with `browser-tests/conformance.cjs`: independently compute expected inventory from server snapshot and explicit preset rules; compare actual DOM content/opacity and settled scene mesh identity/location, texture map code, shield attachment and label metadata. Covers five initial display configurations and seven game/view transitions, each over 64 squares in each renderer. Retains `renderer-conformance.json` in hashed evidence. This is not a pixel oracle, actual flag CDN check or physical visual approval. Existing functional and benchmark gates remain unchanged.

RC15 changes full evidence schema to 4. Required renderer-conformance.json schema 2 and extension-admission.json are hash-checked and independently validated in validation/conformance.py; Python legally replays the exact 12 scenario records, reconstructs each inventory and checks four detached extension cases. G05 covers isolated explicit channel schemas; G10 runs the detached example. Negative evidence tests rehash invalid inventories and require rejection. Historical schema 3 bundles require their matching historical verifier. No physical or creative admission claim.

RC16 adds validation.benchmark_evidence and validation.readiness. Full functional schema remains 4; benchmark schema remains 1. The combined readiness record checks both revisions, full gate inventory, benchmark hashes, exact fixture, workload counts and recomputed statistics. It is always HOLD_PENDING_PHYSICAL_AND_OWNER_REVIEW. Negative unit tests cover rehashed invalid timing, fixture and missing artifacts. See RELEASE_READINESS.md for isolated physical acceptance; no automatic promotion or universal speed threshold.

v1.1-rc1 updates renderer-conformance artifact to schema 3: location style is independently checked, Play empty flags are 20% and occupied flags 36%, and a flagpole scenario joins the existing twelve cases. The functional summary remains schema 4; use the matching revision verifier for historical artifacts. Browser smoke checks custom style persistence, opacity transitions and diagnostics. Actual appearance remains physical acceptance.

v1.1-rc2 adds collection syntax and G05 catalog/persistence/identity tests. G08 exercises mixed collections, reload, movement, historical review and reset; G10 checks actual 3D material values, cross-view assignments, promotion and capture continuity, reset and unchanged server state. A collector screenshot is retained in the hashed bundle. Existing conformance and readiness schemas remain unchanged; these tests do not establish aesthetic quality or demand.

v1.1-rc3 adds G01 Journey tests for quote, acknowledgment, replay, review, undo, archive/report-compatible state, time-budget termination and castling travel; G06 tests server-enforced acknowledgment and round-trip; G08 tests cancel, commit and historical budgets. Standard conformance remains separate. Physical balance, learning and emotional experience are not established.

v1.1-rc4 adds soundtrack pure selection/link tests, authoritative context location replay tests, G08 external-link inspection, read-only location focus and cost marker checks, G10 Journey pointer selection/acknowledgment and 3D context markers after conventional conformance. Real playback, aesthetic effect and classical elapsed timing are not established.

v1.1-rc5 adds deterministic clock ledger/start/increment/timeout/replay tests, fake-time session persistence and stale revision checks, HTTP timed start/commit/undo denial/review and browser clock start/commit/reload coverage. Physical timing, wall-clock adjustment and long-form balance remain acceptance items.

v1.1-rc6 adds G03 soundscape syntax, G05 cue selection, validation, storage and fake Web Audio lifecycle, G08 real browser opt-in, preview, commit, mute, historical silence and owner link persistence. Tests inspect scheduled cues, not acoustic quality. Physical speakers/headphones and original recordings remain unverified.

v1.1-rc7 adds mixer routing, catalog bounds, deterministic transition/duck/release and failure unit checks; G08 uses synthetic silent WAVs to exercise real browser media, transition on accepted Journey move, review invariance and explicit stop. Silent fixtures are not a listening test. Physical acoustics, mobile volume handling and owner music remain unverified.

v1.1-rc8 extends G05 with bounded/distinct profiles, mixed contact and persistent-identity event resolution, and G08 with independent audition, per-character arrival, actual mixed-material capture, victim perspective and neutral fallback. Acoustic quality is not established by oscillator scheduling tests; evaluate on physical speakers/headphones.

v1.1-rc9 adds G01 mood classification and bounded detached worker tests, G05 music variant resolution and visible-board heuristic, G07 real Stockfish score admission/nonmutation and G08 local intensity assignment. Physical music quality, engine signal usefulness and balanced game experience remain unverified.

v1.1-rc10 adds local catalog persistence, approval/withdrawal/denial tests, HTTP pending isolation and nonmutation, JS composer/playlist/story tests and browser submission/story checks. Actual rights, listening quality, production authentication and full public community deployment are not established.

RC10 follow-up adds explicit CLI moderation integration: missing attestations fail closed, approved test bytes and SHA-256 match, withdrawal denies retrieval, and the browser exercises favorite-only playback with a synthetic silent WAV. All operations use disposable validation storage.

RC11 adds G01 legality and motif-property tests, G05 orientation/coordinate tests, G06 isolated read-only study checks and G08 interactive solve/reveal/mixed mode with unchanged live state. Training efficacy and physical UI quality remain unverified.

RC12 corrects RC11 skewer bitboard assertion, expands motif property tests to 24 tactical positions, tests opening prefix and named alternatives, JS progress validation/priority and G08 opening recall plus mixed-label hiding. Full workflow remains required; no learning-efficacy claim.

RC13 corrects alternate discovered-attack geometry; validation failures now print bounded log tails to CI. G01 checks authored sequence replay, forced defense and trap checkmate; G06 checks isolated step requests; G08 checks multi-decision opening, temporary trap board, return and final completion accounting. No learning-efficacy claim.

RC13 repair: actual CI failure was malformed alternate-skewer FEN; correct rank width and add regression for literal widths, intended skewer and optional-module failure isolation. Core state and clock must remain independent of failed curriculum admission. Full Python/browser tests still required.

RC14 builds on validated RC13 checkpoint ee02fcc3. G01 checks legal structure moves and equivalent position keys for alternate paths; G05 checks pawn geometry; G06 isolated structure admission; G08 verifies overlay, assisted accounting and transposition presentation. Full workflow required; no claim of strategic evaluation or learning efficacy.

RC15 builds on RC14 full pass dd56aa39. G01 enumerates unique key and complete defenses for both colors, exact expected White branches and all terminal responses. G06 verifies branch response and live nonmutation. G08 verifies both defenses, intermediate board/disabled input, no premature completion, explicit reset to next defense and final credit. Independent proof-of-learning and physical UI testing remain outside CI.

RC16 builds on RC15 full pass. G01 checks exact accepted move sets and all legal candidates, objective counts, reveal and illegal/retry distinction. G05 course selection; G06 alternative solutions and live nonmutation; G08 objective feedback and progress. Learning effectiveness and strategic generality remain unverified.

RC17 adds exact accepted sets, primary-pass/secondary-fail alternatives, actual legal capture counterexample and no-mutation tests; browser tests independently exercise paired feedback, failure retention and first-try accounting. Full validation pending; no learning efficacy claim.

RC18 builds on RC17 full pass. Tests enumerate exact eligible successful moves, incompatibility, admission, dominance and other-priority retry; HTTP and browser tests verify declaration, lock, reconsideration and live nonmutation. Full validation pending.

RC19 builds on RC18 full pass. Tests enumerate all legal candidates, exact optimal sets, cost component equality with Journey quotes, context evidence and no mutation; browser checks preservation and context feedback. Full validation pending.

RC20 builds on RC19 full pass. Tests cover identity, capture/en passant, revisit, promotion, castling with context, replay/undo, report equality, bounded budget clamp and Classical clock separation. HTTP and browser verify report and inspector including captured characters. Full validation pending.

RC21 builds on RC20 full pass. Unit tests independently enumerate legal mating moves and verify minimum capture, material temptation, stalemate and piece counts. HTTP/browser verify outcomes and unchanged live game. Full validation pending.

RC22 builds on RC21 full pass. Tests cover opposition, both colors of the escort, exact reply, all legal promotion outcomes, cancellation and failed-attempt retention in browser, HTTP isolation. Full validation pending.

RC23 builds on RC22 full pass. Tests validate complementary mate positions, role evidence, complete legal defenses, all final candidates, step bounds, browser completion and live isolation. Full validation pending.

RC24 builds on RC23 full pass. JS tests check partition, tier ordering, current-study avoidance and progress semantics. Browser smoke checks four pathways, cross-course continuation, free practice and mixed-mode concealment; existing live-state equality checks retained. Full validation pending.

RC25 builds on RC24 full pass. Tests cover report nonmutation, deterministic replay, unfinished exclusion, exact position keys, catalog IDs, transpositions, full-board mate, and direct browser study entry. Full validation pending.
