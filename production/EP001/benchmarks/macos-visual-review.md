# macOS visual review checkpoint

Date: 2026-12-28 (Asia/Makassar)
Branch: `production/macos`

## Review scope

Reviewed representative 1920×1080 frames from all seven authorized benchmark windows at frame offset +12 (0.5 s): gate, group, face, parking cut, loaded tow, table lift/walk and pullback/fade. This is a frame sample, not a complete motion or editorial review.

The authored neighborhood plates, cast, wardrobes, props, four-person warung composition, gate/fence masks and group spacing read in the sampled frames. SH073 initially missed its explicit four-hand contact beat. The renderer now stages four visible table grip points from F12036, keeps the contacts on the shared table through lift and carry, and hides them before the authored grip frame. A refreshed WebGL/VideoToolbox review shows both characters' hands meeting the table edge. The review also found a deep inward torso contour that read as a hole; it is now a connected waist silhouette and was checked in a refreshed group frame. The treatment remains planar SVG/2.5D.

## Gate results

- Visual renderer tests: 17/17 pass after the SH073 contact and torso-silhouette updates.
- Seven full-resolution benchmark windows: captured and encoded with Apple M4 Metal through Chromium/WebGL and FFmpeg VideoToolbox using eight bounded contexts; no software fallback. Parallel and one-context decoded frames matched exactly in the 48-frame comparison recorded at `parallel-context-parity.json`.
- All warm passes reached 31.166–33.554 fps. Performance gate: **PASS for warm runs**. The group cold pass measured 29.42 fps and remains recorded.
- All 28 encoded outputs passed H.264, 1920×1080, 24 fps and exact frame-count probes. During the full sweep, system memory-pressure free percentage stayed at or above 82%, swap stayed at 0 MiB, summed capture process-tree RSS peaked at 4864.5 MiB (includes shared resident pages), and Node RSS peaked at 307 MiB. Native GPU resource telemetry remains unavailable; owner acceptance of settings is pending.
- Complete shot-by-shot playback, motion continuity, audio mix, dialogue alignment and final MP4 quality gates: **NOT RUN**.
- Full render: **HOLD** pending owner authorization, owner acceptance of the measured settings and completion of remaining audio/visual quality gates.

Detailed timings and tool provenance are in `macos-m4-benchmark.json`.
