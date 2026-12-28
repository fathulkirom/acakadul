# ACAKADUL SHORTS EP002 asset report

## Prepared

- 137 deduplicated requirements: BLOCKED 3, CREATE 117, DOWNLOADED 4, MODIFY 1, REUSE 12
- 77 original modular 3D assets; 77/77 standalone GLBs re-import successfully in Blender 5.3.1
- 4 volumetric stickman variants from one shared ACAKADUL_EP002_STICKMAN_MASTER_01; 4/4 native role rigs and 4/4 role GLBs pass reimport; each uses 39 bones and 14 named actions
- Prior human character outputs retained in the local archive: 164 files, 855,776,814 bytes; every archived file passed SHA-256 verification after move
- 60 Poly Haven assets collected (1,201,255,025 bytes): 47 BLEND models, 10 material sets, 3 HDRIs; all have provider size/MD5 checks and Blender validation records
- 32 existing audio files decode successfully (98,409,106 bytes); provenance is still unverified and the source files are excluded from the CC0 bundle
- 19 custom Blender contact sheets plus 77 Blender-rendered individual thumbnails
- Quaternius Standard animation archive passes ZIP and Blender import; 55 imported action clips; rig retarget required

## Character checkpoints

- **Suami** — shared stickman rig, 39 bones and 14 named actions. [Contact sheet](local-assets/created/EP002/stickman-v01/checkpoints/suami/contact-sheet.png); [phone pose](local-assets/created/EP002/stickman-v01/checkpoints/suami/pose_test_phone_grip.png); [front](local-assets/created/EP002/stickman-v01/checkpoints/suami/front.png). Owner visual/acting review remains pending.
- **Istri** — shared stickman rig, 39 bones and 14 named actions. [Contact sheet](local-assets/created/EP002/stickman-v01/checkpoints/istri/contact-sheet.png); [phone pose](local-assets/created/EP002/stickman-v01/checkpoints/istri/pose_test_phone_grip.png); [front](local-assets/created/EP002/stickman-v01/checkpoints/istri/front.png). Owner visual/acting review remains pending.
- **Kurir** — shared stickman rig, 39 bones and 14 named actions. [Contact sheet](local-assets/created/EP002/stickman-v01/checkpoints/kurir/contact-sheet.png); [phone pose](local-assets/created/EP002/stickman-v01/checkpoints/kurir/pose_test_phone_grip.png); [front](local-assets/created/EP002/stickman-v01/checkpoints/kurir/front.png). Owner visual/acting review remains pending.
- **Penjaga Warung** — shared stickman rig, 39 bones and 14 named actions. [Contact sheet](local-assets/created/EP002/stickman-v01/checkpoints/penjaga_warung/contact-sheet.png); [phone pose](local-assets/created/EP002/stickman-v01/checkpoints/penjaga_warung/pose_test_phone_grip.png); [front](local-assets/created/EP002/stickman-v01/checkpoints/penjaga_warung/front.png). Owner visual/acting review remains pending.

## Review notes

The owner-approved visual direction is 3D Cinematic Stickman: round volumetric head and limb forms, visible joints, a shared armature with hand/foot IK, head/gaze controls and restrained face marks. Role identity comes from proportion, color and a few silhouette accents. Environment, furniture, props, materials and cinematic lighting remain full 3D in the Indonesian setting.
The previous semi-realistic human cast work is retained in `local-assets/archive/EP002/legacy-characters-20261229/`; the checksummed map is [LEGACY_CHARACTER_ARCHIVE.json](LEGACY_CHARACTER_ARCHIVE.json). No human character search is active.

The Poly Haven models remain original source files. A visual-fit note is recorded for each source: generic Indonesian-compatible candidates are marked `REUSE`; candidates needing localization are `MODIFY`; remaining technically valid downloads are not treated as episode-ready. The custom library does not overwrite them.

The custom 77-asset set is modular. The Blender source file stores separate asset collections; each model has its own GLB, origin-centered floor pivot, geometry counts, dimensions, checksum, contact sheet and thumbnail in the local registry.

## Storage and access

Large source packs, renders and 3D files are kept under ignored `local-assets/` so Git remains small. Download links are provided in the completion message. The committed registry, documentation and generation/validation scripts provide the complete audit trail.

The current local authored-assets ZIP contains the new stickman master, four role GLBs, 77 custom props/architecture assets and previews. The collected-CC0 ZIP contains downloaded source packs; each archive has a checksum manifest. The human cast remains in the separate local archive and is not listed as current cast output. Local audio with unverified per-file rights is excluded.

## Remaining items

See [MISSING_ASSET_QUEUE.md](MISSING_ASSET_QUEUE.md) for home/street/phone audio gaps, audio rights, optional Quaternius retargeting and owner review.

## Production boundary

EP001 worktree and active engine were left untouched. The living-room image is a single still asset-integration checkpoint only; no EP002 full production scene or video was made and no production branch merge occurred.
