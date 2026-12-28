import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import baseline from '../TIMELINE.json' with { type: 'json' };
import { sc01, scene01Timeline, scene01Cue, scene01PcmSample, isRetiredSpeech } from '../scene01.mjs';
import { resolveFrame, renderFrameSvg } from '../visual/render-frame.mjs';
import { validateTimeline } from './validate-timeline.mjs';
const n=sc01.narration;
const file=fileURLToPath(new URL('../audio/'+n.file,import.meta.url));
test('owner upload is byte-identical and decodes to exact 48 kHz mono PCM',()=>{
  const bytes=readFileSync(file);
  assert.equal(bytes.length,n.bytes);
  assert.equal(createHash('sha256').update(bytes).digest('hex'),n.sha256);
  const result=spawnSync('ffmpeg',['-v','error','-i',file,'-map','0:a:0','-f','s16le','-ac','1','-ar','48000','pipe:1'],{maxBuffer:16*1024*1024});
  assert.equal(result.status,0,result.stderr?.toString());
  assert.equal(result.stdout.length,n.decoded_samples*2);
  assert.equal(n.start_sample+n.decoded_samples,n.end_sample);
  assert.equal(Math.ceil(n.end_sample/2000),n.end_frame);
  for(const j of [0,1,1000,n.decoded_samples-1]){
    assert.equal(scene01PcmSample(n.start_sample+j,'narrator',99,result.stdout),result.stdout.readInt16LE(j*2));
    assert.equal(scene01PcmSample(n.start_sample+j,'dialogue',99,result.stdout),0);
  }
  for(const i of [0,n.start_sample-1,n.end_sample,2159999]) assert.equal(scene01PcmSample(i,'narrator',99,result.stdout),0);
  for(const i of [2160000,25919999]) for(const stem of ['narrator','dialogue']) assert.equal(scene01PcmSample(i,stem,99,result.stdout),99);
});
test('SC01 revised visual and speech windows leave every later scene unchanged',()=>{
  const effective=scene01Timeline(baseline);
  assert.deepEqual(effective.subshots.filter(s=>s.start_frame>=1080),baseline.subshots.filter(s=>s.start_frame>=1080));
  assert.deepEqual(effective.sequences,baseline.sequences);
  assert.equal(validateTimeline(effective).passed,true);
  assert.deepEqual(baseline.audio.speech.filter(s=>s.slot_start_sample<2160000).map(s=>s.id),sc01.retired_cue_ids);
  assert.equal(baseline.audio.speech.filter(s=>!isRetiredSpeech(s)).length,92);
  for(let frame=0;frame<1080;frame++){
    const state=resolveFrame(frame);
    assert.equal(state.speechCue,null);
    assert.equal(state.cue?.speaker??null,frame>=n.start_frame&&frame<n.end_frame?'Rian VO':null);
  }
  assert.equal(scene01Cue(1080),undefined);
  assert.equal(resolveFrame(1079).plate.id,'COFFEE_INSERT');
  assert.equal(resolveFrame(1080).plate.id,'COFFEE_INSERT');
  assert.match(renderFrameSvg(1079),/data-depth="props"/);
  assert.equal(resolveFrame(1080).shot.id,'SH010.01');
});
