# EP002 acceptance criteria

Scope and order: prepare and review the assets first. Develop one stickman role at a time, then finish each asset group, then integrate the set. Scene/animatic/video work starts only after the asset gates pass. Final publishing readiness is a later gate and does not authorize changes to EP001 or its active engine.

## 1. Current character checkpoint: Suami

| Gate | Pass condition | Evidence | Current status |
|---|---|---|---|
| Volumetric form | Head, torso, joints, limbs, hands and feet are volumetric meshes; no SVG, sprite, billboard or flat character plane | Native `.blend`, GLB reimport, front/side/back renders | PASS technical |
| Shared rig contract | 43 named bones include root, body, 2 hand IK, 2 foot IK, poles, head, gaze, pupils, brows, mouth and articulated digits | `stickman-rig-report.json` | PASS for Suami; other roles pending migration |
| Mesh attachment | Every character mesh is parented/skinned to the armature with nonempty vertex weights | `stickman-validation.json` | PASS |
| IK | Two hand and two foot IK chains use elbow/knee poles and remain solvable through tested poses | Native Blender inspection and action preview renders | PASS technical; visual acting review pending |
| Face and gaze | Pupils move independently inside the eyes; blink, gaze, brow and mouth controls remain attached in close-up and lying poses | Face, gaze and phone checkpoints | PASS technical; owner review pending |
| Role interaction | Walk, sit, lie down, breathe, hold/tap phone, lift a parcel, open a box, reach for a door, work at a counter and hand off an item have timed actions | 14-action sheet and 10 motion sequence sheets | PASS technical; owner review pending |
| Contact | Feet remain planted in the walk/stand tests; hands meet phone, parcel and door handle in the preview | Rendered action sequence sheets | PASS on current preview; verify again in final Indonesian room |
| Surface and silhouette | Smooth connected volume, readable joints, no obvious holes or detached parts in orthographic views | Per-role contact sheet | Initial visual pass; owner approval pending |

Suami V10 lives in ignored local storage under `local-assets/created/EP002/stickman-suami-v10/`. The native master is 421,901 bytes (SHA-256 `c88ac58dfb75c76fa7d937a7b04060845d437d8c9ec7d44cd91677d95ec36a51`). `suami.glb` is 1,430,284 bytes (SHA-256 `b4e05c62a8befeba05ab518f17b8d3e35d12ed71c824eb1e0ca63f7965dc1aef`). Blender reopens the master and reimports the GLB with one armature, 43 bones, 57 mesh objects and 14 actions.

## 2. Remaining character sequence

- Finish the Suami checkpoint and owner visual review.
- Rebuild Istri, then Kurir, then Penjaga Warung on the same 43-bone rig contract. Each role needs natural proportion differences, distinct color/accessory/silhouette, its own front/side/back/face/expression/gaze/phone previews and pose/motion checks.
- Retarget and inspect each applicable action on the role. Do not count a candidate as part of the shared master until native and GLB validation pass on the matching contract.

## 3. Asset collection and validation

- Review every deduplicated registry requirement across environment, furniture, story props, materials, animation and audio.
- Prefer suitable free assets and inspect their original files before creating replacements. Record exact source URL, creator, license, commercial/modification/redistribution rights, file size, checksum and Blender compatibility.
- Keep original downloads separate from normalized variants. Validate geometry, texture links, rig/action data, material setup, scale and pivot where relevant.
- Make a contact sheet for every asset group. For an unavailable or poor candidate, use `CREATE_REQUIRED`; use `BLOCKED` when access, rights or provenance prevents a supported choice.
- Do not include local audio in redistributable packages until each file’s license is evidenced. Current 32-file decode success is not license proof.

## 4. Environment and integration checkpoint

After the role and asset groups pass their collection gates, append one stickman and required props to a copy of the Indonesian living-room environment. Preserve the source blockout. Render a review still with cinematic key/fill/rim lighting, contact shadows, ambient occlusion, depth of field and clear hand/prop contact. Keep the still as asset-fit evidence; it is not a completed scene or video.

## 5. Technical validation and engine reuse

- Reopen native Blender masters and reimport GLBs in Blender 5.3.1. Record armature, bone, mesh, action, weights and action-name checks.
- Native Blender IK must work in `.blend`; exported glTF contains a skeleton and baked animations but not Blender IK constraints.
- Reuse the existing procedural asset library, CC0 downloads, Blender scenes, camera/light setup and render utilities where they fit. Add only reusable modules required by EP002. Do not import unrelated features from the master-plan catalog wholesale.
- Keep source, normalized, preview and final outputs separate. Store large binaries locally; commit only small manifests/scripts/docs with clear rights.

## 6. Final video readiness gate

Only after asset approval and integration: build shots from the owner-provided narration, use the audited engine modules and final role assets, render the vertical video, check visual continuity and prop contact shot by shot, listen to the complete audio, verify sync and mix, inspect encode metadata and perform a final playback QC pass. Publishing is ready only after the final MP4 and report pass those checks.

## 7. Isolation and provenance

- All EP002 work stays on `assets/shorts-ep002`; never merge to `main` without owner authorization.
- EP001, its production rules, active engine and running OpenCode work remain untouched.
- Keep the original owner narration byte-for-byte unchanged.
- The superseded human-character work remains in `local-assets/archive/EP002/legacy-characters-20261229/`; `LEGACY_CHARACTER_ARCHIVE.json` lists archived files and checksums.
