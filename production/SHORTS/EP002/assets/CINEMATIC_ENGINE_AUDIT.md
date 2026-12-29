# EP002 Cinematic Engine Audit — Character Asset Scope

The linked ACAKADUL Cinematic Production Engine document is marked as proposed architecture, not implemented or audited. This work uses its staged asset, character, animation and QC contracts, but does not claim that the full engine exists. It reuses the existing Blender 5.3.1 workflow and local EP002 package, and changes only reusable EP002 character tooling and records. It does not touch the active EP001 pipeline or the original narration.

## Reuse and implementation

| Area | EP002 implementation | Validation |
|---|---|---|
| Character rig | One shared 43-bone volumetric stickman rig, role variants for Suami, Istri, Kurir and Penjaga Warung | Bone hierarchy, parent links, four two-bone IK chains, controls, weights, materials and attachment checks |
| Character surfaces | Generated smooth capsules, single-pole spheres, ellipsoid-fitting open-base hair/helmet caps, role material variants and accessories | Degenerate/non-manifold/boundary edge review, signed volume and cap-normal checks, plus joint-surface checks |
| Character actions | 22 named tracks per role: 10 locomotion/performance/interaction, two gaze directions, blink and nine expression poses (the eight requested states plus concerned) | Integer-frame evaluation of every saved track; temporal transforms and joint distances |
| Export | Animated GLB per role | Blender reimport and comparison of skeleton, action names, native mesh names, material names and each mesh's world bounds at every saved integer action frame |
| Review output | Four-direction/face role views, action sheets, expression/joint sheets, all-action preview videos and room-fit still | Evidence files remain local; owner must set visual approval |
| Cinematic integration | Existing EP002 living-room blockout is used as a read-only source for an integration copy | Fit preview only; no episode scene or video produced |
| Renderer compatibility | Test-only `.blend` adapter for the existing renderer's cast/action lookup contract | Preflight of 17 role/action mappings and four representative rendered frames in an isolated fixture |

## Validator correction

The previous validator could report PASS while the contact sheet showed an arm detached from the torso. It checked component presence and nearby surfaces but not a connected torso/shoulder and limb shell or whether their visible seam read as continuous. The shared generator now fuses those anatomy groups and the audit checks shell topology, joint gaps, animated pivots, stance/sliding, IK reach and continuity across every saved integer action frame. `tools/validate_ep002_stickman_assets.py` separately reports `TECHNICAL_PASS`, `ANIMATION_PASS`, `EXPORT_PASS`, `VISUAL_PASS` and `PRODUCTION_READY`. The first three are evidence-based technical checks; `VISUAL_PASS` requires owner review and cannot be inferred from a script exit code.

V23 results: all four roles pass native technical and animation checks; all four GLBs pass fresh reimport parity. The audit covers 457 saved frames and 22 tracks per role (1,828 role-frames total). There are no topology, missing-component, invalid-weight, temporal-continuity or out-of-tolerance joint findings. Maximum surface gap is 4.220 mm; maximum IK target residual is 6.314 mm against 10 mm. Export validation compares 72,663 mesh/action-frame samples and 2,325,216 distributed surface points, with maximum bounds and surface deltas of 0.002593 mm and 0.002958 mm against 2 mm tolerances. V23 reduces the V21 knee profile ring. Owner visual review remains open, and the renderer fixture is only four representative frames.

## Current limits

- Blender native IK remains in `.blend`; exported GLB stores baked animation. No explicit rotation-limit constraints or IK/FK switch are present, so arbitrary future animator poses are not clamped.
- Most independent accessories and details use normalized single-bone weights. The torso/shoulder/sleeve shell, each upper-arm/elbow/forearm shell and each thigh/knee/shin shell have normalized blended weights across their adjacent joints.
- The current renderer reads Blender `.blend` objects/actions and has no direct GLB import. The isolated compatibility fixture exercises four frames after preflighting all 17 current role/action mappings; it is not full production-scene playback.
- Procedural micro-surface nodes are native Blender detail; the GLB export carries supported PBR values, not the full node graph.
- Owner visual approval and a production-scene integration check are still distinct from Blender-side technical checks.
- Environment, props, materials/HDRI, audio rights and the remaining asset registry are outside this character-only completion gate.
- The complete proposed technology catalog is not implemented as part of this task. It is not needed to prove stickman mesh, rig, animation, GLB or review-preview behavior.

No engine-wide feature catalog was implemented. The work is limited to the stickman generator, audit, validation and review evidence needed for this episode and reusable by later EP002 characters.
