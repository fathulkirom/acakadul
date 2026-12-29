# EP002 Asset Preparation Report

## Current stickman character checkpoint

The current owner-review candidate is `local-assets/created/EP002/stickman-master-v17/`. It contains four volumetric stickman variants built from one reusable 43-bone rig. The four variants contain 159 character mesh objects. Large Blender, GLB, image and video files remain in ignored local storage; the tracked registry records their paths, checksums and validation summaries.

- **Geometry and rig:** all required components, outward normals, connected components, valid materials, transforms, parenting and normalized weights pass. Torso/shoulders/sleeves, each upper-arm/elbow/forearm and each thigh/knee/shin are fused remeshed shells with blended weights. Every role has four two-bone IK constraints and the same 43-bone hierarchy. Maximum audited joint surface gap is 4.220 mm. No rotation-limit constraints or IK/FK switch are present.
- **Animation:** all 22 action labels per role are checked at every saved integer frame: 400 frames per role, 1,600 total. There are 14 performance/interaction actions and eight expression/blink actions. Joint continuity, IK reach, floor/walk and interaction proxy checks pass. Maximum hand target residual is about 0.061 mm; maximum foot residual is 6.315 mm against 10 mm. Walk stance slide is 0 mm/frame.
- **Export:** all four V17 GLBs passed fresh-process reimport and full-frame parity: 63,600 mesh/action-frame samples and 2,035,200 distributed surface points. Maximum bounds delta is 0.002593 mm and maximum surface delta 0.002958 mm, below the 2 mm tolerance. Each export retains all 43 bones, its mesh/material set and all 22 actions.
- **Review evidence:** front/side/back and face views; 14 performance-action poses per role; nine expression/blink previews; 19 joint close-ups per role; all-action videos; frame-interval sheets; a ten-pose environment-fit sheet; an isolated living-room integration still; and four active-renderer fixture frames. Evidence is local and linked in [acceptance criteria](ACCEPTANCE_CRITERIA.md).

Current gates are `TECHNICAL_PASS=true`, `ANIMATION_PASS=true`, `EXPORT_PASS=true`, `VISUAL_PASS=REVIEW_REQUIRED` and `PRODUCTION_READY=false`. A four-frame isolated renderer fixture preflighted 17 current role/action mappings. It proves those test mappings can render, not full production-scene playback. The active renderer consumes `.blend` objects/actions and has no direct GLB importer. The visual, acting and interaction review is still for the owner; some action/expression renders read stiff.

## Defect and repair summary

The Suami V10 preview showed an arm as visually separate from the torso. The previous validator checked mesh existence, intersections and GLB import but not seam appearance. V14 showed scalloped seams where independent bump coordinates restarted across overlapping shells. V15 fused shoulders/torso/sleeves; V16 fused knees after a residual knee seam; V17 fused elbows after close-ups found another residual seam. The validator now gates all three fused shell groups, connected components and blended weights and checks continuity/contact proxies over every saved frame. The renderer now isolates selected roles and stages handoff with two actors at a counter.

Detailed measurements, thresholds, rig limits and root-cause analysis are in [CHARACTER_AUDIT.md](CHARACTER_AUDIT.md). A completed script run cannot grant `VISUAL_PASS` or `PRODUCTION_READY`.

## Other asset groups

The tracked registry covers 137 deduplicated requirements, 60 Poly Haven assets, 77 authored modular GLBs and 37 decoded audio files. The audio set includes 32 existing project-local files whose creator and license evidence is absent, four Pixabay candidates with documented commercial-use and modification terms, and a separate +18 dB WAV derivative of the 48 kHz phone Foley source. Pixabay sources stay local because standalone source redistribution is prohibited. A second phone-typing candidate is blocked for final Foley quality because the original is only 8 kHz mono. The ambience and primary phone Foley candidates are collected; owner listening review remains open. Per-item provenance, licenses, checksums and validation notes are in `assets/shorts-ep002/ASSET_REGISTRY.json`, its EP002 compatibility copy and `assets/shorts-ep002/audio-source-ledger.json`.

## Archived human-character work

Superseded human-cast outputs and the authored download bundle remain under `local-assets/archive/EP002/legacy-characters-20261229/`. The tracked [archive manifest](../../../../assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json) records 164 files, 855,776,814 bytes, original paths and verified SHA-256 values.

## Boundary

The [Cinematic Production Engine master plan](https://github.com/fathulkirom/acakadul/blob/architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md) describes a proposed architecture, not a fully implemented engine. This checkpoint implements the reusable character generator, all-frame audit, export validator and review previews needed for this character pack. It does not create an episode scene or full video, alter EP001, edit the original narration or merge into `main`. Large binaries and review renders remain in ignored local storage.
