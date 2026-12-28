# SC01 visual redirect — Remotion pass

Branch: `production/macos`  
Scene: SC01 `[0, 1080)` at 24 fps (45 seconds)  
Narration master: owner upload `Sonna_Simon.mp3`; byte-identical source retained.

## Direction

SC01 now uses a dedicated Remotion composition built from code-authored SVG. The authored frame sequence stays aligned to the existing SC01 subshot boundaries and preserves the 45-second handoff to SC02. No source screenplay, narrative, characters, speech recording, or scene after SC01 was edited.

The visual pass uses separate background, street, set-piece, character, foreground, lighting and grain layers. It stages a low tow-wheel opening; the everyday alley with overhead wiring, laundry, a parked motorcycle and staggered neighbors; Damar's landscaped house, automatic gate and sedan; an iuran ledger, receipt, pen and sealed payment envelope; the RT's hand contacting the doorway while Rian avoids his gaze; a neighborhood observation; Joko's held reaction; and a warm coffee-counter insert to lead into SC02. Motion uses frame-based interpolation for vehicle travel, gate movement, envelope handoff, resident blocking and camera drift. Character mouths remain still during the owner narration.

Existing cast artwork is reused to keep identity and wardrobe continuity. The redirect changes staging, camera, environment and timing language; it does not replace the established character designs.

## Render and checks

- Local final: `/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-final.mp4`
- Backup of previous local visual render: `/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-previous-visual-backup.mp4`
- H.264, 1920×1080, 24 fps, 1,080 frames, 45.000 seconds.
- AAC stereo, 48 kHz, 45.000 seconds. Audio packets were stream-copied from the prior final; extracted AAC stream SHA-256 matches exactly (`42d8645a7f073c17ed68fb2cff3ebb3949a6b3626186940f4a34a88750dc05c8`).
- Full FFmpeg decode completed without errors. Black-frame scan found no intervals.
- `npm test`: 38 visual tests, 15 pipeline tests, timeline validation, and audio validation passed.
- No TTS regeneration, paid API, or additional spend.

## Review limit

The seven spot-checked moments are technically clean and follow the audio-led beats. The cast artwork remains a stylized code-authored 2D rig; the render does not claim naturalistic acting or owner aesthetic sign-off. Scene 02 and later content remain unchanged.
