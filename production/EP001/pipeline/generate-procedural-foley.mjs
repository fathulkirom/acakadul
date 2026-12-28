import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { homedir } from 'node:os';
import { delimiter, resolve, dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const pipelineDir = dirname(fileURLToPath(import.meta.url));
const root = resolve(pipelineDir, '..');
const projectRoot = resolve(root, '..', '..');
const manifestPath = resolve(root, 'audio/foley/manifest.json');
const manifest = JSON.parse(await readFile(manifestPath, 'utf8'));
const timeline = JSON.parse(await readFile(resolve(root, 'TIMELINE.json'), 'utf8'));
const timelineEvents = timeline.audio.foley;
if (manifest.events.length !== timelineEvents.length) throw new Error('Foley source manifest must cover every provisional timeline event exactly once');
for (let index = 0; index < manifest.events.length; index += 1) {
  const event = manifest.events[index]; const source = timelineEvents[index];
  if (event.frame !== source.frame || event.sample !== source.sample || event.event !== source.event) throw new Error(`Foley event timing/source drift at index ${index}: ${event.id}`);
  if (!Number.isSafeInteger(event.frame) || event.sample !== event.frame * (timeline.audio_hz / timeline.fps) || event.sample < 0) throw new Error(`Invalid sample-accurate foley timing for ${event.id}`);
  if (event.sample + Math.round(event.duration_ms * timeline.audio_hz / 1000) > timeline.audio.master_samples_per_channel) throw new Error(`Foley event exceeds the locked master for ${event.id}`);
}
const args = process.argv.slice(2);
const outArg = args.indexOf('--out-dir');
const outDir = resolve(outArg >= 0 ? args[outArg + 1] : (process.env.ACAKADUL_AUDIO_OUT_DIR || join(homedir(), 'Documents', 'acakadul-macos', 'audio-foley')));
const ffprobe = (process.env.PATH ?? '').split(delimiter).map((part) => resolve(part, process.platform === 'win32' ? 'ffprobe.exe' : 'ffprobe')).find(existsSync);
if (!ffprobe) throw new Error('FFprobe is required from the existing installation; no package download is attempted');
const rate = manifest.sample_rate_hz;
if (rate !== 48000 || manifest.channels !== 1 || manifest.encoding !== 'pcm_s24le') throw new Error('Unsupported foley master format');

const hash = (buffer) => createHash('sha256').update(buffer).digest('hex');
const xorshift = (seed) => { let x = seed >>> 0 || 1; return () => { x ^= x << 13; x ^= x >>> 17; x ^= x << 5; return (x >>> 0) / 0x100000000; }; };
const clamp = (x) => Math.max(-1, Math.min(1, x));
const envelope = (t, duration, attack = 0.008, release = 0.12) => Math.min(1, t / attack, (duration - t) / release, 1);
function render(event) {
  const length = Math.round(event.duration_ms * rate / 1000);
  const samples = new Float64Array(length);
  const random = xorshift(event.seed);
  const noise = () => random() * 2 - 1;
  const phase = new Map();
  const sin = (f) => { const p = phase.get(f) ?? 0; phase.set(f, p + 2 * Math.PI * f / rate); return Math.sin(p); };
  const sweepPhase = new Map();
  const sweptSin = (key, f) => { const p = sweepPhase.get(key) ?? 0; sweepPhase.set(key, p + 2 * Math.PI * f / rate); return Math.sin(p); }
  const duration = length / rate;
  const addMode = (i, f, amp, tau, offset = 0) => samples[i] += amp * sin(f + offset, i) * Math.exp(-i / rate / tau);
  for (let i = 0; i < length; i += 1) {
    const t = i / rate;
    const n = noise();
    const env = Math.max(0, envelope(t, duration, 0.006, Math.min(0.3, duration * 0.35)));
    switch (event.recipe) {
      case 'wood_tool_tap': {
        const hit = Math.exp(-t * 24);
        samples[i] += n * 0.11 * hit;
        addMode(i, 165, 0.44, 0.075); addMode(i, 390, 0.21, 0.048); addMode(i, 760, 0.08, 0.031);
        break;
      }
      case 'cloth_handle_rub': {
        const swell = 0.42 + 0.58 * Math.sin(Math.PI * t / duration) ** 2;
        samples[i] += (n * 0.085 + sweptSin('cloth', 74 + 18 * Math.sin(t * 11)) * 0.035) * env * swell;
        break;
      }
      case 'paper_cash_setdown': {
        const hit = Math.exp(-t * 38);
        samples[i] += n * (0.055 * env + 0.12 * hit) + sin(225) * 0.10 * Math.exp(-t * 30);
        break;
      }
      case 'paper_ledger_slide': {
        const rasp = 0.55 + 0.45 * Math.sin(2 * Math.PI * 2.8 * t) ** 2;
        samples[i] += n * 0.10 * env * rasp + sin(105) * 0.025 * env;
        break;
      }
      case 'wood_paper_stop': {
        const hit = Math.exp(-t * 31);
        samples[i] += n * (0.09 * hit + 0.035 * env) + sin(210) * 0.19 * hit + sin(480) * 0.055 * hit;
        break;
      }
      case 'small_motor_shutdown': {
        const fade = Math.exp(-t * 2.5);
        const hz = 102 - 27 * Math.min(1, t / duration);
        samples[i] += fade * (0.19 * sweptSin('motor-1', hz) + 0.105 * sweptSin('motor-2', hz * 2.03) + 0.047 * sweptSin('motor-3', hz * 3.04) + n * 0.025);
        samples[i] += 0.015 * n * env;
        break;
      }
      case 'metal_stand_click': {
        const hit = Math.exp(-t * 30);
        samples[i] += n * 0.075 * hit;
        addMode(i, 740, 0.26, 0.047); addMode(i, 1450, 0.105, 0.03); addMode(i, 2350, 0.035, 0.018);
        break;
      }
      case 'compact_shutter_01': case 'compact_shutter_02': case 'compact_shutter_03': {
        const delay = event.recipe.endsWith('02') ? 0.014 : event.recipe.endsWith('03') ? 0.009 : 0.012;
        const first = Math.exp(-t * 120);
        const second = Math.exp(-Math.max(0, t - delay) * 85) * (t >= delay ? 1 : 0);
        samples[i] += n * (0.13 * first + 0.075 * second) + sin(1180) * (0.11 * first + 0.055 * second);
        break;
      }
      case 'small_key_handoff': {
        const hit = Math.exp(-t * 17);
        samples[i] += n * 0.045 * hit;
        addMode(i, 1040, 0.16, 0.062); addMode(i, 1920, 0.08, 0.038); addMode(i, 2780, 0.025, 0.021);
        break;
      }
      case 'wood_furniture_creak': {
        const sweep = 195 + 75 * Math.sin(Math.PI * t / duration);
        const body = sweptSin('creak-1', sweep) * 0.20 + sweptSin('creak-2', sweep * 1.51) * 0.065;
        const friction = n * (0.055 + 0.04 * Math.sin(Math.PI * 4 * t / duration) ** 2);
        samples[i] += (body + friction) * env;
        break;
      }
      default: throw new Error(`Unknown foley recipe ${event.recipe}`);
    }
  }
  let peak = 0;
  for (const value of samples) peak = Math.max(peak, Math.abs(value));
  if (!(peak > 0)) throw new Error(`Silent foley event ${event.id}`);
  const targetPeak = 10 ** (-12 / 20);
  const gain = targetPeak / peak;
  const pcm = Buffer.allocUnsafe(length * 3);
  for (let i = 0; i < length; i += 1) {
    const value = Math.round(clamp(samples[i] * gain) * 8388607);
    pcm[i * 3] = value & 255; pcm[i * 3 + 1] = (value >> 8) & 255; pcm[i * 3 + 2] = (value >> 16) & 255;
  }
  const header = Buffer.alloc(44);
  header.write('RIFF', 0); header.writeUInt32LE(36 + pcm.length, 4); header.write('WAVE', 8);
  header.write('fmt ', 12); header.writeUInt32LE(16, 16); header.writeUInt16LE(1, 20);
  header.writeUInt16LE(1, 22); header.writeUInt32LE(rate, 24); header.writeUInt32LE(rate * 3, 28);
  header.writeUInt16LE(3, 32); header.writeUInt16LE(24, 34); header.write('data', 36); header.writeUInt32LE(pcm.length, 40);
  return { bytes: Buffer.concat([header, pcm]), samples: length, peak_dbfs: -12, gain_db: Number((20 * Math.log10(gain)).toFixed(4)) };
}

await mkdir(outDir, { recursive: true });
const outputs = [];
for (const event of manifest.events) {
  const { bytes, samples, peak_dbfs, gain_db } = render(event);
  const file = `${event.id}-${event.recipe}.wav`;
  const path = resolve(outDir, file);
  await writeFile(path, bytes);
  const probeRun = spawnSync(ffprobe, ['-v','error','-select_streams','a:0','-show_entries','stream=codec_name,sample_rate,channels,bits_per_sample,duration_ts,time_base','-of','json',path], { encoding:'utf8' });
  if (probeRun.status !== 0) throw new Error(`FFprobe failed ${file}: ${probeRun.stderr}`);
  const stream = JSON.parse(probeRun.stdout).streams?.[0];
  if (stream?.codec_name !== 'pcm_s24le' || Number(stream.sample_rate) !== rate || stream.channels !== 1 || Number(stream.duration_ts) !== samples || stream.time_base !== '1/48000') throw new Error(`Audio format gate failed for ${file}: ${probeRun.stdout}`);
  outputs.push({ id:event.id, recipe:event.recipe, file, sha256:hash(bytes), bytes:bytes.length, samples_per_channel:samples, duration_seconds:samples/rate, peak_dbfs, generation_gain_db:gain_db, ffprobe:stream });
}
const git = spawnSync('git',['rev-parse','HEAD'],{cwd:projectRoot,encoding:'utf8'});
const report = { schema_version:1, status:'generated_candidate_waiting_listening_and_scene_sync_review', source_commit:git.stdout.trim(), generator_sha256:hash(await readFile(fileURLToPath(import.meta.url))), source_manifest_sha256:hash(await readFile(manifestPath)), sample_rate_hz:rate, channels:1, encoding:'pcm_s24le', spend_usd:0, external_services:false, output_directory:outDir, outputs };
const reportPath = resolve(outDir,'foley-checkpoint.json');
await writeFile(reportPath,`${JSON.stringify(report,null,2)}\n`);
const escape = (value) => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('\"','&quot;');
const cards = manifest.events.map((event) => `<article><h2>${escape(event.id)} · ${escape(event.event)}</h2><p>Frame ${event.frame} · sample ${event.sample} · ${event.duration_ms} ms · ${escape(event.recipe)}</p><audio controls preload=\"none\" src=\"${escape(outputs.find((item)=>item.id===event.id).file)}\"></audio><label>Review <select><option>Belum ditinjau</option><option>Layak sebagai kandidat</option><option>Perlu revisi</option><option>Tidak relevan dengan shot</option></select></label><label>Catatan <input type=\"text\" placeholder=\"Kualitas, timing visual, level\"></label></article>`).join('');
const review = `<!doctype html><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><title>ACAKADUL EP001 · Foley review</title><style>body{font:16px/1.5 system-ui;background:#f1eee7;color:#252723;max-width:900px;margin:auto;padding:24px}article{background:#fffdf8;border:1px solid #d7d0c4;border-radius:12px;padding:18px;margin:14px 0}audio{width:100%}label{display:inline-grid;gap:5px;margin:10px 18px 0 0}select,input,button{padding:8px}</style><h1>Foley candidate review · ACAKADUL EP001</h1><p>Candidate procedural Foley, generated locally at 48 kHz mono PCM24. These are auditions only; approve against the shot and mix context. Choices save in this browser. Export the JSON and return it to production.</p><button id=\"export\">Ekspor review JSON</button><span id=\"status\" role=\"status\"></span>${cards}<script>(()=>{const key='acakadul.ep001.foley-review.v1';const cards=[...document.querySelectorAll('article')].map(a=>({id:a.querySelector('h2').textContent.split(' · ')[0],select:a.querySelector('select'),note:a.querySelector('input')}));let state={};try{state=JSON.parse(localStorage.getItem(key)||'{}')}catch{};for(const c of cards){const s=state[c.id]||{};if(s.outcome)c.select.value=s.outcome;if(s.notes)c.note.value=s.notes;const save=()=>{state[c.id]={outcome:c.select.value,notes:c.note.value};try{localStorage.setItem(key,JSON.stringify(state));document.querySelector('#status').textContent=' Tersimpan lokal'}catch{document.querySelector('#status').textContent=' Ekspor untuk menyimpan'}};c.select.onchange=save;c.note.oninput=save}document.querySelector('#export').onclick=()=>{const data={schema_version:1,project:'ACAKADUL EP001',items:cards.map(c=>({cue_id:c.id,outcome:c.select.value,notes:c.note.value}))};const u=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\\n'],{type:'application/json'}));const a=document.createElement('a');a.href=u;a.download='acakadul-ep001-foley-review.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)}})()</script>`;
await writeFile(resolve(outDir,'foley-review.html'),review);
console.log(JSON.stringify({...report,review_page:resolve(outDir,'foley-review.html')},null,2));
