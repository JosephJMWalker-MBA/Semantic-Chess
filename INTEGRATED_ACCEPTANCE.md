# RC34 — Integrated release acceptance (feature freeze)

Disposition: HOLD pending exact-revision automated evidence, physical acceptance and explicit owner approval. No merge, tag or deployment authorized.

## Verified stack audit

Base main: a33c61b59e810f231b06f70de4d2640023334762 (RC25). GitHub comparison at RC33 showed 12 commits ahead, zero behind, 39 changed files, linear parents, eight open draft PRs. All original commits and runs preserved.

| RC | Head (short) | Draft PR | Push run | Observed status |
|---|---|---|---|---|
| 26 | 07546b8 | 1 | 47624670270 | success |
| 27 | e9d15cd | 2 | 47624906247 | success |
| 28 | aa318f7 | 3 | 47626393674 | success |
| 29 | add48e9 | 4 | 47626808550 | success |
| 30 | 2c777fd | 5 | 47627129730 | success |
| 31 | bf0f1df | 6 | 47687945085 | success |
| 32 | 2a73a3e | 7 | 47963221908 | success |
| 33 | fbff857 | 8 | 48234190562 | failure: G01 only |

RC33 G01 failure was test_benchmark_evidence.test_full_observation: 450 != 400. G02 through G10 passed, including desktop browser, simulated mobile commands and software WebGL. Benchmark and readiness stages skipped. Fix the stale expectation to 450/26 and add negative tests for missing learning workload and wrong sample count; do not relax the verifier. RC34 includes narrow viewport learning route checks and focus/overflow hardening, plus acceptance documentation. It does not add a learning feature or change game rules, archive format, or storage policy.

## Acceptance gates

1. Verify exact RC34 head and cumulative CI (ten functional gates, verified artifacts, benchmark protocol v2 with 450 raw samples across 26 distributions, readiness consolidation). Retain original failed run and new evidence. Inspect timing distributions, not only status. Short finished-game workload is not a worst-case stress test.
2. Execute isolated physical review per RELEASE_READINESS.md and validation/physical-acceptance.md, including integrated learning L01–L07. Automated viewport and software-renderer tests are not physical-device evidence. All physical subcases are NOT RUN until observed.
3. Record defects and deviations. Any correction is a new revision requiring exact-revision revalidation. Explicit owner decision required before stable release or merging.
4. Once approved, propose a fast-forward integration of the exact accepted stack (main must still be its ancestor). Preserve branches, draft PRs and evidence; no squash, forced update or automatic merge by this document. If main diverges, stop and reconcile explicitly.

Known limitations: prior exposure outside laboratory unknown; browser-local journal can be modified/lost; no durable credential, causal learning inference, live assistance or best-move claim. Judgment checks bounded criteria, not wisdom. No new engine search in retrospective labs; authored one-move comparison only. Physical accessibility, artwork, audio, local engine and hardware performance remain unreviewed.
