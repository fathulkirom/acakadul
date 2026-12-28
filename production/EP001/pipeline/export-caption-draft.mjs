import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

import { sc01, isRetiredSpeech } from '../scene01.mjs';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const timelinePath = resolve(root, 'TIMELINE.json');
const activePath = resolve(root, 'audio/active-take-map.json');
const alignmentPath = resolve(root, 'audio/alignment/ep001-ipa-ctc-selected-v2.json');
const timeline = JSON.parse(await readFile(timelinePath, 'utf8'));
const active = JSON.parse(await readFile(activePath, 'utf8'));
const alignment = JSON.parse(await readFile(alignmentPath, 'utf8'));
const output = resolve(process.argv[2] ?? '/tmp/acakadul-ep001-captions-draft.srt');
const sourceHash = async (path) => createHash('sha256').update(await readFile(path)).digest('hex');
const cueById = new Map(timeline.audio.speech.map((cue) => [cue.id, cue]));
const activeById = new Map(active.entries.map((cue) => [cue.cue_id, cue]));
const alignmentById = new Map(alignment.results.map((cue) => [cue.cue_id, cue]));
const formatTime = (sample) => {
  const ms = Math.floor(sample * 1000 / timeline.audio_hz + 0.5);
  const hours = Math.floor(ms / 3_600_000);
  const minutes = Math.floor((ms % 3_600_000) / 60_000);
  const seconds = Math.floor((ms % 60_000) / 1000);
  return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')},${String(ms % 1000).padStart(3, '0')}`;
};
const wrap = (text, limit = 42) => {
  const lines = [];
  let line = '';
  for (const word of text.trim().split(/\s+/)) {
    const candidate = line ? `${line} ${word}` : word;
    if (candidate.length > limit && line) { lines.push(line); line = word; }
    else line = candidate;
  }
  if (line) lines.push(line);
  if (lines.length > 2) throw new Error(`Caption needs over two lines: ${text}`);
  return lines.join('\n');
};
const rows = [];
for (const speech of timeline.audio.speech) {
  if (isRetiredSpeech(speech)) continue; // Never emit obsolete SC01 speech as subtitles.
  const activeTake = activeById.get(speech.id);
  const measured = alignmentById.get(speech.id);
  const startFrame = speech.slot_start_sample / (timeline.audio_hz / timeline.fps);
  const sourceCue = timeline.cues.find((cue) => cue.start_frame === startFrame && cue.speaker === speech.speaker);
  if (!activeTake || !measured || !sourceCue || measured.audio_sha256 !== activeTake.sha256) throw new Error(`Missing or mismatched subtitle source for ${speech.id}`);
  if (!Number.isSafeInteger(measured.aligned_start_sample) || !Number.isSafeInteger(measured.aligned_end_sample) || measured.aligned_start_sample >= measured.aligned_end_sample) throw new Error(`Invalid speech interval for ${speech.id}`);
  rows.push({ id: speech.id, speaker: speech.speaker, text: sourceCue.content, start_sample: measured.aligned_start_sample, end_sample: measured.aligned_end_sample, alignment_status: speech.alignment_status, ctc_mean_posterior: speech.alignment_mean_ctc_posterior, active_file: activeTake.file, active_sha256: activeTake.sha256 });
}
rows.sort((a, b) => a.start_sample - b.start_sample);
const overlaps = [];
for (let i = 1; i < rows.length; i += 1) {
  if (rows[i - 1].end_sample > rows[i].start_sample) overlaps.push({ previous: rows[i - 1].id, next: rows[i].id, overlap_samples: rows[i - 1].end_sample - rows[i].start_sample, overlap_ms: Number(((rows[i - 1].end_sample - rows[i].start_sample) * 1000 / timeline.audio_hz).toFixed(3)) });
}
const srt = `${rows.map((row, i) => `${i + 1}\n${formatTime(row.start_sample)} --> ${formatTime(row.end_sample)}\n${wrap(row.text)}\n`).join('\n')}`;
await mkdir(dirname(output), { recursive: true });
await writeFile(output, srt, 'utf8');
const srtBytes = await readFile(output);
const report = {
  schema: 1,
  status: 'draft_not_publishable', sc01_caption_status: sc01.narration.transcript_status,
  subtitle_count: rows.length,
  sample_rate_hz: timeline.audio_hz,
  frame_rate: timeline.fps,
  master_samples_per_channel: timeline.audio.master_samples_per_channel,
  duration_seconds: timeline.audio.master_samples_per_channel / timeline.audio_hz,
  srt_path: output,
  srt_sha256: createHash('sha256').update(srtBytes).digest('hex'),
  source_sha256: { timeline: await sourceHash(timelinePath), active_take_map: await sourceHash(activePath), alignment: await sourceHash(alignmentPath) },
  manual_review_ids: rows.filter((row) => row.alignment_status === 'manual_review_required').map((row) => row.id),
  overlap_count: overlaps.length,
  overlaps,
  captions: rows,
  reasons: ['SC01 owner narration transcript and word timing are unverified; captions omitted rather than inventing text.', 'Candidate CTC times are not human-approved.', ...(overlaps.length ? ['Two measured active-take speech intervals overlap; resolve take or editorial timing before publication.'] : [])],
};
const reportPath = resolve(root, 'subtitles/captions-draft-qc.json');
await mkdir(dirname(reportPath), { recursive: true });
await writeFile(reportPath, `${JSON.stringify(report, null, 2)}\n`);
console.log(JSON.stringify({ status: report.status, subtitle_count: rows.length, manual_review_ids: report.manual_review_ids, overlaps, srt: output, srt_sha256: report.srt_sha256, report: reportPath }, null, 2));
