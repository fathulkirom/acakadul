# Ordered execution queue
Each unit records inputs, output paths, tests, status and commit. Resume first incomplete unit; never mark PASS without evidence.
| Unit | Work | Acceptance | Status / evidence |
|---|---|---|---|
| S00 | Audit inherited renderer and assets, environment | Actual paths and compatibility report | PASS — `AUDIT_CHECKPOINT.md`; inherited visual tests 38/38; WebGL2 D3D11 GPU smoke; NVENC fails, libx264 smoke passes |
| S01 | Import owner audio | Hash, raw preserved, measured samples | PASS — exact repository master, manifest SHA-256, FFprobe and complete FFmpeg decode recorded in `audio/SOURCE.md` |
| S02 | Align phrases and reversible audio edits | Reviewed cue map and edit list | PARTIAL — owner confirmed screenplay wording for flagged punchlines; ASR/sample-level cue boundaries and complete phrase map remain unverified; no edits |
| S03 | Resolve assets and portrait variants | Manifest complete, no missing dependencies | PARTIAL — existing procedural source and foley paths/hash verified; portrait SVG authored; actor/prop continuity review pending |
| S04 | Block all scenes | Animatic with actual audio, no premature reveals | PARTIAL — latest 32-block review MP4 fully decoded; owner wording confirmed, exact cue cuts and all reveal timing remain provisional |
| S05 | Implement contact and acting | All shot actions reviewed | PARTIAL — authored gestures/walk cycle; all 32 full-resolution midpoints reviewed; ledger grip/page-turn defects fixed with tests; all-shot normal-speed review pending |
| S06 | Lighting, camera and sound | Continuity and intelligibility review | PARTIAL — camera/light authored; ambience/foley mix candidate measured but not auditioned by owner; sound placement provisional |
| S07 | Validate renderer and representative shot | Measured performance, decode pass | PASS (representative technical test only) — 24 current-source frames at 1080×1920 rendered on WebGL2 D3D11 in 7.003 s, encoded H.264/AAC via libx264 and fully decoded; evidence in `AUDIT_CHECKPOINT.md` |
| S08 | Render remaining segments | Verified complete frame coverage | PENDING |
| S09 | Assemble final MP4 and QC | Full decode, frame/sample checks, visual/audio review | PENDING |
| S10 | Deliver and checkpoint | Final path, SHA256, manifest, commit, remaining blockers | PENDING |
Parallelize only independent units with bounded resources. Missing audio: continue S00/S03 inventory, HOLD timing-dependent tasks. No new paid services. Do not touch long-film queue.
