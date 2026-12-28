# EP002 3D asset preparation report

## Scope and result

Repository source: `origin/production/shorts`; work branch: `assets/shorts-ep002`. EP001 was audited read-only from `production/SHORTS/EP001/ASSET_MANIFEST.md`. That inventory describes a code-authored 2.5D renderer and procedural characters/neighborhood; it does not identify standalone 3D models or a reusable 3D rig. No EP001 source file was changed.

The EP002 registry contains 138 deduplicated asset entries. One source asset was downloaded and validated: ambientCG Concrete 001 1K JPG PBR archive, 4,555,947 bytes (4.35 MiB), SHA-256 `3d5e2b03b31865d6f277ff03e313c96d747d2c67602e96d88bb9cd6d7740f7db`. Its nine ZIP members were listed and extracted. The archive includes a Blender file and color, displacement, DirectX/OpenGL normal maps plus preview PNG. The Blender file opens in Blender 5.3.1; it is a material-only file with zero scene objects. A Blender-generated sample preview was rendered and visually inspected at `local-assets/ambientcg/Concrete001/contact-sheet.png`.

Registry status counts: **1 DOWNLOADED, 2 REUSE, 135 BLOCKED**. The downloaded material is not a house or object model. Asset fit, production-scale mapping and shader integration remain pending. No full 3D house, props, character, rig, animation, or sound file is ready for EP002.

## Sources and licensing

- ambientCG Concrete 001: CC0 1.0; commercial use and redistribution permitted. Source and archive metadata are recorded in the registry and `LICENSES.md`.
- Quaternius Universal Base Characters and Universal Animation Library 2: official pages state CC0 and commercial use. These are candidates only: no archive file was obtained or validated, so neither is counted as downloaded or ready. The official itch.io page for Universal Base Characters lists a free Standard ZIP (122 MB) plus a paid Source ZIP; the interactive free-download click did not return an archive through this non-interactive fetch. The paid source archive was not requested.
- Kenney Furniture Kit: official page was inaccessible to the research fetch and the attempted stale archive URL redirected to the asset HTML page; no archive was accepted.

The local original archive and extracted source remain outside Git under ignored `local-assets/`. Only metadata and the Blender preview script are intended for commit. This keeps binary source assets out of repository history.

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
