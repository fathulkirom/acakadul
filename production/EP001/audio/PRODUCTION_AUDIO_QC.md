# EP001 speech production checkpoint

## Completed

- The owner-approved voice map is recorded in `voice-map.json`; Rian narration and dialogue both use Rizky.
- The 33-file audition matrix and SHA-256 manifest are in `voice-auditions/`.
- All 101 timeline speech cues were synthesized from the exact timeline text. The shared output and SHA-256 manifest are in `cues/`. Every file decoded as 48 kHz mono MP3, and the manifest stores the decoded PCM sample count plus the authored half-open sample interval.
- All 101 hashes and decoded sample counts were rechecked after synthesis. Audio payload size is 5,167,488 bytes.
- The first full-cue pass had 18 over-slot takes. One natural, slightly brisk alternate was generated for each, without text edits, time stretching or trimming. Eight fit. Ten cues still overran, so a second concise natural take was generated for those ten; two more fit. Ten cue IDs now have fitting alternates and eight remain over slot. Alternate MP3s and request provenance are in `alternate-takes/`.
- Estimated cumulative cost is $0.48620: $0.00522 initial audition, $0.12396 matrix, $0.23474 full-cue requests, $0.09908 first alternates and $0.02320 concise alternates. This is an estimate at the recorded $20/M character rate, not provider-reported billing. The owner cap is $0.50.

## Remaining duration conflicts

| Cue | Identity / voice | Slot | Original | Alternate | Alternate result |
| --- | --- | ---: | ---: | ---: | --- |
| VO033 | Damar / Rizky | 2.000s | 3.192s | 2.544s (concise) | over by 0.544s |
| VO045 | Damar / Rizky | 3.000s | 4.032s | 3.336s (concise) | over by 0.336s |
| VO051 | Damar / Rizky | 3.000s | 3.648s | 3.120s (concise) | over by 0.120s |
| VO068 | Damar / Rizky | 3.000s | 3.984s | 3.024s (concise) | over by 0.024s |
| VO078 | Rian / Rizky | 3.000s | 3.168s | 3.072s (concise) | over by 0.072s |
| VO111 | Damar / Rizky | 5.000s | 6.144s | 5.376s (concise) | over by 0.376s |
| VO113 | Damar / Rizky | 3.000s | 3.744s | 3.240s (concise) | over by 0.240s |
| VO136 | Damar / Rizky | 2.000s | 3.120s | 2.544s (concise) | over by 0.544s |

Ten fitting alternates are VO007 (1.632/2s), VO018 (2.808/3s), VO025 (2.952/3s), VO036 (2.832/3s), VO072 (2.664/3s), VO090 (2.712/3s), VO094 (2.928/4s), VO109 (2.976/3s), VO127 (2.040/3s), and VO129 (1.728/2s). Alternate duration is decoded PCM sample count divided by 48,000; the table rounds to milliseconds. No leading/trailing silence over 20ms at -45dB was detected in the eight residual cue variants checked; they cannot be brought into slot by trimming verified silence.

## Open gates

- No cue text, sample interval or story timestamp was changed. The eight remaining overflows are not truncated or mechanically sped up. They must be resolved under the timeline's P06.05/G03 rule before audio lock.
- P06.04 phoneme alignment is NOT_RUN. MP3 duration measurement is not word/phoneme alignment.
- The voice map was owner-approved; this does not replace human review of exact take pronunciation and performance. Alternate takes are pending take selection.
- No ambience, foley, music, stem mix, loudness/true-peak pass, subtitle timing, or final stereo master exists. No preview, benchmark, video render or final MP4 was produced.
