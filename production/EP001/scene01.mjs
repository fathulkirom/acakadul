import sc01 from './SC01_TIMELINE.json' with { type: 'json' };
export { sc01 };
export const sc01RevisionPath = new URL('./SC01_TIMELINE.json', import.meta.url);
export function scene01Shots(baseline) {
  const next = baseline.sequences[1]?.start_frame;
  if (baseline.fps !== sc01.fps || baseline.audio_hz !== sc01.audio_hz || next !== sc01.end_frame)
    throw new Error('SC01 revision does not match the baseline scene boundary');
  const ids = new Set(baseline.asset_manifest.plates.map(p => p.id));
  let frame = sc01.start_frame;
  for (const shot of sc01.subshots) {
    if (shot.start_frame !== frame || shot.end_frame <= frame || !ids.has(shot.visual_2d.plate))
      throw new Error('Invalid SC01 shot ' + shot.id);
    frame = shot.end_frame;
  }
  if (frame !== next) throw new Error('SC01 revision has incomplete coverage');
  return [...sc01.subshots, ...baseline.subshots.filter(s => s.start_frame >= next)];
}
export function isRetiredSpeech(cue) {
  return sc01.retired_cue_ids.includes(typeof cue === 'string' ? cue : cue.id);
}
export function scene01Cue(frame) {
  if (frame < sc01.start_frame || frame >= sc01.end_frame) return undefined;
  const n = sc01.narration;
  if (frame < n.start_frame || frame >= n.end_frame) return null;
  return { start_frame:n.start_frame, end_frame:n.end_frame, start_sample:n.start_sample,
    end_sample:n.end_frame * (sc01.audio_hz / sc01.fps), speaker:n.speaker,
    content:null, transcript_status:n.transcript_status };
}

export function scene01PcmSample(index, stem, legacySample, replacementPcm) {
  const cutoff = sc01.end_frame * sc01.audio_hz / sc01.fps;
  if (index >= cutoff) return legacySample;
  const i = index - sc01.narration.start_sample;
  if (stem !== 'narrator' || i < 0 || i >= sc01.narration.decoded_samples) return 0;
  return Math.round(replacementPcm.readInt16LE(i * 2) * 10 ** (sc01.narration.gain_db / 20));
}
export function scene01Timeline(baseline) {
  const subshots = scene01Shots(baseline);
  const legacyIds = new Set(baseline.subshots.filter(s => s.start_frame < sc01.end_frame).map(s => s.id));
  const plates = baseline.asset_manifest.plates.map(p => ({
    ...p,
    subshots: [...sc01.subshots.filter(s => s.visual_2d.plate === p.id).map(s => s.id),
      ...(p.subshots ?? []).filter(id => !legacyIds.has(id))],
  }));
  return { ...baseline, subshots, asset_manifest: { ...baseline.asset_manifest, plates } };
}
