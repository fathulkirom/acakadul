# EP002 Stickman Character Pack Audit — V23

Date: 2026-12-29
Candidate: `local-assets/created/EP002/stickman-master-v23/`
Blender: 5.3.1
Scope: Suami, Istri, Kurir and Penjaga Warung; native geometry, shared rig, all saved animation frames, expressions, GLB export/reimport, visual evidence and an isolated active-renderer fixture. No episode scene or production video was made.

## Release gates

| Gate | V23 result | Evidence and limit |
|---|---|---|
| `TECHNICAL_PASS` | PASS | Required components, topology, normals, materials, transforms, weights, parenting, rig hierarchy, pivots, IK reach and joint-proximity thresholds pass in all four native Blender variants. |
| `ANIMATION_PASS` | PASS | All 22 actions per role were sampled at every saved integer frame: 457 frames per role, 1,828 role-frames. Automated continuity, deformation, IK, floor/walk and interaction-proxy checks report no findings. |
| `EXPORT_PASS` | PASS | All four GLBs were imported in a fresh Blender process. Skeleton, meshes, materials and actions match; sampled geometry matches the master at every saved action frame within 2 mm. |
| `VISUAL_PASS` | REVIEW REQUIRED | V23 removes the knee ring seen in V21. Owner review is still needed for broad expressive hand shapes, sofa support/contact, acting, close-up readability and the provided interaction shots. |
| `PRODUCTION_READY` | NO | Requires owner visual approval and playback/contact review in the actual production scene. Neither is claimed by the isolated fixture. |

The active renderer fixture preflighted 17 role/action mappings and rendered four representative frames from an isolated copy using the unmodified renderer. `ENGINE_FIXTURE_STATUS=TEST_FIXTURE_RENDERED`; `ENGINE_PLAYBACK_STATUS=NOT_VERIFIED`. The current renderer consumes Blender `.blend` objects/actions and does not import these GLBs directly.

## Defects, causes and repairs

### V10 detached-looking arm

The Suami V10 contact sheet showed an arm visually detached from its torso. The old validator checked object presence and nearby surfaces; it did not require a connected shoulder/torso shell or test whether the rendered seam read as continuous. That is why its PASS was insufficient evidence. The shared generator was revised in V15–V17 to remesh the torso/shoulders/sleeves, upper-arm/elbow/forearm and thigh/knee/shin into connected shells with blended normalized weights. The validator now evaluates those groups, joint gaps and topology through every saved frame, alongside rendered evidence. This closes the specific false-PASS hole; automated checks still cannot decide whether every camera view looks natural.

### V19 action continuity defects

The stricter all-frame audit found an elbow IK branch change in `Open Door` and an excessively fast hand reach in `Handoff Transaction`. The shared generator moved and animated the door elbow pole away from the target plane, lengthened and staged the reach, and spread the handoff over more frames. The V23 rerun has no continuity findings. Across roles, the maximum measured bone-head step is 114.87 mm/frame against a 120 mm limit; the maximum quaternion step is 17.62°/frame against a 45° limit.

### V21 joint profile defects

V21 passed topology and connection checks, but close-up images still showed a ring at the knee and rounded cap-like profiles at shoulder and elbow; palms also read wide. The cause was profile mismatch and oversized filler geometry even after the volumes had been fused, so connected topology alone did not guarantee a natural silhouette. The shared generator now reduces the shoulder bridge sphere radius from 78 mm to 60 mm, sizes elbow caps to 47 mm for Suami and 52 mm for the other roles, and tapers the palm from 55×45×45 mm to 50×42×38 mm. It also matches thigh radius to the 60 mm shin and reduces the knee filler cap radius from 76 mm to 40 mm. V23 retains the established rig, role design and animation; the [V21 → V23 comparison](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/before-after-v21-v23.png) shows the joint profile refinements. The owner should still judge each close-up at shot scale.

## Geometry, visual design and rig

The four volumetric stickman variants use rig family `ACAKADUL_EP002_STICKMAN_MASTER_01`. Their 159 native mesh objects cover head/face and hair/accessories; neck, shoulder, torso and pelvis; upper/lower arms, wrists, palms and fingers; thighs, knees, shins, ankles, feet and footwear. Role colors, hair/accessories and silhouette distinguish the cast while retaining the same visual construction.

| Role | Meshes | Actions | Frames audited | Maximum joint surface gap | Maximum IK residual |
|---|---:|---:|---:|---:|---:|
| Suami | 47 | 22 | 457 | 3.962 mm | 6.169 mm |
| Istri | 37 | 22 | 457 | 3.796 mm | 5.742 mm |
| Kurir | 38 | 22 | 457 | 4.220 mm | 6.314 mm |
| Penjaga Warung | 37 | 22 | 457 | 4.067 mm | 6.032 mm |

Every role has the same complete 43-bone hierarchy, four two-bone IK constraints for hands and feet, elbow/knee pole targets, head control, gaze controls and expression controls. Validation checks bone names/count, parent relationships, attachment and pivots, weight sums, finite transforms, component shells, face degeneracy, boundary/wire/non-manifold edges and outward normals on closed shells. The audited fused torso/shoulder/arm/knee groups report no topology or normal findings. Materials and meshes export with the expected role-specific inventory.

The contact sheets provide front, side, back, face close-up and pose views. Separate sheets show 19 anatomical/face joint close-ups per role. The automated gap threshold is not a guarantee that a seam is invisible in every lens, light or pose. The owner should judge silhouette, material response, medium-shot readability and face close-ups from the images.

The rig has no explicit rotation-limit constraint and no IK/FK switch. The authored action set is validated; arbitrary animator-created extreme poses are not certified. GLB contains baked animation and does not preserve Blender's live IK controls.

## Animation and expression audit

Each role has 22 named action tracks: 14 performance/interaction labels (idle stand, walk, sit, lie down, phone grip, carry box, open parcel, open door, handoff transaction, kitchen activity, plus the role's performance poses) and eight expressions: neutral, happy, confused, surprised, annoyed, embarrassed, proud and suspicious. Blink and left/right gaze actions are also present in the 22-label set.

Every saved integer frame in every action was evaluated. Checks include finite pose transforms, frame-to-frame translation and rotation thresholds, animated joint pivot separation, IK reach, stand/walk floor clearance and sliding, and per-frame hand/pelvis distances to simplified phone, parcel, door, counter, payment and sofa proxies. Walk stance sliding is 0 mm/frame under the current test. The eight expression controls have eight distinct rig-control states.

These are engineering checks, not a full physical or acting simulation. Contact tests use boxes/proxies and allow tolerances; they do not prove finger wrapping, stable grip, object-follow constraints, friction, realistic weight support or natural transitions. V23 keeps visual review open for broad hand poses and the sofa pose. Review the interval sheets and action videos across the whole movement rather than only the pose thumbnails.

## GLB export and reimport

The four V23 GLBs total **19,748,976 bytes**. Fresh Blender import retains one armature and 43 named bones per role, all 22 animations, all native meshes and materials, with no missing mesh/action/material, empty mesh, unrigged mesh or non-finite bounds finding.

Across all action frames the validator compared 72,663 mesh-pose samples and 2,325,216 distributed surface samples. The largest world-bounds delta is 0.002593 mm; the largest surface-sample delta is 0.002958 mm. Both are far below the 2 mm tolerance. This proves export/reimport parity in Blender 5.3.1; it is not proof of playback in the production renderer, which has no direct GLB import path.

## Environment and renderer integration

The [living-room still](../../../../local-assets/created/EP002/stickman-master-v23/integration/living-room-stickman.png) places the stickman in a simple 3D environment for scale, perspective and shadow review. The isolated fixture then copies the environment, adds test-only role/action aliases and runs four representative frames through the existing renderer. The source environment, renderer and timeline were not saved or modified by the fixture. Full production-scene playback, all-shot contact, and final lighting/camera approval remain unverified.

## Owner review evidence

All large Blender, GLB, image and video files remain in ignored local storage; the committed registry records paths, hashes and validation summaries. The V23 candidate directory is approximately 112 MB; its four GLBs total 19,748,976 bytes.

- [Four-character roster](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/roster-contact-sheet.png)
- [Before/after, V21 → V23](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/before-after-v21-v23.png)
- [Living-room integration](../../../../local-assets/created/EP002/stickman-master-v23/integration/living-room-stickman.png)
- [Active-renderer fixture contact sheet](../../../../local-assets/created/EP002/stickman-master-v23/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)
- Machine reports: `character-pack-audit.json`, `stickman-validation.json`, `stickman-glb-export-report.json`, `character-visual-evidence.json`, `integration/integration-report.json` and `engine-compatibility/engine-playback-validation.json`.

For each role the evidence includes front/side/back, face close-up, action poses, nine expression/blink previews, 19 joint close-ups, a video of all 22 actions and start/middle/end samples for 11 multi-frame clips:

- **Suami:** [checkpoint](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/joint-closeup-contact-sheet.png) · [all-action video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/all-actions-preview.mp4) · [motion intervals](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/motion/action-interval-start-middle-end.png)
- **Istri:** [checkpoint](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/joint-closeup-contact-sheet.png) · [all-action video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/all-actions-preview.mp4) · [motion intervals](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/motion/action-interval-start-middle-end.png)
- **Kurir:** [checkpoint](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/joint-closeup-contact-sheet.png) · [all-action video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/all-actions-preview.mp4) · [motion intervals](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/motion/action-interval-start-middle-end.png)
- **Penjaga Warung:** [checkpoint](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/expression-contact-sheet.png) · [19 joints](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png) · [all-action video](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/all-actions-preview.mp4) · [motion intervals](../../../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/motion/action-interval-start-middle-end.png)

Owner approval is required before `VISUAL_PASS` or `PRODUCTION_READY` can change.
