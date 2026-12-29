# EP002 Stickman Character Pack Audit — V17

Date: 2026-12-29
Candidate: `local-assets/created/EP002/stickman-master-v17/`
Blender: 5.3.1
Scope: Suami, Istri, Kurir and Penjaga Warung. Asset and isolated renderer checks only; no episode production scene or video was created.

## Release gates

| Gate | V17 result | Meaning |
|---|---|---|
| `TECHNICAL_PASS` | PASS | Required anatomy, closed outward-facing geometry, connected fused joint shells, materials, transforms, 43-bone hierarchy, pivots, parenting, weights and IK constraints pass automated checks. |
| `ANIMATION_PASS` | PASS | All 22 actions per role checked at every integer frame: 400 frames per character and 1,600 role-frames. Temporal continuity, IK reach, floor/walk and prop-contact proxy checks pass. |
| `EXPORT_PASS` | PASS | Four freshly imported V17 GLBs retain the rig, meshes, materials and all 22 baked actions; full-frame bounds and sampled-surface parity pass. |
| `VISUAL_PASS` | REVIEW REQUIRED | Owner review remains open for silhouette, joints, expressions, every action interval, visual contacts, lighting, camera and scene fit. Some acting reads stiff in the rendered review sheets. |
| `PRODUCTION_READY` | NO | Requires owner visual approval and production-equivalent playback. The active renderer consumes `.blend`, not GLB. |

Automated PASS values do not set visual approval or production readiness.

## Defect, root cause and repair

The Suami V10 preview showed an arm apparently detached from the torso. The earlier validator checked rig and mesh existence, intersections and GLB import; it did not require a continuous rendered seam or inspect the visual result. V14 close-ups showed scalloped shoulder, elbow and knee boundaries. Separate capsule objects had independently generated bump coordinates, so shading restarted at the shell boundaries. A proximity/intersection check incorrectly treated those boundaries as adequate contact.

The shared generator was repaired incrementally. V15 remeshed the torso, shoulder volume and sleeves into one garment shell. V16 fused each thigh, knee and shin after a knee close-up still showed a scalloped boundary. V16 close-ups then showed residual elbow scalloping. V17 now remeshes the upper arm, elbow and forearm into one shell as well. The fused garment and both limb shells use localized blended weights. The remesh voxel is 6 mm to retain smooth joints while keeping exported pack size practical.

The validator now checks one connected fused shoulder/torso garment, fused elbow and knee shells, blended vertex weights, mesh components and joint proximity over every saved action frame. It checks required components, normals/topology, transforms, pivots, parenting, skin weights, IK residuals, foot/prop contact proxies, and fresh GLB import parity. This catches the demonstrated false PASS condition; it cannot certify that a pose looks natural.

The audit also exposed defects in the validator itself. A hard-coded minimum of 40 meshes rejected the valid 37–38 mesh roles, the evidence check expected 14 clips when the complete pack has 22, and the evidence path root was undefined. These checks are corrected and the final V17 run completed with native technical, animation and export gates true. The renderer fixture and owner visual sign-off remain separate gates.

## Geometry and rig

All variants share `ACAKADUL_EP002_STICKMAN_MASTER_01`, the same 43 bone names and parent hierarchy, and four two-bone IK constraints. They contain 159 mesh objects total. Head, face details, neck, torso, pelvis, arms, hands/fingers, legs, shoes, role accessories and material assignments are checked. The fused torso/shoulder garment, upper-arm/elbow/forearm shells and thigh/knee/shin shells are each single connected components with normalized blended weights. Mesh checks found no missing required component, degenerate face, boundary/wire/non-manifold edge, inward normal, invalid parent, invalid transform, or weight-sum error.

| Role | Mesh objects | Frames | Max audited surface gap | Geometry | Rig |
|---|---:|---:|---:|---|---|
| Suami | 47 | 400 | 3.962 mm | PASS | PASS |
| Istri | 37 | 400 | 3.796 mm | PASS | PASS |
| Kurir | 38 | 400 | 4.220 mm | PASS | PASS |
| Penjaga Warung | 37 | 400 | 4.067 mm | PASS | PASS |

Small measurements include raised details and are checked against component-specific tolerances. They are not a claim that every contact looks good in camera.

Rig limits: no rotation-limit constraints or IK/FK switch are present. GLB actions are baked tracks; live Blender IK controls are not preserved as a runtime rig interface. Arbitrary unsaved extreme poses are not certified. Finger motion is authored and has no physical grasp solver.

## Animation, expression and contact

The pack has 14 performance/interaction actions plus eight expression states and blink per role. Each of the 22 actions is sampled at every saved integer frame: 400 frames per role and 1,600 total. Checks cover non-finite/discontinuous transforms, evaluated joint pivots, deformation integrity, four IK target residuals, floor/walk contact and hand/pelvis distance to prop proxies. No temporal, IK, floor or walk findings were recorded. The largest hand IK residual is 0.061 mm; the largest foot IK residual is 6.315 mm against a 10 mm limit. Walk stance reports 0 mm/frame horizontal slide.

The distinct expression labels are Neutral, Happy, Confused, Surprised, Annoyed, Embarrassed, Proud, Suspicious and Blink. Their authored controls are distinct, but the owner must judge readability, gaze, blink, brow/mouth timing and body language. The current review renders show some motions and expressions reading stiff; that remains a visual/acting defect to review, not a technical PASS.

Contact proxy checks cover Hold Phone, Carry Box, Open Parcel, Open Door, Kitchen Activity, Handoff Transaction, Sit On Sofa and Lie Down. They check proximity/penetration against simple phone, parcel, door, counter/card and sofa fixtures. They do not simulate friction or prove finger wrapping, stable weight support, object following, appealing anticipation/follow-through or natural transitions. Review every interval sheet and video for these points.

## GLB and renderer compatibility

V17 has one Blender master and four role GLBs. A fresh Blender process reimported all four. It compared 63,600 mesh/action-frame samples and 2,035,200 distributed surface points over all 22 actions for every role. Maximum world-bounds delta is 0.002593 mm and maximum sampled-surface delta is 0.002958 mm, both below the 2 mm tolerances. Each GLB retains one armature, 43 bones, its full mesh/material set and all 22 actions. No missing geometry, action, material or parity finding was recorded. The active renderer still consumes `.blend` instead of direct GLB.

The production renderer reads Blender `.blend` objects/actions and does not import GLB directly. An isolated fixture preflighted 17 role/action mappings and rendered four representative frames without changing the renderer, production scene or EP001. This proves the fixture mappings render, not full production playback or every shot.

## Owner review evidence

Large render evidence is kept in ignored local storage. Latest V17 review files:

- [Four-role roster](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/roster-contact-sheet.png)
- [Suami checkpoint](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/expression-contact-sheet.png) · [19 joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/joint-closeup-contact-sheet.png) · [action video](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/all-actions-preview.mp4) · [start/middle/end action samples](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/motion/action-interval-start-middle-end.png) · [V16→V17 joint comparison](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/before-after-v16.png)
- [Istri checkpoint](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/expression-contact-sheet.png) · [19 joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/joint-closeup-contact-sheet.png) · [action video](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/motion/action-interval-start-middle-end.png)
- [Kurir checkpoint](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/expression-contact-sheet.png) · [19 joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/joint-closeup-contact-sheet.png) · [action video](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/motion/action-interval-start-middle-end.png)
- [Penjaga Warung checkpoint](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/expression-contact-sheet.png) · [19 joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png) · [action video](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/motion/action-interval-start-middle-end.png)
- [Ten-pose environment fit](../../../../local-assets/created/EP002/stickman-master-v17/environment-fit/environment-fit-contact-sheet.png) · [living-room integration still](../../../../local-assets/created/EP002/stickman-master-v17/integration/living-room-stickman.png) · [active-renderer fixture sheet](../../../../local-assets/created/EP002/stickman-master-v17/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)

Machine evidence is in `character-pack-audit.json`, `stickman-validation.json`, `stickman-glb-export-report.json`, `character-visual-evidence.json`, `integration/integration-report.json` and `engine-compatibility/engine-playback-validation.json` under the V17 candidate directory.

The V17 candidate occupies about 241 MB locally (master BLEND 9,981,459 bytes; four GLBs 20,404,144 bytes total; the remainder is checkpoints, videos, fixtures and reports). Large review outputs are excluded from Git. Owner visual/acting review remains required before release.
