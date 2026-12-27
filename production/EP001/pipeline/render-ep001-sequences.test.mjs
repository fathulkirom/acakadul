import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { makeRenderPlan, renderIsAuthorized, requiredDiskFreeMiB } from './render-ep001-sequences.mjs';

const script = fileURLToPath(new URL('./render-ep001-sequences.mjs', import.meta.url));
const timeline = JSON.parse(readFileSync(new URL('../TIMELINE.json', import.meta.url), 'utf8'));

test('plans all nine half-open sequences without authorizing a render', () => {
  const plan = makeRenderPlan(timeline, join(tmpdir(), 'acakadul-plan'));
  assert.equal(plan.length, 9);
  assert.equal(plan[0].start_frame, 0);
  assert.equal(plan[0].end_frame, 1080);
  assert.equal(plan.reduce((sum, row) => sum + row.expected_frames, 0), timeline.frame_count);
  assert.equal(plan.at(-1).end_frame, 12960);
  assert.ok(plan.every((row) => row.output.endsWith('.mp4')));
  assert.equal(renderIsAuthorized(timeline), false);
});

test('requires both explicit timeline authorization switches', () => {
  assert.equal(renderIsAuthorized({ render: { full_render_authorized: true }, production_queue: { authorized: false } }), false);
  assert.equal(renderIsAuthorized({ render: { full_render_authorized: false }, production_queue: { authorized: true } }), false);
  const readyQueue = { authorized: true, tasks: [
    { id: 'P08', status: 'complete' }, { id: 'P09', status: 'complete' }, { id: 'P10', status: 'complete' },
    { id: 'P11', status: 'not_run', work_items: [
      { id: 'P10.02', status: 'complete' }, { id: 'P10.03', status: 'complete' }, { id: 'P11.01', status: 'complete' },
    ] },
  ] };
  assert.equal(renderIsAuthorized({ render: { full_render_authorized: true }, production_queue: readyQueue }), true);
  const waitingSettings = structuredClone(readyQueue);
  waitingSettings.tasks[3].work_items[1].status = 'in_progress';
  assert.equal(renderIsAuthorized({ render: { full_render_authorized: true }, production_queue: waitingSettings }), false);
  const waitingAudio = structuredClone(readyQueue);
  waitingAudio.tasks[1].status = 'not_run';
  assert.equal(renderIsAuthorized({ render: { full_render_authorized: true }, production_queue: waitingAudio }), false);
});

test('reserves space for two output estimates plus a 1 GiB recovery margin', () => {
  const required = requiredDiskFreeMiB(timeline);
  const encodedEstimate = timeline.frame_count / timeline.fps * 16_000_000 / 8 / 1_048_576;
  assert.ok(required >= Math.ceil(encodedEstimate * 2 + 1024));
  assert.ok(required > 3000);
});

test('prints a non-rendering plan and refuses execute while render is held', () => {
  const outputDirectory = join(tmpdir(), `acakadul-render-plan-${process.pid}`);
  const plan = spawnSync(process.execPath, [script, '--out-dir', outputDirectory], { encoding: 'utf8', shell: false });
  assert.equal(plan.status, 0, plan.stderr);
  assert.equal(JSON.parse(plan.stdout).rendered, false);
  assert.equal(JSON.parse(plan.stdout).sequence_count, 9);

  const execute = spawnSync(process.execPath, [script, '--execute', '--out-dir', outputDirectory], { encoding: 'utf8', shell: false });
  assert.notEqual(execute.status, 0);
  assert.match(execute.stderr, /Full render is HOLD/);
});

test('refuses sequence media output inside the repository', () => {
  const repoRoot = resolve(new URL('../../..', import.meta.url).pathname);
  const execute = spawnSync(process.execPath, [script, '--out-dir', join(repoRoot, 'production/EP001/rendered')], { encoding: 'utf8', shell: false });
  assert.notEqual(execute.status, 0);
  assert.match(execute.stderr, /outside the Git worktree/);
});
