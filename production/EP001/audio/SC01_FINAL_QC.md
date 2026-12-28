# ACAKADUL EP001 — SC01 final QC

## Delivered scene

`SC01-final.mp4` was rendered locally at `/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-final.mp4`. It contains the complete SC01 frame range `[0,1080)` and ends at 45 seconds, preserving the SC02 start at frame 1080.

The owner-uploaded `Sonna_Simon.mp3` is the single continuous off-screen narration master. SC01 legacy speech IDs VO002, VO003, VO004, VO005, VO007, VO008, VO009, VO011 and VO012 are disabled at render time. Their source files, cue rows and the prior timeline are retained as backup. The original narration was not edited, time-stretched, pitch-shifted, truncated or regenerated.

The scene moves from the tow truck entering the alley to neighbors’ reactions, Pak Damar’s car and gate, the iuran detail, the RT doorway moment, the neighborhood observation and a coffee-glass match cut into SC02. Visual shot boundaries follow the seven detected phrase spans and measured pauses recorded in `SC01_AUDIO_MASTER.json`. The SC01 characters remain silent during off-screen narration.

## Render and audio measurements

- Video: H.264 High, 1920×1080, 24 fps, 1,080 frames, 45.000 seconds.
- Audio: AAC LC, 48 kHz stereo, 192 kb/s, 45.000 seconds.
- Video path: code-authored SVG layers → Chromium / Three.js WebGL on Apple M4 Metal → FFmpeg VideoToolbox.
- Render time: 436.59 seconds for the 1,080-frame visual pass (2.47 fps); peak Node RSS 2,229 MiB.
- Final mix EBU R128: −16.7 LUFS integrated, 14.1 LU loudness range, −2.8 dBFS true peak.
- Narrative gain and timing were left unchanged. The available street ambience is mixed beneath it at +14 dB with 250 ms fades at scene edges. No music or unsynchronized foley was added.
- Additional cost: $0. No paid API request or TTS generation occurred.

## Checks performed

- Full project regression: `npm test` passed (38 visual tests, 15 pipeline tests, timeline validator and audio asset validator).
- Timeline validator passed; all 134 subshots, 144 cues, 101 archived speech records, 93 active speech records after retiring nine SC01 cues, 60 plate references and all 12,960 timeline frames remain structurally valid.
- SC02 onward deep comparison passed for sequence records, subshots and cues. Existing speech assets were unchanged.
- Scene-specific regression confirms SC01 speech suppression, a silent-mouth narration policy, the door knock gesture and separated Rian / RT blocking.
- FFprobe confirms the required streams and exact frame/duration counts. Full FFmpeg decode completed without errors; black-frame detection reported no intervals.
- Reviewed the rendered contact sheet and full-resolution frames for the tow-wheel opening, neighbor / vehicle composition, RT doorway beat and coffee-glass ending. The corrected doorway shot places RT at the door and Rian apart, looking away.
- Source audio analysis used local MLX Whisper word timings (78 words), phrase timing, six internal pauses plus the natural tail, and measured source / final loudness. Context-based spelling normalization is documented as a draft; the recording remains authoritative.

## Remaining scope limits

Remotion is not installed in this workspace. The existing tested SVG / Three.js / Chromium / VideoToolbox pipeline was used; no additional package was needed. No dedicated tow-engine foley was present among usable SC01 assets, so the final uses the street ambience bed only. This report records technical and visual spot checks; no separate owner listening sign-off is recorded. Other EP001 scenes remain untouched, and the full-episode queue remains held.

Manifest and source timing details: `SC01_FINAL_MANIFEST.json` and `SC01_AUDIO_MASTER.json`.
