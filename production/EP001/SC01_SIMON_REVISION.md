# EP001 / SC01 — final owner-uploaded narration cut

Status: SC01 final MP4 rendered and validated locally. The remaining full-episode queue stays held. No external TTS request or paid service was used.

## Source and rollback

- Integrated branch source: `production/macos`, starting from owner revision `bbaebb6e5075722ec50204d7063823c7d053ab74`.
- Exact upload: `audio/owner-uploads/Sonna_Simon.mp3`, 1,166,149 bytes, SHA-256 `25d52710477d6a9253b39784ce83696e888663ec98bd100fb57232e245d23549`. The MP3 is 44.1 kHz stereo and its container duration is 29.126531 s. FFmpeg’s gapless 48 kHz mono decode is 1,396,332 samples (29.09025 s).
- Runtime SC01 shot and narration authority is `SC01_TIMELINE.json` through `scene01.mjs`. `TIMELINE.json` mirrors the revised SC01 shot coverage and records the owner-upload override. The old 101-cue source ledger and full pre-Simon timeline are retained under `backups/SC01-before-Simon/`; nine retired SC01 speech cues are not active.
- Local MLX Whisper analysis records 78 word time intervals and seven phrase spans. Spelling changes (`Pak Damar`, `iuran`, `ditagih`, `mengetuk`, `nggak`) are context-normalized ASR drafts; the supplied recording remains authoritative. No subtitles were invented and no voice processing was applied.

## Final timing and visual direction

SC01 remains F0–1080 (45 seconds at 24 fps); SC02 starts at F1080. Narration begins at sample 0 and the source is used at natural speed through its decoded end. The visual order follows its phrases and pauses: tow-wheel / alley opening, neighbors, Pak Damar’s sedan and gate, the iuran detail, an RT knock at the doorway with Rian looking away, neighborhood observations, a restrained tow-truck stop, Joko’s reaction, and a coffee-glass match cut at F1032 into SC02. SC01 mouths remain at rest because this is off-screen narration.

The mix uses the supplied voice unchanged plus the available street ambience bed at +14 dB, with 250 ms scene-edge fades. No music or non-matching foley was added. The final mix measures −16.7 LUFS integrated, 14.1 LU LRA and −2.8 dBFS true peak.

## Render and validation

- Final MP4 (local only): `/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-final.mp4`, 74,509,295 bytes, SHA-256 `3ac1e7f986331997dca288cbd23100cebf09e219050377cd7bf0990fdcaa15de`.
- H.264 High 1920×1080 at 24 fps, 1,080 frames and 45.000 seconds; AAC LC 48 kHz stereo at 192 kb/s.
- Code-authored SVG layers rendered through Chromium / Three.js WebGL on the Apple M4 Metal renderer, encoded by FFmpeg VideoToolbox. The 1,080-frame pass took 436.59 seconds (2.47 fps); peak Node RSS was 2,229 MiB.
- `npm test` passed: 38 visual tests, 15 pipeline tests, timeline validation and audio validation. Exact source PCM sample count and all later-scene parity checks passed. Full decode had no errors; black-frame detection reported no intervals. The contact sheet and full-resolution opening, doorway, vehicle and ending frames were reviewed.
- Extra cost: $0. Remotion was not installed, so the existing tested SVG / Three.js / Chromium / FFmpeg path was used. No new production dependencies were installed during the final render.

No separate owner listening sign-off is recorded. Other EP001 scenes and their audio remain unchanged; the full-episode queue remains held.
