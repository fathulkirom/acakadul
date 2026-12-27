# EP001 — TTS provider addendum (macOS)

Owner requests adding OpenRouter as an optional TTS provider alongside existing Google WaveNet. This is a specification addition, not authorization to synthesize, install dependencies, spend money, or render. Existing story, voice direction, timeline and HOLD gates remain authoritative.

## Work package TTS-OR-01
- Inventory existing TTS engines/adapters before implementing; reuse them rather than duplicate. Keep WaveNet available. Owner authorizes Codex to select any available compatible TTS model/provider without separate model-selection approval; prefer natural Indonesian speech, voice consistency, low cost and speed.
- Verify OpenRouter official documentation and available model capabilities for actual speech/audio output, supported endpoint, authentication, Indonesian language, voices, formats, pricing and usage limits. Audio input or text-only capability is insufficient. If no suitable model is available, mark OpenRouter BLOCKED and retain WaveNet; never invent an endpoint or model ID.
- Expose a provider-neutral interface accepting text, language, voice, pace and supported prosody settings; return audio, duration, format, provider/model identity and usage metadata. Unsupported controls must be explicit, not silently ignored.
- Use OPENROUTER_API_KEY from environment or secure local storage; never commit secrets or log them. Model/provider selection is delegated to Codex; record the selection and rationale. No silent mid-episode voice change or unauthorized paid fallback. Require owner approval for live requests and enforce a cost ceiling.
- Cache by normalized text, provider/model, voice, settings and adapter version. Use atomic writes, bounded retries and validated audio. Reuse the same approved audio files and checksum manifest on Windows and macOS; do not synthesize twice.
- Measure actual decoded audio duration and derive alignment timestamps; do not fabricate word timings. Normalize audio consistently with existing production specification. Any timing conflict must be reported, not silently change the story or approved timeline.

## Acceptance criteria
1. Offline mock tests cover success, unsupported capability, invalid audio, authentication failure, rate limit, timeout, cache hit, budget denial and no silent fallback.
2. Model/endpoint and cost evidence documented before live testing; no API calls until separately authorized.
3. Shared audio manifest includes SHA-256, duration, sample rate, voice and provider/model provenance; both platforms consume identical approved assets.
4. Existing WaveNet workflow remains compatible. No new visual generator or changes to screenplay, storyboard or main branch.
5. Status: specification added; implementation and live validation NOT_RUN. Existing HOLD remains in effect.

## Owner authorization — model selection
Model choice is unrestricted among verified compatible TTS models, including OpenRouter. This specific authorization supersedes the general model-selection restriction in AGENTS.md only for TTS; coding-agent models are unaffected. Existing spending, installation, live synthesis and rendering gates remain. Freeze the chosen voice/model for approved episode audio and share identical assets across devices.
