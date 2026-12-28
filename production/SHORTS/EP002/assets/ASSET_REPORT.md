# EP002 asset preparation report

## Current checkpoint

Work is isolated on `assets/shorts-ep002`. The current character checkpoint is Suami V10, built in Blender 5.3.1 from original volumetric geometry and procedural PBR materials. It contains a 43-bone rig, two hand IK chains, two foot IK chains, elbow/knee pole controls, independent pupil and eye controls, head control, four articulated fingers plus thumb per hand, sandals, hair and a role-specific shirt.

- Native master: `local-assets/created/EP002/stickman-suami-v10/stickman_master.blend` — 421,901 bytes, SHA-256 `c88ac58dfb75c76fa7d937a7b04060845d437d8c9ec7d44cd91677d95ec36a51`.
- Animated export: `local-assets/created/EP002/stickman-suami-v10/suami.glb` — 1,430,284 bytes, SHA-256 `b4e05c62a8befeba05ab518f17b8d3e35d12ed71c824eb1e0ca63f7965dc1aef`.
- Validation: Blender reopened the `.blend`; GLB reimported with one armature, 43 bones, 57 meshes and 14 named animation actions. Native rig/weight/IK/action checks and GLB import checks pass.
- Per-character review sheet: `local-assets/created/EP002/stickman-suami-v10/checkpoints/suami/contact-sheet.png`.
- Action sheet: `local-assets/created/EP002/stickman-suami-v10/checkpoints/master_actions/contact-sheet.png`.
- Motion sheets: 10 sequences covering walk, sit, lie down, idle breathing, phone, box lift, parcel opening, door, kitchen and handoff.
- Visual acting and role approval remain pending. Technical PASS does not mean owner approval.

## Role migration order

Suami V10 is the only candidate on the current 43-bone contract. Istri, Kurir and Penjaga Warung V01 remain available as earlier candidates but use the older 39-bone contract. The registry marks them `MODIFY` until each is rebuilt and checkpointed in sequence on the current shared contract. This avoids claiming four compatible final variants while only Suami has been migrated.

## Other asset groups

- The 137 deduplicated requirements remain in the full registry. The 77 locally authored modular GLBs passed Blender import validation. 60 Poly Haven CC0 source files were downloaded and checked against provider size/MD5 declarations, and were opened and previewed in Blender.
- 32 existing audio files decode successfully. Individual creator/license evidence is missing for these local audio files, so redistribution rights are `BLOCKED`; the files are not added to the CC0 bundle.
- Missing ambience and phone foley, character role migration, owner review and other gaps are listed in the full registry and `MISSING_ASSETS.md`.

## Archived human-character work

Superseded human-cast outputs and their old authored download bundle remain under `local-assets/archive/EP002/legacy-characters-20261229/`. The tracked [archive manifest](../../../../assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json) records 164 files, 855,776,814 bytes, original paths and verified SHA-256 values.

## Engine and production boundary

The referenced Cinematic Engine master plan is an architecture proposal. The existing EP002 Blender asset library, source assets, materials, shot timeline and render utilities were audited; only currently needed modules were used or extended. This checkpoint does not modify the active production engine, EP001, the source narration or `main`, and it does not render a complete EP002 video.

The complete status, license evidence, checksums, validation and gap list are in [ASSET_REGISTRY.json](../../../../assets/shorts-ep002/ASSET_REGISTRY.json). Large binaries and previews remain in local storage.
