# EP001 — macOS Apple Silicon platform adaptation

Status: macOS platform adaptation with measured WebGL/Metal capture, preview and seven-window benchmark. The owner has separately authorized pinned dependency installation, the 48-frame preview and benchmark runs; full production render and publication remain HOLD. The platform mapping preserves the pure code-authored 2.5D pipeline, story, authored timeline, audio and recovery gates. All 101 cues are synthesized and decoded; ten alternate takes fit, while eight remain over slot. Estimated cumulative TTS spend is $0.49462.

## Authority and unchanged production contract

`PRODUCTION_SPEC.md` remains the creative and visual authority. `SCREENPLAY.md`, `SHOT_LIST.md` and `TIMELINE.json` remain the story and timing authorities. This file only overrides operating-system, GPU, browser, encoder, memory, storage and recovery implementation details that name Windows, GTX, NVENC, NTFS or Windows process APIs.

Keep the existing code-authored 2.5D approach: authored SVG depth layers, camera transforms, masks, lighting and contact shadows are rasterized through headed Chromium and captured by the Three.js WebGL canvas. Do not introduce volumetric geometry, an AI image/video generator, Remotion or unapproved creative changes. OpenRouter voice assignments are approved. All 101 speech cues now have CTC candidate alignments; five remain manual-review-only, eight active takes are the shortest existing same-text alternates, and VO033's aligned last phone required a one-frame slot extension. No dialogue, character identity, composition, seeds, output resolution or frame rate changed.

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
| Playwright / Three.js | Project-local Playwright 1.66.1 and Three.js 0.188.0, exact-pinned in `package.json` and lockfile |
| Repository dependency state | Production `package.json` and lockfile no longer declare Remotion or React; ignored Remotion modules installed in the local `node_modules` directory remain untouched and are not an approved runtime |
| Blender | Blender.app is present, but its CLI is not on `PATH`; Blender is not part of the active 2.5D renderer |
| FFmpeg | FFmpeg 6.0 arm64 is present; encoder listing includes `h264_videotoolbox`, `hevc_videotoolbox`, and `prores_videotoolbox` |
| Production validator | `production/EP001/pipeline/validate-timeline.mjs` passes with 9 sequences, 134 subshots, 144 cues, 101 speech slots and 12960 frames; visual renderer tests pass 17/17 |

The user-approved one-frame smoke encode completed with `h264_videotoolbox`; its output was probed as H.264, 1920×1080, 24 fps. Headed Playwright reports `ANGLE (Apple, ANGLE Metal Renderer: Apple M4, Unspecified Version)`; software renderers are rejected. The benchmark now uses eight bounded WebGL contexts, preserves frame order, and streams lossless PNG to VideoToolbox. The decoded 48-frame group output is identical to the one-context baseline. Seven source-matched windows ran one cold and three warm passes each (1440 frame executions total); all warm passes reached 31.166–33.554 fps. The group cold pass measured 29.42 fps. All 28 encoded benchmark outputs passed H.264, 1920×1080, 24 fps and exact frame-count probes. Node RSS peaked at 307 MiB; summed capture process-tree RSS peaked at 4864.5 MiB (includes shared resident pages), system memory-pressure free percentage stayed at or above 82%, and swap use stayed at 0 MiB. Native Metal resource residency remains unavailable; full-render settings acceptance is pending. The original free-space observation is a point-in-time preflight, not a render reservation.

Capture-path diagnostics on the same 48-frame gate window found WebGL2 PBO/raw transfer at 2.53–2.55 fps and 874 MiB peak Node RSS; Chromium compositor screenshots at 7.20 fps; WebCodecs H.264 at 17.74 and 19.13 fps; and bounded four-frame PNG batches at 16.75–16.87 warm fps. WebCodecs reports only a `prefer-hardware` request, not the active encoder backend, so it is not accepted as a verified hardware path. PNG batching performed within normal variance of the unbatched result; PNG readback remains about 1.84–1.85 seconds per 48-frame window. These results are explicitly diagnostic and do not replace or pass the seven-window benchmark. No capture-path fallback was selected.

## Platform mapping

### Browser capture and WebGL

- Keep deterministic fixed-size 1920×1080 frame capture. The verified macOS path uses lossless PNG canvas readback through an ordered, bounded queue; eight Chromium/WebGL contexts overlap draw/readback while a single FFmpeg VideoToolbox encoder receives frames in timeline order. Exact-pinned dependencies are Playwright 1.66.1 and Three.js 0.188.0; explicit Chromium is installed in the Playwright cache. No `npx` or implicit package download is used. Remotion is not part of the active runtime.
- Headed system Chrome exposes WebGL 2 through ANGLE/Metal on Apple M4. Capture checks `WEBGL_debug_renderer_info` and rejects SwiftShader/software renderers. The one-frame VideoToolbox smoke and 48-frame preview decoded successfully. Do not add `--no-sandbox` or `--disable-gpu` to force startup.
- Preserve absolute integer frame evaluation, fixed 1920×1080 capture, fixed seeds, framebuffer orientation checks, a bounded eight-frame in-flight batch, strict frame order, explicit backpressure, bounded waits and invalidation of partial output. Use Node `child_process.spawn` with argument arrays and `shell: false`; resolve executables with macOS paths and `process.platform`, not Windows `.exe`, PowerShell, Job Objects or shell interpolation.
- The seven benchmark windows in `TIMELINE.json` were each run one cold and three warm passes: 360 unique frames per sweep and 1440 frame executions. Full-resolution WebGL draw, lossless PNG canvas readback, bounded queue, VideoToolbox encode and final drain are measured with source hashes. Warm means per window are recorded in the timeline and all four pass timings in the JSON report. All warm windows met the 30 fps target (31.166–33.554 fps); one group cold pass measured 29.42 fps. All 28 encoded outputs passed H.264, 1920×1080, 24 fps and exact frame-count probes. Resolution and output bitrate were not reduced. Native GPU residency is unavailable and owner acceptance of the eight-context settings remains pending.

### Encoding and color

- Preserve the 24 fps CFR, H.264 MP4 delivery and the approved 48 kHz PCM master. `h264_videotoolbox` is the native hardware encoder candidate; `libx264` remains the software quality reference. Compare decoded quality, motion, color, frame count, PTS grid and encode time only after benchmark approval. Do not claim VideoToolbox performance from encoder listing, silently switch encoders, or change quality settings.
- Keep the existing FFmpeg raw RGBA pipe contract and required transfer, matrix and range conversion. Apply the display transform exactly once, convert pixels rather than only tagging metadata, and retain the Rec.709 delivery checks, orientation/patch checks, exact 12960-frame count and exact audio-duration checks. Probe available options with installed FFmpeg only when authorized to encode; no download or replacement build.
- Do not use NVENC flags or assume CUDA/OptiX. ProRes VideoToolbox availability is informational only and does not alter the H.264 delivery contract.

### Unified memory and GPU resource accounting

- M4 GPU and CPU share the same 16 GiB physical memory pool. There is no discrete 6 GiB VRAM device and no separate NVENC engine. The measured capture uses eight bounded contexts and one encoder; sampled memory-pressure free percentage stayed at or above 82%, swap use was 0 MiB, summed capture process-tree RSS peaked at 4566.6 MiB (includes shared resident pages), and Node RSS peaked at 299 MiB. Keep the candidate system-total ceiling of 12288 MiB. Native GPU residency remains unavailable. Stop admission on memory pressure, OOM or unbounded growth; do not kill unrelated applications.
- Keep the existing 5120 MiB GPU planning allocation as a planning ceiling only. Do not label it dedicated VRAM or add it to system RAM on Apple Silicon. Record GPU-resource telemetry separately only when an actual tool exposes it; otherwise mark it unavailable and the GPU-memory gate NOT_RUN. WebGL object counts are not exact Metal residency. No pass may be claimed from estimates.
- Preserve the candidate allocation categories (textures 1536 MiB, mesh/buffers 256 MiB, targets 256 MiB, sequence cache 768 MiB, browser/driver/reserve 2304 MiB) as planning notes only. Avoid double counting unified allocations and keep only current/next sequence assets resident. Reuse buffers, dispose unused textures, bound queues and do not force garbage collection in the baseline.
- Maintain RGBA8 transfer arithmetic: 8,294,400 bytes per frame, 16,588,800 bytes for two raw buffers, and 248,832,000 bytes/s at the 30 fps target. These are byte counts, not total process-memory estimates.

### Storage, cache and checkpoints

- Keep render media, audio, browser profiles, temporary encodes and caches outside Git. At the existing probe there were about 110 GiB free. Before any later authorized render, calculate required space from measured output size per frame/sequence, retained checkpoint versions, audio, temporary output and a declared safety reserve; recheck free space before dispatch. Never assume the old Blender EXR estimate applies to the active WebGL pipeline, and never archive the full uncompressed RGBA stream by default.
- Use a local filesystem and same-volume temporary/final paths for atomic publication. Verify the actual filesystem and volume before relying on APFS-specific behavior. Write a generation-specific temporary artifact, flush and validate it, atomically rename it, then update the existing sequence checkpoint/manifest. Keep prior valid outputs until the replacement and manifest are verified. Do not place a live SQLite WAL database or cache on a network share; EP001 does not authorize adding a database or scheduler.
- Keep cache keys tied to source revision, asset hashes, frame range, settings, browser/FFmpeg versions and output hash. A changed dependency invalidates only dependent sequences and downstream gates. On restart reconcile temporary files, manifest references and child-process state before resuming. Resume only verified unchanged frame ranges; never append to a partial MP4.
- Replace Windows Job Object supervision with an owned POSIX process group and recorded PID plus process start identity. Send a bounded graceful signal at safe frame boundaries; terminate only owned children after the approved grace period. Preserve bounded stderr tails, exit status and failure diagnostics. A stale or uncertain process/output remains HOLD until reconciled.

### Audio and TTS

- Keep exact screenplay wording, voice continuity, cache identity and measured alignment. The owner selected OpenRouter, reviewed the 33-sample Inworld TTS 2 matrix and approved `audio/voice-map.json`. Do not fall back to WaveNet or another provider. The owner-approved hard batch cap is $0.50; full cue synthesis and timing alternates have an estimated cumulative cost of $0.49462. A pinned multilingual IPA CTC model, run on Apple MPS, aligned all 101 selected takes and emitted 2690 phone boundaries with ±half-frame sample uncertainty. Five cues (VO007, VO035, VO090, VO093, VO098) are marked manual review and contribute no visual phonemes until reviewed. The shortest existing same-text alternate is mapped for each of eight residual duration conflicts. No new paid requests were made.
- Keep 48 kHz master, 2000 samples/frame, half-open sample intervals, decoded sample-count verification, Indonesian phoneme alignment, no narrator lip sync and no forced speed or truncation. One slot was extended by one frame after VO033's last aligned phone landed 39 ms beyond its former end; the adjacent event cue moved one frame and all other cue timestamps remain unchanged. Seven of the remaining alternate takes end speaking within their current slots; full sample tails remain intact. Five alignments and take-performance review keep audio acceptance open.

## macOS platform readiness overlay

This overlay tracks only platform adaptation and does not replace or mark complete the canonical `TIMELINE.json.production_queue` P00–P13 production work. That queue remains `status: hold`, `authorized: false`; its existing creative approval, assets, audio, animatic and release evidence are still required.

| ID | Work package | macOS execution | State |
|---|---|---|---|
| MAC-00 | Confirm repository/branch and reuse host evidence | `production/macos`, source commit `c556eb41ef8f9760489daff380bf45814eb6cd66`; reuse the host probe above | COMPLETE |
| MAC-01 | Read production authority and identify executable gates | Read root `AGENTS.md`, production authority, F00–F26, roadmap/research docs, EP001 production spec, screenplay, shot list, timeline, manifest and validator. No built production assets exist; the timeline validator is present. | COMPLETE; authority conflict recorded below |
| MAC-02 | Publish macOS platform map without changing story | This document plus authority links in `AGENTS.md`, ACAKADUL skill/rendering reference, F23/F26, EP001 spec and platform-specific timeline queue fields | COMPLETE |
| MAC-03 | Static checkpoint integrity | Verify timeline JSON/validator, audio cache/decoder/cost validator, scoped diff and `git diff --check`; do not invoke `npx` | COMPLETE; timeline validator passed; audio validator decoded and verified all 165 audition/cue/alternate MP3s and reconciled the $0.49462 estimate under the $0.50 cap |
| MAC-04 | Dependency/browser readiness | Exact-pinned Three.js/Playwright, explicit Chromium cache, headed WebGL Metal probe and VideoToolbox H.264 smoke verified. | COMPLETE for capture readiness; benchmark acceptance separate |
| MAC-05 | Code-authored 2.5D visual source | Local SVG frame composition covers five environment families and all 60 timeline plate IDs; static tests cover all 12960 timeline frames and authored staging. Approved 48-frame reviews cover seven representative benchmark windows, the SH020 trunk/suitcase shot and the SH001 moving tow-wheel insert. SH014 shows four seated customers/orders; SH073 shows four table grips; sedan front/rear/trunk/door views and wheel-distance motion are explicitly authored. This does not establish full-episode visual acceptance. | SOURCE DRAFT; full pixel/motion review and acceptance remain open |
| MAC-06 | OpenRouter voice assignment and audio lock | 33 auditions, 101 primary cues, 31 alternates, checksummed active-take map and exact decoded counts. Ten cue IDs have fitting alternatives, but performance selection is still open; five low-confidence cues need manual review. No text edits, truncation or time stretching. Estimate remains $0.49462. | ALIGNMENT IN PROGRESS; human audio/performance QC open |
| MAC-07 | Animatic and quality review | Gate preview exists; all nine sequence animatics, continuity/contact review, speech fit and owner visual lock are incomplete. | INCOMPLETE |
| MAC-08 | Seven-window benchmark | Seven corrected-color windows, one cold and three warm each; latest warm runs measured 31.036–33.411 fps. Group cold was 29.749 fps. Memory-pressure free minimum 82%, swap 0 MiB, capture process-tree RSS sum peak 4834 MiB, Node peak 300 MiB. Native GPU residency unavailable. | WARM THROUGHPUT PASS; owner settings acceptance and GPU telemetry review open |
| MAC-09 | Full render and delivery QA | Render approved 1080p sequences with checkpoints; verify joins, color, exact frame/audio duration, subtitles, mix and all G01–G09 gates. No upload. | HOLD pending render approval |

The canonical production queue remains `authorized: false`; completed scope is recorded only where explicitly approved (dependency install, preview, benchmark and TTS budget). Full episode render remains HOLD. Warm throughput passes the 30 fps candidate target; full-render authorization, owner settings acceptance and native GPU residency evidence remain open.

Damar's code-authored wardrobe state now keys to the exact story-day anchors in `TIMELINE.json`: D-6, D-5, D-4/S04, D-3, D+1 and D+2. D-7 olive and D-1 taupe remain unresolved candidates and are not applied. The timeline names color families for several days without hex values; the visual source uses restrained candidate palette variants for those families. Wardrobe interval tests pass, but palette and rendered continuity still require visual review.

## Acceptance preservation and open blockers

- Timeline remains 9 sequences, 134 subshots, 12960 frames at 24/1 fps, 144 cue records (101 speech slots), and 25,920,000 samples/channel at 48 kHz. All intervals remain zero-based and half-open. One VO033 speech interval plus its adjacent event cue moved one frame after measured alignment. Benchmark windows carry measured warm mean times while retaining raw pass detail in the macOS report.
- Preserve `TIMELINE.json`'s seven benchmark windows and all G01–G09 / AC10 technical, continuity, audio, visual and human-review gates. The eight-context warm throughput meets the 30 fps target; the group cold pass misses it and native GPU residency telemetry is unavailable. Full-motion playback review remains required.
- The timeline, visual and audio validators passed. The browser renderer and VideoToolbox path are verified. System memory pressure and swap stayed clear during the benchmark; process-tree RSS was measured, while native GPU resource residency remains unavailable. Disk capacity must be reserved from measured sequence output before full rendering.
- Voice map, auditions, speech generation, active-take map and candidate phone alignment are recorded. Five low-confidence cue alignments, two measured speaker overlaps, take-performance review, full nine-sequence animatic review, asset/acting/continuity review, original sound design/mix, the 30 fps target, full render approval and final gate evidence remain outstanding. No production-quality claim is made.
- A concise human-review guide for the five withheld alignment cues is at `audio/alignment/manual-review-guide.md`; it links each exact active take and records transcript, slot, candidate word boundaries and CTC confidence. The cues remain withheld from lip sync until a listener confirms them.
- Ten already-paid, same-text alternates were aligned on the pinned local model. Their candidate speech ends fit their authored slots; the current primary candidates for VO025 and VO094 extend 57 ms and 926 ms into the next speaker's candidate interval. A linked review guide records both take hashes and timings. Active take selection remains open pending human performance review; no additional TTS calls were made.
- A 101-cue SRT draft and QC report are generated from active-take CTC intervals. They remain non-publishable because the two measured overlaps and five low-confidence cue alignments need review; no SRT timing was silently clamped.

## Authority conflict found during continuation

`REMOTION_MACOS_ADDENDUM.md` and commit `a24d13b` introduced Remotion, while root `AGENTS.md` and the active production authority explicitly prohibit Remotion. Remotion/React pins were removed; the user-approved capture package uses only Three.js and Playwright. The user-selected OpenRouter provider supersedes the older WaveNet-only addendum. The voice map is owner-approved; the $0.50 hard cap has an estimated $0.49462 consumed, with five low-confidence alignments, two active timing overlaps and take-level performance review still open.
