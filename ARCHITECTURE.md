# Browser presentation boundaries (RC9)

The server owns the game, legality, persistent identity, revision checks and durable records. Client modules receive snapshots and display settings; none has permission to write a game.

| Component | Responsibility | Dependency boundary |
|---|---|---|
| index.html inline controller | Request orchestration, live/review selection, revisions, modal confirmation, animation coordination | DOM and explicit module calls |
| board2d.js | Incremental square/token rendering, pointer/click/focus callbacks | Read-only position, layer settings, callback interface; no fetch |
| board3d.js | Three.js tabletop, camera, pointer picking and committed journeys | Snapshot, presentation options, choose/fail callbacks |
| commands.js | Parse text into legal-move proposal using server-supplied moves | Pure snapshot input/output; no DOM/network |
| history.js | Move description and incremental history list | Events, presentation settings and review callback |
| layers.js | Presets, flag/label policy and browser-local preferences | Local display only |
| geography.js | Flag practice | Read-only board geography; local practice progress |
| journey.mjs | Committed transition planning and interpolation | Before/after snapshot; no mutation |

## Extension rule

A new visual/semantic layer should first define its inputs and explicit display policy. It must not infer permission to commit moves, replace the authoritative layout, or reinterpret chess legality. Preserve persistent character IDs across views and promotions. Avoid browser-global mutable state inside new rendering modules; pass data and callbacks through the controller.

RC9 is a deliberately bounded extraction. The inline controller still owns drag, promotion, voice lifecycle, archive/report and settings orchestration; CSS remains in index.html. Further splits should be separately validated. No framework or build-system dependency introduced.

## RC10 — transport and panel boundary
`transport.js` accepts injected fetch, revision reader and conflict callback. It emits errors and snapshots but never adopts state or retries a potentially committed move. The controller accepts a conflict snapshot only if the originating revision is still current. `panels.js` renders archive rows, report chart/tables, inspector and latest journey from explicit DOM destinations and data; actions are callbacks. Modal lifecycle, archive mutation, report loading/export and busy-state ownership remain in the controller. This deliberately separates presentation from authority without creating a new global store.

## RC11 — interaction lifecycle
`interaction.js` owns 2D pointer gestures, ghosts, cancellation and optional animation, receiving a context reader and callbacks instead of application globals. It also exposes pure revision-bound, single-use move offers for typed/spoken commands and promotion. Offers are discarded on consumption, invalid revision, blocked context or lost legality; the server remains authoritative and checks revision again. View changes and rendering cancel transient visual work. A speech result from a previous committed revision is discarded. No automatic retries or mutation authority move into the presentation module.

## RC12 — semantic projection contract v1
`projection.js` defines source-controlled layer declarations: unique ID, unique supported channel, explicit scalar inputs and a projection function returning null or a validated channel-specific object. The registry imposes canonical channel order (plate, shield, character, country, coordinate), copies declared scalar inputs into frozen objects and freezes outputs. Both board renderers now consume the built-in projection for existing semantic marks. It contains neither revision nor legal moves nor mutable game references. The 2D CSS and 3D label/camera adapters still handle visibility and composition; the board/piece geometry and gameplay indicators remain renderer-owned. Registry code is trusted application code, not a JavaScript sandbox or user-supplied plugin loader. A new visual channel requires an explicit schema, stacking placement and renderer adapters; no arbitrary dynamic loading, no persisted schema change, no implicit write authority. Existing local presets remain the activation controls. Invalid declarations/output fail closed. No new creative layer is introduced.

## RC13 — semantic observability
The registry exposes inspect(source) using the same evaluation and validation path as project(source). It returns immutable ordered traces of the declared inputs and validated output, including null for inactive channels. diagnose(snapshot, options, square) adds displayed ply, selected square identity, display preset and board-wide non-null projection counts. It omits revision, legal moves, full history and arbitrary source fields. `diagnostics.js` displays this evidence in a collapsed-by-default Inspector section, with an independent square selector and explicit local JSON download. No network request, telemetry, game mutation or saved preferences are introduced. Counts measure projected output, not visible pixels, texture success, hover visibility or GPU behavior. Evaluation occurs only while the diagnostic section is open (on render, toggle, selection and export). The trust boundary remains source-controlled code, not a sandbox.

## RC14 — renderer conformance
The 2D adapter exposes persistent character IDs, piece symbols and label policies on rendered DOM nodes. The 3D adapter exposes a detached scalar inspection of the settled scene (actual mesh location, texture-map identity, material opacity, shield attachment and label entries), returning null during motion or inactive/failed state. Its label visibility now uses each projected label's declared policy. The conformance harness computes expected values independently from authoritative snapshot fields and explicit preset definitions; it never uses the projection registry as the expected oracle. It compares all 64 squares in both representations across presets, custom overlays, ordinary moves, captures, history review, castling, promotion and view re-entry, and records per-case inventories. This verifies constructed objects and metadata with mocked texture content, not visual quality, real-world flags or GPU pixels.

## RC15 — extension admission
See EXTENSION_ADMISSION.md. The registry factory supports explicitly supplied additional source-controlled channel schemas; these append to the composition order and cannot replace built-ins. Extra outputs must be flat finite scalar objects and pass exact-key and semantic validation. The production registry stays fixed. The isolated fixture uses detached DOM and Three.js objects only; it is not a production adapter or plugin. Full evidence schema 4 requires independent Python reconstruction of renderer inventories from legally replayed records and verification of the four extension fixture cases.

## RC16 — baseline stewardship
No runtime architecture changes. Independently verified functional and performance evidence is consolidated at the same revision; physical observations and creative admission remain owner-reviewed decisions. RELEASE_READINESS.md defines the boundary.

## v1.1-rc1 — location artwork adapter
Subdued is a new plate activation policy: all locations remain projected and empty intensity is capped at 20%. Projection code and opacity remain unchanged in shape; locationStyle selects a source-controlled renderer adapter (plate or pole). The 2D pole is decorative CSS; the 3D marker is a fixed square-local group with a short pole and aspect-preserving camera-facing flag, excluded from picking. This is an alternate representation of the same country, not an added ontology. Diagnostics export the artwork choice separately. Future landmark adapters must undergo extension admission, including visual and picking checks.

## v1.1-rc2 — collectible appearance boundary
`collections.js` owns trusted immutable pack definitions, browser-local preference normalization and the studio controls. Renderers resolve appearance against persistent character ID plus current symbol/allegiance, independent of semantic location projection. 2D content keys include pack ID; 3D recreates a model when symbol or appearance changes and applies the same resolution during promotion. The scene inspection exposes detached material values for browser checks, not mutable objects. No new game authority or telemetry.

## v1.1-rc3 — governed rule extension
Journey is not a presentation layer. Server-side journey_rules.py freezes a pilot policy; Game quotes and charges committed moves, checks required acknowledgment IDs before mutation, derives balances by replay, and retains separate v2 records. Standard records remain v1. The client presents quotes, costs and sourced briefings; all input paths share confirmation. Budget outcome overrides conventional outcome at exhaustion. No live feed, client-supplied costs, wall-clock enforcement or Stockfish in Journey. See JOURNEY_MODE.md.

## v1.1-rc4 — narrative companion
Journey state derives conflict locations from the fixed policy and layout, not from currently legal moves. Both renderers add noninteractive cost markers independent of decorative overlays. Soundtrack selection is read-only browsing and links only; no game-state authority, player APIs or external fetch until user follows a link.

## v1.1-rc5 — timed policy boundary
Game owns deterministic decision balances and record v3. Session refreshes a durable timeout on API access; ordinary reads leave revision unchanged. Server samples the clock at request admission, never accepts client elapsed time. Browser extrapolates samples and refreshes on a timer/visibility, never adjudicates. Existing untimed records and projection contract unchanged. See JOURNEY_CLASSICAL.md.

## v1.1-rc6 — soundscape boundary
Soundscape is local presentation only: explicit audio unlock, independent cue engine, committed move transition from the controller, local file object URLs, constrained Suno links in browser storage. No move authority, external playback API or audio data upload. Audio selection is independent of game records and rule policy.

## v1.1-rc7 — local music director
music-director.js selects a live arrival or explicit manual slot, resolves local file catalog with General fallback, and owns two media decks with serialized crossfades. The presentation module never alters game or clocks; reviews render historical state while audio observes live state. Each deck owns and revokes its own object URL. Suno links remain separate browser-local metadata. No external playback API.

## v1.1-rc8 — acoustic profile resolution
Soundscape maps the current collection assignment for the event's actor, captured identity and castling rook to bounded procedural voice parameters. No square/territory inference or stored game changes. Captured identities are resolved from the event, not a missing board piece. Listening perspective determines primary contact. Pure voice plans allow tests independent of audio hardware.

## v1.1-rc9 — optional score analysis boundary
ScoreWorker runs at most one detached board analysis in a worker, with revision-bound coarse result only. Serial HTTP handler remains the sole game mutation authority. Browser opts in explicitly, discards stale score requests, and resolves local music variants independently of game state. Default geography mode issues no score requests. No save changes.

## v1.1-rc10 — community authority boundary
Independent SQLite catalog, HTTP submit/read approved only, owner terminal moderation with explicit rights/listening attestations and local recording digest. No HTTP approval or pending listing. Playlist and position-responsive mixer are mutually exclusive. Story is pure presentation derived from displayed history. Game record and rules unchanged.

## RC11 academy boundary
academy.py owns authored FENs and intended solutions, with read-only catalog/attempt endpoints independent of live session. academy.js renders isolated glyph board, solution arrows and ephemeral practice counts. No fabricated semantic identities, game mutations or engine advice.

RC12 Academy distinguishes tactics and opening courses; opening positions derive from legal prefix replay; stable IDs and local normalized progress remain independent of live game records. Mixed recognition hides the answer-bearing selector.

RC13 Academy sequences replay authored prior steps server-side from the isolated study FEN. The UI holds current practice step, never modifies the live game, and shows a temporary refutation board for the explicit trap. Named opening branches have scripted replies, not arbitrary analysis or a full repertoire graph.

RC13 repair: optional Academy import occurs only at study endpoints. Failed catalog construction is logged and returns HTTP 503; it cannot prevent normal server initialization or alter live state. Catalog validation remains mandatory in G01 and Academy integration gates.

RC14 extends the existing Academy course registry with structure studies. Server validates legal prefix replay and transposition keys; browser derives structural relationships from displayed study pieces. No engine or live state mutation.

RC15 Academy admits a bounded two-ply-goal proof by exact enumeration of legal first moves, defenses and immediate mates on detached boards. Browser displays each verified defense and retains branch-transition state locally; no live authority or external engine calls.

RC16 strategy.py supplies bounded local predicates for detached study boards. Catalog admission verifies at least two matching moves. Existing Academy endpoint delegates strategy attempts to predicate evaluation; no rule or record changes.

RC17 decision_lab.py composes strategy predicates with explicit preservation conditions and enumerates legal opposing captures for the one-reply safety criterion. Existing Academy dispatch remains stateless; browser feedback renders two independent criteria. No game authority or scoring integration.

RC18 priority_lab.py evaluates binary objectives and dominance among eligible legal quiet moves only. The study endpoint accepts an explicit priority parameter for this course and rejects it for other courses. Browser declaration locks during each attempt; no new live state or save format.

RC19 investment_lab.py composes strategy predicates with frozen Journey quote on a detached fixed study map. Catalog admission requires genuine alternatives and a feasible optimum. No clock or game-session writes, no acknowledgment synthesis.

RC20 investment_ledger.py derives a versioned read-only ledger from committed events and canonical roster. Session state and review include it, report schema v2 includes the same ledger, portable game record unchanged. Side-level charged and assessed totals are distinct.

RC21 conversion_lab.py evaluates legal moves on detached study boards; mating goal takes precedence over capture minimization. No live changes or record mutation.

RC22 endgame_lab.py defines bounded geometric/promotion objectives on detached boards. Sequence replay validates the sole legal reply at admission; promotion picker sends explicit UCI suffix. No game record or live changes.

RC23 coordination_lab.py evaluates detached boards with explicit technique constraints and final-position geometric evidence. The existing branch traversal renders both ladder defenses; no live authority or game-record mutation.

RC24 is a browser-only curriculum organization layer over the existing Academy catalog and stable local progress IDs. Pure pathway/progress/recommendation helpers have no authority over chess, grading or game records. Direct free practice remains available.

RC25 study_recommendations.py is independent of the optional Academy import. Report schema v3 adds a versioned descriptive link set for finished records, with exact evidence and bounded position matching. Browser opens selected catalog ID on the existing study board. Stable portable record and live state unchanged.
