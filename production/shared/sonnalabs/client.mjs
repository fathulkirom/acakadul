import { readFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';

const API_BASE = 'https://api.sonnalabs.app';
const MODEL = 'heygen-voice';
const MAX_TEXT_CHARS = 5000;
const KEY_PATH = join(homedir(), '.config', 'acakadul', 'sonnalabs.json');

export class SonnaLabsError extends Error {
  constructor(message, { status = null, billingUncertain = false, cause } = {}) {
    super(message, { cause });
    this.name = 'SonnaLabsError';
    this.status = status;
    this.billingUncertain = billingUncertain;
  }
}

export async function loadSonnaLabsApiKey(path = KEY_PATH) {
  let raw;
  try {
    raw = await readFile(path, 'utf8');
  } catch (cause) {
    throw new SonnaLabsError('SonnaLabs local credential is unavailable', { cause });
  }
  let config;
  try {
    config = JSON.parse(raw);
  } catch (cause) {
    throw new SonnaLabsError('SonnaLabs local credential file is invalid JSON', { cause });
  }
  if (typeof config.api_key !== 'string' || !config.api_key.startsWith('sona_sk_')) {
    throw new SonnaLabsError('SonnaLabs API key is missing or has an invalid format');
  }
  return config.api_key;
}

export function createSonnaLabsClient({ apiKey, fetchImpl = globalThis.fetch } = {}) {
  if (typeof apiKey !== 'string' || !apiKey.startsWith('sona_sk_')) {
    throw new SonnaLabsError('A SonnaLabs API key is required');
  }
  if (typeof fetchImpl !== 'function') throw new SonnaLabsError('Fetch implementation is unavailable');

  async function request(path, init = {}) {
    let response;
    try {
      response = await fetchImpl(`${API_BASE}${path}`, {
        ...init,
        headers: {
          authorization: `Bearer ${apiKey}`,
          accept: 'application/json',
          ...(init.body ? { 'content-type': 'application/json' } : {}),
          ...init.headers,
        },
        signal: init.signal ?? AbortSignal.timeout(90_000),
      });
    } catch (cause) {
      throw new SonnaLabsError('SonnaLabs request failed; do not retry a synthesis without reconciliation', {
        billingUncertain: init.method === 'POST', cause,
      });
    }
    return response;
  }

  return Object.freeze({
    async listHeyGenVoices() {
      const response = await request('/api/v1/tts/voices?provider=heygen', { method: 'GET' });
      if (!response.ok) throw new SonnaLabsError(`SonnaLabs voice catalog failed with HTTP ${response.status}`, { status: response.status });
      return response.json();
    },

    async getCredits() {
      const response = await request('/api/v1/user/credits', { method: 'GET' });
      if (!response.ok) throw new SonnaLabsError(`SonnaLabs credit lookup failed with HTTP ${response.status}`, { status: response.status });
      return response.json();
    },

    async synthesize({ episodeId, cueId, text, voiceId, maxEpisodeCredits, episodeCreditsUsed = 0, languageCode = 'id' }) {
      if (!/^[A-Z0-9][A-Z0-9_-]{0,31}$/i.test(episodeId ?? '')) throw new SonnaLabsError('A valid episodeId is required');
      if (!/^[A-Z0-9][A-Z0-9_-]{0,63}$/i.test(cueId ?? '')) throw new SonnaLabsError('A valid cueId is required');
      if (typeof text !== 'string' || !text.trim()) throw new SonnaLabsError('Speech text must be a non-empty string');
      if (text.length > MAX_TEXT_CHARS) throw new SonnaLabsError(`HeyGen Voice accepts at most ${MAX_TEXT_CHARS} characters per request`);
      if (typeof voiceId !== 'string' || !voiceId.trim()) throw new SonnaLabsError('A catalog-verified HeyGen voice ID is required');
      if (languageCode !== 'id') throw new SonnaLabsError('This production adapter currently accepts Indonesian language code id only');
      if (!Number.isSafeInteger(maxEpisodeCredits) || maxEpisodeCredits < 1) {
        throw new SonnaLabsError('A positive per-episode credit ceiling is required; USD-to-credit conversion is not inferred');
      }
      if (!Number.isSafeInteger(episodeCreditsUsed) || episodeCreditsUsed < 0) throw new SonnaLabsError('episodeCreditsUsed must be a non-negative integer');

      // Use the undiscounted published rate as the conservative preflight ceiling: 1 credit per character.
      const estimatedUpperBoundCredits = text.length;
      if (episodeCreditsUsed + estimatedUpperBoundCredits > maxEpisodeCredits) {
        throw new SonnaLabsError(`Credit budget denied for ${episodeId}/${cueId}: conservative estimate exceeds episode cap`);
      }

      const response = await request('/api/v1/tts/synthesize', {
        method: 'POST',
        body: JSON.stringify({
          text,
          voice: voiceId,
          ttsModel: MODEL,
          language_code: languageCode,
          title: `ACAKADUL ${episodeId} ${cueId}`,
        }),
      });
      if (!response.ok) {
        throw new SonnaLabsError(`SonnaLabs synthesis failed with HTTP ${response.status}; reconcile before retry`, {
          status: response.status, billingUncertain: true,
        });
      }

      let result;
      try {
        result = await response.json();
      } catch (cause) {
        throw new SonnaLabsError('SonnaLabs returned an unreadable synthesis response; reconcile before retry', { billingUncertain: true, cause });
      }
      let audioUrl;
      try {
        audioUrl = new URL(result.url);
      } catch (cause) {
        throw new SonnaLabsError('SonnaLabs returned an invalid temporary audio URL; reconcile before retry', { billingUncertain: true, cause });
      }
      if (audioUrl.protocol !== 'https:' || audioUrl.hostname !== 'cdn.sonnalabs.app' || !audioUrl.pathname.startsWith('/sonna/api-ephemeral/tts/')) {
        throw new SonnaLabsError('SonnaLabs returned an unexpected audio host/path; reconcile before retry', { billingUncertain: true });
      }

      let audioResponse;
      try {
        audioResponse = await fetchImpl(audioUrl, { method: 'GET', signal: AbortSignal.timeout(90_000) });
      } catch (cause) {
        throw new SonnaLabsError('Synthesis may be billed but temporary audio download failed; reconcile before retry', { billingUncertain: true, cause });
      }
      if (!audioResponse.ok) {
        throw new SonnaLabsError(`Synthesis may be billed but temporary audio download failed with HTTP ${audioResponse.status}`, { status: audioResponse.status, billingUncertain: true });
      }
      const audio = new Uint8Array(await audioResponse.arrayBuffer());
      const hasId3 = audio.length >= 3 && audio[0] === 0x49 && audio[1] === 0x44 && audio[2] === 0x33;
      const hasMpegFrameSync = audio.length >= 2 && audio[0] === 0xff && (audio[1] & 0xe0) === 0xe0;
      if (!hasId3 && !hasMpegFrameSync) {
        throw new SonnaLabsError('Downloaded output does not have an MP3 ID3 header; reconcile before retry', { billingUncertain: true });
      }
      return Object.freeze({
        episodeId,
        cueId,
        provider: 'SonnaLabs',
        model: MODEL,
        voiceId,
        languageCode,
        format: 'mp3',
        audio,
        remainingCredits: Number.isFinite(result.remainingCredits) ? result.remainingCredits : null,
        estimatedUpperBoundCredits,
      });
    },
  });
}
