import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { validateTimeline } from './validate-timeline.mjs';

const timelinePath = fileURLToPath(new URL('../TIMELINE.json', import.meta.url));
const baseline = JSON.parse(await readFile(timelinePath, 'utf8'));

test('accepts the current complete EP001 frame/sample and asset map', () => {
  const result = validateTimeline(baseline);
  assert.equal(result.passed, true, result.errors.join('\n'));
  assert.equal(result.summary.sequence_count, 9);
  assert.equal(result.summary.subshot_count, 134);
  assert.equal(result.summary.cue_count, 144);
  assert.equal(result.summary.speech_count, 101);
  assert.equal(result.summary.samples_per_channel, 25_920_000);
  assert.equal(result.summary.plate_count, 60);
});

test('rejects a sequence gap without shifting later material', () => {
  const timeline = structuredClone(baseline);
  timeline.sequences[1].start_frame += 1;
  const result = validateTimeline(timeline);
  assert.equal(result.passed, false);
  assert.match(result.errors.join('\n'), /sequence has a gap/);
});

test('rejects cue sample/frame drift', () => {
  const timeline = structuredClone(baseline);
  timeline.cues[0].end_sample += 1;
  const result = validateTimeline(timeline);
  assert.equal(result.passed, false);
  assert.match(result.errors.join('\n'), /sample interval does not match/);
});

test('rejects an unknown active plate', () => {
  const timeline = structuredClone(baseline);
  timeline.subshots[0].visual_2d.plate = 'UNKNOWN_PLATE';
  const result = validateTimeline(timeline);
  assert.equal(result.passed, false);
  assert.match(result.errors.join('\n'), /references missing plate/);
});

test('rejects an unrun benchmark carrying fake measurements', () => {
  const timeline = structuredClone(baseline);
  timeline.render.benchmarks[0].status = 'not_run';
  timeline.render.benchmarks[0].actual_seconds = 0;
  const result = validateTimeline(timeline);
  assert.equal(result.passed, false);
  assert.match(result.errors.join('\n'), /marked not_run but contains measurements/);
});

test('rejects a measured benchmark marked pass below its 30 fps target', () => {
  const timeline = structuredClone(baseline);
  const group = timeline.render.benchmarks.find((row) => row.id === 'group');
  group.status = 'pass';
  const result = validateTimeline(timeline);
  assert.equal(result.passed, false);
  assert.match(result.errors.join('\n'), /group is marked pass .* below 30 fps target/);
});

test('accepts owner-authorized OpenRouter metadata with its approved spend cap', () => {
  assert.equal(baseline.audio.voice_provider, 'OpenRouter — Inworld TTS 2 (inworld/inworld-tts-2)');
  assert.equal(baseline.audio.audition_call_authorized, true);
  assert.equal(baseline.audio.batch_paid_calls_authorized, true);
  assert.equal(baseline.audio.batch_spending_cap_usd, 0.5);
  assert.deepEqual(baseline.audio.voice_candidates.native_indonesian_candidates, ['Ayu', 'Dewi', 'Rizky']);
});

test('rejects paid TTS batch authorization without a positive hard cap', () => {
  const timeline = structuredClone(baseline);
  timeline.audio.batch_paid_calls_authorized = true;
  timeline.audio.batch_spending_cap_usd = null;
  const result = validateTimeline(timeline);
  assert.equal(result.passed, false);
  assert.match(result.errors.join('\n'), /authorized TTS batch requires a positive/);
});
