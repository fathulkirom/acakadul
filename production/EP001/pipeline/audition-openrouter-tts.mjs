import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, rename, stat, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';
import timeline from '../TIMELINE.json' with { type: 'json' };

const credentialPath = join(homedir(), '.config', 'acakadul', 'openrouter.json');
const outputDir = join(homedir(), 'Library', 'Caches', 'acakadul', 'tts');
const manifestPath = join(outputDir, 'manifest.json');
const cueId = process.argv[2] ?? 'VO002';
const model = 'inworld/inworld-tts-2';
const voice = process.env.ACAKADUL_TTS_VOICE ?? 'Rizky';
const instructions = 'Speak in natural Indonesian with a clear everyday Jakarta accent. Young adult man, warm and deep, conversational and lightly wry. Narrate closely and calmly, with natural Indonesian phrasing; preserve the supplied words exactly.';
const priceUsdPerMillionCharacters = 20;

async function probeAudio(path) {
  return JSON.parse(execFileSync('ffprobe', [
    '-v', 'error', '-select_streams', 'a:0',
    '-show_entries', 'stream=codec_name,sample_rate,channels',
    '-show_entries', 'format=duration,size', '-of', 'json', path,
  ], { encoding: 'utf8' }));
}

async function storeManifest(entry) {
  let manifest = { schema: 1, entries: [] };
  try {
    manifest = JSON.parse(await readFile(manifestPath, 'utf8'));
  } catch (error) {
    if (error.code !== 'ENOENT') throw new Error('TTS cache manifest is invalid; refusing to replace it');
  }
  if (manifest.schema !== 1 || !Array.isArray(manifest.entries)) {
    throw new Error('TTS cache manifest has an unsupported schema');
  }
  const entries = manifest.entries.filter((item) => !(item.cue_id === entry.cue_id && item.voice === entry.voice));
  entries.push(entry);
  const temporary = `${manifestPath}.${process.pid}.tmp`;
  await writeFile(temporary, `${JSON.stringify({ schema: 1, entries }, null, 2)}\n`, { mode: 0o600, flag: 'wx' });
  await rename(temporary, manifestPath);
}

async function main() {
  const speech = timeline.audio.speech.find((row) => row.id === cueId);
  if (!speech) throw new Error(`Unknown speech ID: ${cueId}`);
  const cue = timeline.cues[speech.cue_index];
  if (!cue || typeof cue.content !== 'string' || !cue.speaker) throw new Error(`Cue for ${cueId} has no spoken text`);
  const stored = JSON.parse(await readFile(credentialPath, 'utf8'));
  if (typeof stored.api_key !== 'string' || !stored.api_key) throw new Error('OpenRouter API key is missing from local credential storage');

  const estimatedCharacters = cue.content.length + instructions.length;
  const estimatedCostUsd = estimatedCharacters * priceUsdPerMillionCharacters / 1_000_000;
  if (estimatedCostUsd > 0.02) throw new Error('Audition estimate exceeds the $0.02 per-line guard');

  const request = { provider: 'OpenRouter', model, voice, instructions, input: cue.content, response_format: 'mp3' };
  const requestSha256 = createHash('sha256').update(JSON.stringify(request)).digest('hex');
  await mkdir(outputDir, { recursive: true, mode: 0o700 });
  const target = join(outputDir, `${cueId}-${voice}.mp3`);
  try {
    const manifest = JSON.parse(await readFile(manifestPath, 'utf8'));
    const cached = manifest.entries?.find((entry) => entry.cue_id === cueId && entry.voice === voice);
    if (cached) {
      if (cached.request_sha256 !== requestSha256) throw new Error('Cached cue exists for different request settings; refusing to overwrite');
      const currentHash = createHash('sha256').update(await readFile(target)).digest('hex');
      if (cached.output_sha256 !== currentHash) throw new Error('Cached cue checksum does not match manifest; refusing a duplicate paid request');
      const probe = await probeAudio(target);
      process.stdout.write(JSON.stringify({ ...cached, cache_hit: true, duration_seconds: Number(probe.format?.duration) || null }, null, 2) + '\n');
      return;
    }
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }

  try {
    await stat(target);
    const probe = await probeAudio(target);
    const localAudio = await readFile(target);
    const entry = {
      provider: 'OpenRouter', model, cue_id: cueId, speaker: speech.speaker,
      voice, request_sha256: requestSha256, output_path: target,
      output_sha256: createHash('sha256').update(localAudio).digest('hex'),
      bytes: localAudio.length, sample_rate: Number(probe.streams?.[0]?.sample_rate) || null,
      channels: probe.streams?.[0]?.channels ?? null,
      duration_seconds: Number(probe.format?.duration) || null,
      slot_seconds: (speech.slot_end_sample - speech.slot_start_sample) / timeline.audio_hz,
      estimated_cost_usd: estimatedCostUsd, cache_status: 'recovered_local_cache', human_review: 'pending',
    };
    await storeManifest(entry);
    process.stdout.write(JSON.stringify({ ...entry, cache_hit: true }, null, 2) + '\n');
    return;
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
  }

  const response = await fetch('https://openrouter.ai/api/v1/audio/speech', {
    method: 'POST',
    headers: {
      authorization: `Bearer ${stored.api_key}`,
      'content-type': 'application/json',
      'http-referer': 'https://github.com/fathulkirom/acakadul',
      'x-title': 'ACAKADUL EP001 TTS audition',
    },
    body: JSON.stringify({
      model,
      input: cue.content,
      voice,
      instructions,
      response_format: 'mp3',
    }),
    signal: AbortSignal.timeout(90_000),
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(`OpenRouter TTS request failed (${body.error?.code ?? `HTTP_${response.status}`})`);
  }
  const audio = Buffer.from(await response.arrayBuffer());
  if (audio.length < 256 || audio.toString('ascii', 0, 3) !== 'ID3' && audio[0] !== 0xff) {
    throw new Error('OpenRouter response does not look like MP3 audio');
  }
  const sha256 = createHash('sha256').update(audio).digest('hex');
  const temporary = `${target}.${process.pid}.tmp`;
  await writeFile(temporary, audio, { mode: 0o600, flag: 'wx' });
  let probe;
  try {
    probe = await probeAudio(temporary);
  } catch {
    await import('node:fs/promises').then(({ unlink }) => unlink(temporary).catch(() => {}));
    throw new Error('Local ffprobe could not decode the MP3 audition');
  }
  await rename(temporary, target);
  const stream = probe.streams?.[0] ?? {};
  const entry = {
    provider: 'OpenRouter', model, cue_id: cueId, speaker: speech.speaker,
    voice, request_sha256: requestSha256, output_path: target, output_sha256: sha256,
    bytes: audio.length, estimated_characters: estimatedCharacters,
    estimated_cost_usd: estimatedCostUsd,
    slot_seconds: (speech.slot_end_sample - speech.slot_start_sample) / timeline.audio_hz,
  };
  entry.sample_rate = Number(stream.sample_rate) || null;
  entry.channels = stream.channels ?? null;
  entry.duration_seconds = Number(probe.format?.duration) || null;
  entry.cache_status = 'synthesized';
  entry.human_review = 'pending';
  await storeManifest(entry);
  process.stdout.write(JSON.stringify(entry, null, 2) + '\n');
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
