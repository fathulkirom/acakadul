import { spawn } from 'node:child_process';
import { readFile, mkdir, writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import os from 'node:os';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'../../..');
const timeline=JSON.parse(await readFile(resolve(root,'production/EP001/TIMELINE.json'),'utf8'));
const capture=resolve(root,'production/EP001/visual/capture-review.mjs');
const outputDir=resolve(root,'production/EP001/benchmarks');
await mkdir(outputDir,{recursive:true});
const runs=[];
for(const benchmark of timeline.render.benchmarks) {
  const out=resolve('/tmp/acakadul-benchmark',`${benchmark.id}.mp4`);
  const child=spawn(process.execPath,[capture,'--start',String(benchmark.start_frame),'--end',String(benchmark.end_frame),'--repeat','4','--out',out],{cwd:root,stdio:['ignore','pipe','pipe'],shell:false});
  let stdout='',stderr=''; child.stdout.setEncoding('utf8'); child.stderr.setEncoding('utf8');
  child.stdout.on('data',x=>stdout+=x); child.stderr.on('data',x=>stderr+=x);
  const code=await new Promise((resolveCode,reject)=>{child.once('error',reject);child.once('close',resolveCode)});
  if(code!==0) throw new Error(`${benchmark.id} failed (${code}): ${stderr.slice(-4000)}`);
  runs.push(JSON.parse(stdout));
  console.log(`${benchmark.id}: ${runs.at(-1).passes.map(p=>`${p.fps.toFixed(2)}fps/${p.seconds.toFixed(2)}s`).join(', ')}`);
}
const hash=async path=>createHash('sha256').update(await readFile(path)).digest('hex');
const report={
  captured_at:new Date().toISOString(),host:os.hostname(),platform:`${os.platform()} ${os.arch()}`,cpu:os.cpus()[0]?.model,logical_cpus:os.cpus().length,total_system_ram_mib:Math.round(os.totalmem()/1048576),
  protocol:{cold_runs:1,warm_runs:3,run_order:'same headed Chrome process per window; first pass cold, next three warm',capture:'full 1920x1080 WebGL draw/readback, RGBA localhost transfer, VideoToolbox encode and final drain',software_fallback:false},
  renderer:runs[0]?.gpu,encoder:'h264_videotoolbox',target_fps:timeline.render.target_render_fps,
  source_sha256:{timeline:await hash(resolve(root,'production/EP001/TIMELINE.json')),capture:await hash(capture)},results:runs,
  gpu_resource_telemetry:'unavailable through exposed Chromium/WebGL API; gate remains not established',
};
const path=resolve(outputDir,'macos-m4-benchmark.json');
await writeFile(path,`${JSON.stringify(report,null,2)}\n`,'utf8');
console.log(JSON.stringify({report:path,all_windows:runs.length,mean_warm_fps:runs.map(r=>r.passes.slice(1).reduce((s,p)=>s+p.fps,0)/3)},null,2));
