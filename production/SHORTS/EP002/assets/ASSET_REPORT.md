# EP002 asset preparation report

Current visual direction: **3D Cinematic Stickman**. One reusable volumetric Blender rig powers Suami, Istri, Kurir and Penjaga Warung. The Indonesian home, warung, furniture, props and cinematic lighting remain full 3D.

## Current character asset

- Master `.blend`: `local-assets/created/EP002/stickman-v01/stickman_master.blend`
- Four animated role GLBs, one shared 39-bone skeleton contract, two hand IK chains, two foot IK chains, head/gaze controls and minimal face controls.
- The native master contains 14 named actions for walk, sit, lie down, phone, parcels, door/kitchen interactions, handoff, gaze and expressions.
- Each role has front, side, back, face, expression, gaze and phone-grip checkpoints. A shared action contact sheet covers the core poses.
- One single-frame living-room integration checkpoint combines Suami, a phone and the existing 3D sofa/environment blockout. It is an asset review image, not a video render.
- Blender 5.3.1 reopened the native master and reimported all four GLBs. The role skeletons and actions validate. Native Blender IK constraints are retained in `.blend`; GLB contains skeleton and exported actions, not Blender IK constraints.
- Owner visual/acting approval remains pending.

## Archived human-character work

Superseded human cast outputs and their old authored download bundle were retained under `local-assets/archive/EP002/legacy-characters-20261229/`. The tracked [archive manifest](../../../../assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json) lists every file, source path, byte count and verified SHA-256. The archive currently contains 164 files and 855,776,814 bytes.

## Full asset registry

The current registry is [assets/shorts-ep002/ASSET_REGISTRY.json](../../../../assets/shorts-ep002/ASSET_REGISTRY.json). It tracks the deduplicated environment, furniture, story props, materials, animation, audio, source licenses, checksums, validations and gaps. The current package remains asset preparation only. EP001, the original narration and the active production engine were not changed.
