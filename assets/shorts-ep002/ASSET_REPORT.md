# ACAKADUL SHORTS EP002 asset report

## Current inventory

- 137 deduplicated requirements: BLOCKED 0, CREATE 117, DOWNLOADED 6, MODIFY 2, REUSE 12.
- 77 original modular 3D assets across 18 groups. The Blender source library opens and 77/77 standalone GLBs re-import in Blender 5.3.1 with finite, non-zero bounds. This is a technical import check; contact sheets remain the visual review record.
- The full asset-library reimport audit checks each GLB's actual imported mesh count, materials, finite/nonzero bounds, byte count and SHA-256. It caught two empty money GLBs that the previous registry still marked as PASS: the saved source collection tree was hidden during the targeted re-export, so the exporter wrote metadata-only files. The exporter now temporarily unhides collections while exporting, then restores the source visibility. The fictional bills were revised with centered readable values and distinct colors; household scissors were reduced from about 56 cm to 23.4 cm. The corrected source, all three GLBs and refreshed contact sheets were checked; the complete 77/77 library now passes fresh reimport.
- The current stickman pack is V23 with one reusable 43-bone rig, four IK constraints and 22 named tracks per role. V23 geometry and animation pass over 1,828 saved action frames. Four GLBs were freshly reimported and compared across all saved action frames. The master BLEND is 9,310,862 bytes; the four GLBs total 19,748,976 bytes. A fixture preflighted 17 role/action mappings and rendered four samples through the unmodified `.blend` renderer. Production-scene playback and owner visual sign-off remain pending; the renderer has no direct GLB importer. V23 corrects the knee profile that still read as a ring in V21.
- Earlier human character work is retained locally in the checksummed legacy archive: 164 files, 855,776,814 bytes.
- 60 Poly Haven CC0 assets are collected locally (1,201,255,025 bytes; 356 asset files). A current worktree recheck found every file present and confirmed all byte counts, provider MD5 values and manifest SHA-256 digests; all 60 assets have Blender 5.3.1 compatibility/render records. The same recheck confirmed all 77 custom GLBs and 37 catalogued audio files exist and match their recorded sizes/SHA-256 values. The 32 existing project-local audio files still have no per-file license provenance and remain excluded from redistribution.
- ambientCG Concrete001, MakeHuman system assets and Quaternius Universal Animation Library Standard remain available as separately documented source packs. Quaternius imports 55 clips but needs retargeting before use with the stickman.
- 32 existing project-local audio files decode, but their creators and redistribution rights remain unverified. Four additional sound candidates were downloaded from Pixabay: home room tone, neighborhood street ambience and two phone-typing/keyboard Foley options. All four decode successfully and allow commercial project use and modification under the Pixabay Content License. Their original files stay in local storage because standalone redistribution is prohibited. The 48 kHz phone track measured -25.4 dBFS peak, so a separate +18 dB gain WAV was prepared at -7.4 dBFS peak; the original MP3 remains unchanged. An 8 kHz mono phone-typing alternative is blocked for final Foley fidelity.
- 37 total audio files decode successfully: the 32 existing project files, four sourced Pixabay files and one phone Foley derivative. Audio content fit still needs owner listening review.
- 19 custom Blender asset/material contact sheets and 77 rendered thumbnails are available. The audio waveform sheet contains the existing cue review set and the three new candidates.

## Character checkpoints

The current candidate is V23 at `local-assets/created/EP002/stickman-master-v23/`. It contains Suami, Istri, Kurir and Penjaga Warung on one 43-bone rig, 159 meshes total and 22 named tracks per role. All 1,828 role-frames passed technical animation checks; four GLBs passed full-frame reimport and geometry/skeleton/material/action parity. The detailed [V23 character audit](../../production/SHORTS/EP002/assets/CHARACTER_AUDIT.md) records the V10 detached-arm false PASS root cause, V19 action continuity repairs, V23 knee profile repair and remaining owner-review limits.

- [Four-role roster](../../local-assets/created/EP002/stickman-master-v23/checkpoints/roster-contact-sheet.png) · [V21 → V23 knee comparison](../../local-assets/created/EP002/stickman-master-v23/checkpoints/before-after-v21-v23.png)
- [Suami checkpoint](../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/contact-sheet.png) · [joint close-ups](../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/joint-closeup-contact-sheet.png) · [action video](../../local-assets/created/EP002/stickman-master-v23/checkpoints/suami/all-actions-preview.mp4)
- [Istri checkpoint](../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/contact-sheet.png) · [expressions](../../local-assets/created/EP002/stickman-master-v23/checkpoints/istri/expression-contact-sheet.png)
- [Kurir checkpoint](../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/contact-sheet.png) · [expressions](../../local-assets/created/EP002/stickman-master-v23/checkpoints/kurir/expression-contact-sheet.png)
- [Penjaga Warung checkpoint](../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/contact-sheet.png) · [expressions](../../local-assets/created/EP002/stickman-master-v23/checkpoints/penjaga_warung/expression-contact-sheet.png)
- [Living-room integration still](../../local-assets/created/EP002/stickman-master-v23/integration/living-room-stickman.png) · [four-frame active-renderer fixture](../../local-assets/created/EP002/stickman-master-v23/engine-compatibility/render-preview/engine-test-contact-sheet.jpg)

Each role also has 19 joint close-ups, an eight-expression-plus-blink sheet, 14 action-pose previews, a 22-track all-action video and start/middle/end samples for all 11 multi-frame clips. The V23 machine gate record is `stickman-validation.json`: `TECHNICAL_PASS=True`, `ANIMATION_PASS=True`, `EXPORT_PASS=True`, `VISUAL_PASS=REVIEW_REQUIRED`, `PRODUCTION_READY=False`. The isolated active-renderer fixture rendered four representative frames, but full production playback and owner visual approval remain open.

## Asset group previews

- [Original modular library contact sheets](../../local-assets/created/EP002/asset-library/contact-sheets/)
- [Poly Haven model contact sheets](../../local-assets/collected/EP002/contact-sheets/polyhaven/)
- [Audio waveform contact sheet](../../local-assets/collected/EP002/contact-sheets/audio/audio-waveforms.png)
- [Audio source rights ledger](audio-source-ledger.json)

## Rights and source selection

Poly Haven and the authored Blender assets are the clear-redistribution set. The 60 Poly Haven assets are CC0. The custom 77-asset set is original project work and has separate GLBs. Each Poly Haven source has its URL, creator, declared license, sizes, checksums, preview and compatibility record in `ASSET_REGISTRY.json`.

Pixabay audio candidates are downloadable, modifiable and permitted for commercial creative projects under the [Pixabay Content License](https://pixabay.com/service/license-summary/). Do not put the source MP3s into Git or a standalone asset bundle. Their exact source pages, creators, file metadata and SHA-256 values are in `audio-source-ledger.json`.

Existing project audio is kept for internal EP002 use because the owner indicated it already exists. Its per-file provenance and redistribution rights have not been provided, so no redistributable rights claim is made for those 32 files.

## Open review items

- Owner review of all V23 character turnarounds, expressions, action ranges and environment contacts; V23 corrects the knee contour, while broad hand poses and sofa contact still need a decision.
- Full production-scene playback and contact review through the documented `.blend` renderer path; direct GLB import is unsupported by the current renderer.
- Owner listening review of the three newly downloaded ambience/Foley candidates for exact scene fit.
- Provenance/redistribution evidence for the 32 earlier project-local audio files.
- Optional Quaternius retarget only if a later shot needs those clips.

See [MISSING_ASSET_QUEUE.md](MISSING_ASSET_QUEUE.md) and [LICENSES.md](LICENSES.md) for detail.

## Storage and production boundary

Large sources, renders, character files and original audio remain under ignored `local-assets/`. The directory measures 7.4 GB on 2026-12-29; it includes the approximately 112 MB V23 candidate, legacy character archive and previous checkpoints. This keeps Git small. The branch commits manifests, rights records, docs and scripts, not large files with restricted or unclear redistribution rights.

This is asset preparation plus a single still integration checkpoint. No EP002 production scene or video was started, no production branch was merged, and EP001 was left unchanged.
