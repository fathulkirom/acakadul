# Manual speech-alignment review queue

The local listening page is [EP001 audio review](../audio-review.html); it includes the active cues and side-by-side take comparisons.

These five cues were withheld from automatic lip-sync because the local CTC model scored them below the project threshold. The supplied word boundaries are review candidates only. Do not treat them as approved phoneme timings or add visemes until a person listens to the active take. No audio was altered for this guide.

## VO007 — Joko

- Text: “Wah, akhirnya.”
- Active take: [cues/VO007-Rizky.mp3](../cues/VO007-Rizky.mp3)
- Authored slot: samples [1008000, 1104000), frames [504, 552)
- CTC cue mean posterior: 0.4918; model alignment log score: -10.211
- Greedy IPA prediction: `waaxirɲ`
- Candidate speaking interval relative to slot: 0.141–1.655 s (1014783–1087456 absolute 48 kHz samples)
- Word candidates (slot-relative seconds / posterior):

  - Wah: 0.141–0.384 s; wah; posterior 0.446
  - akhirnya: 1.191–1.655 s; axirɲa; posterior 0.538

## VO035 — Warga 02

- Text: “Pak, besok mobilnya dipakai nggak? Mau jemput saudara di terminal.”
- Active take: [cues/VO035-Dewi.mp3](../cues/VO035-Dewi.mp3)
- Authored slot: samples [5904000, 6144000), frames [2952, 3072)
- CTC cue mean posterior: 0.48339; model alignment log score: -94.509
- Greedy IPA prediction: `abesqmobiljelipakaiŋɡamodʒimbutshaʊdarariterminal`
- Candidate speaking interval relative to slot: 0.081–3.181 s (5907866–6056691 absolute 48 kHz samples)
- Word candidates (slot-relative seconds / posterior):

  - Pak: 0.081–0.463 s; pak; posterior 0.455
  - besok: 0.483–0.685 s; bəsok; posterior 0.474
  - mobilnya: 0.725–0.987 s; mobilɲa; posterior 0.549
  - dipakai: 1.027–1.369 s; dipakai; posterior 0.653
  - nggak: 1.409–1.691 s; ŋɡak; posterior 0.496
  - Mau: 1.953–2.033 s; mau; posterior 0.343
  - jemput: 2.054–2.295 s; d͡ʑəmput; posterior 0.310
  - saudara: 2.315–2.597 s; saudara; posterior 0.488
  - di: 2.637–2.698 s; di; posterior 0.308
  - terminal: 2.758–3.181 s; tərminal; posterior 0.758

## VO090 — Rian

- Text: “Bisa jadi. Saya juga nggak tahu.”
- Active take: [cues/VO090-Rizky.mp3](../cues/VO090-Rizky.mp3)
- Authored slot: samples [16080000, 16224000), frames [8040, 8112)
- CTC cue mean posterior: 0.39262; model alignment log score: -66.732
- Greedy IPA prediction: `bisaɪdʒadiseɪdʒuɡʌndatauː`
- Candidate speaking interval relative to slot: 0.141–2.480 s (16086774–16199025 absolute 48 kHz samples)
- Word candidates (slot-relative seconds / posterior):

  - Bisa: 0.141–0.343 s; bisa; posterior 0.737
  - jadi: 0.444–0.726 s; d͡ʑadi; posterior 0.445
  - Saya: 1.593–1.754 s; saja; posterior 0.349
  - juga: 1.754–1.976 s; d͡ʑuɡa; posterior 0.369
  - nggak: 2.016–2.177 s; ŋɡak; posterior 0.184
  - tahu: 2.177–2.480 s; tahu; posterior 0.272

## VO093 — Warga 02

- Text: “Mobilnya bermasalah, ya?”
- Active take: [cues/VO093-Dewi.mp3](../cues/VO093-Dewi.mp3)
- Authored slot: samples [16608000, 16800000), frames [8304, 8400)
- CTC cue mean posterior: 0.37362; model alignment log score: -30.606
- Greedy IPA prediction: `mobiɲetrumasalahi`
- Candidate speaking interval relative to slot: 0.081–1.031 s (16611880–16657475 absolute 48 kHz samples)
- Word candidates (slot-relative seconds / posterior):

  - Mobilnya: 0.081–0.323 s; mobilɲa; posterior 0.428
  - bermasalah: 0.364–0.889 s; bərmasalah; posterior 0.677
  - ya: 0.930–1.031 s; ja; posterior 0.017

## VO098 — Rian VO

- Text: “Saya cuma lihat orang motret. Kok malah jadi bangkrut?”
- Active take: [cues/VO098-Rizky.mp3](../cues/VO098-Rizky.mp3)
- Authored slot: samples [17568000, 17856000), frames [8784, 8928)
- CTC cue mean posterior: 0.49678; model alignment log score: -82.311
- Greedy IPA prediction: `sejetʃumaliatormotratkomnadʒedibaŋkrut`
- Candidate speaking interval relative to slot: 0.141–3.254 s (17574749–17724196 absolute 48 kHz samples)
- Word candidates (slot-relative seconds / posterior):

  - Saya: 0.141–0.281 s; saja; posterior 0.379
  - cuma: 0.301–0.542 s; t͡ɕuma; posterior 0.474
  - lihat: 0.583–0.783 s; lihat; posterior 0.632
  - orang: 0.864–1.045 s; oraŋ; posterior 0.374
  - motret: 1.105–1.547 s; motrət; posterior 0.605
  - Kok: 2.109–2.230 s; kok; posterior 0.602
  - malah: 2.270–2.431 s; malah; posterior 0.343
  - jadi: 2.431–2.631 s; d͡ʑadi; posterior 0.279
  - bangkrut: 2.712–3.254 s; baŋkrut; posterior 0.783

## Review decision

For each cue, confirm the spoken words and whether the candidate boundaries match the audible speech. If uncertain, leave the cue manual-review-only. Do not spend additional TTS budget; the recorded estimate is already $0.49462 of the $0.50 cap.
