import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';
import timeline from '../TIMELINE.json' with { type: 'json' };

const credentialPath = join(homedir(), '.config', 'acakadul', 'openrouter.json');
const outputDir = join(homedir(), 'Library', 'Caches', 'acakadul', 'tts');
const cueId = process.argv[2] ?? 'VO002';
const model = 'inworld/inworld-tts-2';
const voice = process.env.ACAKADUL_TTS_VOICE ?? 'Rizky';
const instructions = 'Speak in natural Indonesian with a clear everyday Jakarta accent. Young adult man, warm and deep, conversational and lightly wry. Narrate closely and calmly, with natural Indonesian phrasing; preserve the supplied words exactly.';
const priceUsdPerMillionCharacters = 20;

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
  await mkdir(outputDir, { recursive: true, mode: 0o700 });
  const target = join(outputDir, `${cueId}-${voice}.mp3`);
  const temporary = `${target}.${process.pid}.tmp`;
  await writeFile(temporary, audio, { mode: 0o600, flag: 'wx' });
  let probe;
  try {
    probe = JSON.parse(execFileSync('ffprobe', [
      '-v', 'error', '-select_streams', 'a:0',
      '-show_entries', 'stream=sample_rate,channels',
      '-show_entries', 'format=duration', '-of', 'json', temporary,
    ], { encoding: 'utf8' }));
  } catch {
    await import('node:fs/promises').then(({ unlink }) => unlink(temporary).catch(() => {}));
    throw new Error('Local ffprobe could not decode the MP3 audition');
  }
  await rename(temporary, target);
  const stream = probe.streams?.[0] ?? {};
  const measured = {
    sampleRate: Number(stream.sample_rate) || null,
    channels: stream.channels ?? null,
    durationSeconds: Number(probe.format?.duration) || null,
  };
  process.stdout.write(JSON.stringify({
    provider: 'OpenRouter', model, cue_id: cueId, speaker: speech.speaker,
    voice, input: cue.content, output_path: target, sha256,
    bytes: audio.length, estimated_characters: estimatedCharacters,
    estimated_cost_usd: estimatedCostUsd, ...measured,
    slot_seconds: (speech.slot_end_sample - speech.slot_start_sample) / timeline.audio_hz,
  }, null, 2) + '\n');
}

main().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
