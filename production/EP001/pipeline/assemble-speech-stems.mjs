import { createHash } from 'node:crypto';
import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { sc01, isRetiredSpeech, sc01RevisionPath, scene01PcmSample } from '../scene01.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const index = args.indexOf('--out-dir');
const outDir = resolve(index >= 0 ? args[index + 1] : '/tmp/acakadul-dialogue-stems');
const timeline = JSON.parse(await readFile(resolve(root, 'TIMELINE.json'), 'utf8'));
const activeMap = JSON.parse(await readFile(resolve(root, 'audio/active-take-map.json'), 'utf8'));
const speech = new Map(timeline.audio.speech.map((cue) => [cue.id, cue]));
const ffmpegPath = (process.env.PATH ?? '').split(':').map((part) => resolve(part, 'ffmpeg')).find(existsSync);
const ffprobePath = (process.env.PATH ?? '').split(':').map((part) => resolve(part, 'ffprobe')).find(existsSync);
if (!ffmpegPath) throw new Error('FFmpeg is not present on PATH');
if (!ffprobePath) throw new Error('FFprobe is not present on PATH');
if (timeline.audio_hz !== 48000 || timeline.audio.master_channels !== 2) throw new Error('Expected the authoritative 48 kHz stereo master format');
const masterSamples = timeline.audio.master_samples_per_channel;
const stemMixes = {
  narrator: new Int32Array(masterSamples),
  dialogue: new Int32Array(masterSamples),
};
const stemClips = { narrator: 0, dialogue: 0 };
const hash = (bytes) => createHash('sha256').update(bytes).digest('hex');
const decoded = [];
for (const entry of activeMap.entries) {
  const cue = speech.get(entry.cue_id);
  if (!cue) throw new Error(`Missing timeline cue ${entry.cue_id}`);
  if (cue.active_audio_file !== entry.file || cue.active_audio_sha256 !== entry.sha256) throw new Error(`Active take mismatch for ${entry.cue_id}`);
  const path = resolve(root, 'audio', entry.file);
  const source = await readFile(path);
  if (hash(source) !== entry.sha256) throw new Error(`Source checksum mismatch for ${entry.cue_id}`);
  const start = cue.actual_start_sample;
  if (!Number.isSafeInteger(start) || start < 0 || start + cue.actual_samples > masterSamples) throw new Error(`Audio extent outside master for ${entry.cue_id}`);
  const result = spawnSync(ffmpegPath, ['-hide_banner', '-loglevel', 'error', '-i', path, '-map', '0:a:0', '-f', 's16le', '-ac', '1', '-ar', '48000', 'pipe:1'], { encoding: null, maxBuffer: 16 * 1024 * 1024 });
  if (result.status !== 0) throw new Error(`Decode failed for ${entry.cue_id}: ${result.stderr?.toString().slice(-1200)}`);
  if (result.stdout.length % 2 !== 0 || result.stdout.length / 2 !== cue.actual_samples) throw new Error(`Decoded sample count mismatch for ${entry.cue_id}`);
  const stem = /\bVO\b/i.test(cue.speaker) ? 'narrator' : 'dialogue';
  const mix = stemMixes[stem];
  const samples = result.stdout;
  for (let i = 0, offset = start; i < samples.length; i += 2, offset += 1) mix[offset] += samples.readInt16LE(i);
  decoded.push({ id: entry.cue_id, stem, start_sample: start, decoded_samples: cue.actual_samples, source_sha256: entry.sha256 });
}
// Keep the baseline mix for gain calculation; replace only SC01 in the output.
const replacement = sc01.narration;
const replacementPath = resolve(root, 'audio', replacement.file);
const replacementBytes = await readFile(replacementPath);
if (hash(replacementBytes) !== replacement.sha256 || replacementBytes.length !== replacement.bytes)
  throw new Error('SC01 owner audio checksum mismatch');
const replacementDecode = spawnSync(ffmpegPath, ['-hide_banner','-loglevel','error','-i',replacementPath,'-map','0:a:0','-f','s16le','-ac','1','-ar','48000','pipe:1'], {encoding:null,maxBuffer:16*1024*1024});
if (replacementDecode.status !== 0 || replacementDecode.stdout.length !== replacement.decoded_samples * 2)
  throw new Error('SC01 replacement decoded sample count mismatch');
const replacementPcm = replacementDecode.stdout;
await mkdir(outDir, { recursive: true });
const outputs = [];
for (const [stem, mix] of Object.entries(stemMixes)) {
  let maxAbs = 0;
  let clippedSamples = 0;
  for (const sample of mix) {
    const magnitude = Math.abs(sample);
    if (magnitude > maxAbs) maxAbs = magnitude;
    if (magnitude > 32767) clippedSamples += 1;
  }
  const scale = maxAbs > 29203 ? 29203 / maxAbs : 1;
  const pcm = Buffer.allocUnsafe(mix.length * 2);
  let peak = 0;
  for (let i = 0; i < mix.length; i += 1) {
    const oldSample = Math.round(mix[i] * scale);
    const revised = scene01PcmSample(i, stem, oldSample, replacementPcm);
    const sample = Math.max(-32768, Math.min(32767, revised));
    pcm.writeInt16LE(sample, i * 2);
    peak = Math.max(peak, Math.abs(sample));
  }
  const output = resolve(outDir, `${stem}-48k-stereo.wav`);
  const ffmpeg = spawn(ffmpegPath, ['-hide_banner', '-loglevel', 'error', '-y', '-f', 's16le', '-ar', '48000', '-ac', '1', '-i', 'pipe:0', '-af', 'pan=stereo|c0=c0|c1=c0', '-c:a', 'pcm_s24le', '-ar', '48000', '-map_metadata', '-1', output], { stdio: ['pipe', 'ignore', 'pipe'], shell: false });
  const errors = [];
  ffmpeg.stderr.setEncoding('utf8');
  ffmpeg.stderr.on('data', (chunk) => errors.push(chunk));
  if (!ffmpeg.stdin.write(pcm)) await once(ffmpeg.stdin, 'drain');
  ffmpeg.stdin.end();
  const [code] = await once(ffmpeg, 'close');
  if (code !== 0) throw new Error(`WAV encode failed for ${stem}: ${errors.join('').slice(-1200)}`);
  const verification = spawnSync(ffprobePath, ['-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=codec_name,sample_rate,channels,duration_ts,time_base', '-show_entries', 'format=duration,size', '-of', 'json', output], { encoding: 'utf8' });
  if (verification.status !== 0) throw new Error(`FFprobe failed for ${stem}: ${verification.stderr}`);
  const probe = JSON.parse(verification.stdout);
  const stream = probe.streams?.[0];
  if (stream?.codec_name !== 'pcm_s24le' || Number(stream.sample_rate) !== 48000 || stream.channels !== 2 || Number(stream.duration_ts) !== masterSamples || stream.time_base !== '1/48000') throw new Error(`Exact master format validation failed for ${stem}: ${verification.stdout}`);
  const outputBytes = await readFile(output);
  outputs.push({ stem, path: output, sha256: hash(outputBytes), bytes: outputBytes.length, samples_per_channel: masterSamples, channels: 2, sample_rate_hz: 48000, encoding: 'pcm_s24le', pre_gain_peak_dbfs: Number((20 * Math.log10(Math.max(1, maxAbs) / 32768)).toFixed(3)), gain_db: Number((20 * Math.log10(scale)).toFixed(3)), pre_gain_clipped_samples: clippedSamples, post_gain_peak_dbfs: Number((20 * Math.log10(Math.max(1, peak) / 32768)).toFixed(3)), ffprobe: { duration_seconds: Number(probe.format.duration), codec_name: stream.codec_name, sample_rate_hz: Number(stream.sample_rate), channels: stream.channels, duration_samples: Number(stream.duration_ts) } });
}
const report = { schema: 1, purpose: 'speech-only timeline stems; not a final mix', created_at: new Date().toISOString(), source_commit: spawnSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).stdout.trim(), assembler_source_sha256: hash(await readFile(fileURLToPath(import.meta.url))), timeline_sha256: hash(await readFile(resolve(root, 'TIMELINE.json'))), active_take_count: decoded.filter(row => !isRetiredSpeech(row.id)).length + 1, legacy_decoded_take_count: decoded.length, sc01_revision_sha256: hash(await readFile(sc01RevisionPath)), sc01_source_sha256: replacement.sha256, sc01_decoded_samples: replacement.decoded_samples, sample_rate_hz: 48000, master_samples_per_channel: masterSamples, duration_seconds: masterSamples / 48000, decoded_samples_match: true, source_sha256_match: true, tts_api_calls: 0, outputs, remaining_stems: ['foley', 'ambience', 'music'], mix_status: 'speech stems only; no final loudness claim' };
const reportPath = resolve(outDir, 'speech-stem-manifest.json');
await writeFile(reportPath, `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify({ ...report, manifest: reportPath }, null, 2));
