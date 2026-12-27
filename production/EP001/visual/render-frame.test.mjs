import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveFrame, timeline } from './render-frame.mjs';

test('resolves every absolute EP001 frame to its authoritative subshot and plate', () => {
  let covered = 0;
  const usedPlates = new Set();
  for (let frame = 0; frame < timeline.frame_count; frame += 1) {
    const state = resolveFrame(frame);
    assert.ok(state.shot.start_frame <= frame && frame < state.shot.end_frame);
    assert.equal(state.plate.id, state.shot.visual_2d.plate);
    assert.ok(state.progress >= 0 && state.progress <= 1);
    usedPlates.add(state.plate.id);
    covered += 1;
  }
  assert.equal(covered, 12960);
  assert.equal(usedPlates.size, 60);
});

test('preserves half-open boundaries and rejects frames outside the film', () => {
  assert.equal(resolveFrame(0).shot.id, 'SH001.01');
  assert.equal(resolveFrame(12959).shot.id, 'SH081.01');
  assert.throws(() => resolveFrame(-1), RangeError);
  assert.throws(() => resolveFrame(12960), RangeError);
  assert.throws(() => resolveFrame(1.5), RangeError);
});
