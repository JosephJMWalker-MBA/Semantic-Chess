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
