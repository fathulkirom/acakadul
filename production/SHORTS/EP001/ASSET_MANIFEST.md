# EP001 Shorts — asset inventory

This is a source and runtime inventory, not a claim that all named plates exist as standalone files. The inherited `production/EP001/` remains a reference/source only; do not run its queue or use its story in this episode. Any reused runtime item must be copied or adapted into the Shorts package with the listed hash and test evidence. No external visual generation.

| Asset | Verified source | Current status / required work |
|---|---|---|
| Rian design | `production/EP001/visual/render-frame.mjs` actor map and procedural `character()` | Source code exists (green shirt/charcoal shorts); extract/adapt into portrait rig and validate gaze, hands, contacts and continuity. No separate actor file. |
| Joko design | Same procedural actor source | Source code exists (brown shirt/apron); adapt and validate ledger/cup contacts. No separate actor file. |
| Residents | Same actor map and renderer | WARGA identities are procedural; establish distinct cast/wardrobe and no duplicate silhouettes in the selected portrait views. |
| Warung plates | `render-frame.mjs` procedural `neighborhood()` plus inherited `TIMELINE.json` plate references | Source generator exists; named WARUNG IDs are not independent image files. Create/test authored vertical views and occlusion in the Shorts renderer. |
| Pay/ledger/coffee inserts | Procedural prop code in inherited renderer; plate IDs are timeline data | Candidate source only; resolve actual shapes/anchors and establish readable original Shorts ledger entries. |
| Phone, ledger, coffee, cash, gorengan, plate, bench | Only candidate procedural sources/reference IDs; no Shorts-specific resolved prop manifest yet | Validate contact state, handoff, page turn, fictional text and black screen. Add original gorengan artwork only if verified absent in the usable renderer. |
| Owner narration | `audio/Sonna_Dakocan.wav` | Tracked original; verified in `audio/SOURCE.md`; leave byte-identical. |
| Quiet warung ambience candidate | `production/EP001/audio/ambience/ambience-48k-mono.flac` | Present procedural candidate, 48 kHz mono FLAC, 540 s; SHA-256 `0d23f904d4cb9da9d56a9eb3e035168a64a3a3551d2c2fafdccbb57faed24ca0`. Existing manifest says owner-listening review pending; audition under Shorts narration before use and copy to Shorts if approved for final mix. |
| Matching generic foley candidates | `production/EP001/audio/foley/assets/FX003-paper_cash_setdown.wav`, `FX004-paper_ledger_slide.wav`, `FX005-wood_paper_stop.wav` | Present, generated procedural candidates. SHA-256s respectively `294c18eef3cf08c966a30d612de733eeB21FB1F9EFDCCD2DA04F22A3246C943C`, `1bbe4c25e2a8ff61f9033b0f36f9ee568c27421b996e05020cd2480900f58d81`, `1c05efa7a86c719385e0b60d574bd7b1d5bdaa6aa277a0000e424873eb7216db`. Audition with actual scene actions; do not inherit their old absolute frame timings. |
| Runtime | Repository `package.json` / lock, installed `playwright`, `three`; system FFmpeg | Present locally. Chromium/D3D11 path and `libx264` smoke evidence in `AUDIT_CHECKPOINT.md`; Shorts-specific deterministic render test still required. |

`production/EP001/visual/render-frame.mjs` is the existing tested procedural source (not an external asset pack). Reuse visual identity and suitable components without importing its timeline or story. Relative runtime dependencies must resolve inside this repository. Never substitute `production/EP001/audio/owner-uploads/Sonna_Simon.mp3`.
