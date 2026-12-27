# macOS visual review checkpoint

Date: 2026-12-28 (Asia/Makassar)
Branch: `production/macos`

## Review scope

Reviewed representative 1920×1080 frames from all seven authorized benchmark windows at frame offset +12 (0.5 s): gate, group, face, parking cut, loaded tow, table lift/walk and pullback/fade. This is a frame sample, not a complete motion or editorial review.

The authored neighborhood plates, cast, wardrobes, props, four-person warung composition, gate/fence masks and group spacing read in the sampled frames. SH073 initially missed its explicit four-hand contact beat. The renderer now stages four visible table grip points from F12036, keeps the contacts on the shared table through lift and carry, and hides them before the authored grip frame. A refreshed 13-frame WebGL/VideoToolbox review shows both characters' hands meeting the table edge. The treatment remains planar SVG/2.5D.

## Gate results

- Visual renderer tests: 16/16 pass after the SH073 contact update.
- Seven full-resolution benchmark windows: captured and encoded with Apple M4 Metal through Chromium/WebGL and FFmpeg VideoToolbox; no software fallback.
- Warm throughput: 15.55–16.80 fps across windows, below the 30 fps target. Performance gate: **FAIL**.
- Peak system RAM and GPU resource telemetry: unavailable. Resource gate: **NOT ESTABLISHED**.
- Complete shot-by-shot playback, motion continuity, audio mix, dialogue alignment and final MP4 quality gates: **NOT RUN**.
- Full render: **HOLD** pending owner authorization and resolution of the unmet performance/resource gates.

Detailed timings and tool provenance are in `macos-m4-benchmark.json`.
