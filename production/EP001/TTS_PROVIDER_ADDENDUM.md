# EP001 — TTS provider addendum (macOS)

Owner selected OpenRouter as the active TTS provider for EP001, superseding the older WaveNet-only choice. Existing story, voice direction, timeline and HOLD gates remain authoritative. The owner approved a $0.50 total TTS batch cap; preview, benchmark and render remain on HOLD.

## Work package TTS-OR-01
- Inventory existing TTS engines/adapters before implementing; reuse them rather than duplicate. Do not fall back to WaveNet. Owner authorizes Codex to select a compatible TTS model within OpenRouter without separate model-selection approval; prefer natural Indonesian speech, voice consistency, low cost and speed.
- Verify OpenRouter official documentation and available model capabilities for actual speech/audio output, supported endpoint, authentication, Indonesian language, voices, formats, pricing and usage limits. Audio input or text-only capability is insufficient. If no suitable model is available, report OpenRouter BLOCKED; never silently substitute another provider or invent an endpoint/model ID.
- Expose a provider-neutral interface accepting text, language, voice, pace and supported prosody settings; return audio, duration, format, provider/model identity and usage metadata. Unsupported controls must be explicit, not silently ignored.
- Use OPENROUTER_API_KEY from environment or secure local storage; never commit secrets or log them. Model/provider selection is delegated to Codex; record the selection and rationale. No silent mid-episode voice change or unauthorized paid fallback. Require owner approval for live requests and enforce a cost ceiling.
- Cache by normalized text, provider/model, voice, settings and adapter version. Use atomic writes, bounded retries and validated audio. Reuse the same approved audio files and checksum manifest on Windows and macOS; do not synthesize twice.
- Measure actual decoded audio duration and derive alignment timestamps; do not fabricate word timings. Normalize audio consistently with existing production specification. Any timing conflict must be reported, not silently change the story or approved timeline.

## Acceptance criteria
1. Offline mock tests cover success, unsupported capability, invalid audio, authentication failure, rate limit, timeout, cache hit, budget denial and no silent fallback.
2. Model/endpoint and cost evidence documented before live testing; no API calls until separately authorized.
3. Shared audio manifest includes SHA-256, duration, sample rate, voice and provider/model provenance; both platforms consume identical approved assets.
4. No WaveNet fallback. No new visual generator or changes to screenplay, storyboard or main branch.
5. Status: specification added; implementation and live validation NOT_RUN. Existing HOLD remains in effect.

## Owner authorization — model selection
Model choice is unrestricted among verified compatible TTS models, including OpenRouter. This specific authorization supersedes the general model-selection restriction in AGENTS.md only for TTS; coding-agent models are unaffected. Existing spending, installation, live synthesis and rendering gates remain. Freeze the chosen voice/model for approved episode audio and share identical assets across devices.

## macOS execution record — OpenRouter audition
- Owner selected OpenRouter and supplied a credential through the local secure prompt. The credential is stored outside the repository with restrictive file permissions; no key value is recorded here.
- Verified `POST https://openrouter.ai/api/v1/audio/speech`, model `inworld/inworld-tts-2`, voice `Rizky`, Indonesian text and MP3 output. Audio generation succeeded; a WAV response-format attempt was rejected locally due malformed container data and was not retained.
- Cue `VO002` output was decoded by local `ffprobe`: MP3, 48 kHz, mono, 3.36 s, 53,760 bytes; SHA-256 `f618bf53bb55a093c6b1a65a552e10b00b5abd8b372e6215acbe965d57917bcd`. Its timeline slot is 4.00 s. File is in the user cache outside Git.
- The cache workflow writes `/Users/kirom/Library/Caches/acakadul/tts/manifest.json` with request/output hashes, duration, format, slot and review status; the manifest is mode 600 and remains outside Git. A repeated `VO002` command returned `cache_hit: true` with matching hashes and no additional API request.
- Model price checked at $20 per million characters. Audition estimate: 261 input plus direction characters, approximately $0.00522. This is an estimate, not provider-reported billing. The sample has not received human listening approval and is not approved episode audio.
- The 101 timeline texts contain 3,498 characters. Text-only batch projection is approximately $0.06996 at that listed rate; voice-direction instructions may add billable characters. This is not a provider quote; the owner-approved cap is recorded below.
- A read-only OpenRouter model metadata request returned 499 accepted voice IDs. Inworld's current public voice pages identify Ayu as bright and high-pitched, Dewi as warm and gentle, and Rizky as deep, conversational and wry; all three are available in Indonesian. These are the verified native Indonesian candidates, not yet a locked ten-character map.
- Owner approved a total batch hard cap of $0.50. The audition matrix is authorized within that cap; use a conservative estimated-spend guard below the cap and never retry an uncertain request automatically. Owner approved the voice map in `audio/voice-map.json` on 2026-12-28. Full-cue synthesis may proceed within the cap; actual sample alignment and audio quality gates remain NOT_RUN. No WaveNet fallback.

### Voice matrix execution checkpoint
- Auditioned all ten timeline identities across Ayu, Dewi and Rizky; Rian has separate narration and dialogue sample lines for the same three candidates (33 MP3 files total). All 33 files passed `ffprobe` decode checks and are copied with verified SHA-256 values into `audio/voice-auditions/`; `manifest.json` records candidate, request result, duration, slot, format, cost estimate and pending human review. They are audition samples only, not approved episode audio.
- Estimated matrix cost is $0.12396; including the earlier VO002/Rizky audition, total estimated spend is $0.12918 against the owner-approved $0.50 cap. Provider-reported billing has not been independently retrieved, so these remain estimates.
- Six samples exceed their authored slots: VO007/Joko with Dewi and Rizky (2.16s vs 2s), VO032/Warga 01 with Rizky (3.048s vs 3s), and VO094/Warga 03 with Ayu, Dewi and Rizky (5.64s, 5.688s and 5.184s vs 4s). No timeline interval was changed. Resolve voice assignment and report the exact-timing conflicts during human review before full-cue synthesis.
- P06.01 and P06.02 are complete with the committed matrix, manifest and owner-approved mapping. The dry-run full-cue estimate is $0.36392 total, including prior auditions, with a $0.05 reserve under the $0.50 cap. P06.03 full-cue generation and P06 audio acceptance remain not run. All non-TTS HOLD items remain unchanged.

## Owner mandate — avoid repeated generation
Generate once, reuse across renders and devices. Freeze approved voice mappings and request settings before batch synthesis. Preserve validated audition assets when suitable. Check durable cache and verified request/output hashes before every paid request; serialize identical requests and refuse ambiguous recovered provenance. Visual edits must never invalidate audio. Regenerate only explicitly identified defective or changed cues, with documented reason and remaining approved budget. No automatic paid retries after ambiguous request outcomes; reconcile first. Enforce cumulative episode spending cap before batch execution. Avoid repeated auditions, redundant LLM analysis and rerunning valid checks. Retain existing approval gates; this mandate does not authorize additional spending.
