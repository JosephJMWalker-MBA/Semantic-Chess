# RC26 — retrospective Pattern Observatory

Finished records only; replay from the canonical standard starting board. The report schema is v4; the additive observatory is v1. A moment contains the actual ply, side, SAN/UCI, before/after piece maps and geometric relationships. No state mutation, additional routes, engine calls, or hypothetical missed-move search.

Initial scope: newly formed knight forks against non-pawn pieces, absolute pins, stationary sliding attacks uncovered by a moved piece, and new friendly protection involving a moved piece (excluding pawn/king targets). Absolute pin masks restrict geometric directions for attack/support observations; they are not full legal-capture or recapture checks. No relative pins, non-knight forks, skewers, forced gains or mastery claims. An en-passant removal alone is not treated as a discovery. Multiple patterns can occur at one ply; persistent pins are not repeated. The report board is separate from live replay and works on archived records without resuming them.

The report offers filters and before/after inspection, and deduplicated links to existing color-specific authored Academy exercises for forks, pins and discoveries. These are related studies, not puzzles generated from the game. Friendly protection is descriptive only.

Validation: new unittest cases, existing browser smoke extension (unfinished suppression and finished read-only board), complete existing regression workflow. Physical inspection and workflow completion remain release gates.
