# EP002 remaining asset and review queue

| ID | Status | Item | Evidence / next step |
|---|---|---|---|
| AUDIO-HOME-REVIEW | DOWNLOADED | Home room-tone candidate | `local-assets/collected/EP002/source-assets/audio/pixabay/home_room_tone_139064.mp3`; decoded PASS. Owner listening review for exact scene fit. |
| AUDIO-STREET-REVIEW | DOWNLOADED | Neighborhood street ambience candidate | `local-assets/collected/EP002/source-assets/audio/pixabay/street_ambience_9269.mp3`; decoded PASS. Generic city recording; owner review for Indonesian neighborhood fit. |
| AUDIO-PHONE-REVIEW | MODIFY | Smartphone keyboard Foley candidates | 48 kHz source decoded PASS; original peaks at -25.4 dBFS, with a separate `+18 dB` WAV at -7.4 dBFS. An alternate 8 kHz mono phone-typing file is retained but blocked for final fidelity. Owner listening review for sound quality and action timing. |
| GAP-CHAR-OWNER-REVIEW | BLOCKED | Owner visual review of all four V23 characters | Review turnarounds, face, all 19 joint close-ups per role, expressions, complete action videos and the [V21 → V23 knee comparison](../../local-assets/created/EP002/stickman-master-v23/checkpoints/before-after-v21-v23.png). V23 corrects the ring-like knee contour; broad hand poses still need review. |
| GAP-ANIM-OWNER-REVIEW | BLOCKED | Owner review of movement and object contact | Review the four V23 all-action previews and room still, focusing on phone, parcel, door, sofa support, floor contact and handoff. The sofa pose/contact still needs an owner decision. |
| GAP-PERFORMANCE | BLOCKED | Production-scene playback and interaction review through the `.blend` renderer path | The V23 isolated fixture preflighted 17 role/action mappings and rendered 4 frames; the current renderer does not import GLB directly. Full production-scene playback/contact review remains unverified. Evidence: `local-assets/created/EP002/stickman-master-v23/engine-compatibility/engine-playback-validation.json`. |
| GAP-AUDIO-LEGACY-RIGHTS | BLOCKED | Provenance and redistribution rights for 32 existing project-local audio files | Decode passes; per-file creator/license evidence is absent. They stay local and are excluded from redistribution. |
| GAP-ANIM-RETARGET | MODIFY | Optional UAL retarget | Not required by the custom shared stickman rig. Retarget only if a future shot needs those clips. |

The three new Pixabay candidates allow commercial creative-project use and modification. Pixabay prohibits redistribution of the source audio on a standalone basis, so the MP3s stay outside Git. Their source pages, creators, license terms, sizes and checksums are recorded in `audio-source-ledger.json`.

This queue does not authorize or represent a full EP002 scene or video render. `PRODUCTION_READY` stays false while owner and engine review items remain open.
