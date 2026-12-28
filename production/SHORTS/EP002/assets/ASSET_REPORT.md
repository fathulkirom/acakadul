# EP002 Asset Preparation Report

## Character audit checkpoint

The current candidate is `local-assets/created/EP002/stickman-master-v08/`. It is a procedural Blender 5.3.1 pack with four volumetric 3D stickman variants on one reusable 43-bone rig. The previous V07 files remain available locally as the visual comparison baseline.

- Master `.blend`: 1,309,703 bytes; SHA-256 `6cda7a58cb47dfe4815d73497f32852fe4776298555fbc891229766047d2a0b4`.
- Four GLBs: 6,094,452 bytes combined: Suami 1,656,336; Istri 1,472,372; Kurir 1,479,388; Penjaga Warung 1,486,356 bytes. Individual checksums are recorded in the registry.
- Geometry and rig audit: 43 bones, four two-bone IK constraints per role, 195 mesh objects total, and 39–53 tested surface connections per role. All 22 actions were evaluated at every integer frame (400 frames per role). Maximum measured connected-pair gap is 4.22 mm against a 6 mm tolerance. Mesh topology, closed-mesh signed volume, cap-shell normals, material nodes, parenting, vertex weights and transforms have no findings.
- Animation audit: all four roles pass all-frame continuity and joint checks. Stand foot clearance is within tolerance; each foot has 16 walk-contact frames. Highest measured walk slide is 30.2 mm per frame, under the 60 mm limit. Eight expression control states are distinct; blink is separately previewed.
- Export audit: all four GLBs are reimported into Blender. The validator compares 8,580 named-mesh bounds against the Blender master across start, midpoint and end samples of all 22 actions. Maximum world-space bounds delta is 1.33 micrometres against a 10 mm tolerance; all four imports pass.
- Review evidence: 14 action poses per role, front/side/back and face views, expression and blink sheets, 13 joint close-ups per role, 10 motion-sequence sheets per role, and a 400-frame all-action preview video per role (320×480, 12 fps). The room-fit image uses the EP002 living-room blockout copy; its source file is not overwritten.

Current gates: `TECHNICAL_PASS=true`, `ANIMATION_PASS=true`, `EXPORT_PASS=true`, `VISUAL_PASS=REVIEW_REQUIRED` and `PRODUCTION_READY=false`. The rig currently has no rotation-limit constraints; its authored actions are checked, but arbitrary animator poses are not clamped. Mesh sections use normalized rigid single-bone weights with overlapping joint volumes rather than smooth cross-joint skin weights. Engine-side GLB playback also remains unverified.

## Defects, causes and repairs

The Suami V10 preview showed a detached-looking arm. V01 all-frame measurement found 61–72 mm shoulder gaps. The earlier validator only checked rig presence, weights, action names and whether a GLB imported. It never checked physical joint distances, mesh topology or deformation over time. The original sphere builder also duplicated pole vertices, leaving open boundaries on closed meshes.

The shared generator moved the shoulder origin inward and added an overlapping joint volume, then corrected sphere topology. Close-up review found an oversized knee joint, and walk-cycle inspection found a planted foot sliding on the ground. Those shared generator issues were corrected before V07.

V08 all-frame auditing exposed further design defects: the hair and helmet shells sat too far from the head; the apron used a sparse flat face whose straight chord cut behind the torso; its pocket also missed the bib. The generator now shapes head caps to the head ellipsoid, wraps the apron with a curved grid, seats the pocket in the bib, and parents the shirt collar to the neck control. A complete audit of all roles and frames then passed geometry and animation checks.

The first mesh-by-mesh GLB comparison also exposed two validator/export issues. Switching among sparse native actions without clearing the previous pose contaminated the comparison; the validator now resets each rig to rest before sampling. Blender's GLB importer also creates one `Icosphere` custom-shape helper for the 43 bones; this is not a rendered character mesh and is excluded from export mesh counts. Finally, the apron bevel was omitted because the exporter did not apply non-armature modifiers. The exporter now bakes those modifiers, and the reimport check compares each actual character mesh across action samples.

The validator is layered so a successful script run cannot grant `VISUAL_PASS` or `PRODUCTION_READY`. It explicitly reports unresolved review gates, limits and engine dependencies.

## Other asset groups

The tracked registry covers 137 deduplicated requirements, 60 Poly Haven files, 77 authored modular GLBs and 32 local audio files that decoded successfully. Per-item provenance, licenses, checksums and validation notes are in `assets/shorts-ep002/ASSET_REGISTRY.json` and its EP002 compatibility copy. Home ambience, neighborhood-street ambience and phone Foley remain blocked. The 32 local audio files still lack per-file creator and license evidence, so they are not redistributed in Git.

## Archived human-character work

Superseded human-cast outputs and the authored download bundle remain under `local-assets/archive/EP002/legacy-characters-20261229/`. The tracked [archive manifest](../../../../assets/shorts-ep002/LEGACY_CHARACTER_ARCHIVE.json) records 164 files, 855,776,814 bytes, original paths and verified SHA-256 values.

## Boundary

The [Cinematic Production Engine master plan](https://github.com/fathulkirom/acakadul/blob/architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md) describes a proposed architecture, not a fully implemented engine. This checkpoint implements the reusable character generator, all-frame audit, export validator and review previews needed for this character pack. It does not create an episode scene or full video, alter EP001, edit the original narration or merge into `main`. Large binaries and review renders remain in ignored local storage.
