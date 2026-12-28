import { createHash } from 'node:crypto';
import { createReadStream, existsSync } from 'node:fs';
import { readFile, mkdir, writeFile, stat } from 'node:fs/promises';
import { delimiter, resolve, dirname, join } from 'node:path';
import { homedir } from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const args=process.argv.slice(2);const at=args.indexOf('--out-dir');
const outDir=resolve(at>=0?args[at+1]:join(homedir(),'Documents','acakadul-macos','audio-preview','EP001'));
const ffmpeg=(process.env.PATH||'').split(delimiter).map(p=>resolve(p,process.platform==='win32'?'ffmpeg.exe':'ffmpeg')).find(existsSync);
const ffprobe=(process.env.PATH||'').split(delimiter).map(p=>resolve(p,process.platform==='win32'?'ffprobe.exe':'ffprobe')).find(existsSync);
if(!ffmpeg||!ffprobe)throw new Error('Existing FFmpeg/FFprobe required; no installation or downloads are attempted');
const timelinePath=resolve(root,'TIMELINE.json');const timeline=JSON.parse(await readFile(timelinePath,'utf8'));const samples=timeline.audio.master_samples_per_channel;const rate=timeline.audio_hz;
const speechManifest=JSON.parse(await readFile('/tmp/acakadul-dialogue-stems/speech-stem-manifest.json','utf8'));
const speechOutputs=Object.fromEntries(speechManifest.outputs.map(x=>[x.stem,x]));
const foleyCheckpoint=JSON.parse(await readFile(resolve(root,'audio/foley/stem-checkpoint.json'),'utf8'));
const ambienceCheckpoint=JSON.parse(await readFile(resolve(root,'audio/ambience/checkpoint.json'),'utf8'));
const sources=[
  {name:'narrator',path:'/tmp/acakadul-dialogue-stems/narrator-48k-stereo.wav',expected:speechOutputs.narrator?.sha256,gain_db:-4},
  {name:'dialogue',path:'/tmp/acakadul-dialogue-stems/dialogue-48k-stereo.wav',expected:speechOutputs.dialogue?.sha256,gain_db:-4},
  {name:'foley',path:join(homedir(),'Documents','acakadul-macos','audio-foley','foley-48k-mono.wav'),expected:foleyCheckpoint.output_sha256,gain_db:-6},
  {name:'ambience',path:resolve(root,'audio/ambience/ambience-48k-mono.flac'),expected:ambienceCheckpoint.sha256,gain_db:0},
];
const hashFile=async path=>{const h=createHash('sha256');for await(const chunk of createReadStream(path))h.update(chunk);return h.digest('hex')};
for(const s of sources){if(!existsSync(s.path))throw new Error(`Missing preview input ${s.name}: ${s.path}`);if(await hashFile(s.path)!==s.expected)throw new Error(`Source hash mismatch for ${s.name}`)}
const output=resolve(outDir,'EP001-audio-preview-no-music.wav');await mkdir(outDir,{recursive:true});
const filter=`[0:a:0]volume=${sources[0].gain_db}dB[n];[1:a:0]volume=${sources[1].gain_db}dB[d];[2:a:0]pan=stereo|c0=c0|c1=c0,volume=${sources[2].gain_db}dB[f];[3:a:0]pan=stereo|c0=c0|c1=c0,volume=${sources[3].gain_db}dB[a];[n][d][f][a]amix=inputs=4:duration=longest:normalize=0:dropout_transition=0,atrim=start_sample=0:end_sample=${samples},alimiter=limit=0.891,aresample=${rate}:async=0[m]`;
const ff=spawnSync(ffmpeg,['-hide_banner','-loglevel','error','-y','-i',sources[0].path,'-i',sources[1].path,'-i',sources[2].path,'-i',sources[3].path,'-filter_complex',filter,'-map','[m]','-t',String(samples/rate),'-c:a','pcm_s24le','-ar',String(rate),'-ac','2','-map_metadata','-1',output],{encoding:'utf8',maxBuffer:4*1024*1024});
if(ff.status!==0)throw new Error(`Preview mix failed: ${ff.stderr}`);
const probeRun=spawnSync(ffprobe,['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels,bits_per_sample,duration_ts,time_base','-show_entries','format=duration,size','-of','json',output],{encoding:'utf8'});
if(probeRun.status!==0)throw new Error(`Preview probe failed: ${probeRun.stderr}`);
const probe=JSON.parse(probeRun.stdout);const st=probe.streams?.[0];if(st?.codec_name!=='pcm_s24le'||Number(st.sample_rate)!==rate||st.channels!==2||Number(st.duration_ts)!==samples||st.time_base!=='1/48000')throw new Error(`Preview exact format gate failed: ${probeRun.stdout}`);
const info=await stat(output);const loudnessRun=spawnSync(ffmpeg,['-hide_banner','-i',output,'-af','volumedetect','-f','null','-'],{encoding:'utf8',maxBuffer:2*1024*1024});if(loudnessRun.status!==0)throw new Error(`Preview level scan failed: ${loudnessRun.stderr}`);const volumeText=loudnessRun.stderr;const meanMatch=volumeText.match(/mean_volume: ([^ ]+) dB/);const peakMatch=volumeText.match(/max_volume: ([^ ]+) dB/);const report={schema_version:1,status:'owner_preview_candidate_not_final_master',output:'EP001-audio-preview-no-music.wav',path:output,sha256:await hashFile(output),bytes:info.size,duration_seconds:samples/rate,samples_per_channel:samples,sample_rate_hz:rate,channels:2,encoding:'pcm_s24le',sources:sources.map(s=>({name:s.name,sha256:s.expected,gain_db:s.gain_db})),music_included:false,active_speech_takes_unreviewed:true,known_speech_overlap_ids:['VO025/VO026','VO094/VO095'],measured_sample_peak_dbfs:peakMatch?Number(peakMatch[1]):null,mean_volume_dbfs:meanMatch?Number(meanMatch[1]):null,final_loudness_not_measured:true,final_mix:false,ffprobe:probe,external_services:false,spend_usd:0,timeline_sha256:createHash('sha256').update(await readFile(timelinePath)).digest('hex')};
await writeFile(resolve(outDir,'audio-preview-checkpoint.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
