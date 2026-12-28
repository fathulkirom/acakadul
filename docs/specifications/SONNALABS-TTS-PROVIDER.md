# Series TTS provider — SonnaLabs / HeyGen Voice

Status: owner-selected series default on 2026-12-28. This policy covers every ACAKADUL episode package, current and future. Each episode still owns its own speech timeline, voice auditions, voice-map approval, credit cap, audio manifest, alignment, and quality gates. Selecting the shared provider does not approve synthesis or episode audio.

## Shared provider settings

- Provider: SonnaLabs REST API.
- Model: HeyGen Voice (`heygen-voice`), spoken language `id` for Indonesian lines.
- Shared credential location: `~/.config/acakadul/sonnalabs.json` (mode 0600), stored with `npm run tts:sonnalabs:store-key`. Never commit the key or pass it in chat or command arguments.
- Synthesis uses `POST https://api.sonnalabs.app/api/v1/tts/synthesize`. The response's temporary MP3 URL must be downloaded and verified immediately; URLs expire within 24 hours.
- Shared implementation: `production/shared/sonnalabs/client.mjs`. The owner-provided sample uses `eleven-v3`; this series is configured for `heygen-voice` and HeyGen catalog voice IDs.
- HeyGen voice catalog and voice IDs are provider-wide, but character-to-voice mapping is episode-specific. Verify each voice ID belongs to HeyGen and audition every episode's identities before approval.
- API accepts at most 5,000 characters per request and charges 1,000 credits per 1,000 characters before the developer-key discount. Speed and pitch are unsupported; adapters must report them as unsupported and never claim they were applied.

## Episode boundaries

- The shared adapter and key may serve any episode, but every episode must supply its own timeline, selected voice IDs, exact text, title/episode label, and explicit maximum credit reservation before synthesis.
- Do not carry the EP001 $0.50 ceiling to another episode. The owner must set a separate spend cap for each episode and the adapter must translate it into a verified credit ceiling before any paid call.
- Cache keys and manifests include episode ID, cue ID, normalized text, provider, model, voice, language, adapter version, output hash, decoded duration, and exact credit usage. Never reuse a different episode's take based only on text or voice ID.
- Provider selection does not silently replace existing approved or in-progress audio. Each migration needs new audition evidence and an owner-approved episode voice map. No fallback to OpenRouter, Google, or another provider.
- Serialize requests and honor rate limits. A timeout after submission is billing-uncertain and blocks retry until reconciled.

## Readiness

The shared specification, credential-store command, and reusable request/download adapter are in place. Offline contract tests, live voice catalog, credit/USD conversion, provider audition, and per-episode voice approvals are not yet verified. No paid API calls are authorized by this provider selection alone. A SonnaLabs GET from this environment received Cloudflare Error 1010 (`browser_signature_banned`), whose response says not to retry; do not work around or retry it until SonnaLabs resolves access.

## Official references

- [SonnaLabs Speech API](https://docs.sonnalabs.app/api-reference/tts-models/speech-api)
- [SonnaLabs HeyGen Voice](https://docs.sonnalabs.app/api-reference/tts-models/heygen/heygen-voice)
- [SonnaLabs Credits & Pricing](https://docs.sonnalabs.app/developer/credits-pricing)
- [SonnaLabs API authentication](https://docs.sonnalabs.app/developer/authentication)
