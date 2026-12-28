import test from 'node:test';
import assert from 'node:assert/strict';
import timeline from '../audio/alignment/CUE_TIMELINE_DRAFT.json' with { type: 'json' };
import {
  FRAME_COUNT,
  HEIGHT,
  WIDTH,
  describeShortFrame,
  renderShortFrameSvg,
} from './shorts-renderer.mjs';

test('provisional Shorts timeline covers its declared full frame range without gaps', () => {
  assert.equal(timeline.status, 'PROVISIONAL_ASR_ANCHORS_NOT_LOCKED');
  assert.equal(timeline.shots.length, 32);
  assert.equal(timeline.shots[0].start_frame, 0);
  for (let i = 0; i < timeline.shots.length; i += 1) {
    const shot = timeline.shots[i];
    assert.ok(shot.end_frame > shot.start_frame, shot.id);
    assert.equal(shot.start_frame, Math.round(shot.approx_asr_seconds * 24), shot.id);
    assert.equal(shot.end_frame, timeline.shots[i + 1]?.start_frame ?? FRAME_COUNT, shot.id);
  }
});

test('every half-open shot boundary resolves deterministically to authored portrait SVG', () => {
  for (const shot of timeline.shots) {
    for (const frame of [shot.start_frame, shot.end_frame - 1]) {
      const state = describeShortFrame(frame);
      const svg = renderShortFrameSvg(frame);
      assert.equal(state.shotId, shot.id);
      assert.match(svg, /<svg[^>]*width="1080"[^>]*height="1920"/);
      assert.match(svg, /viewBox="0 0 1080 1920"/);
      assert.match(svg, /data-depth="far"/);
      assert.match(svg, /data-depth="actors-and-contact"/);
      assert.equal(svg, renderShortFrameSvg(frame));
    }
  }
});

test('reveal text is withheld until its narration cue has begun', () => {
  const headingShot = timeline.shots.find((shot) => shot.id === '17');
  const nameShot = timeline.shots.find((shot) => shot.id === '28');
  const revealShot = timeline.shots.find((shot) => shot.id === '30');
  const headingFrame = headingShot.start_frame + Math.ceil((headingShot.end_frame - headingShot.start_frame) * 0.24);
  assert.doesNotMatch(renderShortFrameSvg(headingShot.start_frame), />CATATAN UTANG</);
  assert.doesNotMatch(renderShortFrameSvg(headingFrame - 1), />CATATAN UTANG</);
  assert.match(renderShortFrameSvg(headingFrame), />CATATAN UTANG</);
  assert.doesNotMatch(renderShortFrameSvg(nameShot.start_frame), />RIAN</);
  assert.match(renderShortFrameSvg(nameShot.end_frame - 1), />RIAN</);
  assert.doesNotMatch(renderShortFrameSvg(revealShot.start_frame), />GORENGAN</);
  assert.match(renderShortFrameSvg(revealShot.end_frame - 1), />GORENGAN</);
});

test('final two-person shot scales the ledger into Joko hand reach', () => {
  const shot = timeline.shots.find((item) => item.id === '32');
  const svg = renderShortFrameSvg(shot.start_frame + 2);
  assert.match(svg, /data-prop="ledger" data-page-turn="0\.000" transform="translate\(760 1234\) rotate\(-4\) scale\(0\.68\)"/);
  assert.match(svg, /data-actor="JOKO" data-pose="write"/);
  assert.match(svg, /data-contact="JOKO-ledger-grip"/);
});

test('ledger presentation shots place visible grip contacts over the prop', () => {
  for (const id of ['15', '16', '17', '27', '28', '30']) {
    const shot = timeline.shots.find((item) => item.id === id);
    const svg = renderShortFrameSvg(shot.start_frame + 2);
    assert.match(svg, /data-contact="JOKO-ledger-grip"/, `shot ${id} should show Joko holding the ledger`);
  }
});

test('ledger page turns are limited to the final-page setup beat', () => {
  for (const id of ['15', '16', '17', '28', '30']) {
    const shot = timeline.shots.find((item) => item.id === id);
    assert.match(renderShortFrameSvg(shot.start_frame + Math.floor((shot.end_frame - shot.start_frame) / 2)), /data-page-turn="0\.000"/, `shot ${id} should not obscure its ledger reveal with a page turn`);
  }
  const pageTurnShot = timeline.shots.find((item) => item.id === '27');
  assert.match(renderShortFrameSvg(pageTurnShot.start_frame + Math.floor((pageTurnShot.end_frame - pageTurnShot.start_frame) / 2)), /data-page-turn="0\.[1-9]/);
});

test('frames outside the source-derived full-frame range are rejected', () => {
  assert.throws(() => renderShortFrameSvg(-1), RangeError);
  assert.throws(() => renderShortFrameSvg(FRAME_COUNT), RangeError);
  assert.equal(WIDTH, 1080);
  assert.equal(HEIGHT, 1920);
});
