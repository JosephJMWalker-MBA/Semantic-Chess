# Semantic Chess

Same game. Same mathematics. Different ontology.

A standard chess environment with persistent named characters and 64 named flag locations. Inspired by Crownline's authoritative engine and evidence-driven development. Promotion changes capabilities, never identity.

Development candidate RC60: local two-player or Stockfish browser game; Python rules engine using python-chess. [Start an isolated playtest](RC60_RETURN_AND_ACCEPTANCE.md). Stable release remains on hold pending same-revision validation and physical owner review. No AI strength or semantic-learning claims are established.

Run `python3 -m pip install -r requirements.txt`, then `python3 serve.py` and open http://127.0.0.1:8766. Run `python3 -m unittest discover -v` for tests.

See RULES.md for representation and research boundaries. See [RELEASE_READINESS.md](RELEASE_READINESS.md) for the current candidate, verification instructions and physical acceptance. Stable v1.0 is not admitted.

## v0.2
- New game draws a seeded flag lottery; similar flag groups cannot touch, even diagonally. Seed is visible and accepted by reset API for reproduction.
- Flag labels: always, hover/keyboard focus, or hidden. Responsive board uses viewport and container sizing.
- Voice: click Listen in a supporting browser, allow microphone, say "Eva to Japan" (choose an actually legal destination), review and confirm. Typed commands use the same parser. Browser speech recognition may use an external service; no continuous listening. For promotion say "Jack to America as queen" where legal.
- Stockfish: on macOS run `brew install stockfish`; select Stockfish, choose your side and New game. Set STOCKFISH_PATH if not on PATH. The human can play either side; engine moves use the selected difficulty preset. Engine failure is explicit and retryable; no silent fallback. 

## v0.3 — 3D tabletop
Choose Board view → 3D tabletop. The original 2D view remains available without resetting the game or lottery. Procedural Three.js meshes, lighting, shadows, flag textures, selectable pieces and legal destination rings are presentation-only. Drag to orbit; scroll or pinch to zoom; flip, overhead and reset-camera controls are available. Flag label visibility applies in both views. Use 2D for keyboard square selection. Three.js is loaded from a pinned CDN version (same version as Crownline); WebGL and internet are required for 3D. Failed initialization falls back to 2D. Restart the local Python server after updating to enable the JS route. Browser/GPU visual and interaction validation is pending.

## v0.4 — durable gameplay
- The local server autosaves the current game after every successful mutation and resumes it on restart. The default save is .semantic-chess/session.json (ignored by Git); SEMANTIC_SAVE_PATH overrides it. Do not run multiple servers against one save. An invalid save blocks startup without overwriting the file.
- Undo replays the prior legal history, preserving identities, promotions, captures and flag mapping. In Stockfish mode undo returns to the preceding human turn where possible.
- Export standard PGN for conventional analysis or versioned JSON for exact semantic replay (layout, seed and moves). JSON import and automatic snapshot archiving are available from v0.9. Replay this layout starts a new game with the same seed.
- Stockfish presets: Casual skill 2 / 150 ms, Standard skill 10 / 250 ms, Challenge skill 20 / 750 ms. These are not calibrated Elo ratings. Settings apply on new game.
- Last move blue, selection gold, legal destination green, capture destination amber. Both views use authoritative state.
- Stale mutations from other tabs are rejected; the client refreshes state before retrying.
- Run tests locally with `python3 -m unittest discover -v`. Browser/GPU and microphone testing remain manual.

## v0.5 — world atlas and game review
Use the timeline or click a history entry to inspect an earlier legal position. Review is read-only; return to Live to resume. The atlas locates a named flag and the character passport shows all 32 identities, including captured characters, their current capability, visits and captures. Highlighting is shared across the 2D and 3D boards. Arrow keys navigate the 2D board; Enter/Space selects. Replay this layout now preserves the exact saved layout rather than regenerating from seed. The atlas and passports are optional aids, not a measured learning intervention. Restart the server for this version.

## v0.6 — both allegiances
Play White or Black against Stockfish. When you choose Black, Stockfish opens and the board faces your side. Flip the 2D or 3D view at any time without modifying the game. Undo returns to the prior human decision and does not remove the computer's opening move when you play Black. Existing version-1 saves without a side field remain readable as White. Optional computer narration uses browser speech synthesis, is off by default, and is suppressed while speech recognition is active. Reopening a saved position where the computer is due attempts to resume its turn; failures remain retryable. The browser smoke tests exercise the 2D gameplay path against the actual local server; WebGL and microphone hardware remain manual.

## v0.7 — flag practice
Open World atlas & characters → Practice flags. Identify flags in ten-question rounds with four named choices. Similar-looking flags are preferred as distractors, unseen flags are prioritized, and previously weaker flags are selected first after coverage. Rounds avoid repeated flags. Practice statistics are local to this browser, can be cleared, and never alter the chess game, server save or layout. Flag artwork requires internet access; failed images can be retried without scoring. This is recognition practice, not a validated mastery measure or spaced repetition system. Restart the server for the new script route.

## v0.8 — animated journeys
In 3D tabletop mode confirmed moves glide across the board; knights use a higher arc, captured characters shrink away, both castling pieces travel, and promotion replaces the pawn geometry with a brief pulse without replacing its identity. Character labels follow moving pieces. The controller waits for each optional visual transition before requesting a computer reply. Review, undo, resets and view changes snap to authoritative state. Disable Animate journeys or use the operating system's reduced-motion preference. WebGL context loss falls back to 2D. No animation is required for legal play or saves. Pure motion-plan tests cover persistent identity, capture, castling, promotion and discontinuities; physical WebGL playtesting remains outstanding. Restart the server for the new module route.

## v0.9 — game library
Open Game library to save or resume exact game snapshots, or import a previously exported Semantic Chess JSON record. A game with moves is automatically archived before reset, import or archive resume replaces it. Import validates the full legal move history and exact 64-location bijection before replacing anything. Archive files are local, content-addressed by SHA-256, deduplicated and verified before loading. Corrupt snapshots remain untouched and are counted as unreadable. The default archive directory is .semantic-chess/session.json.archive; back up that directory and session.json separately. No cloud sync, deletion UI or PGN import. Identical snapshots share one entry; library entries are snapshots, not necessarily distinct games. Restoring a computer-due position leaves its next move pending until requested. Restart the server for the new routes.

## v1.0-rc1 — descriptive game reports
Open Game report during live play or Report beside an archive snapshot. Compare both allegiances' journeys, distinct landing locations, captures, checks, original minor-piece development, material and promotions. A material-balance timeline uses conventional piece values, not Stockfish evaluation. Reports are read-only and export as versioned JSON tied to the exact canonical record SHA-256. An archived report does not resume or alter the current game. No intelligence score, territory-control claim, learning-effect claim, or engine move-quality assessment is implied. Restart the server for the new route. Release candidate only: full regression and physical 3D, microphone and Stockfish playtesting must be recorded before a stable 1.0 claim.

## Validation harness
See [VALIDATION.md](VALIDATION.md). Run `python3 validate.py --profile full` after installing validation dependencies. Evidence includes per-gate logs, screenshots and a commit-bound JSON summary. Test servers are disposable and isolated from the player save. Stable release admission remains manual.

## v1.0-rc2 — layered tabletop
Play is the quiet default: neutral squares, flags beneath occupied squares only, country shields, no persistent names. Shields indicate current location, not allegiance. Learn, Research and Classic presets are available; Settings exposes independently stackable square flags, shields, country names, character names and coordinates. The six sidebar panels separate inspection, history, atlas, learning, voice and settings. New game opens setup; the actual New game / lottery button commits the reset. The 3D shield is attached to the moving character, facing the camera; it adopts the destination flag when the committed move is rendered. No save or rules changes. Restart the server for the layer module route. Physical visual acceptance remains pending.

## v1.0-rc3 — presentation refinement
Custom layer combinations and named presets persist in local browser storage. Adjust flag intensity from 10–85% independently of shield visibility; both renderers share the value. Reset layers restores Play without affecting the game. The inspector includes the selected location flag and follows the last committed destination; the latest journey card reflects the displayed historical or live position. Check is highlighted in both renderers. No changes to game records, rules or server persistence. Browser storage refusal falls back to in-page preferences.

## v1.0-rc4 — tabletop craftsmanship
Beveled shield frames with an inset aspect-preserving flag in 3D, smaller inset shields in 2D, restrained metallic board trim, tabletop and overhead camera buttons and bounded zoom controls. Switching back to 2D preserves perspective after a 3D flip, including fallback. Texture arrival repaint is coalesced per animation frame; static camera/hover changes reuse existing shadows and hover updates only labels. Hidden shield meshes are excluded from pointer hits. These are presentation-only changes. Physical appearance and performance still require local observation.

## v1.0-rc5 — direct manipulation
Drag a movable 2D character onto a highlighted legal destination, or continue using click/tap and keyboard selection. Invalid releases never submit a move; Escape clears selection. Settings can disable dragging or enable optional 2D movement animation (off by default); system reduced-motion is respected. The server still commits every move before animation. Both renderers use a visual promotion chooser with cancel and all four legal capabilities. Selection feedback gives the number of distinct legal destinations. No chess or save-format changes. Touch-device and physical visual acceptance remain pending.

## v1.0-rc6 — endurance and continuity
The 2D board retains its square buttons and only replaces changed square content. History entries and atlas options are reused where possible. Archive listings still read and verify every snapshot digest, but keep a bounded process-local cache of validated metadata to avoid repeated replay. Restoring a snapshot always performs full legal replay. New tests cover a deterministic prolonged session, periodic reopen/review/archive/report checks, forced server process termination after an acknowledged move and competing HTTP writes with a shared revision. No save format changes. These checks are not proof against sudden power loss or filesystem failure; multi-server access to the same save remains unsupported.

## v1.0-rc7 — performance observability
Run `python3 benchmark.py` after installing validation dependencies, or add `--backend-only`. See [BENCHMARK.md](BENCHMARK.md). A fixed workload measures Python state/replay/report/transaction time, cold and warm archive metadata listing, browser selection and committed move latency, and software-WebGL camera dispatch. Raw timings, fixture and environment are retained separately from functional admission. No live saves, telemetry, universal latency budgets or FPS claims.

## v1.0-rc8 — evidence-driven replay optimization
Saved records already contain an explicit country permutation. Restoring, undoing, reviewing and reopening archives now initialize directly from that validated layout instead of running the seeded lottery and immediately discarding its output. Every replayed move is still checked for legality, terminal state and persistent identity. Fresh games still run the lottery. Added negative controls for invalid records and exact legacy layout preservation. The same benchmark protocol is rerun; timing improvement is not assumed until evidence is available.

## v1.0-rc9 — architectural modularity
Extracted 2D rendering, move-command parsing and history presentation into explicit modules. See [ARCHITECTURE.md](ARCHITECTURE.md). The controller retains authoritative request/confirmation flow; modules receive snapshots and callbacks. No new game rules, save changes, dependencies or semantic layers.

## v1.0-rc10 — controller decomposition
Transport now has an explicit injected revision/conflict interface and no automatic retry. Archive, report, inspector and journey DOM presentation live in a separate module. Modal lifecycle and mutation remain controller-owned. Restart the server after updating to serve the new modules. No save or chess-rule changes.

## v1.0-rc11 — interaction lifecycle
Extracted 2D drag and animation lifecycle into `interaction.js`. Typed/spoken confirmations and promotion choices are revision-bound, single-use offers. Stale speech results are ignored; gesture and motion cleanup is centralized. Chess rules, save format and display presets are unchanged. Restart server to serve the new module.

## v1.0-rc12 — shared semantic projection
Both 2D and 3D now consume a versioned semantic projection for location plates, shields, character/country labels and coordinates. The source-controlled registry declares scalar inputs, validates outputs and fixes channel order. No third-party code execution, no new semantic layer, no saved-game changes. See ARCHITECTURE.md. Restart the server after updating.

## v1.0-rc13 — semantic observability
Open Inspector → Layer diagnostics to examine a square's declared inputs and validated outputs, including inactive channels, and the projected count for each channel across the board. The independent selector works without moving characters and follows the displayed historical or live snapshot. Export a local JSON evidence file. Diagnostics are collapsed by default and do not send telemetry or modify a save. Projected counts are not pixel-visibility claims. Restart the server after updating.

## v1.0-rc14 — renderer conformance
The existing WebGL acceptance gate now compares both renderers' actual settled inventories against an independently calculated expectation for all 64 squares. Includes Play/Learn/Research/Classic, custom controls, ordinary moves, capture, review, castling, promotion and view re-entry. Retains `renderer-conformance.json` as hashed evidence. No new player-facing feature, rules or save changes.

## v1.0-rc15 — extension admission
A source-controlled channel extension contract and an isolated executable fixture demonstrate registration, projection, trace, detached 2D/3D adapters and activation lifecycle. No new production layer. See [EXTENSION_ADMISSION.md](EXTENSION_ADMISSION.md). Full evidence schema 4 now requires and independently checks conformance and extension artifacts; previous schema 3 bundles use their matching historical verifier.

## v1.0-rc16 — release-readiness consolidation
Independently verify functional and benchmark evidence at the same clean revision. Generate a separate HOLD readiness record, without tagging or admitting stable release. Detailed isolated physical acceptance and owner review instructions. No runtime feature expansion.

## v1.1-rc1 — navigable locations and miniature flags
Play now keeps every country visible: occupied flags at 36%, empty flags at 20% (or less if the intensity slider is below 20%). Select Settings → Location artwork → Miniature flagpole to try a compact alternative in both renderers. The flagpole is a location-artwork adapter, not a new game entity; it never blocks selection. Explicit Occupied only, All squares and Off remain available. Existing custom preferences retain their chosen flag policy and default to full-square artwork. Future landmark artwork can use the same location representation boundary. No save or rules change.

## v1.1-rc2 — Collector Studio
Open Collections to select Heritage, Art Deco or Porcelain and optionally assign different appearances to individual named characters. Browser-local preferences are independent of chess records and location overlays; they persist through reloads and follow persistent identity through promotion. The first packs are material studies sharing familiar piece silhouettes. Restore Heritage clears assignments. No telemetry, purchasing or physical products. See [COLLECTOR_STUDIO.md](COLLECTOR_STUDIO.md). Restart the server after updating.

## v1.1-rc3 — Journey pilot
Settings → Rules → Journey pilot → New game (or Replay this layout). Two human players share the familiar chess rules but each has a 5:00 abstract travel budget, committed-move costs and a dated conflict acknowledgment pilot. Standard mode is unchanged. See [JOURNEY_MODE.md](JOURNEY_MODE.md). Restart server after updating. Journey JSON records require this version or later; PGN is lossy. No wall-clock countdown yet.

## v1.1-rc4 — Soundtrack & reflection
Follow the latest arrival or browse a country in Soundtrack. Two verified musical references and one owner remembrance link open directly on YouTube; no embed or autoplay. Journey displays persistent +15s context markers on both boards, a dated reminder and source links. Standard mode has no conflict markers. Classical elapsed-time rules are planned separately. See [SOUNDTRACK.md](SOUNDTRACK.md).

## v1.1-rc5 — Journey Classical
Settings → Rules → Journey Classical · 60+30 → New game or Replay this layout, then Start clock. Separate 60-minute decision clock with 30-second increment and existing 5-minute travel budget. No pause or undo; briefing, music browsing, reload and server downtime count. Server enforces timeout on access; JSON v3 persists timing. Standard and untimed Journey remain available. See [JOURNEY_CLASSICAL.md](JOURNEY_CLASSICAL.md). Restart server after updating.

## v1.1-rc6 — soundscape audition
Soundtrack now includes explicit opt-in tactile effects, separate volume, shared/White/Black capture perspective, preview controls, local audio playback and browser-local Suno links by location. Original procedural cues are initial prototypes; no bundled soundtrack yet. See [AUDIO_DIRECTION.md](AUDIO_DIRECTION.md). Restart server after updating.

## v1.1-rc7 — adaptive local music mixer
Assign local audio recordings to General or individual countries in Soundtrack. Start explicitly; follow latest live arrival or manually choose a slot. Two looping decks transition over three seconds, using the General fallback or silence. Independent volume and stop, microphone ducking, no files uploaded. Local audio assignments clear on reload; Suno links still persist separately. No bundled soundtrack. See AUDIO_DIRECTION.md.

## v1.1-rc8 — material acoustics
Enable effects in Soundtrack and audition neutral, Heritage, Art Deco and Porcelain. Equipped collector appearances now determine procedural resonance by character identity; capture blends actor/victim material with listening perspective, castling uses both characters and promotion keeps the actor's material. Disable Follow equipped collector materials to use neutral cues. No rule or save changes. Acoustic quality is subject to listening tests.

## v1.1-rc9 — position-responsive music
Soundtrack adds geography-only (default), board tension and explicit Stockfish-assisted modes, plus Calm/Building/Tense/Resolution variants per location or General. Engine-assisted music can reveal information, so use only in consensual analysis-assisted play. See [POSITION_SCORE.md](POSITION_SCORE.md). No rules or record changes; no authored audio bundled.

## v1.1-rc10 — Community workshop
Create offers an in-game composer, starter creative requests, pending proposals, owner-terminal approval and approved listening library with favorites/shuffle. Story reads a concise factual recap with optional browser speech. Local pilot only; no public accounts or automatic approval. See [COMMUNITY_STUDIO.md](COMMUNITY_STUDIO.md) for moderation commands and next stages.

## v1.1-rc11 — Pattern Academy
Learn → Practice board patterns. Six motifs with mirrored examples, guided or mixed recognition, legal move checks, hints and visual arrows after solution. Separate study board leaves live game untouched. See ACADEMY.md.

## v1.1-rc12 — recurring patterns and opening foundations
24 tactical studies across six motifs and both sides (two geometries per motif), six opening move-order studies, local practice progress and weakness-prioritized mixed practice. Openings teach named continuations, not universal best moves. Learn → Practice board patterns → Opening repertoire. No live game changes.

## v1.1-rc13 — Academy sequences
Correct alternate discovered-attack position and add four named opening branches, a defensive trap lesson and a forced back-rank mate in two. Study advances through authored opponent replies, shows trap refutations on a temporary board, and records completion only after the final decision. No live game changes. See ACADEMY.md.

RC13 repair: fixed a malformed alternate-skewer rank and isolated optional Academy admission from core game startup. Await the repaired workflow before relying on the Academy catalog.

## v1.1-rc14 — pawn structures and transpositions
Learn → Practice board patterns → Pawn structures & plans. Four opening-derived plan studies, three verified alternate move orders, optional board highlights for pawn support/isolation and open/half-open files. Same legal position does not imply same game history. Study-only; no live assistance or rules change.

## v1.1-rc15 — calculation against every defense
Learn → Practice board patterns → Calculation · every defense. A quiet queen retreat forces mate in two, with both legal defenses separately solved before local completion credit; mirrored Black study included. Server enumerates every legal defense and all immediate mating continuations, checks unique key, and rejects stalemate. 42 total studies. No live gameplay changes.

## v1.1-rc16 — Strategy Laboratory
Learn → Practice board patterns → Strategy laboratory. Four constructed objective-based studies accept every legal quiet move satisfying the specified local feature: supported outpost, half-open file pressure, pawn control, or knight geometry. Before/after feature counts, alternative solutions and no engine evaluation. 46 studies total. No live changes.

## v1.1-rc17 — Decision Laboratory
Learn → Practice board patterns → Decision laboratory. Three paired-objective cases combine local improvement with preservation of a defender or avoidance of an immediate legal capture. Feedback reports each criterion separately, including a real opposing capture when applicable. 49 studies total. No live changes.

## v1.1-rc18 — Priority Laboratory
Learn → Practice board patterns → Priority laboratory. Two constructed studies require a declared priority before movement. Enumerates eligible quiet moves, reports local objective fulfillment and Pareto dominance, and permits a fresh attempt with a different priority. 51 studies. No live game changes.

## v1.1-rc19 — Investment Laboratory
Learn → Practice board patterns → Investment laboratory. Three study-only comparisons reuse frozen Journey quotes, minimize cost subject to explicit rook-pressure and preservation objectives, and show a dated context-surcharge example. 54 studies. No live time, country layout or rules changes.

## v1.1-rc20 — character investment ledger
Inspector → Character investment ledger includes all 32 original identities, including captured characters. Reports and review derive the same metrics from committed history. Journey assessed travel/context are separate from side-level actual charges; Standard has no charged cost. No rule or portable game-record changes. See INVESTMENT_LEDGER.md.

## v1.1-rc21 — Conversion Laboratory
Four new mate-in-one studies: full-board resolution, material temptation, stalemate avoidance and a necessary capture. Exact legal enumeration accepts all minimum-capture mating moves; feedback distinguishes checkmate from stalemate and counts pieces retained. 58 studies. No live rule changes.

## v1.1-rc22 — Endgame Laboratory
Four bounded studies: direct king opposition, a pawn advance with exactly one legal reply and safe promotion (both colors), and rook underpromotion to avoid stalemate. Academy promotion picker supports queen, rook, bishop, knight and cancellation. 62 studies. No live rule changes.

## v1.1-rc23 — Coordination Laboratory
Three studies: Arabian mate, Opera-style mate and two-rook ladder mate against both legal defenses. Final-board checking pieces, geometric support and adjacent-square attacks. 65 studies. No live changes.

## v1.1-rc24 — Academy pathways
Open Chess Academy → choose a pathway or use grouped free-practice modes. Four pathways cover all 65 existing studies. Next in pathway prioritizes unseen, then no first-try unassisted completion, then review; progress is descriptive and remains local. No live changes.

## v1.1-rc25 — finished-game practice links
Game report → Related Academy practice. Exact opening/structure position matches and recorded castling, promotion, context costs and terminal outcomes link to existing studies with ply evidence. Finished records only. Direct study entry preserves the live board. Report schema v3; portable game records unchanged.
