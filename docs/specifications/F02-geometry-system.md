# F02 — Procedural Geometry System
Status: design draft; no implementation or benchmark. 
## F02.01 Architecture
Use Blender Python/BMesh for explicit mesh construction; Geometry Nodes for repeatable scatter and procedural variations; modifiers for bevel and controlled normals. Do not build a replacement mesh engine.
## F02.02 Asset contract
GeometrySpec: asset_id, version, dimensions_m, seed, pivot, semantic_parts, material_slots, lod_profiles, interaction_anchors, topology_policy. Validate finite values, positive dimensions, unique identifiers, and references before building.
## F02.03 Construction pipeline
Validate spec -> generate semantic components -> join only where appropriate -> normalize transforms -> bevel selected edges -> assign materials -> evaluate modifiers -> validate evaluated mesh -> export manifest and preview. Preserve intentional separate parts, open surfaces and rig topology.
## F02.04 Shape primitives
Parametric box, tapered prism, profile extrusion, lathe, swept curve, low-poly sphere, terrain grid. Each has explicit dimensions, orientation, segments, seed where relevant, and material assignment.
## F02.05 Bevel and normals
Initial bevel width for rigid props 0.002–0.015 m depending on scale, 1–3 segments. Clamp overlap and inspect silhouettes. Use flat shading for intentional facets, smooth-by-angle or weighted normals for appropriate rigid surfaces; preserve hard edges. Version-specific Blender APIs require verification.
## F02.06 Determinism
Use local seeded RNG, stable sorted iteration, stable IDs and canonical input hash. Compare normalized mesh data within tolerance on the same pinned toolchain; do not promise identical renders across GPU/driver versions.
## F02.07 LOD
LOD0 hero, LOD1 medium, LOD2 background. Preserve silhouette, material identity, pivot and interaction anchors. Use projected screen size and shot-specific overrides; do not decimate rigged characters blindly.
## F02.08 Instancing
Share mesh/material data for repeated static assets; per-instance transforms and seeded variation. Realize instances only when required. Benchmark evaluated geometry and memory, not just source polygon counts.
## F02.09 Validation
Reject NaN/Inf coordinates, invalid indices, unintended zero-area faces, broken material references, unexpected dimensions and pivot drift. Closed solids must be manifold; intentional open surfaces exempt via topology policy. Check normals, duplicate vertices where inappropriate, intersections and contact visually. Triangulate evaluated copies for metrics, not destructive source conversion.
## F02.10 Pilot
Build wooden chair, table, door, cup and tropical tree. Chair seat anchor; door hinge; cup grip anchor. Preview front/side/three-quarter and hero lighting; compare three LODs and multiple seeds. Benchmark RAM/VRAM, build time, evaluated triangles and render time on GTX 1660 Super. 
## F02.11 Acceptance
All schema/geometry tests pass; reproducible same-seed normalized mesh; dimensions within declared per-asset tolerance; anchors preserved across LODs; no unintended artifacts in reviewed renders; resource budgets measured and approved. No paid service or AI image/video generation.
## F02.12 HOLD
Before execution, pin Blender version, validate official API references, define exact schemas, tolerances, test fixtures and pilot shot. No implementation authorized yet.
