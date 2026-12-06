# RC27 — Pattern memory

Open Game library and choose Explore pattern memory. The initial interface selects up to ten latest saved completed snapshots (save the current game to include it). The API accepts explicit archive IDs, verifies content digests and reconstructs legal records. Duplicate IDs count once; different snapshots may describe the same real-world match. No inference about who made the moves. Counts cover both sides and all selected rulesets, not comparative player performance.

Limits: ten IDs, 400 plies per record, 2000 analyzed plies total, 50 recurring character links with up to three record-distinct examples per entry. Unfinished, damaged and over-budget records are excluded with reasons. The same original character ID and current capability must recur in two or more distinct records for a character link to appear. A pin's second edge describes the pinned piece and king, not an attack. Evidence links open the archived report and select the pattern at its recorded ply; they do not restore a game. No new persistence, telemetry, engine evaluation, scoring, or live-move advice. Counts are not mastery, opportunity rates, or evidence of improvement.

Validation includes deduplication, character identities, deterministic replay, stale revisions, damaged files, limits, unfinished exclusion and browser report navigation.
