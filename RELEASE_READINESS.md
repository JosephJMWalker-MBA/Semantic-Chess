# Release readiness — v1.0-rc16

**Disposition: HOLD for stable v1.0.** The RC15 full CI workflow (47498929340, commit 085449a9a0560543037abdaf4e0cc3f2eb6f6abd) passed. RC16 adds a readiness verifier; its own CI results must be inspected before use as the baseline. No new production semantic channel, save format or chess rules.

## 1. Establish exact revision

From the repository, with the existing server left alone or stopped, run:

```sh
git pull --ff-only
git status --short
git rev-parse HEAD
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

The harness uses disposable servers and never opens the player's save. CI produces the same three artifact types. The readiness record binds both summaries to the same revision, requires all ten functional gates and both conformance artifacts, verifies the fixed benchmark fixture and its 400 individual observations across 21 distributions, recomputes statistics, and marks all physical gates NOT_REVIEWED. Timing values are observations, not universal release budgets. Neither verifier authenticates a dishonest producer; retain original CI artifacts.

## 3. Physical acceptance on an isolated local game

In a separate Terminal from the checkout, launch:

```sh
PLAYTEST="$(mktemp -d "$HOME/semantic-chess-playtest.XXXXXX")"
printf 'Playtest directory: %s\n' "$PLAYTEST"
SEMANTIC_SAVE_PATH="$PLAYTEST/session.json" SEMANTIC_PORT=0 python3 -u serve.py
```

Open the exact loopback URL printed by the server. Keep the directory for evidence. Do not run a second server against the same save. Complete the detailed [physical acceptance record](validation/physical-acceptance.md); use PASS, FAIL or NOT RUN, with actual observations. Document hardware, OS, browser, viewport/input devices, microphone, engine version, revision and local evidence. A software screenshot is not a physical check.

## 4. Admission decision

Stable release requires same-revision verified automated evidence, reviewed physical evidence for every required gate and explicit owner approval. Record any defects/deviations; a blocked or failed item keeps the release on hold. Fixes require a new revision and revalidation; do not carry approval across revisions without review. No script creates a stable tag or publishes a release. Preserve original evidence, then record the owner's decision separately.

After acceptance, freeze the reviewed revision as the reproducible reference for future semantic experiments. Do not change production semantics merely to demonstrate extension machinery.
