# EP002 outstanding assets and reviews

## Character and engine review

- V23 passes the native geometry/rig audit, all-frame animation checks and fresh GLB reimport parity for all four stickmen. The candidate includes the reusable 43-bone rig, 22 named tracks per character, four GLBs, turnarounds, face/expression views, 19 joint close-ups per role, action videos and motion interval sheets.
- V23 corrects the ring-like knee profile visible in V21. Owner visual review remains required for hand/finger readability, foot grounding, sofa support/contact, package/phone/door/kitchen actions, clipping, shadows, acting and camera perspective. Keep `VISUAL_PASS=REVIEW_REQUIRED` and `PRODUCTION_READY=false` until review is recorded.
- The isolated fixture preflighted 17 role/action mappings and rendered four representative frames through the unmodified active renderer. The renderer uses `.blend` actions and does not import GLB directly. Full production-scene and all-shot playback are not verified.
- See the [V23 evidence links](ACCEPTANCE_CRITERIA.md) and the [detailed audit](CHARACTER_AUDIT.md).

## Audio review

- Home room tone and neighborhood street ambience candidates are downloaded and decode successfully. Owner listening review for fit to the Indonesian home and street context remains open.
- The 48 kHz phone-keyboard candidate and its separate +18 dB derivative are available for review. A second 8 kHz mono phone-typing candidate is recorded but blocked for final Foley fidelity.
- The 32 existing local audio files decode, but per-file creator and license evidence is missing. They remain local and excluded from redistributed bundles.

## Optional and non-blocking

- Quaternius UAL retargeting is optional because the stickman pack has its own reusable rig.
- Continue to keep this branch in asset preparation; do not create the EP002 production scene or video in this checkpoint.

Authoritative statuses, sources and file details are in `assets/shorts-ep002/MISSING_ASSET_QUEUE.md`, `assets/shorts-ep002/ASSET_REGISTRY.json` and `assets/shorts-ep002/audio-source-ledger.json`.
