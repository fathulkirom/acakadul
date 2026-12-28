# EP002 assets

- `asset-registry.json`: deduplicated request inventory and per-entry status/validation.
- `ASSET_REPORT.md`: scope, download/validation summary and blockers.
- `LICENSES.md`: license and redistribution evidence.
- `MISSING_ASSETS.md`: actionable queue of unacquired needs.
- Large original source files and generated contact sheet are stored under ignored `local-assets/`.
- `tools/blender_asset_contact_sheet.py` rebuilds the contact sheet using Blender.

The original Blender blockout source is local at `local-assets/created/EP002/acakadul_ep002_original_asset_pack.blend`, with a GLB export beside it; the generation script is tracked at `tools/create_ep002_asset_pack.py`. The pack remains outside Git to keep binary history small.
