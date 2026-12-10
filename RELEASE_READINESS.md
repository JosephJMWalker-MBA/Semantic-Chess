# Release readiness — integrated RC60 candidate

**Disposition: HOLD.** RC60 is a feature-freeze and usability acceptance checkpoint, not a stable release. See RC60_RETURN_AND_ACCEPTANCE.md for the RC52–60 inventory, isolated launch and first-session protocol; RC51_INTEGRATION.md and INTEGRATED_ACCEPTANCE.md preserve prior checkpoints. Require same-revision full CI, physical review and explicit owner approval. No new chess rules or save format.

## 1. Establish exact revision

From the repository, with the existing server left alone or stopped, run:

```sh
git status --short
git rev-parse HEAD
# Review and check out the exact proposed commit in a clean separate worktree.
# Do not pull, merge, or replace an existing working copy implicitly.
python3 -m pip install -r requirements.txt
npm install --no-save --no-package-lock playwright@1.51.1 three@0.185.1
npx playwright install chromium
```

Use the installed Stockfish binary (on Mac: brew install stockfish if absent). Install dependencies only in a suitable local environment. Full validation requires Node, Chromium and Stockfish. A clean checkout is required. Do not discard local changes to make the gate pass.

## 2. Verify automated evidence and benchmark

```sh
EVIDENCE="$(mktemp -d "$HOME/semantic-chess-evidence.XXXXXX")"
COMMIT="$(git rev-parse HEAD)"
python3 validate.py --profile full --out "$EVIDENCE/functional" &&
python3 benchmark.py --out "$EVIDENCE/benchmark" &&
python3 -m validation.readiness "$EVIDENCE/functional" "$EVIDENCE/benchmark" --commit "$COMMIT" --out "$EVIDENCE/release-readiness.json"
```

The harness uses disposable servers and never opens the player's save. CI produces the same three artifact types. The readiness record binds both summaries to the same revision, requires all ten functional gates and both conformance artifacts, verifies the fixed benchmark fixture and its 485 individual observations across 30 distributions (benchmark protocol v3, including the private fixture manifest and bounded analysis), recomputes statistics, and marks all physical gates NOT_REVIEWED. Timing values are observations, not universal release budgets. Neither verifier authenticates a dishonest producer; retain original CI artifacts.

## 3. Physical acceptance on an isolated local game

In a separate Terminal from the checkout, launch:

```sh
PLAYTEST="$(mktemp -d "$HOME/semantic-chess-playtest.XXXXXX")"
printf 'Playtest directory: %s\n' "$PLAYTEST"
SEMANTIC_SAVE_PATH="$PLAYTEST/session.json" SEMANTIC_PORT=0 python3 -u serve.py
```

Open the exact loopback URL printed by the server. Keep the directory for evidence. Do not run a second server against the same save. Complete the detailed [physical acceptance record](validation/physical-acceptance.md), including RC34 integrated learning, RC51 private learning, RC52–59 usability supplements and RC60 return invitation; use PASS, FAIL or NOT RUN, with actual observations. Document hardware, OS, browser, viewport/input devices, microphone, engine version, revision and local evidence. A software screenshot is not a physical check.

## 4. Admission decision

Stable release requires same-revision verified automated evidence, reviewed physical evidence for every required gate and explicit owner approval. Record any defects/deviations; a blocked or failed item keeps the release on hold. Fixes require a new revision and revalidation; do not carry approval across revisions without review. No script creates a stable tag or publishes a release. Preserve original evidence, then record the owner's decision separately.

After acceptance, freeze the reviewed revision as the reproducible reference for future semantic experiments. Do not change production semantics merely to demonstrate extension machinery.
