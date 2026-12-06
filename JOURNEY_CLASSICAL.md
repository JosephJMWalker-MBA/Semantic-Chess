# Journey Classical — local timed pilot, v1.1-rc5

Separate opt-in policy journey-classical-v1. Standard and Journey-v1 records retain versions 1 and 2 unchanged. Classical uses version 3, two human players, 60 minutes per side with 30 seconds added after a committed legal move, and the existing independent 300-second travel budget. Both can end the game. Neither is a real-world severity scale. This is not rated chess or FIDE clock adjudication; any decision timeout is a loss under this experimental policy, irrespective of mating material.

## Timing contract

- Fresh game is ready; no moves until explicit Start clock. White starts. No automatic start, pause, or undo. Review and browsing never pause the live clock. Briefing and promotion confirmation time counts; cancellation does not reset a turn.
- The server samples UTC epoch milliseconds at request admission, charges elapsed time only to the moving side and adds increment after a committed move. Turn switches on commit; a terminal chess or travel result stops the clock. A timeout at or beyond the available balance precedes move admission. Invalid moves/acknowledgments do not change the saved anchor. A timeout is a separate durable terminal event, not a chess move.
- The persisted turn anchor continues through page reload, browser closure and server downtime. When next queried, server settles an expired clock atomically, advances revision and rejects stale moves. No background process is required. UTC clock changes are a limitation: backwards steps are rejected when earlier than the anchor; forward steps count as elapsed time. Local users can edit saved files or change system time; this is not a competitive anti-cheat service.
- Portable record stores per-ply elapsed milliseconds, current running-since anchor and timeout flag. Replay validates elapsed costs, reconstructs both balances and preserves deadlines. A timeout record stores the terminal flag, not a signed attestation of the underlying timestamp. Archive/import of an active game preserves its old deadline; it is not a pause mechanism. Archive history is the state at save, not a live clock. Historical review shows post-move balances before subsequent deliberation/timeout.
- Browser display extrapolates a server sample using monotonic performance time, polls every two seconds and on visibility return, and never adjudicates a loss. A revision change closes stale offers. Latency, scheduling and disconnection may affect display accuracy. Request admission is the charging boundary, not physical button press.
- New game/replacement is explicit; no automatic resume with a fresh budget. PGN is lossy; preserve version 3 JSON for clocks. Both clocks and acknowledgment IDs are included in the replayable record.

## Next acceptance

Physically test long-form timing, tab switching, interruptions, late moves, reload/restart, and reading experience. Discuss whether briefings should count toward decision time or use a separate reflection phase in a future version. Evaluate travel budget balance over real games before changing it. No sound autoplay, comprehensive conflict dataset, online rating, or Stockfish strategy for this mode.
