# ACAKADUL SHORTS EP002 asset report

## Prepared

- 137 deduplicated requirements: BLOCKED 3, CREATE 115, DOWNLOADED 4, MODIFY 1, REUSE 14
- 77 original modular 3D assets; 77/77 standalone GLBs re-import successfully in Blender 5.3.1
- 4 cast characters; 4/4 `.blend` files reopened and 4/4 `.glb` files re-imported successfully; each has 66 bones, 12 keyed actions and five rendered checkpoint views (front, side, back, face close-up and phone pose)
- 60 Poly Haven assets collected (1,201,255,025 bytes): 47 BLEND models, 10 material sets, 3 HDRIs; all have provider size/MD5 checks and Blender validation records
- 32 existing audio files decode successfully (98,409,106 bytes); provenance is still unverified and the source files are excluded from the CC0 bundle
- 19 custom Blender contact sheets plus 77 Blender-rendered individual thumbnails
- Quaternius Standard animation archive passes ZIP and Blender import; 55 imported action clips; rig retarget required

## Character checkpoints

- **Suami** — 66 bones, 12 named procedural actions. [Contact sheet](local-assets/created/EP002/characters-v04/checkpoints/suami/contact-sheet.png); [phone grip](local-assets/created/EP002/characters-v04/checkpoints/suami/pose_test_phone_grip.png). Owner visual/acting review remains pending.
- **Istri** — 66 bones, 12 named procedural actions. [Contact sheet](local-assets/created/EP002/characters-v04/checkpoints/istri/contact-sheet.png); [phone grip](local-assets/created/EP002/characters-v04/checkpoints/istri/pose_test_phone_grip.png). Owner visual/acting review remains pending.
- **Kurir** — 66 bones, 12 named procedural actions. [Contact sheet](local-assets/created/EP002/characters-v04/checkpoints/kurir/contact-sheet.png); [phone grip](local-assets/created/EP002/characters-v04/checkpoints/kurir/pose_test_phone_grip.png). Owner visual/acting review remains pending.
- **Penjaga Warung** — 66 bones, 12 named procedural actions. [Contact sheet](local-assets/created/EP002/characters-v04/checkpoints/penjaga_warung/contact-sheet.png); [phone grip](local-assets/created/EP002/characters-v04/checkpoints/penjaga_warung/pose_test_phone_grip.png). Owner visual/acting review remains pending.

## Review notes

The visual target is full 3D stylized semi-realism in an Indonesian home and neighborhood. High-poly MPFB/MakeHuman forms were used for the cast; the separate custom prop set uses curved surfaces, bevels, small hardware, measured scale and locally authored procedural materials. Low-poly Quaternius base characters and visibly branded/foreign props were not selected as final EP002 assets.

The Poly Haven models remain original source files. A visual-fit note is recorded for each source: generic Indonesian-compatible candidates are marked `REUSE`; candidates needing localization are `MODIFY`; remaining technically valid downloads are not treated as episode-ready. The custom library does not overwrite them.

The custom 77-asset set is modular. The Blender source file stores separate asset collections; each model has its own GLB, origin-centered floor pivot, geometry counts, dimensions, checksum, contact sheet and thumbnail in the local registry.

## Storage and access

Large source packs, renders and 3D files are kept under ignored `local-assets/` so Git remains small. Download links are provided in the completion message. The committed registry, documentation and generation/validation scripts provide the complete audit trail.

Two local ZIP bundles are prepared under `local-assets/downloads/EP002/`: `ACAKADUL_EP002_Authored_Assets.zip` contains the four characters, 77 custom assets and review sheets; `ACAKADUL_EP002_Collected_CC0_Sources.zip` contains the downloaded public CC0 source packs. Their adjacent `.manifest.json` files list every file checksum and archive checksum. Local audio with unverified per-file rights is excluded.

## Remaining items

See [MISSING_ASSET_QUEUE.md](MISSING_ASSET_QUEUE.md) for home/street/phone audio gaps, audio rights, Quaternius retargeting and owner review.

## Production boundary

EP001 worktree was inspected read-only. It had no reusable active 3D library discovered during the file-format audit; its existing dirty production files were left untouched. No EP002 production scene, video, or production branch merge was made.
