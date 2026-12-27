# EP001 — Remotion macOS production addendum

Owner confirms Remotion is already available on the Mac. Adopt Remotion as the primary composition and timeline orchestration framework for macOS production, subject to compatibility verification. Preserve the approved screenplay, timeline, visual direction and pure 2.5D code-based constraints.

## Work package MAC-REM-01
- Inspect the existing Remotion installation, version, package location, Node runtime, browser compatibility and license applicability. Reuse compatible tooling; do not reinstall or invoke auto-downloading npx. Report missing or incompatible dependencies before installation.
- Map the authoritative episode timeline to deterministic frame-indexed Remotion compositions and sequences. Reuse existing compatible production modules rather than build a redundant rendering engine.
- Integrate Three.js/WebGL, SVG/Canvas and GLSL as needed for layered 2.5D visuals. No volumetric 3D, hybrid 3D, AI visual generators or static slideshow substitution.
- Compose approved narration, dialogue, ambience and effects using the shared audio manifest. Preserve actual audio durations, timestamps, frame rate, resolution and continuity.
- Verify the supported Remotion render/output pipeline and FFmpeg VideoToolbox availability. Hardware encoding is a target, not an assumed Remotion capability. If direct integration is unsupported, evaluate a bounded intermediate or streaming workflow without silently falling back or changing quality. Avoid unbounded frame storage and redundant encodes.
- Bound concurrency for M4 16 GB; record peak RAM, disk, render time and encoding backend. Preserve checkpoints and enable selective rerender where supported.
- Final deliverable remains a complete playable validated MP4, not merely a Remotion project or preview.

## Acceptance
Existing installation and compatibility documented; timeline/frame/audio parity checked; deterministic composition and representative shot validated after applicable approval; final video passes existing quality gates. Existing TTS model-selection authorization remains unchanged. No changes to main or architecture branch. Existing installation, paid API, preview, benchmark and full-render approval gates remain in effect. Status: specification added; local verification and implementation NOT_RUN.
