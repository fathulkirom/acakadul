# EP002 Stickman Character Pack Acceptance Criteria

## Candidate

V23 is the current owner-review candidate at `local-assets/created/EP002/stickman-master-v23/`. It contains four volumetric 3D stickman roles on the same 43-bone rig, 22 named animation tracks per role and four GLBs. Superseded character candidates remain archived. Large Blender, GLB, image and video files are in ignored local storage; the tracked registry records checksums, validation and evidence paths.

## Layered release gates

| Gate | V23 result | Acceptance evidence |
|---|---|---|
| `TECHNICAL_PASS` | PASS | Required anatomy, fused shoulder/elbow/knee shells, mesh topology, outward normals, materials, normalized weights, transforms, parenting, pivots, 43-bone hierarchy and four IK chains pass for all roles. |
| `ANIMATION_PASS` | PASS | All 22 saved animation tracks per role are checked at every integer frame: 457 frames per role and 1,828 role-frames. Continuity, evaluated mesh deformation, pivots, IK reach, floor/walk and proxy-contact checks pass. |
| `EXPORT_PASS` | PASS | All four GLBs were reimported; skeleton, meshes, materials and actions match the master. All-action-frame bounds and distributed surface samples stay within 2 mm. |
| `VISUAL_PASS` | REVIEW REQUIRED | V23 removes the V21 knee ring. Owner must review each turnaround, face, joint close-up, expression, full action interval, prop contact, sofa support, lighting and camera readability. Hand poses and sofa contact remain open. |
| `PRODUCTION_READY` | NO | Requires owner visual approval and production-scene playback/contact review. The isolated fixture is limited to four representative frames. |

The 22 native tracks include 10 locomotion/performance/interaction tracks, two gaze directions, blink, nine expression poses (the eight requested states plus an additional concerned pose). All 22 are evaluated on all saved frames. The machine report and registry are authoritative for the exact names.

The isolated active-renderer fixture preflighted 17 role/action mappings and rendered four test frames through the unmodified Blender renderer. It proves only fixture playback. The current renderer reads Blender `.blend` objects/actions and has no direct GLB importer.

## Review evidence

- [Detailed V23 technical and visual audit](CHARACTER_AUDIT.md)
- [Four-role roster](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/roster-contact-sheet.png)
- [V21 → V23 knee comparison](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/before-after-v21-v23.png)
- [Living-room integration still](../../../../local-assets/created/EP002/stickman-master-v23/integration/living-room-stickman.png)
- [Active renderer fixture sheet](../../../../local-assets/created/EP002/stickman-master-v23/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)

For each role:

- Suami: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/joint-closeup-contact-sheet.png) · [22-track video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/motion/action-interval-start-middle-end.png)
- Istri: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/joint-closeup-contact-sheet.png) · [22-track video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/motion/action-interval-start-middle-end.png)
- Kurir: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/joint-closeup-contact-sheet.png) · [22-track video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/motion/action-interval-start-middle-end.png)
- Penjaga Warung: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png) · [22-track video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/all-actions-preview.mp4) · [action interval samples](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/motion/action-interval-start-middle-end.png)

Machine reports live alongside V23: `character-pack-audit.json`, `stickman-validation.json`, `stickman-glb-export-report.json`, `character-visual-evidence.json`, `integration/integration-report.json` and `engine-compatibility/engine-playback-validation.json`.

## Rig and contact limits

Each role shares the same 43-bone hierarchy, four two-bone IK constraints, hand/foot/head/gaze controls and expression controls. Torso/shoulder/sleeve, upper-arm/elbow/forearm and thigh/knee/shin groups are fused shells with blended normalized weights. No rotation-limit constraint or IK/FK switch is present; arbitrary future poses are not certified. GLB animation is baked and does not preserve Blender live IK controls.

Interaction tests use simplified contact proxies. They do not establish physical grasp, friction, stable object following or visual appeal. Owner review must cover hand/finger placement, foot grounding, sofa support, package/phone/door/kitchen interaction, clipping, shadows, acting and camera perspective before visual or production-ready status can change.
