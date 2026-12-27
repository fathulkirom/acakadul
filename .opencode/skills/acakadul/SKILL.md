---
name: acakadul
description: Execute approved ACAKADUL cinematic 2.5D video and Indonesian audio production packages efficiently on macOS Apple Silicon.
---

# ACAKADUL production skill

## Authority
Read AGENTS.md first. HOLD is binding: loading this skill does not authorize implementation, rendering or synthesis. Work only on the owner-approved package. Never change story, model/provider, visual direction or spend money without permission. No merge to main.
Read the approved episode's PRODUCTION_SPEC.md active owner overrides and relevant TIMELINE.json subshots (currently production/EP001/); consult SCREENPLAY.md and SHOT_LIST.md only for relevant context. Report contradictions rather than silently choosing legacy 3D instructions.

## Global production rules
Produce a film, not an application. No unnecessary frameworks, documents or assets. Pure planar 2.5D using Three.js/WebGL/SVG/GLSL/FFmpeg; no volumetric 3D, Blender, Remotion or AI image/video generation. The active target is macOS Apple Silicon on Mac mini M4 16 GB; read `production/EP001/MACOS_ADAPTATION.md` for platform-specific capture, encoding, memory, storage and recovery rules. Current EP001 draft output 1080p 24 fps; Google WaveNet Indonesian audio, 48 kHz master. No paid calls, installation, benchmark, full render, publication or model/provider changes without applicable owner approval. Never treat loading this skill as approval.
Preserve story, character identity, continuity, exact approved frame/sample intervals and deterministic seeds. No silent quality reduction, unbounded retries, software GPU fallback or invented measurements. Report blockers and keep verified checkpoints. Do not merge main.

## Select references on demand
Paths below are relative to the directory containing this SKILL.md, not the working directory. Read only relevant sections of these files using the skill base directory; do not load all references automatically. They retain the detailed AC01–AC10 contracts.
| Task | Required reference |
|---|---|
| Geometry, plates, materials, character motion, lighting | references/visual.md (AC02–AC05) |
| Windows capture, encoding, GPU/CPU profiling | references/rendering.md (AC06–AC07) |
| Speech, lip sync, foley, mixing | references/audio.md (AC08) |
| Context selection, recovery, retries, cost | references/execution.md (AC09) |
| Acceptance, preview, release gates | references/verification.md (AC10) |

For an approved implementation package, read the relevant execution rules and acceptance gate sections before modifying source. Read additional technical sections only when dependencies require them. Use the current episode specification and timeline as task-specific authority; stop on unresolved conflicts. The references contain candidate settings, not measured results. Global HOLD and owner permissions always apply.

## Execution loop
Verify branch, worktree, approved task and checkpoint; inspect relevant source ranges; implement the smallest coherent change; run focused checks; review representative output; record evidence and next action. Reuse approved assets, valid test evidence and cached authorized audio. Preserve full regression requirements when shared dependencies change. After two unsuccessful corrective attempts on the same unresolved failure, candidate HOLD and report diagnosis. No session reset or configuration change without approval.
Report changed paths, PASS/FAIL/BLOCKED/NOT_RUN, measured usage when available and remaining blockers. Missing evidence is not PASS. Human artistic approval is separate from automated checks.

## Provenance
Original ACAKADUL instructions informed by public NVIDIA Labs Nanolize and Nano Code2Video research:
https://github.com/NVlabs/nanolize
https://github.com/nanolize/code2video-nano
This file does not vendor upstream code or claim NVIDIA endorsement. Before incorporating upstream code, verify its exact revision and applicable license, preserve required copyright/license/NOTICE and record modifications.
