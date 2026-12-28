# Ordered execution queue
Each unit records inputs, output paths, tests, status and commit. Resume first incomplete unit; never mark PASS without evidence.
| Unit | Work | Acceptance |
|---|---|---|
| S00 | Audit inherited renderer and assets, environment | Actual paths and compatibility report |
| S01 | Import owner audio | Hash, raw preserved, measured samples |
| S02 | Align phrases and reversible audio edits | Reviewed cue map and edit list |
| S03 | Resolve assets and portrait variants | Manifest complete, no missing dependencies |
| S04 | Block all scenes | Animatic with actual audio, no premature reveals |
| S05 | Implement contact and acting | All shot actions reviewed |
| S06 | Lighting, camera and sound | Continuity and intelligibility review |
| S07 | Validate renderer and representative shot | Measured performance, decode pass |
| S08 | Render remaining segments | Verified complete frame coverage |
| S09 | Assemble final MP4 and QC | Full decode, frame/sample checks, visual/audio review |
| S10 | Deliver and checkpoint | Final path, SHA256, manifest, commit, remaining blockers |
Parallelize only independent units with bounded resources. Missing audio: continue S00/S03 inventory, HOLD timing-dependent tasks. No new paid services. Do not touch long-film queue.
