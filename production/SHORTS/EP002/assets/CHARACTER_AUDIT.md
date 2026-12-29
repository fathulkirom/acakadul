# EP002 Character Pack Audit — V14

Date: 2026-12-29
Candidate: `local-assets/created/EP002/stickman-master-v14/` (V09 and earlier candidates are retained as historical checkpoints)
Blender: 5.3.1
Scope: Suami, Istri, Kurir and Penjaga Warung; character asset validation only.

## Decision gates

| Gate | Result | Evidence |
|---|---|---|
| `TECHNICAL_PASS` | PASS | Exact master bone set, mesh integrity, required components, joints, materials, skin weights, object transforms and GLB structure |
| `ANIMATION_PASS` | PASS | 22 actions per role; every saved integer frame checked; all 1,600 role-frames and walk-contact checks pass |
| `EXPORT_PASS` | PASS | Four GLBs reimported; skeleton, meshes, materials and actions present; 80,400 mesh-pose samples compared |
| `VISUAL_PASS` | REVIEW REQUIRED | Turnaround, expression, joint, action-video and room-fit evidence is ready; owner approval is not recorded |
| `PRODUCTION_READY` | NO | Requires owner visual approval and production-scene integration playback; the renderer has no direct GLB importer |

Passing an automated check does not set `VISUAL_PASS` or `PRODUCTION_READY`.

## Root cause and repairs

The earlier Suami V10 sheet showed an arm visually separated from the torso even though the old validator reported PASS. That validator verified that the rig, weights and named actions existed and that the GLB could import. It did not test body-part distance, topology, evaluated deformation or rendered appearance. The first deep check of the original shoulder setup measured 61–72 mm of separation.

The shoulder issue came from the arm origin sitting too far outside the torso volume. The shared generator moved that shoulder origin inward and added an overlapping rounded joint volume. Later the master audit also found disconnected bone pivots under IK, incomplete ear volumes on some variants and walk-foot movement while a foot was expected to be planted. The generator now connects anatomical bones whose authored endpoints coincide, creates both ears on every role and keeps the pelvis/root planted during the walk support phase. The walk foot travels horizontally only during the lifted swing. No body or accessory was discarded to obtain a passing result.

The previous surface-only joint test marked an elbow as open when its joint shell was actually contained inside the forearm volume. The new check classifies closed contained shells separately from an actual separation. It still fails missing pairs, excessive penetration and gaps outside their component-specific tolerance.

The V14 audit exposed a separate action-authoring defect. `PoseBone.location` is expressed in a rolled bone-local channel basis, while the generator supplied character-axis XYZ values directly. The pelvis bone's local Z points sideways, so pelvis offsets moved sideways rather than down. The carry-box low hand target was also outside the arm chain's reachable envelope. The shared generator now converts character-axis translations through each bone's rest basis and relocates the box target into reach. The validator resets sparse actions before sampling and measures all four hand/foot IK target residuals at every saved integer frame. Previously, it checked that IK constraints existed but did not measure whether they reached their targets.

## Geometry and rig results

| Role | Mesh objects | Checked joint pairs | Geometry | Animation | Max raw pair separation |
|---|---:|---:|---|---|---:|
| Suami | 59 | 53 | PASS | PASS | 3.962 mm |
| Istri | 47 | 43 | PASS | PASS | 3.797 mm |
| Kurir | 48 | 44 | PASS | PASS | 4.220 mm |
| Penjaga Warung | 47 | 41 | PASS | PASS | 4.070 mm |

The raw maximum is a measured surface distance on a small raised facial/accessory shell. Main body joints use a 1.5 mm limit; raised hair, helmet, brow and garment details use a 5 mm limit. No pair exceeds its assigned tolerance. There are no missing required parts, topology/normal findings, disconnected mesh components, hidden-overlap samples above the pair-specific envelope or evaluated joint-pivot findings. The largest parent-tail/child-head pivot separation across all tested poses is 0.000305 mm.

For intersecting closed meshes, the validator also samples mesh vertices that fall inside a paired mesh and records the distance to that mesh's nearest surface. This estimates hidden overlap depth; it is not an exact intersection-volume calculation and does not by itself identify a visible bulge. The largest sample is 118.1 mm at the torso/neck or torso/pelvis junction, where one rounded volume is intentionally buried into the adjoining body volume. Pair-specific limits account for that authored internal overlap (135 mm at torso/neck/pelvis, 90 mm at neck/head, 80 mm at limb joints, 60 mm at face/accessory details and 45 mm at palm/fingers). No sampled value exceeds its limit. Rendered appearance at those intersections still belongs to the pending owner visual review.

Each role has the same exact 43-bone set and parent hierarchy, one root, four two-bone IK constraints, connected elbow/wrist/knee/ankle/head pivots, valid material nodes, normalized weights and finite unit-scale objects. Each mesh is attached to one rigid bone weight. This is not smooth cross-joint skinning. There are no rotation-limit constraints or IK/FK switch. The report records these absences; no arbitrary pose outside the authored action tracks is being declared safe.

The checks cover the whole authored pose/action range, including stand, walk, sit, lie down, phone, box, parcel, door, kitchen and handoff actions. The automated tests verify rig/mesh continuity, per-frame IK residuals, temporal transforms and floor/walk contact. Hand-to-prop friction, human-like balance, sofa support and visual intersections remain owner-review items.

## Animation and contact results

The audit evaluated all 22 saved actions at every integer frame, 400 frames per role and 1,600 frames total. It checked non-finite transforms, per-frame translation and rotation jumps, every tested body connection, dynamic joint pivots and IK target residuals. Eight expression control poses have distinct signatures. Standing foot clearances were within the `-3 mm` to `+15 mm` range. Walk contact is detected at up to 10 mm sole clearance; the maximum measured horizontal sole-center slide is 0 mm/frame for every role after the gait repair. The largest hand IK residual is 0.061 mm; the largest foot IK residual is 6.315 mm against the 10 mm tolerance. No IK target findings were recorded.

This grounding metric does not establish hand-to-prop friction or physically simulated contacts. Those still need owner review in the action previews and integration image. In particular, confirm the phone grip, parcel hold, door handle, kitchen reach, sofa support and visual contact shadows.

## GLB export results

All four GLBs were imported into a fresh Blender process. Each retained one armature with all 43 native bones, every source character mesh, the expected materials and all 22 named actions. Every integer frame of each action was sampled after export. Per-role mesh-pose comparisons were: Suami 23,600; Istri 18,800; Kurir 19,200; Penjaga Warung 18,800. The total is 80,400. For each mesh/frame pair, the validator compares world bounds and 32 distributed source-surface samples against the reimported GLB surface with a BVH nearest-surface query: 2,572,800 surface samples total. The largest world-bounds delta is 0.002593 mm and the largest sampled surface delta is 0.002958 mm, both against a 2 mm tolerance. Missing meshes, incomplete sample comparisons or values above tolerance fail export validation.

The maximum world-space mesh bounds delta was 0.000002593 m (0.002593 mm), against a 0.002 m (2 mm) tolerance. This demonstrates Blender import/export parity for the tested bounds and baked animation. It does not establish full compatibility with the active production scene. GLB contains baked action tracks; native Blender IK controls do not survive as live controls.

## Existing renderer integration probe

Read-only inspection of `tools/render_ep002_video.py` found that the renderer consumes Blender `.blend` objects and actions. It does not import GLB. It resolves each rig from the armature `cast_name` property and action names using `<cast_name> | <timeline action label>`. The V14 master has native role/action names, so the isolated fixture adds test-only cast metadata and aliases for the current renderer contract.

`tools/prepare_ep002_stickman_engine_compat_test.py` builds a separate local fixture from a copy of the EP002 living-room blockout. It adds test-only role keys and action aliases, keeps the V14 armature and mesh data, and writes a four-frame test timeline. The current, unmodified renderer produced four valid 540 × 960 frames covering a phone insert, door/walk sample, three-role handoff and kitchen action. The preflight found all 17 role/action mappings used by the current production timeline. Rendered frames, hashes and the contact sheet are in V14 `engine-compatibility/engine-playback-validation.json` and `engine-compatibility/render-preview/`.

The first fixture attempt exposed a test-tool defect: Blender removed zero-user action aliases when the test `.blend` was saved, and the renderer silently fell back to a neutral pose. The adapter now marks aliases as fake users and reopens the saved fixture to assert every alias survives before rendering. A dedicated portrait-safe test camera was also added after the original 52 mm fixture framing cropped actors. These fixes are confined to the test adapter.

This is a fixture playback pass, not production integration approval. It does not prove the complete scene, all timeline shots, contact quality or visual staging. The renderer has no direct GLB import path; production must use a `.blend` adapter/integration. Owner review and playback of the production-equivalent scene remain open, so `PRODUCTION_READY` stays false.

## Visual evidence

- [Four-role roster](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/roster-contact-sheet.png)
- [Suami: turnarounds, face, gaze and phone grip](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/contact-sheet.png)
- [Suami: V10 before / V14 after](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/before-after-v10.png)
- [Suami: joint close-ups](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/joint-closeup-contact-sheet.png)
- [Suami: expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/expression-contact-sheet.png)
- [Suami: 14 action poses](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/action-contact-sheet.png)
- [Suami: complete action preview](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/all-actions-preview.mp4)
- [Istri: turnarounds, face, gaze and phone grip](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/contact-sheet.png) · [joints](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/joint-closeup-contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/expression-contact-sheet.png) · [actions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/all-actions-preview.mp4)
- [Kurir: turnarounds, face, gaze and phone grip](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/contact-sheet.png) · [joints](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/joint-closeup-contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/expression-contact-sheet.png) · [actions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/all-actions-preview.mp4)
- [Penjaga Warung: turnarounds, face, gaze and phone grip](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/contact-sheet.png) · [joints](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/expression-contact-sheet.png) · [actions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/all-actions-preview.mp4)
- [Living-room integration still](../../../../local-assets/created/EP002/stickman-master-v14/integration/living-room-stickman.png)
- [Ten-pose environment asset-fit contact sheet](../../../../local-assets/created/EP002/stickman-master-v14/environment-fit/environment-fit-contact-sheet.png) · [machine-readable fit report](../../../../local-assets/created/EP002/stickman-master-v14/environment-fit/environment-fit-report.json)
- [Active renderer fixture contact sheet](../../../../local-assets/created/EP002/stickman-master-v14/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)

The generated videos cover 1,600 action frames across all four characters. The close-up contact sheets include head/face, neck/shoulders, ears, shoulders, elbows, wrists/hands, fingers, pelvis/hips, knees, ankles and both foot soles. Visual approval remains pending; previews are evidence for that review, not an automated visual pass.

The asset-fit contact sheet adds one static pose per interaction with the actual EP002 sofa, phone, package, door, warung counter and kitchen sink assets. It checks scale and visible contact at representative action frames. Continuous motion is shown in the separate all-action videos; the static fit sheet cannot prove friction, collision-free motion between frames or final owner approval.

## Tracked reports and limits

Detailed machine-readable results remain beside the ignored candidate files: `character-pack-audit.json`, `stickman-validation.json`, `character-visual-evidence.json`, `stickman-rig-report.json`, `stickman-glb-export-report.json`, `integration/integration-report.json` and `engine-compatibility/engine-playback-validation.json`. The tracked `ASSET_REGISTRY.json` records provenance, checksums, status and paths.

The integration still uses a copy of the EP002 living-room blockout; the source `.blend` is not modified. It is one character asset-fit checkpoint, not a production scene or video. Owner visual review and production-scene playback remain open. No EP001 file or production rule was changed.
