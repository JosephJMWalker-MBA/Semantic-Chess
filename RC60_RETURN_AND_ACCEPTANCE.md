# RC60 — The Invitation to Return / integrated acceptance

**Disposition: HOLD pending exact-revision CI and physical owner review. Feature freeze.** RC59 head a8c70059a713a7e071d708d1e5b42d0977d28ca7 was verified 45 commits ahead of unchanged main a33c61b59e810f231b06f70de4d2640023334762, zero behind, 113 changed files in cumulative comparison. RC59 push run 48633002082 passed all functional, evidence, performance and readiness steps. Preserve earlier failure evidence (RC54 test restoration corrected in RC55). No merge, tag, publishing, production deployment or stable-release admission.

## What changed since the RC51 physical feedback

| Revision | Experience correction | Automated evidence |
|---|---|---|
| RC52 | Explained Dream eligibility and guided assisted setup, simplified navigation | 48479487591 PASS |
| RC53 | Board-first Sanctum, activity entrances, Learning Center | 48480224617 PASS |
| RC54 | Latest journey and contextual character inspection | 48481000935 FAIL (preset restored incorrectly in test) |
| RC55 | Living board discovery; corrected RC54 test, retained assertion | 48628646449 PASS |
| RC56 | Atmosphere, opt-in soundtrack attenuation, reflective conclusion | 48629391454 PASS |
| RC57 | Optional first encounter, direct study | 48630049530 PASS |
| RC58 | Read-only visual before/after tactical relationship study | 48632259496 PASS |
| RC59 | Five optional Guided Wonder studies | 48633002082 PASS |
| RC60 | One optional return invitation; readiness documentation and feature freeze | Pending |

RC60 derives a single Learning Center invitation from the existing local journal's due-review count. If none are due or journal read fails, it stays hidden. The action opens the existing journal, not an automatically selected review, and does not record an event or change a due date. No new persistence, scoring, reminders, engine assistance, or obligation. Reviews may refer to unavailable archived sources; existing evidence checks remain authoritative. Also constrain the guided introduction to a block rather than the generic workspace grid. No curriculum change.

## Isolated launch from any directory (macOS)

Run from a fresh Terminal. A fresh clone, disposable virtual environment and separate save protect the original checkout. GitHub authentication may be required. Install Stockfish separately if absent (Homebrew: brew install stockfish). Use a free loopback port; the server prints its actual URL. Record exact commit, path and URL. For a second visit use the same save and browser origin; do not run concurrent servers against the same save. Do not use private production data for tests. The archive and vault are local and unencrypted. The browser profile controls local practice history. See RELEASE_READINESS.md for full validation.

```sh
(
set -e
PLAYTEST="$(mktemp -d "$HOME/semantic-chess-rc60.XXXXXX")"
git clone --branch rc60-return-and-acceptance --single-branch https://github.com/JosephJMWalker-MBA/Semantic-Chess.git "$PLAYTEST/app"
cd "$PLAYTEST/app"
git rev-parse HEAD
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
printf 'Playtest directory: %s\\n' "$PLAYTEST"
SEMANTIC_SAVE_PATH="$PLAYTEST/session.json" SEMANTIC_PORT=0 python -u serve.py
)
```

## First five minutes — observe before instructing

Open a fresh untouched board. Do not coach the player before observing. Ask them to choose any activity. Record time to first meaningful action, unexpected clicks, blocked actions, whether the mode is understood, and their own description of what they discovered. No universal timing threshold. Ask what they would choose next, what felt inviting, and what should be removed. Record exact words if consented. A short successful route does not establish all features work.

## Second encounter

Return to the same isolated game and origin. Check that the game is intact and the welcome is appropriately excluded. Try assisted setup and Dream, explore a branch, wake without mutation, then play. Open Learn; try a study or voluntary guided discovery; compare an observed relationship. If actual journal reviews are due, follow the optional invitation. No fabricated due dates on owner hardware. Finish an assisted game and choose Reflect, optionally preserve a private memory, then practice from it. Record missing sources, privacy clarity and actual audio/display comfort. Stop on material faults; preserve exact evidence. Do not advance the release based on verbal enthusiasm alone.

## Admission

The five original M gates, L01–07, P01–08 and subsequent usability supplements remain required. Mark each PASS/FAIL/NOT RUN with actual evidence and exact revision. All are unreviewed for RC60. CI verifies functional and benchmark evidence, not physical experience or player retention. Only the owner can authorize stable release after review. No more feature scope until observed usability defects or a new explicit direction justify it.
