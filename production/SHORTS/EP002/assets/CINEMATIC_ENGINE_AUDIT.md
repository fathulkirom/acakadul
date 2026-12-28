# EP002 cinematic engine audit

Reference: [ACAKADUL Cinematic Production Engine master plan](https://github.com/fathulkirom/acakadul/blob/architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md). The document is an architecture proposal and capability catalog. This audit separates available local code from work still needed; it does not treat proposed features as implemented.

## Owner direction and isolation

EP002 uses a volumetric 3D stickman cast inside a full 3D Indonesian environment. Keep cinematic lighting, contact shadow, ambient occlusion, depth of field and camera movement. Do not edit EP001's art rules, production engine or active OpenCode work. Keep the original narration unchanged. Stay on `assets/shorts-ep002` and do not merge to `main`.

## Audited capabilities

| Engine area | Available in this worktree | Current use and limits |
|---|---|---|
| Timeline schema | `engine/cinematic/schema.py` | Validates a versioned vertical 24 fps half-open frame timeline and complete shot coverage |
| Shot/render helpers | `engine/cinematic/render.py` | Provides action-frame selection, eased progress and actor offsets for the local Blender renderer |
| Word alignment | `engine/cinematic/alignment.py` | Maps local ASR word times through retained sample ranges in the reversible silence edit map; still needs human transcript/listening review |
| Audio edit helper | `engine/audio/trim_excess_silence.py` | Preserves retained source samples and records edit spans; not a final mix or audio QC system |
| Blender asset library | 77 locally authored modular GLBs plus 60 downloaded Poly Haven CC0 files | Stored locally with manifest, checksum, compatibility and render-preview evidence |
| Character rig | Current Suami V10 candidate in Blender 5.3.1 | 43 bones, 4 IK chains, head/eye/pupil/face controls and 14 actions; other roles remain queued for migration |
| Animation preview | Blender actions and GLB action export | Ten motion sequences rendered for Suami. Preview tests show contact and acting; no final environment animation or retarget system is claimed |
| Camera and lighting | Existing Blender scene setup and local render tools | Used for studio character checkpoints; living-room final integration is a later asset-fit gate |

## Reusable modules used or extended

- `tools/create_ep002_stickman_master.py` creates one role at a time from the shared rig contract.
- `tools/render_ep002_stickman_checkpoints.py` renders front/side/back/face/pose checks, action poses and timed motion frames with simple contact props.
- `tools/build_ep002_stickman_contact_sheets.py` assembles per-role, action and per-motion contact sheets.
- `tools/export_ep002_stickman_glb.py` exports a selected role and its actions.
- `tools/validate_ep002_stickman_assets.py` checks native meshes/weights/IK/actions and GLB reimport.
- `tools/update_ep002_character_registry.py` records a validated local character candidate without adding its large binaries to Git.
- Existing modular environment, material and CC0 source assets remain the inputs for later room/warung integration.

## Required work not implemented yet

- Complete and approve all four character variants on one shared contract; currently only Suami V10 is migrated to 43 bones.
- Finish the asset-by-asset environment/prop/material/audio review, mark unresolved entries and verify per-file redistribution evidence.
- Render the integration checkpoint inside the existing Indonesian family-room blockout after character and asset gates pass.
- Build final shot assembly, facial/body polish for each role, prop simulation where needed, full scene camera/lighting passes, final mix/encode and playback/publishing QC.
- Keep final video production behind the asset-preparation gates. The master plan's full physics, VFX, retargeting and performance catalog is not required wholesale for this episode.

## Validation and risk notes

Suami's `.blend` reopened in Blender 5.3.1 and its GLB reimported with one armature, 43 bones, 57 mesh objects and 14 actions. Native Blender IK constraints remain in `.blend`; GLB contains skeleton and baked actions, not Blender IK constraints. Current action contact sheets are review evidence, not owner approval or final cinematic footage. Existing audio decodes, but individual creator/license evidence is absent, so its redistribution remains blocked.
