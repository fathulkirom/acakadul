# ACAKADUL EP001 — SC01 final QC

## Delivered scene

The local final is `/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-final.mp4`. It covers the complete SC01 range `[0,1080)` and ends at 45 seconds, preserving the SC02 boundary at frame 1080. The prior local visual render is retained at `/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-previous-visual-backup.mp4`.

The scene now uses a dedicated Remotion composition with code-authored SVG layers. The cut moves from the tow-wheel insert into the detailed neighborhood (power lines, laundry, plants, a parked motorcycle and staggered residents), Damar's landscaped house, car and automatic gate, an iuran ledger and sealed payment envelope, the RT's contact knock and Rian's averted gaze, neighborhood observation, a tighter Joko reaction and a warm coffee-counter insert. Camera drift and environmental/vehicle movement use frame-based interpolation. The screenplay, SC01 shot boundaries, owner narration, existing character identity and every scene after SC01 remain unchanged. No visible character lip movement is used for the off-screen narrator.

## Render and audio measurements

- Video: H.264, 1920×1080, 24 fps, 1,080 frames, 45.000 seconds.
- Audio: AAC stereo, 48 kHz, 45.000 seconds. The AAC stream is copied unchanged from the previously approved local final. Extracted audio SHA-256: `42d8645a7f073c17ed68fb2cff3ebb3949a6b3626186940f4a34a88750dc05c8`.
- Visual path: Remotion React composition → authored SVG 2.5D layers → Chromium → H.264 encoding. The final audio stream was remuxed without re-encoding.
- Output size: 11,760,300 bytes. Video SHA-256 is recorded in `SC01_FINAL_MANIFEST.json`.
- Additional cost: $0. No paid API request or TTS generation occurred.

## Checks performed

- `npm test` passed: 38 visual tests, 15 pipeline tests, timeline validator and audio asset validator.
- Timeline validation passed for the full episode. Existing 134 subshots, 144 cues, 60 plate references and 12,960 timeline frames remain valid.
- FFprobe confirmed H.264 1920×1080 at 24 fps with 1,080 frames, plus AAC stereo at 48 kHz; both streams are 45.000 seconds.
- Full FFmpeg decode completed without errors. Black-frame detection found no intervals.
- The rendered MP4 was spot-checked at seven SC01 moments: tow-wheel opening, neighborhood arrival, Damar/car, iuran, doorway, Joko reaction and coffee-counter ending.
- Owner audio source remains byte-identical. No speech speed, pitch, or words were changed; no TTS was generated.

## Review limit

The reauthored visual composition uses the existing stylized cast rig. Although the background depth, shot staging, camera motion and blocking are changed, the characters still read as stylized 2D artwork rather than naturalistic acting. No owner aesthetic sign-off is recorded. Other scenes remain unchanged; the full-episode queue is unaffected.

Source and technical details: `SC01_FINAL_MANIFEST.json`, `SC01_AUDIO_MASTER.json`, and `SC01_VISUAL_REDIRECT.md`.
