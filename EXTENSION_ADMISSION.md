# Semantic extension admission — RC15

A new layer is an explicit interpretation of an existing world. It is not a new authority.

## Admission sequence

1. **Intent:** document the meaning, scope, activation and deactivation, and whether it requires a new input or rendering channel. Mark speculative interpretations as such. Obtain owner agreement before introducing new creative meaning.
2. **Contract:** declare a unique layer ID, channel ID, exact scalar input keys, exact output keys and validator, and fixed composition order. A new channel must explicitly extend the schema; it cannot replace an existing channel. No objects, game references, network callbacks, arbitrary HTML or script in projection output.
3. **Projection:** implement a deterministic function over declared frozen scalar inputs. Return null for inactive state. Test unknown fields, duplicate IDs/channels, malformed output, immutability and lifecycle.
4. **Adapters:** implement explicit 2D and 3D rendering, removal on deactivation, identity preservation on relocation and promotion, interaction/accessibility policy, failure cleanup and reduced-motion behavior where relevant. Decide stack position and visibility, and avoid obscuring legal indicators. Keep the game controller authoritative.
5. **Observability:** add named channel diagnostics, trace inputs/outputs, counts and export support. Confirm diagnostics do not change state.
6. **Evidence:** update independently derived expectations and browser scenarios; retain exact records and inventories. The independent verifier must reject missing, incorrect or incomplete evidence even when the artifact inventory is rehashed. Run full functional validation and benchmark; compare matching workloads, document limitations. Real artwork and physical acceptance remain manual.
7. **Admission:** record revision, scope, evidence and remaining blockers. Owner approves creative content and physical acceptance. A passing test fixture is not production admission.

## Isolated executable example

`browser-tests/extension-fixture.cjs` creates a separate registry with a test-only fixture-marker channel appended after the five established channels. It registers exact scalar keys and validates them. In a detached DOM host and detached Three.js group, the fixture exercises activation, identity-preserving relocation, deactivation and empty-square removal. It retains declared inputs, outputs and adapter inventories. It is not loaded by the application, does not render pixels, has no storage or network authority, and does not introduce a new player-facing layer. Production registry remains fixed to the five existing channels. No runtime third-party plugin API or sandbox is created.

## Evidence schema 4

The full bundle now requires renderer-conformance.json (schema 2, each of the 12 cases contains its portable game record) and extension-admission.json. Python independently legally replays those records, checks exact case order/move sequence and common settings/layout, and reconstructs expected DOM/scene values and counts. It also checks the four detached fixture cases. Hashes plus structural/content checks are not a signature or proof of actual GPU pixels. Older evidence schema 3 remains historical evidence of its own commit; use that commit's verifier, not the schema 4 verifier, for those bundles.
