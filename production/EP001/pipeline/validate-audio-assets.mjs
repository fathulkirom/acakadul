import { createHash } from 'node:crypto';
import { spawn } from 'node:child_process';
import { lstat, readFile, readdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

import { sc01 } from '../scene01.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const audioRoot = path.join(root, 'audio');
const sampleRate = 48000;
const bytesPerPcmSample = 2;
const errors = [];
let decodedCount = 0;

function fail(message) {
  errors.push(message);
}

async function json(relative) {
  return JSON.parse(await readFile(path.join(root, relative), 'utf8'));
}

function decodeSampleCount(file) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.env.FFMPEG_PATH || 'ffmpeg', [
      '-v', 'error', '-i', file, '-map', '0:a:0', '-f', 's16le',
      '-acodec', 'pcm_s16le', '-ar', String(sampleRate), '-ac', '1', 'pipe:1',
    ], { shell: false, stdio: ['ignore', 'pipe', 'pipe'] });
    let byteCount = 0;
    let stderr = '';
    child.stdout.on('data', (chunk) => { byteCount += chunk.length; });
    child.stderr.on('data', (chunk) => {
      if (stderr.length < 4096) stderr += chunk.toString('utf8').slice(0, 4096 - stderr.length);
    });
    child.once('error', reject);
    child.once('close', (code, signal) => {
      if (code !== 0) return reject(new Error(`ffmpeg exit=${code} signal=${signal}: ${stderr.trim()}`));
      if (byteCount % bytesPerPcmSample !== 0) return reject(new Error(`odd PCM byte count ${byteCount}`));
      resolve(byteCount / bytesPerPcmSample);
    });
  });
}

function probeAudioStream(file) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.env.FFPROBE_PATH || 'ffprobe', [
      '-v', 'error', '-select_streams', 'a:0', '-show_entries',
      'stream=sample_rate,channels', '-of', 'json', file,
    ], { shell: false, stdio: ['ignore', 'pipe', 'pipe'] });
    let stdout = '';
    let stderr = '';
    child.stdout.on('data', (chunk) => { if (stdout.length < 16384) stdout += chunk.toString('utf8'); });
    child.stderr.on('data', (chunk) => {
      if (stderr.length < 4096) stderr += chunk.toString('utf8').slice(0, 4096 - stderr.length);
    });
    child.once('error', reject);
    child.once('close', (code, signal) => {
      if (code !== 0) return reject(new Error(`ffprobe exit=${code} signal=${signal}: ${stderr.trim()}`));
      try {
        const stream = JSON.parse(stdout).streams?.[0];
        if (!stream) return reject(new Error('no audio stream'));
        resolve({ sampleRate: Number(stream.sample_rate), channels: Number(stream.channels) });
      } catch (error) {
        reject(error);
      }
    });
  });
}

const timeline = await json('TIMELINE.json');
const voiceMap = await json('audio/voice-map.json');
const speech = timeline.audio?.speech;
if (!Array.isArray(speech)) throw new Error('TIMELINE.json audio.speech is missing');
if (voiceMap.status !== 'owner_approved') fail('voice map is not owner_approved');
if (voiceMap.provider !== 'OpenRouter' || voiceMap.model !== 'inworld/inworld-tts-2') fail('voice map provider/model mismatch');

const speechById = new Map(speech.map((cue) => [cue.id, cue]));
const manifests = [
  { dir: 'cues', path: 'audio/cues/manifest.json', kind: 'primary', expected: speech.length },
  { dir: 'alternate-takes', path: 'audio/alternate-takes/manifest.json', kind: 'alternate', expected: null },
  { dir: 'voice-auditions', path: 'audio/voice-auditions/manifest.json', kind: 'audition', expected: 33 },
];
const manifestCostTotals = {};

for (const spec of manifests) {
  const manifest = await json(spec.path);
  if (!Array.isArray(manifest.entries)) {
    fail(`${spec.path}: entries missing`);
    continue;
  }
  if (spec.expected !== null && manifest.entries.length !== spec.expected) {
    fail(`${spec.path}: expected ${spec.expected} entries, found ${manifest.entries.length}`);
  }
  if (spec.kind !== 'audition' && spec.kind !== 'alternate') {
    if (manifest.provider !== 'OpenRouter' || manifest.model !== 'inworld/inworld-tts-2') {
      fail(`${spec.path}: provider/model mismatch`);
    }
  }
  manifestCostTotals[spec.kind] = manifest.entries.reduce(
    (sum, entry) => sum + (Number(entry.estimated_cost_usd) || 0), 0,
  );

  const ids = new Set();
  const manifestFiles = new Set();
  for (const entry of manifest.entries) {
    const key = spec.kind === 'audition'
      ? `${entry.cue_id}:${entry.voice}`
      : spec.kind === 'alternate' ? `${entry.cue_id}:${entry.file}` : entry.cue_id;
    if (ids.has(key)) fail(`${spec.path}: duplicate entry ${key}`);
    ids.add(key);
    if (typeof entry.file !== 'string' || path.basename(entry.file) !== entry.file) {
      fail(`${spec.path}: unsafe or missing filename for ${key}`);
      continue;
    }
    if (manifestFiles.has(entry.file)) fail(`${spec.path}: duplicate filename ${entry.file}`);
    manifestFiles.add(entry.file);
    const file = path.join(audioRoot, spec.dir, entry.file);
    let data;
    try {
      data = await readFile(file);
    } catch (error) {
      fail(`${spec.path}: missing ${entry.file}: ${error.message}`);
      continue;
    }
    const digest = createHash('sha256').update(data).digest('hex');
    const expectedHash = entry.output_sha256 || entry.sha256;
    if (digest !== expectedHash) fail(`${spec.path}: SHA-256 mismatch ${entry.file}`);
    if (entry.bytes !== undefined && data.length !== entry.bytes) fail(`${spec.path}: byte count mismatch ${entry.file}`);
    const fileStat = await lstat(file);
    if (!fileStat.isFile()) fail(`${spec.path}: not a regular file ${entry.file}`);
    if (entry.sample_rate !== sampleRate || entry.channels !== 1) fail(`${spec.path}: expected 48 kHz mono ${entry.file}`);

    const cue = speechById.get(entry.cue_id);
    if (spec.kind !== 'audition' && !cue) fail(`${spec.path}: unknown timeline cue ${entry.cue_id}`);
    if (cue && spec.kind !== 'audition') {
      if (entry.speaker !== cue.speaker) fail(`${spec.path}: speaker mismatch for ${entry.cue_id}`);
      if (entry.slot_start_sample !== cue.slot_start_sample || entry.slot_end_sample !== cue.slot_end_sample) {
        fail(`${spec.path}: slot boundary mismatch for ${entry.cue_id}`);
      }
    }
    if (spec.kind === 'primary' && voiceMap.mapping?.[entry.identity] !== entry.voice) {
      fail(`${spec.path}: voice map mismatch for ${entry.cue_id} (${entry.identity}/${entry.voice})`);
    }

    try {
      const source = await probeAudioStream(file);
      if (source.sampleRate !== sampleRate || source.channels !== 1) {
        fail(`${spec.path}: source stream is ${source.sampleRate} Hz/${source.channels}ch, expected 48000 Hz/1ch: ${entry.file}`);
      }
      const actualSamples = await decodeSampleCount(file);
      decodedCount += 1;
      if (entry.actual_sample_count !== undefined && actualSamples !== entry.actual_sample_count) {
        fail(`${spec.path}: decoded sample count mismatch ${entry.file}: manifest=${entry.actual_sample_count} actual=${actualSamples}`);
      }
      if (entry.duration_seconds !== undefined) {
        const declaredSamples = Math.round(entry.duration_seconds * sampleRate);
        if (Math.abs(actualSamples - declaredSamples) > 1152) {
          fail(`${spec.path}: declared duration differs from decoded PCM ${entry.file}`);
        }
      }
      if (cue && spec.kind !== 'audition') {
        const slotSamples = cue.slot_end_sample - cue.slot_start_sample;
        const expectedStatus = actualSamples <= slotSamples ? 'within_slot' : 'over_slot';
        if (entry.duration_status !== undefined && entry.duration_status !== expectedStatus) {
          fail(`${spec.path}: duration status mismatch ${entry.file}, expected ${expectedStatus}`);
        }
      }
    } catch (error) {
      fail(`${spec.path}: decode failed ${entry.file}: ${error.message}`);
    }
  }
  const diskFiles = (await readdir(path.join(audioRoot, spec.dir)))
    .filter((name) => name.toLowerCase().endsWith('.mp3'));
  for (const name of diskFiles) if (!manifestFiles.has(name)) fail(`${spec.path}: unmanifested file ${name}`);
  for (const name of manifestFiles) if (!diskFiles.includes(name)) fail(`${spec.path}: listed file is absent from directory ${name}`);
}

const costLedger = await json('audio/cost-ledger.json');
const activeManifest = await json('audio/active-take-map.json');
const activeById = new Map((activeManifest.entries ?? []).map((entry) => [entry.cue_id, entry]));
if (activeManifest.entries?.length !== speech.length) fail(`audio/active-take-map.json: expected ${speech.length} entries, found ${activeManifest.entries?.length ?? 0}`);
if (activeById.size !== speech.length) fail('audio/active-take-map.json: cue IDs must be unique and cover all speech cues');
for (const cue of speech) {
  const entry = activeById.get(cue.id);
  if (!entry) { fail(`audio/active-take-map.json: active take missing for ${cue.id}`); continue; }
  const relative = path.normalize(entry.file ?? '');
  const allowed = relative.startsWith(`cues${path.sep}`) || relative.startsWith(`alternate-takes${path.sep}`);
  if (!allowed || relative.includes('..')) { fail(`audio/active-take-map.json: unsafe path for ${cue.id}`); continue; }
  if (cue.active_audio_file !== entry.file || cue.active_audio_sha256 !== entry.sha256) fail(`timeline active take mismatch for ${cue.id}`);
  if (cue.actual_samples !== entry.actual_samples || cue.actual_start_sample !== cue.slot_start_sample) fail(`timeline active sample measurement mismatch for ${cue.id}`);
  const file = path.join(audioRoot, relative);
  try {
    const data = await readFile(file);
    const digest = createHash('sha256').update(data).digest('hex');
    if (digest !== entry.sha256) fail(`active take SHA-256 mismatch for ${cue.id}`);
    if (data.length === 0) fail(`active take is empty for ${cue.id}`);
  } catch (error) { fail(`active take missing for ${cue.id}: ${error.message}`); }
  if (!Array.isArray(cue.phonemes)) fail(`timeline phoneme intervals missing for ${cue.id}`);
  else {
    let previousStart = -1;
    for (const item of cue.phonemes) {
      if (!Number.isInteger(item.start_sample) || !Number.isInteger(item.end_sample) || item.start_sample < cue.slot_start_sample || item.end_sample <= item.start_sample) {
        fail(`invalid phoneme interval for ${cue.id}`); break;
      }
      if (item.start_sample < previousStart) { fail(`phoneme intervals out of order for ${cue.id}`); break; }
      previousStart = item.start_sample;
      if (!['REST','MBP','FV','SZ','A','I','U','O','E'].includes(item.viseme)) fail(`invalid phoneme viseme for ${cue.id}`);
    }
  }
}
const manifestCostByLedgerKey = {
  voice_auditions: manifestCostTotals.audition,
  episode_cues: manifestCostTotals.primary,
  alternate_takes: manifestCostTotals.alternate,
};
for (const [key, manifestEstimate] of Object.entries(manifestCostByLedgerKey)) {
  const ledgerEstimate = costLedger.manifest_estimates_usd?.[key];
  if (typeof ledgerEstimate !== 'number' || Math.abs(ledgerEstimate - manifestEstimate) > 1e-8) {
    fail(`audio/cost-ledger.json: ${key} estimate does not match manifest (${ledgerEstimate} vs ${manifestEstimate})`);
  }
}
const manifestCostTotal = Object.values(manifestCostByLedgerKey).reduce((sum, value) => sum + value, 0);
const cumulativeEstimate = manifestCostTotal + costLedger.prior_local_audition_usd;
if (Math.abs(cumulativeEstimate - costLedger.cumulative_estimate_usd) > 1e-8) {
  fail(`audio/cost-ledger.json: cumulative estimate mismatch (${costLedger.cumulative_estimate_usd} vs ${cumulativeEstimate})`);
}
if (cumulativeEstimate > costLedger.hard_cap_usd) {
  fail(`audio/cost-ledger.json: estimated cumulative spend ${cumulativeEstimate} exceeds cap ${costLedger.hard_cap_usd}`);
}
if (Math.abs(costLedger.remaining_estimate_usd - (costLedger.hard_cap_usd - cumulativeEstimate)) > 1e-8) {
  fail('audio/cost-ledger.json: remaining estimate mismatch');
}

const primary = await json('audio/cues/manifest.json');
const primaryIds = new Set(primary.entries.map((entry) => entry.cue_id));
for (const cue of speech) if (!primaryIds.has(cue.id)) fail(`primary cue missing: ${cue.id}`);

// The original cache and its ledger remain archival validation inputs.
const replacement = sc01.narration;
try {
  const file = path.join(audioRoot, replacement.file);
  const data = await readFile(file);
  const digest = createHash('sha256').update(data).digest('hex');
  if (digest !== replacement.sha256 || data.length !== replacement.bytes) fail('SC01 upload checksum/size mismatch');
  const stream = await probeAudioStream(file);
  if (stream.sampleRate !== replacement.source_hz || stream.channels !== replacement.source_channels) fail('SC01 upload source format mismatch');
  if (await decodeSampleCount(file) !== replacement.decoded_samples) fail('SC01 decoded PCM duration mismatch');
  const retired = speech.filter(c => c.slot_start_sample < sc01.end_frame * sampleRate / timeline.fps).map(c=>c.id);
  if (JSON.stringify(retired) !== JSON.stringify(sc01.retired_cue_ids)) fail('SC01 retired cue list differs from baseline');
  if (replacement.start_sample + replacement.decoded_samples !== replacement.end_sample || replacement.end_sample > sc01.end_frame * sampleRate / timeline.fps) fail('SC01 narration range invalid');
} catch (error) { fail('SC01 upload validation failed: ' + error.message); }
const summary = {
  passed: errors.length === 0,
  primary_cues: primary.entries.length,
  alternates: (await json('audio/alternate-takes/manifest.json')).entries.length,
  auditions: (await json('audio/voice-auditions/manifest.json')).entries.length,
  decoded_files: decodedCount,
  archived_active_takes: activeById.size,
  active_takes: activeById.size - sc01.retired_cue_ids.length + 1,
  sc01_upload_sha256: replacement.sha256,
  sc01_decoded_samples: replacement.decoded_samples,
  alignment_manual_review_required: timeline.audio?.alignment?.manual_review_required?.length ?? null,
  cumulative_tts_estimate_usd: Number(cumulativeEstimate.toFixed(5)),
  hard_cap_usd: costLedger.hard_cap_usd,
  sample_rate_hz: sampleRate,
  channels: 1,
  errors,
};
console.log(JSON.stringify(summary, null, 2));
if (errors.length) process.exitCode = 1;
