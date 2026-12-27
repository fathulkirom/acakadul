import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, rename, stat, unlink, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { basename, join } from 'node:path';
import timeline from '../TIMELINE.json' with { type: 'json' };

const MODEL = 'inworld/inworld-tts-2';
const RATE_USD_PER_MILLION_CHARS = 20;
const MAX_AUDITION_ESTIMATE_USD = 0.15;
const APPROVED_CAP = timeline.audio.batch_spending_cap_usd;
const outputDir = join(homedir(), 'Library', 'Caches', 'acakadul', 'tts', 'voice-auditions');
const manifestPath = join(outputDir, 'manifest.json');
const credentialPath = join(homedir(), '.config', 'acakadul', 'openrouter.json');

const directions = {
  Rian: 'Natural everyday Indonesian. Young adult man, observant and relaxed; narrator is intimate and lightly wry, dialogue is more spontaneous. Keep one stable voice identity across both roles.',
  Damar: 'Natural everyday Indonesian. Middle-aged man, warm and measured, generous with restrained confidence; polite, no theatrical emphasis or caricature.',
  Joko: 'Natural everyday Indonesian. Mature man, low and relaxed, economical phrasing, dry humor with a small deadpan pause; no exaggerated comedy.',
  RT: 'Natural everyday Indonesian. Practical neighborhood leader, conversational pace, courteous and grounded; clear, not an announcement voice.',
  'Warga 01': 'Natural everyday Indonesian. Neighbor speaking to another person, curious and cautious, ordinary conversational delivery; no gossip caricature.',
  'Warga 02': 'Natural everyday Indonesian. Neighbor with a direct, familiar conversational tone, slightly brisk and concerned; no rumor-mongering caricature.',
  Ratih: 'Natural everyday Indonesian. Adult woman, clear and firm, warm but practical; restrained emphasis, no exaggerated anger.',
  Nisa: 'Natural everyday Indonesian. Young adult woman, considerate and sincere, a little worried but composed; gentle clarity, no childish delivery.',
  'Warga 03': 'Natural everyday Indonesian. Neighbor sharing uncertain news quietly, measured and conversational; preserve uncertainty without dramatic suspense.',
  'Warga 04': 'Natural everyday Indonesian. Neighbor reacting with restrained surprise, natural conversational cadence; no mockery or exaggerated gossip.',
};

function parseArgs(argv) {
  const options = { execute: false, budgetUsd: null };
  for (const argument of argv) {
    if (argument === '--execute') options.execute = true;
    else if (argument.startsWith('--budget-usd=')) options.budgetUsd = Number(argument.slice('--budget-usd='.length));
    else throw new Error(`Unsupported argument: ${argument}`);
  }
  return options;
}

function cueForSpeech(row) {
  const cue = timeline.cues[row.cue_index];
  if (!cue || typeof cue.content !== 'string') throw new Error(`Missing timeline text for ${row.id}`);
  return cue;
}

function buildMatrix() {
  const firstByIdentity = new Map();
  let rianDialogue = null;
  for (const row of timeline.audio.speech) {
    if (!firstByIdentity.has(row.voice_identity)) firstByIdentity.set(row.voice_identity, row);
    if (row.voice_identity === 'Rian' && row.speaker === 'Rian' && !rianDialogue) rianDialogue = row;
  }
  const voices = timeline.audio.voice_candidates.native_indonesian_candidates;
  if (voices.join(',') !== 'Ayu,Dewi,Rizky') throw new Error('Voice candidate set differs from the approved Indonesian audition set');
  const rows = [];
  for (const [identity, firstRow] of firstByIdentity) {
    const samples = [firstRow];
    if (identity === 'Rian' && rianDialogue) samples.push(rianDialogue);
    for (const speech of samples) {
      const cue = cueForSpeech(speech);
      const roleDirection = speech.speaker === 'Rian VO'
        ? `${directions.Rian} This take is narration.`
        : speech.speaker === 'Rian'
          ? `${directions.Rian} This take is character dialogue.`
          : directions[identity];
      for (const voice of voices) {
        const request = {
          model: MODEL,
          input: cue.content,
          voice,
          instructions: roleDirection,
          response_format: 'mp3',
        };
        const requestSha = createHash('sha256').update(JSON.stringify(request)).digest('hex');
        const characters = request.input.length + request.instructions.length;
        rows.push({
          identity,
          speech_id: speech.id,
          speaker: speech.speaker,
          voice,
          request,
          request_sha256: requestSha,
          estimated_characters: characters,
          estimated_cost_usd: characters * RATE_USD_PER_MILLION_CHARS / 1_000_000,
          slot_seconds: (speech.slot_end_sample - speech.slot_start_sample) / timeline.audio_hz,
        });
      }
    }
  }
  return rows;
}

function probeAudio(path) {
  return JSON.parse(execFileSync('ffprobe', [
    '-v', 'error', '-select_streams', 'a:0',
    '-show_entries', 'stream=codec_name,sample_rate,channels',
    '-show_entries', 'format=duration,size', '-of', 'json', path,
  ], { encoding: 'utf8' }));
}

async function loadManifest() {
  try {
    const manifest = JSON.parse(await readFile(manifestPath, 'utf8'));
    if (manifest.schema !== 1 || !Array.isArray(manifest.entries)) throw new Error('Unsupported voice audition manifest schema');
    return manifest;
  } catch (error) {
    if (error.code === 'ENOENT') return { schema: 1, entries: [] };
    throw new Error('Voice audition manifest is invalid; refusing to issue paid requests');
  }
}

async function saveManifest(manifest) {
  const temporary = `${manifestPath}.${process.pid}.tmp`;
  await writeFile(temporary, `${JSON.stringify(manifest, null, 2)}\n`, { mode: 0o600, flag: 'wx' });
  await rename(temporary, manifestPath);
}

async function existingAuditionEstimate() {
  const path = join(homedir(), 'Library', 'Caches', 'acakadul', 'tts', 'manifest.json');
  try {
    const manifest = JSON.parse(await readFile(path, 'utf8'));
    return (manifest.entries ?? []).reduce((total, entry) => total + (Number(entry.estimated_cost_usd) || 0), 0);
  } catch (error) {
    if (error.code === 'ENOENT' || error.status === 1) return 0;
    throw new Error('Could not read existing TTS spend estimate; refusing to calculate a new budget');
  }
}

function printableRow(row) {
  return {
    identity: row.identity,
    speech_id: row.speech_id,
    speaker: row.speaker,
    voice: row.voice,
    estimated_characters: row.estimated_characters,
    estimated_cost_usd: Number(row.estimated_cost_usd.toFixed(6)),
    slot_seconds: row.slot_seconds,
  };
}

async function writeAudioAtomically(path, buffer) {
  const temporary = `${path}.${process.pid}.tmp`;
  await writeFile(temporary, buffer, { mode: 0o600, flag: 'wx' });
  try {
    probeAudio(temporary);
    await rename(temporary, path);
  } catch (error) {
    await unlink(temporary).catch(() => {});
    throw error;
  }
}

async function run() {
  const options = parseArgs(process.argv.slice(2));
  const matrix = buildMatrix();
  const planEstimate = matrix.reduce((total, row) => total + row.estimated_cost_usd, 0);
  const priorEstimate = await existingAuditionEstimate();
  const manifest = await loadManifest();
  const cacheByHash = new Map(manifest.entries.map((entry) => [entry.request_sha256, entry]));
  const unpaid = matrix.filter((row) => !cacheByHash.has(row.request_sha256));
  const unpaidEstimate = unpaid.reduce((total, row) => total + row.estimated_cost_usd, 0);
  const priorMatrixEstimate = manifest.entries.reduce((total, entry) => total + (Number(entry.estimated_cost_usd) || 0), 0);
  const safetyReserve = Math.min(0.05, APPROVED_CAP * 0.1);
  const spendableEstimate = APPROVED_CAP - safetyReserve;

  process.stdout.write(`${JSON.stringify({
    mode: options.execute ? 'execute' : 'plan_only',
    model: MODEL,
    voices: timeline.audio.voice_candidates.native_indonesian_candidates,
    candidate_count: matrix.length,
    cached_count: matrix.length - unpaid.length,
    matrix_estimated_cost_usd: Number(planEstimate.toFixed(6)),
    current_audition_estimate_usd: Number(priorEstimate.toFixed(6)),
    previous_matrix_estimate_usd: Number(priorMatrixEstimate.toFixed(6)),
    pending_estimate_usd: Number(unpaidEstimate.toFixed(6)),
    approved_cap_usd: APPROVED_CAP,
    safety_reserve_usd: Number(safetyReserve.toFixed(4)),
    items: matrix.map(printableRow),
  }, null, 2)}\n`);

  if (!options.execute) return;
  if (!Number.isFinite(options.budgetUsd) || options.budgetUsd <= 0) throw new Error('Execution requires --budget-usd with the owner-approved cap');
  if (options.budgetUsd > APPROVED_CAP + 1e-9) throw new Error('Requested budget exceeds TIMELINE.json owner-approved cap');
  if (unpaidEstimate > MAX_AUDITION_ESTIMATE_USD + 1e-9) throw new Error('Voice matrix estimate exceeds its $0.15 audition guard');
  if (priorEstimate + unpaidEstimate > spendableEstimate + 1e-9) throw new Error('Voice audition would exceed the cap after reserving a safety margin');

  const credential = JSON.parse(await readFile(credentialPath, 'utf8'));
  if (typeof credential.api_key !== 'string' || !credential.api_key) throw new Error('OpenRouter credential missing from secure local storage');
  await mkdir(outputDir, { recursive: true, mode: 0o700 });
  let estimatedSpend = priorEstimate + priorMatrixEstimate;

  for (const row of matrix) {
    const cached = cacheByHash.get(row.request_sha256);
    if (cached) {
      if (cached.status === 'in_flight' || cached.status === 'billing_uncertain') {
        throw new Error(`Request ${row.speech_id}/${row.voice} may already be billed; manual reconciliation required`);
      }
      if (cached.status !== 'decoded') throw new Error(`Request ${row.speech_id}/${row.voice} is ${cached.status}; refusing automatic retry`);
      await stat(cached.output_path);
      const bytes = await readFile(cached.output_path);
      const checksum = createHash('sha256').update(bytes).digest('hex');
      if (checksum !== cached.output_sha256) throw new Error(`Cached checksum mismatch for ${row.speech_id}/${row.voice}`);
      probeAudio(cached.output_path);
      continue;
    }

    if (estimatedSpend + row.estimated_cost_usd > spendableEstimate + 1e-9) {
      throw new Error(`Spend guard stopped before ${row.speech_id}/${row.voice}; estimated total would cross reserved cap`);
    }
    const fileName = `${row.identity.replaceAll(' ', '-')}-${row.speech_id}-${row.voice}.mp3`;
    const outputPath = join(outputDir, fileName);
    const entry = {
      provider: 'OpenRouter', model: MODEL, identity: row.identity,
      cue_id: row.speech_id, speaker: row.speaker, voice: row.voice,
      request_sha256: row.request_sha256, output_path: outputPath,
      estimated_characters: row.estimated_characters,
      estimated_cost_usd: row.estimated_cost_usd,
      slot_seconds: row.slot_seconds,
      status: 'in_flight', billing_status: 'uncertain_until_response',
      human_review: 'pending',
      request_started_at: new Date().toISOString(),
    };
    manifest.entries.push(entry);
    cacheByHash.set(row.request_sha256, entry);
    await saveManifest(manifest);

    let response;
    try {
      response = await fetch('https://openrouter.ai/api/v1/audio/speech', {
        method: 'POST',
        headers: {
          authorization: `Bearer ${credential.api_key}`,
          'content-type': 'application/json',
          'http-referer': 'https://github.com/fathulkirom/acakadul',
          'x-title': 'ACAKADUL EP001 voice audition matrix',
        },
        body: JSON.stringify(row.request),
        signal: AbortSignal.timeout(90_000),
      });
    } catch (error) {
      entry.status = 'billing_uncertain';
      entry.error_class = error.name === 'TimeoutError' ? 'timeout_after_request_start' : 'network_failure_after_request_start';
      await saveManifest(manifest);
      throw new Error(`Request ${row.speech_id}/${row.voice} may have been billed; it was not retried`);
    }
    if (!response.ok) {
      const data = await response.json().catch(() => ({}));
      entry.status = 'billing_uncertain';
      entry.error_class = `provider_http_${response.status}`;
      await saveManifest(manifest);
      throw new Error(`OpenRouter request ${row.speech_id}/${row.voice} failed (${data.error?.code ?? `HTTP_${response.status}`}); no retry was attempted`);
    }

    const audio = Buffer.from(await response.arrayBuffer());
    if (audio.length < 256 || (audio.toString('ascii', 0, 3) !== 'ID3' && audio[0] !== 0xff)) {
      entry.status = 'validation_failed';
      entry.billing_status = 'response_received';
      await saveManifest(manifest);
      throw new Error(`OpenRouter returned invalid MP3 for ${row.speech_id}/${row.voice}; no retry was attempted`);
    }
    try {
      await writeAudioAtomically(outputPath, audio);
    } catch {
      entry.status = 'validation_failed';
      entry.billing_status = 'response_received';
      await saveManifest(manifest);
      throw new Error(`Local audio validation failed for ${row.speech_id}/${row.voice}; no retry was attempted`);
    }
    const probe = probeAudio(outputPath);
    entry.output_sha256 = createHash('sha256').update(audio).digest('hex');
    entry.bytes = audio.length;
    entry.sample_rate = Number(probe.streams?.[0]?.sample_rate) || null;
    entry.channels = probe.streams?.[0]?.channels ?? null;
    entry.duration_seconds = Number(probe.format?.duration) || null;
    entry.duration_status = entry.duration_seconds <= row.slot_seconds ? 'within_slot' : 'over_slot';
    entry.status = 'decoded';
    entry.billing_status = 'estimated';
    entry.completed_at = new Date().toISOString();
    estimatedSpend += row.estimated_cost_usd;
    await saveManifest(manifest);
    process.stdout.write(`${JSON.stringify({cue_id: row.speech_id, identity: row.identity, voice: row.voice, output: basename(outputPath), duration_seconds: entry.duration_seconds, slot_seconds: row.slot_seconds, estimated_cost_usd: Number(row.estimated_cost_usd.toFixed(6)), status: entry.status})}\n`);
  }

  process.stdout.write(`Voice audition matrix complete. Estimated TTS spend including existing audition: $${estimatedSpend.toFixed(4)}; owner cap $${APPROVED_CAP.toFixed(2)}.\n`);
}

run().catch((error) => {
  process.stderr.write(`${error.message}\n`);
  process.exitCode = 1;
});
