# macOS visual review checkpoint

Date: 2026-12-28 (Asia/Makassar)
Branch: `production/macos`

## Review scope

Reviewed representative 1920×1080 frames from all seven authorized benchmark windows at frame offset +12 (0.5 s): gate, group, face, parking cut, loaded tow, table lift/walk and pullback/fade. This is a frame sample, not a complete motion or editorial review.

The authored neighborhood plates, cast, wardrobes, props, four-person warung composition, gate/fence masks and group spacing read in the sampled frames. SH073 initially missed its explicit four-hand contact beat. The renderer now stages four visible table grip points from F12036, keeps the contacts on the shared table through lift and carry, and hides them before the authored grip frame. A refreshed WebGL/VideoToolbox review shows both characters' hands meeting the table edge. The review also found a deep inward torso contour that read as a hole; it is now a connected waist silhouette and was checked in a refreshed group frame. The treatment remains planar SVG/2.5D.

The sedan plates were also checked after finding that front, rear, trunk and door IDs all selected the same side silhouette. `SEDAN_FRONT`, `SEDAN_REAR`, and `SEDAN_TRUNK` now draw distinct flat SVG views; the rear view keeps the trunk closed and the trunk view exposes its opening. `SEDAN_DOOR` interpolates closed/intermediate/open contours across the authored subshot without a volumetric turn. The SH020 suitcase was repositioned over the open trunk lip while retaining the screenplay grip/lift/clear-lip frames. A 48-frame 1920×1080 review of SH020.01 was encoded at `/tmp/acakadul-sedan-trunk-review.mp4` and inspected at its opening frame.

SH001.01 previously showed the whole tow truck despite its wheel/empty-bed insert staging. It now uses a separate planar close-up of the wheel, bed edge and grounded shadow. Road texture moves 560 px over the 48-frame subshot and wheel angle derives from that same travel distance. The approved motion review is at `/tmp/acakadul-tow-wheel-motion-review.mp4`; its first and last frames confirm the wheel rotates with travel while the foreground fence occludes the lower wheel.

The S04 dining room was missing its specified fan. A wall fan now appears beside the clock and window, with slow deterministic blade rotation. The 48-frame 1920×1080 review is `/tmp/acakadul-s04-fan-review.mp4`; its opening frame preserves the three-character dining composition.

The S04 ledger beats were absent from the authored prop layer. SH028.01 now keeps a table-supported ledger under Ratih's hand for F5034–5075 and eases the slide from F5040 to F5064. SH031.01 reuses the ledger identity under Damar's hand, closes it over F5544–5664, releases at F5664, and holds the closed cover through F5759. Six sampled 1080p preview frames at F5040/F5064 and F5544/F5604/F5663/F5664 show support, visible contact, the end position within frame and a closed book before the face hold. Full clips were reviewed as contact sheets: `/tmp/acakadul-sh028-ledger-review.mp4` (96 frames, 4 s) and `/tmp/acakadul-sh031-ledger-review.mp4` (216 frames, 9 s). Both decode as 1920×1080 H.264 at 24 fps with exact frame counts. Single-context PNG capture measured 17.47 and 16.84 fps respectively, so these are content-review previews and not performance passes. This is not a nine-sequence animatic or dining continuity sign-off.

`WARUNG_PAY` previously rendered as an empty insert in SH014.02 and SH036.01. Both now stage a planar cash handoff with the sender/receiver hands; the shared order uses a small stack and SH036 shows one coffee and one note. No amount or bank screen was invented. The 48-frame reviews are `/tmp/acakadul-sh014-payment-review-v2.mp4` and `/tmp/acakadul-sh036-payment-review.mp4`; the first shows the cash meeting the hands at table height.

## Gate results

- Visual renderer tests: 32/32 pass, including sedan views/door states, distance-driven SH001 wheel/road motion, S04 fan animation, payment states, SH028 ledger slide and SH031 ledger closure.
- Seven full-resolution benchmark windows: captured and encoded with Apple M4 Metal through Chromium/WebGL and FFmpeg VideoToolbox using eight bounded contexts; no software fallback. Parallel and one-context decoded frames matched exactly in the 48-frame comparison recorded at `parallel-context-parity.json`.
- Current-source warm runs reached 31.190–33.507 fps (mean 32.341). All 21 warm runs meet the 30 fps target. Six cold windows meet 30 fps; the group cold pass measured 29.643 fps. Across 28 passes, median wall time was 1.511 s and p95 was 2.234 s.
- All 28 encoded outputs passed H.264, 1920×1080, 24 fps and exact frame-count probes. During this sweep, minimum memory-pressure free percentage was 81%, swap stayed at 0 MiB, summed capture process-tree RSS peaked at 4787.3 MiB (includes shared resident pages), and Node RSS peaked at 318 MiB. Current-source single-context and eight-context group outputs have exact decoded-frame parity across all 48 frames. An RGBA async-readback group experiment decoded correctly but only reached 11.36–11.45 fps warm at eight contexts, so PNG remains the active transfer; this did not change output quality settings. Native GPU resource telemetry remains unavailable; owner acceptance of settings is pending.
- Complete shot-by-shot playback, motion continuity, audio mix, dialogue alignment and final MP4 quality gates: **NOT RUN**.
- Full render: **HOLD** pending owner authorization, owner acceptance of the measured settings and completion of remaining audio/visual quality gates.

Detailed timings and tool provenance are in `macos-m4-benchmark.json`.
