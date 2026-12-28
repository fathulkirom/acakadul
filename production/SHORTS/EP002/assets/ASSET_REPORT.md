# EP002 asset preparation report

> **Scope note:** This report records work made for the earlier full-3D brief. The currently inspected Shorts project instructions pivot to pure 2.5D. Treat this Blender/GLB pack as a historical standalone prototype, not an approved runtime package for the current engine target. See `CINEMATIC_ENGINE_AUDIT.md`.

## Current delivery

The original authored Blender scene is available at `local-assets/created/EP002/acakadul_ep002_original_asset_pack.blend` (563,333 bytes). Its GLB export is `local-assets/created/EP002/acakadul_ep002_original_asset_pack.glb` (4,596,352 bytes). The scene contains 490 objects in 58 collections, including the Indonesian house and warung cutaway, street context, four cast designs, furniture, kitchen and story props, procedural materials, four weighted 16-bone rigs, and 48 animation actions. Blender 5.3.1 reimported the GLB and found 490 objects, 484 meshes, four armatures and 48 actions.

The scene has first-pass procedural geometry and visible material colors. It is a usable layout and animation starter, not a polished final character/prop library. Hand/finger controls, dedicated face shapes, close-up surface detail and shot-level contact review remain open. Individual pivots and dimensions have not all received a production audit. The two HDRI rows are blocked because the scene uses a procedural world.

Four rendered local previews are available: `asset-overview.png`, `house-warung-cutaway.png`, `character-sheet.png`, and `prop-contact-sheet.png` beside the Blender files. Ten original generated audio clips have matching `.dat` sources and gain-adjusted WAV/MP3 mixes. Three audio requirements remain blocked because no verified local file was recovered: home ambience, street ambience and phone alert. Generated audio was not auditioned in this session.

## Registry counts

| Status | Count | Meaning in this delivery |
|---|---:|---|
| CREATE | 128 | Original scene assets/actions or locally saved audio exist; not all have final close-up polish |
| MODIFY | 1 | Hand/finger grasp controls need completion |
| REUSE | 2 | EP001 procedural references were inspected read-only |
| DOWNLOADED | 1 | CC0 ambientCG Concrete001 source archive validated |
| BLOCKED | 6 | Face control rig, two HDRIs, and three unrecovered audio clips |

## Audio prepared

Kitchen ambience, warung ambience, footsteps, door, motorcycle, cardboard, tape, plastic bag, dishes and water are stored under `local-assets/audio/ep002/`. Each has its original WAV plus the matching Sound `.dat`; locally gain-adjusted WAV and MP3 copies are provided for easier editorial use. WAVs and MP3s decoded successfully with ffmpeg. Peak/RMS checks were recorded during normalization. These clips are original generated outputs, not CC0, and the delivery license note is in `LICENSES.md`.

## External material

Concrete001 was downloaded from ambientCG. The original ZIP is 4,555,947 bytes, SHA-256 `3d5e2b03b31865d6f277ff03e313c96d747d2c67602e96d88bb9cd6d7740f7db`. Its nine members were listed and extracted; maps and the material file are present. The archive is CC0 1.0. The source material preview was rendered and inspected.

## Validation and limitations

| Check | Result |
|---|---|
| Blender scene | Opens in Blender 5.3.1; 490 objects, 58 collections |
| GLB compatibility | Exported and reimported in Blender 5.3.1; 490 objects, 484 meshes, 4 armatures, 48 actions |
| Rig deformation | Four armatures; weighted segmented geometry; upper-arm rotation deformation smoke-check passed; close-up skinning still needs polish |
| Animation | 48 NLA actions covering walk, sit, lie, stand, phone, pickup/carry, door, handoff/transaction, kitchen activity and secondary beats, with variants across four characters |
| Materials | Procedural authored materials plus one separately downloaded CC0 PBR archive; no HDRI files |
| Audio | Ten source WAV/`.dat` pairs and ten WAV/MP3 mix pairs decoded; no listening review; home/street ambience and phone alert blocked |
| Scale and pivots | Metric scene; object-level audit and prop-specific origin checks still needed |
| EP001 isolation | Read-only manifest audit; no EP001 files changed |
| Git storage | Large model, audio and source archives stay in ignored `local-assets/`; scripts and registry/docs are tracked |

The registry is `asset-registry.json`; missing work is itemized in `MISSING_ASSETS.md`. No EP002 video production was started and nothing was merged into the production branch.
