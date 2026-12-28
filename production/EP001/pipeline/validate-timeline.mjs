import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { scene01Timeline, sc01 } from '../scene01.mjs';

export function validateTimeline(timeline) {
  const errors = [];
  const fail = (message) => errors.push(message);
  const frameCount = timeline.frame_count;
  const fps = timeline.fps;
  const samplesPerFrame = timeline.audio_hz / fps;

  if (!Number.isInteger(frameCount) || frameCount <= 0) fail('frame_count must be a positive integer');
  if (!Number.isInteger(fps) || fps <= 0) fail('fps must be a positive integer');
  if (!Number.isInteger(samplesPerFrame)) fail('audio_hz/fps must map to an integer sample count per frame');
  if (timeline.frame_convention !== 'zero-based half-open') fail('frame_convention must remain zero-based half-open');

  const audio = timeline.audio;
  if (!audio || typeof audio.voice_provider !== 'string' || !audio.voice_provider.trim()) {
    fail('audio.voice_provider must identify the active provider and model');
  }
  if (typeof audio?.audition_call_authorized !== 'boolean') fail('audio.audition_call_authorized must be boolean');
  if (typeof audio?.batch_paid_calls_authorized !== 'boolean') fail('audio.batch_paid_calls_authorized must be boolean');
  if (audio?.batch_paid_calls_authorized && (!Number.isFinite(audio.batch_spending_cap_usd) || audio.batch_spending_cap_usd <= 0)) {
    fail('authorized TTS batch requires a positive audio.batch_spending_cap_usd');
  }
  if (!Array.isArray(audio?.voice_candidates?.native_indonesian_candidates) || audio.voice_candidates.native_indonesian_candidates.length === 0) {
    fail('audio.voice_candidates.native_indonesian_candidates must list verified candidate voice IDs');
  }

  const checkRanges = (rows, label, { contiguous = false } = {}) => {
    if (!Array.isArray(rows) || rows.length === 0) {
      fail(`${label} must be a non-empty array`);
      return;
    }
    let previousEnd = 0;
    for (let i = 0; i < rows.length; i += 1) {
      const row = rows[i];
      const id = row.id ?? row.cue_index ?? i;
      const { start_frame: start, end_frame: end } = row;
      if (!Number.isInteger(start) || !Number.isInteger(end) || start < 0 || end <= start || end > frameCount) {
        fail(`${label} ${id} has invalid [${start}, ${end}) frame range`);
      }
      if (i > 0 && start < previousEnd) fail(`${label} ${id} overlaps or is out of order`);
      if (contiguous && start !== previousEnd) fail(`${label} has a gap before ${id}: ${previousEnd}..${start}`);
      previousEnd = end;
    }
    if (contiguous && previousEnd !== frameCount) fail(`${label} ends at ${previousEnd}, expected ${frameCount}`);
  };

  checkRanges(timeline.sequences, 'sequence', { contiguous: true });
  checkRanges(timeline.subshots, 'subshot', { contiguous: true });
  checkRanges(timeline.cues, 'cue');

  for (const [label, rows] of [['sequence', timeline.sequences], ['subshot', timeline.subshots]]) {
    const ids = rows.map((row) => row.id);
    if (new Set(ids).size !== ids.length) fail(`${label} IDs must be unique`);
  }

  for (let index = 0; index < timeline.cues.length; index += 1) {
    const cue = timeline.cues[index];
    const expectedStart = cue.start_frame * samplesPerFrame;
    const expectedEnd = cue.end_frame * samplesPerFrame;
    if (cue.start_sample !== expectedStart || cue.end_sample !== expectedEnd) {
      fail(`cue ${index} sample interval does not match its absolute frame interval`);
    }
  }

  const speech = timeline.audio?.speech;
  if (!Array.isArray(speech)) fail('audio.speech must be an array');
  else {
    const speechIds = new Set();
    for (const row of speech) {
      if (speechIds.has(row.id)) fail(`duplicate speech ID ${row.id}`);
      speechIds.add(row.id);
      const cue = timeline.cues[row.cue_index];
      if (!cue) {
        fail(`speech ${row.id} points to missing cue index ${row.cue_index}`);
        continue;
      }
      if (cue.speaker !== row.speaker) fail(`speech ${row.id} speaker differs from cue ${row.cue_index}`);
      if (row.slot_start_sample !== cue.start_sample || row.slot_end_sample !== cue.end_sample) {
        fail(`speech ${row.id} slot does not match cue ${row.cue_index}`);
      }
      if (row.actual_samples !== null || row.actual_start_sample !== null || row.phonemes !== null) {
        if (row.actual_samples === null || row.actual_start_sample === null || row.phonemes === null) {
          fail(`speech ${row.id} actual audio fields must be completed together`);
        }
      }
    }
  }

  const plates = timeline.asset_manifest?.plates;
  if (!Array.isArray(plates)) fail('asset_manifest.plates must be an array');
  else {
    const plateIds = new Set(plates.map((plate) => plate.id));
    if (plateIds.size !== plates.length) fail('asset plate IDs must be unique');
    const shotIds = new Set(timeline.subshots.map((shot) => shot.id));
    for (const plate of plates) {
      for (const shotId of plate.subshots ?? []) {
        if (!shotIds.has(shotId)) fail(`plate ${plate.id} references missing subshot ${shotId}`);
      }
    }
    for (const shot of timeline.subshots) {
      const plate = shot.visual_2d?.plate;
      if (!plateIds.has(plate)) fail(`subshot ${shot.id} references missing plate ${plate}`);
    }
  }

  for (const benchmark of timeline.render?.benchmarks ?? []) {
    if (benchmark.start_frame < 0 || benchmark.end_frame > frameCount || benchmark.end_frame <= benchmark.start_frame) {
      fail(`benchmark ${benchmark.id} has invalid frame range`);
    }
    if (benchmark.status === 'not_run' && (benchmark.actual_seconds !== null || benchmark.peak_system_ram_mib !== null || benchmark.peak_gpu_resource_mib !== null)) {
      fail(`benchmark ${benchmark.id} is marked not_run but contains measurements`);
    }
    if (benchmark.status === 'pass' || benchmark.status === 'below_target') {
      if (!Number.isFinite(benchmark.actual_seconds) || benchmark.actual_seconds <= 0) {
        fail(`benchmark ${benchmark.id} needs a positive measured duration`);
      } else {
        const measuredFps = (benchmark.end_frame - benchmark.start_frame) / benchmark.actual_seconds;
        const targetFps = timeline.render.target_render_fps;
        if (benchmark.status === 'pass' && measuredFps < targetFps) {
          fail(`benchmark ${benchmark.id} is marked pass at ${measuredFps.toFixed(3)} fps, below ${targetFps} fps target`);
        }
        if (benchmark.status === 'below_target' && measuredFps >= targetFps) {
          fail(`benchmark ${benchmark.id} is marked below_target at ${measuredFps.toFixed(3)} fps, meeting ${targetFps} fps target`);
        }
      }
    }
  }

  return {
    passed: errors.length === 0,
    errors,
    summary: {
      sequence_count: timeline.sequences.length,
      subshot_count: timeline.subshots.length,
      cue_count: timeline.cues.length,
      speech_count: timeline.audio?.speech?.length ?? 0,
      frame_count: frameCount,
      fps,
      audio_hz: timeline.audio_hz,
      samples_per_channel: timeline.audio?.master_samples_per_channel,
      plate_count: timeline.asset_manifest?.plates?.length ?? 0,
      benchmarks: (timeline.render?.benchmarks ?? []).map((row) => ({ id: row.id, status: row.status })),
    },
  };
}

async function main() {
  const input = process.argv[2] ?? fileURLToPath(new URL('../TIMELINE.json', import.meta.url));
  const timeline = JSON.parse(await readFile(input, 'utf8'));
  const result = validateTimeline(process.argv[2] ? timeline : scene01Timeline(timeline));
  if (!process.argv[2]) result.summary.sc01 = { status: sc01.review_status, start_frame: sc01.start_frame, end_frame: sc01.end_frame, active_speech_count: timeline.audio.speech.length - sc01.retired_cue_ids.length + 1, legacy_speech_count: timeline.audio.speech.length };
  process.stdout.write(`${JSON.stringify(result, null, 2)}\n`);
  if (!result.passed) process.exitCode = 1;
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) await main();
