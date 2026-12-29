# EP002 Stickman Character Pack Acceptance Criteria

## Scope

V17 is the current review candidate at `local-assets/created/EP002/stickman-master-v17/`. It contains four volumetric 3D character variants on one reusable 43-bone rig. Each role has 22 actions, and the four-role character pack has preview videos and detailed joint/expression review sheets. Large BLEND, GLB, image and video files stay in local storage; the tracked registry records their paths and checksums. Earlier human character work remains archived.

## Layered release gates

| Gate | V17 result | Evidence and pass condition |
|---|---|---|
| `TECHNICAL_PASS` | PASS | All required anatomy, closed outward normals, connected torso/shoulder, elbow and knee shells, weights, materials, transforms, parenting, 43-bone hierarchy, pivots and four two-bone IK constraints pass. |
| `ANIMATION_PASS` | PASS | 22 actions per role checked at each integer frame: 400 frames per role and 1,600 total. Continuity, deformation, IK reach, floor/walk contact and interaction proxies pass. |
| `EXPORT_PASS` | PASS | Four V17 GLBs reimport; skeleton, geometry, materials and 22 actions match. All-frame bounds and 2,035,200 distributed surface samples remain within tolerance. See `stickman-validation.json`. |
| `VISUAL_PASS` | REVIEW REQUIRED | Owner reviews silhouettes, joints, expressions, every action interval, contacts, environment fit, shadows and perspective. The current renders include stiff-looking acting that still needs judgment. Automation cannot grant this gate. |
| `PRODUCTION_READY` | NO | Requires owner visual approval and production-equivalent playback. The active renderer consumes Blender `.blend` objects/actions and does not import GLB directly. |

## Review evidence

- [Four-role roster](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/roster-contact-sheet.png)
- Suami: [turnaround, face and pose sheet](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/contact-sheet.png) · [actions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/action-contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/expression-contact-sheet.png) · [19 joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/joint-closeup-contact-sheet.png) · [all-action video](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/all-actions-preview.mp4) · [V16→V17 comparison](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/before-after-v16.png)
- Istri: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/expression-contact-sheet.png) · [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/joint-closeup-contact-sheet.png) · [all actions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/all-actions-preview.mp4)
- Kurir: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/expression-contact-sheet.png) · [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/joint-closeup-contact-sheet.png) · [all actions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/all-actions-preview.mp4)
- Penjaga Warung: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/expression-contact-sheet.png) · [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png) · [all actions](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/all-actions-preview.mp4)
- Start/middle/end samples for each multi-frame action: [Suami](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/suami/motion/action-interval-start-middle-end.png) · [Istri](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/istri/motion/action-interval-start-middle-end.png) · [Kurir](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/kurir/motion/action-interval-start-middle-end.png) · [Penjaga Warung](../../../../local-assets/created/EP002/stickman-master-v17/checkpoints/penjaga_warung/motion/action-interval-start-middle-end.png)
- [Ten-pose environment fit](../../../../local-assets/created/EP002/stickman-master-v17/environment-fit/environment-fit-contact-sheet.png) · [living-room integration](../../../../local-assets/created/EP002/stickman-master-v17/integration/living-room-stickman.png) · [active-renderer fixture](../../../../local-assets/created/EP002/stickman-master-v17/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)
- Machine evidence: `character-pack-audit.json`, `stickman-validation.json`, `stickman-glb-export-report.json`, `character-visual-evidence.json`, `integration/integration-report.json` and `engine-compatibility/engine-playback-validation.json` under V17.

## Rig and contact limits

Each role has the same 43-bone hierarchy and four two-bone IK constraints. Torso/shoulders/sleeves, each upper-arm/elbow/forearm and each thigh/knee/shin are single remeshed shells with blended normalized weights. Remaining meshes are checked for components, normals, pivots, parenting and weight sums. No rotation-limit constraints or IK/FK switch are present; arbitrary poses are not covered. GLB stores baked actions, not Blender's live IK controls.

Per-frame contact checks use simple phone, parcel, door, kitchen, payment-card and sofa proxies plus foot-floor checks. These are distance/penetration checks, not collision or friction simulation. They do not establish lifelike balance, grasp, prop follow-through, acting or visual contact shadow. Every rendered action interval needs owner review.

## Defect and root cause

V10 showed a detached-looking Suami arm. Earlier validation accepted intersecting separate capsules without checking the rendered seam. Their independent bump coordinates restarted at the boundaries and produced scalloped shading. V15 fused the torso/shoulder/sleeve shell; V16 fused the knees after a residual scallop; V17 fused the elbows after close-ups showed another residual. The generator and validator now share the fused-shell, connected-component and blended-weight requirements. The [detailed audit](../../production/SHORTS/EP002/assets/CHARACTER_AUDIT.md) records checks, metrics and limits.

## Remaining release checks

Review the linked V17 visuals, including acting stiffness and contact. The four-frame renderer fixture and isolated living-room image are useful review evidence, not full production-scene playback. EP001 and the source environment remain untouched; no complete EP002 scene or video is part of this checkpoint. Keep `VISUAL_PASS` and `PRODUCTION_READY` open until their stated criteria are met.
