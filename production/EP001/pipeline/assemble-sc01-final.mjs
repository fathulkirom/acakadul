#!/usr/bin/env node
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { dirname, resolve, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..');
const args = process.argv.slice(2);
const value = (name, fallback) => {
  const index = args.indexOf(name);
  return index < 0 ? fallback : args[index + 1];
};
const video = resolve(value('--video', '/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-video-only.mp4'));
const narration = resolve(value('--narration', resolve(root, 'production/EP001/audio/owner-uploads/Sonna_Simon.mp3')));
const ambience = resolve(value('--ambience', resolve(root, 'production/EP001/audio/ambience/ambience-48k-mono.flac')));
const output = resolve(value('--out', '/Users/kirom/Documents/acakadul-macos/rendered/EP001/SC01-final.mp4'));
const ffmpeg = process.env.FFMPEG_PATH || '/Users/kirom/.local/bin/ffmpeg';

if ([video, narration, ambience].some((path) => !existsSync(path))) {
  throw new Error('Missing video, owner narration, or ambience input. No input is downloaded automatically.');
}
if (!existsSync(ffmpeg)) throw new Error(`FFmpeg not found at ${ffmpeg}`);
if (!relative(root, output).startsWith('..')) throw new Error('Final MP4 must be outside the Git repository.');
mkdirSync(dirname(output), { recursive: true });

const filter = [
  '[1:a]aresample=48000,aformat=sample_rates=48000:channel_layouts=stereo[voice]',
  '[2:a]atrim=start=0:duration=45,asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_rates=48000:channel_layouts=stereo,volume=14dB,afade=t=in:st=0:d=0.25,afade=t=out:st=44.75:d=0.25[amb]',
  '[voice][amb]amix=inputs=2:duration=longest:dropout_transition=0:normalize=0,apad=pad_dur=45,atrim=start=0:duration=45[a]',
].join(';');

const child = spawn(ffmpeg, [
  '-hide_banner', '-y', '-i', video, '-i', narration, '-i', ambience,
  '-filter_complex', filter, '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy',
  '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-t', '45',
  '-movflags', '+faststart', output,
], { stdio: 'inherit' });
child.on('error', (error) => { throw error; });
child.on('close', (code) => {
  if (code !== 0) process.exitCode = code ?? 1;
  else console.log(JSON.stringify({ output, duration_seconds: 45, narration, ambience, codec: 'H.264 copy + AAC 48 kHz stereo' }, null, 2));
});
