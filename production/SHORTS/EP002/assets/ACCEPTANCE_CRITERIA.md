# EP002 Stickman Character Pack Acceptance Criteria

## Scope

The pack contains Suami, Istri, Kurir and Penjaga Warung as volumetric 3D stickmen, all built from one reusable 43-bone master rig. The current candidate is `local-assets/created/EP002/stickman-master-v09/`. Superseded human-character work remains archived. Large deliverables and previews stay in ignored local storage.

## Layered release gates

| Gate | Evidence | Pass condition |
|---|---|---|
| `TECHNICAL_PASS` | `character-pack-audit.json`, `stickman-validation.json` | Exact 43-bone hierarchy per role; mesh topology and normals valid; required anatomy/accessories present; no open joint gap or sampled hidden overlap beyond the pair-specific envelope; joint pivots stay aligned; parents, materials, weights and transforms valid |
| `ANIMATION_PASS` | `character-pack-audit.json`, all-action previews | All 22 actions are evaluated at every saved integer frame (400 frames per role); no missing actions, joint defects, non-finite transforms or abrupt transform jumps; stand clearance is in range and walk contact has no measured sliding |
| `EXPORT_PASS` | `stickman-validation.json`, four role GLBs | Each GLB reimports with the expected 43-bone skeleton, role meshes, materials and all 22 actions; every character mesh is compared at every saved action frame against the Blender master, with bounds delta no greater than 2 mm |
| `VISUAL_PASS` | Turnarounds, close-ups, expressions, action videos and room-fit still | Owner reviews and approves character silhouette, visual consistency, joints, facial readability, acting, prop contacts, staging, shadows and perspective. Automation cannot grant this status |
| `PRODUCTION_READY` | All prior gates plus production-equivalent integration | Owner approves the visual evidence, and the production scene plays the four roles/actions through the documented `.blend` integration path. Direct GLB import is not supported by the current renderer |

## Review evidence

- [Roster contact sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/roster-contact-sheet.png)
- Suami: [turnaround and face contact sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/suami/contact-sheet.png), [action sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/suami/action-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/suami/expression-contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/suami/joint-closeup-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/suami/all-actions-preview.mp4), [V10 before/after](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/suami/before-after-v10.png)
- Istri: [turnaround and face contact sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/istri/contact-sheet.png), [action sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/istri/action-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/istri/expression-contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/istri/joint-closeup-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/istri/all-actions-preview.mp4)
- Kurir: [turnaround and face contact sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/kurir/contact-sheet.png), [action sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/kurir/action-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/kurir/expression-contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/kurir/joint-closeup-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/kurir/all-actions-preview.mp4)
- Penjaga Warung: [turnaround and face contact sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/penjaga_warung/contact-sheet.png), [action sheet](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/penjaga_warung/action-contact-sheet.png), [expressions](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/penjaga_warung/expression-contact-sheet.png), [joint close-ups](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/penjaga_warung/joint-closeup-contact-sheet.png), [all-action video](../../../../local-assets/created/EP002/stickman-master-v09/checkpoints/penjaga_warung/all-actions-preview.mp4)
- [Living-room integration still](../../../../local-assets/created/EP002/stickman-master-v09/integration/living-room-stickman.png)
- The audit method and defects are in [CHARACTER_AUDIT.md](CHARACTER_AUDIT.md). Machine-readable frame, export and preview evidence is in `character-pack-audit.json`, `stickman-validation.json` and `character-visual-evidence.json` in the candidate directory.

## Known limits and owner review

The Blender master uses four two-bone IK constraints per rig. It has no explicit rotation-limit constraints or IK/FK switch. Authored actions were checked, but arbitrary future poses are not clamped. Mesh parts use normalized rigid single-bone weights and overlapping volumes, rather than smooth skinning across joints. GLB contains baked animation and does not retain Blender's live IK controls. Walk-foot grounding has automated contact metrics; hand grip, sofa contact, parcel/door/kitchen prop contact, shadow quality, framing and perspective still need visual review.

The current renderer consumes Blender `.blend` objects and actions, not GLB. An isolated test fixture preflighted the 17 role/action mappings from the current timeline and rendered four representative frames through the unmodified renderer. This verifies that the test adapter can connect the rig to that renderer contract. It does not verify full production-scene playback, all-shot interactions or owner visual approval. See `CHARACTER_AUDIT.md` for the fixture report and limits.

## Earlier defect history

The Suami V10 contact sheet showed an arm separated from the torso. The old validator had reported PASS because it checked file/rig presence, action names and GLB import, but not anatomical continuity, mesh integrity or all-frame deformation. The first deep audit measured 61–72 mm at the original shoulder gap. The shared generator and rig were repaired, and the validator was expanded to check actual mesh relationships and every saved action frame. Later checks exposed the walk-foot slide; removing pelvis yaw and root bounce during support eliminated measured sliding. The complete root-cause and repair record is in `CHARACTER_AUDIT.md`.
