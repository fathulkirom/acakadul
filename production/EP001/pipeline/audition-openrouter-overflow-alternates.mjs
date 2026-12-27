import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdir, readFile, rename, unlink, writeFile } from 'node:fs/promises';
import { homedir } from 'node:os';
import { basename, join } from 'node:path';
import timeline from '../TIMELINE.json' with { type: 'json' };

const MODEL = 'inworld/inworld-tts-2';
const RATE = 20;
const CAP = timeline.audio.batch_spending_cap_usd;
const RESERVE = 0.03;
const outputDir = new URL('../audio/alternate-takes/', import.meta.url).pathname;
const manifestPath = join(outputDir, 'manifest.json');
const cueManifestPath = new URL('../audio/cues/manifest.json', import.meta.url).pathname;
const mapPath = new URL('../audio/voice-map.json', import.meta.url).pathname;
const credentialPath = join(homedir(), '.config', 'acakadul', 'openrouter.json');

const tone = {
  Rian: 'Natural Indonesian, young adult man; observant, relaxed, conversational and lightly wry.',
  Damar: 'Natural Indonesian, middle-aged man; warm, measured, restrained confidence and polite.',
  Joko: 'Natural Indonesian, mature man; low relaxed voice, economical phrasing and dry humor.',
  RT: 'Natural Indonesian, practical neighborhood leader; courteous, grounded and clear.',
  'Warga 01': 'Natural Indonesian neighbor conversation; curious, cautious and ordinary, no caricature.',
  'Warga 02': 'Natural Indonesian neighbor conversation; direct, familiar, brisk and concerned, no caricature.',
  Ratih: 'Natural Indonesian adult woman; clear, firm, warm, practical and restrained.',
  Nisa: 'Natural Indonesian young adult woman; considerate, sincere, gently concerned and composed.',
  'Warga 03': 'Natural Indonesian neighbor conversation; measured and quietly uncertain, preserve uncertainty.',
  'Warga 04': 'Natural Indonesian neighbor conversation; restrained surprise, natural cadence, no mockery.',
};

function parseArgs(argv) {
  const options = { execute: false, budgetUsd: null };
  for (const arg of argv) {
    if (arg === '--execute') options.execute = true;
    else if (arg.startsWith('--budget-usd=')) options.budgetUsd = Number(arg.slice(13));
    else throw new Error(`Unsupported argument: ${arg}`);
  }
  return options;
}

async function readJson(path, label, fallback) {
  try { return JSON.parse(await readFile(path, 'utf8')); }
  catch (error) { if (error.code === 'ENOENT' && fallback) return fallback; throw new Error(`${label} is invalid or unreadable`); }
}

function probe(path) {
  return JSON.parse(execFileSync('ffprobe', ['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels','-show_entries','format=duration,size','-of','json',path], { encoding: 'utf8' }));
}

function decodedSamples(path, rate, channels) {
  const pcm = execFileSync('ffmpeg', ['-v','error','-i',path,'-f','s16le','-acodec','pcm_s16le','-ar',String(rate),'-ac',String(channels),'-'], { maxBuffer: 32 * 1024 * 1024 });
  const frameBytes = channels * 2;
  if (!pcm.length || pcm.length % frameBytes) throw new Error(`Invalid decoded PCM size: ${basename(path)}`);
  return pcm.length / frameBytes;
}

async function save(path, value) {
  const temporary = `${path}.${process.pid}.tmp`;
  await writeFile(temporary, `${JSON.stringify(value, null, 2)}\n`, { mode: 0o600, flag: 'wx' });
  await rename(temporary, path);
}

async function main() {
  const options = parseArgs(process.argv.slice(2));
  const voiceMap = await readJson(mapPath, 'Voice map');
  if (voiceMap.status !== 'owner_approved' || voiceMap.model !== MODEL) throw new Error('Owner-approved OpenRouter voice map required');
  const cues = await readJson(cueManifestPath, 'Episode cue manifest');
  const existing = await readJson(manifestPath, 'Alternate manifest', { schema: 1, entries: [] });
  if (cues.schema !== 1 || !Array.isArray(cues.entries) || existing.schema !== 1 || !Array.isArray(existing.entries)) throw new Error('Unsupported cue/alternate manifest schema');
  const allSpeech = new Map(timeline.audio.speech.map((speech) => [speech.id, speech]));
  const already = new Set(existing.entries.map((entry) => entry.cue_id));
  const rows = cues.entries.filter((entry) => entry.duration_status === 'over_slot' && !already.has(entry.cue_id)).map((entry) => {
    const speech = allSpeech.get(entry.cue_id);
    if (!speech) throw new Error(`Unknown overflow cue ${entry.cue_id}`);
    const text = timeline.cues[speech.cue_index]?.content;
    if (typeof text !== 'string') throw new Error(`Missing exact text for ${entry.cue_id}`);
    const identity = speech.voice_identity;
    let instructions = tone[identity];
    if (speech.speaker === 'Rian VO') instructions = `${instructions} This take is narration.`;
    else if (speech.speaker === 'Rian') instructions = `${instructions} This take is character dialogue.`;
    instructions += ' Speak at a slightly brisk, natural conversational pace with no deliberate pause; pronounce every word clearly. Do not truncate or mechanically accelerate.';
    const request = { model: MODEL, input: text, voice: entry.voice, instructions, response_format: 'mp3' };
    const requestSha = createHash('sha256').update(JSON.stringify(request)).digest('hex');
    const estimatedChars = request.input.length + request.instructions.length;
    return { cue_id: entry.cue_id, identity, speaker: speech.speaker, voice: entry.voice, slot_start_sample: speech.slot_start_sample, slot_end_sample: speech.slot_end_sample, slot_seconds: entry.slot_seconds, original_duration_seconds: entry.duration_seconds, request, request_sha256: requestSha, estimated_characters: estimatedChars, estimated_cost_usd: estimatedChars * RATE / 1_000_000 };
  });
  const priorAudition = await readJson(join(homedir(),'Library','Caches','acakadul','tts','manifest.json'),'TTS audition cache',{schema:1,entries:[]});
  const matrix = await readJson(join(homedir(),'Library','Caches','acakadul','tts','voice-auditions','manifest.json'),'Voice audition cache',{schema:1,entries:[]});
  const prior = [...priorAudition.entries,...matrix.entries].reduce((sum,e)=>sum+(Number(e.estimated_cost_usd)||0),0);
  const episode = cues.entries.reduce((sum,e)=>sum+(Number(e.estimated_cost_usd)||0),0);
  const alternatesPrior = existing.entries.reduce((sum,e)=>sum+(Number(e.estimated_cost_usd)||0),0);
  const pending = rows.reduce((sum,row)=>sum+row.estimated_cost_usd,0);
  const total = prior + episode + alternatesPrior + pending;
  process.stdout.write(`${JSON.stringify({mode:options.execute?'execute':'plan_only',overflow_count:cues.entries.filter(e=>e.duration_status==='over_slot').length,alternate_pending:rows.length,pending_estimated_usd:+pending.toFixed(6),previous_estimated_total_usd:+(prior+episode+alternatesPrior).toFixed(6),total_estimated_usd:+total.toFixed(6),cap_usd:CAP,reserve_usd:RESERVE,items:rows.map(({cue_id,voice,slot_seconds,original_duration_seconds,estimated_characters,estimated_cost_usd})=>({cue_id,voice,slot_seconds,original_duration_seconds,estimated_characters,estimated_cost_usd:+estimated_cost_usd.toFixed(6)}))},null,2)}\n`);
  if (!options.execute) return;
  if (!Number.isFinite(options.budgetUsd) || options.budgetUsd <= 0 || options.budgetUsd > CAP) throw new Error('Explicit budget must be within the owner-approved cap');
  if (total > CAP - RESERVE + 1e-9) throw new Error('Alternate takes would cross the cap reserve');
  if (!rows.length) return;
  const credential = await readJson(credentialPath, 'OpenRouter credential');
  if (typeof credential.api_key !== 'string' || !credential.api_key) throw new Error('OpenRouter credential missing from secure local storage');
  await mkdir(outputDir, { recursive: true, mode: 0o700 });
  for (const row of rows) {
    const file = `${row.cue_id}-${row.voice}-brisk.mp3`;
    const target = join(outputDir, file);
    const entry = { ...row, file, status: 'in_flight', billing_status: 'uncertain_after_request_start', human_review: 'pending', started_at: new Date().toISOString() };
    existing.entries.push(entry);
    await save(manifestPath, existing);
    let response;
    try {
      response = await fetch('https://openrouter.ai/api/v1/audio/speech', { method:'POST',headers:{authorization:`Bearer ${credential.api_key}`,'content-type':'application/json','http-referer':'https://github.com/fathulkirom/acakadul','x-title':'ACAKADUL EP001 overflow alternate audition'},body:JSON.stringify(row.request),signal:AbortSignal.timeout(90_000) });
    } catch (error) {
      entry.status = 'billing_uncertain'; entry.error_class = error.name === 'TimeoutError' ? 'timeout_after_request_start' : 'network_failure_after_request_start'; await save(manifestPath,existing); throw new Error(`${row.cue_id} outcome uncertain; do not retry automatically`);
    }
    if (!response.ok) { entry.status='billing_uncertain';entry.error_class=`provider_http_${response.status}`;await save(manifestPath,existing);throw new Error(`${row.cue_id} HTTP ${response.status}; no retry`); }
    const bytes = Buffer.from(await response.arrayBuffer());
    if (bytes.length < 256 || (bytes.toString('ascii',0,3)!=='ID3' && bytes[0]!==0xff)) { entry.status='validation_failed';entry.billing_status='response_received';await save(manifestPath,existing);throw new Error(`${row.cue_id} invalid MP3; no retry`); }
    const temp = `${target}.${process.pid}.tmp`;
    await writeFile(temp,bytes,{mode:0o600,flag:'wx'});
    let metadata;
    try { metadata=probe(temp); } catch { await unlink(temp).catch(()=>{});entry.status='validation_failed';entry.billing_status='response_received';await save(manifestPath,existing);throw new Error(`${row.cue_id} decode failed; no retry`); }
    await rename(temp,target);
    const stream=metadata.streams?.[0];
    if (stream?.codec_name!=='mp3' || !stream.sample_rate || !stream.channels) { entry.status='validation_failed';entry.billing_status='response_received';await save(manifestPath,existing);throw new Error(`${row.cue_id} stream metadata invalid; no retry`); }
    const samples=decodedSamples(target,Number(stream.sample_rate),Number(stream.channels));
    entry.output_sha256=createHash('sha256').update(bytes).digest('hex');entry.bytes=bytes.length;entry.sample_rate=Number(stream.sample_rate);entry.channels=stream.channels;entry.actual_sample_count=samples;entry.duration_seconds=samples/entry.sample_rate;entry.duration_status=entry.duration_seconds<=row.slot_seconds?'within_slot':'over_slot';entry.status='decoded';entry.billing_status='estimated';entry.completed_at=new Date().toISOString();
    await save(manifestPath,existing);
    process.stdout.write(`${JSON.stringify({cue_id:row.cue_id,file,duration_seconds:entry.duration_seconds,slot_seconds:row.slot_seconds,duration_status:entry.duration_status})}\n`);
  }
}

main().catch((error)=>{process.stderr.write(`${error.message}\n`);process.exitCode=1;});
