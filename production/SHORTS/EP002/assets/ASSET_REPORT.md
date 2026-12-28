# EP002 3D asset preparation report

## Scope and result

Repository source: `origin/production/shorts`; work branch: `assets/shorts-ep002`. EP001 was audited read-only from `production/SHORTS/EP001/ASSET_MANIFEST.md`. Its inventory describes a code-authored 2.5D renderer and procedural characters/neighborhood, not standalone reusable 3D models.

A first original Blender blockout pack was created with Blender 5.3.1. It contains 458 scene objects in 58 collections: a modest Indonesian house/warung cutaway, four cast designs, furniture, kitchen and warung props, starter humanoid armatures, and procedural materials/world shading. File: `local-assets/created/EP002/acakadul_ep002_original_asset_pack.blend`, 427,551 bytes, SHA-256 `6a2583344e75b8ccf45ad63604e81014d052764689df95f62ccb84e0d3dbbbeb`. The source script is tracked at `tools/create_ep002_asset_pack.py`. Local preview renders are `house-warung-cutaway.png`, `character-sheet.png`, and `prop-contact-sheet.png` in the same local folder.

Registry status counts: **107 CREATE, 2 MODIFY, 2 REUSE, 1 DOWNLOADED, 26 BLOCKED**. `CREATE` means a first-pass original model/proxy exists in the pack; it does not mean production-ready. The characters use segmented geometry and a starter armature, but the meshes are not weighted to deform and the hands/faces do not have usable control rigs. No requested action clips have been authored. Several small story props are still proxies that need refinement. The two HDRI requests remain blocked because the pack uses a procedural Blender world, not HDRI files. All 13 requested ambience/foley assets remain blocked.

The downloaded ambientCG Concrete001 PBR archive is 4,555,947 bytes (4.35 MiB), SHA-256 `3d5e2b03b31865d6f277ff03e313c96d747d2c67602e96d88bb9cd6d7740f7db`. ZIP listing and extraction succeeded; it contains nine members. Its material-only Blender file opens. A material sample was rendered and visually inspected.

The pack also has a GLB export: `local-assets/created/EP002/acakadul_ep002_original_asset_pack.glb`, 3,645,028 bytes, SHA-256 `555f0a42d7d0ca33726dffdcd8b21ecd111e177623aa80f0148313936d3ac8b2`. Reimport into Blender 5.3.1 succeeded with 424 objects and 418 meshes. Total local asset storage is about 22 MB, including downloaded Concrete001 files and preview images.

## Validation

| Check | Result |
|---|---|
| Original Blender pack | Opens in Blender 5.3.1; 458 objects, 58 collections |
| Preview renders | House/warung cutaway, cast view, and prop catalog renders generated locally |
| Model geometry | Primitive-based stylized blockout; silhouettes/material colors are present; close-up production polish remains open |
| Rig | Four humanoid armatures exist; no skin weights or usable expression/hand controls |
| Animation | No action clips created |
| Pivots/scale | Scene uses metric units; per-asset origin, dimensions and export-scale audit remains open |
| Downloaded material | Valid ZIP; nine members extracted; color, displacement, normal maps and preview present |
| Audio | No EP002 ambience/foley audio files authored or acquired |
| GLB compatibility | Exported and reimported in Blender 5.3.1; 424 objects, 418 meshes |
| Git storage | Original asset pack and renders are under ignored `local-assets/`; manifest, report, and scripts are tracked |

See `MISSING_ASSETS.md` for the remaining work. No EP002 video production was started.

## Sources and licensing

- ambientCG Concrete 001: CC0 1.0; commercial use and redistribution permitted. Source and archive metadata are recorded in the registry and `LICENSES.md`.
- Quaternius Universal Base Characters and Universal Animation Library 2: official pages state CC0 and commercial use. These are candidates only: no archive file was obtained or validated, so neither is counted as downloaded or ready. The official itch.io page for Universal Base Characters lists a free Standard ZIP (122 MB) plus a paid Source ZIP; the interactive free-download click did not return an archive through this non-interactive fetch. The paid source archive was not requested.
- Kenney Furniture Kit: official page was inaccessible to the research fetch and the attempted stale archive URL redirected to the asset HTML page; no archive was accepted.

The local original archive and extracted source remain outside Git under ignored `local-assets/`. Only metadata and the Blender preview script are intended for commit. This keeps binary source assets out of repository history.

The pack also has a GLB export: `local-assets/created/EP002/acakadul_ep002_original_asset_pack.glb`, 3,645,028 bytes, SHA-256 `555f0a42d7d0ca33726dffdcd8b21ecd111e177623aa80f0148313936d3ac8b2`. Reimport into Blender 5.3.1 succeeded with 424 objects and 418 meshes. Total local asset storage is about 22 MB, including downloaded Concrete001 files and preview images.

## Validation

| Check | Result |
|---|---|
| Download integrity | ZIP opened and all 9 members listed/extracted |
| Source license | CC0 confirmed on ambientCG asset page; redistributable |
| Blender open | Pass, Blender 5.3.1 |
| Geometry/rig | Not applicable; this is a surface material; source blend has no objects |
| Texture presence | Color, displacement, NormalDX, NormalGL and preview PNG present |
| Render preview | Pass; generated with `tools/blender_asset_contact_sheet.py` and visually inspected |
| Scale/pivot/scene compatibility | Not applicable for the material alone; scene integration remains pending |
| Audio | EP001 manifest has candidate ambience/foley, but EP002 license/provenance and listening review were not established; not copied or counted |

## Outstanding blockers

1. Four cast designs still need source models, wardrobe/hair variations, facial controls and appropriate cultural styling. Available Quaternius CC0 candidates need their free downloads obtained and inspected; their stylized game look may need modification for the semi-realistic target.
2. Household, neighborhood and warung structures and nearly all furnishings/story props lack acquired and validated files.
3. Household action clips (sit, lie down, hold phone, handoff, kitchen work) are not proven present in the animation library candidate.
4. Street/house/kitchen/warung ambience and foley are not rights-audited or reviewed for EP002.
5. The contact sheet currently covers the one downloaded material only; no model sheet is possible until model files are acquired.

See `MISSING_ASSETS.md` for the queue. No EP002 video production was started.
