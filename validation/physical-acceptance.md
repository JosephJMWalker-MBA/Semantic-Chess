# Physical acceptance record — owner review template

All items start NOT RUN. Use the isolated launch in RELEASE_READINESS.md. Never use a personal save for destructive tests. This record is separate from automated evidence.

Commit:
Date/time and timezone:
Reviewer:
Hardware / OS / browser:
Viewport / pointer / touch hardware (where applicable):
Microphone / speakers:
Stockfish version and path:
Evidence directory:

| Gate | Status | Actual observations and evidence path |
|---|---|---|
| M01-physical-gpu | NOT RUN | |
| M02-real-microphone | NOT RUN | |
| M03-speaker-narration | NOT RUN | |
| M04-local-stockfish | NOT RUN | |
| M05-flag-artwork | NOT RUN | |

## M01 — real display and interaction
- Inspect Play, Learn, Research, Classic and custom overlays in both views. Check flag/shield fit, contrast, labels, hover, promotion marks and keyboard focus.
- In 2D, click and drag legal/illegal destinations; Escape and pointer cancellation must not commit. Test touch if available; otherwise record NOT RUN for the touch subcase.
- In 3D, select from tabletop and overhead and at a freely orbited angle; zoom, flip, pinch if hardware available; check frame pacing and no incorrect target.
- Exercise capture, castling, promotion, reduced motion and switching views mid-animation. Confirm persistent IDs and current-location shields. Review history, return to live, check diagnostics and export.
- Note any obstruction, flicker, blurry flag or unreadable label. Do not infer FPS from observation alone.

## M02 — actual speech recognition
- In two-player mode locate a legal destination and say the character-to-country command. Verify recognized text and proposal; no move before Confirm.
- Try incorrect/unrecognized command, cancel/edit the proposal, then confirm a legal command.
- Refuse microphone permission and verify typed fallback. Record whether browser speech recognition is available and its actual behavior.

## M03 — actual narration
- In Stockfish mode enable narration; hear the computer move, check character/location pronunciation and disable narration.
- Check interruption and listening behavior; no unintended move from self-recognition. Record actual speaker behavior.

## M04 — local Stockfish
- Record binary version/path. Play as White and Black across Casual, Standard and Challenge; check turn enforcement, undo and legal replies.
- Restore a computer-due position and use Retry; verify missing/unavailable engine is explicit (only in isolated process, no installation damage).
- No Elo or strength calibration claim.

## M05 — real artwork
- Use real network-loaded flags (not placeholder images); Research shows all 64, Play only occupied plates and shields.
- Verify recognizable proportions, similar-flag separation and current-location shields after movement.
- Try practice, including an image-load failure if practicable; verify recovery and no chess mutation. Record blocked CDN/network separately.

Defects / deviations:
Unperformed subcases and rationale:
Owner decision (not recorded until explicitly reviewed):
Disposition: HOLD pending reviewed evidence.

## v1.1 location-artwork subcases
Check Play empty squares at 20% and occupied at 36%; move a piece and confirm both intensities update. Try Miniature flagpole in both views, rotate/zoom in 3D, confirm poles do not obstruct legal targets or shield readability. Record whether artwork is recognizable without clutter. Switch back to Full-square flag and confirm old appearance; verify saved custom preference survives reload.

## Integrated learning acceptance (RC34 supplement to M01)
Use the exact reviewed commit and a disposable save and browser profile. Record actual display/input hardware, screenshots or recordings and observations. These subcases are required for integrated owner acceptance, but do not replace the five existing physical gate IDs. Mark each independently PASS, FAIL or NOT RUN.

| Subcase | Status | Evidence / observations |
|---|---|---|
| L01 Learning Center routes, return navigation, no unintended game mutation | NOT RUN | |
| L02 Completed report, pattern before/after, exact archive evidence and Atlas capture/promotion | NOT RUN | |
| L03 Personal recall/application and same-motif/mixed transfer; cue and reveal distinctions | NOT RUN | |
| L04 Journal persistence, pause, export, review and confirmed clear in disposable profile | NOT RUN | |
| L05 Judgment declaration, commit, comparison and reconsideration; separate journal counts | NOT RUN | |
| L06 Real mobile touch, portrait/landscape, scroll, keyboard focus and visible controls | NOT RUN | |
| L07 Physical interaction latency and accessibility observations (no inferred FPS) | NOT RUN | |

For L01–L05, use a short finished standard game (e2e4 e7e5 d1h5 b8c6 f1c4 g8f6 h5f7) and save it. Exercise all learning routes. Verify opening the journal alone does not create an exercise-open event. Confirm live state and save remain unchanged by practice; normal live clock progression is not a practice mutation. Confirm the selected pattern evidence resolves the exact record/ply/index. Use a second completed snapshot to exercise recurrence; distinguish different snapshots from distinct real-world games. For L06, use real hardware, not only simulated viewport. Use keyboard-only navigation with visible focus and Escape; screen reader if available, record unavailable subcases rather than assuming success. For L07 note perceived responsiveness and repeated measured timings if available; no timing threshold is asserted. Preserve artifacts; do not delete actual player history.

## RC51 integrated private learning supplement to M01/M03/M04

Use a separate disposable save and browser profile; all rows start NOT RUN. These supplement, not replace, the five physical gates and L01–L07. No personal private memories required. Use an owner-authorized local recording only; synthetic silent WAVs cannot establish audible quality.

| Subcase | Status | Actual evidence / observations |
|---|---|---|
| P01 Assisted training enrollment, three-request budget, cached scan, terminal/undo behavior; ordinary play excludes assistance | NOT RUN | |
| P02 Sanctum entry/exit, variation tree, Council, reconsidered purpose; unchanged committed board | NOT RUN | |
| P03 Actual audio ducking, quiet/silence/assigned recording, restore, stopped music never auto-starts, reduced motion | NOT RUN | |
| P04 Completed private audit, reflection, save confirmation, restart and rehearsal without restoring live board | NOT RUN | |
| P05 Memory Vault lens selection, exact evidence navigation, actual/imagined separation, omission disclosure, no hidden historical answer before reveal | NOT RUN | |
| P06 Recognition/application/mixed transfer, voluntary Seasons completion, remove plan and missing source behavior | NOT RUN | |
| P07 Private snapshot deletion, separate journal/Seasons retention, local storage warning, no unexpected persistence | NOT RUN | |
| P08 Real keyboard/touch/display legibility, narrow viewport, long evidence, focus, responsive lens switching and measured wait for analysis | NOT RUN | |

Record actual observations, including a screenshot or recording where helpful, hardware/browser/engine/audio settings and exact revision. Preserve raw timing evidence; do not infer physical FPS or accessibility conformance. For P04 use a finished assisted game with at least one deliberation root; save explicitly, then restart the isolated server with the same save and origin if testing browser-local plan persistence. For P07 confirm ordinary game and exported copies are unaffected, not secure erasure. For P08 compare one selected snapshot with several if available; record elapsed time and usability instead of inventing a universal pass threshold. No physical item may be marked passed based only on CI.

## RC52 usability re-review (owner feedback)

RC51 owner playtest screenshot showed ordinary two-player game at 22 plies with Dream disabled and fragmented toolbar/sidebar navigation. Dream unavailable by design in that mode; discoverability failure confirmed, not proof of a server malfunction. Record RC51 usability disposition FAIL; do not promote that revision. RC52 proposed correction requires new physical review: Dream explanation and assisted setup without mutation, explicit Start game, four primary actions, single board-tools selector, visible next-action guidance, contextual controls. Check real keyboard and touch, board prominence, new-game confirmation and actual Dream entry. All RC52 subcases NOT RUN. Do not reinterpret automated browser tests as owner acceptance.

## RC53 board-first experience supplement

RC52 automated validation passed (run 48479487591). Physical owner re-review remains pending. Verify four activity entrances explain their purpose without instructions; selected play-mode cards; Sanctum board and next action precede optional settings; click piece and destination, explore a reply, return to root, wake without a real move. Check desktop and 390px layouts with actual hardware. Learning Center should offer a clear first practice and voluntary return to memories. All RC53 physical subcases NOT RUN. No usability-pass claim until observed.

## RC54 story-led play supplement

RC53 automated validation passed (run 48480224617). RC54 physical review NOT RUN: verify the latest move reads naturally below the board, updates after moves, matches the displayed position in review, and does not interrupt play; Meet this character opens the existing inspector without a move, selection change or server write; classic board hides semantic names. Verify whether this makes character identities understandable without reading a menu. No owner usability approval recorded.

## RC55 contextual board discovery

RC54 run 48481000935 failed G08 at smoke line 135: a newly added classic view test restored Research instead of the prior Play preset, causing three projected elements rather than one. Correct the test to restore Play, preserve the original diagnostic assertion and failed evidence. RC55 physical review NOT RUN. Verify hover/focus/tap character or country discovery, no selection or move on hover, no loss of legal destinations when opening Inspector, clean classic view, 3D hover and drag/zoom behavior, review and reset consistency, responsive slot and actual keyboard/touch comfort. No live strategic advice or new backend calls. Do not claim physical 3D success from automated browser coverage.

## RC56 atmosphere and closure

NOT RUN on owner hardware. Verify warm tabletop lighting/trim in 2D and 3D, legibility of existing markers and artwork, cooler Dream palette, reduced-motion and Still, optional previously authorized soundtrack only, existing Sanctum crossfade and restore, no start on entering Dream or completion. Completed live game offers Reflect directly and softly attenuates an already-started primary soundtrack; history review hides the action, new game restores volume multiplier. Independent community music retains its existing controls and Dream attenuation. Record actual audio/visual comfort, no claim of audible quality from test WAVs. No new settings or media bundled. RC55 validation was in progress when RC56 work began.

## RC57 first encounter

NOT RUN on owner hardware. Use a fresh browser tab and isolated untouched standard two-player game. Confirm no forced tutorial or dialog, three meaningful entrances, ability to start play immediately, separate knight-fork study with unchanged board, assisted setup without committing a new game, dismissal retained within tab across reload, and no welcome during an active/finished or reviewed game. Check whether an unfamiliar player can find their first activity without instruction. Repeat on desktop and narrow viewport. Existing game/assistance/audio permissions remain unchanged. RC56 validation was running when RC57 work began.

## RC58 visual discovery

RC56 and RC57 cumulative workflows 48629391454 and 48630049530 passed. RC58 physical review NOT RUN. Open the first-encounter knight-fork study, solve it or explicitly reveal it, then expand See what changed. Compare before/after on the independent observation board; verify exact positions, active relationship lines, readable textual equivalents and unchanged interactive study board/progress/live state. Try a pin and verify its dashed restriction differs from the direct attack. Try a discovered attack; compare its blocked original line with the established after-state. Switch lesson or close and reopen; old comparison must disappear. Review at narrow and desktop widths and with keyboard. No claim of better learning or physical acceptance from CI alone.

## RC59 guided wonder

NOT RUN. From Learn, begin guided discovery. Verify one clear invitation per study, existing study board and feedback, optional skips and early return, five studies in order (fork, coordinated mate, discovery, preservation, declared priority). Solving/reveal uses existing progress accounting; skipping does not record completion. Confirm no game mutation or new persistent route data; restart begins at the first discovery. Normal Academy remains available after leaving. Review wording and visual comfort with unfamiliar player. RC58 regression passed at RC59 work start; cumulative benchmark/readiness pending at that time.

## RC60 return and integrated usability review

RC59 workflow 48633002082 passed all ten functional gates, evidence verification, benchmark and readiness. RC60 physical review remains NOT RUN. Complete the original M01–M05 and all prior learning/private/usability supplements; these first-session observations do not replace them. Use a clean disposable save, a separate browser profile, and the exact candidate revision. Opening Learn with no due reviews must not present an overdue obligation. With existing due journal observations, a single optional invitation opens the existing journal without adding an observation, changing the board or advancing a review. Removed/missing source evidence remains subject to the existing journal route's availability checks. No notification, deadline penalty or streak. Keep the printed loopback port, save path and browser profile consistent across return sessions; do not open two servers against one save. Record actual actions, blockers, perceived clarity, comfort and voluntary desire to return; do not score delight from CI or manufacture owner feedback.
