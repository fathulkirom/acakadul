# EP001 — macOS Apple Silicon platform adaptation

Status: specification, voice assignment and measured TTS checkpoint. This file maps Windows/GTX production assumptions to the inspected Mac mini M4 16 GB while preserving the pure code-authored 2.5D pipeline, visual quality, story, timeline, audio and recovery gates. It does not authorize dependency installation, spending above the approved $0.50 TTS cap, benchmark runs, previews, renders or publication. Those remain HOLD until their existing approvals are granted. All 101 cues are synthesized and decoded; ten alternate takes fit, while eight remain over slot. Estimated cumulative TTS spend is $0.49462.

## Authority and unchanged production contract

`PRODUCTION_SPEC.md` remains the creative and visual authority. `SCREENPLAY.md`, `SHOT_LIST.md` and `TIMELINE.json` remain the story and timing authorities. This file only overrides operating-system, GPU, browser, encoder, memory, storage and recovery implementation details that name Windows, GTX, NVENC, NTFS or Windows process APIs.

Keep the existing 2.5D code-only approach: Three.js/WebGL planar layers, procedural SVG/2D meshes, authored views, masks, depth ordering, GLSL lighting and contact shadows. Do not introduce Blender, volumetric geometry, a hybrid renderer, AI image/video generation, Remotion or a new application. The owner selected OpenRouter and approved the voice map; no WaveNet fallback is authorized. Full-cue TTS is synthesized and measured, but phoneme alignment remains open and eight cue takes still exceed slots. Do not change dialogue, narration, character identity, composition, cue intervals, frame intervals, sample intervals, seeds, output resolution, frame rate, color intent or acceptance thresholds as a platform optimization.

## Verified host evidence

Evidence already collected on the target host; do not repeat the setup probe while this environment is unchanged:

| Item | Observed |
|---|---|
| Host | Mac mini, Mac16,10, Apple M4, 10 CPU cores, 10 GPU cores |
| Memory | 16 GiB unified memory |
| OS/architecture | macOS 27.0.1, Darwin arm64 |
| Graphics API | Metal 4 reported by macOS |
| Free storage at probe | About 110 GiB on the data volume |
| Node/npm | Node v26.15.1, npm 10.9.8 |
| Browser | Google Chrome app is present; browser version and WebGL renderer were not recorded |
| Playwright / Three.js | Neither package resolves from the project-local Node installation |
| Repository dependency state | Production `package.json` and lockfile no longer declare Remotion or React; ignored Remotion modules installed in the local `node_modules` directory remain untouched and are not an approved runtime |
| Blender | Blender.app is present, but its CLI is not on `PATH`; Blender is not part of the active 2.5D renderer |
| FFmpeg | FFmpeg 6.0 arm64 is present; encoder listing includes `h264_videotoolbox`, `hevc_videotoolbox`, and `prores_videotoolbox` |
| Production validator | `production/EP001/pipeline/validate-timeline.mjs` and its test file exist; seven local tests and the validator passed with 9 sequences, 134 subshots, 144 cues, 101 speech slots and 12960 frames |

Encoder listing confirms availability only. No encode, WebGL probe, approved renderer inspection, package install, benchmark or production render has been performed. The approved OpenRouter/Inworld TTS voice matrix, all 101 episode cues, and 31 measured alternates were synthesized and decoded as recorded in the TTS addendum and audio QC report. The free-space observation is a point-in-time preflight, not a render reservation.

## Platform mapping

### Browser capture and WebGL

- Keep Chromium-based deterministic frame capture and the existing fixed-size RGBA streaming contract. Chrome is installed, but Playwright and Three.js are absent from the project. Do not use the locally present Remotion modules: the active authority disallows them. Do not invoke `npx`, `npm exec`, Playwright install commands, or any command that can fetch a package or browser. Leave implementation/capture blocked until an approved dependency path is available.
- On macOS, the candidate GPU path is Chromium WebGL through ANGLE/Metal. Verify `WEBGL_debug_renderer_info` (where exposed), browser GPU diagnostics and a real capture after benchmark approval. Record the actual renderer and reject SwiftShader/software rendering. Do not carry over ANGLE D3D11 or Vulkan comparisons as required paths; they are Windows-specific. Do not add `--no-sandbox` or `--disable-gpu` to force startup.
- Preserve absolute integer frame evaluation, fixed 1920×1080 capture, fixed seeds, framebuffer orientation checks, bounded two-buffer memory, a maximum of one outstanding transfer, strict frame order, explicit backpressure, bounded waits and invalidation of partial output. Use Node `child_process.spawn` with argument arrays and `shell: false`; resolve executables with macOS paths and `process.platform`, not Windows `.exe`, PowerShell, Job Objects or shell interpolation.
- The seven existing benchmark windows in `TIMELINE.json` remain the required sample set: 360 total frames, including gate, group, face, parking cut, loaded towing, table lift/walk and pullback/fade. Preserve one cold and three warm runs per window, full draw/readback/transfer/encode/drain timing, source hashes, visual review and the candidate 30 fps throughput target. They are NOT_RUN and unauthorized.

### Encoding and color

- Preserve the 24 fps CFR, H.264 MP4 delivery and the approved 48 kHz PCM master. `h264_videotoolbox` is the native hardware encoder candidate; `libx264` remains the software quality reference. Compare decoded quality, motion, color, frame count, PTS grid and encode time only after benchmark approval. Do not claim VideoToolbox performance from encoder listing, silently switch encoders, or change quality settings.
- Keep the existing FFmpeg raw RGBA pipe contract and required transfer, matrix and range conversion. Apply the display transform exactly once, convert pixels rather than only tagging metadata, and retain the Rec.709 delivery checks, orientation/patch checks, exact 12960-frame count and exact audio-duration checks. Probe available options with installed FFmpeg only when authorized to encode; no download or replacement build.
- Do not use NVENC flags or assume CUDA/OptiX. ProRes VideoToolbox availability is informational only and does not alter the H.264 delivery contract.

### Unified memory and GPU resource accounting

- M4 GPU and CPU share the same 16 GiB physical memory pool. There is no discrete 6 GiB VRAM device and no separate NVENC engine. Keep one GPU-heavy worker and the candidate system-total ceiling of 12288 MiB. Report baseline/peak process and system memory, macOS memory pressure and swap/pageout observations, plus the telemetry source and sampling interval. Stop admission on memory pressure, OOM or unbounded growth; do not kill unrelated applications.
- Keep the existing 5120 MiB GPU planning allocation as a planning ceiling only. Do not label it dedicated VRAM or add it to system RAM on Apple Silicon. Record GPU-resource telemetry separately only when an actual tool exposes it; otherwise mark it unavailable and the GPU-memory gate NOT_RUN. WebGL object counts are not exact Metal residency. No pass may be claimed from estimates.
- Preserve the candidate allocation categories (textures 1536 MiB, mesh/buffers 256 MiB, targets 256 MiB, sequence cache 768 MiB, browser/driver/reserve 2304 MiB) as planning notes only. Avoid double counting unified allocations and keep only current/next sequence assets resident. Reuse buffers, dispose unused textures, bound queues and do not force garbage collection in the baseline.
- Maintain RGBA8 transfer arithmetic: 8,294,400 bytes per frame, 16,588,800 bytes for two raw buffers, and 248,832,000 bytes/s at the 30 fps target. These are byte counts, not total process-memory estimates.

### Storage, cache and checkpoints

- Keep render media, audio, browser profiles, temporary encodes and caches outside Git. At the existing probe there were about 110 GiB free. Before any later authorized render, calculate required space from measured output size per frame/sequence, retained checkpoint versions, audio, temporary output and a declared safety reserve; recheck free space before dispatch. Never assume the old Blender EXR estimate applies to the active WebGL pipeline, and never archive the full uncompressed RGBA stream by default.
- Use a local filesystem and same-volume temporary/final paths for atomic publication. Verify the actual filesystem and volume before relying on APFS-specific behavior. Write a generation-specific temporary artifact, flush and validate it, atomically rename it, then update the existing sequence checkpoint/manifest. Keep prior valid outputs until the replacement and manifest are verified. Do not place a live SQLite WAL database or cache on a network share; EP001 does not authorize adding a database or scheduler.
- Keep cache keys tied to source revision, asset hashes, frame range, settings, browser/FFmpeg versions and output hash. A changed dependency invalidates only dependent sequences and downstream gates. On restart reconcile temporary files, manifest references and child-process state before resuming. Resume only verified unchanged frame ranges; never append to a partial MP4.
- Replace Windows Job Object supervision with an owned POSIX process group and recorded PID plus process start identity. Send a bounded graceful signal at safe frame boundaries; terminate only owned children after the approved grace period. Preserve bounded stderr tails, exit status and failure diagnostics. A stale or uncertain process/output remains HOLD until reconciled.

### Audio and TTS

- Keep exact screenplay wording, voice continuity, cache identity and measured alignment. The owner selected OpenRouter, reviewed the 33-sample Inworld TTS 2 matrix and approved `audio/voice-map.json`. Do not fall back to WaveNet or another provider. The owner-approved hard batch cap is $0.50; full cue synthesis and timing alternates have an estimated cumulative cost of $0.49462. Phoneme alignment and eight residual slot conflicts remain open. The owner has also approved the current voice assignment; this does not substitute for take-level pronunciation/performance QC.
- Keep 48 kHz master, 2000 samples/frame, half-open sample intervals, decoded sample-count verification, actual Indonesian phoneme alignment, no narrator lip sync and no forced speed or truncation. Existing 101 speech slots and four planned tight-duration flags remain unchanged. All 101 cues are decoded and measured. Phoneme alignment and eight final-slot conflicts keep audio acceptance open.

## macOS platform readiness overlay

This overlay tracks only platform adaptation and does not replace or mark complete the canonical `TIMELINE.json.production_queue` P00–P13 production work. That queue remains `status: hold`, `authorized: false`; its existing creative approval, assets, audio, animatic and release evidence are still required.

| ID | Work package | macOS execution | State |
|---|---|---|---|
| MAC-00 | Confirm repository/branch and reuse host evidence | `production/macos`, source commit `c556eb41ef8f9760489daff380bf45814eb6cd66`; reuse the host probe above | COMPLETE |
| MAC-01 | Read production authority and identify executable gates | Read root `AGENTS.md`, production authority, F00–F26, roadmap/research docs, EP001 production spec, screenplay, shot list, timeline, manifest and validator. No built production assets exist; the timeline validator is present. | COMPLETE; authority conflict recorded below |
| MAC-02 | Publish macOS platform map without changing story | This document plus authority links in `AGENTS.md`, ACAKADUL skill/rendering reference, F23/F26, EP001 spec and platform-specific timeline queue fields | COMPLETE |
| MAC-03 | Static checkpoint integrity | Verify timeline JSON/validator, audio cache/decoder/cost validator, scoped diff and `git diff --check`; do not invoke `npx` | COMPLETE; timeline validator passed; audio validator decoded and verified all 165 audition/cue/alternate MP3s and reconciled the $0.49462 estimate under the $0.50 cap |
| MAC-04 | Dependency/browser readiness | Reuse prior device evidence. Read-only resolution shows Three.js and Playwright absent; Remotion removed from project metadata. No package/browser download. | HOLD; required capture dependencies unavailable |
| MAC-05 | Code-authored 2.5D visual source | Local SVG frame composition covers the five environment families, authored cast palette, identity-specific face contours/hair/collars, Damar's specified S04 gray polo and timeline plate/cue resolution. Static frame tests cover all 12960 frames and 60 plate IDs; representative outputs have balanced SVG structure and expected cast IDs; every explicit staging event falls inside its half-open subshot. Speech alone no longer triggers a gesture; explicit offers stop before authored prop contacts. SH073 table lift/carry, SH020 suitcase lift, SH059 key handoff, SH022 bank UI, SH049–050 group messages, SH063 paid-registration receipt and motor wheel travel/parking transitions key to authored events. Visemes read only half-open measured phoneme intervals; current timeline phonemes are null, so the mouth remains in rest pose pending P06.04. | SOURCE DRAFT; pixel review, preview and quality acceptance NOT_RUN |
| MAC-06 | OpenRouter voice assignment and audio lock | 33 MP3 auditions, owner-approved map, 101 cue MP3s, checksummed manifests and exact decoded sample counts committed. Ten alternate takes fit; eight remain over slot. Cumulative estimate is $0.49462 within the $0.50 cap. | SPEECH GENERATED; phoneme alignment and eight timing conflicts open |
| MAC-07 | Animatic and quality review | Preserve all authored frame/sample intervals, continuity rules and G01–G05/AC10 evidence; inspect normal-speed motion and contacts. | HOLD pending production approval |
| MAC-08 | Seven-window benchmark | Follow timeline's exact windows, cold/warm counts and unchanged visual settings; record unified-memory limits honestly and preserve the quality gate. | HOLD pending benchmark approval |
| MAC-09 | Full render and delivery QA | Render approved 1080p sequences with checkpoints; verify joins, color, exact frame/audio duration, subtitles, mix and all G01–G09 gates. No upload. | HOLD pending render approval |

P03 does not authorize production rendering or benchmarking. The candidate targets remain targets, not measured results. The work queue is a checkpoint, not approval to start any HOLD item.

Damar's code-authored wardrobe state now keys to the exact story-day anchors in `TIMELINE.json`: D-6, D-5, D-4/S04, D-3, D+1 and D+2. D-7 olive and D-1 taupe remain unresolved candidates and are not applied. The timeline names color families for several days without hex values; the visual source uses restrained candidate palette variants for those families. Wardrobe interval tests pass, but palette and rendered continuity still require visual review.

## Acceptance preservation and open blockers

- Timeline remains 9 sequences, 134 subshots, 12960 frames at 24/1 fps, 144 timed cue records (101 speech slots), and 25,920,000 samples/channel at 48 kHz. All intervals remain zero-based and half-open. No playback timing or story-clock facts are rewritten here.
- Preserve `TIMELINE.json`'s seven benchmark windows and all G01–G09 / AC10 technical, continuity, audio, visual and human-review gates. `NOT_RUN` is not `PASS`; there is no quality score until actual playback review.
- The timeline validator is present and passed; it validates timeline invariants, not visual or audio quality. Local Playwright and Three.js are absent. Remotion was removed from package metadata and must not be used as a runtime. Browser renderer, sandboxed capture and VideoToolbox encode quality remain unverified. Unified GPU-memory accounting has no discrete-VRAM equivalent; report unavailable telemetry explicitly. Disk capacity must be reserved from measured sequence output before rendering.
- Voice map, audition and speech generation are recorded. Visual approvals, phoneme alignment, eight residual speech-slot conflicts, animatic, complete asset construction, sound design/mix, benchmark, render and final gate evidence remain outstanding. No production-quality claim is made.

## Authority conflict found during continuation

`REMOTION_MACOS_ADDENDUM.md` and commit `a24d13b` introduced Remotion, while root `AGENTS.md` and the active production authority explicitly prohibit Remotion. The Remotion prototype was moved out of the repository, and Remotion/React pins were removed from the production package metadata. Existing ignored Remotion modules remain on disk but are not used. Three.js and Playwright remain absent. Resolve the dependency/runtime conflict through an approved production package before implementation or preview. The user-selected OpenRouter provider supersedes the older WaveNet-only addendum. The voice map is owner-approved; the $0.50 hard cap has an estimated $0.49462 consumed, with phoneme alignment, eight timing conflicts and take-level performance review still open.
