import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, rename, unlink, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { basename, join } from 'node:path';
import timeline from '../TIMELINE.json' with { type: 'json' };

const MODEL = 'inworld/inworld-tts-2';
const RATE_USD_PER_MILLION_CHARS = 20;
const CAP = timeline.audio.batch_spending_cap_usd;
const RESERVE = 0.05;
const projectAudioDir = new URL('../audio/cues/', import.meta.url).pathname;
const sharedManifestPath = join(projectAudioDir, 'manifest.json');
const cacheDir = join(homedir(), 'Library', 'Caches', 'acakadul', 'tts', 'episode');
const cacheManifestPath = join(cacheDir, 'manifest.json');
const credentialPath = join(homedir(), '.config', 'acakadul', 'openrouter.json');
const voiceMapPath = new URL('../audio/voice-map.json', import.meta.url).pathname;

const compactDirectionByIdentity = {
  Rian: 'Natural Indonesian, young adult man; observant, relaxed, conversational and lightly wry.',
  Damar: 'Natural Indonesian, middle-aged man; warm, measured, restrained confidence and polite.',
  Joko: 'Natural Indonesian, mature man; low relaxed voice, economical phrasing and dry humor.',
  RT: 'Natural Indonesian, practical neighborhood leader; courteous, grounded and clear.',
  'Warga 01': 'Natural Indonesian neighbor conversation; curious, cautious and ordinary, no caricature.',
  'Warga 02': 'Natural Indonesian neighbor conversation; direct, familiar, brisk and concerned, no caricature.',
  Ratih: 'Natural Indonesian adult woman; clear, firm, warm, practical and restrained.',
  Nisa: 'Natural Indonesian young adult woman; considerate, sincere, gently concerned and composed.',
  'Warga 03': 'Natural Indonesian neighbor conversation; measured and quietly uncertain, preserve uncertainty.',
  'Warga 04': 'Natural Indonesian neighbor conversation; restrained surprise, natural cadence, no mockery.',
};

const auditionDirectionByIdentity = {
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

function argsOf(argv) {
  const options = { execute: false, budgetUsd: null, voiceMap: voiceMapPath };
  for (const arg of argv) {
    if (arg === '--execute') options.execute = true;
    else if (arg.startsWith('--budget-usd=')) options.budgetUsd = Number(arg.slice(13));
    else if (arg.startsWith('--voice-map=')) options.voiceMap = arg.slice(12);
    else throw new Error(`Unsupported argument: ${arg}`);
  }
  return options;
}

function probe(path) {
  return JSON.parse(execFileSync('ffprobe', [
    '-v', 'error', '-select_streams', 'a:0',
    '-show_entries', 'stream=codec_name,sample_rate,channels',
    '-show_entries', 'format=duration,size', '-of', 'json', path,
  ], { encoding: 'utf8' }));
}

function decodedSampleCount(path, sampleRate, channels) {
  const pcm = execFileSync('ffmpeg', [
    '-v', 'error', '-i', path, '-f', 's16le', '-acodec', 'pcm_s16le',
    '-ar', String(sampleRate), '-ac', String(channels), '-',
  ], { maxBuffer: 32 * 1024 * 1024 });
  const frameBytes = channels * 2;
  if (pcm.length === 0 || pcm.length % frameBytes !== 0) throw new Error(`Decoded PCM has an invalid byte count for ${basename(path)}`);
  return pcm.length / frameBytes;
}

async function readManifest(path, label) {
  try {
    const value = JSON.parse(await readFile(path, 'utf8'));
    if (value.schema !== 1 || !Array.isArray(value.entries)) throw new Error('bad schema');
    return value;
  } catch (error) {
    if (error.code === 'ENOENT') return { schema: 1, entries: [] };
    throw new Error(`${label} manifest invalid; refusing paid synthesis`);
  }
}

async function saveAtomic(path, value, mode = 0o600) {
  const temporary = `${path}.${process.pid}.tmp`;
  await writeFile(temporary, `${JSON.stringify(value, null, 2)}\n`, { mode, flag: 'wx' });
  await rename(temporary, path);
}

async function priorEstimatedSpend() {
  const audition = await readManifest(join(homedir(), 'Library', 'Caches', 'acakadul', 'tts', 'manifest.json'), 'audition');
  const matrix = await readManifest(join(homedir(), 'Library', 'Caches', 'acakadul', 'tts', 'voice-auditions', 'manifest.json'), 'voice audition');
  const sum = (entries) => entries.reduce((total, entry) => total + (Number(entry.estimated_cost_usd) || 0), 0);
  return sum(audition.entries) + sum(matrix.entries);
}

async function reusableAuditions() {
  const audition = await readManifest(join(homedir(), 'Library', 'Caches', 'acakadul', 'tts', 'voice-auditions', 'manifest.json'), 'voice audition');
  return new Map(audition.entries.filter((entry) => entry.status === 'decoded' && entry.request_sha256 && entry.output_sha256).map((entry) => [entry.request_sha256, entry]));
}

function prepareRows(mapping) {
  const allowedVoices = timeline.audio.voice_candidates.native_indonesian_candidates;
  const identities = [...new Set(timeline.audio.speech.map((row) => row.voice_identity))];
  if (identities.some((identity) => !Object.hasOwn(mapping, identity))) throw new Error('Voice map does not cover every timeline identity');
  if (Object.keys(mapping).some((identity) => !identities.includes(identity))) throw new Error('Voice map contains an identity absent from timeline');
  for (const identity of identities) {
    if (!allowedVoices.includes(mapping[identity])) throw new Error(`Unsupported native Indonesian voice for ${identity}`);
  }
  const firstCueByIdentity = new Map();
  let rianDialogueId = null;
  for (const speech of timeline.audio.speech) {
    if (!firstCueByIdentity.has(speech.voice_identity)) firstCueByIdentity.set(speech.voice_identity, speech.id);
    if (speech.voice_identity === 'Rian' && speech.speaker === 'Rian' && !rianDialogueId) rianDialogueId = speech.id;
  }
  const auditionCueIds = new Set(firstCueByIdentity.values());
  if (rianDialogueId) auditionCueIds.add(rianDialogueId);
  return timeline.audio.speech.map((speech) => {
    const cue = timeline.cues[speech.cue_index];
    if (!cue || typeof cue.content !== 'string' || !cue.content.trim()) throw new Error(`Missing exact text for ${speech.id}`);
    const identity = speech.voice_identity;
    const direction = auditionCueIds.has(speech.id) ? auditionDirectionByIdentity[identity] : compactDirectionByIdentity[identity];
    const instructions = speech.speaker === 'Rian VO'
      ? `${direction} This take is narration.`
      : speech.speaker === 'Rian'
        ? `${direction} This take is character dialogue.`
        : direction;
    const request = { model: MODEL, input: cue.content, voice: mapping[identity], instructions, response_format: 'mp3' };
    const requestSha = createHash('sha256').update(JSON.stringify(request)).digest('hex');
    const slotSeconds = (speech.slot_end_sample - speech.slot_start_sample) / timeline.audio_hz;
    const estimatedCharacters = request.input.length + request.instructions.length;
    return { id: speech.id, identity, speaker: speech.speaker, voice: request.voice, cue, speech, request, requestSha, slotSeconds, estimatedCharacters, estimatedCostUsd: estimatedCharacters * RATE_USD_PER_MILLION_CHARS / 1_000_000 };
  });
}

async function writeValidatedAudio(target, bytes) {
  const temporary = `${target}.${process.pid}.tmp`;
  await writeFile(temporary, bytes, { mode: 0o600, flag: 'wx' });
  try {
    const metadata = probe(temporary);
    const stream = metadata.streams?.[0];
    if (stream?.codec_name !== 'mp3' || !Number(stream.sample_rate) || !stream.channels || !(Number(metadata.format?.duration) > 0)) throw new Error('Decoded stream is not valid MP3 audio');
    await rename(temporary, target);
    return metadata;
  } catch (error) {
    await unlink(temporary).catch(() => {});
    throw error;
  }
}

async function main() {
  const options = argsOf(process.argv.slice(2));
  const voiceMap = JSON.parse(await readFile(options.voiceMap, 'utf8'));
  if (voiceMap.schema !== 1 || voiceMap.provider !== 'OpenRouter' || voiceMap.model !== MODEL || !voiceMap.mapping) throw new Error('Voice-map schema/provider/model mismatch');
  const rows = prepareRows(voiceMap.mapping);
  const manifest = await readManifest(cacheManifestPath, 'episode cache');
  const cachedById = new Map(manifest.entries.map((entry) => [entry.cue_id, entry]));
  const auditionsByHash = await reusableAuditions();
  const reusableRows = rows.filter((row) => !cachedById.has(row.id) && auditionsByHash.has(row.requestSha));
  const reusableIds = new Set(reusableRows.map((row) => row.id));
  const pending = rows.filter((row) => !cachedById.has(row.id) && !reusableIds.has(row.id));
  const estimatedPendingUsd = pending.reduce((sum, row) => sum + row.estimatedCostUsd, 0);
  const priorUsd = await priorEstimatedSpend();
  const previousEpisodeUsd = manifest.entries.reduce((sum, entry) => sum + (Number(entry.estimated_cost_usd) || 0), 0);
  const totalEstimateUsd = priorUsd + previousEpisodeUsd + estimatedPendingUsd;
  const summary = {
    mode: options.execute ? 'execute' : 'plan_only',
    voice_map_status: voiceMap.status,
    cue_count: rows.length,
    cached_count: rows.length - pending.length,
    pending_count: pending.length,
    reusable_audition_count: reusableRows.length,
    pending_estimated_usd: Number(estimatedPendingUsd.toFixed(6)),
    audition_estimated_usd: Number(priorUsd.toFixed(6)),
    previous_episode_estimated_usd: Number(previousEpisodeUsd.toFixed(6)),
    total_estimated_usd: Number(totalEstimateUsd.toFixed(6)),
    owner_cap_usd: CAP,
    reserved_usd: RESERVE,
    cue_plan: rows.map((row) => ({ id: row.id, identity: row.identity, voice: row.voice, characters: row.estimatedCharacters, estimate_usd: Number(row.estimatedCostUsd.toFixed(6)), slot_seconds: row.slotSeconds })),
  };
  process.stdout.write(`${JSON.stringify(summary, null, 2)}\n`);
  if (!options.execute) return;
  if (voiceMap.status !== 'owner_approved') throw new Error('Full-cue synthesis requires owner-approved voice-map status');
  if (!Number.isFinite(options.budgetUsd) || options.budgetUsd <= 0 || options.budgetUsd > CAP) throw new Error('Execution requires --budget-usd within the owner-approved cap');
  if (totalEstimateUsd > CAP - RESERVE + 1e-9) throw new Error('Full batch estimate exceeds the approved cap after safety reserve');
  const credential = JSON.parse(await readFile(credentialPath, 'utf8'));
  if (typeof credential.api_key !== 'string' || !credential.api_key) throw new Error('OpenRouter credential unavailable in secure local storage');
  await mkdir(cacheDir, { recursive: true, mode: 0o700 });
  await mkdir(projectAudioDir, { recursive: true, mode: 0o700 });

  for (const row of rows) {
    const cached = cachedById.get(row.id);
    if (cached) {
      if (cached.request_sha256 !== row.requestSha) throw new Error(`Cached ${row.id} uses different text/voice/settings; refusing overwrite`);
      if (cached.status === 'in_flight' || cached.status === 'billing_uncertain') throw new Error(`${row.id} may have been billed; manual reconciliation required`);
      if (cached.status !== 'decoded') throw new Error(`${row.id} cache status ${cached.status}; refusing automatic retry`);
      const bytes = await readFile(cached.cache_path);
      if (createHash('sha256').update(bytes).digest('hex') !== cached.output_sha256) throw new Error(`Cached checksum mismatch for ${row.id}`);
      const cacheProbe = probe(cached.cache_path);
      const cacheSamples = decodedSampleCount(cached.cache_path, Number(cacheProbe.streams[0].sample_rate), Number(cacheProbe.streams[0].channels));
      if (cacheSamples !== cached.actual_sample_count) throw new Error(`Cached decoded sample count changed for ${row.id}`);
      continue;
    }

    const audition = auditionsByHash.get(row.requestSha);
    if (audition) {
      const source = await readFile(audition.output_path);
      if (createHash('sha256').update(source).digest('hex') !== audition.output_sha256) throw new Error(`Audition checksum mismatch for ${row.id}; refusing paid duplicate`);
      const destination = join(cacheDir, `${row.id}-${row.voice}.mp3`);
      const info = await writeValidatedAudio(destination, source);
      const stream = info.streams[0];
      const entry = {
        cue_id: row.id, identity: row.identity, speaker: row.speaker, voice: row.voice,
        provider: 'OpenRouter', model: MODEL, request_sha256: row.requestSha,
        output_sha256: audition.output_sha256, bytes: source.length,
        estimated_characters: row.estimatedCharacters, estimated_cost_usd: 0,
        source_audition_estimated_cost_usd: audition.estimated_cost_usd,
        slot_start_sample: row.speech.slot_start_sample, slot_end_sample: row.speech.slot_end_sample,
        slot_seconds: row.slotSeconds, cache_path: destination,
        sample_rate: Number(stream.sample_rate), channels: stream.channels,
        duration_seconds: Number(info.format.duration),
        actual_sample_count: decodedSampleCount(destination, Number(stream.sample_rate), Number(stream.channels)),
        duration_status: 'pending_measurement',
        status: 'decoded', billing_status: 'reused_approved_audition',
      };
      entry.duration_seconds = entry.actual_sample_count / entry.sample_rate;
      entry.duration_status = entry.duration_seconds <= row.slotSeconds ? 'within_slot' : 'over_slot';
      manifest.entries.push(entry);
      cachedById.set(row.id, entry);
      await saveAtomic(cacheManifestPath, manifest);
      continue;
    }

    const cachePath = join(cacheDir, `${row.id}-${row.voice}.mp3`);
    const entry = { cue_id: row.id, identity: row.identity, speaker: row.speaker, voice: row.voice, provider: 'OpenRouter', model: MODEL, request_sha256: row.requestSha, estimated_characters: row.estimatedCharacters, estimated_cost_usd: row.estimatedCostUsd, slot_start_sample: row.speech.slot_start_sample, slot_end_sample: row.speech.slot_end_sample, slot_seconds: row.slotSeconds, cache_path: cachePath, status: 'in_flight', billing_status: 'uncertain_after_request_start', started_at: new Date().toISOString() };
    manifest.entries.push(entry);
    cachedById.set(row.id, entry);
    await saveAtomic(cacheManifestPath, manifest);
    let response;
    try {
      response = await fetch('https://openrouter.ai/api/v1/audio/speech', {
        method: 'POST',
        headers: { authorization: `Bearer ${credential.api_key}`, 'content-type': 'application/json', 'http-referer': 'https://github.com/fathulkirom/acakadul', 'x-title': 'ACAKADUL EP001 approved speech synthesis' },
        body: JSON.stringify(row.request),
        signal: AbortSignal.timeout(90_000),
      });
    } catch (error) {
      entry.status = 'billing_uncertain';
      entry.error_class = error.name === 'TimeoutError' ? 'timeout_after_request_start' : 'network_failure_after_request_start';
      await saveAtomic(cacheManifestPath, manifest);
      throw new Error(`${row.id} request outcome uncertain; do not retry automatically`);
    }
    if (!response.ok) {
      entry.status = 'billing_uncertain';
      entry.error_class = `provider_http_${response.status}`;
      await saveAtomic(cacheManifestPath, manifest);
      throw new Error(`${row.id} failed with HTTP ${response.status}; no automatic retry`);
    }
    const bytes = Buffer.from(await response.arrayBuffer());
    if (bytes.length < 256 || (bytes.toString('ascii', 0, 3) !== 'ID3' && bytes[0] !== 0xff)) {
      entry.status = 'validation_failed';
      entry.billing_status = 'response_received';
      await saveAtomic(cacheManifestPath, manifest);
      throw new Error(`${row.id} response is not a valid MP3; no retry`);
    }
    let probeData;
    try { probeData = await writeValidatedAudio(cachePath, bytes); }
    catch { entry.status = 'validation_failed'; entry.billing_status = 'response_received'; await saveAtomic(cacheManifestPath, manifest); throw new Error(`${row.id} local decode failed; no retry`); }
    const stream = probeData.streams[0];
    const duration = Number(probeData.format.duration);
    const actualSamples = decodedSampleCount(cachePath, Number(stream.sample_rate), Number(stream.channels));
    entry.output_sha256 = createHash('sha256').update(bytes).digest('hex');
    entry.bytes = bytes.length;
    entry.sample_rate = Number(stream.sample_rate);
    entry.channels = stream.channels;
    entry.duration_seconds = duration;
    entry.actual_sample_count = actualSamples;
    entry.duration_seconds = actualSamples / Number(stream.sample_rate);
    entry.duration_status = entry.duration_seconds <= row.slotSeconds ? 'within_slot' : 'over_slot';
    entry.status = 'decoded';
    entry.billing_status = 'estimated';
    entry.completed_at = new Date().toISOString();
    await saveAtomic(cacheManifestPath, manifest);
    process.stdout.write(`${JSON.stringify({ cue_id: row.id, voice: row.voice, duration_seconds: duration, slot_seconds: row.slotSeconds, duration_status: entry.duration_status })}\n`);
  }

  const completeEntries = rows.map((row) => cachedById.get(row.id));
  const sharedEntries = [];
  for (const entry of completeEntries) {
    const name = `${entry.cue_id}-${entry.voice}.mp3`;
    const bytes = await readFile(entry.cache_path);
    const hash = createHash('sha256').update(bytes).digest('hex');
    if (hash !== entry.output_sha256) throw new Error(`Final cache checksum mismatch for ${entry.cue_id}`);
    const target = join(projectAudioDir, name);
    const temporary = `${target}.${process.pid}.tmp`;
    await writeFile(temporary, bytes, { flag: 'wx' });
    await rename(temporary, target);
    sharedEntries.push({ cue_id: entry.cue_id, identity: entry.identity, speaker: entry.speaker, voice: entry.voice, file: name, bytes: bytes.length, sha256: hash, sample_rate: entry.sample_rate, channels: entry.channels, duration_seconds: entry.duration_seconds, actual_sample_count: entry.actual_sample_count, slot_start_sample: entry.slot_start_sample, slot_end_sample: entry.slot_end_sample, slot_seconds: entry.slot_seconds, duration_status: entry.duration_status, provider: entry.provider, model: entry.model, estimated_cost_usd: entry.estimated_cost_usd });
  }
  await saveAtomic(sharedManifestPath, { schema: 1, provider: 'OpenRouter', model: MODEL, purpose: 'approved EP001 speech assets', entries: sharedEntries }, 0o644);
  process.stdout.write(`Shared audio manifest written: ${basename(sharedManifestPath)} (${sharedEntries.length} cues).\n`);
}

main().catch((error) => { process.stderr.write(`${error.message}\n`); process.exitCode = 1; });
