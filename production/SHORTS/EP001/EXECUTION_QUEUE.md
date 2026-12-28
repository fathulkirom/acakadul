# Ordered execution queue
Each unit records inputs, output paths, tests, status and commit. Resume first incomplete unit; never mark PASS without evidence.
| Unit | Work | Acceptance | Status / evidence |
|---|---|---|---|
| S00 | Audit inherited renderer and assets, environment | Actual paths and compatibility report | PASS — `AUDIT_CHECKPOINT.md`; inherited visual tests 38/38; WebGL2 D3D11 GPU smoke; NVENC fails, libx264 smoke passes |
| S01 | Import owner audio | Hash, raw preserved, measured samples | PASS — exact repository master, manifest SHA-256, FFprobe and complete FFmpeg decode recorded in `audio/SOURCE.md` |
| S02 | Align phrases and reversible audio edits | Reviewed cue map and edit list | PARTIAL — owner confirmed screenplay wording for flagged punchlines; ASR/sample-level cue boundaries and complete phrase map remain unverified; no edits |
| S03 | Resolve assets and portrait variants | Manifest complete, no missing dependencies | PARTIAL — existing procedural source and foley paths/hash verified; portrait SVG authored; actor/prop continuity review pending |
| S04 | Block all scenes | Animatic with actual audio, no premature reveals | PARTIAL — 32 blocks and full-span 360×640 review MP4 decoded; cue cuts remain provisional and reveal timing needs review |
| S05 | Implement contact and acting | All shot actions reviewed | PARTIAL — authored gestures/walk cycle and 32-shot midpoint review; ledger grip overlays implemented and checked on three representative frames; full motion/continuity review pending |
| S06 | Lighting, camera and sound | Continuity and intelligibility review | PENDING |
| S07 | Validate renderer and representative shot | Measured performance, decode pass | PENDING for Shorts — inherited renderer tests are not a Shorts representative-shot validation |
| S08 | Render remaining segments | Verified complete frame coverage | PENDING |
| S09 | Assemble final MP4 and QC | Full decode, frame/sample checks, visual/audio review | PENDING |
| S10 | Deliver and checkpoint | Final path, SHA256, manifest, commit, remaining blockers | PENDING |
Parallelize only independent units with bounded resources. Missing audio: continue S00/S03 inventory, HOLD timing-dependent tasks. No new paid services. Do not touch long-film queue.
