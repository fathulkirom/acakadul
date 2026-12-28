import { createHash } from 'node:crypto';
import { createReadStream, createWriteStream, existsSync } from 'node:fs';
import { mkdir, readFile, stat } from 'node:fs/promises';
import { once } from 'node:events';
import { homedir } from 'node:os';
import { delimiter, join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const outAt = args.indexOf('--out-dir');
const outDir = resolve(outAt >= 0 ? args[outAt + 1] : (process.env.ACAKADUL_AUDIO_OUT_DIR || join(homedir(), 'Documents', 'acakadul-macos', 'audio-foley')));
const manifest = JSON.parse(await readFile(resolve(root, 'audio/foley/manifest.json'), 'utf8'));
const checkpoint = JSON.parse(await readFile(resolve(root, 'audio/foley/checkpoint.json'), 'utf8'));
const timeline = JSON.parse(await readFile(resolve(root, 'TIMELINE.json'), 'utf8'));
const rate = timeline.audio_hz;
const totalSamples = timeline.audio.master_samples_per_channel;
const ffprobe = (process.env.PATH ?? '').split(delimiter).map((part) => resolve(part, process.platform === 'win32' ? 'ffprobe.exe' : 'ffprobe')).find(existsSync);
if (!ffprobe) throw new Error('FFprobe not found on PATH; no package installation is attempted');
if (checkpoint.outputs.length !== manifest.events.length || manifest.events.length !== timeline.audio.foley.length) throw new Error('Foley source/checkpoint/timeline count mismatch');
const fileHash = async (path) => {
  const hash = createHash('sha256');
  for await (const chunk of createReadStream(path)) hash.update(chunk);
  return hash.digest('hex');
};
const sourceDir = resolve(root, 'audio/foley/assets');
const sources = [];
for (let i = 0; i < manifest.events.length; i += 1) {
  const event = manifest.events[i]; const expected = checkpoint.outputs[i];
  if (event.frame !== timeline.audio.foley[i].frame || event.sample !== timeline.audio.foley[i].sample || event.event !== timeline.audio.foley[i].event) throw new Error(`Event drift at ${event.id}`);
  const path = resolve(sourceDir, expected.file);
  const bytes = await readFile(path);
  if (await fileHash(path) !== expected.sha256) throw new Error(`Foley source hash mismatch: ${event.id}`);
  const probeRun = spawnSync(ffprobe, ['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels,bits_per_sample,duration_ts,time_base','-of','json',path], { encoding:'utf8' });
  if (probeRun.status !== 0) throw new Error(`Cannot probe ${event.id}: ${probeRun.stderr}`);
  const stream = JSON.parse(probeRun.stdout).streams?.[0];
  const count = Math.round(event.duration_ms * rate / 1000);
  if (stream?.codec_name !== 'pcm_s24le' || Number(stream.sample_rate) !== rate || stream.channels !== 1 || Number(stream.duration_ts) !== count || bytes.readUInt32LE(40) !== count * 3) throw new Error(`Format or sample count mismatch: ${event.id}`);
  sources.push({ event, bytes, sampleCount:count });
}
const ordered = [...sources].sort((a,b)=>a.event.sample-b.event.sample);
const outPath = resolve(outDir, 'foley-48k-mono.wav');
await mkdir(outDir,{recursive:true});
const stream = createWriteStream(outPath);
const header = Buffer.alloc(44);
header.write('RIFF',0); header.writeUInt32LE(36 + totalSamples * 3,4); header.write('WAVE',8);
header.write('fmt ',12); header.writeUInt32LE(16,16); header.writeUInt16LE(1,20); header.writeUInt16LE(1,22);
header.writeUInt32LE(rate,24); header.writeUInt32LE(rate*3,28); header.writeUInt16LE(3,32); header.writeUInt16LE(24,34);
header.write('data',36); header.writeUInt32LE(totalSamples*3,40);
stream.write(header);
const blockSamples = rate;
let peak = 0;
for (let blockStart = 0; blockStart < totalSamples; blockStart += blockSamples) {
  const blockEnd = Math.min(totalSamples,blockStart+blockSamples);
  const pcm = Buffer.alloc((blockEnd-blockStart)*3);
  const mix = new Int32Array(blockEnd-blockStart);
  for (const source of ordered) {
    if(source.event.sample>=blockEnd || source.event.sample+source.sampleCount<=blockStart)continue;
    const overlapStart=Math.max(blockStart,source.event.sample);
    const overlapEnd=Math.min(blockEnd,source.event.sample+source.sampleCount);
    for(let absolute=overlapStart;absolute<overlapEnd;absolute+=1){
      const sourceOffset=44+(absolute-source.event.sample)*3;
      let value=source.bytes[sourceOffset]|(source.bytes[sourceOffset+1]<<8)|(source.bytes[sourceOffset+2]<<16);
      if(value&0x800000)value|=0xff000000;
      mix[absolute-blockStart]+=value;
    }
  }
  for(let i=0;i<mix.length;i+=1){
    const value=mix[i];
    if(value>8388607||value< -8388608)throw new Error(`Foley stem clips at absolute sample ${blockStart+i}; reduce source gains and re-audit`);
    peak=Math.max(peak,Math.abs(value));const offset=i*3;
    pcm[offset]=value&255;pcm[offset+1]=(value>>8)&255;pcm[offset+2]=(value>>16)&255;
  }
  if(!stream.write(pcm))await once(stream,'drain');
}
stream.end(); await once(stream,'close');
const result=spawnSync(ffprobe,['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels,bits_per_sample,duration_ts,time_base','-show_entries','format=duration,size','-of','json',outPath],{encoding:'utf8'});
if(result.status!==0)throw new Error(`Final foley stem probe failed: ${result.stderr}`);
const probe=JSON.parse(result.stdout);const output=probe.streams?.[0];
if(output?.codec_name!=='pcm_s24le'||Number(output.sample_rate)!==rate||output.channels!==1||Number(output.duration_ts)!==totalSamples||output.time_base!=='1/48000')throw new Error(`Foley stem format gate failed: ${result.stdout}`);
const info=await stat(outPath);
const report={schema_version:1,status:'candidate_stem_waiting_listening_and_mix_review',output:'foley-48k-mono.wav',sha256:await fileHash(outPath),bytes:info.size,events:sources.length,sample_rate_hz:rate,channels:1,encoding:'pcm_s24le',samples_per_channel:totalSamples,duration_seconds:totalSamples/rate,peak_dbfs:peak?Number((20*Math.log10(peak/8388607)).toFixed(3)):'-inf',event_positions_preserved:true,external_services:false,spend_usd:0,final_mix:false,ffprobe:probe};
await (await import('node:fs/promises')).writeFile(resolve(outDir,'foley-stem-checkpoint.json'),`${JSON.stringify(report,null,2)}\n`);
console.log(JSON.stringify({...report,path:outPath},null,2));
