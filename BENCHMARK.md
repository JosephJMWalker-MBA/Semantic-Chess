# Performance observation protocol v3

Run from a clean checkout after installing the validation dependencies documented in VALIDATION.md:

```sh
python3 benchmark.py
python3 benchmark.py --backend-only
```

The default output directory is ignored by Git. The harness never opens the player's live save. It records a fixed seed-77, 100-ply fixture with SHA-256 provenance, commit before/after, environment, raw samples, median, nearest-rank p95, range and per-artifact hashes. Use --out with a new directory outside the checkout if desired.

| Workload | Sample count | Boundary |
|---|---:|---|
| State projection, replay, descriptive report | 20 each at 0/40/80 plies | Python monotonic elapsed time; 3 warmups |
| Transaction | 20 each at 0/40/80 plies | Copy, move, autosave/fsync, resulting state; reset outside measurement |
| Archive listing (10 snapshots) | 10 cold / 10 warm | New process-local cache object vs primed cache; both hash every file; OS disk cache not flushed |
| Completed learning (10 short saved snapshots) | 10 per operation, 50 total | Finished report, memory/Atlas, personal open, transfer open, judgment comparison |
| Private learning (8 synthetic audited snapshots) | 10 listing, 10 single-snapshot analysis, 5 capped analysis, 10 rehearsal | All private lenses; 2,000 imagined prefix edges at cap, disclosed omissions; fixture constructed outside timings |
| 2D selection dispatch | 30 at 0/40/80 plies | Synchronous programmatic DOM click; excludes paint/network |
| Move to visible commit | 10 consecutive moves at each prefix | In-page dispatch through real server and DOM history count; sampled by animation frame |
| 3D camera dispatch | 20 | Synchronous software-WebGL camera button dispatch; not GPU frame-completion time |

Browser uses fixed viewport, reduced motion, placeholder flags and pinned Three.js. CPU scheduling, storage, browser timer precision, warm caches and hardware affect observations. Compare only matching protocol, fixture and environment; repeat runs and retain raw evidence. No universal threshold, no FPS or human interaction-latency claim, no telemetry, no stable-release approval. CI records a separate performance artifact after the functional validation attempt; benchmark errors fail the benchmark step but timing values alone do not fail it. Core validation remains unchanged.

Results: backend.json, browser.json (full mode only), fixture.json, benchmark-summary.json and browser runner logs. The latter is a hash inventory, not independently signed provenance.

## RC7 reference observation
Run 47492355805, commit 7362d5b63cd01732077a9feeb8ee5f3866d36708, GitHub ubuntu-24.04 runner. Record replay median at 0/40/80 plies: 1.899/3.874/5.793 ms; transaction median: 1.285/1.683/1.996 ms; ten-entry archive cold/warm metadata median: 49.038/0.598 ms. This is a single CI observation, not a calibrated hardware comparison or universal target. RC8 preserves the workload and adds browser summary lines to the CI log.

## RC8 reference observation
Run 47492621274, commit a550519c1835d65115f7fad618e66e2e5685a909. Replay medians at 0/40/80 plies: 0.063/1.987/3.853 ms; ten-entry archive cold/warm: 27.889/0.265 ms. Browser selection medians: 1.75/1.70/1.80 ms; move-to-visible-commit: 158.4/138.15/120.8 ms; software-WebGL camera dispatch: 1.65 ms. Cross-run hardware/scheduling variability remains uncontrolled; no causal magnitude or physical-device performance claim.

## RC16 independent verification
The full readiness verifier requires the exact benchmark artifact inventory and revision, deterministic fixture, 21 timing distributions and 400 finite nonnegative samples, and recomputes median, p95 and extrema. It rejects incomplete/backend-only evidence for combined readiness. This does not prove that samples are genuine measurements or comparable across hardware. No protocol change.

## RC33 learning workload (protocol v2)
Ten distinct seed snapshots of a completed seven-ply Scholar's mate are used for finished-report, memory/Atlas, personal open, transfer open and judgment comparison measurements (10 samples each). This is a short deterministic workload, not worst-case performance or device acceptance. The v2 verifier requires the new operation inventory; v1 evidence remains bound to its original commit/verifier.

RC34 acceptance correction: protocol v2 requires 450 samples across 26 distributions (v1: 400/21). The verifier inventory was already updated in RC33; its fixture assertion was stale. Regression tests now reject missing learning workloads and incorrect sample counts even with rehashed artifacts. No performance values are admitted until the complete same-revision workflow passes.

## RC51 integrated private learning workload (protocol v3)

Adds 35 observations across four distributions, for **485 samples / 30 distributions**. The deterministic private fixture has eight finished seven-ply training games with distinct seeds, 16 seeded legal hypothetical lines up to 24 plies per root, and a declared priority. No real player data or engine calls. The private-fixture.json manifest binds the exact synthetic snapshot digests and prefix counts; the verifier independently reconstructs it. The full analysis must reach the 2,000-imagined-edge cap and report exact omissions; single-snapshot analysis and rehearsal are measured separately. Listing includes digest and replay verification. This is a bounded synthetic stress workload, not a worst-case latency claim (long actual histories and different board geometry may cost more). No timing threshold is introduced. Older v2 evidence is retained at its original revision.
