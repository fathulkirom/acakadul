# EP001 / SC01 — owner-uploaded Simon narration

Status: implemented as a **review candidate**, not final AV approval. No external TTS request or paid service was used.

## Source and rollback

- Parent: `a081bf18551d9882ad708e8e4d61d46f033d5a3c` (production/macos).
- Original `TIMELINE.json`, `audio/active-take-map.json`, cue/alternate MP3s, alignment, cost ledger and voice approvals remain untouched. Exact timeline and take-map copies are also stored under `backups/SC01-before-Simon/`. The old map retains the original audio paths; those are the recoverable archived audio assets.
- Runtime authority for SC01 is `SC01_TIMELINE.json` with `scene01.mjs`; the baseline timeline remains the archive/legacy cache catalogue. The renderer resolves replacement visual shots and off-screen cue from this revision; speech assembly replaces the SC01 range after calculating the original stem gain, so later speech PCM retains baseline scale. Caption export suppresses retired speech rather than inventing subtitles. The original 101-cue ledger is historical; effective speech is 92 retained cues plus one owner file.
- Exact upload at `audio/owner-uploads/Sonna_Simon.mp3`: 1,166,149 bytes, SHA-256 `25d52710477d6a9253b39784ce83696e888663ec98bd100fb57232e245d23549`. Original MPEG source is 44.1 kHz stereo. FFmpeg decodes to 1,396,332 mono samples at 48 kHz (29.09025 s); MP3 container duration 29.126531 s. Decoded mean -19.5 dBFS, peak -3.2 dBFS. No speed/pitch modification.

## Editorial timing

- SC01 remains F0–1080 (45s at 24 fps); SC02 begins F1080 exactly. F0–120: original towing establishment. F120–819: one continuous owner narration, first sample 240,000, exclusive last sample 1,636,332. Visual cuts are based on measured silence windows and provisional story beats, not confirmed phrase alignment. F819–1032: silent reaction/towing bridge; F1032–1080: coffee match cut to SC02. All nine obsolete SC01 speech clips are silent in the active output.
- Existing planar plates, props and cast reused; restrained tracking, push/pullback and existing gate/vehicle motion. No on-camera narrator lip-sync; no participant speaks during SC01. Keep original ambience bed/profile boundaries and foley; smooth duck ambience by 3 dB and foley by 6 dB during narration, retaining original gains outside the duck window. No music is added.
- Subtitle text for SC01 is withheld pending an owner-confirmed transcript/word timing. Earlier CTC and TTS provider approval do not prove the uploaded file's phrasing, identity mapping or pronunciation. Full episode HOLD, render authorization and later speech review remain unchanged.
- Old renders or speech-preview outputs must not be treated as current. Render fingerprint incorporates revision and loader. Audio preview rejects stale speech stems. Existing Mac render benchmarks are historical and are not a measurement of the revised scene.

## Validation completed in Linux workspace

- 51/51 tests pass: structural rendering, timeline, render plan, SC01 upload integrity/sample range, replacement isolation and coffee boundary. All 12,960 SVG frames are emitted/checked. Independent comparison of 11,880 later SVG frame strings (F1080–12959) against baseline source: byte-identical.
- Default timeline validator passes: 9 sequences, 136 updated subshots, 60 plates, 12,960 frames, 25,920,000 samples/channel; active speech 93.
- FFmpeg decodes source and parses the duck envelope successfully. Git blob hash of source matches local upload. No new TTS calls, no API billing.
- Full archived audio-cache validator and full integrated AV render were not executed in this workspace (no complete local checkout or Mac GPU). No claim about subjective timing, final mix loudness, timed subtitles, or final rendered video. On a full checkout use `npm test`, `npm run audio:speech-stems`, then `npm run audio:preview`; review SC01 against actual narration before enabling any production render. Reuse existing foley/ambience and cache, do not synthesize new TTS.
