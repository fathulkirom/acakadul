# EP002 Asset Preparation Report

## Character audit checkpoint

The current owner-review candidate is `local-assets/created/EP002/stickman-master-v14/`. It contains four volumetric 3D stickman variants built from one reusable 43-bone rig. Large Blender, GLB, image and video files remain in ignored local storage; tracked registry entries contain their checksums and evidence paths.

- Geometry and rig audit: 201 character mesh objects total; 43 bones and four two-bone IK constraints in each role; 41–53 tested surface connections per role. All required body and role-specific components are present. Mesh topology, normals, materials, parents, normalized weights and transforms have no findings. Maximum animated pivot separation is under 0.00031 mm. No rotation-limit constraints or IK/FK switch are present; those are documented limits.
- Animation audit: all 22 actions are sampled at every saved integer frame, 400 frames per role (1,600 total). All roles pass joint continuity, IK target and grounded-foot checks. Hand target residuals peak at 0.061 mm; foot residuals peak at 6.315 mm against 10 mm. Walk-contact sliding is 0 mm/frame. Eight expression states have distinct control signatures.
- Export audit: four GLBs reimport into Blender with the 43-bone skeleton, all role meshes, materials and 22 actions. The validator compares every mesh at every saved action frame: 80,400 mesh-pose samples and 2,572,800 distributed surface points. Maximum world-bounds and sampled-surface deltas are 0.002593 mm and 0.002958 mm against a 2 mm tolerance; no role has missing parts or export-frame findings.
- Review evidence: front, side, back, face close-up, gaze and phone-pose views; 14 action poses per role; eight expressions plus blink; 19 joint close-ups; all-action videos; a ten-pose room-fit contact sheet; a living-room integration still; and four active-renderer fixture frames. Contact sheets and previews are local and linked in `ACCEPTANCE_CRITERIA.md`.

Current gates: `TECHNICAL_PASS=true`, `ANIMATION_PASS=true`, `EXPORT_PASS=true`, `VISUAL_PASS=REVIEW_REQUIRED`, and `PRODUCTION_READY=false`. The owner must review the visual evidence. A V14 renderer fixture preflighted 17 current role/action mappings and rendered four samples; full production-scene playback is not verified. The renderer consumes `.blend` objects/actions and has no direct GLB importer. The rig has no rotation limits or IK/FK switch. Its meshes use normalized single-bone weights and overlapping joint volumes rather than smooth cross-joint skinning. These are documented rig limits, not hidden validator passes.

## Defects, causes and repairs

The Suami V10 preview showed a detached-looking arm. V01 all-frame measurement found 61–72 mm shoulder gaps. The earlier validator only checked rig presence, weights, action names and whether a GLB imported. It never checked physical joint distances, mesh topology or deformation over time. The original sphere builder also duplicated pole vertices, leaving open boundaries on closed meshes.

The shared generator moved the shoulder origin inward and added an overlapping joint volume, then corrected sphere topology. Close-up review found an oversized knee joint, and walk-cycle inspection found a planted foot sliding on the ground. Those shared generator issues were corrected before V07.

V08 all-frame auditing exposed further design defects: the hair and helmet shells sat too far from the head; the apron used a sparse flat face whose straight chord cut behind the torso; its pocket also missed the bib. The generator now shapes head caps to the head ellipsoid, wraps the apron with a curved grid, seats the pocket in the bib, and parents the shirt collar to the neck control. A complete audit of all roles and frames then passed geometry and animation checks.

The first mesh-by-mesh GLB comparison also exposed two validator/export issues. Switching among sparse native actions without clearing the previous pose contaminated the comparison; the validator now resets each rig to rest before sampling. Blender's GLB importer also creates one `Icosphere` custom-shape helper for the 43 bones; this is not a rendered character mesh and is excluded from export mesh counts. The exporter applies non-armature modifiers, and the reimport check compares every actual character mesh at every saved action frame.

The V09 deep audit exposed one further animation defect: the old walk cycle yawed the pelvis and bounced the root while a foot was meant to be planted. Its foot-control trajectory also moved horizontally while the sole was close to the floor. The shared generator now keeps pelvis/root motion planted during support and moves the foot horizontally only during the lifted swing. The strict stance test now reports no measured horizontal sliding. The V14 audit then found two additional defects: translations were authored in character axes instead of each rolled bone's local channel basis, and the low carry-box hand target was outside the IK chain's reach. The generator now converts these translations correctly and keeps the box target reachable. The audit measures hand and foot IK target residuals every saved action frame. The detailed method, thresholds and per-role evidence are in [CHARACTER_AUDIT.md](CHARACTER_AUDIT.md).

The validator is layered so a successful script run cannot grant `VISUAL_PASS` or `PRODUCTION_READY`. It explicitly reports unresolved review gates, limits and engine dependencies.

The test fixture initially lost action aliases on save because the aliases had no users; Blender discarded them and the renderer fell back to neutral poses. The fixture now marks aliases as fake users and asserts they survive save/reopen before render. The final fixture produced four valid portrait frames and a contact sheet. These frames prove the adapter/renderer path executes, not that all production shots or contacts are visually approved. See [the character audit](CHARACTER_AUDIT.md) for exact mappings, evidence and limitations.

## Other asset groups

The tracked registry covers 137 deduplicated requirements, 60 Poly Haven assets, 77 authored modular GLBs and 37 decoded audio files. The audio set includes 32 existing project-local files whose creator and license evidence is absent, four Pixabay candidates with documented commercial-use and modification terms, and a separate +18 dB WAV derivative of the 48 kHz phone Foley source. Pixabay sources stay local because standalone source redistribution is prohibited. A second phone-typing candidate is blocked for final Foley quality because the original is only 8 kHz mono. The ambience and primary phone Foley candidates are collected; owner listening review remains open. Per-item provenance, licenses, checksums and validation notes are in `assets/shorts-ep002/ASSET_REGISTRY.json`, its EP002 compatibility copy and `audio-source-ledger.json`.

## Archived human-character work

Superseded human-cast outputs and the authored download bundle remain under `local-assets/archive/EP002/legacy-characters-20261229/`. The tracked [archive manifest](../../../../assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json) records 164 files, 855,776,814 bytes, original paths and verified SHA-256 values.

## Boundary

The [Cinematic Production Engine master plan](https://github.com/fathulkirom/acakadul/blob/architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md) describes a proposed architecture, not a fully implemented engine. This checkpoint implements the reusable character generator, all-frame audit, export validator and review previews needed for this character pack. It does not create an episode scene or full video, alter EP001, edit the original narration or merge into `main`. Large binaries and review renders remain in ignored local storage.
