# Journey mode — first playable research ruleset

Standard chess remains the default, with its existing v1 portable records and unchanged chess rules. Journey is an explicit two-human-player pilot, not rated/FIDE chess. It introduces an abstract time budget, not an elapsed-time clock.

## Policy journey-v1

- Each side starts with 300 abstract seconds.
- Each committed move costs two seconds per Manhattan grid unit; a knight travels three units. Castling charges both characters. No cost for squares passed over, no real-world distance claim.
- Each arrival in a location in the frozen pilot briefing catalog costs an additional 15 seconds. The Ukraine/Russia case is dated 2026-09-23, with source and human-centered text. Both locations refer to the same conflict briefing, not equal responsibility or severity. Other locations are unclassified; lack of an entry is not evidence of peace. Multiple arrivals each incur the surcharge; one acknowledgment per distinct briefing per move.
- Server quotes costs for legal moves. The player sees the cost and projected remaining budget before committing. Any required acknowledgment must match the exact briefing IDs for the move; canceling or stale revision changes nothing. Acknowledgment is an explicit action, not proof of reading or agreement.
- Budget exhaustion on a committed move loses the Journey game, even if that move gives checkmate. Both clocks otherwise remain stationary. There is no wall-clock pressure while reading. The existing chess outcome governs when budget has not been exhausted.
- Portable v2 records preserve policy ID and per-move acknowledgment IDs; replay derives costs and balances. Undo/review/archive/report are consistent. PGN is a conventional move-history export, not a full Journey record. Never modify a frozen policy's content or numbers in place.

## Scope and next experiments

These are deliberately provisional values. Test balance and understanding before introducing elapsed decision time, configurable increments, captured-character investment or recovery costs, or extra environmental constraints. Stockfish is excluded because it cannot acknowledge information and currently optimizes only conventional chess. No loss or capture surcharge yet; travel investment is a sunk cost rather than a new valuation of a human life. No sound or autoplay yet; optional original or rights-cleared audio can accompany travel and moments of reflection without simulating or sensationalizing real suffering.

Future conflict data requires sourced dated entries, independent review, coverage and uncertainty disclosure, consistent definitions, and versioned admission. Do not silently mutate existing games as world events change. Do not infer a country's guilt or safety from a flag. The same fixed surcharge is a game rule, not a ranking of real conflicts. No telemetry or learning claims.

## RC4 presentation companion
The authoritative policy now exposes mapped conflict locations even with no selected move. Presentation-only cost badges and dated source links remain visible independently of soundtrack playback. No balance, acknowledgment, persistence or outcome rule changes. Long-form classical decision time is a proposed distinct policy; see SOUNDTRACK.md.

## RC5 separate Classical policy
Journey Classical adds the elapsed decision clock without altering Journey-v1. See JOURNEY_CLASSICAL.md for the separate policy and record version.
