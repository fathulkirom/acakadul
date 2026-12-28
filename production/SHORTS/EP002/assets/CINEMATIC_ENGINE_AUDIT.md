# EP002 cinematic asset workflow audit

Reference: [ACAKADUL Cinematic Production Engine master plan](https://github.com/fathulkirom/acakadul/blob/architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md). The plan describes a proposed modular architecture. This audit records what the current EP002 asset workflow can validate without changing the active production engine.

## Owner direction and isolation

The owner approved a volumetric 3D stickman cast specifically for EP002. Its house, furniture, story props, materials, lighting and camera staging remain full 3D. This instruction is scoped to the EP002 worktree. EP001's art rules, renderer, story, timeline and active engine remain unchanged. The owner-provided narration was not edited.

## Available capabilities used

| Engine area | Existing EP002 capability | Use in this asset stage |
|---|---|---|
| Procedural scene/assets | Existing Blender environment blockout, custom asset library and collected CC0 sources | Reused as local asset candidates and the living-room integration source |
| Character | Blender 5.3.1 armatures, parented weighted mesh parts and a common stickman skeleton | Four role variants with hand/foot IK, elbow/knee poles, head/gaze controls and minimal face marks |
| Animation | Blender actions and glTF action export | 14 named blocking actions for movement, interactions and expressions; action previews rendered for review |
| Lighting/material | Existing Blender Eevee scene and procedural PBR-style materials | Soft key/fill/rim studio preview and existing living-room lighting for the still integration |
| Camera | Existing scene camera rigs plus a review camera | Front/side/back/face/action checkpoints and one living-room still |
| Asset validation | Blender reopen, rig/weight/IK checks, GLB reimport, source size/checksum validation | Recorded in the stickman validation JSON and current asset registry |
| Audio | Existing local audio inventory | Kept local unless per-file rights are documented; no new audio was produced in this stage |

## Reusable modules created for this slice

- `tools/create_ep002_stickman_master.py` builds the common skeleton and role variants from one rig definition.
- `tools/render_ep002_stickman_checkpoints.py` generates role and action previews.
- `tools/export_ep002_stickman_glb.py` exports each role with the shared action set.
- `tools/validate_ep002_stickman_assets.py` reopens the native rig and imports the GLB files.
- `tools/render_ep002_stickman_livingroom_integration.py` appends one stickman to a copy of the existing room blockout and renders a still. It does not overwrite the source scene.

These modules cover the current stickman and asset-review slice. The broad master-plan catalog is not implemented wholesale.

## Known limits and next acceptance work

- Static interaction poses and a simple walk cycle are technical asset checkpoints, not approved acting or final animation.
- GLB retains skeletons and exported actions. Native Blender IK constraints remain in `.blend` because glTF does not store Blender IK constraints.
- The full animation retargeter, physics simulation, final shot compiler, final mix, final encoding and publication QC are outside the current asset-preparation scope.
- The owner still needs to review the role silhouettes, facial readability, phone/parcel contacts and living-room integration.
- Remaining assets and license evidence are listed in the canonical EP002 asset registry and acceptance criteria.

## Boundary

Only the EP002 asset branch receives this work. No production engine source, EP001 file, original narration or production branch was changed. The living-room output is a single still checkpoint; no complete EP002 video was started.
