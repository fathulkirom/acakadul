# EP001 Shorts — audit checkpoint

Checkpoint status: S00 PASS; S01 source integrity and decode PASS. Phrase alignment and all downstream production units remain open. This checkpoint is not a render or final-QC claim.

## Repository and scope

- Branch: `production/shorts`
- At audit: `HEAD` and fetched `origin/production/shorts` both `7cd077b172563b2fed69a0084ee6fec3c2f55592`.
- Active package: `production/SHORTS/EP001`.
- Inherited renderer inspected read-only: `production/EP001/visual/render-frame.mjs`. No inherited long-film queue or render was run.
- A pre-existing untracked root `opencode.json` was observed and left untouched.

## S00 — machine and renderer evidence

- OS: Windows 10 Pro; Node `v26.15.1`; FFmpeg `9.0.1`.
- Memory: 16,718,088 KiB total, 11,216,416 KiB free at measurement. C: had 83,024,216,064 bytes free.
- Display adapter: NVIDIA GeForce GTX 1660 SUPER, driver `32.0.15.5585`.
- Playwright Chromium `161.0.8219.4`: default headless WebGL2 selected SwiftShader. Explicit `--use-gl=angle --use-angle=d3d11 --enable-webgl --ignore-gpu-blocklist` selected `ANGLE (NVIDIA, NVIDIA GeForce GTX 1660 SUPER ... Direct3D11)`. Use the explicit path and repeat a real render test before relying on GPU.
- `node --test production/EP001/visual/render-frame.test.mjs`: 38 passed, 0 failed. This is inherited-renderer evidence only, not a Shorts render test.
- FFmpeg advertises `h264_nvenc`; encoder smoke failed before producing frames: installed driver supports NVENC API 12.2 but the FFmpeg build requires 13.1 (driver 610.00+). No driver change attempted.
- `libx264` 12-frame, 24 fps H.264 smoke succeeded; FFprobe confirmed H.264, `yuv420p`, and 24/1 fps.
- The inherited repository provides procedural SVG renderer source, Three.js and Playwright. No resolved inherited image/plate path or Shorts runtime asset is evidenced yet; shot-list plate IDs are references, not files. Build the Shorts package against verified source or author the missing planar assets; do not represent the long-film storyline as Shorts coverage.

## S01 — narration source integrity

- `production/SHORTS/EP001/audio/Sonna_Dakocan.wav` is already tracked in the repository; no copy or modification was made.
- Bytes: 4,197,164; PCM signed 16-bit little-endian, mono, 24,000 Hz; 2,098,560 samples; 87.440 seconds.
- SHA-256: `df09d5e4815a25ae2d365d10ff07e5dc79984aee51949d22e00ea1a0246455d2`.
- Git blob SHA-1 matches `audio/SOURCE.md`; FFprobe metadata matches and a complete FFmpeg decode exited successfully.
- Measured whole-file loudness scan: mean `-17.5 dB`, peak `-0.4 dB` (FFmpeg `volumedetect`; not LUFS/true-peak compliance).
- FFmpeg `silencedetect` at `-38 dB`, minimum 0.18 s, reports candidate pauses. These are not speech recognition or verified phrase boundaries; no edits were applied. The WAV remains the untouched authority.
- No local Python ASR package/model was found (`faster_whisper`, `whisper`, `vosk`, `torch`, `transformers`, and `speech_recognition` absent). The installed FFmpeg does include its local whisper.cpp filter. A multilingual `large-v3-turbo` model was cached outside Git and used offline; its SHA-256, method, raw segment transcript and provisional anchors are documented in `audio/alignment/ASR_LOCAL_DRAFT.md`.
- The ASR draft follows the screenplay in broad outline but has material recognition differences and chunk-level (~3-second, overlapping) timestamps. It is not an exact transcript or word alignment. No claim of listening review, owner-verbatim confirmation, or final cue timing; no audio edits were applied.

## Resume

Continue S02 by listening/reviewing the mismatches and phrase boundaries against the actual recording. Treat ASR/silence timings as provisional; preserve original samples and retain source/sample-index evidence for any reversible edit. S03 must resolve asset paths and portrait framing before scene blocking. Hardware encoding currently falls back to `libx264`.
