# EP002 Cinematic Engine Audit — Character Asset Scope

The linked ACAKADUL Cinematic Production Engine document is marked as proposed architecture, not implemented or audited. This work uses its staged asset, character, animation and QC contracts, but does not claim that the full engine exists. It reuses the existing Blender 5.3.1 workflow and local EP002 package, and changes only reusable EP002 character tooling and records. It does not touch the active EP001 pipeline or the original narration.

## Reuse and implementation

| Area | EP002 implementation | Validation |
|---|---|---|
| Character rig | One shared 43-bone volumetric stickman rig, role variants for Suami, Istri, Kurir and Penjaga Warung | Bone hierarchy, parent links, four two-bone IK chains, controls, weights, materials and attachment checks |
| Character surfaces | Generated smooth capsules, single-pole spheres, ellipsoid-fitting open-base hair/helmet caps, role material variants and accessories | Degenerate/non-manifold/boundary edge review, signed volume and cap-normal checks, plus joint-surface checks |
| Character actions | 14 performance and interaction poses/sequences plus expression/gaze/blink actions, 22 labels in total | Integer-frame evaluation of every saved action; temporal transforms and joint distances |
| Export | Animated GLB per role | Blender reimport and comparison of skeleton, action names, native mesh names, material names and each mesh's world bounds at every saved integer action frame |
| Review output | Four-direction/face role views, action sheets, expression/joint sheets, all-action preview videos and room-fit still | Evidence files remain local; owner must set visual approval |
| Cinematic integration | Existing EP002 living-room blockout is used as a read-only source for an integration copy | Fit preview only; no episode scene or video produced |
| Renderer compatibility | Test-only `.blend` adapter for the existing renderer's cast/action lookup contract | Preflight of 17 role/action mappings and four representative rendered frames in an isolated fixture |

## Validator correction

The previous validator could report PASS while the contact sheet showed an arm detached from the torso. It did not measure physical distance between connected components, inspect boundary topology, or evaluate poses across action frames. The new `tools/audit_ep002_stickman_character_pack.py` checks mesh integrity, required components, joint-pair surface relationships, animated pivots, stance/sliding and rig integrity throughout every saved integer action frame. `tools/validate_ep002_stickman_assets.py` separately reports `TECHNICAL_PASS`, `ANIMATION_PASS`, `EXPORT_PASS`, `VISUAL_PASS` and `PRODUCTION_READY`. The first three are evidence-based technical checks; `VISUAL_PASS` requires owner review and cannot be inferred from a script exit code.

V14 results: four roles pass geometry and animation; four GLBs pass reimport. There are no topology, missing-component, hidden-overlap-envelope or out-of-tolerance joint findings. The largest animated joint-pivot separation is below 0.00031 mm. The IK audit records no target residual above 10 mm; the maximum foot residual is 6.315 mm. Export validation compares 80,400 mesh-pose samples across the four roles, with a maximum bounds delta of 0.002593 mm against a 2 mm tolerance. The sampled overlap metric and its limits are documented in `CHARACTER_AUDIT.md`; rendered intersections still need owner review. The owner visual and production-scene playback gates remain open; the V14 fixture render is technical evidence only.

## Current limits

- Blender native IK remains in `.blend`; exported GLB stores baked animation. No explicit rotation-limit constraints or IK/FK switch are present, so arbitrary future animator poses are not clamped.
- Each mesh part uses normalized rigid single-bone weights. Smooth cross-joint skinning is absent; rounded overlaps hide seams in the authored tracks, and close-up appearance still requires owner review.
- The current renderer reads Blender `.blend` objects/actions and has no direct GLB import. The isolated compatibility fixture exercises four frames after preflighting all 17 current role/action mappings; it is not full production-scene playback.
- Procedural micro-surface nodes are native Blender detail; the GLB export carries supported PBR values, not the full node graph.
- Owner visual approval and a production-scene integration check are still distinct from Blender-side technical checks.
- Environment, props, materials/HDRI, audio rights and the remaining asset registry are outside this character-only completion gate.
- The complete proposed technology catalog is not implemented as part of this task. It is not needed to prove stickman mesh, rig, animation, GLB or review-preview behavior.

No engine-wide feature catalog was implemented. The work is limited to the stickman generator, audit, validation and review evidence needed for this episode and reusable by later EP002 characters.
