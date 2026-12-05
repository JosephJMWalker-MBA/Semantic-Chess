# Browser presentation boundaries (RC9)

The server owns the game, legality, persistent identity, revision checks and durable records. Client modules receive snapshots and display settings; none has permission to write a game.

| Component | Responsibility | Dependency boundary |
|---|---|---|
| index.html inline controller | Request orchestration, live/review selection, revisions, modal confirmation, animation coordination | DOM and explicit module calls |
| board2d.js | Incremental square/token rendering, pointer/click/focus callbacks | Read-only position, layer settings, callback interface; no fetch |
| board3d.js | Three.js tabletop, camera, pointer picking and committed journeys | Snapshot, presentation options, choose/fail callbacks |
| commands.js | Parse text into legal-move proposal using server-supplied moves | Pure snapshot input/output; no DOM/network |
| history.js | Move description and incremental history list | Events, presentation settings and review callback |
| layers.js | Presets, flag/label policy and browser-local preferences | Local display only |
| geography.js | Flag practice | Read-only board geography; local practice progress |
| journey.mjs | Committed transition planning and interpolation | Before/after snapshot; no mutation |

## Extension rule

A new visual/semantic layer should first define its inputs and explicit display policy. It must not infer permission to commit moves, replace the authoritative layout, or reinterpret chess legality. Preserve persistent character IDs across views and promotions. Avoid browser-global mutable state inside new rendering modules; pass data and callbacks through the controller.

RC9 is a deliberately bounded extraction. The inline controller still owns drag, promotion, voice lifecycle, archive/report and settings orchestration; CSS remains in index.html. Further splits should be separately validated. No framework or build-system dependency introduced.
