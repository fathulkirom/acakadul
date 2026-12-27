import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, rename, unlink, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { join } from 'node:path';
import timeline from '../TIMELINE.json' with { type: 'json' };

const MODEL='inworld/inworld-tts-2', RATE=20, CAP=timeline.audio.batch_spending_cap_usd, RESERVE=0.005;
const dir=new URL('../audio/alternate-takes/',import.meta.url).pathname;
const manifestPath=join(dir,'manifest.json');
const cuesPath=new URL('../audio/cues/manifest.json',import.meta.url).pathname;
const mapPath=new URL('../audio/voice-map.json',import.meta.url).pathname;
const credentialPath=join(homedir(),'.config','acakadul','openrouter.json');

function parse(argv){let execute=false,budget=null,variant='compact';for(const a of argv){if(a==='--execute')execute=true;else if(a.startsWith('--budget-usd='))budget=Number(a.slice(13));else if(a.startsWith('--variant='))variant=a.slice(10);else throw Error(`Unsupported argument ${a}`);}if(!['compact','no-pause'].includes(variant))throw Error('Unsupported alternate variant');return{execute,budget,variant};}
async function json(path,label,fallback){try{return JSON.parse(await readFile(path,'utf8'));}catch(e){if(e.code==='ENOENT'&&fallback)return fallback;throw Error(`${label} invalid or unavailable`);}}
function probe(path){return JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels','-show_entries','format=duration,size','-of','json',path],{encoding:'utf8'}));}
function samples(path,rate,channels){const pcm=execFileSync('ffmpeg',['-v','error','-i',path,'-f','s16le','-acodec','pcm_s16le','-ar',String(rate),'-ac',String(channels),'-'],{maxBuffer:16*1024*1024});if(!pcm.length||pcm.length%(channels*2))throw Error('Bad decoded PCM');return pcm.length/(channels*2);}
async function save(value){const tmp=`${manifestPath}.${process.pid}.tmp`;await writeFile(tmp,JSON.stringify(value,null,2)+'\n',{mode:0o600,flag:'wx'});await rename(tmp,manifestPath);}

async function main(){
  const options=parse(process.argv.slice(2));
  const [map,cues,manifest]=await Promise.all([json(mapPath,'Voice map'),json(cuesPath,'Cue manifest'),json(manifestPath,'Alternate manifest',{schema:1,entries:[]})]);
  if(map.status!=='owner_approved'||map.model!==MODEL||!Array.isArray(cues.entries)||manifest.schema!==1||!Array.isArray(manifest.entries))throw Error('Approved map or manifest schema missing');
  const spoken=new Map(timeline.audio.speech.map(x=>[x.id,x]));
  const variantEntries=manifest.entries.filter(x=>x.variant===options.variant);
  const uncertain=variantEntries.find(x=>x.status!=='decoded');
  if(uncertain)throw Error(uncertain.cue_id+' '+options.variant+' request status '+uncertain.status+'; manual reconciliation required');
  const briskFits=new Set(manifest.entries.filter(x=>x.file?.endsWith('-brisk.mp3')&&x.status==='decoded'&&x.duration_status==='within_slot').map(x=>x.cue_id));
  const compactFits=new Set(manifest.entries.filter(x=>x.variant==='compact'&&x.status==='decoded'&&x.duration_status==='within_slot').map(x=>x.cue_id));
  const completedIds=new Set(variantEntries.map(x=>x.cue_id));
  const pending=cues.entries.filter((e,index)=>{
    if(e.duration_status!=='over_slot'||briskFits.has(e.cue_id)||completedIds.has(e.cue_id))return false;
    if(options.variant==='compact')return true;
    const next=timeline.audio.speech[timeline.audio.speech.findIndex(x=>x.id===e.cue_id)+1];
    return !compactFits.has(e.cue_id)&&next?.slot_start_sample===e.slot_end_sample;
  }).map(e=>{
    const speech=spoken.get(e.cue_id);if(!speech)throw Error(`Unknown cue ${e.cue_id}`);
    const input=timeline.cues[speech.cue_index].content;
    let instructions=options.variant==='no-pause'?'Natural Indonesian; keep the punctuation, avoid extended inter-phrase silence, and preserve every word.':'Natural Indonesian, clear and concise; no unnecessary pause. Preserve every word.';
    if(options.variant!=='no-pause'&&speech.speaker==='Rian VO')instructions+=' Intimate narrator.';else if(options.variant!=='no-pause'&&speech.speaker==='Rian')instructions+=' Spontaneous dialogue.';
    const request={model:MODEL,input,voice:e.voice,instructions,response_format:'mp3'};
    return{cue_id:e.cue_id,identity:e.identity,speaker:e.speaker,voice:e.voice,slot_start_sample:e.slot_start_sample,slot_end_sample:e.slot_end_sample,slot_seconds:e.slot_seconds,source_duration_seconds:e.duration_seconds,request,request_sha256:createHash('sha256').update(JSON.stringify(request)).digest('hex'),estimated_characters:input.length+instructions.length};
  }).map(x=>({...x,estimated_cost_usd:x.estimated_characters*RATE/1_000_000}));
  const [prior,matrix]=await Promise.all([json(join(homedir(),'Library','Caches','acakadul','tts','manifest.json'),'TTS cache',{schema:1,entries:[]}),json(join(homedir(),'Library','Caches','acakadul','tts','voice-auditions','manifest.json'),'Audition cache',{schema:1,entries:[]})]);
  const estimatedBefore=[...prior.entries,...matrix.entries].reduce((s,e)=>s+(Number(e.estimated_cost_usd)||0),0)+cues.entries.reduce((s,e)=>s+(Number(e.estimated_cost_usd)||0),0)+manifest.entries.reduce((s,e)=>s+(Number(e.estimated_cost_usd)||0),0);
  const pendingUsd=pending.reduce((s,e)=>s+e.estimated_cost_usd,0),total=estimatedBefore+pendingUsd;
  process.stdout.write(JSON.stringify({mode:options.execute?'execute':'plan_only',variant:options.variant,pending_count:pending.length,pending_estimated_usd:+pendingUsd.toFixed(6),prior_estimated_total_usd:+estimatedBefore.toFixed(6),total_estimated_usd:+total.toFixed(6),cap_usd:CAP,reserve_usd:RESERVE,items:pending.map(e=>({cue_id:e.cue_id,slot_seconds:e.slot_seconds,source_duration_seconds:e.source_duration_seconds,estimated_cost_usd:+e.estimated_cost_usd.toFixed(6)}))},null,2)+'\n');
  if(!options.execute)return;
  if(!Number.isFinite(options.budget)||options.budget<=0||options.budget>CAP)throw Error('Execution requires an explicit budget within owner cap');
  if(total>CAP-RESERVE+1e-9)throw Error('Compact alternatives exceed cap after reserve');
  const cred=await json(credentialPath,'OpenRouter credential');if(typeof cred.api_key!=='string'||!cred.api_key)throw Error('OpenRouter credential missing');
  await mkdir(dir,{recursive:true,mode:0o700});
  for(const row of pending){
    const file=`${row.cue_id}-${row.voice}-${options.variant}.mp3`,target=join(dir,file);
    const entry={...row,variant:options.variant,file,status:'in_flight',billing_status:'uncertain_after_request_start',human_review:'pending',started_at:new Date().toISOString()};manifest.entries.push(entry);await save(manifest);
    let response;try{response=await fetch('https://openrouter.ai/api/v1/audio/speech',{method:'POST',headers:{authorization:`Bearer ${cred.api_key}`,'content-type':'application/json','http-referer':'https://github.com/fathulkirom/acakadul','x-title':'ACAKADUL EP001 compact timing alternate'},body:JSON.stringify(row.request),signal:AbortSignal.timeout(90_000)});}catch(e){entry.status='billing_uncertain';entry.error_class=e.name==='TimeoutError'?'timeout_after_request_start':'network_failure_after_request_start';await save(manifest);throw Error(`${row.cue_id} uncertain; do not retry automatically`);}
    if(!response.ok){entry.status='billing_uncertain';entry.error_class=`provider_http_${response.status}`;await save(manifest);throw Error(`${row.cue_id} HTTP ${response.status}; no retry`);}
    const bytes=Buffer.from(await response.arrayBuffer());if(bytes.length<256||(bytes.toString('ascii',0,3)!=='ID3'&&bytes[0]!==0xff)){entry.status='validation_failed';entry.billing_status='response_received';await save(manifest);throw Error(`${row.cue_id} invalid MP3; no retry`);}
    const tmp=`${target}.${process.pid}.tmp`;await writeFile(tmp,bytes,{mode:0o600,flag:'wx'});let meta;try{meta=probe(tmp);}catch{await unlink(tmp).catch(()=>{});entry.status='validation_failed';entry.billing_status='response_received';await save(manifest);throw Error(`${row.cue_id} failed decode; no retry`);}await rename(tmp,target);
    const stream=meta.streams?.[0];if(stream?.codec_name!=='mp3'||!stream.sample_rate||!stream.channels){entry.status='validation_failed';entry.billing_status='response_received';await save(manifest);throw Error(`${row.cue_id} bad stream metadata; no retry`);}
    entry.output_sha256=createHash('sha256').update(bytes).digest('hex');entry.bytes=bytes.length;entry.sample_rate=Number(stream.sample_rate);entry.channels=stream.channels;entry.actual_sample_count=samples(target,entry.sample_rate,entry.channels);entry.duration_seconds=entry.actual_sample_count/entry.sample_rate;entry.duration_status=entry.actual_sample_count<=row.slot_end_sample-row.slot_start_sample?'within_slot':'over_slot';entry.status='decoded';entry.billing_status='estimated';entry.completed_at=new Date().toISOString();await save(manifest);
    process.stdout.write(JSON.stringify({cue_id:row.cue_id,file,duration_seconds:entry.duration_seconds,slot_seconds:entry.slot_seconds,duration_status:entry.duration_status})+'\n');
  }
}
main().catch(e=>{process.stderr.write(`${e.message}\n`);process.exitCode=1;});
