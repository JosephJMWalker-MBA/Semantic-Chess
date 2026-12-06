# RC31 — Learning Journal

Local browser-only observations from the Personal Pattern Laboratory. Each successful open, cue, attempted move outcome and reveal response is recorded separately with position fingerprint, archive/moment reference, objective, variant, visit ID, sequence and local timestamp. No moves, board snapshots or account identity in journal storage. A fingerprint identifies immediate classical board geometry including side, castling and legal en passant, excluding move counters. Cross-mode exposure is recorded by position, not by variant index. This is observed opens in this laboratory only; previous games, Academy exposure and other devices are unknown.

The journal is enabled locally by default and can be paused, exported as JSON, or explicitly cleared. Capacity 2,000 events; no automatic eviction. Unreadable entries remain preserved until explicit clear. Browser storage failures do not block practice; no server writes, syncing, scores or Academy credit. Per-event keys avoid ordinary append overwrite; concurrent deletion and capacity races are not transactional. Local data is user-editable and is not proof of performance.

Review suggestions are transparent heuristics: one day after exposure, other outcomes or explicit assistance, three days after a positive result without a recorded cue/reveal. Reopening alone does not postpone existing due dates. Same-motif objectives are inherently source-cued. Review buttons reconstruct the saved archive exercise and warn if its position mapping changed. Review list shows the earliest 20 suggestions; export retains all observations. No reminders or notifications.

Tests cover storage, pause, corruption, capacity, cross-mode exposure, assistance, position identity and browser persistence. Full validation pending.
