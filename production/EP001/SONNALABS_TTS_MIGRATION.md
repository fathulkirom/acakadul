# EP001 — SonnaLabs / HeyGen Voice migration

Status: provider and model selected by owner on 2026-12-28. Shared provider policy for all episodes is `docs/specifications/SONNALABS-TTS-PROVIDER.md`; this file records the EP001-specific migration. Credential, voice audition, verified credit ceiling, and live synthesis remain pending.

## Owner selection

- Provider: SonnaLabs REST API, using HeyGen voices. The provider default is series-wide; episode-specific approval is still required.
- Model: `heygen-voice` (owner selected over HeyGen Voice Turbo).
- Owner stated a new maximum of USD 0.50 for EP001. SonnaLabs bills credits, so this USD limit cannot safely be converted into an enforceable credit ceiling without the owner's account-specific credit purchase or plan rate. No live request is authorized until that conversion is recorded. OpenRouter's previous USD estimate is not SonnaLabs usage.
- The existing OpenRouter voice map is not valid for HeyGen. Do not reuse its voice IDs or call its auditions final. Build and approve a new ten-identity mapping from SonnaLabs' current HeyGen voice catalog and locally auditioned samples.
- Story, spoken text, character identity, and authored cue timestamps remain unchanged. Resolve duration conflicts only through the existing owner-approved alignment/timing-review process.

## Verified API contract

- Synthesis endpoint: `POST https://api.sonnalabs.app/api/v1/tts/synthesize`.
- Authentication: `Authorization: Bearer sona_sk_...`; store outside Git in `~/.config/acakadul/sonnalabs.json` with mode 0600 using `pipeline/store-sonnalabs-key.sh`.
- Request selects `ttsModel: "heygen-voice"`, a HeyGen voice ID, text, and `language_code: "id"`. Voice ID determines the serving provider, so the adapter must reject IDs not verified as HeyGen.
- HeyGen Voice costs 1,000 credits per 1,000 characters, prorated per character; the developer API applies a 7% credit discount. Requests allow up to 5,000 characters. Output is MP3. Speed and pitch are unsupported and must not be sent or silently claimed as applied.
- Response gives a temporary audio URL and remaining credits. Download immediately and checksum/cache locally; API output is deleted after 24 hours.
- Shared API limit is 30 speech requests/minute. Synthesis must be serialized and honor `Retry-After`; never automatically retry an ambiguous post-submit timeout.
- HeyGen Voice requires a paid plan or positive PAYG credits. Confirm the account can use the model before any synthesis.

## Work to resume after the spend ceiling is enforceable

1. Resolve USD 0.50 to an explicit, owner-account-backed credit cap before a paid call. Reserve budget for the complete audition and final episode batch; budget denial must fail closed.
2. Query the HeyGen voice catalog using the local credential and save non-secret catalog metadata with retrieval date and voice IDs.
3. Create one small audition matrix covering all ten timeline identities using only HeyGen voices. Record request/output hashes, exact credits, decoded duration, and authored slot. Do not synthesize all 101 cues before owner approves the mapping and audition quality.
4. Integrate the shared adapter at `production/shared/sonnalabs/client.mjs` into EP001's cue pipeline; complete offline mock coverage, atomic episode cache/credit-ledger wiring, and MP3 decode checks before live synthesis. Unsupported speed/pitch must remain explicit and there must be no silent OpenRouter fallback.
5. After the owner approves a new voice map and credit use, synthesize only missing approved cues, align durations, and keep existing quality gates and production HOLDs.

## Official references

- [SonnaLabs Speech API](https://docs.sonnalabs.app/api-reference/tts-models/speech-api)
- [SonnaLabs HeyGen Voice](https://docs.sonnalabs.app/api-reference/tts-models/heygen/heygen-voice)
- [SonnaLabs Credits & Pricing](https://docs.sonnalabs.app/developer/credits-pricing)
- [SonnaLabs API authentication](https://docs.sonnalabs.app/developer/authentication)
