# EP002 Stickman Character Pack Acceptance Criteria

## Scope

This pack provides four volumetric 3D stickman roles for EP002: Suami, Istri, Kurir and Penjaga Warung. The shared rig and generator are separate from EP001. Superseded human-character work remains archived. The current candidate is `local-assets/created/EP002/stickman-master-v08/`; large assets and review renders remain in ignored local storage.

## Layered release gates

| Gate | Evidence | Pass condition |
|---|---|---|
| `TECHNICAL_PASS` | `character-pack-audit.json`, `stickman-validation.json` | Exact 43-bone hierarchy; valid mesh topology and normals; tested head, torso, limb, hand, foot and accessory connections; material, parent, weight and transform checks pass |
| `ANIMATION_PASS` | `character-pack-audit.json`, all-action previews | All 22 native actions are evaluated on every saved integer frame; no joint gap above tolerance, non-finite transform or large pose jump; foot contact metrics are within stated limits |
| `EXPORT_PASS` | `stickman-validation.json`, four role GLBs | Each GLB reimports with its skeleton, meshes, materials and actions. Per-mesh world-space bounds are compared with the Blender master at start, middle and end samples of all 22 actions |
| `VISUAL_PASS` | Turnarounds, close-ups, expression and action evidence, room-fit image | Owner reviews and approves silhouette, joins, face, role distinction, poses, interactions and shading. Automation cannot grant this status |
| `PRODUCTION_READY` | All prior gates plus production-engine playback check | Owner visual approval and engine-side consumption/playback are recorded |

## Evidence paths

- [Roster contact sheet](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/roster-contact-sheet.png)
- Suami: [contact sheet](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/suami/contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/suami/joint-closeup-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/suami/expression-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/suami/all-actions-preview.mp4)
- Istri: [contact sheet](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/istri/contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/istri/joint-closeup-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/istri/expression-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/istri/all-actions-preview.mp4)
- Kurir: [contact sheet](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/kurir/contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/kurir/joint-closeup-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/kurir/expression-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/kurir/all-actions-preview.mp4)
- Penjaga Warung: [contact sheet](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/penjaga_warung/contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/penjaga_warung/expression-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v08/checkpoints/penjaga_warung/all-actions-preview.mp4)
- [Living-room integration still](../../../../local-assets/created/EP002/stickman-master-v08/integration/living-room-stickman.png)
- Per-frame, export and evidence summaries: `character-pack-audit.json`, `stickman-validation.json` and `character-visual-evidence.json` in the candidate directory.

## Known limits for owner review

The Blender master has four two-bone IK constraints per rig and no explicit rotation-limit constraints. Authored animation tracks are checked; arbitrary future poses are not clamped. Mesh parts use normalized rigid single-bone weights and overlapping volumes rather than smooth cross-joint skinning. The GLB stores baked motion, not Blender's live IK constraints. Automated object-contact metrics cover stance and walk feet; hand/object grip, sit/sofa contact, shadow quality, perspective and staging still need visual review. Production-engine playback has not been verified.

## Earlier defects retained as history

The original Suami V10 sheet showed a separated-looking arm. The first deep audit found 61–72 mm shoulder gaps; the prior validator did not measure geometry or animation frames. Later checks found an oversized knee socket, a sliding planted foot, detached crown shells, a flat apron hidden inside the torso and a pocket gap. Shared-generator repairs addressed each cause. V08 then passed all-frame geometry and action checks with no mesh or connection findings.

## Out of scope for this character checkpoint

This audit does not close the environment, prop, material, HDRI, audio or full asset-collection scope. It does not create an EP002 scene or video and does not change the active EP001 engine.
