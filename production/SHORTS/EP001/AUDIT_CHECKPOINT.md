# EP001 Shorts — audit checkpoint

Checkpoint status at last validation: S00 PASS; S01 source integrity and decode PASS; S02–S05 partial; S06 pending; S07 technical representative shot PASS; S08–S10 pending. Do not treat the review animatic or representative sample as final delivery or completed final QC.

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

## Prototype blocking/render evidence

- Shorts-only implementation: `visual/shorts-renderer.mjs` (deterministic frame-index SVG, planar depth layers, frame-keyed gestures/reveals/camera) and resumable `visual/render-range.mjs`. A source-and-timeline hash plus output dimensions key the PNG cache outside Git; existing frames are reused only when PNG signature/dimensions match.
- `node --test production/SHORTS/EP001/visual/shorts-renderer.test.mjs`: 7 passed, 0 failed. Tests cover complete contiguous half-open coverage, deterministic 1080×1920 SVG at all shot edges, withheld ledger text before cues, ledger grip/page-turn state on presentation shots, and out-of-range rejection.
- A nine-scene 360×640 boundary contact sheet and 32-shot midpoint contact sheets were rendered and visually inspected. Blocking is structurally legible, but these are review aids; contact, motion, prop-scale/continuity and normal-speed review still need refinement.
- A full-coverage review animatic (external cache; filename `EP001-animatic-360x640.mp4`) was assembled from all 2,099 cue-driven frames and the untouched narration WAV. FFprobe: H.264, 360×640, `yuv420p`, 24 fps, 2,099 decoded frames; AAC 48 kHz stereo; duration 87.458333 s. FFmpeg full decode exited successfully. Size 2,569,489 bytes; SHA-256 `811d4abde6b6d43acdd7879c6815de807cb305ba460c5e415ed37663986234a1`. This is a low-resolution animatic, not the 1080×1920 delivery.
- Full-resolution renderer performance sample: 24/24 PNGs at 1080×1920 in 7.725 s (322 ms/frame mean). Renderer reported Chromium `161.0.8219.4`, WebGL2 `ANGLE (NVIDIA GeForce GTX 1660 SUPER ... Direct3D11)`. A 2,099-frame 360×640 sample completed in 141.655 s. NVENC remains unusable; final encoder setting is `libx264`.
- The animatic has original narration but no ambience or foley yet. No claim of human listening review, final loudness/true-peak compliance, full-resolution QC or final delivery.

## Updated review render

- Re-rendered all 2,099 current-source frames at 360×640 into the external cache `shorts-animatic-current/0dd7b8b7ce57db90b652` in 141.690 s on the same detected D3D11 WebGL renderer. Reassembled a review-only MP4 with the unchanged WAV, ambience at -32 dB and four candidate foley cues at -18 dB, all cue placements still provisional.
- Review MP4: `shorts-animatic-current/EP001-animatic-review-360x640.mp4`; 2,099 H.264 frames, 24 fps, yuv420p, AAC 48 kHz stereo, 87.458333 s, 2,868,756 bytes; SHA-256 `834bd12aa3ac37aa7f7e7be208f13c6311e30c1620a1e0ea058a7cf1db768322`. FFmpeg full decode exited successfully. Measured loudness: -16.2 LUFS integrated, -2.1 dBFS true peak (AAC decode measurement); no listening/intelligibility or ambience/foley audition claim.
- Owner confirmed the screenplay wording for the fake phone, coffee, gorengan debt reveal and final “pusing” phrase (see `audio/alignment/ASR_LOCAL_DRAFT.md`). Lexical discrepancies are resolved; cue times and shot cuts remain provisional because exact speech boundaries are not measured.
- Midpoint contact sheets for all 32 shots were rendered from this source. Visual inspection identified ledger scale/hand contact issues; authored grip overlays and scaled two-person final ledger are now in the renderer. Three representative ledger shots at 540×960 were re-rendered; visible hand-to-prop contact is present, but all-shot normal-speed motion/continuity review remains incomplete.
- A full-resolution 1080×1920 contact sheet of all 32 shot midpoints was rendered and inspected. The shot 17 reveal showed a page-turn overlay obscuring ledger text; page turning is now limited to the page-last setup, with a seven-test regression suite. Shots 17, 28 and 30 plus the final pair were re-rendered at 1080×1920; page-turn and contact checks pass by inspection. This is not a full-resolution all-frame review.
- Current-source S07 technical sample: frames 834–857 (24 consecutive 1080×1920 PNGs) rendered on WebGL2 D3D11 in 7.003 s; one-second H.264 `yuv420p` 24 fps + AAC 48 kHz stereo sample via `libx264` decoded fully. External file `shorts-s07-current/EP001-s07-shot17-1080-test.mp4`, 88,427 bytes, SHA-256 `0f7ab23ce818d1ae8663eaab16ea8066d76181cdf8906bec09cbefec2f6365aa`. S07 is a technical representative-shot pass, not whole-film QC.
- Latest 360×640 review after page/contact fixes: 2,099 current-source frames rendered in 141.505 s. MP4 `shorts-animatic-review-v2/EP001-animatic-review-360x640.mp4`, H.264/yuv420p 24 fps, 2,099 frames, AAC 48 kHz stereo, 87.458333 s, 2,854,527 bytes; full decode PASS; SHA-256 `808e8989b4bb8591b4de1e65aa8d5a1b6dc26c36ccee5d2f866930d3cef567c5`. Candidate mix measures -16.2 LUFS integrated and -2.1 dBFS decoded true peak. Owner has not auditioned ambience/foley or confirmed shot onsets; this remains a review animatic, not a sound approval or final render.

### Timing review still required before audio lock

The owner confirmed the screenplay wording for “pura-pura menelepon”, “setiap minum kopi”, “bukan utang kopi, utang gorengan”, and the final “pusing” phrase. See `audio/alignment/ASR_LOCAL_DRAFT.md`. Whisper’s overlapping ~3-second chunk timestamps remain unverified navigation hints, not measured phrase boundaries. Resolve cue entries at 24 fps against the WAV before locking cuts, effects or final render.
