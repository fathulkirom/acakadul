# EP001 speech production checkpoint

## Completed

- The owner-approved voice map is recorded in `voice-map.json`; Rian narration and dialogue both use Rizky.
- The 33-file audition matrix and SHA-256 manifest are in `voice-auditions/`.
- All 101 timeline speech cues were synthesized from the exact timeline text. The shared output and SHA-256 manifest are in `cues/`. Every file decoded as 48 kHz mono MP3, and the manifest stores the decoded PCM sample count plus the authored half-open sample interval.
- All 101 hashes and decoded sample counts were rechecked after synthesis. Audio payload size is 5,167,488 bytes.
- All 31 alternate files (18 brisk, 10 concise and 3 no-pause) passed SHA-256, format and decoded-sample-count rechecks.
- `npm run audio:validate` now performs a reproducible local gate over the primary, alternate and audition manifests. Latest result: PASS for all 165 files, with sequential FFmpeg decode to PCM, 48 kHz mono checks, SHA-256 and byte-count checks, primary voice-map checks, timeline slot checks and duration-status checks. This is technical file integrity only; it does not establish pronunciation/performance quality or phoneme alignment.
- The first full-cue pass had 18 over-slot takes. One natural, slightly brisk alternate was generated for each, without text edits, time stretching or trimming. Eight fit. Ten cues still overran, so a second concise natural take was generated for those ten; two more fit. A third no-pause variant was tried for the three remaining cues whose next speech starts at the current slot end; none fit, and those takes were longer. Ten cue IDs now have fitting alternates and eight remain over slot. Alternate MP3s and request provenance are in `alternate-takes/`.
- Estimated cumulative cost is $0.49462: $0.00522 initial audition, $0.12396 matrix, $0.23474 full-cue requests, $0.09908 brisk alternates, $0.02320 concise alternates and $0.00842 no-pause variants. This is an estimate at the recorded $20/M character rate, not provider-reported billing. The owner cap is $0.50; the estimate leaves $0.00538.
- `cost-ledger.json` reconciles the prior local audition with the three committed manifest totals and records the $0.50 cap. `npm run audio:validate` checks that reconciliation and fails if the cumulative estimate exceeds the cap. This ledger does not verify provider billing.

## Speech-only stem checkpoint

- `npm run audio:speech-stems` validates all active-take SHA-256 hashes and decoded sample counts, places each take at `actual_start_sample`, and writes separate narrator and dialogue stems. It retains every decoded sample; no trims, time stretching, or TTS calls occur.
- Current verified outputs are `/tmp/acakadul-dialogue-stems/narrator-48k-stereo.wav` and `/tmp/acakadul-dialogue-stems/dialogue-48k-stereo.wav`. Both are PCM 24-bit, 48 kHz stereo, exactly 25,920,000 samples/channel (540 seconds). `ffprobe` verified format and exact duration. Peak levels are -2.406 dBFS narrator and -2.443 dBFS dialogue, with no clipping; these are not final-mix loudness results.
- The output checksum checkpoint is tracked at `speech-stems.checkpoint.json`; it records the source commit/hash, exact output hashes, sizes, sample counts, and probe results. Foley, ambience, music, final mix and listening acceptance remain incomplete.
- Ten existing same-text alternates were re-aligned locally against their active primaries without API calls. Each alternate's candidate speech end falls before its slot end; VO025 and VO094's active primary speech candidates overlap the following speaker by 57 ms and 926 ms. The comparison and word-level evidence are in `alignment/ep001-fitting-alternates-v1.json` and `alignment/alternate-take-fit-review.md`. Active takes remain unchanged pending human performance review; VO090 remains low confidence.
- `npm run audio:alternate-auditions` builds 10 full-length A/B WAVs outside Git at `~/Documents/acakadul-macos/audio-review/`. Each comparison is current take, 0.5 seconds of silence, then the same-text alternate, with exact source and output hashes. No performance selection is implied.
- `npm run subtitles:draft` exports 101 line captions from active-take CTC intervals and preserves all authored text. Its QC checkpoint lists five manual-review cues and two measured overlaps (VO025/VO026 56.75 ms; VO094/VO095 925.958 ms). The SRT at `/tmp/acakadul-ep001-captions-draft.srt` is explicitly not publishable until take selection and overlap review; the tracked audit is `../subtitles/captions-draft-qc.json`.

## Remaining duration conflicts

| Cue | Identity / voice | Slot | Original | Alternate | Alternate result |
| --- | --- | ---: | ---: | ---: | --- |
| VO033 | Damar / Rizky | 2.042s | 3.192s | 2.544s (concise) | decoded file over by 0.502s / 12 frames; aligned final phone 0.039s after former slot |
| VO045 | Damar / Rizky | 3.000s | 4.032s | 3.336s (concise) | over by 0.336s / 9 frames |
| VO051 | Damar / Rizky | 3.000s | 3.648s | 3.120s (concise) | over by 0.120s / 3 frames |
| VO068 | Damar / Rizky | 3.000s | 3.984s | 3.024s (concise) | over by 0.024s / 1 frame |
| VO078 | Rian / Rizky | 3.000s | 3.168s | 3.072s (brisk) | over by 0.072s / 2 frames; next speech begins at slot end |
| VO111 | Damar / Rizky | 5.000s | 6.144s | 5.112s (brisk) | over by 0.112s / 3 frames; next speech begins at slot end |
| VO113 | Damar / Rizky | 3.000s | 3.744s | 3.240s (concise) | over by 0.240s / 6 frames |
| VO136 | Damar / Rizky | 2.000s | 3.120s | 2.448s (brisk) | over by 0.448s / 11 frames; next speech begins at slot end |

Ten fitting alternates are VO007 (1.632/2s), VO018 (2.808/3s), VO025 (2.952/3s), VO036 (2.832/3s), VO072 (2.664/3s), VO090 (2.712/3s), VO094 (2.928/4s), VO109 (2.976/3s), VO127 (2.040/3s), and VO129 (1.728/2s). Alternate duration is decoded PCM sample count divided by 48,000; the table rounds to milliseconds and uses the shortest decoded take currently available for each unresolved cue. For VO033/045/051/068/113, the next speech cue starts 3/7/4/4/3 seconds after the authored slot, respectively; visual shot/event timing still needs review before any spill is approved. VO078/111/136 are contiguous with the next speech slot. No audio has been truncated or time-stretched. VO033 speech slot was extended one frame after CTC alignment; the adjacent non-speech cue was shifted one frame. No leading/trailing silence over 20ms at -45dB was detected in residual variants checked. The third no-pause takes were longer than the second take: VO078 3.384/3s (vs 3.072s), VO111 6.168/5s (vs 5.376s), and VO136 2.904/2s (vs 2.544s).

## Open gates

- No cue text, sample interval or story timestamp was changed. The eight decoded candidate files remain longer than their original sample slots; CTC alignment places seven utterances inside their current slots and VO033 39ms past the former end. Active files remain whole and are not mechanically sped up. Five cue alignments still require manual review under P06.04 before audio lock. The remaining estimated TTS cap is $0.00538; no more alternate requests can be made within a conservative reserve.
- P06.04 phoneme alignment is NOT_RUN. MP3 duration measurement is not word/phoneme alignment.
- The voice map was owner-approved; this does not replace human review of exact take pronunciation and performance. Alternate takes are pending take selection.
- No ambience, foley, music, final stem mix, loudness/true-peak pass, subtitle lock, or final stereo master exists. Approved visual previews and seven-window benchmarks have been produced, but no full episode render or final MP4 exists.

## Procedural foley candidates

- `foley/manifest.json` maps all twelve provisional timeline events to deterministic, code-authored recipes. No external service, package download, paid API or licensed recording is used. Each cue is generated as mono 48 kHz PCM24 and placed at its event's existing absolute sample during later assembly; story timestamps are unchanged.
- Generate the audition assets with `npm run audio:foley`. The twelve small source WAVs live in version-controlled `foley/assets/`, so Mac and Windows consume the exact same bytes. `foley-review.html` is committed alongside the source manifest and checksum checkpoint.
- Assemble all twelve clips at their unchanged absolute sample positions with `npm run audio:foley-stem`. The current external candidate stem is mono PCM24, 48 kHz, exactly 25,920,000 samples (540 s), peak -11.975 dBFS, and its repeated assembly hash matches. The engine streams one second at a time and fails on clipping; this is not a stereo mix or final audio master.
- Verification: all twelve events match the authoritative timeline frame/sample pairs; FFprobe confirms codec, channel count, rate and exact duration; two independent generations produced identical SHA-256 values; Chromium review UI persists choices and exports twelve noncolliding cue IDs. Generation spend was $0.
- These are not approved final Foley. Owner listening, shot/contact sync, optional-cue relevance (payment and camera shutters), mix-level audition and sound-quality acceptance remain open. Ambience and music are not generated; music remains under the separately requested spend approval. P09.01 is in progress and P09.02/P09.03 remain not run.

## Procedural ambience candidate

- `npm run audio:ambience` derives an ambience bed from all active timeline plate intervals. It fails closed for an unmapped plate, transitions between five environment profiles over 500 ms, and preserves a quiet continuous room tone through the dining scene. It contains no music, intelligible speech, broadcast or external sample.
- The canonical source is `ambience/ambience-48k-mono.flac`, a lossless mono FLAC decoded as PCM24, 48 kHz, exactly 25,920,000 samples (540 s). The 134 plate intervals resolve into 25 contiguous environment regions; S01/S06/S07 share the street profile as specified. Repeat generation has the same SHA-256; 310 samples quantize to exact zero but the longest zero run is one sample, so there is no digital mute gap. Candidate peak is -35.388 dBFS and RMS -48.508 dBFS, about 21.1 dB below the measured dialogue-stem mean of -27.4 dBFS; final mix automation still needs listening.
- `ambience/ambience-review.html` plays the shared asset and exports one owner review record. The candidate has not passed listening, spatial/shot review, or final mix approval. Music remains absent pending the separately requested additional spend authorization.

## Audio-only owner preview

- `npm run audio:preview` assembles the current narrator, dialogue, foley and ambience stems into an exact 540-second stereo PCM24 review preview outside Git at `~/Documents/acakadul-macos/audio-preview/EP001/EP001-audio-preview-no-music.wav`.
- The current preview checks out at 48 kHz stereo and exactly 25,920,000 samples per channel. Preview gains are narration/dialogue -4 dB, foley -6 dB, ambience 0 dB, with a -1 dBFS sample limiter; measured sample peak is -5.4 dBFS and mean volume -28.8 dBFS. No final loudness target is claimed.
- The local review page is `~/Documents/acakadul-macos/audio-preview/EP001/audio-preview-review.html`; it exports one review JSON tied to the preview SHA-256. The tracked `audio-preview-checkpoint.json` records the same source hashes and exact ffprobe output.
- An FFmpeg `ebur128=peak=true` pass on this exact preview checksum measured -23.3 LUFS integrated, 15.6 LU LRA and -5.3 dBFS true peak. The measurement and tool provenance are recorded in `preview-loudness-analysis.json`; no normalization was applied. This is preview-only data, not a final loudness result.
- This is an owner review artifact only. It contains no music, uses speech takes pending review, and retains the known VO025/VO026 and VO094/VO095 timing overlaps. P09.02 remains in progress. P09.03 now has a preview measurement but remains in progress until final-master measurement and owner listening on headphones, speakers and mono.
