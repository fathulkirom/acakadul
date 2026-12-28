# Ordered execution queue
Each unit records inputs, output paths, tests, status and commit. Resume first incomplete unit; never mark PASS without evidence.
| Unit | Work | Acceptance | Status / evidence |
|---|---|---|---|
| S00 | Audit inherited renderer and assets, environment | Actual paths and compatibility report | PASS — `AUDIT_CHECKPOINT.md`; inherited visual tests 38/38; WebGL2 D3D11 GPU smoke; NVENC fails, libx264 smoke passes |
| S01 | Import owner audio | Hash, raw preserved, measured samples | PASS — exact repository master, manifest SHA-256, FFprobe and complete FFmpeg decode recorded in `audio/SOURCE.md` |
| S02 | Align phrases and reversible audio edits | Reviewed cue map and edit list | PARTIAL — local Whisper draft and provisional scene anchors in `audio/alignment/ASR_LOCAL_DRAFT.md`; phrase boundaries/listening review and edit decisions pending |
| S03 | Resolve assets and portrait variants | Manifest complete, no missing dependencies | PENDING — runtime plate/asset resolution and portrait coverage not demonstrated |
| S04 | Block all scenes | Animatic with actual audio, no premature reveals | PENDING |
| S05 | Implement contact and acting | All shot actions reviewed | PENDING |
| S06 | Lighting, camera and sound | Continuity and intelligibility review | PENDING |
| S07 | Validate renderer and representative shot | Measured performance, decode pass | PENDING for Shorts — inherited renderer tests are not a Shorts representative-shot validation |
| S08 | Render remaining segments | Verified complete frame coverage | PENDING |
| S09 | Assemble final MP4 and QC | Full decode, frame/sample checks, visual/audio review | PENDING |
| S10 | Deliver and checkpoint | Final path, SHA256, manifest, commit, remaining blockers | PENDING |
Parallelize only independent units with bounded resources. Missing audio: continue S00/S03 inventory, HOLD timing-dependent tasks. No new paid services. Do not touch long-film queue.
