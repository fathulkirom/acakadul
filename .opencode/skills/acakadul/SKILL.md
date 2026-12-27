---
name: acakadul
description: Execute approved ACAKADUL cinematic 2.5D video and Indonesian audio production packages efficiently on Windows.
---

# ACAKADUL production skill

## Authority
Read AGENTS.md first. HOLD is binding: loading this skill does not authorize implementation, rendering or synthesis. Work only on the owner-approved package. Never change story, model/provider, visual direction or spend money without permission. No merge to main.
Read the current production/EP001/PRODUCTION_SPEC.md active owner overrides and relevant TIMELINE.json subshots; consult SCREENPLAY.md and SHOT_LIST.md only for relevant context. Report contradictions rather than silently choosing legacy 3D instructions.

## Scope and economy
Produce a film, not an application. No database, orchestration framework, render farm, generic editor or unnecessary documents. Read only relevant source ranges and reuse existing approved assets and tests. Prefer clear small functions and shared data over repeated shot-specific code; do not minify or sacrifice artistic quality to reduce bytes. Do not rerun successful unchanged tests without a reason. Report actual token usage if available, never infer it from file size.

## Visual execution
Pure 2.5D planar SVG/meshes in Three.js/WebGL/GLSL; no volumetric 3D, Blender, Remotion or AI image/video generation. Author independent character views and stable identity, joint masks, grounded foot placement and single prop authority. Use calibrated plate projection, split occluders, bounded camera travel and consistent screen direction. Generate seeded multiscale textures once in rest coordinates; apply semantic wear masks, not uniform noise. Batch static geometry by material and depth; atlas with padding and mipmaps; preserve transparent ordering. Cache only needed GPU assets and release unused resources. Compute animation from absolute frame index; no wall-clock dependence or random per-frame regeneration. Linear-light compositing and one output color transform.

## Rendering
Windows, GTX 1660 Super 6 GB, system RAM 16 GB. Draft EP001: 1920x1080, 24 fps, 12960 frames, subject to measured audio lock. Candidate baseline Chromium/Playwright hardware WebGL, bounded double-buffer streaming to FFmpeg; compare ANGLE D3D11 and Vulkan only if supported. Compare libx264 and h264_nvenc at comparable visual quality. Verify actual GPU backend; reject silent software fallback. Consider PBO/fence readback only after profiling. Preserve frame order, orientation, color range and exact counts; respect backpressure. No unbounded retries. Render approved sequences separately with compatible output settings and verify joins. Keep preview and final artifacts outside Git unless explicitly requested.
Benchmark actual action windows including gang, walking/parking, dialogue, and table carry. Measure end-to-end fps, peak RAM/VRAM, readback and encoding time; candidate total VRAM <= 5 GiB and RAM <= 12 GiB, throughput 30 fps or higher, not proven. Do not lower quality silently. Full render requires owner approval.

## Audio
Google WaveNet Indonesian voice assignments pending audition. No paid calls or provider substitution without approval. Cache authorized synthesis, measure decoded samples, align dialogue and visemes to actual audio. 48 kHz master, 2000 samples per frame at 24 fps; half-open intervals. No invented phoneme timing or narrator lip sync. Separate narration, dialogue, ambience, foley and music. Original or properly licensed sound only. Do not truncate speech or force speed to fit; report retiming needs.

## Verification
Before optimization preserve approved baseline frames and motion clips. Check exact frame/sample counts, deterministic rerender, contact, occlusion, identity, texture stability, lip sync and continuity. Use contact sheets for initial review and normal-speed clips for motion; pixel metrics only for comparable unchanged visual intent. No claim of quality or performance without evidence. Stop on unresolved blockers; retain checkpoint and concise evidence. Report changed files, tests, measured results, limitations and next approved action.

## Provenance
Original ACAKADUL instructions informed by public NVIDIA Labs Nanolize and Nano Code2Video research:
https://github.com/NVlabs/nanolize
https://github.com/nanolize/code2video-nano
This file does not vendor upstream code or claim NVIDIA endorsement. Before incorporating upstream code, verify its exact revision and applicable license, preserve required copyright/license/NOTICE and record modifications.
