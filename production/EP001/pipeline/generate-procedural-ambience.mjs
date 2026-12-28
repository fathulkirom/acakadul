import { createHash } from 'node:crypto';
import { createWriteStream, existsSync } from 'node:fs';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { once } from 'node:events';
import { resolve, dirname, delimiter } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn, spawnSync } from 'node:child_process';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const timelinePath=resolve(root,'TIMELINE.json');
const timelineBytes=await readFile(timelinePath);
const timeline=JSON.parse(timelineBytes.toString('utf8'));
const manifestPath=resolve(root,'audio/ambience/manifest.json');
const manifest=JSON.parse(await readFile(manifestPath,'utf8'));
const ffmpeg=(process.env.PATH||'').split(delimiter).map(p=>resolve(p,process.platform==='win32'?'ffmpeg.exe':'ffmpeg')).find(existsSync);
if(!ffmpeg)throw new Error('FFmpeg not found on PATH; no dependency download is attempted');
const rate=48000,total=timeline.audio.master_samples_per_channel;
if(rate!==timeline.audio_hz||total!==manifest.duration_samples_per_channel)throw new Error('Ambience source/master format mismatch');
const familyFor=plate=>{
  if(/^WARUNG_|^COFFEE_/.test(plate))return 'warung';
  if(/^DINING_/.test(plate))return 'dining';
  if(/^EVENT_/.test(plate))return 'event';
  if(/^GOSSIP_|^GANG_|^TOW_|^SEDAN_/.test(plate)||['RIAN_TERRACE','KEY_INSERT','GATE','WATCH','IURAN','PHONE_GROUP'].includes(plate))return 'street';
  if(/^DAMAR_|^RT_|^CARPORT_|^PHONE_/.test(plate))return 'home';
  throw new Error(`No authored ambience profile for visual plate ${plate}`);
};
const segments=[];
for(const shot of timeline.subshots){
  const plate=shot.visual_2d?.plate;
  const family=familyFor(plate);
  const previous=segments.at(-1);
  if(previous&&previous.family===family&&previous.end_frame===shot.start_frame){previous.end_frame=shot.end_frame;previous.plates.push(plate)}
  else segments.push({start_frame:shot.start_frame,end_frame:shot.end_frame,family,plates:[plate]});
}
if(segments[0]?.start_frame!==0||segments.at(-1)?.end_frame!==timeline.frame_count||segments.some((s,i)=>i&&segments[i-1].end_frame!==s.start_frame))throw new Error('Ambience map must cover all frames contiguously');
const xorshift=seed=>{let x=seed>>>0||1;return()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return(x>>>0)/0x100000000}};
const random=xorshift(0xACADA001);
const crossfadeSamples=Math.round(rate*manifest.transition.profile_crossfade_ms/1000);
let lp=0,lp2=0,mur=0,mur2=0;
let phaseFan=0,phaseHum=0;
const birdEvents=[];let birdAt=2.7;
while(birdAt<540){birdAt+=3.5+random()*7.0;birdEvents.push({start:Math.round(birdAt*rate),duration:Math.round((0.18+random()*0.28)*rate),low:1500+random()*700,high:2300+random()*1200,amp:0.035+random()*0.02});}
const profile=(family,noise,low,high,filtered,murmur,clock,fan)=>{
  if(family==='street')return low*.32+high*.075+filtered*.10+murmur*.006;
  if(family==='home')return low*.18+high*.042+filtered*.045+murmur*.003;
  if(family==='warung')return low*.22+high*.038+filtered*.08+murmur*.035;
  if(family==='dining')return low*.075+high*.009+fan*.035+clock*.035;
  return low*.2+high*.033+filtered*.065+murmur*.045;
};
const segmentsSamples=segments.map(s=>({...s,start:s.start_frame*2000,end:s.end_frame*2000}));
let segmentIndex=0;
const output=resolve(root,'audio/ambience/ambience-48k-mono.flac');
await mkdir(dirname(output),{recursive:true});
const ff=spawn(ffmpeg,['-hide_banner','-loglevel','error','-y','-f','s24le','-ar',String(rate),'-ac','1','-i','pipe:0','-map_metadata','-1','-compression_level','8','-c:a','flac','-sample_fmt','s32','-ar',String(rate),output],{stdio:['pipe','ignore','pipe'],shell:false});
const stderr=[];ff.stderr.setEncoding('utf8');ff.stderr.on('data',x=>stderr.push(x));
const hash=()=>createHash('sha256');const blockSeconds=1;let peak=0,sumSq=0,nonzero=0,zeroRun=0,longestZeroRun=0;let birdIndex=0;
for(let blockStart=0;blockStart<total;blockStart+=rate*blockSeconds){
  const count=Math.min(rate*blockSeconds,total-blockStart);const pcm=Buffer.allocUnsafe(count*3);
  for(let i=0;i<count;i++){
    const absolute=blockStart+i;
    while(segmentIndex+1<segmentsSamples.length&&absolute>=segmentsSamples[segmentIndex].end)segmentIndex++;
    const seg=segmentsSamples[segmentIndex];
    const noise=random()*2-1;lp=lp*.997+noise*.003;const high=noise-lp;lp2=lp2*.9993+noise*.0007;
    mur=mur*.992+(random()*2-1)*.008;mur2=mur2*.975+(random()*2-1)*.025;
    phaseFan+=2*Math.PI*47/rate;phaseHum+=2*Math.PI*1.7/rate;
    const fan=Math.sin(phaseFan),clock=Math.sin(phaseHum)>0.998?1:0;
    let target=profile(seg.family,noise,lp,high,lp2,mur*.6+mur2*.4,clock,fan);
    let previous=target;
    if(seg.start>0&&absolute-seg.start<crossfadeSamples){
      const prevSeg=segmentsSamples[segmentIndex-1];if(prevSeg)previous=profile(prevSeg.family,noise,lp,high,lp2,mur*.6+mur2*.4,clock,fan);
      const a=(absolute-seg.start)/crossfadeSamples;target=previous*(1-a)+target*a;
    }
    while(birdIndex<birdEvents.length&&birdEvents[birdIndex].start+birdEvents[birdIndex].duration<absolute)birdIndex++;
    const bird=birdEvents[birdIndex];let birdSignal=0;
    if(bird&&absolute>=bird.start&&absolute<bird.start+bird.duration&&(seg.family==='street'||seg.family==='warung'||seg.family==='event')){
      const p=(absolute-bird.start)/bird.duration;const hz=bird.low+(bird.high-bird.low)*p;const env=Math.sin(Math.PI*p)**2;birdSignal=Math.sin(2*Math.PI*hz*(absolute-bird.start)/rate)*bird.amp*env;
    }
    const distantRoad=(seg.family==='street'||seg.family==='warung'||seg.family==='event')?Math.sin(phaseHum*.11)*Math.max(0,lp2)*.025:0;
    const sample=(target+birdSignal+distantRoad)*0.12;
    const value=Math.max(-8388608,Math.min(8388607,Math.round(sample*8388607)));
    if(value){nonzero++;zeroRun=0}else{zeroRun++;longestZeroRun=Math.max(longestZeroRun,zeroRun)}peak=Math.max(peak,Math.abs(value));sumSq+=value*value;
    const off=i*3;pcm[off]=value&255;pcm[off+1]=(value>>8)&255;pcm[off+2]=(value>>16)&255;
  }
  if(!ff.stdin.write(pcm))await once(ff.stdin,'drain');
}
ff.stdin.end();const [code]=await once(ff,'close');if(code!==0)throw new Error(`FFmpeg FLAC encode failed: ${stderr.join('').slice(-2000)}`);
const probeRun=spawnSync((process.env.PATH||'').split(delimiter).map(p=>resolve(p,process.platform==='win32'?'ffprobe.exe':'ffprobe')).find(existsSync),['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels,bits_per_sample,duration_ts,time_base','-show_entries','format=duration,size','-of','json',output],{encoding:'utf8'});
if(probeRun.status!==0)throw new Error(`Ambience FLAC probe failed: ${probeRun.stderr}`);
const probe=JSON.parse(probeRun.stdout),st=probe.streams?.[0];if(st?.codec_name!=='flac'||Number(st.sample_rate)!==rate||st.channels!==1||Number(st.duration_ts)!==total)throw new Error(`Ambience format/sample gate failed: ${probeRun.stdout}`);
if(longestZeroRun>Math.round(rate*.01))throw new Error(`Ambience has a digital mute run of ${longestZeroRun} samples`);
const data=await readFile(output);const outHash=createHash('sha256').update(data).digest('hex');const report={schema_version:1,status:'candidate_waiting_owner_listening_and_visual_review',generator_sha256:createHash('sha256').update(await readFile(fileURLToPath(import.meta.url))).digest('hex'),timeline_sha256:createHash('sha256').update(timelineBytes).digest('hex'),source_commit:spawnSync('git',['rev-parse','HEAD'],{cwd:resolve(root,'..','..'),encoding:'utf8'}).stdout.trim(),manifest_sha256:createHash('sha256').update(await readFile(manifestPath)).digest('hex'),output:'production/EP001/audio/ambience/ambience-48k-mono.flac',sha256:outHash,bytes:data.length,decoded_format:'pcm_s24le',sample_rate_hz:rate,channels:1,samples_per_channel:total,duration_seconds:total/rate,peak_dbfs:Number((20*Math.log10(peak/8388607)).toFixed(3)),rms_dbfs:Number((20*Math.log10(Math.sqrt(sumSq/total)/8388607)).toFixed(3)),nonzero_samples:nonzero,zero_samples:total-nonzero,longest_zero_run_samples:longestZeroRun,continuous_ambience:true,segments:segments.map(s=>({start_frame:s.start_frame,end_frame:s.end_frame,start_sample:s.start_frame*2000,end_sample:s.end_frame*2000,family:s.family,plates:[...new Set(s.plates)]})),bird_event_count:birdEvents.length,external_services:false,spend_usd:0,final_mix:false,ffprobe:probe};
await writeFile(resolve(root,'audio/ambience/checkpoint.json'),JSON.stringify(report,null,2)+'\n');
const html=`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ACAKADUL EP001 · Ambience review</title><style>body{font:16px/1.5 system-ui;background:#f1eee7;color:#252723;max-width:900px;margin:auto;padding:24px}article{background:#fffdf8;border:1px solid #d7d0c4;border-radius:12px;padding:18px;margin:14px 0}audio{width:100%}label{display:inline-grid;gap:5px;margin:10px 18px 0 0}select,input,button{padding:8px}</style><h1>Ambience candidate · ACAKADUL EP001</h1><p>Continuous, non-musical procedural bed mapped from active visual plates. Listen to representative places and silence; it is a candidate and has not been mixed with speech or foley.</p><audio controls preload="metadata" src="./ambience-48k-mono.flac"></audio><p>540 seconds · 48 kHz lossless mono · no music or intelligible speech</p><label>Review <select id="outcome"><option>Belum ditinjau</option><option>Layak sebagai kandidat</option><option>Perlu revisi</option><option>Bed/location map perlu revisi</option></select></label><label>Catatan <input id="notes" type="text" placeholder="Level, tekstur, transisi lokasi, room tone"></label><button id="export">Ekspor review JSON</button><span id="status" role="status"></span><script>(()=>{const key='acakadul.ep001.ambience-review.v1';const outcome=document.querySelector('#outcome'),notes=document.querySelector('#notes'),status=document.querySelector('#status');try{const s=JSON.parse(localStorage.getItem(key)||'{}');outcome.value=s.outcome||outcome.value;notes.value=s.notes||''}catch{};const save=()=>{const state={outcome:outcome.value,notes:notes.value};try{localStorage.setItem(key,JSON.stringify(state));status.textContent=' Tersimpan lokal'}catch{status.textContent=' Ekspor untuk menyimpan'}};outcome.onchange=save;notes.oninput=save;document.querySelector('#export').onclick=()=>{save();const data={schema_version:1,project:'ACAKADUL EP001',cue_id:'AMB001',outcome:outcome.value,notes:notes.value,source_sha256:'${outHash}'};const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\\n'],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='acakadul-ep001-ambience-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}})()</script>`;
await writeFile(resolve(root,'audio/ambience/ambience-review.html'),html);
console.log(JSON.stringify({...report,review_page:'production/EP001/audio/ambience/ambience-review.html'},null,2));
