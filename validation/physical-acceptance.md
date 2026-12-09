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
