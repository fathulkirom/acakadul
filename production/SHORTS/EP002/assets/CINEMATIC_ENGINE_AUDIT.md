# EP002 Cinematic Production Engine audit

Audit date: 2026-12-28. Spec: `architecture/cinematic-engine/docs/CINEMATIC_ENGINE_MASTER_PLAN.md` at the fetched `architecture/cinematic-engine` branch. That document calls itself a proposed architecture; this report distinguishes implemented source from planned catalog items.

## Authority and target

The current project instructions set the Shorts visual target to pure planar 2.5D: authored SVG/code layers, parallax and skeletal 2D deformation. They disallow volumetric 3D and hybrid 3D assets. Therefore the earlier EP002 Blender/GLB blockout is historical and incompatible with this current target; it must not be used as a runtime asset. It remains an independently downloadable archive for reference only. EP001's story, timeline and narration are also not EP002 source material.

## Repository evidence

| Area | Verified implementation | Limits for EP002 |
|---|---|---|
| Runtime | Root `package.json` pins Playwright 1.66.1 and Three.js 0.188.0 | Three.js is installed, but the Shorts renderer inspected here uses deterministic inline SVG; there is no reusable `engine/` package or engine CLI |
| Frame/scene output | `production/SHORTS/EP001/visual/shorts-renderer.mjs` exports 1080x1920, 24fps state and SVG generation for frame indexes | Single EP001 story module imports the provisional EP001 cue timeline; story, art and timing are coupled |
| Characters | Inline vector actor silhouettes, a small named cast, formula-driven walk/breath/blink, handful of poses and expressions | No general actor rig, IK, retargeting, gaze solver, hand/foot locks, persistent pose/state machine or automated contact solver |
| Environment and assets | Inline SVG vector sets with `data-depth` layers; simple authored props, shapes, shadows and texture marks | No independent reusable asset library or manifest resolver; plate IDs in shot list are references rather than files |
| Camera and direction | Per-shot scale/pan transforms and manually authored compositions | No lens/focus model, generalized camera rig, collision handling, continuity validator or shot compiler |
| Lighting/materials | SVG fills, gradients, strokes, opacity and soft-shadow filter | No PBR, HDRI/IBL, probes, lightmap/GI, render passes or material system; most catalog lighting features are unnecessary for pure 2.5D |
| Timeline | EP001 JSON draft provides 32 contiguous half-open frame intervals and provisional ASR anchors | It is explicitly provisional and EP001-specific; no EP002 source timeline exists |
| Rendering/cache | `visual/render-range.mjs` renders deterministic SVG frames in Playwright/Chromium and verifies PNG dimensions; cache key covers renderer source, timeline source and dimensions | Cache key does not include a generic resolved-asset graph or renderer/runtime compatibility fingerprint; per-range launch has startup overhead |
| Audio | EP001 source WAV, draft alignment, ambience and foley assets are tracked in its own folders | No EP002 narration, approved cue map, sound design or final master. EP001 voice cannot be reused as EP002 speech |
| QC | Seven Shorts renderer tests pass in this environment (2026-12-28); production checkpoint documents earlier Windows/WebGL2 and FFmpeg/libx264 samples | No EP002 timeline tests, final-resolution EP002 render, full decode, audio sync test, or human normal-speed review exists |
| Repository structure | `production/SHORTS/EP001` is the only populated Shorts production package; `production/SHORTS/EP002` currently has asset-prep docs only | No approved EP002 screenplay/director script/shot list/audio/2D art package or output video is present |

## Baseline verification run

Command: `node --test production/SHORTS/EP001/visual/shorts-renderer.test.mjs`.

Result: 7 passed, 0 failed. Tests prove EP001 timeline coverage at its declared provisional anchors, deterministic portrait SVG at shot edges, reveal text gating, ledger contact/page-turn states and frame-range rejection. They do not validate EP002 or prove final video quality. No EP001 render queue was run and no EP001 file was edited.

## Required reusable slice for EP002

Use existing dependencies and deterministic SVG approach. The smallest useful engine work is:

1. A versioned, episode-neutral shot/timeline schema with integer half-open frame intervals and validation for gaps, overlap, referenced assets and stable IDs.
2. An episode-neutral frame evaluator with explicit scene state, layered character pose/expression/action tracks, prop states and seeded secondary motion; retain direct frame evaluation so rendering can resume deterministically.
3. A small planar camera/depth module for authored parallax, crop-safe portrait framing, bounded moves and per-shot continuity metadata.
4. A resolver/manifest check for SVG/code assets, local audio and fonts with source hash, license and missing-dependency diagnostics.
5. Render/cache manifest versioning that includes timeline, renderer, resolved asset hashes, output settings and browser/runtime fingerprint; reuse existing Playwright and FFmpeg/libx264 path after local capability smoke tests.
6. EP002-specific automated gates for timeline coverage, prop/contact state, safe areas, reveal gating, frame/audio sample parity and full decode, plus human visual and listening review.

The catalog's WebGPU, volumetric lighting, rigid/soft-body simulation, fluid simulation, crowds/navigation, parallax occlusion and advanced reflection stack are not required for this planar episode target and should not be added without a shot that needs them. A 3D module would contradict the current Shorts project instructions.

## Production gates still open

The repository has no source EP002 script or owner narration recording, and no approved visual/story package. The title and previous asset wish list do not establish exact dialogue, joke timing, scene order or shot reveals. The local project instructions require an owner-approved Shorts package and original owner narration before timing-dependent production; no existing EP001 recording may substitute. A script/audio package (or explicit approval of a newly proposed script and later owner recording) is required before a final cut can be rendered or claimed ready to publish.

## Prior EP002 3D work

Files in ignored `local-assets/created/EP002/` and the old status counts in `asset-registry.json` describe a procedural Blender prototype from the earlier 3D brief. Those counts do not measure readiness for this current 2.5D engine target. Keep that artifact separate from any EP002 runtime package and do not treat its 3D props as reusable engine assets under this pivot.
