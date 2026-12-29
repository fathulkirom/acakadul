# EP002 Stickman Character Pack Acceptance Criteria

## Scope

The current review candidate is `local-assets/created/EP002/stickman-master-v14/`. It contains Suami, Istri, Kurir and Penjaga Warung as volumetric 3D stickmen on one reusable 43-bone master skeleton. Superseded human-character work remains archived. Large Blender, GLB, image and video deliverables remain in ignored local storage; the tracked registry records their checksums and local paths.

## Layered release gates

| Gate | V14 result | Evidence and pass condition |
|---|---|---|
| `TECHNICAL_PASS` | PASS | Exact 43-bone hierarchy per role; valid closed component meshes and outward normals; required anatomy present; no tested joint gaps, sampled excessive overlaps, pivot errors, non-finite transforms, invalid weights/materials or bad object scales; four valid IK constraints per role |
| `ANIMATION_PASS` | PASS | 22 saved actions checked at every integer frame (400 frames per role); joint continuity and hand/foot IK target residuals pass; stance and walk contact metrics pass |
| `EXPORT_PASS` | PASS | Four GLBs reimport with 43-bone skeletons, all role meshes/materials and all 22 actions; 80,400 mesh-frame comparisons; max world-bounds delta is below 0.0026 mm against a 2 mm tolerance |
| `VISUAL_PASS` | REVIEW REQUIRED | Owner approval is pending for silhouettes, joints, expressions, action videos, prop contacts, room fit, shadows and perspective. Automation cannot grant this status |
| `PRODUCTION_READY` | NO | Requires owner visual approval and production-equivalent scene playback. The active renderer consumes Blender `.blend` objects/actions and does not import GLB directly |

## Review evidence

- [Four-role roster](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/roster-contact-sheet.png)
- Per role: [turnarounds and face](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/contact-sheet.png), [14 action poses](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/action-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/expression-contact-sheet.png), [19 joint close-ups](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/joint-closeup-contact-sheet.png), and [all-action video](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/all-actions-preview.mp4)
- Istri: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/expression-contact-sheet.png) · [joints](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/joint-closeup-contact-sheet.png) · [all actions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/istri/all-actions-preview.mp4)
- Kurir: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/expression-contact-sheet.png) · [joints](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/joint-closeup-contact-sheet.png) · [all actions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/kurir/all-actions-preview.mp4)
- Penjaga Warung: [turnaround and face](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/contact-sheet.png) · [expressions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/expression-contact-sheet.png) · [joints](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png) · [all actions](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/penjaga_warung/all-actions-preview.mp4)
- [Suami V10 before / V14 after](../../../../local-assets/created/EP002/stickman-master-v14/checkpoints/suami/before-after-v10.png)
- [Ten-pose environment fit](../../../../local-assets/created/EP002/stickman-master-v14/environment-fit/environment-fit-contact-sheet.png)
- [Living-room integration](../../../../local-assets/created/EP002/stickman-master-v14/integration/living-room-stickman.png)
- [Active renderer fixture contact sheet](../../../../local-assets/created/EP002/stickman-master-v14/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)
- Machine evidence: `character-pack-audit.json`, `stickman-validation.json`, `stickman-glb-export-report.json`, `character-visual-evidence.json`, `integration/integration-report.json` and `engine-compatibility/engine-playback-validation.json` in the candidate directory.

## Rig limits and review

Each role has four two-bone IK constraints. The rig has no rotation-limit constraints and no IK/FK mode switch. Mesh pieces have normalized rigid single-bone weights with overlapping volumes rather than smooth cross-joint skinning. These findings are recorded; authored actions pass, but arbitrary poses outside the saved clips are not clamped or claimed safe. GLB preserves baked actions and does not preserve Blender's live IK controls.

The automated contact checks cover the floor, walk stance and hand/foot IK target residuals. Hand-to-phone/box/door/kitchen contact, sofa support, visual clipping, contact shadows and final cinematic staging require owner review. The current renderer was exercised with a V14 test fixture: all 17 role/action mappings in the current timeline preflighted and four representative frames rendered. The test adapter writes a separate local fixture. It does not verify full production-scene playback or every shot.

## Defects and repairs

The Suami V10 preview showed a detached-looking arm. The older validator passed because it checked rig presence and GLB import, but not joint distances, evaluated geometry or temporal deformation. The shared generator and mesh validator were repaired; V14 reports zero joint-gap findings across the authored frame ranges.

The V14 deep audit also found that bone translation channels were authored in armature axes although Blender stores them in the rolled local basis of each bone. The pelvis therefore shifted sideways instead of downward. A box-carry hand target was also outside the arm's reachable envelope. The generator now converts authored translations through each bone's rest basis and keeps the box target within reach. The validator now measures every hand and foot IK target residual at every saved action frame, so a named IK constraint alone cannot produce a false pass.

The complete root-cause and per-role results are in [CHARACTER_AUDIT.md](CHARACTER_AUDIT.md). Superseded V09 and earlier files remain preserved locally as historical checkpoints.
