# EP002 Asset Preparation Report

## Current stickman character checkpoint

The current owner-review candidate is `local-assets/created/EP002/stickman-master-v23/`. It contains four volumetric stickman variants built from one reusable 43-bone rig and 159 character mesh objects total. Large Blender, GLB, image and video files remain in ignored local storage; the tracked registry records their paths, checksums and validation summaries.

- **Geometry and rig:** all required components, outward normals, connected components, valid materials, transforms, parenting and normalized weights pass. Torso/shoulders/sleeves, each upper-arm/elbow/forearm and each thigh/knee/shin are fused remeshed shells with blended weights. Every role has four two-bone IK constraints and the same 43-bone hierarchy. Maximum audited joint surface gap is 4.220 mm. No rotation-limit constraints or IK/FK switch are present.
- **Animation:** all 22 action labels per role are checked at every saved integer frame: 457 frames per role, 1,828 total. The per-frame continuity, IK reach, floor/walk and interaction proxy checks pass. Maximum IK target residual is 6.314 mm against 10 mm; walk stance slide is 0 mm/frame. No continuity findings remain under the 120 mm/frame and 45°/frame audit limits.
- **Export:** all four V23 GLBs passed fresh-process reimport and full-frame parity: 72,663 mesh/action-frame samples and 2,325,216 distributed surface points. Maximum bounds delta is 0.002593 mm and maximum surface delta 0.002958 mm, below the 2 mm tolerance. Each export retains all 43 bones, its mesh/material set and all 22 actions.
- **Review evidence:** front/side/back and face views; 14 action-pose previews per role; nine expression/blink previews; 19 joint close-ups per role; all-action videos; frame-interval sheets; an isolated living-room integration still; and four active-renderer fixture frames. Evidence is local and linked in [acceptance criteria](ACCEPTANCE_CRITERIA.md).

Current gates are `TECHNICAL_PASS=true`, `ANIMATION_PASS=true`, `EXPORT_PASS=true`, `VISUAL_PASS=REVIEW_REQUIRED` and `PRODUCTION_READY=false`. A four-frame isolated renderer fixture preflighted 17 current role/action mappings. It proves those test mappings can render, not full production-scene playback. The active renderer consumes `.blend` objects/actions and has no direct GLB importer. V23 removes the knee ring seen in V21. The owner still needs to review hand poses and sofa support/contact.

## Defect and repair summary

The Suami V10 preview showed an arm as visually separate from the torso. The previous validator checked component presence and nearby surfaces but not a connected torso/shoulder and limb shell or the rendered seam. V15 fused shoulders/torso/sleeves; V16 fused knees; V17 fused elbows. The latest audit evaluates topology and those fused shells through every saved action frame. A stricter V19 continuity check then exposed an IK branch change during the door reach and a handoff reach that moved finger tips too quickly. V21 moves the door elbow pole off the target plane and spreads both reach actions across more frames. The four-role shared generator carries these changes to every variant.

Detailed measurements, thresholds, rig limits and root-cause analysis are in [CHARACTER_AUDIT.md](CHARACTER_AUDIT.md). A completed script run cannot grant `VISUAL_PASS` or `PRODUCTION_READY`.

## Other asset groups

The tracked registry covers 137 deduplicated requirements, 60 Poly Haven assets, 77 authored modular GLBs and 37 decoded audio files. The audio set includes 32 existing project-local files whose creator and license evidence is absent, four Pixabay candidates with documented commercial-use and modification terms, and a separate +18 dB WAV derivative of the 48 kHz phone Foley source. Pixabay sources stay local because standalone source redistribution is prohibited. A second phone-typing candidate is blocked for final Foley quality because the original is only 8 kHz mono. The ambience and primary phone Foley candidates are collected; owner listening review remains open. Per-item provenance, licenses, checksums and validation notes are in `assets/shorts-ep002/ASSET_REGISTRY.json`, its EP002 compatibility copy and `assets/shorts-ep002/audio-source-ledger.json`.

## Archived human-character work

Superseded human-cast outputs and the authored download bundle remain under `local-assets/archive/EP002/legacy-characters-20261229/`. The tracked [archive manifest](../../../../assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json) records 164 files, 855,776,814 bytes, original paths and verified SHA-256 values.

## Boundary

The [Cinematic Production Engine master plan](https://github.com/fathulkirom/acakadul/blob/architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md) describes a proposed architecture, not a fully implemented engine. This checkpoint implements the reusable character generator, all-frame audit, export validator and review previews needed for this character pack. It does not create an episode scene or full video, alter EP001, edit the original narration or merge into `main`. Large binaries and review renders remain in ignored local storage.
